"""Software 3D rasterizer: geometry, camera, lighting, shadows, depth of field.

This is real 3D, not a photograph moving: triangles are transformed into world
space, projected through a camera that actually moves, depth-tested with a
z-buffer, shaded with per-pixel normals, shadow-mapped, fogged and tone-mapped.
Motion blur and depth of field come from jittered temporal/spatial samples.

It exists because this machine has no GPU, no Chromium and no working Blender
(the ``bpy`` wheel needs X11 libraries we cannot install). It is deliberately
small: enough to light and shoot an authored scene, not a production renderer.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .primitives import mesh_for, rotation_matrix
from .spec import SceneSpec


def _normalise(v: np.ndarray) -> np.ndarray:
    length = np.linalg.norm(v)
    return v / length if length > 1e-9 else v


def camera_basis(position, target, up=(0.0, 1.0, 0.0)):
    """right, up, forward basis for a look-at camera."""
    forward = _normalise(np.asarray(target, dtype=np.float64) - np.asarray(position, dtype=np.float64))
    right = np.cross(forward, np.asarray(up, dtype=np.float64))
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0.0, 0.0])
    right = _normalise(right)
    true_up = np.cross(right, forward)
    return right, true_up, forward


@dataclass
class Frame:
    colour: np.ndarray    # (H, W, 3) float32, display-referred 0..1
    depth: np.ndarray     # (H, W) float32, camera-space distance
    triangles: int


def scene_triangles(spec: SceneSpec, t: float):
    """Flatten all visible objects into world-space triangles at time ``t``."""
    vertices, normals, material_index, emission = [], [], [], []
    material_names = list(spec.materials)
    for obj in spec.objects:
        if not obj.visible:
            continue
        mesh = mesh_for(obj.shape, obj.params)
        position, scale = obj.state(t)
        rotation = rotation_matrix(obj.rotation)
        world = (mesh.vertices * np.asarray(scale, dtype=np.float32)) @ rotation.T + np.asarray(position, np.float32)
        world_normals = mesh.normals @ rotation.T
        faces = mesh.faces
        vertices.append(world[faces])
        normals.append(world_normals[faces])
        index = material_names.index(obj.material)
        material_index.append(np.full(len(faces), index, dtype=np.int32))
        emission.append(np.full(len(faces), spec.material(obj.material).emission, dtype=np.float32))
    if not vertices:
        return (np.zeros((0, 3, 3), np.float32), np.zeros((0, 3, 3), np.float32),
                np.zeros((0,), np.int32), np.zeros((0,), np.float32))
    return (np.concatenate(vertices), np.concatenate(normals),
            np.concatenate(material_index), np.concatenate(emission))


def _material_tables(spec: SceneSpec):
    names = list(spec.materials)
    albedo = np.array([spec.material(name).albedo for name in names] or [[0.7, 0.7, 0.7]], dtype=np.float32)
    roughness = np.array([spec.material(name).roughness for name in names] or [0.6], dtype=np.float32)
    metallic = np.array([spec.material(name).metallic for name in names] or [0.0], dtype=np.float32)
    emission_colour = np.array([spec.material(name).emission_colour for name in names] or [[1.0, 0.9, 0.8]],
                               dtype=np.float32)
    return albedo, roughness, metallic, emission_colour


def _rasterize(screen_xy: np.ndarray, depth: np.ndarray, width: int, height: int,
               perspective: bool = True):
    """Z-buffer rasterizer.

    ``screen_xy`` (T, 3, 2), ``depth`` (T, 3) positive distances.
    Returns per-pixel depth, triangle index and perspective-correct barycentrics.
    """
    depth_buffer = np.full((height, width), np.inf, dtype=np.float32)
    index_buffer = np.full((height, width), -1, dtype=np.int32)
    bary_buffer = np.zeros((height, width, 3), dtype=np.float32)

    if len(screen_xy) == 0:
        return depth_buffer, index_buffer, bary_buffer

    min_x = np.maximum(np.floor(screen_xy[:, :, 0].min(axis=1)), 0).astype(np.int32)
    max_x = np.minimum(np.ceil(screen_xy[:, :, 0].max(axis=1)), width - 1).astype(np.int32)
    min_y = np.maximum(np.floor(screen_xy[:, :, 1].min(axis=1)), 0).astype(np.int32)
    max_y = np.minimum(np.ceil(screen_xy[:, :, 1].max(axis=1)), height - 1).astype(np.int32)

    for triangle in range(len(screen_xy)):
        x0, x1 = int(min_x[triangle]), int(max_x[triangle])
        y0, y1 = int(min_y[triangle]), int(max_y[triangle])
        if x1 <= x0 or y1 <= y0:
            continue
        (ax, ay), (bx, by), (cx, cy) = screen_xy[triangle]
        determinant = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(determinant) < 1e-9:
            continue
        xs = np.arange(x0, x1 + 1, dtype=np.float32) + 0.5
        ys = np.arange(y0, y1 + 1, dtype=np.float32) + 0.5
        gx, gy = np.meshgrid(xs, ys)
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / determinant
        w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / determinant
        w2 = 1.0 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        z = depth[triangle]
        if perspective:
            inverse = w0 / z[0] + w1 / z[1] + w2 / z[2]
            pixel_depth = np.where(np.abs(inverse) > 1e-9,
                                   1.0 / np.maximum(inverse, 1e-9), np.inf).astype(np.float32)
        else:
            # orthographic depth is linear in screen space; using 1/z here would bias it
            pixel_depth = (w0 * z[0] + w1 * z[1] + w2 * z[2]).astype(np.float32)
        region = depth_buffer[y0:y1 + 1, x0:x1 + 1]
        closer = inside & (pixel_depth < region)
        if not closer.any():
            continue
        region[closer] = pixel_depth[closer]
        index_buffer[y0:y1 + 1, x0:x1 + 1][closer] = triangle
        bary = bary_buffer[y0:y1 + 1, x0:x1 + 1]
        if perspective:
            scale = np.where(np.abs(inverse) > 1e-9, 1.0 / np.maximum(inverse, 1e-9), 0.0)
        else:
            scale = np.ones_like(w0)
        for channel, (weight, vertex_depth) in enumerate(zip((w0, w1, w2), z)):
            # perspective-correct barycentrics: (w_i / z_i) / sum(w / z)
            bary[..., channel][closer] = (weight / max(float(vertex_depth), 1e-9) * scale)[closer]
    return depth_buffer, index_buffer, bary_buffer


def clip_near(cam: np.ndarray, normals: np.ndarray, materials: np.ndarray,
              emissions: np.ndarray, near: float):
    """Clip triangles against the near plane instead of dropping them.

    Without this, any large surface that straddles the camera position (a ground
    plane, a tunnel, a wall) disappears entirely, which also removes the surface
    shadows would fall on.
    """
    inside = cam[..., 2] > near
    counts = inside.sum(axis=1)
    whole = counts == 3
    out_cam = [cam[whole]]
    out_normals = [normals[whole]]
    out_materials = [materials[whole]]
    out_emissions = [emissions[whole]]

    partial = np.nonzero((counts > 0) & (counts < 3))[0]
    extra_cam, extra_normals, extra_materials, extra_emissions = [], [], [], []
    for index in partial:
        polygon = []
        for k in range(3):
            nxt = (k + 1) % 3
            if inside[index, k]:
                polygon.append((cam[index, k], normals[index, k]))
            if inside[index, k] != inside[index, nxt]:
                a, b = cam[index, k], cam[index, nxt]
                span = b[2] - a[2]
                if abs(span) < 1e-9:
                    continue
                t = (near - a[2]) / span
                polygon.append((a + t * (b - a), normals[index, k] + t * (normals[index, nxt] - normals[index, k])))
        for fan in range(1, len(polygon) - 1):
            extra_cam.append([polygon[0][0], polygon[fan][0], polygon[fan + 1][0]])
            extra_normals.append([polygon[0][1], polygon[fan][1], polygon[fan + 1][1]])
            extra_materials.append(materials[index])
            extra_emissions.append(emissions[index])
    if extra_cam:
        out_cam.append(np.asarray(extra_cam, dtype=np.float32))
        out_normals.append(np.asarray(extra_normals, dtype=np.float32))
        out_materials.append(np.asarray(extra_materials, dtype=np.int32))
        out_emissions.append(np.asarray(extra_emissions, dtype=np.float32))

    final_cam = np.concatenate(out_cam)
    return (final_cam,
            np.concatenate(out_normals),
            np.concatenate(out_materials),
            np.concatenate(out_emissions))


def _project(vertices_cam: np.ndarray, focal: float, width: int, height: int):
    depth = vertices_cam[..., 2]
    safe = np.maximum(depth, 1e-4)
    screen = np.empty(vertices_cam.shape[:2] + (2,), dtype=np.float32)
    screen[..., 0] = width * 0.5 + focal * vertices_cam[..., 0] / safe
    screen[..., 1] = height * 0.5 - focal * vertices_cam[..., 1] / safe
    return screen, depth


def _background_image(spec: SceneSpec, right, up, forward, width: int, height: int, focal: float) -> np.ndarray:
    """Flat colour, or a vertical sky gradient when the scene defines one."""
    base = np.asarray(spec.background, dtype=np.float32).reshape(1, 1, 3)
    if spec.sky_top is None or spec.sky_bottom is None:
        return np.repeat(np.repeat(base, height, axis=0), width, axis=1)
    rows, columns = np.mgrid[0:height, 0:width].astype(np.float32)
    dx = (columns + 0.5 - width * 0.5) / focal
    dy = (height * 0.5 - (rows + 0.5)) / focal
    direction = (right.astype(np.float32)[None, None, :] * dx[..., None]
                 + up.astype(np.float32)[None, None, :] * dy[..., None]
                 + forward.astype(np.float32))
    direction /= np.maximum(np.linalg.norm(direction, axis=2, keepdims=True), 1e-6)
    blend = np.clip(direction[..., 1] * 1.4 + 0.35, 0.0, 1.0)[..., None] ** 0.8
    bottom = np.asarray(spec.sky_bottom, dtype=np.float32)[None, None, :]
    top = np.asarray(spec.sky_top, dtype=np.float32)[None, None, :]
    return bottom * (1 - blend) + top * blend


def _shadow_map(spec: SceneSpec, triangles, t: float, resolution: int = 512):
    """Orthographic depth map from the first directional light."""
    keys = [light for light in spec.lights if light.type == "directional"]
    if not keys or not spec.shadows:
        return None
    light = keys[0]
    # ``light.direction`` is the way the light travels, so the shadow camera
    # looks along it (light at -infinity on the opposite side)
    direction = _normalise(np.asarray(light.direction, dtype=np.float64))
    up = np.array([0.0, 1.0, 0.0]) if abs(direction[1]) < 0.95 else np.array([1.0, 0.0, 0.0])
    right = _normalise(np.cross(direction, up))
    true_up = np.cross(right, direction)

    world = triangles
    camera = np.array(spec.camera.state(t)[0], dtype=np.float64)
    centre = world.reshape(-1, 3).mean(axis=0) if len(world) else camera
    extent = float(np.abs(world.reshape(-1, 3) - centre).max()) if len(world) else 1.0
    extent = max(extent * 1.35, 0.6)

    local = world.reshape(-1, 3) - centre
    x = local @ right
    y = local @ true_up
    z = local @ direction
    screen = np.stack([(x / extent * 0.5 + 0.5) * resolution,
                       (0.5 - y / extent * 0.5) * resolution], axis=1).reshape(-1, 3, 2)
    depth = (z - z.min() + 0.5).reshape(-1, 3).astype(np.float32)
    depth_buffer, _, _ = _rasterize(screen.astype(np.float32), depth, resolution, resolution,
                                    perspective=False)

    def sampler(points: np.ndarray) -> np.ndarray:
        local_points = points.reshape(-1, 3) - centre
        px = ((local_points @ right) / extent * 0.5 + 0.5) * resolution
        py = (0.5 - (local_points @ true_up) / extent * 0.5) * resolution
        pz = (local_points @ direction - z.min() + 0.5)
        ix = np.clip(px.astype(np.int32), 0, resolution - 1)
        iy = np.clip(py.astype(np.int32), 0, resolution - 1)
        stored = depth_buffer[iy, ix]
        lit = pz - 0.02 <= stored
        return lit.reshape(points.shape[:-1])

    return sampler


def _shade(spec: SceneSpec, position, normal, material_index, emission, view_dir, shadow_sampler):
    """Direct lighting for a batch of pixels: albedo, Lambert, Blinn specular, shadows."""
    albedo_table, roughness_table, metallic_table, emission_table = _material_tables(spec)
    index = np.clip(material_index, 0, len(albedo_table) - 1)
    albedo = albedo_table[index]              # (N, 3)
    roughness = roughness_table[index][:, None]   # (N, 1)
    metallic = metallic_table[index][:, None]

    colour = np.asarray(spec.ambient, dtype=np.float32)[None, :] * albedo
    hemisphere = np.clip(normal[:, 1:2] * 0.5 + 0.5, 0.0, 1.0)
    colour = colour + albedo * hemisphere * 0.06

    for light in spec.lights:
        base_colour = np.asarray(light.colour, dtype=np.float32) * light.intensity
        if light.type == "directional":
            direction = -_normalise(np.asarray(light.direction, dtype=np.float64)).astype(np.float32)
            to_light = np.broadcast_to(direction, normal.shape).astype(np.float32)
            light_colour = base_colour[None, :]
        else:  # point and area lights share the punctual approximation here
            delta = np.asarray(light.position, dtype=np.float32)[None, :] - position
            distance = np.linalg.norm(delta, axis=1, keepdims=True) + 1e-4
            to_light = delta / distance
            # physical inverse-square falloff: the same rig must look the same in
            # the path-traced backend, which does not have a made-up falloff curve
            attenuation = 1.0 / np.maximum(distance * distance, 1e-4)
            light_colour = base_colour[None, :] * attenuation

        lambert = np.clip((normal * to_light).sum(axis=1, keepdims=True), 0.0, 1.0)
        if shadow_sampler is not None and light.type == "directional":
            lit = shadow_sampler(position).astype(np.float32)[:, None]
            lambert = lambert * (0.18 + 0.82 * lit)

        half_vector = to_light + view_dir
        half_vector /= np.maximum(np.linalg.norm(half_vector, axis=1, keepdims=True), 1e-6)
        power = np.clip(2.0 / np.maximum(roughness, 0.05) ** 4 - 2.0, 2.0, 2048.0)
        specular = np.power(np.clip((normal * half_vector).sum(axis=1, keepdims=True), 0.0, 1.0), power)
        specular = specular * (1.0 - roughness) * (0.6 + 0.4 * metallic)

        colour = colour + (albedo + specular) * light_colour * lambert

    if emission is not None:
        tint = emission_table[np.clip(material_index, 0, len(emission_table) - 1)]
        colour = colour + tint * emission[:, None]
    return colour


def render_frame(spec: SceneSpec, t: float, *, jitter: int = 1, shutter: float = 0.0) -> Frame:
    """Render one frame with ``jitter`` spatial/temporal samples averaged together."""
    width = int(round(spec.width * spec.supersample))
    height = int(round(spec.height * spec.supersample))
    focal = 0.5 * height / math.tan(math.radians(spec.camera.fov) * 0.5)

    accumulator = np.zeros((height, width, 3), dtype=np.float32)
    depth_accumulator = np.zeros((height, width), dtype=np.float32)
    triangle_count = 0
    shadow_sampler = _shadow_map(spec, scene_triangles(spec, t)[0], t)

    for sample in range(max(1, jitter)):
        offset_t = t
        if shutter and jitter > 1:
            offset_t = t + (sample / max(1, jitter - 1) - 0.5) * shutter
        position, target = spec.camera.state(offset_t)
        if spec.aperture and jitter > 1:
            right, up, _ = camera_basis(position, target)
            angle = (sample / jitter) * math.tau
            radius = spec.aperture * (0.5 + 0.5 * math.sin(sample * 2.3))
            position = (np.asarray(position) + right * math.cos(angle) * radius
                        + up * math.sin(angle) * radius)

        right, up, forward = camera_basis(position, target)
        triangles_world, normals_world, material_index, emission = scene_triangles(spec, offset_t)
        triangle_count = len(triangles_world)

        origin = np.asarray(position, dtype=np.float32)
        centred = triangles_world - origin
        cam = np.stack([centred @ right.astype(np.float32),
                        centred @ up.astype(np.float32),
                        centred @ forward.astype(np.float32)], axis=-1)

        near = 0.05
        if len(cam):
            cam, normals, materials, emissions = clip_near(
                cam.astype(np.float32), normals_world.astype(np.float32),
                material_index, emission, near)
        else:
            cam, normals, materials, emissions = cam, normals_world, material_index, emission
        if len(cam) == 0:
            accumulator += _background_image(spec, right, up, forward, width, height, focal)
            continue

        screen, depth = _project(cam.astype(np.float32), focal, width, height)
        depth_buffer, index_buffer, bary = _rasterize(screen, depth.astype(np.float32), width, height)
        covered = index_buffer >= 0
        depth_accumulator = np.where(covered, depth_buffer, depth_accumulator)

        image = _background_image(spec, right, up, forward, width, height, focal).copy()
        rows, columns = np.nonzero(covered)
        if len(rows):
            triangle_ids = index_buffer[rows, columns]
            weights = bary[rows, columns]
            tri_normals = normals[triangle_ids]
            normal = (tri_normals * weights[:, :, None]).sum(axis=1)
            normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-6)
            tri_positions = cam[triangle_ids]
            position_cam = (tri_positions * weights[:, :, None]).sum(axis=1)
            world_position = origin + (right.astype(np.float32) * position_cam[:, 0:1]
                                       + up.astype(np.float32) * position_cam[:, 1:2]
                                       + forward.astype(np.float32) * position_cam[:, 2:3])
            view_dir = -position_cam / np.maximum(np.linalg.norm(position_cam, axis=1, keepdims=True), 1e-6)
            shaded = _shade(spec,
                            world_position,
                            normal,
                            materials[triangle_ids],
                            emissions[triangle_ids],
                            view_dir,
                            shadow_sampler)
            distance = position_cam[:, 2:3]
            if spec.fog_density:
                fog = 1.0 - np.exp(-spec.fog_density * distance)
                shaded = shaded * (1 - fog) + np.asarray(spec.fog_colour, dtype=np.float32) * fog
            image[rows, columns] = shaded
        accumulator += image

    accumulator /= max(1, jitter)
    display = _tonemap(accumulator * max(1e-4, spec.exposure))
    if spec.supersample != 1.0:
        display = _downsample(display, spec.height, spec.width)
    return Frame(display.astype(np.float32), depth_accumulator, triangle_count)


def _tonemap(radiance: np.ndarray) -> np.ndarray:
    """ACES filmic approximation, then sRGB-ish gamma. Keeps highlights from clipping flat."""
    x = np.maximum(radiance, 0.0)
    mapped = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)
    return np.clip(mapped, 0.0, 1.0) ** (1.0 / 2.2)


def _downsample(image: np.ndarray, height: int, width: int) -> np.ndarray:
    """Box-filter downsample by an integer factor (fast, antialiasing)."""
    source_h, source_w = image.shape[:2]
    factor_y = max(1, source_h // height)
    factor_x = max(1, source_w // width)
    trimmed = image[:height * factor_y, :width * factor_x]
    return trimmed.reshape(height, factor_y, width, factor_x, 3).mean(axis=(1, 3))
