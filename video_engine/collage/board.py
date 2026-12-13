"""Paper-collage compositor: a 2.5D evidence board that animates by physical rules.

The rules are taken from `yzsp-studio/vox-style-video-generator`'s SKILL.md (a
text-only skill: it ships no renderer, so its process is executed here) and three
of `Vincentwei1021/video-talkcraft`'s motion recipe cards:

* layers, not frames: background sheet → carrying paper → subject → fixers/labels;
* a parent must have entered and settled before its child starts;
* pins, tape and stamps are *last* and lock the item in place;
* routes grow from a moving nib with an explicit direction, they never fade in;
* 10–20 % punch-ins, never a floating zoom;
* transitions are paper wipes with a torn edge, not cross-fades.

Everything is drawn with numpy + Pillow into a world canvas and photographed by a
camera, so a punch-in is a real move through the layered board rather than a
resize of a flat image.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PAPER = (238, 231, 216)
INK = (26, 24, 22)
RED = (196, 55, 44)
BLUE = (28, 62, 92)
KRAFT = (196, 176, 143)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


# --------------------------------------------------------------------------- easing
def clamp01(value: float) -> float:
    return 0.0 if value < 0.0 else (1.0 if value > 1.0 else value)


def ease_out_cubic(u: float) -> float:
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def ease_in_out(u: float) -> float:
    u = clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def ease_out_back(u: float, overshoot: float = 2.2) -> float:
    """`back.out` as the talkcraft cards write it (used for pin/dot pops)."""
    u = clamp01(u)
    c1 = overshoot
    c3 = c1 + 1.0
    return 1.0 + c3 * (u - 1.0) ** 3 + c1 * (u - 1.0) ** 2


def damped_settle(u: float) -> float:
    """Slide in, overshoot once, settle: one contact bounce, as the rulebook allows."""
    u = clamp01(u)
    if u >= 1.0:
        return 1.0
    return 1.0 - np.exp(-6.0 * u) * np.cos(2.4 * np.pi * u * 0.5)


# --------------------------------------------------------------------------- materials
def paper_texture(width: int, height: int, seed: int = 3, tint: tuple[int, int, int] = PAPER) -> Image.Image:
    """Fibrous paper: low-frequency mottling plus fine grain."""
    rng = np.random.default_rng(seed)
    coarse = rng.normal(0.0, 1.0, (height // 16 + 2, width // 16 + 2)).astype(np.float32)
    coarse = np.array(Image.fromarray(((coarse - coarse.min()) / (np.ptp(coarse) + 1e-6) * 255).astype(np.uint8))
                      .resize((width, height), Image.BICUBIC), dtype=np.float32) / 255.0
    fine = rng.normal(0.0, 1.0, (height, width)).astype(np.float32)
    grain = 0.94 + 0.06 * (coarse - 0.5) + 0.02 * fine   # paper stays light, only mottled
    base = np.array(tint, dtype=np.float32)[None, None, :] * grain[..., None]
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")


def halftone(image: Image.Image, cell: int = 4, strength: float = 0.55) -> Image.Image:
    """Newspaper screen: the dot pattern the collage language uses on photos."""
    grey = image.convert("L")
    width, height = grey.size
    small = grey.resize((max(1, width // cell), max(1, height // cell)), Image.BOX)
    dots = small.resize((width, height), Image.NEAREST)
    screened = Image.blend(grey, dots, strength)
    return screened.convert("RGB")


def torn_mask(width: int, height: int, seed: int, amount: float = 0.012, edges: str = "lr") -> Image.Image:
    """Alpha mask with a torn paper edge (a random walk, not a straight cut)."""
    rng = np.random.default_rng(seed)
    mask = np.zeros((height, width), dtype=np.float32)
    step = max(2, height // 24)
    offsets = np.cumsum(rng.normal(0, amount * width / 4, height // step + 2))
    centres = np.arange(height // step + 2)
    for row in range(height):
        index = min(len(offsets) - 1, row // step)
        left = offsets[index] if "l" in edges else 0.0
        right = offsets[-index - 1] if "r" in edges else 0.0
        mask[row, max(0, int(left)): width - max(0, int(right))] = 1.0
    mask = np.array(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), dtype=np.float32) / 255.0
    return Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8), "L")


def drop_shadow(layer: Image.Image, offset: tuple[int, int] = (6, 10), blur: float = 6.0,
                opacity: float = 0.35) -> Image.Image:
    alpha = layer.split()[-1].filter(ImageFilter.GaussianBlur(blur))
    shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    shadow.putalpha(alpha.point(lambda value: int(value * opacity)))
    canvas = Image.new("RGBA", (layer.size[0] + abs(offset[0]), layer.size[1] + abs(offset[1])), (0, 0, 0, 0))
    canvas.paste(shadow, (max(0, offset[0]), max(0, offset[1])), shadow)
    canvas.paste(layer, (max(0, -offset[0]), max(0, -offset[1])), layer)
    return canvas


# --------------------------------------------------------------------------- type
_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, size)
    return _FONT_CACHE[key]


def draw_tracked(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str, fnt: ImageFont.FreeTypeFont,
                 fill, tracking: float = 0.0, reveal: float = 1.0) -> float:
    """Draw text with letter tracking and a left-to-right mask reveal (no warping)."""
    x, y = xy
    advances = [draw.textlength(char, font=fnt) + tracking for char in text]
    total = sum(advances)                      # every glyph carries its tracking
    limit = total * clamp01(reveal)
    drawn = 0.0
    for char in text:
        advance = draw.textlength(char, font=fnt) + tracking
        if drawn + advance > limit + 0.5:   # epsilon: never drop the last glyph
            break
        draw.text((x + drawn, y), char, font=fnt, fill=fill)
        drawn += advance
    return total - tracking if text else 0.0


def text_width(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, tracking: float = 0.0) -> float:
    return sum(draw.textlength(char, font=fnt) + tracking for char in text) - tracking


# --------------------------------------------------------------------------- camera
@dataclass
class Camera:
    """A camera over the board: position in world units, zoom, and rotation."""
    x: float = 0.0
    y: float = 0.0
    zoom: float = 1.0

    @classmethod
    def lerp(cls, a: "Camera", b: "Camera", u: float) -> "Camera":
        u = ease_in_out(u)
        return cls(a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u, a.zoom + (b.zoom - a.zoom) * u)


# --------------------------------------------------------------------------- elements
@dataclass
class Element:
    """One piece of paper, and the physical story of how it got onto the board."""
    kind: str
    position: tuple[float, float]
    enter: float                      # seconds
    duration: float = 0.8
    depth: float = 1.0                # 0 = far background, 1 = on the board
    angle: float = 0.0
    params: dict[str, Any] = field(default_factory=dict)
    die_at: float | None = None

    def progress(self, t: float) -> float:
        if t < self.enter:
            return -1.0
        return clamp01((t - self.enter) / max(1e-6, self.duration))

    def alive(self, t: float) -> bool:
        return self.enter <= t and (self.die_at is None or t < self.die_at)


class Board:
    """A world canvas of layered paper, photographed by a camera."""

    def __init__(self, width: int, height: int, supersample: int = 1, seed: int = 11):
        # `supersample` > 1 upsamples the layers as well, so keep it at 1 unless a
        # shot really needs it: the element layers are authored in world pixels.
        self.width, self.height = width, height
        self.scale = supersample
        self.world = (int(width * 1.6), int(height * 1.6))
        self.elements: list[Element] = []
        self.seed = seed

    def add(self, element: Element) -> Element:
        self.elements.append(element)
        return element

    # ------------------------------------------------------------------ drawing
    def _element_layer(self, element: Element, t: float) -> tuple[Image.Image, tuple[int, int]] | None:
        u = element.progress(t)
        if u < 0:
            return None
        renderer = _RENDERERS.get(element.kind)
        if renderer is None:
            raise ValueError(f"unknown collage element: {element.kind}")
        return renderer(self, element, u, t)

    def render(self, t: float, camera: Camera) -> np.ndarray:
        """Composite the board at time `t` and photograph it with `camera`."""
        s = self.scale
        world = Image.new("RGBA", (self.world[0] * s, self.world[1] * s), (0, 0, 0, 0))
        for element in sorted(self.elements, key=lambda item: item.depth):
            if not element.alive(t):
                continue
            built = self._element_layer(element, t)
            if not built:
                continue
            layer, origin = built
            if element.depth < 0.6 and layer.mode == "RGBA":
                # a board photographed with a lens: the far paper is soft
                blur = (0.6 - element.depth) * element.params.get("dof", 9.0)
                if blur > 0.4:
                    layer = layer.filter(ImageFilter.GaussianBlur(blur))
            if element.die_at is not None:
                # a paper leaving the board: a short dissolve over 0.3 s so the
                # cut is not a teleport (the board is a physical object)
                fade = clamp01((element.die_at - t) / 0.3)
                if fade < 1.0:
                    alpha = layer.split()[-1].point(lambda value: int(value * fade))
                    layer = layer.copy()
                    layer.putalpha(alpha)
            # parallax: far layers drift less than the camera
            drift = (1.0 - element.depth) * 0.5
            ox = int((origin[0] - camera.x * drift) * s)
            oy = int((origin[1] - camera.y * drift) * s)
            world.alpha_composite(layer, (ox, oy)) if layer.mode == "RGBA" else world.paste(layer, (ox, oy))

        # camera crop
        view_w = self.width / max(1e-3, camera.zoom)
        view_h = self.height / max(1e-3, camera.zoom)
        cx = self.world[0] / 2 + camera.x
        cy = self.world[1] / 2 + camera.y
        left = (cx - view_w / 2) * s
        top = (cy - view_h / 2) * s
        crop = world.crop((int(left), int(top), int(left + view_w * s), int(top + view_h * s)))
        frame = crop.resize((self.width, self.height), Image.LANCZOS).convert("RGB")
        return np.asarray(frame)


# --------------------------------------------------------------------------- renderers
def _paper(board: Board, element: Element, u: float, t: float):
    width = int(element.params.get("w", board.world[0] + 40))
    height = int(element.params.get("h", board.world[1] + 40))
    tone = element.params.get("tone", PAPER)
    layer = paper_texture(width, height, seed=board.seed + int(element.position[0]), tint=tone).convert("RGBA")
    layer.putalpha(255)
    if element.params.get("torn"):
        layer.putalpha(torn_mask(width, height, seed=board.seed + 5, edges=element.params.get("edges", "lr")))
    if element.angle:
        layer = layer.rotate(element.angle, expand=True, resample=Image.BICUBIC)
    return layer, (int(element.position[0] - layer.size[0] / 2), int(element.position[1] - layer.size[1] / 2))


def _photo(board: Board, element: Element, u: float, t: float):
    path = element.params["path"]
    width = element.params.get("w", 300)
    image = Image.open(path).convert("RGB")
    ratio = image.size[1] / image.size[0]
    image = image.resize((width, int(width * ratio)), Image.LANCZOS)
    if element.params.get("halftone", True):
        image = halftone(image, cell=element.params.get("cell", 4), strength=element.params.get("strength", 0.5))
    image = image.convert("RGBA")
    image.putalpha(torn_mask(image.size[0], image.size[1], seed=board.seed + 9, edges="lrtb"))
    if element.angle:
        image = image.rotate(element.angle, expand=True, resample=Image.BICUBIC)
    image = drop_shadow(image, offset=(8, 12), blur=7.0, opacity=0.45)

    # slide in from an edge, one damped settle, no repeat bounce
    source = element.params.get("from", "right")
    settle = damped_settle(u)
    distance = element.params.get("travel", 420) * (1.0 - settle)
    dx = distance if source == "right" else (-distance if source == "left" else 0.0)
    dy = distance if source == "down" else (-distance if source == "up" else 0.0)
    return image, (int(element.position[0] + dx - image.size[0] / 2), int(element.position[1] + dy - image.size[1] / 2))


def _card(board: Board, element: Element, u: float, t: float):
    """A paper card sized to its own text — never a box that clips its headline."""
    heading = element.params.get("text", "")
    size = element.params.get("size", 26)
    fnt = font(element.params.get("font", SANS), size)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    lines = heading.split("\n") if heading else [""]
    widest = max((text_width(probe, line.upper(), fnt, element.params.get("tracking", 1.0)) for line in lines),
                 default=0.0)
    sub = element.params.get("sub")
    sub_w = text_width(probe, sub, font(MONO, element.params.get("sub_size", 13))) if sub else 0.0
    pad = 18
    width = int(element.params.get("w", max(140, max(widest, sub_w) + pad * 2 + 4)))
    height = int(element.params.get("h", pad * 2 + size * len(lines) + 8 + (34 if sub else 0)))
    tone = element.params.get("tone", PAPER)
    layer = paper_texture(width, height, seed=board.seed + int(element.position[1]), tint=tone).convert("RGBA")
    draw = ImageDraw.Draw(layer)
    border = element.params.get("border", RED)
    draw.rectangle([2, 2, width - 3, height - 3], outline=border, width=element.params.get("border_width", 3))

    if heading:
        colour = element.params.get("ink", INK)
        pad = 18
        reveal = clamp01((u - 0.12) / 0.55) if element.params.get("reveal", True) else 1.0
        lines = heading.split("\n")
        y = pad
        for line in lines:
            draw_tracked(draw, (pad, y), line.upper(), fnt, colour,
                         tracking=element.params.get("tracking", 1.0), reveal=reveal)
            y += fnt.size + 4
    sub = element.params.get("sub")
    if sub:
        fnt = font(MONO, element.params.get("sub_size", 13))
        reveal = clamp01((u - 0.6) / 0.4)
        draw_tracked(draw, (18, height - 30), sub, fnt, element.params.get("sub_ink", (90, 84, 76)), reveal=reveal)

    layer.putalpha(torn_mask(width, height, seed=board.seed + 21, amount=0.006, edges="lrtb"))
    if element.angle:
        layer = layer.rotate(element.angle, expand=True, resample=Image.BICUBIC)
    layer = drop_shadow(layer, offset=(5, 8), blur=5.0, opacity=0.4)

    settle = damped_settle(u)
    source = element.params.get("from", "bottom")
    lift = 1.0 - settle
    dx = element.params.get("travel", 360) * lift * (1 if source == "right" else (-1 if source == "left" else 0))
    dy = element.params.get("travel", 360) * lift * (1 if source == "down" else (-1 if source == "up" else 0))
    return layer, (int(element.position[0] + dx - layer.size[0] / 2), int(element.position[1] + dy - layer.size[1] / 2))


def _pin(board: Board, element: Element, u: float, t: float):
    """A pin drops last, squashes once, and locks the paper it belongs to."""
    size = element.params.get("size", 26)
    layer = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    pop = ease_out_back(min(1.0, u / 0.6), 2.2)
    radius = size * (0.45 + 0.55 * pop)
    cx, cy = layer.size[0] // 2, layer.size[1] // 2
    colour = element.params.get("colour", RED)
    shadow = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([cx - radius + 3, cy - radius + 6, cx + radius + 3, cy + radius + 6],
                                   fill=(0, 0, 0, 90))
    layer = Image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(3)), layer)
    draw = ImageDraw.Draw(layer)
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=colour, outline=(255, 255, 255, 120))
    draw.ellipse([cx - radius * 0.45, cy - radius * 0.6, cx + radius * 0.15, cy - radius * 0.15],
                 fill=tuple(min(255, c + 70) for c in colour) + (255,))
    return layer, (int(element.position[0] - cx), int(element.position[1] - cy))


def _tape(board: Board, element: Element, u: float, t: float):
    width = int(element.params.get("w", 120))
    height = int(element.params.get("h", 34))
    layer = Image.new("RGBA", (width, height), (250, 244, 226, 120))
    draw = ImageDraw.Draw(layer)
    draw.rectangle([0, 0, width - 1, height - 1], outline=(255, 255, 255, 60))
    if element.angle:
        layer = layer.rotate(element.angle, expand=True, resample=Image.BICUBIC)
    press = ease_out_cubic(min(1.0, u / 0.7))
    return layer, (int(element.position[0] - layer.size[0] / 2),
                   int(element.position[1] - layer.size[1] / 2 - 30 * (1 - press)))


def _route(board: Board, element: Element, u: float, t: float):
    """A route is drawn by a moving nib: dash-offset growth along an explicit path."""
    points = element.params["points"]
    colour = element.params.get("colour", RED)
    width = element.params.get("width", 5)
    xs = [point[0] for point in points]
    ys = [point[1] for point in points]
    pad = 40
    left, top = int(min(xs) - pad), int(min(ys) - pad)
    layer = Image.new("RGBA", (int(max(xs) - min(xs) + pad * 2), int(max(ys) - min(ys) + pad * 2)), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    local = [(x - left, y - top) for x, y in points]

    lengths = [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(local, local[1:])]
    total = float(sum(lengths)) or 1.0
    reveal = ease_out_cubic(u) * total
    consumed = 0.0
    for index, (a, b) in enumerate(zip(local, local[1:])):
        if consumed >= reveal:
            break
        span = lengths[index]
        part = min(1.0, (reveal - consumed) / max(1e-6, span))
        end = (a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part)
        draw.line([a, end], fill=colour, width=width, joint="curve")
        # arrow head at the travelling tip
        if index == len(local) - 2 and part > 0.02:
            angle = np.arctan2(b[1] - a[1], b[0] - a[0])
            for side in (-1, 1):
                tip = (end[0] - 18 * np.cos(angle + side * 0.45), end[1] - 18 * np.sin(angle + side * 0.45))
                draw.line([end, tip], fill=colour, width=width)
        consumed += span
    # nib
    if u < 0.99:
        nib = local[0]
        walked = 0.0
        for index, span in enumerate(lengths):
            if walked + span >= reveal:
                part = (reveal - walked) / max(1e-6, span)
                a, b = local[index], local[index + 1]
                nib = (a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part)
                break
            walked += span
        draw.ellipse([nib[0] - 6, nib[1] - 6, nib[0] + 6, nib[1] + 6], fill=(255, 255, 255, 220), outline=colour, width=3)
    return layer, (left, top)


def _label(board: Board, element: Element, u: float, t: float):
    """A tag that grows out of the line end (clip reveal), never a fade."""
    text = element.params.get("text", "")
    fnt = font(element.params.get("font", MONO), element.params.get("size", 20))
    pad = 12
    probe = Image.new("RGBA", (8, 8))
    width = int(text_width(ImageDraw.Draw(probe), text, fnt, tracking=1.0)) + pad * 2
    height = fnt.size + pad * 2
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.rectangle([0, 0, width - 1, height - 1], fill=element.params.get("tone", (247, 240, 224, 246)),
                   outline=element.params.get("ink", INK), width=2)
    reveal = clamp01((u - 0.35) / 0.65)
    draw_tracked(draw, (pad, pad - 2), text, fnt, element.params.get("ink", INK), tracking=1.0, reveal=reveal)
    # clip reveal from the line end
    side = element.params.get("from", "right")
    if reveal < 1.0:
        mask = Image.new("L", layer.size, 0)
        ImageDraw.Draw(mask).rectangle(
            [0, 0, int(width * reveal), height] if side == "right" else
            [width - int(width * reveal), 0, width, height], fill=255)
        layer.putalpha(Image.composite(layer.split()[-1], Image.new("L", layer.size, 0), mask))
    return layer, (int(element.position[0] - width / 2), int(element.position[1] - height / 2))


def _callout(board: Board, element: Element, u: float, t: float):
    """talkcraft `callout-line-label`: dot pop → 45° line draw → label reveal, serial.

    The card's key point is that the three beats never overlap: the dot marks
    *where*, the line marks *where to look*, the label answers *what*.
    """
    target = element.params["target"]
    elbow = element.params.get("elbow", (target[0] + 90, target[1] - 60))
    end = element.params.get("end", (elbow[0] + 140, elbow[1]))
    colour = element.params.get("colour", RED)
    text = element.params.get("text", "")
    dot_in, line_draw, label_in = 0.30, 0.55, 0.45
    total = dot_in + line_draw + label_in
    elapsed = u * total
    layer = Image.new("RGBA", (board.world[0], board.world[1]), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    # 1. dot pop + one ripple
    dot_u = clamp01(elapsed / dot_in)
    radius = 9 * ease_out_back(dot_u, 2.2)
    if dot_u > 0:
        ripple = clamp01((elapsed - dot_in * 0.35) / 0.5)
        if 0 < ripple < 1:
            rr = 9 * (0.4 + 2.8 * ripple)
            draw.ellipse([target[0] - rr, target[1] - rr, target[0] + rr, target[1] + rr],
                         outline=colour + (int(200 * (1 - ripple)),), width=2)
        draw.ellipse([target[0] - radius, target[1] - radius, target[0] + radius, target[1] + radius], fill=colour)

    # 2. polyline on 45°/horizontal only, drawn from the dot
    line_u = clamp01((elapsed - dot_in) / line_draw)
    if line_u > 0:
        points = [target, elbow, end]
        lengths = [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
        reveal = sum(lengths) * line_u
        consumed = 0.0
        for index, (a, b) in enumerate(zip(points, points[1:])):
            if consumed >= reveal:
                break
            part = min(1.0, (reveal - consumed) / max(1e-6, lengths[index]))
            draw.line([a, (a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part)],
                      fill=colour, width=3)
            consumed += lengths[index]

    # 3. label grows out of the line end
    label_u = clamp01((elapsed - dot_in - line_draw) / label_in)
    if label_u > 0 and text:
        fnt = font(MONO, 17)
        probe = ImageDraw.Draw(layer)
        width = int(text_width(probe, text, fnt, tracking=0.8)) + 22
        height = fnt.size + 16
        # keep the label inside the board: flip it to the other side of the line
        # end when the line reaches the right edge
        left_edge = end[0] + 6
        if left_edge + width > board.world[0] - 24:
            left_edge = end[0] - 6 - width
        box = [left_edge, end[1] - height / 2, left_edge + width, end[1] + height / 2]
        grow = ease_out_cubic(label_u)
        draw.rectangle([box[0], box[1], box[0] + width * grow, box[3]], fill=(247, 240, 224, 246), outline=colour, width=2)
        draw_tracked(draw, (box[0] + 10, box[1] + 6), text, fnt, INK, tracking=0.8,
                     reveal=clamp01((label_u - 0.35) / 0.65))
    return layer, (0, 0)


def _string(board: Board, element: Element, u: float, t: float):
    """Red thread between two pins, pulled taut with a little sag and a shadow.

    An evidence board is read through its threads: the line is what says "these
    two things belong to the same story".
    """
    a = element.params["a"]
    b = element.params["b"]
    sag = element.params.get("sag", 14.0)
    colour = element.params.get("colour", (168, 30, 26))
    span = int(abs(b[0] - a[0]) + 80)
    height = int(abs(b[1] - a[1]) + sag * 2 + 80)
    left = int(min(a[0], b[0]) - 40)
    top = int(min(a[1], b[1]) - 40)
    layer = Image.new("RGBA", (span, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    steps = 48
    points = []
    for index in range(steps + 1):
        k = index / steps
        x = (a[0] - left) + (b[0] - a[0]) * k
        y = (a[1] - top) + (b[1] - a[1]) * k + sag * np.sin(np.pi * k) * (1.0 - 0.55 * ease_out_cubic(u))
        points.append((x, y))
    reveal = max(2, int(steps * ease_out_cubic(u)))
    draw.line(points[:reveal], fill=colour, width=2, joint="curve")
    draw.line([(px + 1, py + 2) for px, py in points[:reveal]], fill=(0, 0, 0, 70), width=2, joint="curve")
    draw.line(points[:reveal], fill=colour, width=2, joint="curve")
    return layer, (left, top)


def _redaction(board: Board, element: Element, u: float, t: float):
    """A censorship bar that grows across the paper it hides."""
    width = int(element.params.get("w", 180))
    height = int(element.params.get("h", 18))
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    grow = ease_out_cubic(u)
    draw.rectangle([0, 0, int(width * grow), height], fill=element.params.get("tone", INK))
    return layer, (int(element.position[0] - width / 2), int(element.position[1] - height / 2))


def _wall(board: Board, element: Element, u: float, t: float):
    """A photographic wall behind the board: always out of focus, never a subject."""
    path = element.params["path"]
    width = int(element.params.get("w", board.world[0]))
    height = int(element.params.get("h", board.world[1]))
    image = Image.open(path).convert("RGB")
    scale = max(width / image.size[0], height / image.size[1])
    image = image.resize((int(image.size[0] * scale), int(image.size[1] * scale)), Image.LANCZOS)
    left = (image.size[0] - width) // 2
    top = (image.size[1] - height) // 2
    image = image.crop((left, top, left + width, top + height)).convert("RGBA")
    image = image.filter(ImageFilter.GaussianBlur(element.params.get("blur", 7.0)))
    darken = np.asarray(image, dtype=np.float32)
    darken[..., :3] *= element.params.get("gain", 0.42)
    image = Image.fromarray(np.clip(darken, 0, 255).astype(np.uint8), "RGBA")
    drift = 18.0 * (u - 0.5)
    return image, (int(element.position[0] - width / 2 + drift), int(element.position[1] - height / 2))


def _stamp(board: Board, element: Element, u: float, t: float):
    text = element.params.get("text", "TOP SECRET")
    fnt = font(MONO, element.params.get("size", 30))
    colour = element.params.get("colour", RED)
    probe = Image.new("RGBA", (8, 8))
    width = int(text_width(ImageDraw.Draw(probe), text, fnt, tracking=3.0)) + 30
    height = fnt.size + 24
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.rectangle([2, 2, width - 3, height - 3], outline=colour, width=4)
    draw_tracked(draw, (15, 10), text, fnt, colour, tracking=3.0)
    # slam: fast scale-down into place with one squash
    impact = ease_out_cubic(clamp01(u / 0.35))
    squash = 1.0 + 0.35 * (1 - impact) + (0.06 * np.sin(clamp01((u - 0.35) / 0.3) * np.pi) if u > 0.35 else 0.0)
    size = (int(width * squash), int(height * squash))
    layer = layer.resize(size, Image.BICUBIC)
    if element.angle:
        layer = layer.rotate(element.angle, expand=True, resample=Image.BICUBIC)
    alpha = layer.split()[-1].point(lambda value: int(value * impact * 0.92))
    layer.putalpha(alpha)
    return layer, (int(element.position[0] - layer.size[0] / 2), int(element.position[1] - layer.size[1] / 2))


def _bars(board: Board, element: Element, u: float, t: float):
    """A chart unfolds from the paper: bars grow upward, labels follow."""
    values = element.params.get("values", [0.3, 0.55, 0.4, 0.9])
    width = int(element.params.get("w", 420))
    height = int(element.params.get("h", 200))
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    colour = element.params.get("colour", BLUE)
    gap = 18
    bar_w = max(8, int((width - gap * (len(values) + 1)) / len(values)))
    total = sum(values) or 1.0
    for index, value in enumerate(values):
        grow = ease_out_cubic(clamp01((u * 1.4) - index * 0.12))
        bar_h = int((height - 34) * (value / total) * grow)
        x = gap + index * (bar_w + gap)
        draw.rectangle([x, height - 24 - bar_h, x + bar_w, height - 24], fill=colour)
        label = element.params.get("labels", [""] * len(values))[index]
        if label and grow > 0.6:
            draw_tracked(draw, (x, height - 18), label, font(MONO, 12), INK, reveal=clamp01((grow - 0.6) / 0.4))
    return layer, (int(element.position[0] - width / 2), int(element.position[1] - height / 2))


def _type(board: Board, element: Element, u: float, t: float):
    """Kinetic type: per-word mask reveal, clean, never distorted."""
    text = element.params.get("text", "")
    fnt = font(element.params.get("font", SERIF), element.params.get("size", 64))
    colour = element.params.get("ink", INK)
    probe = Image.new("RGBA", (8, 8))
    measure = ImageDraw.Draw(probe)
    width = int(text_width(measure, text, fnt, tracking=element.params.get("tracking", 0.0))) + 24
    height = fnt.size + 30
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw_tracked(draw, (10, 8), text, fnt, colour, tracking=element.params.get("tracking", 0.0),
                 reveal=ease_out_cubic(clamp01(u / 0.8)))
    if element.params.get("underline"):
        line_u = ease_out_cubic(clamp01((u - 0.5) / 0.5))
        if line_u > 0:
            draw.rectangle([10, height - 10, 10 + (width - 20) * line_u, height - 6],
                           fill=element.params.get("underline_colour", RED))
    return layer, (int(element.position[0] - width / 2), int(element.position[1] - height / 2))


_RENDERERS: dict[str, Callable[[Board, Element, float, float], tuple[Image.Image, tuple[int, int]]]] = {
    "string": _string,
    "redaction": _redaction,
    "wall": _wall,
    "paper": _paper,
    "photo": _photo,
    "card": _card,
    "pin": _pin,
    "tape": _tape,
    "route": _route,
    "label": _label,
    "callout": _callout,
    "stamp": _stamp,
    "bars": _bars,
    "type": _type,
}


# --------------------------------------------------------------------------- print finish
def print_finish(frame: np.ndarray, *, grain: float = 4.0, vignette: float = 0.30,
                 register: float = 0.5, seed: int = 0) -> np.ndarray:
    """Give the composite the texture of a printed page, not of a vector canvas.

    Grain, a slight lens vignette and a one-pixel misregistration between the red
    and cyan channels: three cheap things that stop a composited board looking like
    a slide.
    """
    image = frame.astype(np.float32)
    if register:
        shift = int(round(register))
        if shift:
            image[..., 0] = np.roll(image[..., 0], shift, axis=1)
            image[..., 2] = np.roll(image[..., 2], -shift, axis=1)
    height, width = image.shape[:2]
    ys = (np.arange(height) - height / 2) / (height / 2)
    xs = (np.arange(width) - width / 2) / (width / 2)
    radius = np.sqrt(xs[None, :] ** 2 + ys[:, None] ** 2) / np.sqrt(2.0)
    image *= (1.0 - vignette * radius ** 2.2)[..., None]
    noise = np.random.default_rng(seed).normal(0.0, grain, (height, width, 1)).astype(np.float32)
    image += noise
    return np.clip(image, 0, 255).astype(np.uint8)


# --------------------------------------------------------------------------- assembling
def write_frames(frames: Sequence[np.ndarray], output: str | Path, fps: int = 24,
                 audio: str | None = None, log: Callable[[str], None] | None = None) -> dict[str, Any]:
    """Encode frames to H.264 through ffmpeg (same encoder settings as the 3D layer)."""
    import subprocess

    from ..graphics.compositor import ffmpeg_binary

    ffmpeg = ffmpeg_binary()
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not available")
    if not frames:
        raise ValueError("no frames")
    height, width = frames[0].shape[:2]
    if width % 2 or height % 2:
        raise ValueError("h.264 needs even dimensions")
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    argv = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
            "-r", str(fps), "-i", "pipe:0"]
    if audio:
        argv += ["-i", audio, "-c:a", "aac", "-b:a", "160k", "-shortest"]
    argv += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(destination)]
    process = subprocess.Popen(argv, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdin is not None
    try:
        for index, frame in enumerate(frames):
            process.stdin.write(np.ascontiguousarray(frame, dtype=np.uint8).tobytes())
            if log and index % max(1, len(frames) // 6) == 0:
                log(f"[collage] {index + 1}/{len(frames)}")
        process.stdin.close()
        error = process.stderr.read().decode("utf-8", "replace")
    finally:
        process.wait()
    if process.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {error.strip()[:400]}")
    return {"output": str(destination), "frames": len(frames), "fps": fps,
            "seconds": round(len(frames) / fps, 3), "width": width, "height": height,
            "bytes": destination.stat().st_size}
