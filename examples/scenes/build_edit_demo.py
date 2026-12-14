"""Build the edit demo: three shots of one world, junctions compiled from evidence.

    python3 examples/scenes/build_edit_demo.py --scale 0.3

Shot 1 and shot 2 are two halves of one continuous camera move (a camera
handoff), shot 3 is a different framing of the same subject (a subject-driven
match). The junctions are not chosen here — `video_engine.sequence.edit` measures
the boundary frames and decides, and the reasons are written next to the film.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from video_engine.sequence import edit  # noqa: E402
from video_engine.three_d.raster import render_frame  # noqa: E402
from video_engine.three_d.spec import CameraSpec, Keyframe, SceneSpec  # noqa: E402

SCENE = ROOT / "examples" / "scenes" / "backbone.json"


CACHE = ROOT / "out" / "edit_cache"


def render_run(spec: SceneSpec, *, fps: int, seconds: float, t_offset: float = 0.0, label: str = "",
               fresh: bool = False):
    """Render `seconds` of a scene into a list of uint8 RGB frames (cached on disk).

    Re-rendering a shot only because the *edit* changed is the sort of waste that
    stops a film being iterated on, so the pixels are cached next to the output.
    """
    key = f"{label}_{spec.width}x{spec.height}_{seconds:.2f}s_{t_offset:.2f}_{spec.samples}"
    cached = CACHE / f"{key}.npz"
    if cached.is_file() and not fresh:
        stack = np.load(cached)["frames"]
        print(f"  {label}: {len(stack)} frames from cache", flush=True)
        return [frame for frame in stack]
    frames = []
    total = int(round(seconds * fps))
    for index in range(total):
        t = t_offset + index / fps
        frame = render_frame(spec, t, jitter=spec.samples)
        frames.append((np.clip(frame.colour, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8))
        if index % 12 == 0:
            print(f"  {label} {index + 1}/{total}", flush=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cached, frames=np.stack(frames))
    return frames


def close_up(spec: SceneSpec, target: tuple[float, float, float], position: tuple[float, float, float],
             fov: float) -> SceneSpec:
    """A second, static framing of the same world (the same set, a new angle)."""
    import copy
    clone = copy.deepcopy(spec)
    clone.duration = 1.0
    clone.camera = CameraSpec(position=position, target=target, fov=fov, keys=[],
                              shake_amplitude=0.0, shake_frequency=0.6)
    return clone


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scale", type=float, default=0.3)
    parser.add_argument("--fresh", action="store_true", help="ignore the frame cache")
    parser.add_argument("--out", default=str(ROOT / "out" / "edit_demo.mp4"))
    args = parser.parse_args()

    spec = SceneSpec.load(SCENE)
    spec.width = max(16, int(round(spec.width * args.scale / 2)) * 2)
    spec.height = max(16, int(round(spec.height * args.scale / 2)) * 2)
    spec.samples = 2
    print(f"resolution {spec.width}x{spec.height}", flush=True)

    started = time.time()
    continuous = render_run(spec, fps=spec.fps, seconds=spec.duration, label="handoff", fresh=args.fresh)
    # Out-points are an editorial decision, not the render's: the move ends by
    # flying into the glow, and a frame of blown-out white is not an out-point.
    # The handoff is taken at 2.0 s and the push ends at 4.5 s, while the subject
    # is still a legible object.
    handoff = int(round(2.0 * spec.fps))
    out_point = int(round(4.5 * spec.fps))

    subject = (0.0, 2.2, -2.2)
    close = close_up(spec, target=subject, position=(0.9, 2.35, 0.35), fov=34.0)
    detailed = render_run(close, fps=spec.fps, seconds=1.0, label="close", fresh=args.fresh)

    shots = [
        edit.ShotRender(name="arcade_wide", frames=continuous[:handoff], fps=spec.fps, world="arcade"),
        edit.ShotRender(name="arcade_push", frames=continuous[handoff:out_point], fps=spec.fps, world="arcade"),
        edit.ShotRender(name="core_close", frames=detailed, fps=spec.fps, world="arcade"),
    ]
    film = edit.assemble(shots, fps=spec.fps)
    report = edit.write_film(film, args.out, log=print)
    report["render_seconds"] = round(time.time() - started, 1)
    report["shot_seconds"] = [round(len(shot.frames) / spec.fps, 2) for shot in shots]
    Path(args.out).with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("output", "seconds", "bytes", "render_seconds")}, indent=2))
    for junction in film.junctions:
        print(f"{junction['from']} -> {junction['to']}: {junction['kind']} "
              f"({junction['reason'].get('rule')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
