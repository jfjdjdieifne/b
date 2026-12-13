"""Three art directions of one 30-second opening, then a combined reel.

Same beat sheet, three visual languages, because the brief for a documentary is
not "one style" — it is "the right style for this subject":

* `vox`   — the paper-collage evidence board described by
            `yzsp-studio/vox-style-video-generator`'s SKILL.md (text-only repo:
            its process is executed here, there is no code to run);
* `talkcraft` — flat studio run with three motion recipes taken from
            `Vincentwei1021/video-talkcraft`'s cards (`callout-line-label`,
            `bar-chart-growth`, `caret-wipe`-like type reveals);
* `studio` — the quiet editorial look of `vincentsch/explainroo` (small arrows,
            one chart, word-synced captions), re-implemented because its renderer
            is a browser page and no Chromium can be installed on this host.

    python3 examples/scenes/build_escobar_intros.py --only vox --seconds 30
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
from video_engine.sequence import edit  # noqa: E402

PORTRAIT = ROOT / "image-search" / "pablo-escobar-black-and-white-photograph-1.jpg"
OUT = ROOT / "out"
CACHE = OUT / "collage_cache"

def P(dx: float, dy: float) -> tuple[float, float]:
    """Position relative to the camera centre: the visible window at zoom 1 is
    [+/-320, +/-180] around this point, so every element can be framed exactly."""
    return (512 + dx, 288 + dy)


NAVY = (16, 24, 32)
CREAM = (238, 231, 216)
RED = (196, 55, 44)
BLUE = (28, 62, 92)
AMBER = (214, 158, 72)


# --------------------------------------------------------------------------- shared beats
def beats() -> list[dict]:
    """The narration's five movements — the same for every art direction."""
    return [
        {"t": 0.0, "kicker": "MEDELLIN", "head": "1989", "note": "THE RICHEST MAN IN THE WORLD",
         "stamp": "FORBES LIST"},
        {"t": 6.0, "kicker": "THE ROUTE", "head": "MEDELLIN -> MIAMI", "note": "12 TONNES A MONTH",
         "stamp": "IMPORT"},
        {"t": 12.0, "kicker": "THE MACHINE", "head": "${label}", "note": "CASH THAT COULD NOT BE BANKED",
         "stamp": "PER DAY"},
        {"t": 18.0, "kicker": "THE WAR", "head": "1989-1993", "note": "A STATE IN THE CROSSFIRE",
         "stamp": "ESCALATION"},
        {"t": 24.0, "kicker": "THE FALL", "head": "DEC 2, 1993", "note": "MEDELLIN", "stamp": "END"},
    ]


