"""Render a scene specification to an MP4, frame by frame, through ffmpeg."""
from __future__ import annotations

import subprocess
import time
from pathlib import Path
from typing import Callable

import numpy as np

from ..graphics.compositor import ffmpeg_binary
from .raster import render_frame
from .spec import SceneSpec


def probe() -> dict:
    ffmpeg = ffmpeg_binary()
    return {
        "available": bool(ffmpeg),
        "renderer": "video_engine.three_d software rasterizer (z-buffer, shadows, DOF) -> ffmpeg",
        "checks": {"numpy": True, "ffmpeg": ffmpeg},
        "limitations": [
            "no path tracing: direct lighting + one shadow map, not global illumination",
            "no skinned meshes or character animation",
            "CPU only; resolution and sample count are budget-limited",
        ],
    }


def render_scene(spec: SceneSpec, output: str | Path, *, audio: str | None = None,
                 log: Callable[[str], None] | None = None,
                 max_frames: int | None = None) -> dict:
    ffmpeg = ffmpeg_binary()
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not available")
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if spec.width % 2 or spec.height % 2:
        raise ValueError(f"h.264/yuv420p needs even dimensions, got {spec.width}x{spec.height}")

    total = int(round(spec.duration * spec.fps))
    if max_frames is not None:
        total = min(total, max_frames)
    if total <= 0:
        raise ValueError("scene duration must be positive")

    argv = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{spec.width}x{spec.height}", "-r", str(spec.fps), "-i", "pipe:0"]
    if audio:
        argv += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    argv += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(destination)]

    process = subprocess.Popen(argv, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdin is not None
    started = time.time()
    try:
        for index in range(total):
            t = index / spec.fps
            frame = render_frame(spec, t, jitter=max(1, spec.samples), shutter=0.5 / spec.fps)
            rgb = (np.clip(frame.colour, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
            process.stdin.write(rgb.tobytes())
            if log and (index % max(1, total // 8) == 0 or index == total - 1):
                log(f"frame {index + 1}/{total} t={t:.2f}s {frame.triangles} tris "
                    f"({time.time() - started:.1f}s elapsed)")
        process.stdin.close()
    finally:
        stderr = process.stderr.read().decode("utf-8", "replace") if process.stderr else ""
        code = process.wait()
    if code != 0:
        raise RuntimeError(f"ffmpeg failed ({code}): {stderr[-2000:]}")

    elapsed = time.time() - started
    size = destination.stat().st_size if destination.exists() else 0
    return {
        "output": str(destination), "frames": total, "fps": spec.fps,
        "seconds": total / spec.fps, "width": spec.width, "height": spec.height,
        "bytes": size, "render_seconds": round(elapsed, 2),
        "seconds_per_frame": round(elapsed / max(1, total), 3),
        "scene": spec.name,
    }
