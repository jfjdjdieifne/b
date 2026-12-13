#!/usr/bin/env python3
"""Render the 20-second explainer "How a message travels" with the engine.

The film is one continuous world sampled at 30 fps. Beats are not cuts between
pre-rendered cards: every element (phone, packets, routers, server, route,
type) is a layer with its own depth, its own envelope and its own motion track,
and the camera moves through that world. Transitions are motivated by objects
in the scene -- a passing panel occludes the change, a packet carries the eye
across it, focus hands attention from router to route.

Usage:
    python3 render_film.py --start 0 --end 599 --out frames --workers 4
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/home/user/b")

from PIL import Image, ImageDraw

from studio.increment20.film_art import (  # noqa: E402
    AMBER, AMBER_DIM, BG_BOTTOM, BG_TOP, CYAN, DIM, INK, MUTED, PANEL, PANEL_EDGE,
    TEAL, VIOLET, backdrop, envelope_marker, line, network, phone, packet, rgba, rounded_rect, router, route_schematic,
    server, soft_glow, with_alpha,
)
from studio.increment20.film_type import (  # noqa: E402
    FONT_DIR, draw_caption, end_card, footnote, kicker,
)
from video_engine.render.camera import CameraTrack, focus_radius  # noqa: E402
from video_engine.render.easing import (  # noqa: E402
    KeyTrack, ValueTrack, clamp01, ease_in_out_cubic, ease_out_cubic, smoothstep, window,
)
from video_engine.render.layers import Layer, OccluderLayer, SpriteLayer, VectorLayer  # noqa: E402
from video_engine.render.narration import NarrationLine, NarrationTrack, build_track  # noqa: E402
from video_engine.render.scene import Scene  # noqa: E402

FPS = 30
DURATION = 20.0
FRAMES = int(round(FPS * DURATION))
SUPERSAMPLE = 1.5

SCRIPT = [
    NarrationLine("Your message leaves the phone as numbered pieces.", 0.55),
    NarrationLine("Each piece — a packet — carries an address, not the conversation.", 4.15),
    NarrationLine("Routers pass it along, hop by hop, across the network.", 7.85),
    NarrationLine("It crosses an undersea cable and reaches a server.", 11.15),
    NarrationLine("Then the pieces return, reassemble, and appear — in order.", 15.25),
]
WINDOWS = [(0.55, 4.15), (4.15, 7.85), (7.85, 11.15), (11.15, 15.25), (15.25, 19.50)]

BEATS = [
    ("01", "PACKETS", 0.0, 4.15),
    ("02", "ADDRESS", 4.15, 7.85),
    ("03", "ROUTERS", 7.85, 11.15),
    ("04", "ROUTE", 11.15, 15.25),
    ("05", "ARRIVAL", 15.25, 19.55),
]


# ------------------------------------------------------------------ narration
def layout_narration() -> NarrationTrack:
    """Lay each line out inside its window, then concatenate into one grid."""
    track = NarrationTrack()
    for line_index, (line, (start, end)) in enumerate(zip(SCRIPT, WINDOWS)):
        line_track = build_track([NarrationLine(line.text, 0.0)])
        natural = line_track.words[-1].end
        scale = (end - start) / natural
        for word in line_track.words:
            word.start = start + word.start * scale
            word.end = start + word.end * scale
            word.line = line_index
            track.words.append(word)
    return track


NARRATION = layout_narration()


def word_time(text: str, occurrence: int = 0) -> float:
    """Start time of a word in the narration grid (substring match)."""
    matches = [word for word in NARRATION.words if text.lower() in word.text.lower()]
    if len(matches) <= occurrence:
        raise KeyError(f"word {text!r} occurrence {occurrence} not found")
    return matches[occurrence].start


def word_index(text: str, occurrence: int = 0) -> int:
    matches = [word for word in NARRATION.words if text.lower() in word.text.lower()]
    return matches[occurrence].index


# ------------------------------------------------------------------ timeline
T_SPLIT = word_time("pieces")
T_CAPTURE = word_time("packet")
T_ADDRESS = word_time("address")
T_WIPE_IN = 7.85
T_WIPE_OUT = 8.62
T_HOP_A = word_time("along")
T_HOP_B = word_time("hop", 0)
T_HOP_C = word_time("across")
T_CABLE = word_time("cable")
T_SERVER = word_time("server")
T_MERGE = word_time("reassemble")
T_APPEAR = word_time("appear")
T_ORDER = word_time("order")
T_RETURN = word_time("return")

PHONE = (1420.0, 552.0)
SERVER_POS = (620.0, 700.0)
ROUTER_NODES = [(300.0, 430.0), (640.0, 566.0), (980.0, 486.0), (1300.0, 610.0)]
PACKET_COUNT = 6


def bezier(p0, p1, p2, p3, u):
    u = clamp01(u)
    v = 1.0 - u
    return (
        v ** 3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u ** 3 * p3[0],
        v ** 3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u ** 3 * p3[1],
    )


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * clamp01(u)


def packet_pose(t: float, index: int) -> tuple[float, float, float, float]:
    """Return (x, y, scale, alpha) for packet ``index`` at time ``t``."""
    fan = (index % 3) * 26.0
    spawn = T_SPLIT - 0.12
    # phase 1: emerge from the phone screen
    if t < T_SPLIT + 0.45:
        u = smoothstep((t - spawn) / 0.55)
        x = lerp(1292 + index * 9, 1250 + index * 12, u)
        y = lerp(492 + fan * 0.4, 470 + fan, u)
        scale = lerp(0.55, 1.0, u)
        alpha = clamp01((t - spawn) / 0.35) * 0.95
        return x, y, scale, alpha
    # phase 2: flight toward the router field
    if t < T_CAPTURE + 0.55:
        if index == 2:
            u = smoothstep((t - (T_CAPTURE - 0.35)) / 0.9)
            x = lerp(1250 + index * 12, 610, u)
            y = lerp(470 + fan, 522, u)
            scale = lerp(1.0, 1.55, u)
            return x, y, scale, 0.95
        u = smoothstep((t - (T_CAPTURE - 0.3)) / 1.5)
        x = lerp(1250 + index * 12, 900 - index * 16, u)
        y = lerp(470 + fan, 500 + (index % 3) * 30, u)
        return x, y, lerp(1.0, 0.92, u), 0.95
    # phase 3: the inspected packet is held and magnified
    if index == 2 and t < T_ADDRESS + 1.4:
        u = smoothstep((t - (T_CAPTURE + 0.55)) / 1.1)
        x = lerp(610, 560, u)
        y = lerp(522, 522, u)
        scale = lerp(1.55, 2.05, u)
        alpha = 0.95 * (1.0 - smoothstep((t - (T_ADDRESS + 0.6)) / 0.8))
        return x, y, scale, alpha
    # phase 4: hop the router chain, one leg per narrated hop
    if t < T_HOP_C + 0.95:
        if t < T_HOP_B + 0.55:
            u = smoothstep((t - (T_HOP_A - 0.15)) / 0.9)
            p0 = (300 + (index % 3) * 12, 430 + (index % 3) * 18)
            p1 = (470, 400)
            p2 = (560, 560)
            p3 = (640, 566)
            x, y = bezier(p0, p1, p2, p3, u)
            return x, y, 0.92, 0.95
        if t < T_HOP_C + 0.2:
            u = smoothstep((t - (T_HOP_B - 0.1)) / 0.9)
            p0 = (640, 566)
            p1 = (760, 620)
            p2 = (860, 440)
            p3 = (980, 486)
            x, y = bezier(p0, p1, p2, p3, u)
            return x, y, 0.92, 0.95
    # phase 5: converge on the server
    u = smoothstep((t - (T_SERVER - 1.2)) / 1.6)
    p0 = (980, 486)
    p1 = (760, 620)
    p2 = (640, 760)
    p3 = (620, 700)
    x, y = bezier(p0, p1, p2, p3, u)
    scale = lerp(0.92, 0.72, u)
    alpha = 0.95 * (1.0 - smoothstep((t - (T_MERGE + 0.2)) / 0.9))
    return x, y, scale, alpha


def packet_layer(t: float, scale: float, draw: ImageDraw.ImageDraw) -> None:
    for index in range(PACKET_COUNT):
        x, y, s, alpha = packet_pose(t, index)
        if alpha <= 0.01:
            continue
        packet(draw, t, scale, centre=(x, y), width=118 * s, height=74 * s, alpha=alpha,
               label=f"{index + 1:02d}", glow=0.30 + 0.25 * alpha)


def merged_card(draw: ImageDraw.ImageDraw, t: float, scale: float) -> None:
    """The reassembled message: one card made of the six pieces."""
    start = 15.55
    if t < start or t > T_APPEAR + 1.4:
        return
    u = smoothstep((t - start) / 0.65)
    travel = smoothstep((t - (start + 0.7)) / 2.15)
    x = lerp(620, 1180, travel)
    y = lerp(700, 548, travel)
    alpha = smoothstep((t - start) / 0.5) * (1.0 - smoothstep((t - T_APPEAR) / 0.55))
    if alpha <= 0.01 or u <= 0.02:
        return
    width = 150 * u
    snap = 1.0 + 0.18 * math.exp(-((t - T_MERGE) / 0.13) ** 2)
    soft_glow(draw._image, (x, y), 150, TEAL, 0.35 * alpha, blur=0.35, scale=scale)
    rounded_rect(draw, [x - width / 2, y - 56 * u, x + width / 2, y + 56 * u], 14,
                 fill=rgba((18, 30, 48), alpha), scale=scale)
    rounded_rect(draw, [x - width / 2, y - 56 * u, x + width / 2, y + 56 * u], 14,
                 outline=rgba(TEAL, 0.7 * alpha), width=1.4, scale=scale)
    chip_w = (width - 24) / 6
    for index in range(6):
        wobble = 1.0 + 0.12 * math.sin(t * 16.0 + index * 1.7)
        chip = rgba(AMBER if index % 2 else TEAL, 0.9 * alpha)
        cx = x - width / 2 + 12 + (index + 0.5) * chip_w
        rounded_rect(draw, [cx - chip_w * 0.42 * snap * wobble, y - 18, cx + chip_w * 0.42 * snap * wobble, y + 18],
                     4, fill=chip, scale=scale)


def phone_layer(t: float, scale: float, draw: ImageDraw.ImageDraw) -> None:
    arrived = smoothstep((t - T_APPEAR) / 0.6)
    screen = "compose" if arrived < 0.5 else "arrived"
    pop = smoothstep(clamp01(t / 0.55))
    if pop > 0.01:
        phone(draw, t, scale, centre=(PHONE[0], PHONE[1] + (1.0 - pop) * 26), width=300 * (0.90 + 0.10 * pop),
              screen=screen, progress=arrived)
    if 0.0 < arrived < 1.0:
        phone(draw, t, scale, centre=PHONE, width=300, screen="compose", progress=0.0)


# ------------------------------------------------------------------ layers
def layer_backdrop(t: float, scale: float, draw: ImageDraw.ImageDraw) -> None:
    backdrop(draw, t, scale)


def layer_route(t: float, scale: float, draw: ImageDraw.ImageDraw) -> None:
    alpha = smoothstep((t - 11.55) / 0.9) * (1.0 - smoothstep((t - 15.15) / 0.55))
    if alpha > 0.01:
        route_schematic(draw, t, scale, alpha=alpha, draw_progress=smoothstep((t - T_CABLE + 0.4) / 2.2))


def layer_network(t: float, scale: float, draw: ImageDraw.ImageDraw) -> None:
    alpha = smoothstep((t - 7.90) / 0.55) * (1.0 - smoothstep((t - 11.55) / 0.75))
    if alpha <= 0.01:
        return
    network(draw, t, scale, alpha=alpha)


def layer_server(t: float, scale: float, draw: ImageDraw.ImageDraw) -> None:
    alpha = smoothstep((t - 14.35) / 0.85)
    if alpha > 0.01:
        server(draw, t, scale, centre=SERVER_POS, width=300, units=5, alpha=alpha,
               arrival=clamp01((t - 14.6) / 1.2))


def layer_packets(t: float, scale: float, draw: ImageDraw.ImageDraw) -> None:
    if t < 16.9:
        packet_layer(t, scale, draw)
    if T_CAPTURE - 0.2 <= t <= T_ADDRESS + 1.1:
        progress = smoothstep((t - (T_CAPTURE - 0.2)) / 1.6)
        envelope_marker(draw, (560.0, 522.0), scale, 0.9 * (1.0 - smoothstep((t - T_ADDRESS) / 0.8)), progress)
    elif t >= 16.9:
        merged_card(draw, t, scale)


def layer_panel(kind: str):
    """Occluder slabs that motivate the two changes of scene."""
    edge = KeyTrack()
    if kind == "left":
        edge.add(7.76, -4000.0)
        edge.add(8.78, 4000.0)
    else:
        edge.add(15.12, 4000.0)
        edge.add(16.12, -4000.0)
    layer = OccluderLayer(
        name=f"panel_{kind}",
        depth=0.99,
        z=50,
        edge=edge,
        edge_axis="x",
        colour=(7, 11, 18),
        active=(7.70, 8.78) if kind == "left" else (15.08, 16.12),
        scale=SUPERSAMPLE,
        slab=True,
        thickness=4000.0,
    )
    return layer


def build_scene() -> Scene:
    def bind(function):
        """Engine calls draw(draw, t); scene routines take (t, scale, draw)."""
        return lambda canvas_draw, time: function(time, SUPERSAMPLE, canvas_draw)

    scene = Scene(width=1920, height=1080, supersample=SUPERSAMPLE, parallax_strength=0.42,
                  haze=(0.30, 0.14, 0.0), grade={"vignette": 0.42})
    scene.add(VectorLayer("backdrop", 0.02, z=0, draw=bind(layer_backdrop)))
    scene.add(VectorLayer("route", 0.22, z=1, draw=bind(layer_route)))
    scene.add(VectorLayer("network", 0.55, z=2, draw=bind(layer_network)))
    scene.add(VectorLayer("server", 0.72, z=3, draw=bind(layer_server)))
    scene.add(VectorLayer("packets", 0.86, z=4, draw=bind(layer_packets)))
    scene.add(VectorLayer("phone", 0.95, z=5, draw=bind(phone_layer)))
    scene.add(layer_panel("left"))
    scene.add(layer_panel("right"))
    scene.camera.parallax_strength = 0.42
    # camera choreography: push in on the phone, track left with the packets,
    # pull back for the route, then settle on the arrival
    # Five shots separated by hard cuts on the narration line boundaries.
    # Each cut re-frames the world; the picture does not glide through the
    # whole film as one slow move, which is what made the first pass read as a
    # single illustrated plate rather than an edited sequence.
    scene.move(0.000, 1120, 540, zoom=1.00, focus=0.94)
    scene.move(3.500, 1040, 536, zoom=1.10, focus=0.90)
    scene.move(3.561, 980, 540, zoom=1.06, focus=0.92)   # cut 1
    scene.move(5.000, 962, 538, zoom=1.08, focus=0.86)
    scene.move(7.800, 900, 540, zoom=1.12, focus=0.62)
    scene.move(7.851, 760, 540, zoom=1.22, focus=0.74)   # cut 2 (left wipe)
    scene.move(9.500, 742, 540, zoom=1.26, focus=0.72)
    scene.move(11.500, 730, 540, zoom=1.24, focus=0.70)
    scene.move(11.551, 960, 540, zoom=0.92, focus=0.30)  # cut 3 (route draws on)
    scene.move(13.000, 942, 540, zoom=0.94, focus=0.26)
    scene.move(15.100, 960, 540, zoom=0.94, focus=0.30)
    scene.move(15.151, 1082, 536, zoom=1.10, focus=0.78)  # cut 4 (right wipe)
    scene.move(17.200, 1092, 534, zoom=1.12, focus=0.80)
    scene.move(19.150, 1000, 540, zoom=1.02, focus=0.94)
    scene.move(19.900, 960, 540, zoom=1.00, focus=0.96)
    scene.camera.rotation.add(0.0, 0.0)
    scene.camera.rotation.add(3.561, 0.0)
    scene.camera.rotation.add(7.851, 0.30)
    scene.camera.rotation.add(11.551, 0.0)
    scene.camera.rotation.add(15.151, -0.22)
    scene.camera.rotation.add(19.9, 0.0)
    scene.overlay = make_overlay()
    return scene


# ------------------------------------------------------------------ overlay
def make_overlay():
    from video_engine.render.text import FontBook

    book = FontBook.from_directory(FONT_DIR)
    caption_font = book.font("Inter-Regular", 41)
    caption_lead = 1.16

    def overlay(draw: ImageDraw.ImageDraw, t: float, scale: float) -> None:
        from PIL import ImageFilter

        # ---- soft scrim behind the caption column keeps type legible over
        # busy diagram geometry without turning the frame into a card
        if t < 19.15:
            layer = Image.new("L", draw._image.size, 0)
            mask_draw = ImageDraw.Draw(layer)
            mask_draw.rectangle([0, 286, 1010, 566], fill=150)
            layer = layer.filter(ImageFilter.GaussianBlur(16))
            dark = Image.new("RGB", draw._image.size, (6, 10, 18))
            draw._image.paste(dark, (0, 0), layer)
        # ---- kicker
        beat_index = 0
        for index, (_, _, start, _) in enumerate(BEATS):
            if t >= start:
                beat_index = index
        number, title, start, _ = BEATS[beat_index]
        fade = smoothstep(clamp01((t - start) / 0.35))
        if t < 19.15:
            kicker(draw, x=118, y=92, number=number, title=title, alpha=fade, scale=scale)
        # ---- caption track
        if t < 19.15:
            line_index = 0
            for index, narration_line in enumerate(SCRIPT):
                if t >= narration_line.start:
                    line_index = index
            words = [w for w in NARRATION.words if w.line == line_index]
            active = NARRATION.word_at(t)
            if active is not None and active in [w.index for w in words]:
                pass
            alpha = 1.0
            if line_index > 0:
                alpha = smoothstep(clamp01((t - SCRIPT[line_index].start) / 0.35))
            if line_index < len(SCRIPT) - 1:
                alpha *= 1.0 - smoothstep(clamp01((t - WINDOWS[line_index][1] - 0.35) / 0.35))
            draw_caption(draw, t, words, x=118, y=330, max_width=800, font=caption_font,
                         active_index=active, alpha=alpha, tracking=0.2, line_gap=caption_lead, scale=scale)
            # line progress rule
            line_end = WINDOWS[line_index][1]
            progress = clamp01((t - SCRIPT[line_index].start) / (line_end - SCRIPT[line_index].start))
            rule_y = 330 + 3 * 41 * caption_lead + 34
            line(draw, (118, rule_y), (118 + 800 * progress, rule_y), rgba(AMBER, 0.55 * alpha), 1.2, scale)
        # ---- footnote
        if t < 19.15:
            footnote(draw, x=118, y=1012,
                     text="Illustrative reconstruction · simplified network, not a literal trace",
                     alpha=0.9, scale=scale)
        # ---- end card
        if t >= 19.12:
            p = smoothstep((t - 19.12) / 0.7)
            draw.rectangle([0, 0, draw._image.width, draw._image.height], fill=rgba((6, 10, 18), 0.62 * p))
            end_card(draw, x=118, y=360, alpha=p, scale=scale, progress=p)

    return overlay


_OUT_DIR = "frames"


def _render_chunk(frames: list[int]) -> None:
    local = build_scene()
    for frame in frames:
        local.render(frame / FPS).save(os.path.join(_OUT_DIR, f"f{frame:05d}.png"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--end", type=int, default=FRAMES - 1)
    parser.add_argument("--out", type=str, default="frames")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--check", type=int, default=-1)
    parser.add_argument("--check-out", type=str, default="")
    args = parser.parse_args()

    scene = build_scene()
    if args.check >= 0:
        path = args.check_out or f"/tmp/check_{args.check:05d}.png"
        scene.render(args.check / FPS).save(path)
        print("wrote check frame", args.check, "->", path)
        return

    global _OUT_DIR
    _OUT_DIR = str(Path(args.out).resolve())
    os.makedirs(args.out, exist_ok=True)
    if args.workers <= 1:
        for frame in range(args.start, args.end + 1):
            scene.render(frame / FPS).save(os.path.join(args.out, f"f{frame:05d}.png"))
    else:
        import multiprocessing as mp

        chunks = [list(range(i, args.end + 1, args.workers)) for i in range(args.workers)]
        with mp.get_context("fork").Pool(args.workers) as pool:
            pool.map(_render_chunk, chunks)


if __name__ == "__main__":
    main()
