"""Layered scene description: sprites, vector drawings and occluders.

Layers are declared once and sampled per frame. Each layer carries a depth in
[0, 1]; the compositor groups them into three depth bands so a single camera
move produces parallax between foreground, subject and background. Within a
band, ``z`` orders layers top-down. Nothing here renders a "shot"; the
meaning-driven decisions live in the scene script that declares these layers.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Sequence

from PIL import Image, ImageDraw

from .easing import KeyTrack, ValueTrack

LayerDraw = Callable[[ImageDraw.ImageDraw, float], None]
PositionFn = Callable[[float], tuple[float, float]]

BAND_EDGES = (0.34, 0.67)


def band_index(depth: float) -> int:
    """0 = far, 1 = mid, 2 = near."""
    if depth < BAND_EDGES[0]:
        return 0
    if depth < BAND_EDGES[1]:
        return 1
    return 2


@dataclass
class Layer:
    name: str
    depth: float
    opacity: float = 1.0
    z: float = 0.0
    visible: bool = True
    draw: LayerDraw | None = None
    image: Image.Image | None = None

    def __post_init__(self) -> None:
        if self.draw is None and self.image is None:
            raise ValueError(f"layer {self.name!r} has neither a draw callback nor an image")


@dataclass
class VectorLayer(Layer):
    """A procedural drawing in world coordinates."""

    draw: LayerDraw | None = None

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.draw is None:
            raise ValueError("VectorLayer needs a draw callback")


@dataclass
class SpriteLayer(Layer):
    """A raster asset placed by a position track, with optional scale/rotation."""

    position: ValueTrack | PositionFn = field(
        default_factory=lambda: _centered_track()
    )
    scale: ValueTrack | None = None
    rotation: ValueTrack | None = None
    anchor: tuple[float, float] = (0.5, 0.5)

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.image is None:
            raise ValueError("SpriteLayer needs an image")

    def _place(self, t: float) -> tuple[float, float]:
        if isinstance(self.position, ValueTrack):
            return self.position(t)
        return self.position(t)

    def _size(self, t: float) -> tuple[float, float]:
        if self.scale is None:
            return float(self.image.width), float(self.image.height)
        sx, sy = self.scale(t)
        return self.image.width * sx, self.image.height * sy


def _centered_track() -> ValueTrack:
    track = ValueTrack()
    track.add(0.0, (0.0, 0.0))
    return track


def _paste_sprite(
    canvas: Image.Image,
    layer: SpriteLayer,
    t: float,
    *,
    opacity: float,
) -> None:
    image = layer.image
    width, height = layer._size(t)
    if abs(width - image.width) > 0.5 or abs(height - image.height) > 0.5:
        image = image.resize((max(1, int(round(width))), max(1, int(round(height)))), Image.Resampling.LANCZOS)
    if opacity < 0.999:
        alpha = image.getchannel("A").point(lambda a: int(round(a * opacity)))
        image = image.copy()
        image.putalpha(alpha)
    x, y = layer._place(t)
    left = int(round(x - layer.anchor[0] * image.width))
    top = int(round(y - layer.anchor[1] * image.height))
    canvas.alpha_composite(image, (left, top))


def composite_band(
    layers: Sequence[Layer],
    t: float,
    size: tuple[int, int],
    *,
    background: Image.Image | None = None,
) -> Image.Image:
    """Composite one depth band in depth order (far to near within the band)."""
    if background is not None:
        canvas = background.convert("RGBA").copy()
    else:
        canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    ordered = sorted((layer for layer in layers if layer.visible), key=lambda layer: layer.z)
    for layer in ordered:
        opacity = layer.opacity
        if not (0.0 < opacity <= 1.0):
            continue
        if isinstance(layer, SpriteLayer):
            _paste_sprite(canvas, layer, t, opacity=opacity)
        else:
            draw = ImageDraw.Draw(canvas)
            layer.draw(draw, t)
    return canvas


def haze(image: Image.Image, amount: float, colour: tuple[int, int, int] = (18, 30, 48)) -> Image.Image:
    """Lift a far band toward the atmosphere colour (aerial perspective)."""
    if amount <= 0:
        return image
    overlay = Image.new("RGBA", image.size, colour + (int(255 * min(1.0, amount)),))
    return Image.alpha_composite(image, overlay)


@dataclass
class OccluderLayer(VectorLayer):
    """A moving opaque shape used to motivate a cut (a panel, doorway, wall).

    The occluder is drawn in the near band and covers the frame up to a moving
    edge; the next scene is revealed behind it rather than cross-dissolved.
    """

    edge: KeyTrack | ValueTrack | None = None
    edge_axis: str = "x"
    colour: tuple[int, int, int] = (8, 12, 20)
    active: tuple[float, float] | None = None
    scale: float = 1.0
    slab: bool = False
    thickness: float = 0.0

    def __post_init__(self) -> None:
        if self.slab and self.edge is None:
            raise ValueError("slab occluder needs a position track")
        if not self.slab and self.edge is None:
            raise ValueError("OccluderLayer needs an edge track")
        self.draw = self._draw

    def _draw(self, draw: ImageDraw.ImageDraw, t: float) -> None:
        if self.active is not None and not (self.active[0] <= t <= self.active[1]):
            return
        width, height = draw._image.size
        position = self.edge(t) * self.scale
        if self.slab:
            x0 = position * self.scale
            x1 = (position + self.thickness) * self.scale
            if x1 <= 0 or x0 >= width:
                return
            draw.rectangle([max(0.0, x0), 0, min(width - 1.0, x1), height - 1], fill=self.colour)
            return
        if self.edge_axis == "x":
            if position <= 0:
                return
            draw.rectangle([0, 0, min(position, width - 1), height - 1], fill=self.colour)
        else:
            if position <= 0:
                return
            draw.rectangle([0, 0, width - 1, min(position, height - 1)], fill=self.colour)
