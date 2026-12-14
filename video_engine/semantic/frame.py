"""Compose one frame of a word-locked scene."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from video_engine.collage import board as B
from video_engine.semantic import render as R
from video_engine.voxreels import overlay as VOX

PORTRAIT = "image-search/pablo-escobar-black-and-white-photograph-1.jpg"


def draw_scene(scene: R.Scene, t: float, plate: Image.Image, width: int, height: int,
               portrait: str | None = PORTRAIT) -> Image.Image:
    frame = plate.convert("RGBA")
    draw = ImageDraw.Draw(frame, "RGBA")
    panel_w = int(width * 0.37)

    # ---- the slate: a dark panel the object lives on, so the frame has weight
    draw.rectangle([0, 0, panel_w, height], fill=(26, 23, 20, 255))
    draw.rectangle([panel_w, 0, panel_w + 3, height], fill=R.GOLD + (255,))

    # ---- header rail
    head = R._face(height * 0.021, 600)
    draw.text((width * 0.045, height * 0.018), VOX.display_text(f"ملفات ميدلين · 0{scene.index + 1} / 0{scene.total}"),
              font=head, fill=R.CREAM + (235,))
    draw.text((width - width * 0.045, height * 0.018), f"{t:05.2f}s",
              font=R._face(height * 0.021, 700, R.MONO), fill=R.GOLD + (230,), anchor="ra")

    # ---- the word ribbon: the whole sentence on one line, lit as it is spoken
    ribbon = R._face(height * 0.028, 600)
    band = (panel_w + 6, height * 0.042, width, height * 0.082)
    draw.rectangle(band, fill=(214, 203, 182, 110))
    cursor = width - width * 0.045
    for word in scene.words:
        shaped = VOX.display_text(word.text)
        advance = ribbon.getlength(shaped)
        if cursor - advance < panel_w + height * 0.02:   # never spill onto the slate
            break
        lit = 1.0 if t >= word.start else 0.16
        draw.text((cursor - advance, band[1] + height * 0.006), shaped, font=ribbon,
                  fill=R.INK + (int(255 * lit * 0.9),))
        cursor -= advance + height * 0.014

    # ---- the object, driven by the same word clock
    zone = (int(width * 0.035), int(height * 0.20), panel_w - int(width * 0.035), int(height * 0.66))
    if scene.key == "number" and scene.target:
        R._draw_number(draw, scene, t, zone)
    elif scene.key == "place":
        R._draw_place(draw, scene, t, zone)
    elif scene.key == "money":
        R._draw_money(draw, scene, t, zone)
    elif scene.key == "chronology":
        R._draw_timeline(draw, scene, t, zone)
    if portrait and Path(portrait).exists():
        _portrait(frame, scene, t, width, height, portrait)

    # ---- the sentence, word by word, in the lower right block
    face = R._face(scene.face_size)
    for line, boxes in scene.length:
        for word, box in zip(line, boxes):
            age = np.clip((t - word.start) / 0.18, 0.0, 1.0)
            if age <= 0:
                continue
            shaped = VOX.display_text(word.text)
            offset = (1 - age) * 12
            draw.text((box[0], box[1] + offset), shaped, font=face, fill=R.INK + (int(255 * age),))
            if word.index < len(scene.marks) and scene.marks[word.index] and t >= word.start + 0.05:
                progress = min(1.0, (t - word.start - 0.05) / 0.28)
                VOX.marker_stroke(draw, (box[0], box[1] - 4, box[2], box[3] - 4), word.text,
                                  int(t * 30), progress, _ScaleProxy(height))
    return frame.convert("RGB")


def _portrait(frame: Image.Image, scene: R.Scene, t: float, width: int, height: int, path: str) -> None:
    """A dimmed print of the man on the slate; it only lights when his name is spoken."""
    word = next((w for w in scene.words if any(token in w.text for token in ("إسكوبار", "بابلو"))), None)
    lit = 0.30 if word is None else 0.30 + 0.45 * max(0.0, min(1.0, (t - word.start) / 0.6))
    image = Image.open(path).convert("RGB")
    target_h = int(height * 0.36)
    target_w = int(image.size[0] * target_h / image.size[1])
    image = image.resize((target_w, target_h), Image.LANCZOS)
    image = B.halftone(image, cell=3, strength=0.5).convert("RGBA")
    alpha = image.split()[-1].point(lambda value: int(value * lit * 0.7))
    image.putalpha(alpha)
    frame.alpha_composite(image, (int(width * 0.19), int(height * 0.62)))


class _ScaleProxy:
    """marker_stroke wants a Scale; the scene is already in pixels."""

    def __init__(self, height: int):
        self.s = height / 1080.0
        self.height = height

    def px(self, value: float) -> int:
        return int(round(value * self.s))


def _person(draw: ImageDraw.ImageDraw, scene: R.Scene, t: float, zone, portrait: str | None,
            frame: Image.Image) -> None:
    word = next((w for w in scene.words if any(token in w.text for token in ("إسكوبار", "بابلو"))), None)
    label = R._face(zone[3] * 0.09, 700)
    if word is None or t < word.start:
        draw.text((zone[0], zone[3]), VOX.display_text("شخص"), font=label, fill=(70, 60, 50, 160))
        return
    if not portrait or not Path(portrait).exists():
        return
    age = np.clip((t - word.start) / 0.45, 0.0, 1.0)
    image = Image.open(portrait).convert("RGB")
    target_h = int(zone[3] * (0.7 + 0.3 * age))
    target_w = int(image.size[0] * target_h / image.size[1])
    image = image.resize((target_w, target_h), Image.LANCZOS)
    image = B.halftone(image, cell=3, strength=0.42).convert("RGBA")
    alpha = image.split()[-1].point(lambda value: int(value * age))
    image.putalpha(alpha)
    frame.alpha_composite(image, (zone[0], zone[3] - image.size[1]))
    draw.rectangle([zone[0], zone[3], zone[0] + target_w, zone[3] + 3], fill=R.RED + (int(220 * age),))


def finish(frame: Image.Image, index: int) -> np.ndarray:
    return B.print_finish(np.asarray(frame), grain=3.2, vignette=0.34, register=0.4, seed=index)


