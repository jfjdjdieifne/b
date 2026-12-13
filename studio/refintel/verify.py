"""
verify.py — does the system understand, or does it only talk well?

Five checks, each scored against something external:
  1. reconstruction — compare the Shot Event Graph with the answer key
  2. explanation    — are the claims specific, timed, and true?
  3. transfer       — a topic it has never seen, planned with the same rules
  4. innovation     — the plan must not be a copy of any reference sequence
  5. result         — measure a rendered film with the same instruments
"""
from __future__ import annotations

import json
import math
from difflib import SequenceMatcher
from pathlib import Path

from . import analyze as A
from . import director, techbank


# ------------------------------------------------------------------ helpers
def _match(a, b, tol):
    return abs(a - b) <= tol


def score_reconstruction(truth: dict, graph: dict, tol: float = 0.15) -> dict:
    det = [c["t"] for c in graph["analysis"]["cuts"] if c["type"] in ("hard_cut", "dissolve")]
    want = truth["cuts"]
    hits = [(w, min(det, key=lambda d: abs(d - w))) for w in want if det and min(abs(d - w) for d in det) <= tol]
    tp = len(hits)
    precision = tp / max(1, len(det))
    recall = tp / max(1, len(want))
    f1 = 2 * precision * recall / max(1e-6, precision + recall)

    # camera labels, matched by greatest temporal overlap
    cam_ok, cam_rows = 0, []
    for ts in truth["shots"]:
        best, best_ov = None, 0.0
        for s in graph["analysis"]["shots"]:
            ov = max(0.0, min(s["t_out"], ts["t_out"]) - max(s["t_in"], ts["t_in"]))
            if ov > best_ov:
                best, best_ov = s, ov
        if best is None:
            continue
        ok = best["camera"]["type"] == ts["camera"]
        cam_ok += ok
        cam_rows.append({"truth": ts["camera"], "detected": best["camera"]["type"],
                         "t_in": best["t_in"], "ok": ok})
    cam_acc = cam_ok / max(1, len(cam_rows))

    trans_ok = 0
    for t, kind in truth["transitions"].items():
        tt = float(t)
        cand = [c for c in graph["analysis"]["cuts"] if abs(c["t"] - tt) <= tol]
        if cand and cand[0]["type"] == kind:
            trans_ok += 1
    trans_acc = trans_ok / max(1, len(truth["transitions"]))

    sil = graph["analysis"]["audio"].get("silences", [])
    fade_ok = any(abs(s[0] - truth.get("fade_out", [99, 99])[0]) <= 0.4 for s in sil)

    return {
        "cuts_detected": det, "cuts_expected": want,
        "precision": round(precision, 3), "recall": round(recall, 3), "f1": round(f1, 3),
        "camera_accuracy": round(cam_acc, 3), "camera_rows": cam_rows,
        "transition_accuracy": round(trans_acc, 3),
        "fade_detected": fade_ok,
        "mean_abs_cut_error_s": round(float(sum(abs(h[0] - h[1]) for h in hits) / max(1, len(hits))), 3),
    }


def score_explanation(graph: dict) -> dict:
    """Every shot must carry a checkable claim, not an adjective."""
    rows, good = [], 0
    for s in graph["analysis"]["shots"]:
        c = s["camera"]
        claim = {
            "shot": s["shot"],
            "claim": f"{c['type']} for {s['dur']:.1f}s"
                     + (f", {len(s['events'])} event(s)" if s["events"] else ""),
            "evidence": {"px_per_s": c.get("px_per_s"), "zoom_total": c.get("zoom_total"),
                         "events": [e["kind"] for e in s["events"]],
                         "in": s["in_transition"], "out": s["out_transition"]},
            "confidence": c.get("confidence", 0),
        }
        specific = c["type"] != "static" or abs(c.get("zoom_total", 1) - 1) < 0.02
        trustworthy = c.get("confidence", 0) >= 0.5
        ok = specific and trustworthy
        good += ok
        claim["ok"] = ok
        rows.append(claim)
    return {"shots": len(rows), "answerable": good,
            "answerable_rate": round(good / max(1, len(rows)), 3), "rows": rows}


