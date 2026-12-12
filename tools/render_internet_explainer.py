#!/usr/bin/env python3
"""Render "How the internet moves a message" — a 10-second cinematic explainer.

No browser, no GPU, no paid API: Pillow draws each frame, numpy composites it,
ffmpeg encodes it. Deterministic — the same command produces the same film.

    python3 tools/render_internet_explainer.py out/how-the-internet-moves-a-message.mp4
    python3 tools/render_internet_explainer.py out/x.mp4 --poster out/poster.png

This is a *rendered* explainer segment, not a template: the scene is data (nodes,
timings, copy) and the timing curve is shared with the engine's graphics probe.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from video_engine.graphics import compositor as gfx  # noqa: E402

WIDTH, HEIGHT, FPS, SECONDS = 1920, 1080, 30, 10.0
PAL = gfx.Palette()

PATH_Y = 560.0
NODE_X = (300.0, 740.0, 1180.0, 1620.0)
NODES = (
    ("YOUR DEVICE", "0 ms"),
    ("YOUR ISP", "12 ms"),
    ("BACKBONE", "38 ms"),
    ("SERVER", "96 ms"),
)

T_TITLE_IN, T_TITLE_OUT = 0.15, 2.25
T_LINKS = (2.35, 3.15)
T_NODE_START, T_NODE_STEP = 2.55, 0.34
T_PACKET = (3.60, 6.90)
T_END_START = 7.05


def background(canvas: gfx.Canvas, t: float) -> gfx.Canvas:
    canvas.vertical_gradient(PAL.background_top, PAL.background_bottom)
    drift = (t * 6.0) % 120.0
    for x in range(-1, 17):
        px = x * 120.0 + drift
        canvas.line([(px, 0), (px, HEIGHT)], PAL.line, width=1, alpha=16)
    for y in range(1, 9):
        canvas.line([(0, y * 120.0), (WIDTH, y * 120.0)], PAL.line, width=1, alpha=16)
    # light pool that follows the packet, so the frame never feels static
    travel = packet_position(t)
    canvas.glow(travel[0], PATH_Y, 420, PAL.accent, intensity=0.12)
    return canvas


def packet_position(t: float):
    start_x, end_x = NODE_X[0], NODE_X[-1]
    if t < T_PACKET[0]:
        return (start_x, PATH_Y)
    progress = gfx.ease_in_out_cubic((t - T_PACKET[0]) / (T_PACKET[1] - T_PACKET[0]))
    return (gfx.lerp(start_x, end_x, progress), PATH_Y)


def draw_title(canvas: gfx.Canvas, t: float) -> None:
    alpha = gfx.window(t, T_TITLE_IN, T_TITLE_OUT, fade=0.45)
    if alpha <= 0:
        return
    rise = 26.0 * (1.0 - gfx.ease_out_cubic((t - T_TITLE_IN) / 0.8))
    ox = WIDTH / 2
    kicker = "A TEN-SECOND EXPLAINER"
    canvas.text((ox, 330 + rise), kicker, 24, PAL.accent, gfx.FONT_MONO,
                anchor="ma", alpha=int(235 * alpha), tracking=6)
    canvas.text((ox, 396 + rise), "HOW THE INTERNET", 108, PAL.ink, gfx.FONT_BOLD,
                anchor="ma", alpha=int(255 * alpha))
    canvas.text((ox, 520 + rise), "MOVES A MESSAGE", 108,
                gfx.mix(PAL.ink, PAL.accent, 0.35), gfx.FONT_BOLD, anchor="ma", alpha=int(255 * alpha))
    rule = 320.0 * gfx.ease_out_cubic((t - T_TITLE_IN) / 0.9)
    if rule > 2:
        canvas.rect((ox - rule / 2, 668 + rise, ox + rule / 2, 672 + rise), PAL.accent,
                    alpha=int(210 * alpha), radius=2)


def dim_factor(t: float) -> float:
    """The diagram recedes when the closing statement takes over."""
    return 1.0 - 0.78 * gfx.ease_out_cubic((t - T_END_START) / 0.55)


def draw_header(canvas: gfx.Canvas, t: float) -> None:
    alpha = gfx.window(t, T_LINKS[0] - 0.2, T_END_START + 0.4, fade=0.5)
    if alpha <= 0:
        return
    canvas.text((96, 88), "HOW THE INTERNET MOVES A MESSAGE", 20,
                gfx.mix(PAL.muted, PAL.ink, 0.25), gfx.FONT_MONO, alpha=int(150 * alpha), tracking=3)
    canvas.rect((96, 124, 96 + 210 * gfx.ease_out_cubic((t - T_LINKS[0]) / 0.8), 126),
                PAL.accent, alpha=int(120 * alpha), radius=1)


def draw_diagram(canvas: gfx.Canvas, t: float) -> None:
    if t < T_LINKS[0] - 0.1:
        return
    dim = dim_factor(t)
    # the path
    progress = gfx.ease_in_out_cubic((t - T_LINKS[0]) / (T_LINKS[1] - T_LINKS[0]))
    drawn_to = gfx.lerp(NODE_X[0], NODE_X[-1], progress)
    canvas.line([(NODE_X[0], PATH_Y), (drawn_to, PATH_Y)], PAL.line, width=3, alpha=int(210 * dim))

    for index, ((label, latency), x) in enumerate(zip(NODES, NODE_X)):
        appear = T_NODE_START + index * T_NODE_STEP
        alpha = gfx.window(t, appear, SECONDS + 1.0, fade=0.4)
        if alpha <= 0:
            continue
        scale = gfx.lerp(0.86, 1.0, gfx.ease_out_cubic((t - appear) / 0.45))
        radius = 16.0 * scale
        reached = abs(packet_position(t)[0] - x) < 26.0
        colour = PAL.warm if reached else PAL.accent
        if reached:
            canvas.glow(x, PATH_Y, 150, PAL.warm, intensity=0.55 * dim)
        canvas.circle(x, PATH_Y, radius, fill=colour, alpha=int(255 * alpha * dim))
        canvas.circle(x, PATH_Y, radius + 12, outline=colour, width=2, alpha=int(90 * alpha * dim))
        canvas.text((x, PATH_Y + 62), label, 26, PAL.ink, gfx.FONT_BOLD, anchor="ma",
                    alpha=int(255 * alpha * dim))
        canvas.text((x, PATH_Y + 104), latency, 21, PAL.muted, gfx.FONT_MONO, anchor="ma",
                    alpha=int(220 * alpha * dim))


def draw_packet(canvas: gfx.Canvas, t: float) -> None:
    if t < T_PACKET[0] - 0.25:
        return
    x, y = packet_position(t)
    trail_x = max(NODE_X[0], x - 90)
    canvas.glow(x, y, 130, PAL.warm, intensity=0.75)
    canvas.line([(trail_x, y), (x, y)], PAL.warm, width=5, alpha=170)
    canvas.circle(x, y, 9, fill=(255, 240, 214))
    caption = "a message leaves your device"
    if x > NODE_X[1]:
        caption = "routed, not broadcast: each hop hands it on"
    if x > NODE_X[2]:
        caption = "the backbone carries it across the world"
    alpha = gfx.window(t, T_PACKET[0] + 0.1, T_END_START - 0.15, fade=0.45)
    if alpha > 0:
        canvas.text((WIDTH / 2, PATH_Y - 130), caption, 30, gfx.mix(PAL.muted, PAL.ink, 0.5),
                    gfx.FONT_REGULAR, anchor="ma", alpha=int(235 * alpha))


def draw_end(canvas: gfx.Canvas, t: float) -> None:
    if t < T_END_START:
        return
    alpha_in = gfx.ease_out_cubic((t - T_END_START) / 0.6)
    rise = 18.0 * (1.0 - alpha_in)
    canvas.text((WIDTH / 2, 214 + rise), "A TYPICAL ROUND TRIP", 22, PAL.accent, gfx.FONT_MONO,
                anchor="ma", alpha=int(220 * alpha_in), tracking=5)
    canvas.text((WIDTH / 2, 258 + rise), "100 ms", 168, PAL.ink, gfx.FONT_BOLD, anchor="ma",
                alpha=int(255 * alpha_in))
    canvas.text((WIDTH / 2, 486 + rise), "One message. Four hops. A tenth of a second.",
                38, gfx.mix(PAL.muted, PAL.ink, 0.4), gfx.FONT_REGULAR, anchor="ma",
                alpha=int(240 * alpha_in))
    footnote = gfx.window(t, T_END_START + 0.5, SECONDS + 1.0, fade=0.5)
    canvas.text((WIDTH / 2, 900), "Illustration — timings are illustrative, not a measurement",
                22, PAL.muted, gfx.FONT_MONO, anchor="ma", alpha=int(190 * footnote))


def draw(t: float) -> gfx.Canvas:
    canvas = gfx.Canvas(WIDTH, HEIGHT, supersample=1.5)
    background(canvas, t)
    fade_all = gfx.clamp01(min(t / 0.25, (SECONDS - t) / 0.45))
    draw_title(canvas, t)
    draw_header(canvas, t)
    draw_diagram(canvas, t)
    draw_packet(canvas, t)
    draw_end(canvas, t)
    canvas.vignette(0.5 if fade_all > 0.5 else 0.5)
    return canvas


def synthesize_bed(seconds: float = SECONDS, sample_rate: int = 48000) -> np.ndarray:
    """A quiet, original ambient bed: drone, air, and one soft tick per hop.

    Synthesised from sine partials and filtered noise only — no samples, no
    licence questions. Peaks around -18 dBFS so it never fights a voice-over.
    """
    n = int(sample_rate * seconds)
    t = np.arange(n, dtype=np.float32) / sample_rate
    left = np.zeros(n, dtype=np.float32)
    right = np.zeros(n, dtype=np.float32)

    for frequency, amp, detune in ((55.0, 0.16, 0.0), (110.0, 0.10, 0.4), (164.81, 0.06, -0.6), (220.0, 0.04, 0.9)):
        left += amp * np.sin(2 * np.pi * (frequency + detune) * t)
        right += amp * np.sin(2 * np.pi * (frequency - detune) * t)

    # slow air: low-passed noise via cumulative smoothing
    rng = np.random.default_rng(7)
    noise = rng.standard_normal(n).astype(np.float32)
    kernel = 512
    smoothed = np.convolve(noise, np.ones(kernel, dtype=np.float32) / kernel, mode="same")
    smoothed /= max(1e-6, float(np.abs(smoothed).max()))
    swell = np.clip(np.sin(np.pi * np.clip(t / seconds, 0, 1)) * 1.4, 0, 1)
    left += 0.05 * smoothed * swell
    right += 0.05 * np.roll(smoothed, 97) * swell

    def tick(at: float, gain: float = 0.12) -> None:
        index = int(at * sample_rate)
        length = int(0.18 * sample_rate)
        if index >= n:
            return
        local = np.arange(min(length, n - index), dtype=np.float32) / sample_rate
        envelope = np.exp(-local * 22.0)
        tone = np.sin(2 * np.pi * 880.0 * local) * 0.6 + np.sin(2 * np.pi * 1318.5 * local) * 0.25
        segment = (tone * envelope * gain).astype(np.float32)
        left[index:index + segment.size] += segment
        right[index:index + segment.size] += segment

    for index in range(len(NODES)):
        tick(T_NODE_START + index * T_NODE_STEP + 0.05)
    tick(T_PACKET[1], gain=0.16)

    fade = np.minimum(np.clip(t / 0.4, 0, 1), np.clip((seconds - t) / 0.6, 0, 1))
    bed = np.stack([left * fade, right * fade], axis=1)
    peak = float(np.abs(bed).max())
    target_peak = 10 ** (-18 / 20)
    if peak > target_peak:
        bed *= target_peak / peak
    return bed.astype(np.float32)


def write_wav(path: Path, samples: np.ndarray, sample_rate: int = 48000) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(samples, -1.0, 1.0)
    pcm16 = (pcm * 32767).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(2)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(pcm16.tobytes())
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", default="out/how-the-internet-moves-a-message.mp4")
    parser.add_argument("--poster", default=None, help="also write a poster PNG at t=5.0s")
    parser.add_argument("--poster-time", type=float, default=5.0)
    parser.add_argument("--no-audio", action="store_true", help="render silently (default: synthesised bed)")
    args = parser.parse_args()

    report = gfx.probe()
    if not report["available"]:
        print(json.dumps({"status": "unavailable", "probe": report}, indent=2))
        return 2

    if args.poster:
        draw(args.poster_time).save(args.poster)

    audio_path = None
    if not args.no_audio:
        bed = synthesize_bed()
        audio_path = write_wav(Path(args.output).with_suffix(".bed.m4a.wav"), bed)
    result = gfx.render_video(draw, args.output, fps=FPS, seconds=SECONDS,
                              width=WIDTH, height=HEIGHT, audio=str(audio_path) if audio_path else None,
                              log=lambda message: print(message, file=sys.stderr))
    result["audio"] = str(audio_path) if audio_path else None
    result["capability_probe"] = report
    result["poster"] = args.poster
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
