"""Motivated transitions.

A cut in this engine is never a fade by default. The four operators here each
carry an explanatory job:

* ``match_move`` keeps a moving object on screen across the cut, so the eye
  follows one subject while the setting changes.
* ``occlusion`` hides the change behind something that is genuinely in the
  scene (a passing panel, a door, a shoulder).
* ``focus_handoff`` transfers attention by defocusing the old plane and
  focusing the new one -- a change of *what matters*, not of image.
* ``crossfade`` is the honest fallback, reserved for time passing.

Every operator is deterministic and takes progress in [0, 1].
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image

from .camera import defocus


def crossfade(first: Image.Image, second: Image.Image, progress: float) -> Image.Image:
    """Linear dissolve; used only when neither subject nor motion motivates a cut."""
    p = _clamp(progress)
    if p <= 0:
        return first
    if p >= 1:
        return second
    a = np.asarray(first.convert("RGBA"), dtype=np.float32)
    b = np.asarray(second.convert("RGBA"), dtype=np.float32)
    out = a * (1.0 - p) + b * p
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")


def focus_handoff(
    first: Image.Image,
    second: Image.Image,
    progress: float,
    *,
    first_blur: float = 14.0,
    second_blur: float = 14.0,
) -> Image.Image:
    """Defocus the outgoing plane while focusing the incoming one.

    The two images are blurred in opposite directions and dissolved in
    sync, so the moment of sharpness lands on the new subject.
    """
    p = _clamp(progress)
    if p <= 0:
        return defocus(first, first_blur) if first_blur else first
    if p >= 1:
        return defocus(second, second_blur * (1.0 - p) * 2.0) if second_blur else second
    outgoing = defocus(first, first_blur * (1.0 - p))
    incoming = defocus(second, second_blur * p)
    return crossfade(outgoing, incoming, p)


def occlusion_wipe(
    first: Image.Image,
    second: Image.Image,
    progress: float,
    *,
    direction: str = "right",
    edge_softness: float = 24.0,
) -> Image.Image:
    """Reveal ``second`` behind a moving soft edge.

    The softness is the width of the feathered boundary; a real occluder would
    also cast a shadow, which the scene layer supplies.
    """
    p = _clamp(progress)
    if p <= 0:
        return first
    if p >= 1:
        return second
    width, height = second.size
    axis = 0 if direction in ("right", "left") else 1
    size = width if axis == 0 else height
    edge = p * size
    mask = np.zeros((height, width), dtype=np.float32)
    if axis == 0:
        positions = np.arange(width, dtype=np.float32)
    else:
        positions = np.arange(height, dtype=np.float32)[:, None]
    if direction in ("right", "down"):
        falloff = np.clip((edge - positions) / max(1.0, edge_softness), 0.0, 1.0)
    else:
        falloff = np.clip((positions - edge) / max(1.0, edge_softness), 0.0, 1.0)
    if axis == 0:
        mask[:] = falloff[None, :]
    else:
        mask[:] = falloff
    alpha = np.asarray(first.convert("RGBA"), dtype=np.float32).copy()
    reveal = np.asarray(second.convert("RGBA"), dtype=np.float32)
    out = alpha * (1.0 - mask[..., None]) + reveal * mask[..., None]
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")


def match_move(first: Image.Image, second: Image.Image, progress: float, *, drift: float = 0.0) -> Image.Image:
    """Hold ``first`` while ``second`` slides in from ``drift`` pixels.

    Used when a moving subject (a packet, a hand) continues across the cut:
    the incoming frame is offset so the subject's world position is preserved
    for the first few frames, then settles.
    """
    p = _clamp(progress)
    if p <= 0:
        return first
    if p >= 1:
        return second
    offset = int(round(drift * (1.0 - p)))
    shifted = Image.new(second.mode, second.size, (0, 0, 0, 0))
    shifted.paste(second, (offset, 0))
    return crossfade(first, shifted, p)


def _clamp(value: float) -> float:
    return 0.0 if value < 0.0 else 1.0 if value > 1.0 else value
