"""Generative geometry: sweeps, extrusions, lathes, lofts and displaced shells.

Primitives alone give the "boxes and cylinders" look the brief rejects. A scene
needs authored form: an arch is a rectangle swept along an arc, a cable is a
circle swept along a helix, a data shard is a displaced icosphere, a server
monolith is a lofted stack of sections. These builders turn shape *parameters*
into triangle meshes, so a new idea can be designed without writing code.
"""
from __future__ import annotations

import math
from typing import Any, Callable, Sequence

import numpy as np


# --------------------------------------------------------------------------- helpers
def _finalise(vertices, normals, faces):
    from .primitives import _finalise as finish
    return finish(vertices, normals, faces)


def _ring(profile: np.ndarray, origin: np.ndarray, normal: np.ndarray, binormal: np.ndarray) -> np.ndarray:
    """Place a 2D profile into 3D on the plane spanned by normal/binormal."""
    return origin + profile[:, 0:1] * normal + profile[:, 1:2] * binormal


def _connect_rings(vertices: list[np.ndarray], closed_rings: bool = True) -> list[tuple[int, int, int]]:
    """Triangulate between consecutive rings of equal vertex count."""
    faces: list[tuple[int, int, int]] = []
    count = len(vertices[0])
    for r in range(len(vertices) - 1):
        offset = r * count
        following = offset + count
        last = count if closed_rings else count - 1
        for i in range(last):
            j = (i + 1) % count
            # wound so the face normal points away from the ring centre
            faces.append((offset + i, following + j, following + i))
            faces.append((offset + i, offset + j, following + j))
    return faces


