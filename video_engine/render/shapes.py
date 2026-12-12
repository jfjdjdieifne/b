"""Vector drawing helpers shared by the renderer and scene scripts.

Everything is drawn in *world units*; the caller supplies a scale factor when
the canvas is supersampled. Keeping the helpers resolution-independent means a
scene can be rendered at 1.5x for anti-aliasing without rewriting coordinates.
"""
from __future__ import annotations

import math
from typing import Iterable, Sequence

from PIL import Image, ImageDraw, ImageFilter


def _scaled(draw: ImageDraw.ImageDraw, scale: float) -> float:
    return scale


def rounded_rect(
    draw: ImageDraw.ImageDraw,
    box: Sequence[float],
    radius: float,
    fill=None,
    outline=None,
    width: int = 1,
    scale: float = 1.0,
) -> None:
    """Rounded rectangle whose corner radius scales with the canvas."""
    x0, y0, x1, y1 = (value * scale for value in box)
    radius_px = max(0.0, radius * scale)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius_px, fill=fill, outline=outline,
                           width=max(1, int(round(width * scale))))


def circle(
    draw: ImageDraw.ImageDraw,
    centre: Sequence[float],
    radius: float,
    fill=None,
    outline=None,
    width: int = 1,
    scale: float = 1.0,
) -> None:
    x, y = centre[0] * scale, centre[1] * scale
    draw.ellipse([x - radius * scale, y - radius * scale, x + radius * scale, y + radius * scale],
                 fill=fill, outline=outline, width=width)


def line(
    draw: ImageDraw.ImageDraw,
    start: Sequence[float],
    end: Sequence[float],
    fill,
    width: float = 1.0,
    scale: float = 1.0,
) -> None:
    draw.line(
        [start[0] * scale, start[1] * scale, end[0] * scale, end[1] * scale],
        fill=fill,
        width=max(1, int(round(width * scale))),
    )


def dashed_line(
    draw: ImageDraw.ImageDraw,
    start: Sequence[float],
    end: Sequence[float],
    fill,
    *,
    dash: float = 10.0,
    gap: float = 8.0,
    width: float = 1.5,
    scale: float = 1.0,
) -> None:
    x0, y0 = start[0] * scale, start[1] * scale
    x1, y1 = end[0] * scale, end[1] * scale
    length = math.hypot(x1 - x0, y1 - y0)
    if length <= 0:
        return
    steps = max(1, int(length // max(1.0, (dash + gap) * scale)))
    dx, dy = (x1 - x0) / steps, (y1 - y0) / steps
    for index in range(steps):
        if index % 2 == 0:
            draw.line([x0 + dx * index, y0 + dy * index,
                       x0 + dx * (index + 1), y0 + dy * (index + 1)],
                      fill=fill, width=max(1, int(round(width * scale))))


def polygon(draw: ImageDraw.ImageDraw, points: Sequence[Sequence[float]], fill=None,
            outline=None, width: int = 1, scale: float = 1.0) -> None:
    flat = [coordinate * scale for point in points for coordinate in point]
    draw.polygon(flat, fill=fill, outline=outline, width=width)


def soft_glow(
    canvas: Image.Image,
    centre: Sequence[float],
    radius: float,
    colour: Sequence[int],
    intensity: float = 1.0,
    *,
    blur: float = 0.35,
    scale: float = 1.0,
) -> None:
    """Add a radial falloff glow by compositing a blurred ellipse.

    ``blur`` is the fraction of the radius at which the falloff reaches zero;
    lower values give a tighter, more specular halo.
    """
    if intensity <= 0 or radius <= 0:
        return
    x, y = centre[0] * scale, centre[1] * scale
    size = int(radius * scale * (1.0 + blur * 2.0)) * 2 + 2
    halo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(halo)
    draw.ellipse([size * 0.5 - radius * scale, size * 0.5 - radius * scale,
                  size * 0.5 + radius * scale, size * 0.5 + radius * scale], fill=colour + (255,))
    halo = halo.filter(ImageFilter.GaussianBlur(radius * scale * blur))
    alpha = halo.getchannel("A").point(lambda value: int(round(value * intensity)))
    halo.putalpha(alpha)
    canvas.alpha_composite(halo, (int(x - size / 2), int(y - size / 2)))


def glow_line(
    canvas: Image.Image,
    start: Sequence[float],
    end: Sequence[float],
    colour: Sequence[int],
    width: float,
    *,
    scale: float = 1.0,
    blur: float = 3.0,
) -> None:
    """A luminous stroke: a wide blurred underlay plus a crisp core."""
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    line(draw, start, end, colour + (255,), width * 3.2, scale)
    layer = layer.filter(ImageFilter.GaussianBlur(width * blur * scale))
    canvas.alpha_composite(layer)
    draw = ImageDraw.Draw(canvas)
    line(draw, start, end, colour + (255,), width, scale)


def glow_polyline(
    canvas: Image.Image,
    points: Sequence[Sequence[float]],
    colour: Sequence[int],
    width: float,
    *,
    scale: float = 1.0,
    blur: float = 3.0,
) -> None:
    """A luminous path through many points (curves, routes, traces)."""
    if len(points) < 2:
        return
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    flat = [coordinate * scale for point in points for coordinate in point]
    draw.line(flat, fill=colour + (255,), width=max(1, int(round(width * 3.2 * scale))), joint="curve")
    layer = layer.filter(ImageFilter.GaussianBlur(width * blur * scale))
    canvas.alpha_composite(layer)
    draw = ImageDraw.Draw(canvas)
    draw.line(flat, fill=colour + (255,), width=max(1, int(round(width * scale))), joint="curve")


def ring(
    draw: ImageDraw.ImageDraw,
    centre: Sequence[float],
    radius: float,
    colour,
    width: float = 1.0,
    *,
    scale: float = 1.0,
    dash: float = 0.0,
) -> None:
    x, y = centre[0] * scale, centre[1] * scale
    if dash <= 0:
        draw.ellipse([x - radius * scale, y - radius * scale,
                      x + radius * scale, y + radius * scale], outline=colour,
                     width=max(1, int(round(width * scale))))
        return
    circumference = 2 * math.pi * radius * scale
    segments = max(1, int(circumference // max(1.0, dash * scale)))
    for index in range(segments):
        start = 2 * math.pi * index / segments
        end = start + 2 * math.pi / segments * 0.55
        draw.arc([x - radius * scale, y - radius * scale,
                  x + radius * scale, y + radius * scale],
                 start * 180 / math.pi, end * 180 / math.pi, fill=colour,
                 width=max(1, int(round(width * scale))))


def tick(draw: ImageDraw.ImageDraw, centre: Sequence[float], length: float, colour,
         width: float = 2.0, angle: float = -math.pi / 4, scale: float = 1.0) -> None:
    """A small diagonal tick mark used for timeline beats."""
    cx, cy = centre[0] * scale, centre[1] * scale
    dx = math.cos(angle) * length * scale / 2.0
    dy = math.sin(angle) * length * scale / 2.0
    draw.line([cx - dx, cy - dy, cx + dx, cy + dy], fill=colour,
              width=max(1, int(round(width * scale))))