def score_transfer(brief: dict, bank: list[dict], caps: dict) -> dict:
    p = director.plan(brief, bank, caps)
    beats = p["beats"]
    honest = all((b["capability_status"] == "ok") or (b["missing"]) for b in beats)
    families = p["summary"]["families"]
    feasible = p["summary"]["feasible"] + p["summary"]["fallbacks"]
    return {
        "beats": len(beats), "feasible": feasible,
        "needs_build": p["summary"]["needs_build"],
        "no_silent_promises": honest,
        "families": families,
        "family_spread": round(len(families) / max(1, len(beats)), 3),
        "build_requests": p["summary"]["build_requests"],
        "plan": p,
        "ok": honest and feasible >= math.ceil(0.7 * len(beats)) and len(families) >= 3,
    }


def score_innovation(plan_dict: dict, reference_sequences: list[list[str]]) -> dict:
    seq = [b["technique"] for b in plan_dict["beats"]]
    worst = 0.0
    for ref in reference_sequences:
        sm = SequenceMatcher(a=ref, b=seq)
        worst = max(worst, sm.ratio())
    used = len(set(seq))
    return {"sequence": seq, "max_similarity_to_a_reference": round(worst, 3),
            "distinct_techniques": used,
            "ok": worst < 0.60 and used >= 3}


def score_film(path) -> dict:
    """Measure a delivered film with the same instruments used on references."""
    g = A.analyze(str(path), verbose=False)
    st = g["analysis"]["structure"]
    energy = [len(s["events"]) for s in g["analysis"]["shots"]]
    dark = [s for s in g["analysis"]["shots"] if s["luma_mean"] < 0.04]
    ok = (st["shots"] >= 3 and not dark and
          st["cut_rate_per_min"] > 0 and max(energy or [0]) > 0)
    return {"shots": st["shots"], "cut_rate_per_min": st["cut_rate_per_min"],
            "black_shots": len(dark), "mean_events_per_shot": round(sum(energy) / max(1, len(energy)), 2),
            "camera_mix": st["camera_mix"], "ok": ok}


# --------------------------------------------------------------------- all
TRANSFER_BRIEF = {
    "topic": "How the internet moves a message",
    "premise": "a message is not sent, it is handed forward",
    "audience": "general",
    "beats": [
        {"id": "hook", "function": "hook", "seconds": 3.0,
         "idea": "You press send. Nothing leaves your room."},
        {"id": "question", "function": "question", "seconds": 3.5,
         "idea": "So where does the message actually go?"},
        {"id": "parts", "function": "mechanism", "seconds": 5.0,
         "idea": "It is cut into packets and handed to a router."},
        {"id": "path", "function": "scale", "seconds": 5.0,
         "idea": "Every hop is a city, and the path changes every second."},
        {"id": "evidence", "function": "evidence", "seconds": 4.0,
         "idea": "A traceroute is the receipt."},
        {"id": "risk", "function": "risk", "seconds": 4.0,
         "idea": "Packets get lost; the system assumes that."},
        {"id": "resolve", "function": "resolution", "seconds": 4.0,
         "idea": "Reassembly is the miracle, not transmission."},
    ],
}


def run_all(out_dir: Path) -> dict:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    from . import synth
    clip = out / "synth_groundtruth.mp4"
    truth_path = out / "synth_truth.json"
    synth.build(str(clip), str(truth_path))
    truth = json.loads(truth_path.read_text())
    graph = A.analyze(str(clip), verbose=False)

    rec = score_reconstruction(truth, graph)
    exp = score_explanation(graph)

    bank = techbank.load_bank()
    caps = techbank.load_capabilities()
    tr = score_transfer(TRANSFER_BRIEF, bank, caps)
    nov = score_innovation(tr["plan"], [["kinetic_typography", "spatial_scale_transition",
                                         "exploded_view", "map_to_terrain", "sound_bridge"]])

    checks = {
        "reconstruction": {**rec, "ok": rec["f1"] >= 0.85 and rec["camera_accuracy"] >= 0.7
                           and rec["transition_accuracy"] >= 0.6},
        "explanation": {**exp, "ok": exp["answerable_rate"] >= 0.7},
        "transfer": {k: v for k, v in tr.items() if k != "plan"},
        "innovation": nov,
    }
    checks["transfer"]["ok"] = tr["ok"]
    passed = all(c["ok"] for c in checks.values())

    (out / "shot_event_graph.json").write_text(json.dumps(graph, indent=2)[:2000000], encoding="utf-8")
    (out / "plan.json").write_text(json.dumps(tr["plan"], indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "schema": "refintel-scorecard/1",
        "checks": checks,
        "passed": passed,
        "grade": ("A" if passed and rec["f1"] > 0.95 else "B" if passed else "F"),
    }
