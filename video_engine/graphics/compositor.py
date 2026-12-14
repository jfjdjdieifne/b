"""Frame compositor: deterministic 2D motion graphics without a browser.

The repository's 2D renderer needs Playwright + Chromium, which are absent on
this machine. This module is the honest fallback: draw frames with Pillow,
composite in numpy, and pipe RGB24 straight into ffmpeg. It is *not* a
replacement for Three.js — it does typography, diagrams, charts, maps-as-shapes
and camera-like moves over flat layers. It cannot render 3D geometry.

Everything is deterministic: the same plan renders identical frames.
"""
from __future__ import annotations

import math
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
FONT_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"
FONT_REGULAR = FONT_DIR / "DejaVuSans.ttf"
FONT_MONO = FONT_DIR / "DejaVuSansMono.ttf"

RGB = tuple[int, int, int]


# ---------------------------------------------------------------------------
# maths
# ---------------------------------------------------------------------------

def clamp01(value: float) -> float:
    return 0.0 if value < 0.0 else 1.0 if value > 1.0 else value


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def mix(a: RGB, b: RGB, t: float) -> RGB:
    t = clamp01(t)
    return tuple(int(round(lerp(a[i], b[i], t))) for i in range(3))  # type: ignore[return-value]


def window(t: float, start: float, end: float, fade: float = 0.35) -> float:
    """Alpha envelope for an element that lives between two timestamps."""
    if t < start or t > end:
        return 0.0
    return clamp01(min((t - start) / fade, (end - t) / fade, 1.0))


# ---------------------------------------------------------------------------
# canvas
# ---------------------------------------------------------------------------

@dataclass
class Palette:
    background_top: RGB = (6, 9, 16)
    background_bottom: RGB = (13, 21, 36)
    ink: RGB = (242, 246, 252)
    muted: RGB = (139, 158, 186)
    accent: RGB = (79, 209, 255)
    warm: RGB = (255, 179, 71)
    line: RGB = (38, 54, 80)


class Canvas:
    """A supersampled RGB layer with antialiased drawing helpers."""

    def __init__(self, width: int = 1920, height: int = 1080, supersample: float = 1.5) -> None:
        self.width = width
        self.height = height
        self.scale = supersample
        self.image = Image.new("RGB", (int(width * supersample), int(height * supersample)), (0, 0, 0))
        self.draw = ImageDraw.Draw(self.image, "RGBA")
        self._fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}

    # -- helpers -----------------------------------------------------------
    def _p(self, value: float) -> int:
        return int(round(value * self.scale))

    def font(self, size: float, path: Path | str = FONT_BOLD) -> ImageFont.FreeTypeFont:
        key = (str(path), int(size * self.scale))
        if key not in self._fonts:
            self._fonts[key] = ImageFont.truetype(str(path), key[1])
        return self._fonts[key]

    # -- paint -------------------------------------------------------------
    def vertical_gradient(self, top: RGB, bottom: RGB) -> "Canvas":
        height = self.image.height
        ramp = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
        top_arr = np.array(top, dtype=np.float32)
        bottom_arr = np.array(bottom, dtype=np.float32)
        column = top_arr + (bottom_arr - top_arr) * ramp          # (h, 3)
        plate = np.repeat(column[:, None, :], self.image.width, axis=1).astype(np.uint8)
        self.image = Image.fromarray(plate, "RGB")
        self.draw = ImageDraw.Draw(self.image, "RGBA")
        return self

    def vignette(self, strength: float = 0.45) -> "Canvas":
        w, h = self.image.size
        ys = np.linspace(-1, 1, h, dtype=np.float32)[:, None]
        xs = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
        radius = np.sqrt(xs ** 2 + ys ** 2)
        mask = np.clip((radius - 0.55) / 0.85, 0.0, 1.0) * strength
        overlay = Image.fromarray((mask * 255).astype(np.uint8), "L")
        dark = Image.new("RGB", self.image.size, (0, 0, 0))
        self.image = Image.composite(Image.blend(self.image, dark, 1.0), self.image, overlay)
        self.draw = ImageDraw.Draw(self.image, "RGBA")
        return self

    def glow(self, cx: float, cy: float, radius: float, colour: RGB, intensity: float = 0.55) -> "Canvas":
        if intensity <= 0 or radius <= 0:
            return self
        size = self._p(radius * 2)
        if size < 2:
            return self
        ys = np.linspace(-1, 1, size, dtype=np.float32)[:, None]
        xs = np.linspace(-1, 1, size, dtype=np.float32)[None, :]
        falloff = np.clip(1.0 - np.sqrt(xs ** 2 + ys ** 2), 0.0, 1.0) ** 2
        alpha = (falloff * 255 * clamp01(intensity)).astype(np.uint8)
        patch = np.zeros((size, size, 4), dtype=np.uint8)
        patch[..., 0], patch[..., 1], patch[..., 2] = colour
        patch[..., 3] = alpha
        layer = Image.fromarray(patch, "RGBA")
        self.image.paste(layer, (self._p(cx - radius), self._p(cy - radius)), layer)
        self.draw = ImageDraw.Draw(self.image, "RGBA")
        return self

    def rect(self, box: Sequence[float], fill: RGB | None = None, alpha: int = 255,
             radius: float = 0.0, outline: RGB | None = None, width: float = 2.0) -> "Canvas":
        x0, y0, x1, y1 = (self._p(v) for v in box)
        fill_rgba = (*fill, alpha) if fill else None
        outline_rgba = (*outline, alpha) if outline else None
        if radius > 0:
            self.draw.rounded_rectangle((x0, y0, x1, y1), radius=self._p(radius),
                                        fill=fill_rgba, outline=outline_rgba, width=max(1, self._p(width)))
        else:
            self.draw.rectangle((x0, y0, x1, y1), fill=fill_rgba, outline=outline_rgba, width=max(1, self._p(width)))
        return self

    def circle(self, cx: float, cy: float, radius: float, fill: RGB | None = None,
               alpha: int = 255, outline: RGB | None = None, width: float = 2.0) -> "Canvas":
        box = (self._p(cx - radius), self._p(cy - radius), self._p(cx + radius), self._p(cy + radius))
        self.draw.ellipse(box, fill=(*fill, alpha) if fill else None,
                          outline=(*outline, alpha) if outline else None, width=max(1, self._p(width)))
        return self

    def line(self, points: Iterable[Sequence[float]], colour: RGB, width: float = 2.0, alpha: int = 255) -> "Canvas":
        scaled = [(self._p(x), self._p(y)) for x, y in points]
        if len(scaled) >= 2:
            self.draw.line(scaled, fill=(*colour, alpha), width=max(1, self._p(width)), joint="curve")
        return self

    def text(self, xy: Sequence[float], string: str, size: float, colour: RGB = (242, 246, 252),
             font_path: Path | str = FONT_BOLD, anchor: str = "la", alpha: int = 255,
             tracking: float = 0.0) -> "Canvas":
        font = self.font(size, font_path)
        x, y = self._p(xy[0]), self._p(xy[1])
        if tracking:
            cursor = x
            for character in string:
                self.draw.text((cursor, y), character, font=font, fill=(*colour, alpha), anchor=anchor)
                cursor += self.draw.textlength(character, font=font) + self._p(tracking)
            return self
        self.draw.text((x, y), string, font=font, fill=(*colour, alpha), anchor=anchor)
        return self

    def measure(self, string: str, size: float, font_path: Path | str = FONT_BOLD) -> tuple[float, float]:
        font = self.font(size, font_path)
        box = self.draw.textbbox((0, 0), string, font=font)
        return (box[2] - box[0]) / self.scale, (box[3] - box[1]) / self.scale

    # -- output ------------------------------------------------------------
    def frame(self) -> Image.Image:
        if self.scale == 1.0:
            return self.image
        return self.image.resize((self.width, self.height), Image.LANCZOS)

    def save(self, path: str | os.PathLike[str]) -> Path:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        self.frame().save(destination)
        return destination