# --------------------------------------------------------------------------- direction A: paper collage
def build_vox(seconds: float) -> list[np.ndarray]:
    board = B.Board(640, 360, seed=17)
    board.add(B.Element("paper", P(0, 0), 0.0, 0.2, depth=0.15,
                        params={"w": 1180, "h": 700, "tone": (226, 219, 204)}))
    # 0-6: the hook — portrait slides in, is taped, then pinned, then stamped
    board.add(B.Element("photo", P(-160, -10), 0.5, 1.0, depth=0.9, angle=-2.5,
                        params={"path": str(PORTRAIT), "w": 190, "from": "right", "halftone": True}))
    board.add(B.Element("tape", P(-215, -105), 1.5, 0.4, angle=-12, depth=1.0, params={"w": 96, "h": 26}))
    board.add(B.Element("pin", P(-85, -100), 1.7, 0.4, depth=1.0, params={"size": 18}))
    board.add(B.Element("card", P(120, -95), 1.2, 0.8, angle=1.5, depth=0.95,
                        params={"text": "MEDELLIN\n1989", "sub": "ANTIOQUIA, COLOMBIA", "size": 20,
                                "sub_size": 11, "from": "bottom"}))
    board.add(B.Element("stamp", P(120, 8), 2.6, 0.5, angle=-8, depth=1.0,
                        params={"text": "FORBES LIST", "size": 17}))
    # 6-12: the route — paper first, then the line grows, then its tags
    board.add(B.Element("card", P(150, -105), 6.2, 0.7, angle=-1.0, depth=0.95,
                        params={"text": "THE ROUTE", "sub": "MEDELLIN -> MIAMI", "size": 20,
                                "sub_size": 11, "from": "right"}))
    board.add(B.Element("route", (0, 0), 6.9, 1.4, depth=0.9,
                        params={"points": [P(-190, 105), P(-60, 70), P(80, 60), P(215, 92)],
                                "width": 4}))
    board.add(B.Element("label", P(-60, 40), 8.2, 0.5, depth=1.0,
                        params={"text": "12 T / MONTH", "size": 12}))
    # 12-18: the machine — a number card, then a chart that unfolds from paper
    board.add(B.Element("card", P(-165, 30), 12.3, 0.8, angle=-2.0, depth=0.95,
                        params={"text": "60", "sub": "MILLION USD / DAY", "size": 58, "sub_size": 11,
                                "from": "left"}))
    board.add(B.Element("bars", P(120, 70), 13.1, 1.2, depth=0.95,
                        params={"values": [0.35, 0.55, 0.7, 1.0], "labels": ["80", "84", "88", "92"],
                                "colour": BLUE, "w": 250, "h": 140}))
    board.add(B.Element("label", P(120, -10), 14.4, 0.5, depth=1.0,
                        params={"text": "COCAINE REVENUE", "size": 11}))
    # 18-24: the war — two stamps, because a stamp is what an editor reaches for
    board.add(B.Element("card", P(60, -50), 18.2, 0.7, angle=1.0, depth=0.95,
                        params={"text": "1989 - 1993", "sub": "BOGOTA / MEDELLIN", "size": 22,
                                "sub_size": 11, "from": "top"}))
    board.add(B.Element("stamp", P(60, 20), 19.2, 0.4, angle=6, depth=1.0,
                        params={"text": "ESCALATION", "size": 16}))
    board.add(B.Element("stamp", P(-150, 90), 19.6, 0.4, angle=-11, depth=1.0,
                        params={"text": "STATE OF SIEGE", "size": 13, "colour": (40, 40, 40)}))
    # 24-30: the fall
    board.add(B.Element("card", P(70, -20), 24.2, 0.8, angle=-1.5, depth=0.95,
                        params={"text": "DEC 2, 1993", "sub": "MEDELLIN ROOFTOP", "size": 22,
                                "sub_size": 11, "from": "bottom"}))
    board.add(B.Element("pin", P(70, -60), 25.4, 0.4, depth=1.0, params={"size": 16}))
    board.add(B.Element("type", P(-170, 95), 25.0, 1.0, depth=0.85,
                        params={"text": "THE END", "size": 34, "ink": CREAM, "underline": True}))

    camera = _camera_track(seconds, [(0, 0, 1.0), (6, 22, 1.10), (12, -30, 1.05), (18, 18, 1.12),
                                     (24, -8, 1.02), (30, 0, 1.0)])
    return _render(board, camera, seconds)


