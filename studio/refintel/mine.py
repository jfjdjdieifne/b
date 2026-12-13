"""
mine.py — proposing techniques from measured shots.

This is the bridge between a measured Shot Event Graph and the knowledge base.
It never invents: every candidate cites the shot, the time window, and the
numbers that triggered it. A candidate is a *hypothesis*; the knowledge base only
accepts it once the transfer test passes.
"""
from __future__ import annotations

RULES = [
    # (technique id, predicate over shot + graph, human label)
    ("spatial_scale_transition", lambda s, g: (
        s["camera"]["type"] in ("push_in",) and s["dur"] >= 1.5
        and s["camera"].get("zoom_total", 1) <= 0.85),
     "sustained push-in through a wide space"),
    ("object_to_environment", lambda s, g: (
        s["camera"]["type"] == "pull_out" and s["camera"].get("zoom_total", 1) >= 1.35),
     "pull-back reveal"),
    ("motion_transition", lambda s, g: (
        s["camera"]["type"] == "whip" or s["camera"].get("speed_px_s", 0) > 320),
     "high-velocity move into the cut"),
    ("match_cut", lambda s, g: bool(
        s.get("continuity_to_next", {}).get("read") == "match_cut_candidate"),
     "photometric + saliency match across the cut"),
    ("kinetic_typography", lambda s, g: (
        bool(s.get("overlay", {}).get("present")) and s["dur"] <= 3.5
        and s["camera"]["type"] == "static"),
     "static card carrying type"),
    ("multi_layer_parallax", lambda s, g: (
        s["camera"]["type"] in ("pan_left", "pan_right") and s["dur"] >= 2.0
        and s["camera"].get("speed_px_s", 0) < 60 and s["framing_energy"] > 0.05),
     "slow lateral move over a dense still"),
    ("sound_bridge", lambda s, g: False, "audio carried across a cut"),
]


def mine(graph: dict, ref: str) -> list[dict]:
    out = []
    bridges = {b["t"]: b for b in graph["analysis"].get("sound_bridges", [])}
    for s in graph["analysis"]["shots"]:
        for tid, pred, label in RULES:
            try:
                hit = pred(s, graph)
            except Exception:
                hit = False
            if not hit:
                continue
            out.append({
                "technique": tid,
                "ref": ref,
                "shot": s["shot"],
                "t_in": s["t_in"], "t_out": s["t_out"],
                "observed": label,
                "evidence": {k: s["camera"].get(k) for k in
                             ("type", "px_per_s", "zoom_total", "speed_px_s", "scale_evidence")}
                            | {"dur": s["dur"], "framing_energy": s["framing_energy"],
                               "continuity": s.get("continuity_to_next")},
                "confidence": s["camera"].get("confidence", 0.5),
            })
        if s["out_transition"] == "hard_cut":
            b = bridges.get(s["t_out"])
            if b and b.get("bridge"):
                out.append({
                    "technique": "sound_bridge", "ref": ref, "shot": s["shot"],
                    "t_in": s["t_out"], "t_out": min(s["t_out"] + 0.8, graph["media"]["duration"]),
                    "observed": "audio does not drop across the cut",
                    "evidence": b, "confidence": 0.6,
                })
    return out


def summarize(candidates: list[dict]) -> dict:
    by = {}
    for c in candidates:
        d = by.setdefault(c["technique"], {"count": 0, "refs": set(), "examples": []})
        d["count"] += 1
        d["refs"].add(c["ref"])
        if len(d["examples"]) < 3:
            d["examples"].append({"ref": c["ref"], "t": [c["t_in"], c["t_out"]],
                                  "what": c["observed"]})
    return {k: {"count": v["count"], "refs": sorted(v["refs"]), "examples": v["examples"]}
            for k, v in sorted(by.items(), key=lambda kv: -kv[1]["count"])}
