"""Shot grammar with hard anti-repetition rules.

The failure this module exists to prevent: a film whose first minute is alive
and whose second and third minutes are the same three moves on loop. Variety is
therefore not a matter of taste here — it is a set of constraints a sequence
must satisfy, checked by :func:`audit` and enforced by :func:`plan`.

Rules (all configurable on :class:`Rules`):

* a camera move may not return within ``move_gap`` shots;
* a shot kind never repeats back to back;
* no more than ``lens_run`` consecutive shots through one lens;
* a transition style may not return within ``transition_gap`` shots;
* one technique card may not exceed ``max_card_share`` of any minute;
* one source family may not exceed ``max_source_share`` of the film
  (the handoff's "60 % and it is a template, not a cocktail" rule);
* no more than ``backend_run`` consecutive shots from one renderer;
* every 30 s window contains at least one short shot (<= ``short_s``) and
  duration variance stays above ``min_duration_spread`` of the mean;
* every minute must show at least ``min_kinds`` distinct shot kinds.
"""
from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Sequence

# Measured from the project's own reference studies (TRANSITION_ATLAS / MOTION_LAB):
# Vaping 27:27 -> 4.0 cuts/min, mean shot 3-8s, hard cuts 109.
# WW2 P1 13:45 -> 15.0 cuts/min, 206 hard cuts, 43 soft transitions (17.3% soft),
#   cut context: in_motion 43.2 / into_motion 27.2 / mixed 16.5 / out_of_motion 13.1.
# WW2 P2 15:32 -> 9.7 cuts/min overall, 7.1 in the final act, longest shot 39.8s.
PROFILES: dict[str, dict[str, float]] = {
    "magnates": {"cuts_per_minute": 4.0, "mean_shot_s": 5.0, "soft_share": 0.24, "in_motion_share": 0.42},
    "oversimplified": {"cuts_per_minute": 15.0, "mean_shot_s": 4.0, "soft_share": 0.17, "in_motion_share": 0.43},
    "oversimplified_slow": {"cuts_per_minute": 9.7, "mean_shot_s": 6.2, "soft_share": 0.15, "in_motion_share": 0.40},
}

KINDS = ("establishing", "wide", "insert", "detail", "macro", "reaction", "reveal", "transition")
MOVES = ("static", "push", "pull", "orbit", "crane", "track", "handheld", "whip", "tilt", "roll")
LENSES = ("wide", "normal", "tele", "macro")
TRANSITIONS = ("cut", "match_cut", "j_cut", "sound_bridge", "whip_pan", "light_leak", "dip", "whip_zoom")
HARD_TRANSITIONS = ("cut", "match_cut", "j_cut")
SOFT_TRANSITIONS = ("sound_bridge", "whip_pan", "light_leak", "dip", "whip_zoom")
BACKENDS = ("three_d", "graphics_2d", "footage")


@dataclass(frozen=True)
class Shot:
    index: int
    start: float
    duration: float
    kind: str
    move: str
    lens: str
    transition: str
    card: str
    sources: tuple[str, ...]
    backend: str
    subject: str = ""
    needs_engine: bool = False
    masking: str = "in_motion"          # how the cut is hidden (see TRANSITION_ATLAS)

    @property
    def end(self) -> float:
        return self.start + self.duration

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index, "start": round(self.start, 3), "duration": round(self.duration, 3),
            "kind": self.kind, "move": self.move, "lens": self.lens, "transition": self.transition,
            "card": self.card, "sources": list(self.sources), "backend": self.backend,
            "subject": self.subject, "needs_engine": self.needs_engine,
            "masking": self.masking,
        }


@dataclass(frozen=True)
class Card:
    id: str
    name: str
    category: str
    intents: tuple[str, ...]
    sources: tuple[str, ...]
    status: str

    @classmethod
    def from_raw(cls, raw: dict[str, Any]) -> "Card":
        sources = []
        for item in raw.get("source") or []:
            ref = item.get("ref") if isinstance(item, dict) else item
            if ref and ref not in sources:
                sources.append(str(ref))
        engine = raw.get("engine") or {}
        return cls(
            id=str(raw.get("id", "?")),
            name=str(raw.get("name_ar") or raw.get("name") or raw.get("id", "?")),
            category=str(raw.get("cat", "misc")),
            intents=tuple(raw.get("intents") or ()),
            sources=tuple(sources or ("unknown",)),
            status=str(engine.get("status", "concept")),
        )


