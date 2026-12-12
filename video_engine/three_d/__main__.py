"""Command line: render a scene document to MP4 through the engine.

    python -m video_engine.three_d render examples/scenes/backbone.json \
        --out out/backbone.mp4 [--scale 0.5] [--frames 48]
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .renderer import probe, render_scene
from .spec import SceneSpec


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m video_engine.three_d")
    sub = parser.add_subparsers(dest="command", required=True)
    render = sub.add_parser("render", help="render a scene JSON to an MP4")
    render.add_argument("scene")
    render.add_argument("--out", default=None)
    render.add_argument("--scale", type=float, default=1.0, help="resolution multiplier (preview)")
    render.add_argument("--frames", type=int, default=None)
    render.add_argument("--audio", default=None)
    sub.add_parser("probe", help="report renderer availability")
    args = parser.parse_args(argv)

    if args.command == "probe":
        import json
        print(json.dumps(probe(), indent=2))
        return 0

    spec = SceneSpec.load(args.scene)
    if args.scale != 1.0:
        spec.width = max(16, int(round(spec.width * args.scale / 2)) * 2)
        spec.height = max(16, int(round(spec.height * args.scale / 2)) * 2)
    destination = args.out or f"out/{Path(args.scene).stem}.mp4"
    args_out = render_scene(spec, destination, audio=args.audio, log=print, max_frames=args.frames)
    print(args_out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