def _frames(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Rotation-minimising tangents and normals along a polyline."""
    tangents = np.gradient(points, axis=0)
    lengths = np.linalg.norm(tangents, axis=1, keepdims=True)
    tangents = tangents / np.maximum(lengths, 1e-9)
    normals = np.zeros_like(points)
    seed = np.array([0.0, 1.0, 0.0])
    if abs(float(np.dot(tangents[0], seed))) > 0.9:
        seed = np.array([1.0, 0.0, 0.0])
    normal = seed - tangents[0] * float(np.dot(seed, tangents[0]))
    normal /= max(1e-9, float(np.linalg.norm(normal)))
    normals[0] = normal
    for index in range(1, len(points)):
        previous, current = tangents[index - 1], tangents[index]
        axis = np.cross(previous, current)
        axis_length = float(np.linalg.norm(axis))
        normal = normals[index - 1]
        if axis_length > 1e-8:
            axis /= axis_length
            angle = math.atan2(axis_length, float(np.dot(previous, current)))
            normal = (normal * math.cos(angle) + np.cross(axis, normal) * math.sin(angle)
                      + axis * float(np.dot(axis, normal)) * (1 - math.cos(angle)))
        normal -= current * float(np.dot(normal, current))
        normals[index] = normal / max(1e-9, float(np.linalg.norm(normal)))
    return tangents, normals


def _cap(ring: np.ndarray, vertex_rows: list[np.ndarray], faces: list, outward) -> None:
    """Fan-cap a ring with its centroid, facing `outward`.

    The centroid vertex is *appended*: an earlier version referenced an index one
    past the ring, which silently produced triangles connecting unrelated
    vertices — the source of the speckled, inside-out look in path tracing.
    """
    count = len(ring)
    base = len(vertex_rows)
    vertex_rows.append(ring.mean(axis=0)[None, :])
    # Newell's method: the polygon normal tells us which fan winding faces outward
    following = np.roll(ring, -1, axis=0)
    polygon_normal = np.cross(ring - ring.mean(axis=0), following - ring.mean(axis=0)).sum(axis=0)
    reverse = float(np.dot(polygon_normal, np.asarray(outward, dtype=float))) < 0.0
    faces.extend(
        (base, (i + 1) % count, i) if reverse else (base, i, (i + 1) % count)
        for i in range(count)
    )


# --------------------------------------------------------------------------- builders
def sweep(params: dict[str, Any]):
    """Sweep a closed 2D profile along a 3D path.

    ``path``: list of [x, y, z]; ``profile``: list of [u, v];
    ``radius``: optional scale applied to the profile.
    """
    path = np.asarray(params["path"], dtype=np.float64)
    if len(path) < 2:
        raise ValueError("sweep needs at least two path points")
    radius = float(params.get("radius", 1.0))
    profile = np.asarray(params.get("profile", _circle(12)), dtype=np.float64) * radius
    tangents, normals = _frames(path)
    rings = []
    for index, origin in enumerate(path):
        binormal = np.cross(tangents[index], normals[index])
        rings.append(_ring(profile, origin, normals[index], binormal))
    rows: list[np.ndarray] = []
    faces: list[tuple[int, int, int]] = []
    for ring in rings:
        rows.append(ring)
    faces.extend(_connect_rings(rings))
    if params.get("caps", True):
        _cap(rings[0], rows, faces, outward=-tangents[0])
        _cap(rings[-1], rows, faces, outward=tangents[-1])
    verts = np.vstack(rows)
    return _finalise(verts, np.zeros((0, 3)), faces)


def _ring_normals(rings: Sequence[np.ndarray], vertices: np.ndarray) -> np.ndarray:
    """Approximate outward normals by subtracting each ring centroid."""
    normals = []
    for ring in rings:
        centre = ring.mean(axis=0)
        normals.extend(ring - centre)
    return np.asarray(normals)


def extrude(params: dict[str, Any]):
    """Extrude a closed 2D profile along Z with optional bevel."""
    profile = np.asarray(params["profile"], dtype=np.float64)
    depth = float(params.get("depth", 1.0))
    bevel = float(params.get("bevel", 0.0))
    centre = profile.mean(axis=0)
    layers = []
    if bevel > 0:
        shrunk = centre + (profile - centre) * (1.0 - bevel)
        layers = [(shrunk, -depth / 2), (profile, -depth / 2 + bevel * depth),
                  (profile, depth / 2 - bevel * depth), (shrunk, depth / 2)]
    else:
        layers = [(profile, -depth / 2), (profile, depth / 2)]
    rings = [np.column_stack([points, np.full(len(points), z)]) for points, z in layers]
    rows = list(rings)
    faces = _connect_rings(rings)
    _cap(rings[0], rows, faces, outward=[0.0, 0.0, -1.0])
    _cap(rings[-1], rows, faces, outward=[0.0, 0.0, 1.0])
    verts = np.vstack(rows)
    ring_normals = []
    for ring in rings:
        ring_centre = ring.mean(axis=0)
        ring_normals.extend(ring - ring_centre)
    return _finalise(verts, np.asarray(ring_normals), faces)


def revolve(params: dict[str, Any]):
    """Lathe a profile of [radius, height] pairs around the Y axis."""
    profile = np.asarray(params["profile"], dtype=np.float64)
    segments = int(params.get("segments", 32))
    rings = []
    for s in range(segments):
        theta = 2 * math.pi * s / segments
        cos, sin = math.cos(theta), math.sin(theta)
        rings.append(np.column_stack([profile[:, 0] * cos, profile[:, 1], profile[:, 0] * sin]))
    faces: list[tuple[int, int, int]] = []
    count = len(profile)
    for s in range(segments):
        a = s * count
        b = ((s + 1) % segments) * count
        for i in range(count - 1):
            faces.append((a + i, b + i, b + i + 1))
            faces.append((a + i, b + i + 1, a + i + 1))
    verts = np.concatenate(rings)
    normals = []
    centre_y = float(profile[:, 1].mean())
    for ring in rings:
        ring_centre = np.array([0.0, centre_y, 0.0])
        normals.extend(ring - ring_centre)
    return _finalise(verts, np.asarray(normals), faces)


def loft(params: dict[str, Any]):
    """Join a stack of cross-sections.

    Each section: {"z": float, "points": [[x, y], ...]} or
    {"z": float, "rect": [w, d], "round": 0.0} — all sections need equal counts.
    """
    sections = params["sections"]
    rings = []
    for section in sections:
        if "points" in section:
            points = np.asarray(section["points"], dtype=np.float64)
        else:
            width, depth = section.get("rect", [1.0, 1.0])
            points = _rounded_rect(float(width), float(depth), float(section.get("round", 0.0)),
                                   int(section.get("segments", 16)))
        scale = float(section.get("scale", 1.0))
        offset = np.asarray(section.get("offset", [0.0, 0.0]), dtype=np.float64)
        rotation = math.radians(float(section.get("rotation", 0.0)))
        cos, sin = math.cos(rotation), math.sin(rotation)
        rotated = points * scale @ np.array([[cos, -sin], [sin, cos]]).T
        rings.append(np.column_stack([rotated[:, 0] + offset[0],
                                      np.full(len(rotated), float(section["z"])),
                                      rotated[:, 1] + offset[1]]))
    counts = {len(ring) for ring in rings}
    if len(counts) != 1:
        raise ValueError("loft sections must all have the same point count")
    rows = list(rings)
    faces = _connect_rings(rings)
    _cap(rings[0], rows, faces, outward=[0.0, 0.0, -1.0])
    _cap(rings[-1], rows, faces, outward=[0.0, 0.0, 1.0])
    verts = np.vstack(rows)
    normals = []
    for ring in rings:
        ring_normals = ring - ring.mean(axis=0)
        normals.extend(ring_normals if np.linalg.norm(ring_normals) > 1e-6 else np.tile([0, 1, 0], (len(ring), 1)))
    return _finalise(verts, np.asarray(normals), faces)


def icosphere(params: dict[str, Any]):
    """Subdivided icosahedron with optional noise displacement (shards, rocks)."""
    subdivisions = int(params.get("subdivisions", 2))
    radius = float(params.get("radius", 0.5))
    noise = float(params.get("noise", 0.0))
    seed = int(params.get("seed", 7))

    phi = (1 + math.sqrt(5)) / 2
    vertices = np.array([
        [-1, phi, 0], [1, phi, 0], [-1, -phi, 0], [1, -phi, 0],
        [0, -1, phi], [0, 1, phi], [0, -1, -phi], [0, 1, -phi],
        [phi, 0, -1], [phi, 0, 1], [-phi, 0, -1], [-phi, 0, 1],
    ], dtype=np.float64)
    vertices /= np.linalg.norm(vertices, axis=1, keepdims=True)
    faces = [
        (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
        (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
        (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
    ]
    vertices = list(vertices)
    for _ in range(subdivisions):
        midpoint: dict[tuple[int, int], int] = {}
        new_faces = []
        for a, b, c in faces:
            indices = []
            for first, second in ((a, b), (b, c), (c, a)):
                key = (min(first, second), max(first, second))
                if key not in midpoint:
                    point = (np.asarray(vertices[first]) + np.asarray(vertices[second])) / 2
                    point /= np.linalg.norm(point)
                    midpoint[key] = len(vertices)
                    vertices.append(point)
                indices.append(midpoint[key])
            ab, bc, ca = indices
            new_faces += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        faces = new_faces
    array = np.asarray(vertices)
    if noise:
        rng = np.random.default_rng(seed)
        displacement = rng.normal(0.0, noise, size=len(array))
        array = array * (1.0 + displacement)[:, None]
    normals = array / np.maximum(np.linalg.norm(array, axis=1, keepdims=True), 1e-9)
    return _finalise(array * radius * 2.0, normals, faces)


def superellipsoid(params: dict[str, Any]):
    """Rounded box / capsule family: the designed alternative to a plain cube."""
    e1 = float(params.get("e1", 0.3))
    e2 = float(params.get("e2", 0.3))
    segments = int(params.get("segments", 32))
    rings = int(params.get("rings", 20))
    vertices, normals, faces = [], [], []
    for r in range(rings + 1):
        v = -math.pi / 2 + math.pi * r / rings
        cos_v, sin_v = math.cos(v), math.sin(v)
        for s in range(segments + 1):
            u = -math.pi + 2 * math.pi * s / segments
            cos_u, sin_u = math.cos(u), math.sin(u)
            x = math.copysign(abs(cos_v) ** e1 * abs(cos_u) ** e2, cos_v * cos_u)
            y = math.copysign(abs(sin_v) ** e1, sin_v)
            z = math.copysign(abs(cos_v) ** e1 * abs(sin_u) ** e2, cos_v * sin_u)
            vertices.append([0.5 * x, 0.5 * y, 0.5 * z])
            normals.append([x, y, z])
    for r in range(rings):
        for s in range(segments):
            a = r * (segments + 1) + s
            b = a + segments + 1
            faces += [(a, b, a + 1), (a + 1, b, b + 1)]
    return _finalise(vertices, normals, faces)


def helix(params: dict[str, Any]):
    """A tube wound into a helix — fibre bundles, cables, DNA-like strands."""
    radius = float(params.get("radius", 1.0))
    height = float(params.get("height", 3.0))
    turns = float(params.get("turns", 3.0))
    steps = int(params.get("steps", 120))
    tube = float(params.get("tube", 0.08))
    points = []
    for i in range(steps + 1):
        u = i / steps
        angle = 2 * math.pi * turns * u
        points.append([radius * math.cos(angle), height * (u - 0.5), radius * math.sin(angle)])
    return sweep({"path": points, "profile": _circle(int(params.get("sides", 8))), "radius": tube})


def terrain(params: dict[str, Any]):
    """Rolling ground from summed sines — a designed landscape, not a flat plane."""
    size = float(params.get("size", 20.0))
    divisions = int(params.get("divisions", 48))
    amplitude = float(params.get("amplitude", 0.35))
    seed = int(params.get("seed", 3))
    rng = np.random.default_rng(seed)
    waves = [(rng.uniform(0.15, 0.6), rng.uniform(0, math.tau), rng.uniform(0.4, 1.2)) for _ in range(5)]
    coords = np.linspace(-0.5, 0.5, divisions + 1)
    vertices, faces = [], []
    for z in coords:
        for x in coords:
            height = sum(math.sin((x * size) * frequency * 0.6 + phase) *
                         math.cos((z * size) * frequency * 0.6 + phase * 0.7) * weight
                         for frequency, phase, weight in waves)
            vertices.append([x * size, height * amplitude * size * 0.25, z * size])
    for row in range(divisions):
        for column in range(divisions):
            i = row * (divisions + 1) + column
            j = i + divisions + 1
            faces += [(i, j, j + 1), (i, j + 1, i + 1)]
    array = np.asarray(vertices)
    normals = _grid_normals(array, divisions + 1)
    return _finalise(array, normals, faces)


def _grid_normals(vertices: np.ndarray, side: int) -> np.ndarray:
    grid = vertices.reshape(side, side, 3)
    dx = np.gradient(grid, axis=1)
    dz = np.gradient(grid, axis=0)
    normals = np.cross(dz, dx)
    lengths = np.linalg.norm(normals, axis=2, keepdims=True)
    normals = normals / np.maximum(lengths, 1e-9)
    normals[normals[..., 1] < 0] *= -1
    return normals.reshape(-1, 3)


# --------------------------------------------------------------------------- profiles
def _circle(segments: int) -> list[list[float]]:
    return [[math.cos(2 * math.pi * i / segments), math.sin(2 * math.pi * i / segments)] for i in range(segments)]


def _rounded_rect(width: float, depth: float, radius: float, segments: int = 16) -> np.ndarray:
    radius = min(radius, min(width, depth) / 2)
    half_w, half_d = width / 2 - radius, depth / 2 - radius
    if radius <= 1e-6:
        return np.array([[-width / 2, -depth / 2], [width / 2, -depth / 2],
                         [width / 2, depth / 2], [-width / 2, depth / 2]])
    points = []
    corners = [(half_w, half_d, 0.0), (-half_w, half_d, math.pi / 2),
               (-half_w, -half_d, math.pi), (half_w, -half_d, 1.5 * math.pi)]
    per_corner = max(1, segments // 4)
    for cx, cz, start in corners:
        for i in range(per_corner + 1):
            angle = start + (math.pi / 2) * i / per_corner
            points.append([cx + radius * math.cos(angle), cz + radius * math.sin(angle)])
    return np.array(points)


BUILDERS: dict[str, Callable[[dict[str, Any]], Any]] = {
    "sweep": sweep,
    "extrude": extrude,
    "revolve": revolve,
    "loft": loft,
    "icosphere": icosphere,
    "superellipsoid": superellipsoid,
    "helix": helix,
    "terrain": terrain,
}


def build(shape: str, params: dict[str, Any] | None = None):
    if shape not in BUILDERS:
        raise KeyError(f"unknown procedural shape {shape!r}")
    return BUILDERS[shape](params or {})


def profile(shorthand: str) -> list[list[float]]:
    """Named profiles for sweeps: ``circle:12``, ``square``, ``rect:0.3x0.8``."""
    if shorthand.startswith("circle"):
        sides = int(shorthand.split(":")[1]) if ":" in shorthand else 12
        return _circle(sides)
    if shorthand == "square":
        return [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]]
    if shorthand.startswith("rect"):
        width, depth = (float(part) for part in shorthand.split(":")[1].split("x"))
        return _rounded_rect(width, depth, 0.0).tolist()
    raise KeyError(f"unknown profile {shorthand!r}")