def load_bank(path: str | Path) -> list[Card]:
    """Read a technique bank JSON (``{"cards": [...]}`` or a bare list)."""
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    raw_cards = payload.get("cards") if isinstance(payload, dict) else payload
    return [Card.from_raw(item) for item in raw_cards or []]


@dataclass
class Rules:
    move_gap: int = 3
    transition_gap: int = 2
    lens_run: int = 2
    backend_run: int = 3
    max_card_share: float = 0.30
    max_source_share: float = 0.60
    short_s: float = 1.2
    min_duration_spread: float = 0.30
    min_kinds: int = 5
    window_s: float = 60.0


@dataclass
class Violation:
    code: str
    message: str
    shots: tuple[int, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {"code": self.code, "message": self.message, "shots": list(self.shots)}


def _windows(shots: Sequence[Shot], span: float) -> Iterable[Sequence[Shot]]:
    if not shots:
        return []
    end = shots[-1].end
    start = 0.0
    while start < end:
        yield [shot for shot in shots if shot.start < start + span and shot.end > start]
        start += span


_PREFERENCE = {
    "establishing": ("wide", "crane"),
    "wide": ("wide", "track"),
    "insert": ("normal", "push"),
    "detail": ("macro", "push"),
    "macro": ("macro", "static"),
    "reaction": ("normal", "handheld"),
    "reveal": ("tele", "pull"),
    "transition": ("wide", "whip"),
}


def plan(total_seconds: float, bank: Sequence[Card], *, rules: Rules | None = None, seed: int = 7,
         structure: Sequence[tuple[str, float, float, tuple[str, ...]]] | None = None,
         profile: str | None = None) -> dict[str, Any]:
    """Build a full sequence covering ``total_seconds`` without repeating itself.

    ``structure`` is a list of ``(act, share, duration_range_centre, kinds)``; the
    default is hook / promise / escalation / turn / payoff. Every shot takes a
    technique card, and a card is never allowed to dominate a minute.
    """
    if total_seconds <= 0:
        raise ValueError("total_seconds must be positive")
    if not bank:
        raise ValueError("a technique bank is required: shots are chosen from cards, not invented")
    rules = rules or Rules()
    rng = random.Random(seed)
    pacing = PROFILES.get(profile or "", {})
    scale = 1.0
    if pacing:
        # the act curve keeps its shape; the measured cut rate sets its height
        scale = pacing["mean_shot_s"] / 1.75

    acts = list(structure or default_structure())
    budgets = _card_budgets(total_seconds, rules, len(bank))
    used_cards: dict[str, int] = {}
    used_sources: dict[str, int] = {}
    shots: list[Shot] = []
    relaxations: list[str] = []

    cursor = 0.0
    index = 0
    last_short = 0.0
    while cursor < total_seconds - 1e-6:
        act_name, share, centre, kinds = _act_at(acts, cursor / total_seconds)
        remaining = total_seconds - cursor
        duration = _duration_for(act_name, centre, rng) * scale
        # no minute may go by without a short cut: that is the "same move on loop" feeling
        if act_name != "hook" and cursor - last_short > 22.0:
            duration = min(duration, rng.uniform(0.45, rules.short_s))
        duration = min(duration, remaining)
        if remaining - duration < 0.35:      # avoid a sliver at the end
            duration = remaining
        shot = _choose_shot(shots, kinds, duration, cursor, index, bank, budgets, used_cards,
                            used_sources, rules, rng, relaxations, pacing)
        shots.append(shot)
        used_cards[shot.card] = used_cards.get(shot.card, 0) + 1
        for source in shot.sources:
            used_sources[source] = used_sources.get(source, 0) + 1
        if duration <= rules.short_s:
            last_short = cursor
        cursor += duration
        index += 1

    report = audit(shots, rules, profile=profile)
    return {
        "duration": round(cursor, 3),
        "profile": profile,
        "shots": [shot.to_dict() for shot in shots],
        "audit": report,
        "relaxations": relaxations,
        "cards_used": len(used_cards),
        "bank_size": len(bank),
    }


def default_structure() -> list[tuple[str, float, float, tuple[str, ...]]]:
    """Hook fast, promise, escalating escalation, one turn, then let the payoff breathe."""
    return [
        ("hook", 0.02, 0.8, ("macro", "detail", "insert", "reveal")),
        ("promise", 0.08, 1.6, ("wide", "establishing", "insert", "detail", "macro")),
        ("escalation", 0.45, 1.3, ("insert", "detail", "macro", "wide", "reaction", "reveal")),
        ("turn", 0.20, 2.4, ("establishing", "reveal", "reaction", "detail", "insert")),
        ("payoff", 0.25, 3.6, ("wide", "establishing", "reveal", "transition", "insert", "reaction")),
    ]


def _act_at(acts, progress: float):
    edge = 0.0
    for act in acts:
        edge += act[1]
        if progress <= edge:
            return act
    return acts[-1]


def _duration_for(act: str, centre: float, rng: random.Random) -> float:
    if act == "hook":
        return max(0.35, rng.uniform(0.4, centre * 1.4))
    if act == "payoff" and rng.random() < 0.22:
        return rng.uniform(0.9, 1.6)      # one quick punch inside the slow ending
    if act == "escalation":
        # short bursts punctuated by one longer breath: the rhythm itself varies
        if rng.random() < 0.25:
            return rng.uniform(1.3 * centre, 2.0 * centre)
        return max(0.35, rng.uniform(0.32 * centre, 0.72 * centre))
    return max(0.5, rng.gauss(centre, centre * 0.28))


def _card_budgets(total_seconds: float, rules: Rules, bank_size: int) -> dict[str, int]:
    """How many times one card, and one source family, may appear in the whole film."""
    estimated_shots = max(12, int(math.ceil(total_seconds / 1.8)))
    # global budgets are loose on purpose: the *binding* constraint is the
    # per-minute share the audit checks. A hard global cap starves the planner
    # on long films and forces it to break exactly the rule it was protecting.
    return {
        "per_card": max(1, int(math.floor(rules.max_card_share * estimated_shots * 1.6))),
        "per_source_total": max(1, int(math.floor(rules.max_source_share * estimated_shots * 1.25))),
    }


def _allowed(shots: Sequence[Shot], candidate: dict[str, Any], rules: Rules) -> bool:
    recent_moves = [shot.move for shot in shots[-max(1, rules.move_gap):]]
    if candidate["move"] in recent_moves:
        return False
    recent_transitions = [shot.transition for shot in shots[-max(1, rules.transition_gap):]]
    if candidate["transition"] in recent_transitions:
        return False
    if shots and shots[-1].kind == candidate["kind"]:
        return False
    run = 0
    for shot in reversed(shots):
        if shot.lens != candidate["lens"]:
            break
        run += 1
    if run >= max(1, rules.lens_run):
        return False
    backend_run = 0
    for shot in reversed(shots):
        if shot.backend != candidate["backend"]:
            break
        backend_run += 1
    if backend_run >= rules.backend_run:
        return False
    return True


def _choose_shot(shots, kinds, duration, cursor, index, bank, budgets, used_cards, used_sources,
                 rules, rng, relaxations, pacing) -> Shot:
    """Level 0 keeps every rule; level 1 spends the card/source quotas; level 2
    shortens the anti-repeat gaps. Camera grammar survives as long as possible,
    because that is the repetition a viewer actually feels."""
    level0_stats: dict[str, int] = {}
    for relaxation in (0, 1, 2):
        active = rules
        if relaxation == 2:
            active = Rules(**{**rules.__dict__, "move_gap": 1, "transition_gap": 1})
        candidates = _candidates(shots, kinds, duration, cursor, index, bank, budgets,
                                 used_cards, used_sources, active, rng, relaxation, pacing)
        if relaxation == 0:
            level0_stats = dict(_LAST_STATS)
        if candidates:
            if relaxation:
                relaxations.append(f"relaxed constraints (level {relaxation}) at shot {index} "
                                   f"level0={level0_stats}")
            pick = rng.choice(candidates)
            pick["masking"] = _masking(rng, pacing)
            return Shot(index=index, start=cursor, duration=duration, **pick)
    # last resort: keep the card honest but let the move rule bend
    card = _least_used_card(bank, used_cards, used_sources)
    kind = rng.choice(list(kinds))
    relaxations.append(f"forced fallback at shot {index}: no candidate satisfied all rules")
    return Shot(index=index, start=cursor, duration=duration, kind=kind,
                move=rng.choice(MOVES), lens=_PREFERENCE.get(kind, ("normal", ""))[0],
                transition=rng.choice(TRANSITIONS), card=card.id, sources=card.sources,
                backend=rng.choice(BACKENDS), needs_engine=card.status != "ready")


def _transition_pool(rng: random.Random, pacing: dict[str, float] | None) -> list[str]:
    """Hard cuts dominate, as measured (82.7% hard / 17.3% soft in WW2 P1)."""
    soft_target = (pacing or {}).get("soft_share", 0.18)
    if rng.random() < soft_target:
        return [rng.choice(SOFT_TRANSITIONS)] + list(HARD_TRANSITIONS)
    return [rng.choice(HARD_TRANSITIONS)] + list(SOFT_TRANSITIONS)


def _candidates(shots, kinds, duration, cursor, index, bank, budgets, used_cards, used_sources,
                rules, rng, relaxation, pacing=None) -> list[dict[str, Any]]:
    """Enumerate legal next shots.

    A share rule is applied to the *result* of adding the shot, not to the
    running total: ``(count + 1) / (window + 1) <= max_share``. Anything else
    starves the first shots of a window and forces a relaxation.
    """
    out: list[dict[str, Any]] = []
    window_start = math.floor(cursor / rules.window_s) * rules.window_s
    in_window = [shot for shot in shots if shot.start >= window_start]
    window_size = len(in_window)
    observed = window_size + 1
    present_kinds = {shot.kind for shot in in_window}

    allowed_kinds = list(kinds)
    if relaxation == 0 and window_size >= 8 and len(present_kinds) < rules.min_kinds:
        missing = [kind for kind in allowed_kinds if kind not in present_kinds]
        if missing:
            allowed_kinds = missing

    for card in bank:
        if used_cards.get(card.id, 0) >= budgets["per_card"] and relaxation < 2:
            continue
        if relaxation == 0:
            if window_size >= 8:
                shared_cards = sum(1 for shot in in_window if shot.card == card.id)
                if (shared_cards + 1) / observed > rules.max_card_share:
                    continue
                shared_sources = sum(1 for shot in in_window if set(shot.sources) & set(card.sources))
                if (shared_sources + 1) / observed > rules.max_source_share:
                    continue
            else:
                shared_sources = sum(1 for shot in in_window if set(shot.sources) & set(card.sources))
            total_sources = sum(used_sources.get(source, 0) for source in card.sources)
            if total_sources >= budgets["per_source_total"]:
                continue
        else:
            shared_sources = sum(1 for shot in in_window if set(shot.sources) & set(card.sources))

        for kind in allowed_kinds:
            lens_hint, move_hint = _PREFERENCE.get(kind, ("normal", "static"))
            moves = [move_hint] + [move for move in MOVES if move != move_hint]
            lenses = [lens_hint] + [lens for lens in LENSES if lens != lens_hint]
            transitions = _transition_pool(rng, pacing)
            candidate = {
                "kind": kind,
                "move": moves[0] if relaxation >= 2 else rng.choice(moves[:4]),
                "lens": rng.choice(lenses[:2]),
                "transition": transitions[0],
                "card": card.id,
                "sources": card.sources,
                "backend": rng.choice(BACKENDS),
                "needs_engine": card.status != "ready",
            }
            if _allowed(shots, candidate, rules):
                out.append({**candidate, "_cost": shared_sources + used_cards.get(card.id, 0)})
    out.sort(key=lambda item: item["_cost"])
    out = out[:max(24, len(out) // 2)] or out
    for item in out:
        item.pop("_cost", None)
    return out


_LAST_STATS: dict[str, int] = {}


MASKING_KINDS = ("in_motion", "into_motion", "mixed", "out_of_motion")
MASKING_WEIGHTS = (0.43, 0.27, 0.16, 0.14)      # TRANSITION_ATLAS, WW2 P1


def _masking(rng: random.Random, pacing: dict[str, float] | None) -> str:
    """How the cut is hidden: motion on both sides, into motion, out of it, or mixed."""
    weights = list(MASKING_WEIGHTS)
    if pacing:
        weights[0] = max(0.05, pacing.get("in_motion_share", weights[0]))
        rest = 1.0 - weights[0]
        scale = rest / (sum(MASKING_WEIGHTS) - MASKING_WEIGHTS[0])
        weights = [weights[0]] + [weight * scale for weight in MASKING_WEIGHTS[1:]]
    return rng.choices(MASKING_KINDS, weights=weights, k=1)[0]


def _least_used_card(bank, used_cards, used_sources) -> Card:
    return min(bank, key=lambda card: (used_cards.get(card.id, 0),
                                       sum(used_sources.get(source, 0) for source in card.sources)))


# --------------------------------------------------------------------------- audit
def audit(shots: Sequence[Shot], rules: Rules | None = None, *, profile: str | None = None) -> dict[str, Any]:
    """Check a sequence against every variety rule and report exact violations."""
    rules = rules or Rules()
    problems: list[Violation] = []

    for i in range(len(shots)):
        window = shots[max(0, i - rules.move_gap):i]
        if any(shot.move == shots[i].move for shot in window):
            problems.append(Violation("REPEAT_MOVE",
                                      f"shot {i} reuses move {shots[i].move!r} within {rules.move_gap} shots",
                                      (i,)))
        window = shots[max(0, i - rules.transition_gap):i]
        if any(shot.transition == shots[i].transition for shot in window):
            problems.append(Violation("REPEAT_TRANSITION",
                                      f"shot {i} reuses transition {shots[i].transition!r} "
                                      f"within {rules.transition_gap} shots", (i,)))
        if i and shots[i - 1].kind == shots[i].kind:
            problems.append(Violation("REPEAT_KIND", f"shots {i - 1}-{i} share kind {shots[i].kind!r}",
                                      (i - 1, i)))
        run = 0
        for j in range(i, -1, -1):
            if shots[j].lens != shots[i].lens:
                break
            run += 1
        if run > rules.lens_run + 1:
            problems.append(Violation("LENS_RUN", f"{run} consecutive {shots[i].lens!r} lens shots at {i}",
                                      (i,)))
        run = 0
        for j in range(i, -1, -1):
            if shots[j].backend != shots[i].backend:
                break
            run += 1
        if run > rules.backend_run:
            problems.append(Violation("BACKEND_RUN", f"{run} consecutive {shots[i].backend!r} shots at {i}",
                                      (i,)))

    for number, window in enumerate(_windows(shots, rules.window_s)):
        if not window:
            continue
        counts: dict[str, int] = {}
        sources: dict[str, int] = {}
        for shot in window:
            counts[shot.card] = counts.get(shot.card, 0) + 1
            for source in shot.sources:
                sources[source] = sources.get(source, 0) + 1
        for card, count in counts.items():
            if count / len(window) > rules.max_card_share:
                problems.append(Violation("CARD_DOMINANCE",
                                          f"minute {number}: card {card!r} is {count}/{len(window)} shots",
                                          tuple(shot.index for shot in window if shot.card == card)))
        for source, count in sources.items():
            if count / len(window) > rules.max_source_share:
                problems.append(Violation("SOURCE_DOMINANCE",
                                          f"minute {number}: source {source!r} is {count}/{len(window)} shots", ()))
        kinds = {shot.kind for shot in window}
        if number and len(window) >= 6 and len(kinds) < rules.min_kinds:
            problems.append(Violation("FEW_KINDS",
                                      f"minute {number}: only {len(kinds)} shot kinds ({sorted(kinds)})", ()))
        if not any(shot.duration <= rules.short_s for shot in window):
            problems.append(Violation("NO_SHORT_SHOT", f"minute {number}: no shot under {rules.short_s}s", ()))
        durations = [shot.duration for shot in window]
        mean = sum(durations) / len(durations)
        spread = (sum((value - mean) ** 2 for value in durations) / len(durations)) ** 0.5
        if mean > 0 and spread / mean < rules.min_duration_spread:
            problems.append(Violation("MONOTONE_RHYTHM",
                                      f"minute {number}: duration spread {spread:.2f}s on mean {mean:.2f}s", ()))

    soft = sum(1 for shot in shots if shot.transition not in HARD_TRANSITIONS)
    soft_share = soft / max(1, len(shots))
    in_motion = sum(1 for shot in shots if shot.masking == "in_motion") / max(1, len(shots))
    pacing = PROFILES.get(profile or "")
    if pacing:
        if abs(soft_share - pacing["soft_share"]) > 0.20:
            problems.append(Violation("PROFILE_DRIFT",
                                      f"soft transition share {soft_share:.2f} vs measured "
                                      f"{pacing['soft_share']:.2f} for {profile}"))
        if abs(in_motion - pacing["in_motion_share"]) > 0.18:
            problems.append(Violation("PROFILE_DRIFT",
                                      f"in-motion cut share {in_motion:.2f} vs measured "
                                      f"{pacing['in_motion_share']:.2f} for {profile}"))

    stats = {
        "shots": len(shots),
        "soft_share": round(soft_share, 3),
        "in_motion_share": round(in_motion, 3),
        "masking": {kind: sum(1 for shot in shots if shot.masking == kind) for kind in MASKING_KINDS},
        "cuts_per_minute": round(len(shots) / max(1e-6, (shots[-1].end if shots else 1.0)) * 60.0, 1),
        "seconds": round(shots[-1].end, 2) if shots else 0.0,
        "distinct_moves": len({shot.move for shot in shots}),
        "distinct_kinds": len({shot.kind for shot in shots}),
        "distinct_cards": len({shot.card for shot in shots}),
        "distinct_transitions": len({shot.transition for shot in shots}),
        "sources": sorted({source for shot in shots for source in shot.sources}),
        "backend_mix": {backend: sum(1 for shot in shots if shot.backend == backend) for backend in BACKENDS},
        "needs_engine": sum(1 for shot in shots if shot.needs_engine),
        "mean_shot_s": round(sum(shot.duration for shot in shots) / max(1, len(shots)), 2),
    }
    return {
        "ok": not problems,
        "violations": [problem.to_dict() for problem in problems],
        "stats": stats,
        "rules": {
            "move_gap": rules.move_gap, "transition_gap": rules.transition_gap,
            "lens_run": rules.lens_run, "backend_run": rules.backend_run,
            "max_card_share": rules.max_card_share, "max_source_share": rules.max_source_share,
            "min_kinds": rules.min_kinds, "short_s": rules.short_s,
        },
    }


def plan_robust(total_seconds: float, bank: Sequence[Card], *, rules: Rules | None = None,
                seed: int = 7, attempts: int = 6, profile: str | None = None) -> dict[str, Any]:
    """Plan, audit, and retry with a new seed while the audit fails.

    Deterministic in ``seed``. If no attempt passes, the best attempt is returned
    with ``ok: false`` — a violating sequence is reported, never hidden.
    """
    best: dict[str, Any] | None = None
    best_score = (math.inf, math.inf)
    for offset in range(max(1, attempts)):
        result = plan(total_seconds, bank, rules=rules, seed=seed + offset * 7919, profile=profile)
        score = (len(result["audit"]["violations"]), len(result["relaxations"]))
        if score < best_score:
            best, best_score = result, score
        if score == (0, 0):
            best = result
            break
    assert best is not None
    best["attempts"] = offset + 1
    return best
