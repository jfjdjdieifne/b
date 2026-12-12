"""
theme.py — the look of every explainer film.

One place for colour, type and motion curves.  Change this file and every film
made with the engine changes with it.

Board space
-----------
All layout is done on a 16 x 9 "board" in Blender units, origin at the centre.
The camera sits on the +Z axis, so x runs left->right and y runs bottom->top.
At 1920x1080 one board unit is 120 px.
"""
from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # studio/
ASSETS = ROOT / "assets"
FONT_BOLD = str(ASSETS / "fonts" / "DejaVuSans-Bold.ttf")
FONT_REG = str(ASSETS / "fonts" / "DejaVuSans.ttf")

BOARD_W, BOARD_H = 16.0, 9.0
MARGIN = 1.15
PX = 120.0                                          # px per board unit at 1080p

# ---------------------------------------------------------------- palettes
PALETTES = {
    "ink": {                       # default: dark, cinematic, high contrast
        "bg_top": "#0B0F17",
        "bg_bottom": "#05070C",
        "ink": "#F4F7FB",
        "dim": "#8C97A8",
        "accent": "#FFB03A",       # amber
        "accent2": "#3FE0D0",      # cyan
        "accent3": "#FF5C6C",      # coral
        "accent4": "#8C7BFF",      # violet
        "panel": "#141A25",
        "panel2": "#1B2432",
    },
    "paper": {                     # light "board" look for tutorials
        "bg_top": "#F4F1EA",
        "bg_bottom": "#E4DFD3",
        "ink": "#12161C",
        "dim": "#5E6673",
        "accent": "#E4572E",
        "accent2": "#1B6CA8",
        "accent3": "#2A9D8F",
        "accent4": "#7A5C9E",
        "panel": "#FFFFFF",
        "panel2": "#EFEAE0",
    },
}

# ---------------------------------------------------------------- type scale
SIZE = {
    "kicker": 0.22,
    "headline": 1.06,
    "headline_sm": 0.78,
    "sub": 0.34,
    "body": 0.30,
    "label": 0.24,
    "micro": 0.19,
    "number": 1.55,
    "number_sm": 0.82,
}

TRACK_KICKER = 0.22        # letter spacing applied by inserting thin spaces


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgb(h: str) -> tuple[float, float, float]:
    """Hex is authored in sRGB; Blender wants linear, so convert."""
    h = h.lstrip("#")
    return tuple(_srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


def palette(name: str = "ink", overrides: dict | None = None) -> dict:
    p = dict(PALETTES.get(name, PALETTES["ink"]))
    if overrides:
        p.update(overrides)
    return {k: (hex_to_rgb(v) if isinstance(v, str) and v.startswith("#") else v)
            for k, v in p.items()}


# ---------------------------------------------------------------- colour ops
def mix(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def shade(c, k):
    """k < 1 darkens toward black, k > 1 lightens toward white."""
    if k <= 1.0:
        return tuple(v * k for v in c)
    return tuple(v + (1.0 - v) * (k - 1.0) for v in c)


# ---------------------------------------------------------------- motion
def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = max(0.0, min(1.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def ease_out_back(x, s=1.35):
    x = max(0.0, min(1.0, x))
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def lerp(a, b, k):
    return a + (b - a) * k


def lerp2(a, b, k):
    return (lerp(a[0], b[0], k), lerp(a[1], b[1], k))


def frames(seconds, fps):
    return int(round(seconds * fps))
