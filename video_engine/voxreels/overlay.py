"""Texture, text and mark primitives, ported from the vox-styled-reels components.

Each function names the component it reproduces. The behaviour matters as much as
the numbers: the paper mottle is *static* and multiply-blended, the grain *boils*
at 10 fps and is overlay-blended, the marker underline jitters on the same boil
grid, and the whole frame carries an imperceptible 1.015 push-in.
"""
from __future__ import annotations

import hashlib

import arabic_reshaper
import numpy as np
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont

from . import theme as T

FONT_DIR = "Video Engine/01-engines/gold-explainer/gold/projects/ww1_v2_1_full_rebuild/source/assets/fonts"
ARABIC_FONT = f"{FONT_DIR}/NotoKufiArabic-Var.ttf"
SERIF_FONT = f"{FONT_DIR}/PlayfairDisplay-Variable.ttf"


def _hash(*parts) -> float:
    """Deterministic 0..1 from the same ingredients Remotion's `random()` takes."""
    digest = hashlib.blake2s("|".join(str(part) for part in parts).encode()).digest()
    return int.from_bytes(digest[:4], "big") / 2 ** 32


def _value_noise(width: int, height: int, res_x: int, res_y: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    grid = rng.random((max(2, res_y), max(2, res_x))).astype(np.float32)
    image = Image.fromarray((grid * 255).astype(np.uint8), "L").resize((width, height), Image.BICUBIC)
    return np.asarray(image, dtype=np.float32) / 255.0


def _turbulence(width: int, height: int, freq: tuple[float, float], octaves: int, seed: int) -> np.ndarray:
    """fractalNoise: octaves of value noise at doubling frequency, summed."""
    total = np.zeros((height, width), dtype=np.float32)
    amplitude = 1.0
    norm = 0.0
    for index in range(octaves):
        fx, fy = freq[0] * 2 ** index, freq[1] * 2 ** index
        total += amplitude * _value_noise(width, height, max(2, int(fx * width) or 2),
                                          max(2, int(fy * height) or 2), seed + index * 131)
        norm += amplitude
        amplitude *= 0.5
    return total / norm


# --------------------------------------------------------------------------- textures
def paper_texture(width: int, height: int, scale: T.Scale) -> np.ndarray:
    """PaperTexture.tsx: static low-frequency mottle, multiply, opacity 0.06."""
    noise = _turbulence(width, height, T.PAPER["base_frequency"], T.PAPER["octaves"], T.PAPER["seed"])
    return 1.0 - T.PAPER["opacity"] + T.PAPER["opacity"] * 2.0 * noise


def grain_overlay(frame_index: int, width: int, height: int) -> np.ndarray:
    """GrainOverlay.tsx: seeds on `frame % 100`, overlay blend at 0.06."""
    boil = (frame_index // max(1, T.FPS // T.GRAIN["boil_fps"])) % 100
    noise = _turbulence(width, height, (T.GRAIN["base_frequency"],) * 2, T.GRAIN["octaves"], boil + 3)
    return noise


def overlay_blend(base: np.ndarray, grey: np.ndarray, opacity: float) -> np.ndarray:
    """CSS mix-blend-mode: overlay of a grey screen onto the base, at `opacity`."""
    g = grey[..., None]
    over = np.where(base < 0.5, 2.0 * base * g, 1.0 - 2.0 * (1.0 - base) * (1.0 - g))
    return base * (1.0 - opacity) + over * opacity


def vignette_mask(width: int, height: int) -> np.ndarray:
    """Vignette.tsx: radial gradient, transparent to 48 %, rgb(17,17,17) @ 0.18 at the edge."""
    ys = (np.arange(height) - height / 2) / (height / 2)
    xs = (np.arange(width) - width / 2) / (width / 2)
    radius = np.sqrt(xs[None, :] ** 2 + ys[:, None] ** 2)
    t = np.clip((radius - T.VIGNETTE["clear_until"]) / (1.0 - T.VIGNETTE["clear_until"]), 0, 1)
    return (T.VIGNETTE["opacity"] * t ** 1.6).astype(np.float32)


def grid_dots(draw: ImageDraw.ImageDraw, width: int, height: int, scale: T.Scale) -> None:
    """GridBackground.tsx: a 40 px lattice of dots, 45 % of them drawn."""
    step = max(1, scale.px(T.GRID["size"]))
    for gx in range(0, width, step):
        for gy in range(0, height, step):
            if _hash("dot", gx, gy) > T.GRID["chance"]:
                continue
            radius = scale.s * (T.GRID["dot_min"] + (T.GRID["dot_max"] - T.GRID["dot_min"]) * _hash("r", gx, gy))
            draw.ellipse([gx - radius, gy - radius, gx + radius, gy + radius], fill=T.GRID["dot_color"])


# --------------------------------------------------------------------------- type
def font(size: float, weight: int = 800, family: str = ARABIC_FONT) -> ImageFont.FreeTypeFont:
    face = ImageFont.truetype(family, max(8, int(round(size))))
    try:
        face.set_variation_by_axes([weight])
    except Exception:  # pragma: no cover - static faces have no axes
        pass
    return face


def display_text(text: str) -> str:
    """Shape and order Arabic for Pillow, which has no raqm in this image."""
    return get_display(arabic_reshaper.reshape(text))


def wrap_words(words: list[str], face: ImageFont.FreeTypeFont, max_width: float,
               space: float) -> list[list[str]]:
    """Wrap Arabic in logical order; each line is shaped when it is drawn."""
    lines, line, width = [], [], 0.0
    for word in words:
        advance = face.getlength(display_text(word))
        candidate = width + (space if line else 0.0) + advance
        if line and candidate > max_width:
            lines.append(line)
            line, width = [word], advance
        else:
            line.append(word)
            width = candidate
    if line:
        lines.append(line)
    return lines


def draw_line_rtl(draw: ImageDraw.ImageDraw, line: list[str], face: ImageFont.FreeTypeFont,
                  right: float, top: float, fill, opacity: float = 1.0,
                  per_word=None) -> list[tuple[str, tuple[float, float, float]]]:
    """Draw one logical line right-to-left, returning each word's box (for markers)."""
    space = face.getlength(" ") or face.size * 0.25
    cursor = right
    boxes = []
    for word in reversed(line):
        shaped = display_text(word)
        advance = face.getlength(shaped)
        alpha = 1.0 if per_word is None else per_word(word)
        if alpha > 0.02:
            colour = tuple(int(channel) for channel in fill) + (int(255 * opacity * alpha),)
            draw.text((cursor - advance, top), shaped, font=face, fill=colour)
        boxes.append((word, (cursor - advance, top, cursor, top + face.size * 1.4)))
        cursor -= advance + space
    return boxes


# --------------------------------------------------------------------------- marks
def marker_stroke(draw: ImageDraw.ImageDraw, box: tuple[float, float, float, float],
                  text: str, frame_index: int, draw_progress: float, scale: T.Scale) -> None:
    """MarkerText.tsx: wobbly felt-tip underline, boiling at 10 fps, clipped by progress."""
    if draw_progress <= 0:
        return
    left, top, right, bottom = box
    width = right - left
    boil = int((frame_index / T.FPS) * T.MARKER["boil_fps"])
    height = bottom - top
    points = []
    segments = T.MARKER["segments"]
    for index in range(segments + 1):
        t = index / segments
        overshoot = (-T.MARKER["overshoot_pct"] if index == 0 else
                     T.MARKER["overshoot_pct"] if index == segments else 0.0)
        wobble = (_hash("marker", text, boil, index) - 0.5) * 2 * scale.s * T.MARKER["wobble_px"]
        bow = np.sin(np.pi * t) * scale.s * T.MARKER["sag_px"]
        points.append((left + (t * 100 + overshoot) / 100.0 * width, top + height + bow + wobble))
    limit = left + width * draw_progress
    for index in range(1, len(points)):
        a, b = points[index - 1], points[index]
        if a[0] >= limit:
            break
        end = (min(b[0], limit), b[1] if b[0] <= limit else a[1] + (b[1] - a[1]) * 0.0)
        draw.line([a, end], fill=T.COLORS["marker"], width=max(2, scale.px(T.MARKER["stroke_width"])),
                  joint="curve")


def scramble(text: str, frame_index: int) -> str:
    """Outro.tsx scrambleText: random glyphs resolve left to right over 14 frames."""
    out = []
    for index, char in enumerate(text):
        settled = index / max(1, len(text)) * T.SCRAMBLE["duration_frames"]
        if frame_index >= settled + 4 or char == " ":
            out.append(char)
        else:
            pick = int(_hash("scramble", frame_index, index) * len(T.SCRAMBLE["charset"]))
            out.append(T.SCRAMBLE["charset"][pick])
    return "".join(out)


def push_in(image: Image.Image, progress: float) -> Image.Image:
    """camera.pushInScale 1.015 across the whole film, scaled from the centre."""
    scale = 1.0 + (T.CAMERA["push_in_scale"] - 1.0) * max(0.0, min(1.0, progress))
    if scale <= 1.0:
        return image
    width, height = image.size
    crop_w, crop_h = width / scale, height / scale
    left, top = (width - crop_w) / 2, (height - crop_h) / 2
    return image.crop((int(left), int(top), int(left + crop_w), int(top + crop_h))).resize((width, height), Image.LANCZOS)
