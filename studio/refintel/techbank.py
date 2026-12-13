"""
techbank.py — the editorial knowledge base, with its honesty rules built in.

A technique card is not a note. It must carry: what it is for, the mechanism,
when to use it, when NOT to, how to measure it, what the engine needs to run it,
and — critically — the evidence it is based on.

`provenance` is either "observed" (a real timestamp in a real reference) or
"craft" (documented practice, not yet seen in the user's references).
`status` moves unverified -> validated only when a transfer test passes.
Nothing may claim evidence it does not have.
"""
from __future__ import annotations

import json
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

REQUIRED = ("id", "name", "family", "functions", "mechanism", "use_when",
            "avoid_when", "measure", "requires", "fallback", "evidence",
            "provenance", "status")


def load_capabilities() -> dict:
    return json.loads((DATA / "capabilities.json").read_text(encoding="utf-8"))


def load_bank(path=None) -> list[dict]:
    p = Path(path) if path else DATA / "techniques.json"
    raw = json.loads(p.read_text(encoding="utf-8"))
    cards = raw["cards"] if isinstance(raw, dict) else raw
    for c in cards:
        validate(c)
    return cards


def validate(card: dict) -> dict:
    missing = [k for k in REQUIRED if k not in card]
    if missing:
        raise ValueError(f"{card.get('id', '?')}: missing fields {missing}")
    if card["provenance"] not in ("observed", "craft"):
        raise ValueError(f"{card['id']}: bad provenance")
    if card["provenance"] == "craft" and card["evidence"]:
        raise ValueError(f"{card['id']}: craft card cannot carry evidence — attach the observation first")
    if card["status"] == "validated" and not card["evidence"]:
        raise ValueError(f"{card['id']}: validated without evidence")
    return card


def attach_evidence(card: dict, ref: str, t_in: float, t_out: float,
                    shot_id: int, what: str, confidence: float) -> dict:
    """The ONLY way a card gains evidence: a measured shot in a real file."""
    card["evidence"].append({
        "ref": ref, "shot": shot_id, "t_in": round(t_in, 2), "t_out": round(t_out, 2),
        "what": what, "confidence": round(confidence, 2),
    })
    card["provenance"] = "observed"
    return card


def by_function(cards: list[dict], fn: str) -> list[dict]:
    return [c for c in cards if fn in c["functions"]]


def gate(card: dict, caps: dict) -> dict:
    """Can we run it at all, and can we run it at full strength?

    `requires` is the minimum the engine needs to attempt the technique;
    `ideal` is what would make it land properly. Running the minimum while the
    ideal is missing is an APPROXIMATION, and the plan has to say so.
    """
    need = list(card.get("requires", []))
    ideal = list(card.get("ideal", []))
    missing = [r for r in need if r not in caps["available"]]
    weak = [r for r in ideal if r not in caps["available"]]
    return {"ok": not missing, "required": need, "missing": missing,
            "approximation": bool(weak), "weak": weak,
            "fallback": card.get("fallback")}


def coverage_report(cards: list[dict], caps: dict) -> dict:
    rows = []
    for c in cards:
        g = gate(c, caps)
        rows.append({"id": c["id"], "status": c["status"], "evidence": len(c["evidence"]),
                     "runnable": g["ok"], "missing": g["missing"]})
    return {
        "cards": len(cards),
        "runnable": sum(1 for r in rows if r["runnable"]),
        "observed": sum(1 for r in rows if r["evidence"]),
        "validated": sum(1 for r in rows if r["status"] == "validated"),
        "rows": rows,
    }
