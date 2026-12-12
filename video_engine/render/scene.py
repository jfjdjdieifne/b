"""The compositor: depth bands, camera projection, focus and finish.

Rendering a frame is a fixed pipeline:

1. each depth band is drawn in world coordinates (supersampled),
2. the band is projected through the camera with its own parallax factor,
3. off-focus bands are defocused according to the focus plane,
4. bands are merged far-to-near (occlusion falls out of depth order),
5. the result is downsampled to delivery geometry and graded.

Because bands are projected separately, a push-in or a track moves the
background at a different rate from the subject -- the depth cue that makes a
flat diagram read as a space rather than a slide.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Iterable, Sequence

from PIL import Image, ImageDraw

from .camera import CameraState, CameraTrack, apply_camera, defocus, focus_radius
from .easing import KeyTrack
from .layers import Layer, VectorLayer, composite_band, haze

BAND_DEPTHS = (0.17, 0.50, 0.83)


@dataclass
class Scene:
    width: int = 1920
    height: int = 1080
    supersample: float = 1.5
    parallax_strength: float = 0.42
    haze: tuple[float, float, float] = (0.34, 0.16, 0.0)
    camera: CameraTrack = field(default_factory=CameraTrack)
    layers: list[Layer] = field(default_factory=list)
    grade: dict[str, float] = field(default_factory=dict)
    overlay: Callable[[ImageDraw.ImageDraw, float, float], None] | None = None

    def __post_init__(self) -> None:
        if not self.layers:
            self.layers = []
        if self.camera.position.keys == [] if hasattr(self.camera, "position") else True:
            self.camera.move(0.0, 0.0, 0.0, zoom=1.0, focus=1.0)

    # ---------------------------------------------------------------- layers
    def add(self, layer: Layer) -> "Scene":
        self.layers.append(layer)
        return self

    def add_many(self, layers: Iterable[Layer]) -> "Scene":
        self.layers.extend(layers)
        return self

    def bands(self) -> list[list[Layer]]:
        grouped: list[list[Layer]] = [[], [], []]
        for layer in self.layers:
            grouped[__import__("video_engine.render.layers", fromlist=["band_index"]).band_index(layer.depth)].append(layer)
        return grouped

    # --------------------------------------------------------------- camera
    def move(
        self,
        time: float,
        x: float,
        y: float,
        *,
        zoom: float | None = None,
        rotation: float | None = None,
        focus: float | None = None,
    ) -> "Scene":
        self.camera.move(time, x, y, zoom=zoom, rotation=rotation, focus=focus)
        return self

    def hold(self, time: float, *, zoom: float | None = None, focus: float | None = None) -> "Scene":
        return self.move(time, self.camera.position(time)[0], self.camera.position(time)[1],
                         zoom=zoom, focus=focus)

    # -------------------------------------------------------------- geometry
    @property
    def world_size(self) -> tuple[int, int]:
        return (int(round(self.width * self.supersample)), int(round(self.height * self.supersample)))

    def _empty_band(self, band: int) -> Image.Image:
        return Image.new("RGBA", self.world_size, (0, 0, 0, 0))

    # -------------------------------------------------------------- render
    def render_band(self, t: float, band: int, *, static: bool = False) -> Image.Image:
        """Draw one depth band and project it through the camera."""
        canvas = composite_band(self.bands()[band], t, self.world_size)
        state = self.camera.at(t)
        depth = BAND_DEPTHS[band]
        if not static:
            state = self._clamp_to_world(state, depth)
        if state.zoom != 1.0 or state.rotation or state.x or state.y:
            canvas = apply_camera(canvas, state, depth, parallax_strength=self.parallax_strength)
        radius = focus_radius(depth, state.focus)
        if radius > 0.5:
            canvas = defocus(canvas, radius)
        amount = self.haze[0] if band == 0 else 0.0
        if amount > 0:
            canvas = haze(canvas, amount)
        return canvas

    def _clamp_to_world(self, state: CameraState, depth: float) -> CameraState:
        """Keep the projected view inside the world canvas.

        A camera that looks past the edge of the drawn world would sample
        transparent pixels and produce black borders; clamping the look-at
        point to the visible region is the standard guard for frame-based
        renderers.
        """
        from .camera import parallax_factor

        scale = state.zoom * parallax_factor(depth, self.parallax_strength)
        if scale <= 1e-6:
            return state
        half_w = self.world_size[0] / (2.0 * scale)
        half_h = self.world_size[1] / (2.0 * scale)
        # Keep a two-pixel margin so the resampling filter never samples the
        # transparent border of the world canvas.
        margin_x = min(2.0, max(0.0, (self.world_size[0] - 2 * half_w) / 2.0))
        margin_y = min(2.0, max(0.0, (self.world_size[1] - 2 * half_h) / 2.0))
        parallax = parallax_factor(depth, self.parallax_strength)
        world_x = min(max(state.x * parallax, half_w + margin_x), self.world_size[0] - half_w - margin_x)
        world_y = min(max(state.y * parallax, half_h + margin_y), self.world_size[1] - half_h - margin_y)
        x = world_x / parallax
        y = world_y / parallax
        return CameraState(x=x, y=y, zoom=state.zoom, rotation=state.rotation, focus=state.focus)

    def render_world(self, t: float) -> Image.Image:
        """Composite all bands at supersampled world resolution."""
        composed = self._empty_band(0)
        for band in (0, 1, 2):
            composed = Image.alpha_composite(composed, self.render_band(t, band))
        return composed

    def render(self, t: float, *, finish: bool = True) -> Image.Image:
        """Return an RGB frame at delivery geometry."""
        world = self.render_world(t)
        if self.supersample != 1.0:
            delivered = world.resize((self.width, self.height), Image.Resampling.LANCZOS)
        else:
            delivered = world
        rgb = delivered.convert("RGB")
        if self.overlay is not None:
            draw = ImageDraw.Draw(rgb)
            self.overlay(draw, t, 1.0)
        if finish:
            rgb = self._finish(rgb)
        return rgb

    def _finish(self, image: Image.Image) -> Image.Image:
        """Vignette only; grain is added by the scene script when wanted."""
        strength = self.grade.get("vignette", 0.0)
        if strength <= 0:
            return image
        import numpy as np

        width, height = image.size
        yy, xx = np.mgrid[0:height, 0:width]
        cx, cy = width / 2.0, height / 2.0
        radius = np.sqrt(((xx - cx) / (width * 0.62)) ** 2 + ((yy - cy) / (height * 0.62)) ** 2)
        fall = np.clip((radius - 0.55) / 0.45, 0.0, 1.0)
        mask = (255.0 * (1.0 - strength * fall * fall)).astype(np.uint8)
        return Image.composite(image, Image.new("RGB", image.size, (0, 0, 0)), Image.fromarray(mask, "L"))

    def render_range(self, start_frame: int, end_frame: int, fps: int, directory: str) -> list[str]:
        """Render an inclusive frame range and write ``f%05d.png`` files."""
        import os

        os.makedirs(directory, exist_ok=True)
        written = []
        for frame in range(start_frame, end_frame + 1):
            t = frame / fps
            image = self.render(t)
            path = os.path.join(directory, f"f{frame:05d}.png")
            image.save(path)
            written.append(path)
        return written
