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
    render.add_argument("--backend", choices=("raster", "mitsuba"), default="raster",
                        help="raster = shadow-mapped scene renderer (seconds/frame); "
                             "mitsuba = CPU path tracer (physically correct, ~50x slower)")
    render.add_argument("--spp", type=int, default=16, help="samples per pixel (mitsuba only)")
    render.add_argument("--exposure", type=float, default=None,
                        help="multiply the scene exposure; the two backends have separate "
                             "photometric scales until their light models are calibrated")
    sub.add_parser("probe", help="report renderer availability")
    args = parser.parse_args(argv)

    if args.command == "probe":
        import json
        print(json.dumps(probe(), indent=2))
        return 0

    spec = SceneSpec.load(args.scene)
    if args.scale != 1.0 and args.backend == "raster":
        spec.width = max(16, int(round(spec.width * args.scale / 2)) * 2)
        spec.height = max(16, int(round(spec.height * args.scale / 2)) * 2)
    if args.exposure is not None:
        spec.exposure = float(spec.exposure) * float(args.exposure)
    destination = args.out or f"out/{Path(args.scene).stem}.mp4"
    if args.backend == "mitsuba":
        from . import mitsuba_backend
        report = mitsuba_backend.available()
        if not report.get("ok"):
            raise SystemExit(f"mitsuba backend unavailable: {report.get('error') or report}")
        result = mitsuba_backend.render_scene(spec, destination, spp=args.spp, audio=args.audio,
                                              log=print, max_frames=args.frames, scale=args.scale)
    else:
        result = render_scene(spec, destination, audio=args.audio, log=print, max_frames=args.frames)
    print(result if isinstance(result, str) else result.get("path", result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
