#!/usr/bin/env python3
"""Procedural sound design for the 20-second explainer.

Every cue is placed on the same word grid the picture uses, so an audio event
can be traced to a specific narrated word in the QC report. No samples, no
network, no paid services: the bed and events are synthesised from the cue
sheet by video_engine.render.audio.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/b")
sys.path.insert(0, str(Path(__file__).parent))

from studio.increment20.render_film import (  # noqa: E402
    NARRATION, T_ADDRESS, T_APPEAR, T_CAPTURE, T_CABLE, T_HOP_A, T_HOP_B, T_HOP_C,
    T_MERGE, T_ORDER, T_RETURN, T_SERVER, T_SPLIT, T_WIPE_IN, word_time,
)
from video_engine.render.audio import Cue, mix, write_wav  # noqa: E402

DURATION = 20.0
OUT = Path(__file__).parent / "audio" / "sfx.wav"


def cue_sheet() -> list[Cue]:
    cues: list[Cue] = [Cue("bed", 0.0, DURATION, gain=0.55)]
    # ---- beat 1: composing, then the burst
    cues.append(Cue("ping", 0.62, 0.55, gain=0.22, params={"freq": 1180.0}))
    for index in range(3):
        cues.append(Cue("tick", 3.20 + index * 0.10, 0.09, gain=0.30, params={"freq": 1500.0 + index * 260.0}))
    cues.append(Cue("whoosh", T_SPLIT - 0.05, 0.75, gain=0.42, params={"low": 260.0, "high": 3400.0, "seed": 7}))
    cues.append(Cue("tick", T_SPLIT + 0.05, 0.08, gain=0.34, params={"freq": 2200.0}))
    # ---- beat 2: the packet is inspected
    cues.append(Cue("subdrop", T_CAPTURE - 0.15, 0.55, gain=0.26, params={"from": 180.0, "to": 70.0}))
    cues.append(Cue("tick", T_ADDRESS - 0.10, 0.08, gain=0.28, params={"freq": 1900.0}))
    cues.append(Cue("ping", T_ADDRESS + 0.05, 0.5, gain=0.20, params={"freq": 1320.0}))
    # ---- beat 3: routers and hops
    cues.append(Cue("whoosh", T_WIPE_IN - 0.02, 0.95, gain=0.40, params={"low": 320.0, "high": 3600.0, "seed": 12}))
    for start, freq in ((T_HOP_A + 0.02, 1500.0), (T_HOP_B + 0.02, 1750.0), (T_HOP_C + 0.02, 2000.0)):
        cues.append(Cue("tick", start, 0.07, gain=0.30, params={"freq": freq}))
    cues.append(Cue("ping", T_HOP_C + 0.12, 0.45, gain=0.16, params={"freq": 980.0}))
    # ---- beat 4: route and arrival at the server
    cues.append(Cue("whoosh", 11.55, 0.9, gain=0.24, params={"low": 240.0, "high": 2600.0, "seed": 21}))
    cues.append(Cue("subdrop", 11.62, 0.7, gain=0.22, params={"from": 150.0, "to": 52.0}))
    cues.append(Cue("chirp", T_CABLE - 0.15, 1.6, gain=0.16, params={"from": 420.0, "to": 1900.0}))
    cues.append(Cue("ping", T_SERVER + 0.02, 0.6, gain=0.24, params={"freq": 880.0}))
    # ---- beat 5: occlusion, merge, return, arrival
    cues.append(Cue("whoosh", 15.12, 0.95, gain=0.40, params={"low": 300.0, "high": 3200.0, "seed": 33}))
    cues.append(Cue("chime", 15.62, 1.4, gain=0.20, params={"freqs": [660.0, 880.0, 1320.0]}))
    cues.append(Cue("tick", T_MERGE - 0.12, 0.08, gain=0.26, params={"freq": 1900.0}))
    cues.append(Cue("tick", T_MERGE + 0.02, 0.08, gain=0.26, params={"freq": 2100.0}))
    cues.append(Cue("tick", T_MERGE + 0.10, 0.08, gain=0.26, params={"freq": 2300.0}))
    cues.append(Cue("whoosh", T_APPEAR - 0.25, 0.7, gain=0.26, params={"low": 400.0, "high": 2400.0, "seed": 41}))
    cues.append(Cue("ping", T_APPEAR + 0.02, 0.7, gain=0.30, params={"freq": 1046.0}))
    cues.append(Cue("chime", T_APPEAR + 0.05, 1.2, gain=0.20, params={"freqs": [880.0, 1174.7, 1568.0]}))
    for index in range(3):
        cues.append(Cue("tick", T_ORDER + 0.05 + index * 0.12, 0.07, gain=0.22, params={"freq": 1600.0 + index * 180.0}))
    cues.append(Cue("chime", 19.55, 1.6, gain=0.16, params={"freqs": [523.25, 659.25, 783.99]}))
    return cues


def main() -> None:
    cues = cue_sheet()
    samples = mix(cues, DURATION)
    write_wav(OUT, samples)
    rows = [
        {
            "index": index,
            "kind": cue.kind,
            "start_s": round(cue.start, 3),
            "duration_s": round(cue.duration, 3),
            "gain": cue.gain,
            "params": cue.params,
        }
        for index, cue in enumerate(cues)
    ]
    payload = {
        "format": "wav",
        "sample_rate": 48000,
        "channels": 2,
        "duration_s": DURATION,
        "events": rows,
        "word_anchors": {
            "split": round(T_SPLIT, 3),
            "capture": round(T_CAPTURE, 3),
            "address": round(T_ADDRESS, 3),
            "wipe": round(T_WIPE_IN, 3),
            "cable": round(T_CABLE, 3),
            "server": round(T_SERVER, 3),
            "merge": round(T_MERGE, 3),
            "appear": round(T_APPEAR, 3),
            "order": round(T_ORDER, 3),
        },
    }
    (Path(__file__).parent / "audio" / "cue_sheet.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, {len(cues)} cues)")


if __name__ == "__main__":
    main()
