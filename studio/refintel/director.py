"""
director.py — from a brief to an editorial plan, using only what we can execute.

The rule this module enforces: a plan may never ask for a move the engine cannot
perform. When the right technique is not yet buildable, the director says so,
substitutes the best feasible fallback, and files the build request.

That is the difference between "creative direction" and a confident lie.
"""
from __future__ import annotations

from . import techbank

# technique -> how the current engine would actually shoot it
ENGINE_SCENE = {
    "kinetic_typography": ("title", {"stagger": 0.12}),
    "spatial_scale_transition": ("photo", {"drift": 1.2, "at": 0.6}),
    "object_to_environment": ("photo", {"drift": 1.5}),
    "archival_to_3d": ("photo", {"drift": 0.8}),
    "multi_layer_parallax": ("photo", {"drift": 1.0}),
    "exploded_view": ("flow", {"stagger": 0.4}),
    "mechanical_demo": ("flow", {"stagger": 0.5}),
    "map_to_terrain": ("flow", {"stagger": 0.4}),
    "focus_pull": ("bars", {"highlight": True}),
    "match_cut": ("title", {"cut": True}),
    "motion_transition": ("title", {"cut": True}),
    "visual_metaphor": ("photo", {"drift": 1.0, "tint": 0.2}),
    "sound_bridge": ("audio", {"lead": 0.4}),
}


def _duration_fit(card, seconds):
    lo, hi = card.get("min_shot_s", 0.5), card.get("max_shot_s", 8.0)
    if lo <= seconds <= hi:
        return 1.0
    d = seconds - hi if seconds > hi else lo - seconds
    return max(0.0, 1.0 - d / 3.0)


def score(card, beat, caps, used, families):
    g = techbank.gate(card, caps)
    fn = 1.0 if beat["function"] in card["functions"] else 0.25
    feasible = 1.0 if g["ok"] else 0.0
    if g.get("approximation"):
        feasible -= 0.06
    fit = _duration_fit(card, beat["seconds"])
    ev = min(0.10, 0.05 * len(card.get("evidence", [])))
    penalty = 0.45 * used.get(card["id"], 0) + 0.10 * families.get(card["family"], 0)
    return (0.45 * fn + 0.25 * feasible + 0.18 * fit + ev - penalty), g


def plan(brief: dict, cards: list[dict], caps: dict | None = None) -> dict:
    caps = caps or techbank.load_capabilities()
    used, families = {}, {}
    out = []
    t = 0.0
    for beat in brief["beats"]:
        ranked = sorted(
            ((score(c, beat, caps, used, families), c) for c in cards),
            key=lambda x: x[0][0], reverse=True)
        (s, g), pick = ranked[0]

        status, chosen, missing = "ok", pick, g["missing"]
        if not g["ok"]:
            # honest substitution: the declared fallback first, then the best
            # feasible card that is not the thing we cannot build
            fb = next((c for c in cards if c["id"] == pick.get("fallback")), None)
            alt = None
            if fb and techbank.gate(fb, caps)["ok"]:
                alt = fb
            else:
                for (sc2, g2), c2 in ranked:
                    if g2["ok"] and c2["id"] != pick["id"]:
                        alt = c2
                        break
            if alt is not None:
                chosen, status = alt, "fallback"
            else:
                status = "needs_build"

        scene, params = ENGINE_SCENE.get(chosen["id"], ("title", {}))
        out.append({
            "id": beat["id"],
            "t0": round(t, 2), "t1": round(t + beat["seconds"], 2),
            "function": beat["function"],
            "idea": beat.get("idea", ""),
            "technique": chosen["id"],
            "technique_name": chosen["name"],
            "why": f"{beat['function']} → {chosen['mechanism'][0]}, then {chosen['mechanism'][-1]}",
            "mechanism": chosen["mechanism"],
            "execution": {"engine_scene": scene, "params": params,
                          "px_in_spec": True},
            "assets": [r for r in chosen["requires"] if r.startswith(("asset.", "scene."))],
            "capability_status": status,
            "approximation": bool(g.get("approximation")),
            "missing": (missing if status != "ok" else []) + list(g.get("weak", [])),
            "asked_for": pick["id"] if pick["id"] != chosen["id"] else None,
            "measure": chosen["measure"],
            "fallback": chosen.get("fallback"),
        })
        used[chosen["id"]] = used.get(chosen["id"], 0) + 1
        families[chosen["family"]] = families.get(chosen["family"], 0) + 1
        t += beat["seconds"]

    build = sorted({m for b in out for m in b["missing"]})
    return {
        "schema": "editorial-plan/1",
        "topic": brief.get("topic", ""),
        "premise": brief.get("premise", ""),
        "audience": brief.get("audience", "general"),
        "duration_s": round(t, 2),
        "beats": out,
        "summary": {
            "beats": len(out),
            "feasible": sum(1 for b in out if b["capability_status"] == "ok"),
            "fallbacks": sum(1 for b in out if b["capability_status"] == "fallback"),
            "needs_build": sum(1 for b in out if b["capability_status"] == "needs_build"),
            "approximations": sum(1 for b in out if b.get("approximation")),
            "techniques": sorted({b["technique"] for b in out}),
            "families": sorted({c["family"] for c in cards if c["id"] in {b["technique"] for b in out}}),
            "build_requests": build,
        },
    }


def to_explain_spec(plan_dict: dict, series: str = "THE ENGINE", palette: str = "ink") -> dict:
    """Editorial plan -> a spec the explain renderer can execute today."""
    scenes = []
    for b in plan_dict["beats"]:
        scene = b["execution"]["engine_scene"]
        title = b.get("idea") or plan_dict.get("topic", "")
        if scene == "title":
            scenes.append({"type": "title", "t0": b["t0"], "t1": b["t1"],
                           "kicker": b["function"].upper(),
                           "headline": title[:48],
                           "sub": title})
        elif scene == "photo":
            scenes.append({"type": "photo", "t0": b["t0"], "t1": b["t1"],
                           "image": "bank_branch.jpg", "headline": title[:48],
                           "sub": b["function"], "at": 0.6})
        elif scene == "bars":
            scenes.append({"type": "bars", "t0": b["t0"], "t1": b["t1"],
                           "items": [{"label": "A", "value": 1, "value_label": "1"},
                                     {"label": "B", "value": 4, "value_label": "4"}],
                           "note": {"text": title[:40], "at": 0.8}})
        elif scene == "flow":
            scenes.append({"type": "flow", "t0": b["t0"], "t1": b["t1"],
                           "nodes": [{"label": "ONE", "value": "…"},
                                     {"label": "TWO", "value": "…"},
                                     {"label": "THREE", "value": "…"}],
                           "note": {"text": title[:44], "at": 1.2}})
        else:  # counter
            scenes.append({"type": "counter", "t0": b["t0"], "t1": b["t1"],
                           "steps": [{"value": "1", "at": 0.2, "label": b["function"]}],
                           "caption": title[:60]})
    return {"series": series, "palette": palette, "fps": 24,
            "width": 1920, "height": 1080, "scenes": scenes}