# --------------------------------------------------------------------------- direction B: talkcraft cards
def build_talkcraft(seconds: float) -> list[np.ndarray]:
    """talkcraft recipes: callout (dot -> 45° line -> label), bar growth, type reveals."""
    board = B.Board(640, 360, seed=23)
    board.add(B.Element("paper", P(0, 0), 0.0, 0.2, depth=0.15,
                        params={"w": 1180, "h": 700, "tone": (30, 42, 54)}))
    # 0-6 hook
    board.add(B.Element("type", P(-70, -40), 0.4, 0.9, depth=0.95,
                        params={"text": "MEDELLIN", "size": 44, "ink": CREAM, "font": B.SANS}))
    board.add(B.Element("type", P(-70, 6), 0.9, 0.9, depth=0.95,
                        params={"text": "1989", "size": 20, "ink": AMBER, "font": B.MONO, "tracking": 6.0}))
    board.add(B.Element("callout", (0, 0), 2.0, 1.2, depth=1.0,
                        params={"target": P(-10, -34), "elbow": P(40, -74), "end": P(96, -74),
                                "text": "RICHEST ALIVE", "colour": RED}))
    board.add(B.Element("card", P(-150, 105), 3.6, 0.7, depth=0.95,
                        params={"text": "$30 BILLION", "sub": "ESTIMATED FORTUNE", "size": 22,
                                "sub_size": 10, "from": "left", "tone": (244, 236, 219)}))
    # 6-12 route
    board.add(B.Element("type", P(-60, -60), 6.2, 0.8, depth=0.95,
                        params={"text": "THE ROUTE", "size": 38, "ink": CREAM, "font": B.SANS}))
    board.add(B.Element("route", (0, 0), 7.0, 1.6, depth=0.9,
                        params={"points": [P(-200, 90), P(-80, 50), P(60, 30), P(200, 60)],
                                "colour": AMBER, "width": 5}))
    board.add(B.Element("callout", (0, 0), 8.6, 1.2, depth=1.0,
                        params={"target": P(-80, 50), "elbow": P(-120, 10), "end": P(-215, 10),
                                "text": "12 TONNES / MONTH", "colour": RED}))
    # 12-18 machine
    board.add(B.Element("bars", P(-40, 60), 12.4, 1.3, depth=0.95,
                        params={"values": [0.35, 0.55, 0.7, 1.0], "labels": ["80", "84", "88", "92"],
                                "colour": AMBER, "w": 280, "h": 150}))
    board.add(B.Element("callout", (0, 0), 13.6, 1.2, depth=1.0,
                        params={"target": P(-20, 20), "elbow": P(50, -20), "end": P(130, -20),
                                "text": "$60M / DAY", "colour": RED}))
    # 18-24 war
    board.add(B.Element("type", P(-110, -30), 18.3, 0.9, depth=0.95,
                        params={"text": "1989-1993", "size": 40, "ink": CREAM}))
    board.add(B.Element("card", P(120, 40), 19.0, 0.8, depth=0.95,
                        params={"text": "THE WAR", "sub": "BOMBS / CURFEW", "size": 24, "sub_size": 10,
                                "from": "right", "tone": (44, 32, 32), "ink": CREAM, "border": RED}))
    # 24-30 fall
    board.add(B.Element("type", P(-60, -20), 24.2, 1.0, depth=0.95,
                        params={"text": "DEC 2 1993", "size": 36, "ink": AMBER, "font": B.MONO}))
    board.add(B.Element("callout", (0, 0), 25.4, 1.2, depth=1.0,
                        params={"target": P(-60, 6), "elbow": P(10, 46), "end": P(120, 46),
                                "text": "ROOFTOP, MEDELLIN", "colour": RED}))

    camera = _camera_track(seconds, [(0, 0, 1.0), (6, -20, 1.09), (12, 26, 1.04), (18, -16, 1.10),
                                     (24, 10, 1.03), (30, 0, 1.0)])
    return _render(board, camera, seconds)


