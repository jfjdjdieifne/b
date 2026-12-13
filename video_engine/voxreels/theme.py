"""The visual system of `htlin222/vox-styled-reels`, re-implemented for Pillow.

Why a port: the repository is a Remotion project and Remotion needs a Chromium
that this sandbox cannot download (every browser CDN returns 000). Rather than
invent a look, this module carries the repository's own design constants — read
verbatim out of `remotion/theme.defaults.ts` and the components
`PaperTexture / GrainOverlay / Vignette / GridBackground / MarkerText /
KaraokeText / Header / ProgressBar / Outro` — and reproduces their behaviour with
numpy and Pillow. Every number below is quoted from that repository; the port
keeps their names.

Source files consulted (repository `htlin222/vox-styled-reels`, branch main):
  remotion/theme.defaults.ts   colours, fonts, grain/paper/vignette/grid/marker
  remotion/components/*.tsx    the draw order and the animation semantics
  cards/*.json                 the card schema this builder feeds
"""
from __future__ import annotations

from dataclasses import dataclass

#: theme.defaults.ts — "Bauhaus primary triad (Itten) + neutral"
COLORS = {
    "bg": (245, 242, 232),       # #F5F2E8
    "ink": (17, 17, 17),         # #111111
    "marker": (200, 48, 42),     # #C8302A
    "answer_bg": (232, 192, 24),  # #E8C018
    "header": (30, 56, 120),     # #1E3878
}
FONTS = {"title": 72, "answer": 56, "detail": 48, "header": 24}
LAYOUT = {"header_margin": 56, "content_left": 170, "detail_indent": 52,
          "title_top": 120, "answer_top": 400, "detail_band_top": 660}
GRAIN = {"opacity": 0.06, "boil_fps": 10, "base_frequency": 0.9, "octaves": 2}
PAPER = {"opacity": 0.06, "seed": 7, "base_frequency": (0.012, 0.02), "octaves": 4}
VIGNETTE = {"opacity": 0.18, "clear_until": 0.48}
GRID = {"size": 40, "dot_color": (17, 17, 17, 41), "dot_min": 1.0, "dot_max": 3.2, "chance": 0.45}
MARKER = {"boil_fps": 10, "stroke_width": 7, "segments": 9, "wobble_px": 2.4,
          "sag_px": 3.0, "overshoot_pct": 3.0, "draw_ms": 280}
PROGRESS = {"dot_size": 15, "dot_gap": 12, "font_size": 30, "wipe_frames": 5}
CAMERA = {"push_in_scale": 1.015}
TIMING = {"reveal_ms": 400, "detail_gap_ms": 300, "end_fade_frames": 30}
OUTRO = {"in_ms": 500, "grain_opacity": 0.14, "longform_size": 190}
SCRAMBLE = {"duration_frames": 14, "charset": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#%&@"}
FPS = 30

#: LongForm.tsx keeps the yellow box from shifting by pinning the answer band.
ANSWER_PAD_V, ANSWER_PAD_H = 24, 32
TITLE_LINE_HEIGHT, ANSWER_LINE_HEIGHT = 1.4, 1.25
KARAOKE_IDLE_OPACITY = 0.35


@dataclass(frozen=True)
class Scale:
    """1920×1080 is the composition's design frame; the film may render smaller."""

    width: int = 1280
    height: int = 720

    @property
    def s(self) -> float:
        return self.width / 1920.0

    def px(self, value: float) -> int:
        return int(round(value * self.s))
