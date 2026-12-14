"""Parametric meshes. Vertices and normals are float32, faces index into them."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass

import numpy as np


@dataclass
class Mesh:
    vertices: np.ndarray   # (N, 3)
    normals: np.ndarray    # (N, 3)
    faces: np.ndarray      # (M, 3) int32

    def scaled(self, factor: float) -> "Mesh":
        return Mesh(self.vertices * factor, self.normals, self.faces)


def _finalise(vertices, normals, faces) -> Mesh:
    """Normalise normals and orient every triangle with the normal field.

    Builders emit faces in whatever order is convenient, which leaves many
    meshes inside-out. A path tracer then self-shadows completely (every shadow
    ray starts under the surface); a shadow-mapped rasterizer gets acne. Flipping
    each triangle so its geometric normal agrees with its shading normals fixes
    both renderers at once.
    """
    vertices = np.asarray(vertices, dtype=np.float32)
    normals = np.asarray(normals, dtype=np.float32)
    faces = np.asarray(faces, dtype=np.int32).reshape(-1, 3)
    if len(normals) != len(vertices):
        # a builder added geometry after computing normals (e.g. cap centroids):
        # derive smooth area-weighted normals from the faces instead
        normals = _normals_from_faces(vertices, faces)
    lengths = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.maximum(lengths, 1e-8)
    if len(faces):
        # Degenerate triangles have no geometric normal, so any shader that uses
        # one gets NaNs: drop them (a repeated path point in a sweep is enough to
        # create a ring of them).
        areas = np.linalg.norm(np.cross(vertices[faces[:, 1]] - vertices[faces[:, 0]],
                                        vertices[faces[:, 2]] - vertices[faces[:, 0]]), axis=1)
        keep = areas > 1e-10
        if not keep.all():
            faces = faces[keep]
    if len(faces):
        # A closed mesh wound inside-out has negative signed volume: fix it once,
        # globally, instead of fighting every builder's face order.
        volume = float(np.einsum("ij,ij->i", vertices[faces[:, 0]],
                                 np.cross(vertices[faces[:, 1]], vertices[faces[:, 2]])).sum()) / 6.0
        if volume < 0.0:
            # flipping the faces alone is enough — negating the normal array as
            # well would make the two cancel out again
            faces = faces[:, ::-1]
            normals = _normals_from_faces(vertices, faces)
        a, b, c = vertices[faces[:, 0]], vertices[faces[:, 1]], vertices[faces[:, 2]]
        geometric = np.cross(b - a, c - a)
        reference = normals[faces].mean(axis=1)
        flip = np.einsum("ij,ij->i", geometric, reference) < 0
        if flip.any():
            faces = faces.copy()
            faces[flip] = faces[flip][:, ::-1]
    lengths = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.maximum(lengths, 1e-8)
    if len(faces):
        vertices, normals, faces = _weld(vertices, normals, faces)
        lengths = np.linalg.norm(normals, axis=1, keepdims=True)
    # Duplicated seam vertices can cancel to a zero normal; a zero normal is a
    # NaN in most shaders, so fall back to the direction away from the centroid.
    degenerate = lengths[:, 0] < 1e-6
    if degenerate.any():
        fallback = vertices - vertices.mean(axis=0)
        fallback_lengths = np.linalg.norm(fallback, axis=1, keepdims=True)
        fallback = fallback / np.maximum(fallback_lengths, 1e-8)
        fallback[fallback_lengths[:, 0] < 1e-6] = (0.0, 1.0, 0.0)
        normals[degenerate] = fallback[degenerate]
    return Mesh(vertices, normals, faces)


def _weld(vertices: np.ndarray, normals: np.ndarray, faces: np.ndarray,
          position_eps: float = 1e-5, normal_cos: float = 0.5) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Merge vertices that share both a position *and* a direction.

    Builders that repeat a profile point or close a seam leave coincident vertices
    with slightly different normals. Neighbouring triangles then shade differently
    and the surface reads as a checkerboard. Welding by (position, direction) fixes
    the seam without rounding off the hard edges of a box, because a box corner has
    three directions at one position and stays split.
    """
    quantised: dict[tuple, int] = {}
    remap = np.zeros(len(vertices), dtype=np.int32)
    keep_vertices: list[np.ndarray] = []
    keep_normals: list[np.ndarray] = []
    for index, (position, normal) in enumerate(zip(vertices, normals)):
        key = (round(float(position[0]) / position_eps), round(float(position[1]) / position_eps),
               round(float(position[2]) / position_eps),
               round(float(normal[0]) / 0.25), round(float(normal[1]) / 0.25),
               round(float(normal[2]) / 0.25))
        target = quantised.get(key)
        if target is None:
            target = len(keep_vertices)
            quantised[key] = target
            keep_vertices.append(position)
            keep_normals.append(normal)
        remap[index] = target
    if len(keep_vertices) == len(vertices):
        return vertices, normals, faces
    return (np.asarray(keep_vertices, dtype=np.float32), np.asarray(keep_normals, dtype=np.float32),
            remap[faces])


