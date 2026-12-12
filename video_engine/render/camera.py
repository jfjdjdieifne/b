"""Motivated camera model: keyframed position, lens and focus plane.

A camera in this engine is a *depth-aware* transform, not a crop. Each depth
band is projected with its own parallax factor, so an orbit or a push-in
separates foreground from background instead of sliding a flat picture. The
focus plane drives per-band defocus, which is what makes a rack focus read as
a change of attention rather than a dissolve.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Sequence

from PIL import Image, ImageFilter

from .easing import Easing, KeyTrack, ValueTrack

# Depth units: 0.0 = far plane, 1.0 = the plane the camera focuses on.
REFERENCE_DEPTH = 1.0


def parallax_factor(depth: float, strength: float = 0.42) -> float:
    """Relative translation of a layer per unit of camera translation.

    ``strength`` is how strongly depth separates planes; 0 collapses the
    stack to a flat 2D camera.
    """
    return 1.0 + (depth - REFERENCE_DEPTH) * strength


def focus_radius(depth: float, focus: float, strength: float = 9.0, max_radius: float = 48.0) -> float:
    """Blur radius (in pixels at delivery scale) for a band off the focus plane."""
    distance = abs(depth - focus)
    if distance <= 1e-6:
        return 0.0
    return min(max_radius, strength * distance ** 1.6)


@dataclass
class CameraState:
    x: float = 0.0
    y: float = 0.0
    zoom: float = 1.0
    rotation: float = 0.0
    focus: float = REFERENCE_DEPTH


@dataclass
class CameraTrack:
    """Keyframed camera with independent easing per property."""

    position: ValueTrack = field(default_factory=ValueTrack)
    zoom: KeyTrack = field(default_factory=KeyTrack)
    rotation: KeyTrack = field(default_factory=KeyTrack)
    focus: KeyTrack = field(default_factory=KeyTrack)
    parallax_strength: float = 0.42

    def __post_init__(self) -> None:
        if not self.position.keys:
            self.position.add(0.0, (0.0, 0.0))
        if not self.zoom.keys:
            self.zoom.add(0.0, 1.0)
        if not self.rotation.keys:
            self.rotation.add(0.0, 0.0)
        if not self.focus.keys:
            self.focus.add(0.0, REFERENCE_DEPTH)

    def at(self, t: float) -> CameraState:
        x, y = self.position(t)
        return CameraState(
            x=float(x),
            y=float(y),
            zoom=float(self.zoom(t)),
            rotation=float(self.rotation(t)),
            focus=float(self.focus(t)),
        )

    def move(
        self,
        time: float,
        x: float,
        y: float,
        *,
        zoom: float | None = None,
        rotation: float | None = None,
        focus: float | None = None,
    ) -> "CameraTrack":
        self.position.add(time, (x, y))
        if zoom is not None:
            self.zoom.add(time, zoom)
        if rotation is not None:
            self.rotation.add(time, rotation)
        if focus is not None:
            self.focus.add(time, focus)
        return self


def _affine(state: CameraState, depth: float, size: tuple[int, int], strength: float) -> tuple[float, ...]:
    width, height = size
    scale = state.zoom * parallax_factor(depth, strength)
    if abs(scale) < 1e-6:
        raise ValueError("camera scale collapsed")
    theta = math.radians(state.rotation)
    cos_t, sin_t = math.cos(theta), math.sin(theta)
    cam_x = state.x * parallax_factor(depth, strength)
    cam_y = state.y * parallax_factor(depth, strength)
    cx, cy = width / 2.0, height / 2.0
    # world = R^-1 * (screen - center) / scale + cam
    a = cos_t / scale
    b = sin_t / scale
    d = -sin_t / scale
    e = cos_t / scale
    c = cam_x - (cos_t * cx + sin_t * cy) / scale
    f = cam_y - (-sin_t * cx + cos_t * cy) / scale
    return (a, b, c, d, e, f)


def apply_camera(
    image: Image.Image,
    state: CameraState,
    depth: float = REFERENCE_DEPTH,
    *,
    parallax_strength: float = 0.42,
) -> Image.Image:
    """Project a world-space band through the camera onto delivery geometry."""
    coeffs = _affine(state, depth, image.size, parallax_strength)
    return image.transform(image.size, Image.Transform.AFFINE, coeffs, resample=Image.Resampling.BICUBIC)


def defocus(image: Image.Image, radius: float) -> Image.Image:
    """Approximate a lens blur cheaply: downscale, blur, upscale.

    A full-resolution Gaussian blur is several times slower per frame; the
    two-stage version is visually equivalent for defocus beyond the
    pixel-accurate range, which matters for the out-of-focus planes here.
    """
    if radius <= 0.5:
        return image
    factor = max(2, min(8, int(radius / 2.0) + 2))
    small = image.resize(
        (max(1, image.width // factor), max(1, image.height // factor)),
        Image.Resampling.BILINEAR,
    )
    blurred = small.filter(ImageFilter.GaussianBlur(radius / factor))
    return blurred.resize(image.size, Image.Resampling.BICUBIC)

