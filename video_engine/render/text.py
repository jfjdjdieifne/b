"""Typographic layout primitives for editorial-grade title cards.

The engine draws type with PIL rather than shipping a browser, so everything
here is explicit: measured advances, optical tracking, hanging indents and a
strict baseline grid. Word-level emphasis (used for narration sync) works by
re-drawing one word in a second colour -- no raster tricks, no blur.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image, ImageDraw, ImageFont

_TOKEN = re.compile(r"\S+")


def tokenize(text: str) -> list[str]:
    """Split into whitespace-delimited tokens, preserving punctuation."""
    return _TOKEN.findall(text)


@dataclass
class Word:
    text: str
    start: int
    end: int

    @property
    def length(self) -> int:
        return self.end - self.start


@dataclass
class FontBook:
    """Cache of loaded TrueType faces keyed by (path, size)."""

    paths: dict[str, str]
    _cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = field(default_factory=dict, repr=False)

    @classmethod
    def from_directory(cls, directory: str | Path) -> "FontBook":
        folder = Path(directory)
        paths = {
            path.stem: str(path)
            for path in sorted(folder.glob("*.ttf"))
            if path.is_file()
        }
        if not paths:
            raise FileNotFoundError(f"no .ttf files in {folder}")
        return cls(paths=paths)

    def __getitem__(self, name: str) -> ImageFont.FreeTypeFont:
        if name not in self.paths:
            raise KeyError(f"unknown face {name!r}; have {sorted(self.paths)}")
        return self

    def font(self, name: str, size: int) -> ImageFont.FreeTypeFont:
        key = (name, int(size))
        if key not in self._cache:
            self._cache[key] = ImageFont.truetype(self.paths[name], int(size))
        return self._cache[key]


def text_width(text: str, font: ImageFont.FreeTypeFont, tracking: float = 0.0) -> float:
    """Advance width including letter-spacing applied to every glyph."""
    if not text:
        return 0.0
    if tracking == 0.0:
        return font.getlength(text)
    return sum(font.getlength(char) for char in text) + tracking * (len(text) - 1)


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: float, tracking: float = 0.0) -> list[str]:
    """Greedy word wrap that never splits a word and never returns an empty line."""
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if text_width(candidate, font, tracking) <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def draw_tracked(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill,
    tracking: float = 0.0,
    anchor: str = "la",
) -> float:
    """Draw text with explicit tracking; returns the advance width.

    ``anchor`` supports ``la`` (left-ascender), ``ma`` (centre) and ``ra``.
    """
    if not text:
        return 0.0
    width = text_width(text, font, tracking)
    x, y = xy
    if anchor == "ma":
        x -= width / 2.0
    elif anchor == "ra":
        x -= width
    cursor = x
    for char in text:
        draw.text((cursor, y), char, font=font, fill=fill)
        cursor += font.getlength(char) + tracking
    return width


def draw_paragraph(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill,
    *,
    max_width: float,
    line_height: float,
    tracking: float = 0.0,
    first_line_indent: float = 0.0,
    align: str = "left",
    max_lines: int | None = None,
) -> list[tuple[float, float, str]]:
    """Lay out a paragraph on a baseline grid; returns (x, baseline, line)."""
    lines = wrap_text(text, font, max_width, tracking)
    if max_lines is not None:
        lines = lines[:max_lines]
    placed: list[tuple[float, float, str]] = []
    for index, line in enumerate(lines):
        width = text_width(line, font, tracking)
        if align == "center":
            x = xy[0] + (max_width - width) / 2.0
        elif align == "right":
            x = xy[0] + max_width - width
        else:
            x = xy[0] + (first_line_indent if index == 0 else 0.0)
        baseline = xy[1] + index * line_height
        draw_tracked(draw, (x, baseline), line, font, fill, tracking)
        placed.append((x, baseline, line))
    return placed


def draw_word_runs(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    words: Sequence[tuple[str, int]],
    font: ImageFont.FreeTypeFont,
    base_fill,
    active_fill,
    active_index: int,
    tracking: float = 0.0,
) -> float:
    """Draw a sequence of (word, token_index) runs, highlighting one word.

    Used for caption tracks: the highlighted word is the current narration
    token, so the audience reads and hears the same word at the same instant.
    """
    x, y = xy
    width = 0.0
    for offset, (word, index) in enumerate(words):
        fill = active_fill if index == active_index else base_fill
        glyphs = draw_tracked(draw, (x, y), word, font, fill, tracking)
        width += glyphs
        if offset < len(words) - 1:
            space = draw_tracked(draw, (x + glyphs, y), " ", font, base_fill, 0.0)
            width += space
            x += glyphs + space
    return width


def draw_underline(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    width: float,
    *,
    thickness: float = 2.0,
    colour=None,
) -> None:
    draw.rectangle([x, y, x + width, y + thickness], fill=colour)


def tracked_caps(text: str, tracking_ratio: float, size: float) -> float:
    """Tracking for small caps labels, expressed in em."""
    return tracking_ratio * size