def _normals_from_faces(vertices: np.ndarray, faces: np.ndarray) -> np.ndarray:
    """Area-weighted vertex normals, used when a builder cannot supply them."""
    normals = np.zeros_like(vertices, dtype=np.float32)
    if not len(faces):
        return normals
    a, b, c = vertices[faces[:, 0]], vertices[faces[:, 1]], vertices[faces[:, 2]]
    face_normals = np.cross(b - a, c - a)
    for corner in range(3):
        np.add.at(normals, faces[:, corner], face_normals)
    return normals


def box() -> Mesh:
    corners = np.array([
        [-0.5, -0.5, -0.5], [0.5, -0.5, -0.5], [0.5, 0.5, -0.5], [-0.5, 0.5, -0.5],
        [-0.5, -0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, 0.5], [-0.5, 0.5, 0.5],
    ], dtype=np.float32)
    quads = [
        (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
        (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5),
    ]
    faces = []
    normals = []
    for a, b, c, d in quads:
        faces.append((a, b, c))
        faces.append((a, c, d))
        normal = np.cross(corners[b] - corners[a], corners[c] - corners[a])
        normal /= max(1e-8, float(np.linalg.norm(normal)))
        normals.extend([normal] * 4)
    return _finalise(corners, np.array(normals), faces)


def plane() -> Mesh:
    vertices = np.array([[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5]], dtype=np.float32)
    normals = np.tile(np.array([0, 1, 0], dtype=np.float32), (4, 1))
    return _finalise(vertices, normals, [(0, 1, 2), (0, 2, 3)])


def grid_plane(divisions: int = 24) -> Mesh:
    """A subdivided ground plane — useful for subtle specular break-up."""
    steps = max(1, int(divisions))
    coords = np.linspace(-0.5, 0.5, steps + 1, dtype=np.float32)
    vertices = []
    for z in coords:
        for x in coords:
            vertices.append([x, 0.0, z])
    faces = []
    for row in range(steps):
        for column in range(steps):
            i = row * (steps + 1) + column
            j = i + steps + 1
            faces.append((i, j, j + 1))
            faces.append((i, j + 1, i + 1))
    normals = np.tile(np.array([0, 1, 0], dtype=np.float32), (len(vertices), 1))
    return _finalise(vertices, normals, faces)


def sphere(segments: int = 24, rings: int = 16) -> Mesh:
    vertices, normals, faces = [], [], []
    for r in range(rings + 1):
        phi = math.pi * r / rings
        for s in range(segments + 1):
            theta = 2 * math.pi * s / segments
            x = math.sin(phi) * math.cos(theta)
            y = math.cos(phi)
            z = math.sin(phi) * math.sin(theta)
            vertices.append([0.5 * x, 0.5 * y, 0.5 * z])
            normals.append([x, y, z])
    for r in range(rings):
        for s in range(segments):
            a = r * (segments + 1) + s
            b = a + segments + 1
            faces.append((a, b, a + 1))
            faces.append((a + 1, b, b + 1))
    return _finalise(vertices, normals, faces)


def cylinder(segments: int = 24, capped: bool = True) -> Mesh:
    vertices, normals, faces = [], [], []
    for s in range(segments + 1):
        theta = 2 * math.pi * s / segments
        x, z = math.cos(theta), math.sin(theta)
        vertices.append([0.5 * x, -0.5, 0.5 * z])
        normals.append([x, 0, z])
        vertices.append([0.5 * x, 0.5, 0.5 * z])
        normals.append([x, 0, z])
    for s in range(segments):
        a = s * 2
        faces.append((a, a + 2, a + 1))
        faces.append((a + 1, a + 2, a + 3))
    if capped:
        for y, sign in ((-0.5, -1), (0.5, 1)):
            centre = len(vertices)
            vertices.append([0, y, 0])
            normals.append([0, sign, 0])
            ring = []
            for s in range(segments):
                theta = 2 * math.pi * s / segments
                ring.append(len(vertices))
                vertices.append([0.5 * math.cos(theta), y, 0.5 * math.sin(theta)])
                normals.append([0, sign, 0])
            for s in range(segments):
                a, b = ring[s], ring[(s + 1) % segments]
                faces.append((centre, a, b) if sign > 0 else (centre, b, a))
    return _finalise(vertices, normals, faces)


def cone(segments: int = 24) -> Mesh:
    vertices, normals, faces = [], [], []
    apex = len(vertices)
    vertices.append([0, 0.5, 0])
    normals.append([0, 1, 0])
    ring = []
    for s in range(segments):
        theta = 2 * math.pi * s / segments
        x, z = math.cos(theta), math.sin(theta)
        ring.append(len(vertices))
        vertices.append([0.5 * x, -0.5, 0.5 * z])
        normals.append([x, 0.45, z])
    for s in range(segments):
        faces.append((apex, ring[s], ring[(s + 1) % segments]))
    centre = len(vertices)
    vertices.append([0, -0.5, 0])
    normals.append([0, -1, 0])
    for s in range(segments):
        faces.append((centre, ring[(s + 1) % segments], ring[s]))
    return _finalise(vertices, normals, faces)


def torus(major: int = 24, minor: int = 12, tube: float = 0.18) -> Mesh:
    vertices, normals, faces = [], [], []
    for i in range(major + 1):
        u = 2 * math.pi * i / major
        for j in range(minor + 1):
            v = 2 * math.pi * j / minor
            cx, cz = math.cos(u), math.sin(u)
            r = 0.5 - tube + tube * math.cos(v)
            vertices.append([r * cx, tube * math.sin(v), r * cz])
            normals.append([math.cos(v) * cx, math.sin(v), math.cos(v) * cz])
    for i in range(major):
        for j in range(minor):
            a = i * (minor + 1) + j
            b = a + minor + 1
            faces.append((a, b, a + 1))
            faces.append((a + 1, b, b + 1))
    return _finalise(vertices, normals, faces)


_BUILDERS = {
    "box": box,
    "plane": plane,
    "grid_plane": grid_plane,
    "sphere": sphere,
    "cylinder": cylinder,
    "cone": cone,
    "torus": torus,
}

_CACHE: dict[tuple, Mesh] = {}


def mesh_for(shape: str, params: dict | None = None) -> Mesh:
    """Resolve a shape name (primitive or procedural) to a cached mesh."""
    params = params or {}
    key = (shape, json.dumps(params, sort_keys=True) if params else "")
    if key in _CACHE:
        return _CACHE[key]
    if shape in _BUILDERS:
        mesh = _BUILDERS[shape]()
    else:
        from .procedural import build  # local import avoids a cycle
        mesh = build(shape, params)
    _CACHE[key] = mesh
    return mesh


def rotation_matrix(degrees_xyz: tuple[float, float, float]) -> np.ndarray:
    rx, ry, rz = (math.radians(angle) for angle in degrees_xyz)
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    mx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype=np.float32)
    my = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float32)
    mz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype=np.float32)
    return (mz @ my @ mx).astype(np.float32)
