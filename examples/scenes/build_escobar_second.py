"""Escobar opening, second compositional pass: big, overlapping, photographic.

What changed after looking at the first render as a viewer rather than as a
developer: the board was a tidy arrangement of small objects floating on beige, so
the eye had nothing to land on and every beat read as a new slide. A collage is not
a tidy arrangement. Here each shot has one dominant object at 40–80 % of the frame,
supporting paper overlaps it, thread crosses the overlap, and the camera actually
travels — 1.30× down to 1.00× and ±200 world pixels — so consecutive shots are
joined by the same board rather than by a cut.

    python3 examples/scenes/build_escobar_second.py --preview
    python3 examples/scenes/build_escobar_second.py --render
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from video_engine.collage import board as B  # noqa: E402

OUT = ROOT / "out"
IMG = ROOT / "image-search"
PORTRAIT = IMG / "pablo-escobar-black-and-white-photograph-1.jpg"
MONEY = IMG / "stacks-of-us-dollars-cash-bundles-1980s--1.jpg"
MONEY2 = IMG / "stacks-of-us-dollars-cash-bundles-1980s--3.jpg"
PAPER = IMG / "old-newspaper-front-page-1980s-headline--1.jpg"
PAPER2 = IMG / "old-newspaper-front-page-1980s-headline--2.jpg"

CREAM = (240, 233, 218)
RED = (188, 48, 38)
BLUE = (26, 58, 86)
INK = (24, 22, 20)

# narration clock, measured from the five voice beats
EDGES = (0.0, 6.24, 12.80, 20.08, 26.08, 30.20)
SHOTS = (0.0, 6.24, 12.80, 20.08, 26.08)


def P(dx: float, dy: float) -> tuple[float, float]:
    return (512 + dx, 288 + dy)


def compose() -> list[B.Element]:
    e: list[B.Element] = []

    def add(kind, at, enter, duration, depth, enter_from=None, **params):
        angle = params.pop("angle", 0.0)
        if enter_from is not None:
            params["from"] = enter_from
        e.append(B.Element(kind, at, enter, duration, depth=depth, angle=angle, params=params))

    # ---- wall: a photograph, not a flat colour. Two plates at different scale.
    add("wall", P(0, 0), 0.0, 0.2, 0.1, path=str(MONEY), w=1250, h=760, blur=11.0, gain=0.34)
    add("paper", P(0, 0), 0.0, 0.2, 0.16, w=1160, h=720, tone=(226, 218, 201), torn=True, dof=7.0)

    # ---- shot 1 (0–6.24): the man fills the left half, paper builds around him
    add("photo", P(-105, 0), 0.12, 1.1, 0.93, angle=-2.0,
        path=str(PORTRAIT), w=300, enter_from="right", halftone=True, cell=3, strength=0.5)
    add("tape", P(-250, -175), 0.8, 0.3, 1.0, w=120, h=30, angle=-12)
    add("pin", P(-8, -160), 1.0, 0.3, 1.0, size=17)
    add("card", P(255, -95), 1.9, 0.7, 0.95, angle=1.4, text="MEDELLIN\n1989", size=30, enter_from="bottom")
    add("stamp", P(270, 70), 2.9, 0.4, 1.0, angle=-8, text="FORBES LIST", size=19)
    add("string", (0, 0), 3.2, 0.8, 0.99, a=P(-8, -160), b=P(255, -120), sag=34)
    add("redaction", P(255, -46), 4.1, 0.45, 1.0, w=150, h=11)
    add("photo", P(300, 150), 4.4, 1.0, 0.92, angle=3.5,
        path=str(PAPER), w=230, enter_from="left", halftone=True, cell=3, strength=0.45)
    add("pin", P(300, 40), 5.3, 0.3, 1.0, size=15)

    # ---- shot 2 (6.24–12.8): money on the left, the route drawn across the frame
    add("photo", P(-255, 90), 6.35, 1.0, 0.92, angle=-2.5,
        path=str(MONEY), w=290, enter_from="bottom", halftone=False)
    add("string", (0, 0), 6.9, 0.8, 0.99, a=P(-200, 20), b=P(-300, 5), sag=30)
    add("route", (0, 0), 7.4, 1.2, 0.9, width=5,
        points=[P(-250, 40), P(-130, -10), P(0, -20), P(140, 0), P(250, 55)])
    add("type", P(-40, -170), 8.3, 0.8, 0.86, text="THE ROUTE", size=46, ink=INK, underline=False)
    add("label", P(-30, 40), 9.6, 0.45, 1.0, text="12 T / MONTH", size=13)
    add("stamp", P(300, -70), 10.6, 0.4, 1.0, angle=8, text="IMPORT", size=18)

    # ---- shot 3 (12.8–20.08): the number is the picture, bars underneath it
    add("type", P(-185, -70), 12.9, 0.9, 0.9, text="60", size=150, ink=INK, underline=False)
    add("label", P(-185, 30), 13.4, 0.4, 1.0, text="TONNES / DAY", size=13)
    add("bars", P(205, 110), 13.6, 1.1, 0.95, w=430, h=240,
        values=[0.35, 0.55, 0.7, 1.0], labels=["80", "84", "88", "92"], colour=BLUE)
    add("label", P(205, -10), 14.7, 0.45, 1.0, text="COCAINE REVENUE", size=13)
    add("string", (0, 0), 15.0, 0.8, 0.99, a=P(-110, -20), b=P(60, 60), sag=28)
    add("photo", P(330, -140), 16.4, 0.9, 0.92, angle=4.0,
        path=str(MONEY2), w=260, enter_from="right", halftone=False)
    add("pin", P(330, -232), 17.4, 0.3, 1.0, size=14)
    add("redaction", P(330, -78), 17.8, 0.45, 1.0, w=120, h=12)

    # ---- shot 4 (20.08–26.08): the war, twice-stamped
    add("type", P(-120, -150), 20.2, 0.9, 0.9, text="1989 - 1993", size=54, ink=INK, underline=False)
    add("stamp", P(-120, -70), 21.0, 0.35, 1.0, angle=6, text="ESCALATION", size=18)
    add("stamp", P(-320, 120), 21.8, 0.35, 1.0, angle=-11, text="STATE OF SIEGE", size=14, colour=(40, 40, 40))
    add("photo", P(240, 100), 22.4, 0.9, 0.92, angle=-3.0,
        path=str(PAPER2), w=280, enter_from="bottom", halftone=True, cell=4, strength=0.5)
    add("pin", P(240, -40), 23.2, 0.3, 1.0, size=15)
    add("string", (0, 0), 23.6, 0.8, 0.99, a=P(-60, -70), b=P(200, 40), sag=36)

    # ---- shot 5 (26.08–): the date, then the board is left alone
    add("type", P(-40, -30), 26.2, 0.9, 0.92, text="DEC 2, 1993", size=76, ink=INK, underline=False)
    add("pin", P(-40, -110), 27.0, 0.3, 1.0, size=18)
    add("type", P(-40, 130), 27.6, 1.0, 0.84, text="THE END", size=34, ink=CREAM, underline=True)
    return e


def camera_track():
    keys = [(0.0, 96, 1.34), (2.0, 40, 1.16), (4.4, -20, 1.10), (6.24, 60, 1.06),
            (8.4, -10, 1.12), (10.6, 120, 1.02), (12.8, 30, 1.10), (15.0, -90, 1.16),
            (18.0, 40, 1.04), (20.08, 110, 1.12), (22.4, -60, 1.06), (24.6, -140, 1.14),
            (26.08, 20, 1.08), (27.6, -20, 1.18), (30.2, -34, 1.22)]

    def at(t: float) -> B.Camera:
        for (ta, xa, za), (tb, xb, zb) in zip(keys, keys[1:]):
            if ta <= t <= tb:
                u = B.ease_in_out((t - ta) / max(1e-6, tb - ta))
                return B.Camera.lerp(B.Camera(xa, 0, za), B.Camera(xb, 0, zb), u)
        x, _, z = keys[-1]
        return B.Camera(x, 0, z)
    return at


def stage(seconds: float) -> B.Board:
    """The board accumulates: paper is cleared only after its successor lands."""
    board = B.Board(640, 360, seed=53)
    for element in compose():
        if element.kind not in ("wall", "paper"):
            # everything clears one shot later — the board is built and struck, it
            # does not accumulate into a pile of every previous idea
            next_shot = next((shot for shot in SHOTS[1:] if shot > element.enter + 0.4), None)
            element.die_at = None if next_shot is None else next_shot + 1.1
        board.add(element)
    return board


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    seconds = EDGES[-1]
    board = stage(seconds)
    camera = camera_track()

    if args.preview:
        stamps = [0.6, 1.8, 3.4, 5.2, 6.9, 8.6, 10.4, 12.0,
                  13.6, 15.4, 17.4, 19.4, 21.2, 23.4, 25.4, 27.2, 29.2]
        tiles = []
        for t in stamps:
            frame = B.print_finish(board.render(t, camera(t)), seed=int(t * 24))
            tiles.append((t, Image.fromarray(frame)))
        width, height = tiles[0][1].size
        cols = 4
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * width, rows * height), (0, 0, 0))
        for index, (_, tile) in enumerate(tiles):
            sheet.paste(tile, ((index % cols) * width, (index // cols) * height))
        sheet.save("/tmp/pro2_preview.png")
        print("preview", sheet.size, [t for t, _ in tiles])
        return 0

    started = time.time()
    frames = [B.print_finish(board.render(i / 24.0, camera(i / 24.0)), seed=i)
              for i in range(int(round(seconds * 24)))]
    encoded = B.write_frames(frames, OUT / "escobar_second.mp4", fps=24,
                             audio=str(OUT / "vo" / "escobar_vo.m4a"))
    encoded["render_seconds"] = round(time.time() - started, 1)
    (OUT / "escobar_second.json").write_text(json.dumps(encoded, indent=2) + "\n")
    print(json.dumps(encoded, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
