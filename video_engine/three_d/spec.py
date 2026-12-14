"""Scene specification for the real-time 3D renderer.

A scene is data, not code: the director (or a compiled explanation plan)
produces this document, the renderer turns it into pixels. Nothing here is
specific to one film.

Coordinates are metres, right-handed, +Y up, camera looks down -Z in its own
space. Angles are degrees.

    {
      "name": "packet_journey",
      "duration": 4.0, "fps": 24, "width": 1280, "height": 720,
      "camera": {
        "position": [0, 2.2, 9], "target": [0, 1.1, 0], "fov": 42,
        "keys": [ {"t": 0, "position": [...], "target": [...]}, ... ],
        "shake": {"amplitude": 0.02, "frequency": 0.7}
      },
      "objects": [
        {"id": "tower", "shape": "cylinder", "material": "concrete",
         "position": [0, 0, -6], "scale": [0.8, 2.4, 0.8]},
        {"id": "packet", "shape": "sphere", "material": "emissive",
         "position": [0, 1.1, 0], "scale": 0.12,
         "path": [{"t": 0, "position": [...]}, {"t": 4, "position": [...]}]}
      ],
      "materials": {
        "concrete": {"albedo": [0.16, 0.18, 0.22], "roughness": 0.7},
        "emissive": {"albedo": [1.0, 0.72, 0.32], "emission": 4.0}
      },
      "lights": [
        {"type": "directional", "direction": [-0.4, -1, -0.3], "colour": [1, .96, .9], "intensity": 2.2},
        {"type": "point", "position": [0, 2, 0], "colour": [1, .7, .35], "intensity": 12}
      ],
      "environment": {"ambient": [0.06, 0.07, 0.1], "fog": {"colour": [0.02,0.03,0.05], "density": 0.035}},
      "render": {"samples": 4, "supersample": 1.5, "shadows": true, "aperture": 0.02}
    }
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

SHAPES = ("box", "sphere", "cylinder", "cone", "torus", "plane", "grid_plane",
          "sweep", "extrude", "revolve", "loft", "icosphere", "superellipsoid", "helix", "terrain")


class SceneError(ValueError):
    """Raised when a scene document cannot produce a render."""


def _vec3(value: Any, context: str) -> tuple[float, float, float]:
    if isinstance(value, (int, float)):
        return (float(value),) * 3
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise SceneError(f"{context}: expected a number or [x, y, z]")
    return tuple(float(component) for component in value)  # type: ignore[return-value]


def _rgb(value: Any, context: str) -> tuple[float, float, float]:
    if value is None:
        return (1.0, 1.0, 1.0)
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise SceneError(f"{context}: colour must be [r, g, b] in 0..1")
    return tuple(float(component) for component in value)  # type: ignore[return-value]


@dataclass
class Material:
    albedo: tuple[float, float, float] = (0.7, 0.7, 0.7)
    roughness: float = 0.6
    metallic: float = 0.0
    emission: float = 0.0
    emission_colour: tuple[float, float, float] = (1.0, 0.9, 0.8)
    opacity: float = 1.0

    @classmethod
    def from_dict(cls, raw: dict[str, Any], key: str) -> "Material":
        return cls(
            albedo=_rgb(raw.get("albedo", [0.7, 0.7, 0.7]), f"material {key}.albedo"),
            roughness=float(raw.get("roughness", 0.6)),
            emission_colour=_rgb(raw.get("emission_colour"), f"material {key}.emission_colour"),
            metallic=float(raw.get("metallic", 0.0)),
            emission=float(raw.get("emission", 0.0)),
            opacity=float(raw.get("opacity", 1.0)),
        )


@dataclass
class Keyframe:
    t: float
    position: tuple[float, float, float]
    target: tuple[float, float, float] | None = None
    scale: float | None = None


@dataclass
class SceneObject:
    id: str
    shape: str
    material: str
    position: tuple[float, float, float] = (0.0, 0.0, 0.0)
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0)
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0)  # degrees XYZ euler
    path: list[Keyframe] = field(default_factory=list)
    params: dict[str, Any] = field(default_factory=dict)   # procedural shape parameters
    casts_shadow: bool = True
    visible: bool = True

    def state(self, t: float) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
        """Interpolated (position, scale) at time ``t`` using smooth easing between keys."""
        if not self.path:
            return self.position, self.scale
        keys = self.path
        if t <= keys[0].t:
            base = keys[0]
            return base.position, self.scale if base.scale is None else (base.scale,) * 3
        if t >= keys[-1].t:
            base = keys[-1]
            return base.position, self.scale if base.scale is None else (base.scale,) * 3
        for index in range(len(keys) - 1):
            a, b = keys[index], keys[index + 1]
            if a.t <= t <= b.t:
                span = max(1e-6, b.t - a.t)
                u = (t - a.t) / span
                u = u * u * (3 - 2 * u)  # smoothstep
                position = tuple(a.position[i] + (b.position[i] - a.position[i]) * u for i in range(3))
                if a.scale is None and b.scale is None:
                    scale = self.scale
                else:
                    start = self.scale[0] if a.scale is None else a.scale
                    end = self.scale[0] if b.scale is None else b.scale
                    scale = (start + (end - start) * u,) * 3
                return position, scale  # type: ignore[return-value]
        return self.position, self.scale


@dataclass
class Light:
    type: str = "directional"           # directional | point | spot | area
    direction: tuple[float, float, float] = (-0.4, -1.0, -0.3)
    position: tuple[float, float, float] = (0.0, 4.0, 0.0)
    colour: tuple[float, float, float] = (1.0, 1.0, 1.0)
    intensity: float = 1.0
    radius: float = 0.5
    size: float = 2.0                   # half-extent of an area light


@dataclass
class CameraSpec:
    position: tuple[float, float, float] = (0.0, 1.6, 6.0)
    target: tuple[float, float, float] = (0.0, 1.0, 0.0)
    fov: float = 45.0
    keys: list[Keyframe] = field(default_factory=list)
    shake_amplitude: float = 0.0
    shake_frequency: float = 0.6
    focus_distance: float | None = None

    def state(self, t: float) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
        if not self.keys:
            position, target = self.position, self.target
        else:
            keys = self.keys
            if t <= keys[0].t:
                position, target = keys[0].position, keys[0].target or self.target
            elif t >= keys[-1].t:
                position, target = keys[-1].position, keys[-1].target or self.target
            else:
                position, target = self.position, self.target
                for index in range(len(keys) - 1):
                    a, b = keys[index], keys[index + 1]
                    if a.t <= t <= b.t:
                        span = max(1e-6, b.t - a.t)
                        u = (t - a.t) / span
                        u = u * u * (3 - 2 * u)
                        pa = a.position
                        pb = b.position
                        ta = a.target or self.target
                        tb = b.target or ta
                        position = tuple(pa[i] + (pb[i] - pa[i]) * u for i in range(3))
                        target = tuple(ta[i] + (tb[i] - ta[i]) * u for i in range(3))
                        break
        if self.shake_amplitude:
            # deterministic handheld drift: sums of incommensurate sines
            phase = t * self.shake_frequency
            dx = self.shake_amplitude * (math.sin(phase * 2.1) + 0.5 * math.sin(phase * 5.3))
            dy = self.shake_amplitude * (math.sin(phase * 1.7 + 1.1) + 0.5 * math.sin(phase * 4.1))
            position = (position[0] + dx, position[1] + dy, position[2])
        return position, target  # type: ignore[return-value]


@dataclass
class SceneSpec:
    name: str
    duration: float = 4.0
    fps: int = 24
    width: int = 1280
    height: int = 720
    camera: CameraSpec = field(default_factory=CameraSpec)
    objects: list[SceneObject] = field(default_factory=list)
    materials: dict[str, Material] = field(default_factory=dict)
    lights: list[Light] = field(default_factory=list)
    ambient: tuple[float, float, float] = (0.05, 0.06, 0.09)
    fog_colour: tuple[float, float, float] = (0.01, 0.02, 0.03)
    fog_density: float = 0.0
    samples: int = 2
    supersample: float = 1.5
    shadows: bool = True
    aperture: float = 0.0
    exposure: float = 1.0
    path_depth: int = 6
    background: tuple[float, float, float] = (0.01, 0.015, 0.025)
    sky_top: tuple[float, float, float] | None = None
    sky_bottom: tuple[float, float, float] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "SceneSpec":
        if not isinstance(raw, dict):
            raise SceneError("scene must be a JSON object")
        camera_raw = raw.get("camera", {}) or {}
        camera = CameraSpec(
            position=_vec3(camera_raw.get("position", [0, 1.6, 6]), "camera.position"),
            target=_vec3(camera_raw.get("target", [0, 1, 0]), "camera.target"),
            fov=float(camera_raw.get("fov", 45.0)),
            keys=[
                Keyframe(
                    t=float(item.get("t", 0.0)),
                    position=_vec3(item.get("position", camera_raw.get("position", [0, 1.6, 6])), "camera key.position"),
                    target=_vec3(item["target"], "camera key.target") if item.get("target") else None,
                )
                for item in camera_raw.get("keys", [])
            ],
            shake_amplitude=float((camera_raw.get("shake") or {}).get("amplitude", 0.0)),
            shake_frequency=float((camera_raw.get("shake") or {}).get("frequency", 0.6)),
            focus_distance=camera_raw.get("focus_distance"),
        )
        materials = {
            key: Material.from_dict(value, key) for key, value in (raw.get("materials") or {}).items()
        }
        objects: list[SceneObject] = []
        for item in raw.get("objects", []):
            shape = item.get("shape", "box")
            if shape not in SHAPES:
                raise SceneError(f"object {item.get('id', '?')}: unknown shape {shape!r}")
            objects.append(
                SceneObject(
                    id=str(item.get("id", f"object{len(objects)}")),
                    shape=shape,
                    material=str(item.get("material", "default")),
                    position=_vec3(item.get("position", [0, 0, 0]), "object.position"),
                    scale=_vec3(item.get("scale", [1, 1, 1]), "object.scale"),
                    rotation=_vec3(item.get("rotation", [0, 0, 0]), "object.rotation"),
                    params=dict(item.get("params") or {}),
                    path=[
                        Keyframe(
                            t=float(key.get("t", 0.0)),
                            position=_vec3(key.get("position", item.get("position", [0, 0, 0])), "object key.position"),
                            scale=(float(key["scale"]) if key.get("scale") is not None else None),
                        )
                        for key in item.get("path", [])
                    ],
                    casts_shadow=bool(item.get("casts_shadow", True)),
                    visible=bool(item.get("visible", True)),
                )
            )
        lights = [
            Light(
                type=str(item.get("type", "directional")),
                direction=_vec3(item.get("direction", [-0.4, -1, -0.3]), "light.direction"),
                position=_vec3(item.get("position", [0, 4, 0]), "light.position"),
                colour=_rgb(item.get("colour", [1, 1, 1]), "light.colour"),
                intensity=float(item.get("intensity", 1.0)),
                radius=float(item.get("radius", 0.5)),
                size=float(item.get("size", 2.0)),
            )
            for item in raw.get("lights", [])
        ]
        render = raw.get("render", {}) or {}
        environment = raw.get("environment", {}) or {}
        fog = environment.get("fog", {}) or {}
        spec = cls(
            name=str(raw.get("name", "scene")),
            duration=float(raw.get("duration", 4.0)),
            fps=int(raw.get("fps", 24)),
            width=int(raw.get("width", 1280)),
            height=int(raw.get("height", 720)),
            camera=camera,
            objects=objects,
            materials=materials,
            lights=lights,
            ambient=_rgb(environment.get("ambient", [0.05, 0.06, 0.09]), "environment.ambient"),
            fog_colour=_rgb(fog.get("colour", [0.01, 0.02, 0.03]), "environment.fog.colour"),
            fog_density=float(fog.get("density", 0.0)),
            samples=int(render.get("samples", 2)),
            supersample=float(render.get("supersample", 1.5)),
            shadows=bool(render.get("shadows", True)),
            aperture=float(render.get("aperture", 0.0)),
            exposure=float(render.get("exposure", 1.0)),
            path_depth=int(render.get("path_depth", 6)),
            background=_rgb(raw.get("background", environment.get("background", [0.01, 0.015, 0.025])), "background"),
            sky_top=_rgb(environment["sky"][0], "environment.sky[0]") if environment.get("sky") else None,
            sky_bottom=_rgb(environment["sky"][1], "environment.sky[1]") if environment.get("sky") else None,
            metadata=raw.get("metadata", {}) or {},
        )
        spec.validate()
        return spec

    @classmethod
    def load(cls, path: str | Path) -> "SceneSpec":
        with open(path, encoding="utf-8") as handle:
            return cls.from_dict(json.load(handle))

    def validate(self) -> None:
        problems: list[str] = []
        if self.duration <= 0:
            problems.append("duration must be positive")
        if self.fps <= 0:
            problems.append("fps must be positive")
        if self.width < 16 or self.height < 16:
            problems.append("resolution too small")
        if not self.objects:
            problems.append("scene has no objects")
        for item in self.objects:
            if item.material not in self.materials:
                problems.append(f"object {item.id}: unknown material {item.material!r}")
        if not self.lights:
            problems.append("scene has no lights (renders would be black)")
        if problems:
            raise SceneError("; ".join(problems))

    def material(self, key: str) -> Material:
        return self.materials.get(key, Material())
