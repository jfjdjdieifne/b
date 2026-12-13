"""Escobar opening, third pass: the frame is composed, not decorated.

Two earlier attempts failed the same way — objects were placed by eye in world
coordinates, so half of them sat outside the camera crop and the frame was mostly
empty cardboard. This pass places everything in **screen** terms: a shot declares
its camera, and `place(fx, fy)` converts a screen fraction into world coordinates
for that camera, `fit(px)` converts a desired on-screen size into world size. A
composition therefore cannot drift off-frame, and the board can be read as five
compositions rather than one pile.

    python3 examples/scenes/build_escobar_third.py --preview
    python3 examples/scenes/build_escobar_third.py --render
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from video_engine.collage import board as B  # noqa: E402

OUT = ROOT / "out"
IMG = ROOT / "image-search"
PORTRAIT = IMG / "pablo-escobar-black-and-white-photograph-1.jpg"
MONEY = IMG / "crops" / "bill_1.jpg"
MONEY2 = IMG / "crops" / "bill_2.jpg"
PAPER = IMG / "old-newspaper-front-page-1980s-headline--1.jpg"
PAPER2 = IMG / "old-newspaper-front-page-1980s-headline--2.jpg"

CREAM = (240, 233, 218)
BLUE = (26, 58, 86)
INK = (24, 22, 20)

EDGES = (0.0, 6.24, 12.80, 20.08, 26.08, 30.20)


class Shot:
    """A camera framing that world positions are solved against."""

    def __init__(self, start: float, end: float, x: float, zoom: float, drift_x: float = 0.0,
                 drift_zoom: float = 0.03):
        self.start, self.end, self.x, self.zoom = start, end, x, zoom
        self.drift_x, self.drift_zoom = drift_x, drift_zoom

    @property
    def mid(self) -> tuple[float, float]:
        return self.x + self.drift_x / 2, self.zoom + self.drift_zoom / 2

    def place(self, fx: float, fy: float) -> tuple[float, float]:
        cam_x, zoom = self.mid
        return (512 + cam_x + (fx - 0.5) * (640 / zoom),
                288 + (fy - 0.5) * (360 / zoom))

    def fit(self, screen_px: float) -> float:
        return screen_px / (self.zoom + self.drift_zoom / 2)

    def camera(self, t: float) -> B.Camera:
        u = B.ease_in_out(B.clamp01((t - self.start) / max(1e-6, self.end - self.start)))
        return B.Camera(self.x + self.drift_x * u, 0.0, self.zoom + self.drift_zoom * u)


SHOTS = [
    Shot(0.0, 6.24, 6, 1.20, drift_x=-16, drift_zoom=-0.04),
    Shot(6.24, 12.80, 58, 1.06, drift_x=22, drift_zoom=0.04),
    Shot(12.80, 20.08, -46, 1.10, drift_x=-20, drift_zoom=0.05),
    Shot(20.08, 26.08, 34, 1.14, drift_x=16, drift_zoom=-0.04),
    Shot(26.08, 30.20, -12, 1.24, drift_x=-10, drift_zoom=0.02),
]


def compose() -> list[B.Element]:
    out: list[B.Element] = []
    s1, s2, s3, s4, s5 = SHOTS

    def add(kind, shot, fx, fy, enter, duration=0.9, depth=0.95, angle=0.0, enter_from=None, **params):
        if enter_from is not None:
            params["from"] = enter_from
        out.append(B.Element(kind, shot.place(fx, fy), enter, duration, depth=depth,
                             angle=angle, params=params))

    # ---- backdrop: a photograph, blurred and darkened, never a flat colour
    out.append(B.Element("wall", (512, 288), 0.0, 0.2, depth=0.10,
                         params={"path": str(MONEY), "w": 1500, "h": 780, "blur": 12.0, "gain": 0.30}))
    out.append(B.Element("paper", (512, 288), 0.0, 0.2, depth=0.16,
                         params={"w": 1180, "h": 740, "tone": (224, 215, 198), "torn": True, "dof": 7.0}))

    # ---- 1: the man — portrait is the page, paper is pinned onto him
    add("photo", s1, 0.28, 0.50, 0.10, 1.1, 0.93, -2.0,
        path=str(PORTRAIT), w=int(s1.fit(300)), enter_from="right", halftone=True, cell=3, strength=0.5)
    add("tape", s1, 0.12, 0.16, 0.9, 0.3, 1.0, -12, w=int(s1.fit(110)), h=int(s1.fit(26)))
    add("pin", s1, 0.46, 0.13, 1.1, 0.3, 1.0, 0, size=int(s1.fit(16)))
    add("card", s1, 0.72, 0.26, 1.9, 0.7, 0.96, 1.4, text="MEDELLIN\n1989",
        size=int(s1.fit(26)), enter_from="bottom")
    add("stamp", s1, 0.77, 0.46, 2.9, 0.4, 1.0, -8, text="FORBES LIST", size=int(s1.fit(17)))
    add("string", s1, 0.61, 0.20, 3.2, 0.8, 0.99,
        a=s1.place(0.46, 0.13), b=s1.place(0.76, 0.17), sag=s1.fit(26))
    add("redaction", s1, 0.76, 0.34, 4.0, 0.45, 1.0, 0, w=int(s1.fit(140)), h=int(s1.fit(10)))
    add("photo", s1, 0.79, 0.76, 4.4, 1.0, 0.92, 3.5,
        path=str(PAPER), w=int(s1.fit(180)), enter_from="left", halftone=True, cell=3, strength=0.45)
    add("pin", s1, 0.79, 0.62, 5.3, 0.3, 1.0, 0, size=int(s1.fit(14)))

    # ---- 2: the route — money low left, the drawn line is the subject
    for index, (fx, fy, ang) in enumerate([(0.13, 0.62, -9.0), (0.19, 0.56, -3.0), (0.25, 0.60, 5.0)]):
        add("photo", s2, fx, fy, 6.30 + index * 0.22, 0.9, 0.90 + index * 0.01, ang,
            path=str(MONEY), w=int(s2.fit(150)), enter_from="bottom", halftone=True, cell=3, strength=0.35)
    add("string", s2, 0.30, 0.34, 6.6, 0.7, 0.99,
        a=s2.place(0.22, 0.44), b=s2.place(0.30, 0.36), sag=s2.fit(18))
    add("route", s2, 0.55, 0.36, 6.9, 1.4, 0.9, 0, width=int(s2.fit(4)),
        points=[s2.place(0.26, 0.44), s2.place(0.40, 0.34), s2.place(0.56, 0.32),
                s2.place(0.72, 0.36), s2.place(0.86, 0.50)])
    for fx, fy in [(0.40, 0.34), (0.72, 0.36)]:
        add("pin", s2, fx, fy, 7.6, 0.3, 1.0, 0, size=int(s2.fit(12)))
    add("type", s2, 0.62, 0.15, 7.8, 0.8, 0.88, 0, text="THE ROUTE", size=int(s2.fit(46)))
    add("label", s2, 0.52, 0.56, 9.4, 0.45, 1.0, 0, text="12 T / MONTH", size=int(s2.fit(12)))
    add("stamp", s2, 0.88, 0.72, 10.4, 0.4, 1.0, 8, text="IMPORT", size=int(s2.fit(16)))

    # ---- 3: the machine — a number so large it is the picture
    add("type", s3, 0.27, 0.42, 12.6, 0.9, 0.90, 0, text="60", size=int(s3.fit(170)))
    add("label", s3, 0.27, 0.66, 13.2, 0.4, 1.0, 0, text="TONNES / DAY", size=int(s3.fit(12)))
    add("bars", s3, 0.72, 0.66, 13.6, 1.1, 0.96, 0, w=int(s3.fit(300)), h=int(s3.fit(170)),
        values=[0.32, 0.52, 0.70, 1.0], labels=["80", "84", "88", "92"], colour=BLUE)
    add("label", s3, 0.72, 0.90, 14.7, 0.45, 1.0, 0, text="COCAINE REVENUE", size=int(s3.fit(12)))
    add("photo", s3, 0.88, 0.10, 16.3, 0.9, 0.92, 4.0,
        path=str(MONEY2), w=int(s3.fit(170)), enter_from="right", halftone=False)
    add("pin", s3, 0.88, 0.02, 17.2, 0.3, 1.0, 0, size=int(s3.fit(13)))
    add("redaction", s3, 0.60, 0.16, 17.7, 0.45, 1.0, 0, w=int(s3.fit(110)), h=int(s3.fit(11)))

    # ---- 4: the war — dates and stamps, one paper evidence
    add("photo", s4, 0.13, 0.66, 20.15, 1.0, 0.90, -3.5,
        path=str(PORTRAIT), w=int(s4.fit(130)), enter_from="left", halftone=True, cell=3, strength=0.5)
    add("type", s4, 0.50, 0.19, 20.4, 0.9, 0.92, 0, text="1989 - 1993", size=int(s4.fit(52)))
    add("stamp", s4, 0.36, 0.40, 21.0, 0.35, 1.0, 6, text="ESCALATION", size=int(s4.fit(17)))
    add("stamp", s4, 0.30, 0.84, 21.8, 0.35, 1.0, -11, text="STATE OF SIEGE",
        size=int(s4.fit(13)), colour=(40, 40, 40))
    add("photo", s4, 0.80, 0.58, 22.4, 0.9, 0.92, -3.0,
        path=str(PAPER2), w=int(s4.fit(200)), enter_from="bottom", halftone=True, cell=4, strength=0.5)
    add("pin", s4, 0.80, 0.30, 23.2, 0.3, 1.0, 0, size=int(s4.fit(14)))
    add("string", s4, 0.60, 0.30, 23.6, 0.8, 0.99,
        a=s4.place(0.44, 0.26), b=s4.place(0.80, 0.30), sag=s4.fit(30))

    # ---- 5: the fall — the date holds, then the page is left
    add("type", s5, 0.40, 0.32, 26.2, 0.9, 0.92, 0, text="DEC 2, 1993", size=int(s5.fit(58)))
    add("pin", s5, 0.44, 0.16, 27.0, 0.3, 1.0, 0, size=int(s5.fit(17)))
    add("photo", s5, 0.85, 0.64, 26.6, 1.0, 0.90, 4.0,
        path=str(PORTRAIT), w=int(s5.fit(110)), enter_from="right", halftone=True, cell=3, strength=0.5)
    add("type", s5, 0.44, 0.82, 27.6, 1.0, 0.84, 0, text="THE END", size=int(s5.fit(30)),
        ink=CREAM, underline=True)
    return out


def stage() -> B.Board:
    board = B.Board(640, 360, seed=67)
    for element in compose():
        if element.kind not in ("wall", "paper"):
            # paper is struck one shot later: the board is built, then swept
            nxt = next((shot.start for shot in SHOTS[1:] if shot.start > element.enter + 0.4), None)
            element.die_at = None if nxt is None else nxt + 0.35
        board.add(element)
    return board


def camera_track():
    def at(t: float) -> B.Camera:
        for shot in SHOTS:
            if shot.start <= t <= shot.end:
                return shot.camera(t)
        return SHOTS[-1].camera(t)
    return at


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    board, camera = stage(), camera_track()

    if args.preview:
        stamps = [0.5, 1.6, 2.8, 4.0, 5.4, 6.4, 7.4, 8.6,
                  10.2, 12.2, 13.4, 15.0, 16.8, 18.4, 20.6, 22.2, 24.4, 25.8, 27.4, 29.2]
        tiles = [Image.fromarray(B.print_finish(board.render(t, camera(t)), seed=int(t * 24)))
                 for t in stamps]
        width, height = tiles[0].size
        cols = 4
        rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * width, rows * height), (0, 0, 0))
        for index, tile in enumerate(tiles):
            sheet.paste(tile, ((index % cols) * width, (index // cols) * height))
        sheet.save("/tmp/pro3_preview.png")
        print("preview", sheet.size, len(stamps), "stamps")
        return 0

    started = time.time()
    frames = [B.print_finish(board.render(i / 24.0, camera(i / 24.0)), seed=i)
              for i in range(int(round(EDGES[-1] * 24)))]
    encoded = B.write_frames(frames, OUT / "escobar_third.mp4", fps=24,
                             audio=str(OUT / "vo" / "escobar_vo.m4a"))
    encoded["render_seconds"] = round(time.time() - started, 1)
    (OUT / "escobar_third.json").write_text(json.dumps(encoded, indent=2) + "\n")
    print(json.dumps(encoded, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
