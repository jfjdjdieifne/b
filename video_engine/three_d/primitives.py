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
    vertices = np.asarray(vertices, dtype=np.float32)
    normals = np.asarray(normals, dtype=np.float32)
    lengths = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = normals / np.maximum(lengths, 1e-8)
    return Mesh(vertices, normals, np.asarray(faces, dtype=np.int32))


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
