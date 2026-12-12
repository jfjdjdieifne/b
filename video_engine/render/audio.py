"""Procedural sound design: a deterministic cue sheet rendered to WAV.

No samples, no licensed libraries, no network. Every sound is synthesised from
math on the mix bus, seeded per cue so re-renders are bit-identical. The cue
sheet is the same timeline the picture is built from, which is how an audio
event can be guaranteed to land on the frame it describes.
"""
from __future__ import annotations

import math
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

import numpy as np

SAMPLE_RATE = 48_000


@dataclass
class Cue:
    """One synthesised event on the timeline."""

    kind: str
    start: float
    duration: float
    gain: float = 0.5
    params: dict[str, Any] = field(default_factory=dict)


def _noise(rng: np.random.Generator, length: int) -> np.ndarray:
    return rng.standard_normal(length)


def _sine(freq: float, length: int, sr: int, phase: float = 0.0) -> np.ndarray:
    t = np.arange(length, dtype=np.float64) / sr
    return np.sin(2.0 * math.pi * freq * t + phase)


def _envelope(length: int, attack: float, decay: float, sr: int) -> np.ndarray:
    attack_samples = max(1, int(attack * sr))
    decay_samples = max(1, int(decay * sr))
    env = np.ones(length, dtype=np.float64)
    env[:attack_samples] = np.linspace(0.0, 1.0, attack_samples)
    env[attack_samples:] = np.exp(-np.linspace(0.0, 1.0, max(1, length - attack_samples)) * (6.0 / max(1e-6, decay)))
    return env


def _whoosh(duration: float, sr: int, low: float = 300.0, high: float = 3200.0, rng=None) -> np.ndarray:
    rng = rng or np.random.default_rng(0)
    length = int(duration * sr)
    raw = _noise(rng, length)
    out = np.zeros(length)
    state = 0.0
    f0 = low
    for i in range(length):
        progress = i / max(1, length - 1)
        cutoff = f0 * (high / f0) ** progress
        alpha = 1.0 - math.exp(-2.0 * math.pi * cutoff / sr)
        state += alpha * (raw[i] - state)
        out[i] = state
    env = _envelope(length, min(0.05, duration * 0.2), duration * 0.9, sr)
    return out * env * 3.0


def _tick(duration: float, sr: int, freq: float = 1800.0, rng=None) -> np.ndarray:
    rng = rng or np.random.default_rng(1)
    length = int(duration * sr)
    click = _noise(rng, length) * np.exp(-np.linspace(0, 8, length))
    tone = _sine(freq, length, sr) * np.exp(-np.linspace(0, 22, length))
    return click * 0.35 + tone * 0.5


def _ping(freq: float, duration: float, sr: int) -> np.ndarray:
    length = int(duration * sr)
    fundamental = _sine(freq, length, sr) * np.exp(-np.linspace(0, 9, length))
    second = _sine(freq * 2.01, length, sr) * np.exp(-np.linspace(0, 12, length)) * 0.35
    third = _sine(freq * 3.02, length, sr) * np.exp(-np.linspace(0, 16, length)) * 0.12
    return fundamental + second + third


def _chime(freqs: Sequence[float], duration: float, sr: int) -> np.ndarray:
    length = int(duration * sr)
    out = np.zeros(length)
    for index, freq in enumerate(freqs):
        decay = 4.0 + index * 0.8
        out += _sine(freq, length, sr) * np.exp(-np.linspace(0, decay, length)) / (1.0 + index)
    return out


def _sub_drop(start_freq: float, end_freq: float, duration: float, sr: int) -> np.ndarray:
    length = int(duration * sr)
    t = np.arange(length, dtype=np.float64) / sr
    phase = 2.0 * math.pi * (start_freq * t + (end_freq - start_freq) * t * t / (2.0 * duration))
    env = np.exp(-np.linspace(0, 3.0, length))
    return np.sin(phase) * env


def _chirp(start_freq: float, end_freq: float, duration: float, sr: int) -> np.ndarray:
    length = int(duration * sr)
    t = np.arange(length, dtype=np.float64) / sr
    phase = 2.0 * math.pi * (start_freq * t + (end_freq - start_freq) * t * t / (2.0 * duration))
    env = np.sin(math.pi * np.linspace(0, 1, length)) ** 2
    return np.sin(phase) * env