# --------------------------------------------------------------------------- direction C: quiet studio
def build_studio(seconds: float) -> list[np.ndarray]:
    """quiet editorial studio: one idea per beat, small arrows, word-synced captions."""
    board = B.Board(640, 360, seed=31)
    board.add(B.Element("paper", P(0, 0), 0.0, 0.2, depth=0.15,
                        params={"w": 1180, "h": 700, "tone": (246, 242, 233)}))
    board.add(B.Element("type", P(-90, -70), 0.3, 0.9, depth=0.95,
                        params={"text": "PABLO ESCOBAR", "size": 34, "ink": NAVY, "font": B.SANS}))
    board.add(B.Element("type", P(-90, -26), 0.8, 0.9, depth=0.95,
                        params={"text": "THE MAN THE STATE COULD NOT BUY", "size": 12,
                                "ink": (90, 84, 76), "font": B.MONO, "tracking": 1.5}))
    board.add(B.Element("photo", P(160, 10), 1.8, 1.0, depth=0.9, angle=0.0,
                        params={"path": str(PORTRAIT), "w": 150, "from": "right", "halftone": True,
                                "strength": 0.3}))
    board.add(B.Element("bars", P(140, 110), 3.2, 1.2, depth=0.95,
                        params={"values": [0.3, 0.5, 0.75, 1.0], "labels": ["80", "84", "88", "92"],
                                "colour": NAVY, "w": 240, "h": 110}))
    # 6-12
    board.add(B.Element("type", P(-80, -80), 6.2, 0.9, depth=0.95,
                        params={"text": "A ROUTE, NOT A DRUG", "size": 28, "ink": NAVY}))
    board.add(B.Element("route", (0, 0), 7.0, 1.4, depth=0.9,
                        params={"points": [P(-230, 80), P(-110, 50), P(20, 40), P(160, 62)],
                                "colour": RED, "width": 3}))
    board.add(B.Element("label", P(-230, 55), 8.4, 0.5, depth=1.0, params={"text": "MEDELLIN", "size": 11}))
    board.add(B.Element("label", P(190, 84), 8.9, 0.5, depth=1.0, params={"text": "MIAMI", "size": 11}))
    # 12-18
    board.add(B.Element("type", P(-70, -40), 12.2, 0.9, depth=0.95,
                        params={"text": "$60,000,000", "size": 42, "ink": RED}))
    board.add(B.Element("type", P(-70, 6), 12.8, 0.9, depth=0.95,
                        params={"text": "EVERY SINGLE DAY", "size": 16, "ink": NAVY, "font": B.SANS}))
    board.add(B.Element("card", P(120, 90), 13.6, 0.7, depth=0.95,
                        params={"text": "COULD NOT BE BANKED", "size": 16, "from": "bottom",
                                "tone": (240, 234, 220)}))
    # 18-24
    board.add(B.Element("type", P(-60, -50), 18.2, 0.9, depth=0.95,
                        params={"text": "THEN THE STATE", "size": 30, "ink": NAVY}))
    board.add(B.Element("type", P(-60, -8), 18.6, 0.9, depth=0.95,
                        params={"text": "PUSHED BACK", "size": 30, "ink": NAVY}))
    board.add(B.Element("route", (0, 0), 19.2, 1.0, depth=0.9,
                        params={"points": [P(-200, 70), P(180, 70)], "colour": (40, 40, 40), "width": 2}))
    # 24-30
    board.add(B.Element("type", P(-60, -40), 24.2, 1.0, depth=0.95,
                        params={"text": "DECEMBER 2, 1993", "size": 32, "ink": NAVY, "underline": True,
                                "underline_colour": RED}))
    board.add(B.Element("type", P(-60, 10), 25.2, 0.9, depth=0.95,
                        params={"text": "MEDELLIN", "size": 14, "ink": (90, 84, 76), "font": B.MONO,
                                "tracking": 4.0}))

    camera = _camera_track(seconds, [(0, 0, 1.0), (6, 12, 1.03), (12, -14, 1.02), (18, 8, 1.04),
                                     (24, 0, 1.02), (30, 6, 1.03)])
    return _render(board, camera, seconds)


# --------------------------------------------------------------------------- helpers
TIME_WARP = None   # set by the narration pass: real seconds -> board seconds


