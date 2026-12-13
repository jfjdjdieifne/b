"""Narration drives the clock: the five voice beats re-time the whole opening.

The vox skill's rule is that the real narration length is the master clock, not
the storyboard's guess. Each spoken beat is measured, its end becomes a beat
boundary, and the authored 6-second grid is warped onto the narration so every
visual lands on the sentence it belongs to.

    python3 examples/scenes/vo_escobar.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "examples" / "scenes"))

import build_escobar_intros as E  # noqa: E402
from imageio_ffmpeg import get_ffmpeg_exe  # noqa: E402

FFMPEG = get_ffmpeg_exe()
VO = ROOT / "out" / "vo"
OUT = ROOT / "out"
AUTHORED = (0.0, 6.0, 12.0, 18.0, 24.0, 30.0)


def duration(path: Path) -> float:
    text = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    found = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", text)
    return int(found.group(1)) * 3600 + int(found.group(2)) * 60 + float(found.group(3))


def build_track(beats: list[Path], output: Path) -> float:
    """Join the spoken beats into one track and return its length."""
    inputs = []
    for path in beats:
        inputs += ["-i", str(path)]
    filters = "".join(f"[{index}:a]" for index in range(len(beats)))
    script = f"{filters}concat=n={len(beats)}:v=0:a=1[out]"
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *inputs,
                    "-filter_complex", script, "-map", "[out]", "-c:a", "aac", "-b:a", "160k", str(output)],
                   check=True)
    return duration(output)


def main() -> int:
    beats = [VO / f"v2_{index}.mp3" for index in range(1, 6)]
    lengths = [duration(path) for path in beats]
    edges = np.cumsum([0.0] + lengths).tolist()
    track = OUT / "vo" / "escobar_vo.m4a"
    total_audio = build_track(beats, track)
    print("beat lengths", [round(value, 2) for value in lengths], "total audio", round(total_audio, 2))

    # visual length matches the narration; the authored grid is warped onto it
    total = min(total_audio, edges[-1])
    mapping_src = np.array(AUTHORED, dtype=float)
    mapping_dst = np.array(edges, dtype=float)

    def warp(real: float) -> float:
        return float(np.interp(real, mapping_dst, mapping_src))

    E.TIME_WARP = warp
    # the elements are authored on the 6-second grid; the warp moves *when* that
    # grid happens, so the lifetimes stay in authored seconds. The last beat has no
    # boundary after it and therefore never dies.
    E.BOUNDARIES = tuple(AUTHORED[1:-1])
    print("authored boundaries", E.BOUNDARIES, "narration edges", [round(value, 2) for value in edges])

    report: dict[str, object] = {"vo_seconds": round(total, 2), "beats": [round(v, 2) for v in lengths]}
    frames_by_style = {}
    for name, builder in (("vox", E.build_vox), ("talkcraft", E.build_talkcraft), ("studio", E.build_studio)):
        frames = builder(total)
        frames_by_style[name] = frames
        encoded = E.B.write_frames(frames, OUT / f"escobar_vo_{name}.mp4", fps=24, audio=str(track),
                                   log=lambda line: None)
        report[name] = encoded
        print(f"  {name}: {encoded['seconds']}s {encoded['bytes']}B")

    (OUT / "escobar_vo.json").write_text(json.dumps(report, indent=2) + "\n")
    np.savez_compressed(OUT / "vo" / "warp.npz", src=mapping_src, dst=mapping_dst)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
