"""Build a simple 12s rabbit meadow scene for the video_engine 3D rasterizer.

Stylized character composed from procedural primitives, animated with keyframed
paths. Intentionally readable at small resolution (clear silhouette, strong
colors, close camera). Rendered by video_engine.three_d (in-repo engine).
"""
from __future__ import annotations

import json
from pathlib import Path


def offset_path(path, offset):
    ox, oy, oz = offset
    out = []
    for k in path:
        p = k["position"]
        nk = {"t": k["t"], "position": [round(p[0] + ox, 5), round(p[1] + oy, 5), round(p[2] + oz, 5)]}
        if "scale" in k and k["scale"] is not None:
            nk["scale"] = k["scale"]
        out.append(nk)
    return out


def main():
    objects = []

    # --- Ground / backdrop ---
    objects.append({
        "id": "ground",
        "shape": "plane",
        "material": "grass",
        "position": [0, 0, -1.0],
        "scale": [30.0, 1.0, 30.0],
        "casts_shadow": False,
    })
    # soft backdrop hill
    objects.append({
        "id": "hill_back",
        "shape": "sphere",
        "material": "hill",
        "position": [1.5, -1.4, -7.0],
        "scale": [11.0, 3.8, 5.0],
        "casts_shadow": False,
    })
    objects.append({
        "id": "hill_right",
        "shape": "sphere",
        "material": "hill2",
        "position": [6.0, -1.8, -6.0],
        "scale": [8.0, 3.2, 4.5],
        "casts_shadow": False,
    })

    # Moon and stars
    objects.append({
        "id": "moon",
        "shape": "sphere",
        "material": "moon",
        "position": [-2.2, 3.4, -9.0],
        "scale": [1.0, 1.0, 1.0],
        "casts_shadow": False,
    })
    for i, p in enumerate([(-4.2, 4.2, -9.5), (-0.8, 4.8, -9.8), (1.8, 4.1, -9.2), (3.6, 4.6, -9.6), (0.6, 5.1, -10.0)]):
        objects.append({
            "id": f"star_{i}",
            "shape": "icosphere",
            "material": "star",
            "position": list(p),
            "scale": [0.06, 0.06, 0.06],
            "params": {"subdivisions": 1, "radius": 0.5},
            "casts_shadow": False,
        })

    # --- Carrot (big and readable) ---
    carrot = [1.15, 0.0, -1.0]
    objects.append({
        "id": "carrot_body",
        "shape": "cone",
        "material": "carrot",
        "position": [carrot[0], 0.28, carrot[2]],
        "rotation": [180, 0, 0],
        "scale": [0.26, 0.56, 0.26],
    })
    for j, (rx, rz, h, rotz) in enumerate([(-0.06, 0.0, 0.34, -18), (0.0, 0.05, 0.30, 8), (0.06, -0.04, 0.32, 22)]):
        objects.append({
            "id": f"carrot_leaf_{j}",
            "shape": "cone",
            "material": "carrot_leaf",
            "position": [carrot[0] + rx, 0.62 + h * 0.35, carrot[2] + rz],
            "rotation": [10, j * 45, rotz],
            "scale": [0.05, h, 0.10],
            "casts_shadow": False,
        })
    # glow
    objects.append({
        "id": "carrot_glow",
        "shape": "sphere",
        "material": "carrot_glow",
        "position": [carrot[0], 0.30, carrot[2]],
        "scale": [0.38, 0.38, 0.38],
        "casts_shadow": False,
        "path": [
            {"t": 0.0, "position": [carrot[0], 0.30, carrot[2]], "scale": 0.34},
            {"t": 1.5, "position": [carrot[0], 0.32, carrot[2]], "scale": 0.42},
            {"t": 3.0, "position": [carrot[0], 0.30, carrot[2]], "scale": 0.34},
            {"t": 4.5, "position": [carrot[0], 0.32, carrot[2]], "scale": 0.42},
            {"t": 6.0, "position": [carrot[0], 0.30, carrot[2]], "scale": 0.34},
            {"t": 7.5, "position": [carrot[0], 0.32, carrot[2]], "scale": 0.42},
            {"t": 9.0, "position": [carrot[0], 0.30, carrot[2]], "scale": 0.36},
            {"t": 10.5, "position": [carrot[0], 0.32, carrot[2]], "scale": 0.44},
            {"t": 12.0, "position": [carrot[0], 0.30, carrot[2]], "scale": 0.36},
        ],
    })

    # --- Rabbit ---
    # Place rabbit closer to camera and larger. Base x is left of carrot.
    base = [-0.75, 0.0, -0.55]

    # Shared body path (two hops toward carrot)
    body_path = [
        {"t": 0.0, "position": [base[0], base[1], base[2]]},
        {"t": 1.8, "position": [base[0], base[1], base[2]]},
        # little anticipation
        {"t": 2.2, "position": [base[0], base[1] - 0.03, base[2]]},
        # hop 1
        {"t": 2.5, "position": [base[0] + 0.20, base[1] + 0.28, base[2] - 0.08]},
        {"t": 2.9, "position": [base[0] + 0.42, base[1] - 0.02, base[2] - 0.16]},
        {"t": 3.2, "position": [base[0] + 0.42, base[1], base[2] - 0.16]},
        # pause/look
        {"t": 4.8, "position": [base[0] + 0.42, base[1], base[2] - 0.16]},
        {"t": 5.1, "position": [base[0] + 0.42, base[1] - 0.03, base[2] - 0.16]},
        # hop 2
        {"t": 5.4, "position": [base[0] + 0.72, base[1] + 0.26, base[2] - 0.28]},
        {"t": 5.8, "position": [base[0] + 0.98, base[1] - 0.02, base[2] - 0.38]},
        {"t": 6.1, "position": [base[0] + 0.98, base[1], base[2] - 0.38]},
        # settle and lean toward carrot
        {"t": 7.5, "position": [base[0] + 0.98, base[1], base[2] - 0.38]},
        {"t": 8.5, "position": [base[0] + 1.08, base[1] - 0.01, base[2] - 0.42]},
        {"t": 10.0, "position": [base[0] + 1.10, base[1], base[2] - 0.44]},
        {"t": 12.0, "position": [base[0] + 1.10, base[1], base[2] - 0.44]},
    ]

    def part(off):
        return offset_path(body_path, off)

    # Body
    objects.append({
        "id": "rabbit_body",
        "shape": "superellipsoid",
        "material": "rabbit_white",
        "position": [base[0], 0.34, base[2]],
        "rotation": [0, 0, -8],
        "scale": [0.52, 0.40, 0.42],
        "params": {"e1": 0.55, "e2": 0.70, "segments": 20, "rings": 14},
        "path": part((0.0, 0.34, 0.0)),
    })
    # Belly/chest
    objects.append({
        "id": "rabbit_belly",
        "shape": "sphere",
        "material": "rabbit_cream",
        "position": [base[0] + 0.12, 0.28, base[2] + 0.03],
        "scale": [0.30, 0.28, 0.30],
        "path": part((0.12, 0.28, 0.03)),
    })
    # Head
    objects.append({
        "id": "rabbit_head",
        "shape": "sphere",
        "material": "rabbit_white",
        "position": [base[0] + 0.30, 0.66, base[2]],
        "scale": [0.42, 0.40, 0.40],
        "path": part((0.30, 0.66, 0.0)),
    })
    # Cheeks
    for name, z in [("l", 0.14), ("r", -0.14)]:
        objects.append({
            "id": f"rabbit_cheek_{name}",
            "shape": "sphere",
            "material": "rabbit_cream",
            "position": [base[0] + 0.40, 0.58, base[2] + z],
            "scale": [0.14, 0.12, 0.10],
            "path": part((0.40, 0.58, z)),
        })
    # Muzzle
    objects.append({
        "id": "rabbit_muzzle",
        "shape": "sphere",
        "material": "rabbit_cream",
        "position": [base[0] + 0.48, 0.58, base[2]],
        "scale": [0.16, 0.13, 0.16],
        "path": part((0.48, 0.58, 0.0)),
    })

    # Ears (tall, readable)
    for name, z, zrot in [("l", 0.12, 10), ("r", -0.12, -10)]:
        # outer ear
        objects.append({
            "id": f"rabbit_ear_{name}",
            "shape": "superellipsoid",
            "material": "rabbit_white",
            "position": [base[0] + 0.20, 1.06, base[2] + z],
            "rotation": [6, 0, zrot],
            "scale": [0.13, 0.54, 0.10],
            "params": {"e1": 0.20, "e2": 0.45, "segments": 14, "rings": 10},
            "path": part((0.20, 1.06, z)),
        })
        # inner ear
        objects.append({
            "id": f"rabbit_ear_inner_{name}",
            "shape": "superellipsoid",
            "material": "rabbit_pink",
            "position": [base[0] + 0.24, 1.04, base[2] + z + (0.01 if z > 0 else -0.01)],
            "rotation": [6, 0, zrot],
            "scale": [0.07, 0.40, 0.04],
            "params": {"e1": 0.20, "e2": 0.45, "segments": 12, "rings": 8},
            "path": part((0.24, 1.04, z + (0.01 if z > 0 else -0.01))),
        })

    # Eyes
    for name, z in [("l", 0.13), ("r", -0.13)]:
        objects.append({
            "id": f"rabbit_eye_{name}",
            "shape": "sphere",
            "material": "eye_dark",
            "position": [base[0] + 0.48, 0.70, base[2] + z],
            "scale": [0.055, 0.06, 0.045],
            "path": part((0.48, 0.70, z)),
        })
        objects.append({
            "id": f"rabbit_eye_hl_{name}",
            "shape": "sphere",
            "material": "eye_white",
            "position": [base[0] + 0.51, 0.72, base[2] + z + (0.01 if z > 0 else -0.01)],
            "scale": [0.018, 0.018, 0.015],
            "path": part((0.51, 0.72, z + (0.01 if z > 0 else -0.01))),
        })

    # Nose
    objects.append({
        "id": "rabbit_nose",
        "shape": "sphere",
        "material": "rabbit_nose",
        "position": [base[0] + 0.56, 0.60, base[2]],
        "scale": [0.055, 0.045, 0.055],
        "path": part((0.56, 0.60, 0.0)),
    })

    # Whisker dots
    for name, z in [("l1", 0.07), ("l2", 0.12), ("r1", -0.07), ("r2", -0.12)]:
        objects.append({
            "id": f"rabbit_whisker_{name}",
            "shape": "sphere",
            "material": "whisker",
            "position": [base[0] + 0.50, 0.55, base[2] + z],
            "scale": [0.012, 0.012, 0.012],
            "path": part((0.50, 0.55, z)),
        })

    # Tail
    objects.append({
        "id": "rabbit_tail",
        "shape": "icosphere",
        "material": "rabbit_cream",
        "position": [base[0] - 0.30, 0.36, base[2]],
        "scale": [0.18, 0.18, 0.18],
        "params": {"subdivisions": 2, "radius": 0.5, "noise": 0.05, "seed": 3},
        "path": part((-0.30, 0.36, 0.0)),
    })

    # Feet
    for name, off in [("fl", (0.26, 0.07, 0.18)), ("fr", (0.26, 0.07, -0.18)), ("bl", (-0.16, 0.08, 0.20)), ("br", (-0.16, 0.08, -0.20))]:
        objects.append({
            "id": f"rabbit_foot_{name}",
            "shape": "sphere",
            "material": "rabbit_white",
            "position": [base[0] + off[0], off[1], base[2] + off[2]],
            "scale": [0.14, 0.08, 0.16],
            "path": part(off),
        })

    # Small flowers (simple, readable)
    for i, (p, mat) in enumerate([([-0.2, 0.0, -1.6], "flower_pink"), ([2.0, 0.0, -1.8], "flower_yellow"), ([-1.8, 0.0, -2.2], "flower_blue")]):
        objects.append({"id": f"stem_{i}", "shape": "cylinder", "material": "stem", "position": [p[0], 0.14, p[2]], "scale": [0.03, 0.28, 0.03], "casts_shadow": False})
        objects.append({"id": f"flower_{i}", "shape": "icosphere", "material": mat, "position": [p[0], 0.30, p[2]], "scale": [0.10, 0.06, 0.10], "params": {"subdivisions": 1, "radius": 0.5}, "casts_shadow": False})

    # --- Camera (closer, focused on rabbit/carrot action) ---
    camera = {
        "fov": 40,
        "keys": [
            {"t": 0.0,  "position": [-1.8, 0.95, 2.2], "target": [-0.35, 0.62, -0.7]},
            {"t": 3.0,  "position": [-1.2, 0.90, 2.0], "target": [-0.10, 0.62, -0.75]},
            {"t": 6.0,  "position": [-0.5, 0.88, 1.9], "target": [0.40, 0.58, -0.85]},
            {"t": 9.0,  "position": [0.0, 0.82, 1.8], "target": [0.80, 0.52, -0.95]},
            {"t": 12.0, "position": [0.2, 0.80, 1.75], "target": [0.95, 0.50, -1.0]},
        ],
    }

    scene = {
        "name": "rabbit_meadow_carrot_moon_v2",
        "description": "Stylized rabbit hops toward a glowing carrot in a moonlit meadow. Rendered by video_engine.three_d (in-repo engine).",
        "duration": 12.0,
        "fps": 12,
        "width": 480,
        "height": 270,
        "camera": camera,
        "objects": objects,
        "materials": {
            "grass":        {"albedo": [0.28, 0.52, 0.24], "roughness": 0.95},
            "hill":         {"albedo": [0.12, 0.22, 0.18], "roughness": 1.0},
            "hill2":        {"albedo": [0.10, 0.18, 0.16], "roughness": 1.0},
            "moon":         {"albedo": [1.0, 0.98, 0.88], "emission": 2.6, "emission_colour": [1.0, 0.97, 0.85], "roughness": 0.4},
            "star":         {"albedo": [1.0, 1.0, 1.0], "emission": 3.5, "emission_colour": [1.0, 0.98, 0.92], "roughness": 0.2},
            "carrot":       {"albedo": [1.0, 0.48, 0.10], "roughness": 0.55},
            "carrot_leaf":  {"albedo": [0.22, 0.72, 0.24], "roughness": 0.75},
            "carrot_glow":  {"albedo": [1.0, 0.65, 0.20], "emission": 1.0, "emission_colour": [1.0, 0.60, 0.15], "roughness": 0.3},
            "rabbit_white": {"albedo": [0.96, 0.94, 0.92], "roughness": 0.82},
            "rabbit_cream": {"albedo": [1.0, 0.96, 0.90], "roughness": 0.88},
            "rabbit_pink":  {"albedo": [0.96, 0.66, 0.70], "roughness": 0.80},
            "rabbit_nose":  {"albedo": [0.95, 0.52, 0.58], "roughness": 0.45},
            "eye_dark":     {"albedo": [0.05, 0.05, 0.06], "roughness": 0.2, "metallic": 0.05},
            "eye_white":    {"albedo": [1.0, 1.0, 1.0], "emission": 1.2, "emission_colour": [1.0, 1.0, 1.0], "roughness": 0.1},
            "whisker":      {"albedo": [0.45, 0.42, 0.40], "roughness": 0.6},
            "stem":         {"albedo": [0.20, 0.50, 0.18], "roughness": 0.9},
            "flower_pink":  {"albedo": [0.98, 0.58, 0.74], "roughness": 0.7},
            "flower_yellow":{"albedo": [1.0, 0.90, 0.25], "roughness": 0.7},
            "flower_blue":  {"albedo": [0.50, 0.66, 0.98], "roughness": 0.7},
        },
        "lights": [
            {"type": "directional", "direction": [-0.5, -0.9, -0.3], "colour": [0.62, 0.70, 1.0], "intensity": 0.55},
            {"type": "directional", "direction": [0.5, -0.4, 0.5], "colour": [0.45, 0.50, 0.80], "intensity": 0.18},
            {"type": "point", "position": [-2.2, 3.4, -6.5], "colour": [0.80, 0.86, 1.0], "intensity": 2.2, "radius": 0.8},
            {"type": "point", "position": [1.15, 0.55, -0.8], "colour": [1.0, 0.62, 0.20], "intensity": 2.2, "radius": 0.3},
            {"type": "point", "position": [-0.2, 1.6, 1.8], "colour": [0.95, 0.95, 1.0], "intensity": 1.2, "radius": 0.8},
        ],
        "environment": {
            "ambient": [0.10, 0.12, 0.20],
            "sky": [[0.03, 0.05, 0.12], [0.14, 0.20, 0.40]],
            "fog": {"colour": [0.06, 0.08, 0.14], "density": 0.02},
        },
        "render": {"samples": 1, "supersample": 1.0, "shadows": True, "aperture": 0.0, "exposure": 1.35},
    }

    out = Path(__file__).with_name("rabbit_meadow.json")
    out.write_text(json.dumps(scene, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out} ({len(objects)} objects)")


if __name__ == "__main__":
    main()
