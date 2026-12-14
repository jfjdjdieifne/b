"""Authored set pieces: reusable 3D structures a director can assemble.

These are not primitives. Each one is generated from a real profile and a real
path — an arch is a bevelled rectangle swept along a gothic curve, a pylon is a
lofted stack with setbacks, a conduit is a circle swept through space, a dish is
a lathed paraboloid. They exist so a *new* subject can be staged without
inventing geometry from scratch and without falling back to boxes.
"""
from __future__ import annotations

import math
from typing import Any, Iterable, Sequence

Vec = Sequence[float]


def _rounded(width: float, depth: float, radius: float, segments: int = 20) -> list[list[float]]:
    radius = min(radius, min(width, depth) / 2)
    half_w, half_d = width / 2 - radius, depth / 2 - radius
    points: list[list[float]] = []
    corners = [(half_w, half_d, 0.0), (-half_w, half_d, math.pi / 2),
               (-half_w, -half_d, math.pi), (half_w, -half_d, 1.5 * math.pi)]
    per_corner = max(1, segments // 4)
    for cx, cz, start in corners:
        for i in range(per_corner + 1):
            angle = start + (math.pi / 2) * i / per_corner
            points.append([cx + radius * math.cos(angle), cz + radius * math.sin(angle)])
    return points


def arch_path(span: float, height: float, *, rise: float = 0.6, steps: int = 26) -> list[list[float]]:
    """Gothic-ish arch centreline in the X-Y plane, feet on y=0."""
    points = []
    for i in range(steps + 1):
        u = i / steps
        x = -span / 2 + span * u
        # sine arch with a pointed apex: raise the middle slightly more than a circle
        y = height * (math.sin(math.pi * u) ** rise)
        points.append([x, y, 0.0])
    return points


def arch(object_id: str, material: str, *, centre: Vec = (0, 0, 0), span: float = 6.0,
         height: float = 5.0, thickness: float = 0.34, depth: float = 0.45,
         rise: float = 0.62, rotation: Vec = (0, 0, 0)) -> dict[str, Any]:
    return {
        "id": object_id, "shape": "sweep", "material": material,
        "position": list(centre), "rotation": list(rotation),
        "params": {
            "path": arch_path(span, height, rise=rise, steps=30),
            "profile": _rounded(depth, thickness, depth * 0.32),
            "radius": 1.0, "caps": True,
        },
    }


def arcade(prefix: str, material: str, *, count: int = 5, first_z: float = 0.0,
           spacing: float = 6.0, span: float = 6.4, height: float = 5.2,
           thickness: float = 0.3, taper: float = 1.0) -> list[dict[str, Any]]:
    """A receding run of arches — perspective, parallax and a frame for the subject."""
    objects = []
    for index in range(count):
        scale = taper ** index
        objects.append(arch(f"{prefix}_{index}", material,
                            centre=(0.0, 0.0, first_z - index * spacing),
                            span=span * scale, height=height * scale,
                            thickness=thickness * max(0.55, scale)))
    return objects


def pylon(object_id: str, material: str, *, base: Vec = (0, 0, 0), height: float = 7.0,
          width: float = 1.6, depth: float = 1.2, taper: float = 0.35,
          setbacks: int = 4, rotation: float = 0.0) -> dict[str, Any]:
    """Lofted tower with setbacks: a designed monolith, not a stretched box."""
    sections = []
    for step in range(setbacks):
        u = step / max(1, setbacks - 1)
        section_width = width * (1.0 - taper * u)
        section_depth = depth * (1.0 - taper * u)
        sections.append({"z": height * u, "rect": [section_width, section_depth],
                         "round": 0.12 * section_width, "segments": 20})
        if step < setbacks - 1:
            ledge = height * (u + 1.0 / max(1, setbacks - 1)) - 0.02
            sections.append({"z": ledge, "rect": [section_width * 0.86, section_depth * 0.86],
                             "round": 0.1 * section_width, "segments": 20})
    return {
        "id": object_id, "shape": "loft", "material": material,
        "position": list(base), "rotation": [0.0, rotation, 0.0],
        "params": {"sections": sections},
    }


def conduit(object_id: str, material: str, points: Iterable[Vec], *, radius: float = 0.07,
            sides: int = 10, rotation: Vec = (0, 0, 0)) -> dict[str, Any]:
    profile = [[math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides)] for i in range(sides)]
    return {
        "id": object_id, "shape": "sweep", "material": material,
        "position": [0.0, 0.0, 0.0], "rotation": list(rotation),
        "params": {"path": [list(point) for point in points], "profile": profile,
                   "radius": radius, "caps": True},
    }


def fibre_bundle(prefix: str, material: str, *, length: float = 20.0, radius: float = 0.34,
                 turns: float = 5.0, strands: int = 3, tube: float = 0.035,
                 centre: Vec = (0, 1.4, 0), rotation: Vec = (90, 0, 0)) -> list[dict[str, Any]]:
    """Three helices braided along the viewing axis: a cable with real torsion."""
    objects = []
    for index in range(strands):
        objects.append({
            "id": f"{prefix}_{index}", "shape": "helix", "material": material,
            "position": list(centre), "rotation": list(rotation),
            "params": {"radius": radius, "height": length, "turns": turns,
                       "tube": tube, "steps": 160, "sides": 6},
        })
    return objects


def dish(object_id: str, material: str, *, centre: Vec = (0, 0, 0), radius: float = 1.2,
         depth: float = 0.45, rotation: Vec = (0, 0, 0)) -> dict[str, Any]:
    """Lathed parabolic dish with a rim and a feed horn."""
    steps = 14
    profile = [[radius * (i / steps), depth * (1.0 - (i / steps) ** 2)] for i in range(steps + 1)]
    profile += [[radius * 0.98, depth + 0.06], [radius * 0.02, depth + 0.05]]
    return {
        "id": object_id, "shape": "revolve", "material": material,
        "position": list(centre), "rotation": list(rotation),
        "params": {"profile": profile, "segments": 40},
    }


def shard(object_id: str, material: str, *, centre: Vec = (0, 1, 0), size: float = 0.22,
          noise: float = 0.18, seed: int = 11, path: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Irregular emissive crystal — a data packet with form, not a ball."""
    item: dict[str, Any] = {
        "id": object_id, "shape": "icosphere", "material": material,
        "position": list(centre), "scale": size,
        "params": {"subdivisions": 2, "noise": noise, "seed": seed, "radius": 0.5},
    }
    if path:
        item["path"] = path
    return item


def ribbed_tunnel(prefix: str, material: str, *, count: int = 8, spacing: float = 2.4,
                  radius: float = 3.4, tube: float = 0.12, first_z: float = 0.0) -> list[dict[str, Any]]:
    """Stacked rings receding into fog: cheap, and it reads as enormous depth."""
    objects = []
    for index in range(count):
        objects.append({
            "id": f"{prefix}_{index}", "shape": "torus", "material": material,
            "position": [0.0, radius * 0.9, first_z - index * spacing],
            "rotation": [90.0, 0.0, 0.0],
            "scale": [radius * 2.0, radius * 2.0, radius * 2.0],
            "params": {},
        })
    return objects