def _bed(duration: float, sr: int) -> np.ndarray:
    """A low, slowly breathing drone: the floor under an explainer."""
    length = int(duration * sr)
    t = np.arange(length, dtype=np.float64) / sr
    left = (
        0.5 * np.sin(2 * math.pi * 55.0 * t)
        + 0.28 * np.sin(2 * math.pi * 82.5 * t + 0.7)
        + 0.14 * np.sin(2 * math.pi * 110.0 * t + 1.9)
    )
    right = (
        0.5 * np.sin(2 * math.pi * 55.0 * t + 0.4)
        + 0.28 * np.sin(2 * math.pi * 82.5 * t + 2.1)
        + 0.14 * np.sin(2 * math.pi * 110.0 * t + 0.2)
    )
    breath = 0.72 + 0.28 * np.sin(2 * math.pi * 0.18 * t)
    fade = np.minimum(1.0, t / 1.2) * np.minimum(1.0, (duration - t) / 1.2)
    return np.stack([left * breath * fade, right * breath * fade], axis=1)


_SYNTHESIS: dict[str, Any] = {
    "whoosh": _whoosh,
    "tick": _tick,
    "ping": _ping,
    "chime": _chime,
    "subdrop": _sub_drop,
    "chirp": _chirp,
}


def render_cue(cue: Cue, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Synthesise one cue into a stereo array of length ``duration * sr``."""
    params = cue.params
    length = max(1, int(round(cue.duration * sr)))
    if cue.kind == "whoosh":
        mono = _whoosh(
            cue.duration,
            sr,
            low=float(params.get("low", 300.0)),
            high=float(params.get("high", 3200.0)),
            rng=np.random.default_rng(int(params.get("seed", 0))),
        )
    elif cue.kind == "tick":
        mono = _tick(
            cue.duration,
            sr,
            freq=float(params.get("freq", 1800.0)),
            rng=np.random.default_rng(int(params.get("seed", 1))),
        )
    elif cue.kind == "ping":
        mono = _ping(float(params.get("freq", 880.0)), cue.duration, sr)
    elif cue.kind == "chime":
        mono = _chime([float(f) for f in params.get("freqs", [660.0, 880.0])], cue.duration, sr)
    elif cue.kind == "subdrop":
        mono = _sub_drop(
            float(params.get("from", 160.0)),
            float(params.get("to", 42.0)),
            cue.duration,
            sr,
        )
    elif cue.kind == "chirp":
        mono = _chirp(
            float(params.get("from", 500.0)),
            float(params.get("to", 1800.0)),
            cue.duration,
            sr,
        )
    elif cue.kind == "bed":
        return _bed(cue.duration, sr) * cue.gain
    else:
        raise ValueError(f"unknown cue kind {cue.kind!r}")
    if mono.ndim == 1:
        mono = mono * cue.gain
        return np.stack([mono, mono], axis=1)
    return mono


def mix(cues: Sequence[Cue], duration: float, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Render the cue sheet onto a stereo bus of ``duration`` seconds."""
    total = int(round(duration * sr))
    bus = np.zeros((total, 2), dtype=np.float64)
    for cue in cues:
        start = max(0, int(round(cue.start * sr)))
        if start >= total:
            continue
        rendered = render_cue(cue, sr)
        available = min(rendered.shape[0], total - start)
        bus[start : start + available] += rendered[:available]
    peak = float(np.max(np.abs(bus))) if bus.size else 0.0
    if peak > 0.98:
        bus *= 0.98 / peak
    return bus


def write_wav(path: str | Path, samples: np.ndarray, sr: int = SAMPLE_RATE) -> Path:
    """Write a float stereo array as a 16-bit PCM WAV file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = np.clip(samples, -1.0, 1.0)
    pcm = (data * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(2)
        handle.setsampwidth(2)
        handle.setframerate(sr)
        handle.writeframes(pcm.tobytes())
    return path
