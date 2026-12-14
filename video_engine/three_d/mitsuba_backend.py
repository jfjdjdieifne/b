"""Mitsuba 3 backend: path-traced rendering of the same scene documents.

Why this exists: the native rasterizer in :mod:`video_engine.three_d.raster` does
direct lighting with one shadow map. Mitsuba 3 is a physically based CPU renderer
(BSD-3, `pip install mitsuba`) that adds global illumination, area lights with
real penumbra, microfacet metals, depth of field and spectral-correct colour — on
two CPU cores and with no GPU, no browser and no X server.

The contract is unchanged: a :class:`~video_engine.three_d.spec.SceneSpec` goes in,
frames come out. The same `backbone.json` can be rendered by either backend.

Approximations that are documented, not hidden:

* mesh emitters are not attach-able through the Python API in this build, so an
  emissive object is a lit diffuse mesh plus a spherical area light at its centre;
* a sky gradient is not available (no ``sky`` plugin in this wheel), so ambient
  light is a ``constant`` emitter and the sky is added at composite time by the
  rasterizer's gradient — the path-traced image keeps the constant background;
* no volumes/fog in this backend yet.
"""
from __future__ import annotations

import subprocess
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np

from ..graphics.compositor import ffmpeg_binary
from .primitives import mesh_for, rotation_matrix
from .spec import Material, SceneSpec

_VARIANT = "scalar_rgb"


def _mi():
    import mitsuba as mi

    if mi.variant() is None:
        mi.set_variant(_VARIANT)
    return mi


def available() -> dict[str, Any]:
    """Probe the real chain: module, variant, CPU rendering, ffmpeg."""
    checks: dict[str, Any] = {"mitsuba_module": False, "variant": None, "render_smoke": False, "ffmpeg": None}
    try:
        mi = _mi()
        checks["mitsuba_module"] = True
        checks["variant"] = mi.variant()
    except Exception as exc:                                  # pragma: no cover - dependency probe
        return {"ok": False, "reason": f"mitsuba import failed: {exc}", "checks": checks}
    checks["ffmpeg"] = ffmpeg_binary()
    try:
        mi.set_log_level(mi.LogLevel.Error)
        scene = mi.load_dict({
            "type": "scene",
            "integrator": {"type": "path", "max_depth": 2},
            "sensor": {"type": "perspective", "fov": 45,
                       "to_world": mi.ScalarTransform4f.look_at(origin=[0, 1.2, 3], target=[0, 0, 0], up=[0, 1, 0]),
                       "film": {"type": "hdrfilm", "width": 8, "height": 8}},
            "amb": {"type": "constant", "radiance": 0.2},
            "ball": {"type": "sphere", "bsdf": {"type": "diffuse", "reflectance": mi.ScalarColor3f(0.6)},
                     "to_world": mi.ScalarTransform4f.scale(0.4)},
        })
        image = np.array(mi.render(scene, spp=1))
        checks["render_smoke"] = bool(np.isfinite(image).all() and image.size > 0)
    except Exception as exc:                                  # pragma: no cover - dependency probe
        checks["render_smoke"] = False
        checks["reason"] = str(exc)[:300]
    ok = bool(checks["mitsuba_module"] and checks["render_smoke"] and checks["ffmpeg"])
    return {"ok": ok, "reason": "" if ok else "mitsuba render smoke test failed", "checks": checks,
            "renderer": "Mitsuba 3 path tracer (CPU, scalar_rgb) with ffmpeg encoding",
            "limitations": [
                "CPU path tracing: cost scales with resolution x samples",
                "mesh emitters approximated by a spherical area light at the object centre",
                "no volumetric fog in this backend yet",
            ]}


# --------------------------------------------------------------------------- materials
def _rgb(mi, colour) -> Any:
    return mi.ScalarColor3f(float(colour[0]), float(colour[1]), float(colour[2]))


def bsdf_dict(mi, material: Material) -> dict[str, Any]:
    """Map the engine's material model onto Mitsuba BSDFs."""
    albedo = _rgb(mi, material.albedo)
    alpha = float(np.clip(material.roughness, 0.02, 1.0))
    if material.metallic >= 0.35:
        return {"type": "roughconductor", "material": "Al", "alpha": alpha * alpha,
                "specular_reflectance": albedo}
    if material.emission > 0.0:
        # the mesh itself stays visible; the glow is carried by an area light
        return {"type": "diffuse", "reflectance": _rgb(mi, material.emission_colour)}
    return {"type": "roughplastic", "diffuse_reflectance": albedo, "alpha": alpha}


