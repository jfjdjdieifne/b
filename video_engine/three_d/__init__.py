"""Real 3D rendering: parametric scenes, a software rasterizer, and encoding."""
from .raster import Frame, render_frame
from .renderer import probe, render_scene
from .spec import CameraSpec, Keyframe, Light, Material, SceneError, SceneObject, SceneSpec

__all__ = [
    "Frame", "render_frame", "probe", "render_scene",
    "CameraSpec", "Keyframe", "Light", "Material", "SceneError", "SceneObject", "SceneSpec",
]
