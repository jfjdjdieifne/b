"""Typographic system: caption track, kickers, labels and end card.

Type is laid out on a measured grid rather than eyeballed: wrapping is computed
from real glyph advances, the caption track highlights the narration token
that is currently being spoken, and every caption sits on the same baseline
rhythm so the left column never jumps.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dataclasses import dataclass
from typing import Sequence

from PIL import Image, ImageDraw

from film_art import INK, MUTED, AMBER, rgba, with_alpha
from video_engine.render.easing import clamp01, smoothstep
from video_engine.render.shapes import circle, line
from video_engine.render.text import FontBook, draw_tracked, text_width, wrap_text

FONT_DIR = "Video Engine/01-engines/gold-explainer/gold/projects/ww1_v2_1_full_rebuild/source/assets/fonts"
_FONT_BOOK: FontBook | None = None


def fonts() -> FontBook:
    global _FONT_BOOK
    if _FONT_BOOK is None:
        _FONT_BOOK = FontBook.from_directory(FONT_DIR)
    return _FONT_BOOK


@dataclass
class CaptionLine:
    words: list
    font: object
    tracking: float


def wrap_words(words, font, max_width: float, tracking: float = 0.0) -> list[list]:
    """Wrap word objects, preserving each word's index for highlighting."""
    lines: list[list] = []
    current: list = []
    width = 0.0
    for word in words:
        word_width = text_width(word.text + " ", font, tracking)
        if current and current and width + word_width > max_width:
            lines.append(current)
            current, width = [], 0.0
        current.append(word)
        width += word_width
    if current:
        lines.append(current)
    return lines or [[]]


def draw_caption(
    draw: ImageDraw.ImageDraw,
    t: float,
    words: Sequence,
    *,
    x: float,
    y: float,
    max_width: float,
    font,
    active_index: int | None,
    alpha: float = 1.0,
    tracking: float = 0.0,
    line_gap: float = 1.2,
    scale: float = 1.0,
) -> None:
    """Draw a caption line with the current word emphasised.

    The inactive words are dimmed rather than hidden: the sentence stays
    legible as a whole, which is what makes a word-by-word track readable
    instead of a flashing subtitle.
    """
    lines = wrap_words(list(words), font, max_width, tracking)
    baseline = y
    for line in lines:
        cursor = x
        for word in line:
            is_active = active_index is not None and word.index == active_index
            fill = rgba(AMBER, alpha) if is_active else rgba((214, 222, 238), alpha * 0.52)
            width = draw_tracked(draw, (cursor * scale, baseline * scale), word.text, font, fill, tracking * scale)
            if is_active:
                draw.rectangle(
                    [cursor * scale, (baseline + font.size * 0.16) * scale,
                     (cursor + width / scale) * scale, (baseline + font.size * 0.16 + 3) * scale],
                    fill=rgba(AMBER, alpha * 0.9),
                )
            cursor += width / scale
            space = draw_tracked(draw, (cursor * scale, baseline * scale), " ", font, fill, 0.0)
            cursor += space / scale
        baseline += font.size * line_gap


def kicker(
    draw: ImageDraw.ImageDraw,
    *,
    x: float,
    y: float,
    number: str,
    title: str,
    alpha: float = 1.0,
    scale: float = 1.0,
) -> None:
    """The small editorial marker that names the current beat."""
    mono = fonts().font("IBMPlexMono-Regular", 15)
    label = f"{number} / {title}"
    width = draw_tracked(draw, (x * scale, y * scale), label, mono, rgba(MUTED, alpha), 2.4 * scale)
    line(draw, (x * scale, (y + 26) * scale), (x * scale + width + 26, (y + 26) * scale),
         rgba(AMBER, alpha * 0.55), 1, scale)
    circle(draw, (x * scale, (y + 26) * scale), 2.4 * scale, rgba(AMBER, alpha), scale=scale)


def footnote(draw: ImageDraw.ImageDraw, *, x: float, y: float, text: str,
             alpha: float = 1.0, scale: float = 1.0) -> None:
    font = fonts().font("Inter-Regular", 14)
    draw_tracked(draw, (x * scale, y * scale), text, font, rgba(MUTED, alpha * 0.85), 0.6 * scale)


def end_card(draw: ImageDraw.ImageDraw, *, x: float, y: float, alpha: float = 1.0,
             scale: float = 1.0, progress: float = 1.0) -> None:
    """Closing card: the claim, plus an honest description of the construction."""
    display = fonts().font("Inter-SemiBold", 62)
    body = fonts().font("Inter-Regular", 22)
    mono = fonts().font("IBMPlexMono-Regular", 15)
    reveal = smoothstep(clamp01(progress))
    title = "A message is a relay,\nnot a bottle thrown overboard."
    lines = title.split("\n")
    for index, heading in enumerate(lines):
        width = draw_tracked(draw, (x * scale, (y + index * 78) * scale), heading, display,
                             rgba(INK, alpha * reveal), -0.5 * scale)
    line(draw, (x * scale, (y + 2 * 78 + 22) * scale), (x * scale + 300 * reveal, (y + 2 * 78 + 22) * scale),
         rgba(AMBER, alpha * 0.8), 1, scale)
    draw_tracked(draw, (x * scale, (y + 2 * 78 + 60) * scale),
                 "Six numbered pieces, many hands, one ordered arrival.",
                 body, rgba(MUTED, alpha * reveal), 0.4 * scale)
    draw_tracked(draw, (x * scale, (y + 2 * 78 + 110) * scale),
                 "ILLUSTRATIVE RECONSTRUCTION  ·  SIMPLIFIED NETWORK, NOT TO SCALE",
                 mono, rgba(MUTED, alpha * reveal * 0.8), 2.0 * scale)