def _camera_track(seconds: float, keys: list[tuple[float, float, float]]) -> callable:
    # the keys are authored for a 30 s opening; a narration of another length just
    # stretches the same camera grammar over the real duration
    stretch = 1.0 if TIME_WARP is not None else seconds / 30.0
    keys = [(time * stretch, x, z) for time, x, z in keys]

    def at(t: float) -> B.Camera:
        if t <= keys[0][0]:
            return B.Camera(keys[0][1], 0.0, keys[0][2])
        for (ta, xa, za), (tb, xb, zb) in zip(keys, keys[1:]):
            if ta <= t <= tb:
                u = (t - ta) / max(1e-6, tb - ta)
                return B.Camera.lerp(B.Camera(xa, 0.0, za), B.Camera(xb, 0.0, zb), u)
        return B.Camera(keys[-1][1], 0.0, keys[-1][2])
    return at


BOUNDARIES: tuple[float, ...] = (6.0, 12.0, 18.0, 24.0, 30.0)   # replaced by the VO clock


def _beat_lifetimes(board: B.Board) -> None:
    """Every beat's paper leaves the board when the next beat replaces it.

    Without this, three art directions of the same script turn into one pile: all
    five movements end up on screen at the same time.
    """
    for element in board.elements:
        if element.kind == "paper" or element.die_at is not None:
            continue
        element.die_at = next((edge for edge in BOUNDARIES if edge > element.enter + 0.05), None)


def _render(board: B.Board, camera, seconds: float, fps: int = 24) -> list[np.ndarray]:
    _beat_lifetimes(board)
    frames = []
    for index in range(int(round(seconds * fps))):
        real = index / fps
        board_time = TIME_WARP(real) if TIME_WARP is not None else real
        frames.append(board.render(board_time, camera(board_time)))
    return frames


def _cache(name: str, builder, seconds: float, fresh: bool) -> list[np.ndarray]:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{name}_{int(seconds * 24)}.npz"
    if path.is_file() and not fresh:
        stack = np.load(path)["frames"]
        print(f"  {name}: {len(stack)} frames from cache")
        return [frame for frame in stack]
    started = time.time()
    frames = builder(seconds)
    np.savez_compressed(path, frames=np.stack(frames))
    print(f"  {name}: {len(frames)} frames in {time.time() - started:.1f}s")
    return frames


DIRECTIONS = {"vox": build_vox, "talkcraft": build_talkcraft, "studio": build_studio}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", choices=sorted(DIRECTIONS) + ["all", "combined"], default="all")
    parser.add_argument("--seconds", type=float, default=30.0)
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()

    which = sorted(DIRECTIONS) if args.only in ("all", "combined") else [args.only]
    reports = {}
    frames_by_style = {}
    for name in which:
        frames = _cache(name, DIRECTIONS[name], args.seconds, args.fresh)
        frames_by_style[name] = frames
        reports[name] = B.write_frames(frames, OUT / f"escobar_intro_{name}.mp4", fps=24)
        print(f"  -> {reports[name]['output']} {reports[name]['seconds']}s {reports[name]['bytes']}B")

    if args.only in ("all", "combined") and len(frames_by_style) > 1:
        shots = [
            edit.ShotRender("vox_hook", frames_by_style["vox"][:int(10 * 24)], 24, world="board"),
            edit.ShotRender("talkcraft_route", frames_by_style["talkcraft"][int(6 * 24):int(14 * 24)], 24,
                            world="studio"),
            edit.ShotRender("studio_fall", frames_by_style["studio"][int(24 * 24):], 24, world="studio"),
        ]
        film = edit.assemble(shots, fps=24)
        combined = B.write_frames(film.frames, OUT / "escobar_combined.mp4", fps=24)
        combined["junctions"] = film.junctions
        (OUT / "escobar_combined.json").write_text(json.dumps(combined, indent=2, default=float) + "\n")
        reports["combined"] = combined
        print(f"  -> combined {combined['seconds']}s, junctions: "
              f"{[(j['kind'], j['reason']['rule']) for j in film.junctions]}")

    (OUT / "escobar_intros.json").write_text(json.dumps(reports, indent=2, default=float) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