def _faces_match_normals(vertices: np.ndarray, normals: np.ndarray, faces: np.ndarray) -> bool:
    """True when the triangle winding agrees with the supplied shading normals.

    A whole mesh with inverted winding self-shadows completely in a path tracer:
    every shadow ray starts inside the surface. Checking the sign of
    ``dot(geometric_normal, shading_normal)`` per face catches that globally.
    """
    a = vertices[faces[:, 0]]
    b = vertices[faces[:, 1]]
    c = vertices[faces[:, 2]]
    geometric = np.cross(b - a, c - a)
    reference = normals[faces[:, 0]]
    dots = np.einsum("ij,ij->i", geometric, reference)
    return float((dots >= 0).mean()) >= 0.5


def _mesh_for_object(mi, name: str, spec: SceneSpec, obj) -> Any:
    mesh = mesh_for(obj.shape, obj.params)
    vertices = np.asarray(mesh.vertices, dtype=np.float32)
    normals = np.asarray(mesh.normals, dtype=np.float32)
    faces = np.asarray(mesh.faces, dtype=np.uint32)
    if not _faces_match_normals(vertices, normals, faces):
        faces = faces[:, ::-1].copy()
    m = mi.Mesh(name, vertex_count=len(vertices), face_count=len(faces), has_vertex_normals=True)
    params = mi.traverse(m)
    params["vertex_positions"] = vertices.ravel()
    params["vertex_normals"] = normals.ravel()
    params["faces"] = faces.ravel()
    params.update()
    return m, type(mesh)(vertices, normals, faces)


# --------------------------------------------------------------------------- scene
def build_scene_dict(spec: SceneSpec, t: float, *, width: int, height: int) -> dict[str, Any]:
    """Translate one frame of a scene document into a Mitsuba scene dictionary."""
    mi = _mi()
    T = mi.ScalarTransform4f
    position, target = spec.camera.state(t)

    sensor_type = "thinlens" if spec.aperture else "perspective"
    scene: dict[str, Any] = {
        "type": "scene",
        "integrator": {"type": "path", "max_depth": int(max(1, spec.path_depth))},
        "sensor": {
            "type": sensor_type,
            "fov": float(spec.camera.fov),
            "to_world": T.look_at(origin=list(position), target=list(target), up=[0.0, 1.0, 0.0]),
            "film": {"type": "hdrfilm", "width": int(width), "height": int(height),
                     "pixel_format": "rgb", "component_format": "float32", "sample_border": True},
        },
        "ambient": {"type": "constant", "radiance": _rgb(mi, spec.ambient)},
    }
    if spec.aperture:
        scene["sensor"]["aperture_radius"] = float(spec.aperture)
        scene["sensor"]["focus_distance"] = float(
            spec.camera.focus_distance or max(0.2, float(np.linalg.norm(np.subtract(target, position)))))

    for index, light in enumerate(spec.lights):
        colour = _rgb(mi, light.colour)
        scale = float(light.intensity)
        key = f"light_{index}"
        if light.type == "directional":
            scene[key] = {"type": "directional", "direction": list(light.direction),
                          "irradiance": colour * scale}
        elif light.type == "area":
            origin = np.asarray(light.position, dtype=float)
            direction = np.asarray(light.direction, dtype=float)
            aim = origin + direction / max(1e-6, float(np.linalg.norm(direction)))
            scene[key] = {
                "type": "rectangle",
                "emitter": {"type": "area", "radiance": colour * scale},
                "to_world": T.look_at(origin=list(origin), target=list(aim), up=[0.0, 1.0, 0.0])
                @ T.scale(float(light.size)),
            }
        elif light.type == "spot":
            origin = np.asarray(light.position, dtype=float)
            direction = np.asarray(light.direction, dtype=float)
            scene[key] = {"type": "spot", "intensity": colour * scale,
                          "to_world": T.look_at(origin=list(origin), target=list(origin + direction), up=[0, 1, 0]),
                          "cutoff_angle": float(np.degrees(np.arccos(0.5)))}
        else:
            scene[key] = {"type": "point", "position": list(light.position), "intensity": colour * scale}

    for index, obj in enumerate(spec.objects):
        if not obj.visible:
            continue
        material = spec.material(obj.material)
        name = f"obj_{index}_{obj.id}"
        mesh, local = _mesh_for_object(mi, name, spec, obj)
        origin, scale = obj.state(t)
        rotation = rotation_matrix(obj.rotation).astype(np.float64)
        world = (np.asarray(local.vertices, dtype=np.float64) * np.asarray(scale)) @ rotation.T + np.asarray(origin)
        params = mi.traverse(mesh)
        params["vertex_positions"] = world.astype(np.float32).ravel()
        params.update()
        mesh.set_bsdf(mi.load_dict(bsdf_dict(mi, material)))
        scene[name] = mesh

        if material.emission > 0.0:
            # A spherical stand-in light only makes sense for a roughly round,
            # compact emitter. For long sweeps (conduits, arches) it would sit
            # inside other geometry and every shadow ray would flicker: those
            # keep their emissive look without a stand-in light.
            extent = world.max(axis=0) - world.min(axis=0)
            smallest = float(np.min(np.abs(extent)))
            largest = float(np.max(np.abs(extent)))
            if smallest > 1e-4 and largest / smallest <= 2.5:
                radius = max(0.02, 0.45 * smallest)
                scene[f"glow_{index}_{obj.id}"] = {
                    "type": "sphere",
                    "to_world": T.translate(list(origin)).scale(radius),
                    "emitter": {"type": "area",
                                "radiance": _rgb(mi, material.emission_colour) * float(material.emission) * 0.7},
                }
    return scene


