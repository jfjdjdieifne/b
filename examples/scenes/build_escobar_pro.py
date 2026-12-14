"""A denser paper-collage opening: photography, threads, redaction, print finish.

The first pass read as a slideshow because every beat was one card on empty paper.
This one stages the board the way an evidence wall is actually built — a blurred
photographic wall behind, six photographs, red thread between the pins, censorship
bars over the paper, and a print finish (grain, vignette, one-pixel channel
misregistration) so the composite looks photographed rather than drawn.

Elements are authored directly on the narration clock measured from the voice
beats, so nothing drifts: 6.24 / 6.56 / 7.28 / 6.00 / 4.12 s.

    python3 examples/scenes/build_escobar_pro.py
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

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

CREAM = (238, 231, 216)
RED = (196, 55, 44)
BLUE = (28, 62, 92)
AMBER = (214, 158, 72)
INK = (26, 24, 22)

# measured from the five voice beats (see examples/scenes/vo_escobar.py)
EDGES = (0.0, 6.24, 12.80, 20.08, 26.08, 30.20)


def P(dx: float, dy: float) -> tuple[float, float]:
    return (512 + dx, 288 + dy)


def build(seconds: float) -> B.Board:
    board = B.Board(640, 360, seed=41)
    # ---- the wall: a photographic backdrop, always out of focus
    board.add(B.Element("wall", P(0, 0), 0.0, 0.3, depth=0.12,
                        params={"path": str(MONEY), "w": 1180, "h": 700, "blur": 9.0, "gain": 0.55}))
    board.add(B.Element("paper", P(0, 0), 0.05, 0.3, depth=0.2,
                        params={"w": 1080, "h": 660, "tone": (228, 221, 205), "torn": True, "dof": 6.0}))

    # ---- beat 1: the man (0 – 6.24)
    board.add(B.Element("photo", P(-150, -5), 0.45, 1.0, depth=0.92, angle=-2.5,
                        params={"path": str(PORTRAIT), "w": 200, "from": "right", "halftone": True,
                                "cell": 3, "strength": 0.55}))
    board.add(B.Element("tape", P(-205, -108), 1.15, 0.35, angle=-13, depth=1.0, params={"w": 104, "h": 26}))
    board.add(B.Element("pin", P(-85, -104), 1.35, 0.35, depth=1.0, params={"size": 17}))
    board.add(B.Element("card", P(120, -96), 1.5, 0.7, angle=1.5, depth=0.95,
                        params={"text": "MEDELLIN\n1989", "size": 21, "from": "bottom"}))
    board.add(B.Element("stamp", P(120, -6), 2.5, 0.4, angle=-8, depth=1.0,
                        params={"text": "FORBES LIST", "size": 17}))
    board.add(B.Element("string", (0, 0), 2.9, 0.9, depth=0.98,
                        params={"a": P(-85, -104), "b": P(120, -96), "sag": 26}))
    board.add(B.Element("redaction", P(120, -68), 3.6, 0.5, depth=1.0, params={"w": 120, "h": 9}))
    board.add(B.Element("photo", P(235, 90), 4.3, 1.0, depth=0.9, angle=3.0,
                        params={"path": str(PAPER), "w": 170, "from": "left", "halftone": True,
                                "cell": 3, "strength": 0.45}))
    board.add(B.Element("pin", P(235, 20), 5.2, 0.35, depth=1.0, params={"size": 15}))

    # ---- beat 2: the route (6.24 – 12.80)
    board.add(B.Element("photo", P(-215, 95), 6.5, 1.0, depth=0.9, angle=-2.0,
                        params={"path": str(MONEY), "w": 165, "from": "bottom", "halftone": False}))
    board.add(B.Element("string", (0, 0), 7.3, 0.8, depth=0.98,
                        params={"a": P(-150, 5), "b": P(-215, 60), "sag": 30}))
    board.add(B.Element("card", P(150, -95), 7.6, 0.6, angle=-1.0, depth=0.95,
                        params={"text": "THE ROUTE", "size": 20, "from": "right"}))
    board.add(B.Element("route", (0, 0), 8.2, 1.3, depth=0.9,
                        params={"points": [P(-120, 60), P(-20, 34), P(90, 30), P(215, 58)], "width": 4}))
    board.add(B.Element("label", P(-20, 4), 9.4, 0.45, depth=1.0, params={"text": "12 T / MONTH", "size": 11}))
    board.add(B.Element("stamp", P(160, 20), 10.4, 0.4, angle=7, depth=1.0,
                        params={"text": "IMPORT", "size": 16}))

    # ---- beat 3: the machine (12.80 – 20.08)
    board.add(B.Element("card", P(-165, -30), 13.0, 0.6, angle=-2.0, depth=0.95,
                        params={"text": "60", "size": 64, "from": "left"}))
    board.add(B.Element("bars", P(105, 70), 13.7, 1.1, depth=0.95,
                        params={"values": [0.35, 0.55, 0.7, 1.0], "labels": ["80", "84", "88", "92"],
                                "colour": BLUE, "w": 250, "h": 140}))
    board.add(B.Element("label", P(105, -18), 14.8, 0.45, depth=1.0,
                        params={"text": "COCAINE REVENUE", "size": 11}))
    board.add(B.Element("string", (0, 0), 15.3, 0.8, depth=0.98,
                        params={"a": P(-100, -10), "b": P(40, 60), "sag": 24}))
    board.add(B.Element("photo", P(215, -80), 16.3, 0.9, depth=0.9, angle=4.0,
                        params={"path": str(MONEY2), "w": 150, "from": "right", "halftone": False}))
    board.add(B.Element("redaction", P(215, -30), 17.6, 0.5, depth=1.0, params={"w": 90, "h": 10}))
    board.add(B.Element("pin", P(215, -140), 17.9, 0.35, depth=1.0, params={"size": 14}))

    # ---- beat 4: the war (20.08 – 26.08)
    board.add(B.Element("card", P(-90, -80), 20.3, 0.6, angle=1.0, depth=0.95,
                        params={"text": "1989 - 1993", "size": 22, "from": "top"}))
    board.add(B.Element("stamp", P(-90, 0), 21.2, 0.35, angle=6, depth=1.0,
                        params={"text": "ESCALATION", "size": 15}))
    board.add(B.Element("stamp", P(-215, 90), 22.0, 0.35, angle=-11, depth=1.0,
                        params={"text": "STATE OF SIEGE", "size": 12, "colour": (40, 40, 40)}))
    board.add(B.Element("photo", P(150, 40), 22.6, 0.9, depth=0.9, angle=-3.0,
                        params={"path": str(PAPER2), "w": 170, "from": "bottom", "halftone": True,
                                "cell": 4, "strength": 0.5}))
    board.add(B.Element("string", (0, 0), 23.6, 0.8, depth=0.98,
                        params={"a": P(-60, -40), "b": P(110, 20), "sag": 30}))
    board.add(B.Element("pin", P(150, -30), 24.2, 0.35, depth=1.0, params={"size": 15}))

    # ---- beat 5: the fall (26.08 – 30.20)
    board.add(B.Element("card", P(60, -30), 26.3, 0.6, angle=-1.5, depth=0.95,
                        params={"text": "DEC 2, 1993", "size": 24, "from": "bottom"}))
    board.add(B.Element("pin", P(60, -76), 27.1, 0.35, depth=1.0, params={"size": 16}))
    board.add(B.Element("type", P(-120, 105), 27.6, 0.9, depth=0.85,
                        params={"text": "THE END", "size": 30, "ink": CREAM, "underline": True}))
    return board


def camera_track() -> callable:
    keys = [(0.0, 0, 1.0), (3.0, -14, 1.06), (6.2, 10, 1.02), (9.0, -18, 1.08), (12.8, 6, 1.03),
            (15.5, 22, 1.07), (20.0, -12, 1.04), (23.0, 14, 1.06), (26.0, 4, 1.02), (30.2, -6, 1.01)]

    def at(t: float) -> B.Camera:
        for (ta, xa, za), (tb, xb, zb) in zip(keys, keys[1:]):
            if ta <= t <= tb:
                u = (t - ta) / max(1e-6, tb - ta)
                return B.Camera.lerp(B.Camera(xa, 0, za), B.Camera(xb, 0, zb), u)
        return B.Camera(keys[-1][1], 0, keys[-1][2])
    return at


def main() -> int:
    started = time.time()
    seconds = EDGES[-1]
    board = build(seconds)
    for element in board.elements:
        if element.kind in ("paper", "wall"):
            continue
        element.die_at = next((edge for edge in EDGES[1:-1] if edge > element.enter + 0.05), None)
    camera = camera_track()
    frames = []
    for index in range(int(round(seconds * 24))):
        t = index / 24.0
        frames.append(B.print_finish(board.render(t, camera(t)), seed=index))
    encoded = B.write_frames(frames, OUT / "escobar_pro.mp4", fps=24, audio=str(OUT / "vo" / "escobar_vo.m4a"))
    encoded["render_seconds"] = round(time.time() - started, 1)
    (OUT / "escobar_pro.json").write_text(json.dumps(encoded, indent=2) + "\n")
    print(json.dumps(encoded, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