# ---------------------------------------------------------------------------
# encoding
# ---------------------------------------------------------------------------

def ffmpeg_binary() -> str | None:
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:  # optional PyPI wheel, keeps this usable on machines without ffmpeg
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def probe() -> dict:
    ffmpeg = ffmpeg_binary()
    return {
        "available": bool(ffmpeg),
        "renderer": "numpy+Pillow frame compositor piped to ffmpeg",
        "checks": {
            "numpy": True,
            "pillow": True,
            "ffmpeg": ffmpeg,
            "fonts": FONT_BOLD.is_file() and FONT_REGULAR.is_file(),
        },
    }


def render_video(frame_fn: Callable[[float], Canvas], output: str | os.PathLike[str], *,
                 fps: int = 30, seconds: float = 10.0, width: int = 1920, height: int = 1080,
                 crf: int = 18, preset: str = "medium", audio: str | None = None,
                 log: Callable[[str], None] | None = None) -> dict:
    """Render ``frame_fn(t)`` for ``seconds`` and encode with ffmpeg.

    Frames are piped as raw RGB24 so no intermediate files are written.
    """
    ffmpeg = ffmpeg_binary()
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not available (install ffmpeg or imageio-ffmpeg)")
    total = int(round(fps * seconds))
    if total <= 0:
        raise ValueError("duration must be positive")
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)

    argv = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(fps),
            "-i", "pipe:0"]
    if audio:
        argv += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    argv += ["-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(destination)]

    process = subprocess.Popen(argv, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdin is not None
    try:
        for index in range(total):
            t = index / fps
            frame = frame_fn(t).frame()
            if frame.size != (width, height):
                frame = frame.resize((width, height), Image.LANCZOS)
            if log and index % max(1, total // 10) == 0:
                log(f"frame {index}/{total} t={t:.2f}s")
            process.stdin.write(frame.tobytes())
        process.stdin.close()
    finally:
        stderr = process.stderr.read().decode("utf-8", "replace") if process.stderr else ""
        code = process.wait()
    if code != 0:
        raise RuntimeError(f"ffmpeg failed ({code}): {stderr[-2000:]}")
    size = destination.stat().st_size if destination.exists() else 0
    return {"output": str(destination), "frames": total, "fps": fps, "seconds": total / fps,
            "width": width, "height": height, "bytes": size}
