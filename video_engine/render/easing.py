"""Deterministic motion primitives for frame-accurate animation.

Every function here is a pure map from time to value. Nothing samples random
noise or reads wall-clock time, so the same timeline always produces the same
frames -- the property the QC pipeline relies on.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable, Iterable, Sequence

Easing = Callable[[float], float]


def clamp01(value: float) -> float:
    return 0.0 if value < 0.0 else 1.0 if value > 1.0 else value


def linear(t: float) -> float:
    return clamp01(t)


def smoothstep(t: float) -> float:
    t = clamp01(t)
    return t * t * (3.0 - 2.0 * t)


def ease_in_out_cubic(t: float) -> float:
    t = clamp01(t)
    if t < 0.5:
        return 4.0 * t * t * t
    return 1.0 - (-2.0 * t + 2.0) ** 3 / 2.0


def ease_out_cubic(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = clamp01(t)
    return t * t * t


def ease_out_expo(t: float) -> float:
    t = clamp01(t)
    return 1.0 if t >= 1.0 else 1.0 - 2.0 ** (-10.0 * t)


def ease_in_expo(t: float) -> float:
    t = clamp01(t)
    return 0.0 if t <= 0.0 else 2.0 ** (10.0 * t - 10.0)


def ease_out_quint(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 5


def ease_in_out_quint(t: float) -> float:
    t = clamp01(t)
    if t < 0.5:
        return 16.0 * t * t * t * t * t
    return 1.0 - (-2.0 * t + 2.0) ** 5 / 2.0


def ease_out_back(t: float, overshoot: float = 0.06) -> float:
    """Settle slightly past the target then come back (mechanical snaps)."""
    t = clamp01(t)
    c = overshoot + 1.0
    return 1.0 + c * (t - 1.0) ** 3 + overshoot * (t - 1.0) ** 2


def ease_in_out_sine(t: float) -> float:
    t = clamp01(t)
    return -(math.cos(math.pi * t) - 1.0) / 2.0


def damped_spring(t: float, frequency: float = 3.0, damping: float = 0.35) -> float:
    """Normalised damped oscillation; 0 at t=0, settles near 1."""
    if t <= 0.0:
        return 0.0
    w = frequency * math.tau
    decay = math.exp(-damping * w * t)
    return 1.0 - decay * (math.cos(w * t) + (damping / math.sqrt(1.0 - damping ** 2)) * math.sin(w * t))


def pulse(t: float, period: float, phase: float = 0.0, duty: float = 0.5) -> float:
    """Square pulse in [0, 1] with a given period and duty cycle."""
    if period <= 0:
        return 0.0
    position = (t / period + phase) % 1.0
    return 1.0 if position < duty else 0.0


def pingpong(t: float) -> float:
    """Triangle wave 0→1→0 over the unit interval."""
    t = clamp01(t)
    return 1.0 - abs(2.0 * t - 1.0)


@dataclass
class Key:
    time: float
    value: float
    easing: Easing = ease_in_out_cubic


@dataclass
class KeyTrack:
    """Piecewise keyframed scalar with per-segment easing.

    Values are interpolated in *time*, not frame index, so the same track can
    be sampled at any frame rate. A single-key track is constant.
    """

    keys: list[Key] = field(default_factory=list)

    def add(self, time: float, value: float, easing: Easing = ease_in_out_cubic) -> "KeyTrack":
        for key in self.keys:
            if abs(key.time - time) < 1e-9:
                key.value = float(value)
                key.easing = easing
                return self
        self.keys.append(Key(float(time), float(value), easing))
        self.keys.sort(key=lambda key: key.time)
        return self

    def __call__(self, t: float) -> float:
        if not self.keys:
            raise ValueError("KeyTrack has no keys")
        if t <= self.keys[0].time:
            return self.keys[0].value
        if t >= self.keys[-1].time:
            return self.keys[-1].value
        for left, right in zip(self.keys, self.keys[1:]):
            if left.time <= t <= right.time:
                span = right.time - left.time
                if span <= 1e-9:
                    return right.value
                local = (t - left.time) / span
                return left.value + (right.value - left.value) * right.easing(local)
        return self.keys[-1].value

    def at(self, time: float) -> float:  # explicit alias used by scene code
        return self(time)


@dataclass
class ValueTrack:
    """Vector-valued keyframed track (positions, scales, rotations)."""

    keys: list[tuple[float, tuple[float, ...]]] = field(default_factory=list)
    easing: Easing = ease_in_out_cubic

    def add(self, time: float, value: Sequence[float]) -> "ValueTrack":
        for index, (existing_time, _) in enumerate(self.keys):
            if abs(existing_time - time) < 1e-9:
                self.keys[index] = (float(time), tuple(float(v) for v in value))
                return self
        self.keys.append((float(time), tuple(float(v) for v in value)))
        self.keys.sort(key=lambda item: item[0])
        return self

    def __call__(self, t: float) -> tuple[float, ...]:
        if not self.keys:
            raise ValueError("ValueTrack has no keys")
        if t <= self.keys[0][0]:
            return self.keys[0][1]
        if t >= self.keys[-1][0]:
            return self.keys[-1][1]
        for (t0, v0), (t1, v1) in zip(self.keys, self.keys[1:]):
            if t0 <= t <= t1:
                span = t1 - t0
                local = 0.0 if span <= 1e-9 else (t - t0) / span
                f = self.easing(local)
                return tuple(a + (b - a) * f for a, b in zip(v0, v1))
        return self.keys[-1][1]


def window(t: float, start: float, end: float, fade_in: float = 0.0, fade_out: float = 0.0) -> float:
    """Envelope that is 0 outside [start, end] and ramps at both edges."""
    if end <= start:
        return 0.0
    if t < start or t > end:
        return 0.0
    value = 1.0
    if fade_in > 0 and start + fade_in < end:
        value *= smoothstep((t - start) / fade_in)
    if fade_out > 0 and end - fade_out > start:
        value *= smoothstep((end - t) / fade_out)
    return clamp01(value)


def pulse_window(t: float, start: float, end: float, attack: float = 0.05, release: float = 0.15) -> float:
    """A short accent envelope for ticks and impacts."""
    return window(t, start, end, attack, release)


def ramp(t: float, start: float, end: float, easing: Easing = linear) -> float:
    if end <= start:
        return 0.0
    return easing((t - start) / (end - start))


def stagger(t: float, index: int, delay: float, duration: float, easing: Easing = ease_out_cubic) -> float:
    """Progress of the i-th element in a staggered cascade."""
    return clamp01(ramp(t - index * delay, 0.0, duration, easing))