def tonemap(radiance: np.ndarray, exposure: float = 1.0, clamp: float = 24.0) -> np.ndarray:
    """ACES approximation + gamma with a highlight clamp.

    The clamp is a display decision, not a physical one: it removes single-sample
    fireflies without touching the lighting solution.
    """
    x = np.clip(np.asarray(radiance, dtype=np.float32), 0.0, clamp) * max(1e-4, exposure)
    mapped = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)
    return np.clip(mapped, 0.0, 1.0) ** (1.0 / 2.2)


def render_frame(spec: SceneSpec, t: float, *, spp: int = 16, width: int | None = None,
                 height: int | None = None, seed: int = 0) -> np.ndarray:
    mi = _mi()
    mi.set_log_level(mi.LogLevel.Error)
    scene = mi.load_dict(build_scene_dict(spec, t, width=width or spec.width, height=height or spec.height))
    image = np.array(mi.render(scene, spp=int(max(1, spp)), seed=int(seed)))
    return tonemap(image, spec.exposure)


def render_scene(spec: SceneSpec, output: str | Path, *, spp: int = 16, audio: str | None = None,
                 log: Callable[[str], None] | None = None, max_frames: int | None = None,
                 scale: float = 1.0) -> dict[str, Any]:
    """Render the whole scene to MP4 with Mitsuba, one frame at a time."""
    ffmpeg = ffmpeg_binary()
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not available")
    if not spec.width or not spec.height:
        raise ValueError("scene has no resolution")
    width = max(16, int(round(spec.width * scale / 2)) * 2)
    height = max(16, int(round(spec.height * scale / 2)) * 2)
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)

    total = int(round(spec.duration * spec.fps))
    if max_frames is not None:
        total = min(total, max_frames)
    if total <= 0:
        raise ValueError("scene duration must be positive")

    argv = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
            "-r", str(spec.fps), "-i", "pipe:0"]
    if audio:
        argv += ["-i", audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
    argv += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(destination)]

    process = subprocess.Popen(argv, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdin is not None
    started = time.time()
    try:
        for index in range(total):
            t = index / spec.fps
            frame = render_frame(spec, t, spp=spp, width=width, height=height, seed=index)
            rgb = (np.clip(frame, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
            process.stdin.write(rgb.tobytes())
            if log and (index % max(1, total // 8) == 0 or index == total - 1):
                log(f"[mitsuba] frame {index + 1}/{total} t={t:.2f}s spp={spp} "
                    f"({time.time() - started:.1f}s elapsed)")
        process.stdin.close()
    finally:
        stderr = process.stderr.read().decode("utf-8", "replace") if process.stderr else ""
        code = process.wait()
    if code != 0:
        raise RuntimeError(f"ffmpeg failed ({code}): {stderr[-2000:]}")

    elapsed = time.time() - started
    return {
        "output": str(destination), "backend": "mitsuba3", "frames": total, "fps": spec.fps,
        "seconds": total / spec.fps, "width": width, "height": height, "spp": spp,
        "bytes": destination.stat().st_size if destination.exists() else 0,
        "render_seconds": round(elapsed, 2), "seconds_per_frame": round(elapsed / max(1, total), 3),
        "scene": spec.name,
    }
