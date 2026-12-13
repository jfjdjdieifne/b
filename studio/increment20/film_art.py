"""Art direction and drawing primitives for the 20-second explainer.

Every routine draws in *world units* (1920 x 1080) and receives the canvas
scale, so the same artwork renders crisply at 1.5x supersampling. Nothing here
is an animation: motion is expressed by the scene layer that calls these
functions with a time argument.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import math
import random
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFilter

from video_engine.render.easing import clamp01, ease_in_out_cubic, smoothstep, window
from video_engine.render.shapes import (
    circle,
    dashed_line,
    glow_line,
    glow_polyline,
    line,
    polygon,
    ring,
    rounded_rect,
    soft_glow,
    tick,
)

# ------------------------------------------------------------------ palette
BG_TOP = (9, 14, 26)
BG_BOTTOM = (15, 25, 44)
PANEL = (17, 27, 46)
PANEL_EDGE = (38, 54, 82)
INK = (244, 241, 234)
MUTED = (143, 160, 184)
DIM = (96, 112, 140)
AMBER = (242, 180, 90)
AMBER_DIM = (150, 112, 58)
CYAN = (111, 211, 232)
TEAL = (94, 234, 199)
VIOLET = (150, 140, 220)


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    t = clamp01(t)
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def rgba(colour: tuple[int, int, int], alpha: float) -> tuple[int, int, int, int]:
    return colour + (int(round(255 * clamp01(alpha))),)


def with_alpha(image: Image.Image, alpha: float) -> Image.Image:
    if alpha >= 0.999:
        return image
    out = image.copy()
    out.putalpha(out.getchannel("A").point(lambda value: int(round(value * alpha))))
    return out


# ------------------------------------------------------------------ backdrop
def backdrop(draw: ImageDraw.ImageDraw, t: float, scale: float) -> None:
    """A quiet editorial ground: vertical tonal bands, a hairline grid and dust."""
    width, height = draw._image.size
    steps = 14
    for index in range(steps):
        y0 = height * index / steps
        y1 = height * (index + 1) / steps
        colour = mix(BG_TOP, BG_BOTTOM, index / (steps - 1))
        draw.rectangle([0, int(y0), width, int(y1)], fill=colour + (255,))
    # faint structural grid, only in the lower half so it never fights type
    for x in range(120, width, 120):
        line(draw, (x / scale, 0), (x / scale, height / scale), rgba((255, 255, 255), 0.028), 1, scale)
    for y in range(120, height, 120):
        line(draw, (0, y / scale), (width / scale, y / scale), rgba((255, 255, 255), 0.022), 1, scale)
    # slow drifting dust: deterministic, seeded once
    rng = random.Random(11)
    for index in range(54):
        x = rng.uniform(0, 1920)
        y = rng.uniform(120, 980)
        depth = rng.uniform(0.05, 0.45)
        phase = rng.uniform(0, math.tau)
        alpha = 0.05 + 0.10 * (0.5 + 0.5 * math.sin(t * 0.35 + phase))
        radius = rng.uniform(0.8, 2.2)
        colour = (200, 214, 236) if depth < 0.25 else (242, 214, 170)
        circle(draw, (x + math.sin(t * 0.12 + phase) * 10, y), radius * (0.7 + depth), rgba(colour, alpha * (0.4 + depth)))


# -------------------------------------------------------------------- device
def phone(draw: ImageDraw.ImageDraw, t: float, scale: float, *,
          centre: tuple[float, float], width: float = 300.0, tilt: float = 0.0,
          screen: str = "compose", progress: float = 0.0) -> None:
    """A contemporary phone drawn as flat vector hardware, not a product photo."""
    cx, cy = centre
    height = width * 1.96
    k = scale
    # soft contact shadow / halo behind the device
    soft_glow(draw._image, (cx + 40, cy + 60), width * 0.55, (111, 211, 232), 0.10, blur=0.45, scale=k)
    left = cx - width / 2
    top = cy - height / 2
    # body
    rounded_rect(draw, [left, top, left + width, top + height], width * 0.085, fill=(12, 17, 28), scale=k)
    rounded_rect(draw, [left + 3, top + 3, left + width - 3, top + height - 3], width * 0.075,
                 outline=(46, 60, 86), width=2, scale=k)
    # screen
    screen_box = [left + width * 0.045, top + height * 0.055, left + width * 0.955, top + height * 0.945]
    rounded_rect(draw, screen_box, width * 0.055, fill=(10, 16, 28), scale=k)
    inner = [screen_box[0] + 6, screen_box[1] + 6, screen_box[2] - 6, screen_box[3] - 6]
    rounded_rect(draw, inner, width * 0.05, fill=(13, 22, 38), scale=k)
    # notch
    rounded_rect(draw, [cx - width * 0.16, top + height * 0.035, cx + width * 0.16, top + height * 0.062],
                 height * 0.012, fill=(6, 9, 16), scale=k)
    # status row
    line(draw, (inner[0] + 18, inner[1] + 20), (inner[2] - 18, inner[1] + 20), rgba(INK, 0.16), 1, k)
    # message content
    _draw_screen_content(draw, t, scale=k, box=inner, mode=screen, progress=progress)


def _draw_screen_content(draw: ImageDraw.ImageDraw, t: float, scale: float,
                         box: list[float], mode: str, progress: float) -> None:
    left, top, right, bottom = box
    k = scale
    if mode == "compose":
        # app header
        line(draw, (left + 16, top + 22), (right - 16, top + 22), rgba(INK, 0.14), 1, k)
        circle(draw, (left + 30, top + 20), 3.2, rgba(AMBER, 0.9), scale=k)
        # outgoing bubble
        bubble = [left + 22, top + 62, right - 22, top + 190]
        rounded_rect(draw, bubble, 18, fill=(242, 180, 90, 255), scale=k)
        rounded_rect(draw, [bubble[0], bubble[1], bubble[0] + 34, bubble[1] + 34], 14,
                     fill=(255, 226, 186, 255), scale=k)
        for index, width_ratio in enumerate((0.62, 0.82, 0.44)):
            y = bubble[1] + 62 + index * 16
            rounded_rect(draw, [bubble[0] + 22, y, bubble[0] + 22 + (bubble[2] - bubble[0] - 44) * width_ratio, y + 7],
                         3.5, fill=(96, 58, 26, 255), scale=k)
        # caret + timestamp
        cx = bubble[0] + 22 + (bubble[2] - bubble[0] - 44) * 0.44
        circle(draw, (cx, bubble[1] + 130), 2.4, rgba((96, 58, 26), 0.9), scale=k)
    elif mode == "arrived":
        line(draw, (left + 16, top + 22), (right - 16, top + 22), rgba(INK, 0.14), 1, k)
        for index in range(3):
            bubble = [left + 22, top + 62 + index * 58, right - 22, top + 112 + index * 58]
            rounded_rect(draw, bubble, 16, fill=(38, 52, 78, 255), scale=k)
            for row in range(2):
                y = bubble[1] + 16 + row * 14
                rounded_rect(draw, [bubble[0] + 18, y, bubble[0] + 18 + (bubble[2] - bubble[0] - 36) * (0.7 - row * 0.22), y + 6],
                             3, fill=(196, 210, 232, 255), scale=k)
        # arrival marker
        circle(draw, (left + 34, bottom - 46), 5, rgba(TEAL, 0.95), scale=k)
        rounded_rect(draw, [left + 48, bottom - 56, left + 130, bottom - 36], 10,
                     fill=rgba(TEAL, 0.18), outline=rgba(TEAL, 0.6), width=1, scale=k)
        line(draw, (left + 58, bottom - 46), (left + 78, bottom - 46), rgba(TEAL, 0.95), 2, k)


# ------------------------------------------------------------------- packet
def packet(draw: ImageDraw.ImageDraw, t: float, scale: float, *, centre: tuple[float, float],
           width: float = 118.0, height: float = 74.0, alpha: float = 1.0,
           label: str = "01", glow: float = 0.35, tilt: float = 0.0) -> None:
    """A packet rendered as a small envelope: header band plus payload lines."""
    cx, cy = centre
    k = scale
    if alpha <= 0.01:
        return
    half_w, half_h = width / 2, height / 2
    left, top = cx - half_w, cy - half_h
    soft_glow(draw._image, (cx, cy), width * 0.95, AMBER, glow * alpha, blur=0.30, scale=k)
    # body
    rounded_rect(draw, [left, top, left + width, top + height], 12, fill=rgba((26, 38, 58), alpha), scale=k)
    rounded_rect(draw, [left, top, left + width, top + height], 12,
                 outline=rgba((120, 152, 196), 0.55 * alpha), width=1.4, scale=k)
    # header band
    rounded_rect(draw, [left + 1, top + 1, left + width - 1, top + 19], 11, fill=rgba(AMBER, 0.92 * alpha), scale=k)
    # header glyphs
    for index in range(3):
        x = left + 14 + index * 11
        circle(draw, (x, top + 10), 1.9, rgba((30, 22, 12), 0.9 * alpha), scale=k)
    # payload lines
    for index, ratio in enumerate((0.74, 0.52)):
        y = top + 34 + index * 12
        rounded_rect(draw, [left + 14, y, left + 14 + (width - 28) * ratio, y + 6],
                     3, fill=rgba((206, 218, 238), 0.55 * alpha), scale=k)
    # sequence label
    text = f"#{label}"
    draw.text((left + width - 40, top + 34), text, font=draw.font, fill=rgba((242, 180, 90), alpha))
    # corner ticks
    for (x, y, dx, dy) in ((left + 4, top + 4, 1, 1), (left + width - 4, top + 4, -1, 1),
                           (left + 4, top + height - 4, 1, -1), (left + width - 4, top + height - 4, -1, -1)):
        draw.line([x * k, y * k, (x + dx * 10) * k, (y + dy * 10) * k], fill=rgba(AMBER, 0.8 * alpha), width=max(1, int(k)))


def envelope_marker(draw: ImageDraw.ImageDraw, centre: tuple[float, float], scale: float,
                    alpha: float, progress: float) -> None:
    """A dashed envelope outline that draws itself around a packet."""
    cx, cy = centre
    k = scale
    box = [cx - 118, cy - 84, cx + 118, cy + 84]
    x0, y0, x1, y1 = (value * k for value in box)
    width = int((x1 - x0) * clamp01(progress))
    draw.line([x0, y0, x0 + width, y0], fill=rgba(CYAN, 0.9 * alpha), width=max(1, int(1.6 * k)))
    draw.line([x1, y0, x1 - width, y0], fill=rgba(CYAN, 0.9 * alpha), width=max(1, int(1.6 * k)))
    draw.line([x0, y1, x0 + width, y1], fill=rgba(CYAN, 0.9 * alpha), width=max(1, int(1.6 * k)))
    draw.line([x1, y1, x1 - width, y1], fill=rgba(CYAN, 0.9 * alpha), width=max(1, int(1.6 * k)))


# ------------------------------------------------------------------ network
def router(draw: ImageDraw.ImageDraw, t: float, scale: float, *, centre: tuple[float, float],
           width: float = 250.0, height: float = 150.0, alpha: float = 1.0,
           lit: float = 0.0, glow: float = 0.0) -> None:
    """A home/edge router: flat slab, three antennas, status LEDs."""
    if alpha <= 0.01:
        return
    cx, cy = centre
    k = scale
    left, top = cx - width / 2, cy - height / 2
    soft_glow(draw._image, (cx, cy), width * 0.8, CYAN, glow * alpha, blur=0.35, scale=k)
    # antennas
    for offset in (-0.26, 0.0, 0.26):
        ax = cx + width * offset
        line(draw, (ax, top + 8), (ax + width * 0.05, top - height * 0.30), rgba((120, 146, 182), 0.8 * alpha), 5, k)
        circle(draw, (ax + width * 0.05, top - height * 0.30), 4.2, rgba((160, 182, 212), 0.9 * alpha), scale=k)
    # body
    rounded_rect(draw, [left, top, left + width, top + height], 18, fill=rgba((20, 30, 50), alpha), scale=k)
    rounded_rect(draw, [left + 1.5, top + 1.5, left + width - 1.5, top + height - 1.5], 17,
                 outline=rgba(PANEL_EDGE, 0.85 * alpha), width=1.5, scale=k)
    # vent slots
    for row in range(4):
        y = top + height - 34 + row * 11
        rounded_rect(draw, [left + 22, y, left + width * 0.44, y + 4], 2, fill=rgba((60, 76, 102), 0.75 * alpha), scale=k)
    # LEDs
    labels = ("PWR", "NET", "WAN")
    for index, label in enumerate(labels):
        x = left + width - 30 - index * 58
        colour = (94, 234, 199) if index == 0 else (111, 211, 232)
        strength = (0.35 + 0.65 * lit) if index else (0.55 + 0.45 * lit)
        circle(draw, (x, top + 26), 3.6, rgba(colour, strength * alpha), scale=k)
        if index == 1:
            # pulsing activity bar
            pulse = 0.5 + 0.5 * math.sin(t * 9.0 + index)
            rounded_rect(draw, [x + 12, top + 22, x + 12 + 34 * pulse, top + 30], 4,
                         fill=rgba(CYAN, 0.8 * alpha), scale=k)


def server(draw: ImageDraw.ImageDraw, t: float, scale: float, *, centre: tuple[float, float],
           width: float = 300.0, units: int = 5, alpha: float = 1.0,
           arrival: float = 0.0) -> None:
    """A rack of compute units; one LED row reacts to arriving packets."""
    if alpha <= 0.01:
        return
    cx, cy = centre
    k = scale
    unit_h = 58.0
    height = units * unit_h
    left, top = cx - width / 2, cy - height / 2
    soft_glow(draw._image, (cx, cy), width * 1.0, VIOLET, 0.10 * alpha, blur=0.4, scale=k)
    rounded_rect(draw, [left - 10, top - 10, left + width + 10, top + height + 10], 10,
                 fill=rgba((9, 13, 22), alpha), scale=k)
    for index in range(units):
        y = top + index * unit_h
        pop = smoothstep(clamp01((t - 14.30 - 0.10 * index) / 0.40))
        body_alpha = alpha * pop
        if body_alpha <= 0.01:
            continue
        rounded_rect(draw, [left, y + (1.0 - pop) * 10.0, left + width, y + unit_h - 8 + (1.0 - pop) * 10.0], 8,
                     fill=rgba((21, 31, 51), body_alpha), scale=k)
        rounded_rect(draw, [left + 1, y + 1, left + width - 1, y + unit_h - 9], 7,
                     outline=rgba(PANEL_EDGE, 0.55 * body_alpha), width=1, scale=k)
        # drive bays
        for bay in range(4):
            bx = left + 18 + bay * 26
            rounded_rect(draw, [bx, y + 12, bx + 14, y + unit_h - 22], 3,
                         fill=rgba((44, 60, 88), 0.9 * body_alpha), scale=k)
        # LEDs
        lit = 0.25 + 0.75 * clamp01(arrival * (1.0 + index * 0.15))
        circle(draw, (left + width - 34, y + 26), 3.2, rgba(TEAL, lit * body_alpha), scale=k)
        if index == 0:
            circle(draw, (left + width - 34, y + 42), 3.2, rgba(AMBER, (0.3 + 0.7 * arrival) * body_alpha), scale=k)
    # top label plate
    rounded_rect(draw, [left + 24, top - 26, left + 150, top - 12], 5, fill=rgba((18, 26, 42), alpha), scale=k)
    draw.text((left + 34, top - 24), "EDGE", font=draw.font, fill=rgba(MUTED, alpha))


def network(draw: ImageDraw.ImageDraw, t: float, scale: float, *, alpha: float = 1.0,
            nodes: list[tuple[float, float]] | None = None, links: list[tuple[int, int]] | None = None,
            hops: list[tuple[int, float, float]] | None = None, packets: list[tuple[float, float, float]] | None = None) -> None:
    """A graph of routers at mixed depth, with the packets that travel it."""
    if alpha <= 0.01:
        return
    k = scale
    if nodes is None:
        nodes = [(300, 420), (620, 560), (940, 470), (1260, 600)]
    if links is None:
        links = [(0, 1), (1, 2), (2, 3), (1, 3)]
    for left, right in links:
        x0, y0 = nodes[left]
        x1, y1 = nodes[right]
        progress = clamp01((t - 8.6 - 0.2 * left) / 1.6)
        if progress <= 0:
            continue
        glow_line(draw._image, (x0, y0), (x0 + (x1 - x0) * progress, y0 + (y1 - y0) * progress),
                  CYAN, 2.4, scale=k, blur=2.2)
    for index, (x, y) in enumerate(nodes):
        pop = smoothstep(clamp01((t - 8.0 - 0.25 * index) / 0.55))
        if pop <= 0.01:
            continue
        router(draw, t, k, centre=(x, y - (1.0 - pop) * 18.0),
               width=210.0 * (0.90 + 0.10 * pop), height=118.0 * (0.90 + 0.10 * pop),
               alpha=alpha * pop,
               lit=0.55 + 0.45 * math.sin(t * 2.2 + index), glow=0.16 * (1.0 - pop))
        if index < len(nodes) - 1:
            pass
    for (x, y, a) in (packets or []):
        if a <= 0.01:
            continue
        packet(draw, t, k, centre=(x, y), width=96, height=58, alpha=a, glow=0.5)


def route_schematic(draw: ImageDraw.ImageDraw, t: float, scale: float, *, alpha: float = 1.0,
                    draw_progress: float = 0.0) -> None:
    """A schematic, deliberately not a map: two endpoints and the path between."""
    if alpha <= 0.01:
        return
    k = scale
    left_node = (620.0, 700.0)
    right_node = (1420.0, 548.0)
    # concentric depth rings
    for radius, strength in ((150, 0.10), (215, 0.07), (285, 0.05)):
        ring(draw, ((left_node[0] + right_node[0]) / 2, (left_node[1] + right_node[1]) / 2),
             radius, rgba(CYAN, strength * alpha), 1, scale=k, dash=18)
    # cable arc
    control = ((left_node[0] + right_node[0]) / 2, 900.0)
    points = []
    for step in range(61):
        u = step / 60
        x = (1 - u) ** 2 * left_node[0] + 2 * (1 - u) * u * control[0] + u ** 2 * right_node[1]
        y = (1 - u) ** 2 * left_node[1] + 2 * (1 - u) * u * control[1] + u ** 2 * right_node[1]
        points.append((x, y))
    visible = max(2, int(len(points) * clamp01(draw_progress)))
    path = points[:visible]
    glow_polyline(draw._image, path, AMBER, 3.0, scale=k, blur=3.0)
    for (x, y) in path[1:]:
        circle(draw, (x, y), 1.6, rgba(AMBER, 0.9 * alpha), scale=k)
    # endpoint markers
    for (x, y), label, colour in ((left_node, "SERVER", VIOLET), (right_node, "PHONE", CYAN)):
        ring(draw, (x, y), 34, rgba(colour, 0.85 * alpha), 2, scale=k)
        circle(draw, (x, y), 6, rgba(colour, 0.9 * alpha), scale=k)
        draw.text((x - 26, y + 58), label, font=draw.font, fill=rgba(MUTED, alpha))
