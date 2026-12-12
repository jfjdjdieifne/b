"""
audio.py — score for an explainer, synthesised from the spec.

A quiet bed + ticks on the beats + a low impact at each scene change. No
samples, no licensing, no downloads: everything is generated with numpy.
"""
from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

SR = 44100


def _env(n, attack, decay, power=2.0):
    a = max(1, int(attack * SR))
    d = max(1, n - a)
    return np.concatenate([np.linspace(0, 1, a), (np.linspace(1, 0, d) ** power)])


def _tick(dur=0.05, f=2400):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * math.pi * f * t) * np.exp(-40 * t)
    s += 0.4 * np.sin(2 * math.pi * f * 1.5 * t) * np.exp(-70 * t)
    return s * 0.5


def _impact(dur=0.85, f0=110.0, f1=42.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * math.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-3.2 * t)
    s += 0.35 * np.sin(ph * 2.01) * np.exp(-6.0 * t)
    # a little noise transient
    rng = np.random.default_rng(7)
    s += 0.25 * rng.standard_normal(n) * np.exp(-45 * t)
    return s * 0.8


def _riser(dur=1.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 180 * (4.0 ** (t / dur))
    ph = 2 * math.pi * np.cumsum(f) / SR
    env = (t / dur) ** 2
    rng = np.random.default_rng(11)
    noise = rng.standard_normal(n) * 0.06
    return (0.35 * np.sin(ph) * env + noise * env) * 0.7


def _bed(total, scenes):
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)

    # sub drone, two notes a fifth apart, very quiet
    for f, amp in ((55.0, 0.055), (82.5, 0.030), (110.0, 0.016)):
        out += amp * np.sin(2 * math.pi * f * t) * (0.75 + 0.25 * np.sin(2 * math.pi * 0.06 * t))

    # air: filtered noise, slow swell
    rng = np.random.default_rng(3)
    noise = rng.standard_normal(n)
    kernel = np.ones(220) / 220.0
    noise = np.convolve(noise, kernel, mode="same")
    out += noise * 0.05 * (0.6 + 0.4 * np.sin(2 * math.pi * 0.045 * t - 1.2))

    # a soft pad chord change per scene section
    roots = [110.0, 98.0, 116.5, 87.3, 103.8, 110.0]
    for i, s in enumerate(scenes):
        a, b = s["t0"], min(total, s["t1"])
        i0, i1 = int(a * SR), int(b * SR)
        if i1 <= i0:
            continue
        seg = np.arange(i1 - i0) / SR
        root = roots[i % len(roots)]
        pad = (0.020 * np.sin(2 * math.pi * root * seg)
               + 0.014 * np.sin(2 * math.pi * root * 1.5 * seg)
               + 0.010 * np.sin(2 * math.pi * root * 2.0 * seg))
        edge = min(len(seg), int(0.35 * SR))
        fade = np.ones(len(seg))
        fade[:edge] = np.linspace(0, 1, edge)
        fade[-edge:] = np.linspace(1, 0, edge)
        out[i0:i1] += pad * fade
    return out


def render_bed(spec, out_path):
    fps = spec.get("fps", 24)
    scenes = spec["scenes"]
    total = scenes[-1]["t1"]
    n = int(total * SR)
    mix = _bed(total, scenes)

    def add(sig, at, gain=1.0):
        i0 = int(at * SR)
        i1 = min(n, i0 + len(sig))
        if i1 <= i0:
            return
        mix[i0:i1] += sig[: i1 - i0] * gain

    # scene beats
    for i, s in enumerate(scenes):
        if i > 0:
            add(_impact(), s["t0"], 0.30)
            add(_riser(0.55), max(0.0, s["t0"] - 0.55), 0.16)
        for e in s.get("ticks", []):
            add(_tick(), s["t0"] + e, 0.22)
    for e in spec.get("sfx", []):
        kind = e.get("type", "tick")
        sig = {"tick": _tick, "impact": _impact, "riser": _riser}.get(kind, _tick)()
        add(sig, e["t"], e.get("gain", 0.3))

    # gentle master: soft clip, normalise to -1.5 dBFS, fade out
    mix = np.tanh(mix * 1.6)
    peak = float(np.abs(mix).max()) or 1.0
    mix = mix * (0.84 / peak)
    fade = int(0.6 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)
    mix[: int(0.15 * SR)] *= np.linspace(0, 1, int(0.15 * SR))

    stereo = np.stack([mix, np.roll(mix, 24)], axis=1)
    pcm = (np.clip(stereo, -1, 1) * 32767).astype("<i2")
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return p
