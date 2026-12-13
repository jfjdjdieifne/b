"""Build a simple 10-20s rabbit meadow scene for the video_engine 3D rasterizer.

This is an authored scene (not a generated model). The "rabbit" is a stylized
character composed from procedural primitives, animated with keyframed paths.
"""
from __future__ import annotations

import json
import math
from pathlib import Path


def lerp(a, b, u):
    return a + (b - a) * u


def hop_arc(t, t0, t1, start, end, height=0.35):
    """Return a keyframe dict for a hop between start/end over [t0,t1]."""
    # not used directly; we build keyframes
    pass


def build_hop_path(base, hops, idle_end=0.0):
    """Build a path (list of keyframes) from a base position and hop segments.

    hops: list of dicts with keys t0,t1,dx,dy,dz,height
    Before first hop, stays at base. Between hops, stays at landing.
    """
    x0, y0, z0 = base
    keys = []
    # initial hold
    if not hops:
        return [{"t": 0.0, "position": [x0, y0, z0]}]
    first_t = hops[0]["t0"]
    keys.append({"t": 0.0, "position": [x0, y0, z0]})
    if first_t > 0.01:
        keys.append({"t": first_t, "position": [x0, y0, z0]})
    cx, cy, cz = x0, y0, z0
    for i, h in enumerate(hops):
        t0, t1 = h["t0"], h["t1"]
        dx, dy, dz = h.get("dx", 0.0), h.get("dy", 0.0), h.get("dz", 0.0)
        height = h.get("height", 0.35)
        # squash before jump
        pre = max(keys[-1]["t"] + 0.01, t0 - 0.12)
        if pre > keys[-1]["t"] + 0.02:
            keys.append({"t": pre, "position": [cx, cy - 0.03, cz], "scale": None})
        # takeoff
        keys.append({"t": t0, "position": [cx, cy - 0.02, cz]})
        # apex
        mid = (t0 + t1) / 2
        keys.append({"t": mid, "position": [cx + dx * 0.5, cy + dy * 0.5 + height, cz + dz * 0.5]})
        # landing
        nx, ny, nz = cx + dx, cy + dy, cz + dz
        keys.append({"t": t1, "position": [nx, ny - 0.02, nz]})
        # settle
        settle = min(t1 + 0.12, hops[i + 1]["t0"] - 0.02 if i + 1 < len(hops) else t1 + 0.12)
        keys.append({"t": settle, "position": [nx, ny, nz]})
        cx, cy, cz = nx, ny, nz
        # hold until next hop
        if i + 1 < len(hops):
            next_t0 = hops[i + 1]["t0"]
            if next_t0 > settle + 0.02:
                keys.append({"t": next_t0 - 0.12, "position": [cx, cy, cz]})
    # final hold
    last = keys[-1]["t"]
    if last < 12.0:
        keys.append({"t": 12.0, "position": [cx, cy, cz]})
    # dedupe/sort
    cleaned = []
    for k in keys:
        if not cleaned or k["t"] > cleaned[-1]["t"] + 1e-4:
            cleaned.append({"t": round(k["t"], 4), "position": [round(v, 5) for v in k["position"]]})
        else:
            cleaned[-1] = {"t": round(k["t"], 4), "position": [round(v, 5) for v in k["position"]]}
    return cleaned


def offset_path(path, offset):
    ox, oy, oz = offset
    out = []
    for k in path:
        p = k["position"]
        nk = {"t": k["t"], "position": [round(p[0] + ox, 5), round(p[1] + oy, 5), round(p[2] + oz, 5)]}
        if "scale" in k:
            nk["scale"] = k["scale"]
        out.append(nk)
    return out


def static_path(base):
    x, y, z = base
    return [{"t": 0.0, "position": [x, y, z]}, {"t": 12.0, "position": [x, y, z]}]


def main():
    objects = []

    # --- Environment ---
    objects.append({
        "id": "ground",
        "shape": "terrain",
        "material": "grass",
        "position": [0, -0.05, -1.5],
        "scale": [1.0, 1.0, 1.0],
        "params": {"size": 18, "divisions": 36, "amplitude": 0.10, "seed": 11},
        "casts_shadow": False,
    })
    # distant hill
    objects.append({
        "id": "hill_back",
        "shape": "sphere",
        "material": "hill",
        "position": [2.5, -1.8, -9.0],
        "scale": [10.0, 3.5, 6.0],
        "casts_shadow": False,
    })
    objects.append({
        "id": "hill_left",
        "shape": "sphere",
        "material": "hill2",
        "position": [-6.0, -2.2, -7.0],
        "scale": [8.0, 3.0, 5.0],
        "casts_shadow": False,
    })

    # Moon
    objects.append({
        "id": "moon",
        "shape": "sphere",
        "material": "moon",
        "position": [-2.8, 3.8, -10.5],
        "scale": [1.2, 1.2, 1.2],
        "casts_shadow": False,
    })

    # Small stars (emissive tiny spheres)
    star_positions = [
        (-4.5, 4.8, -10.0), (-1.2, 5.2, -10.5), (1.5, 4.6, -10.2),
        (3.8, 5.0, -10.8), (0.3, 5.6, -11.0), (4.8, 4.1, -9.8),
        (-3.2, 5.5, -11.2), (2.4, 5.4, -10.6),
    ]
    for i, p in enumerate(star_positions):
        objects.append({
            "id": f"star_{i}",
            "shape": "icosphere",
            "material": "star",
            "position": list(p),
            "scale": [0.06, 0.06, 0.06],
            "params": {"subdivisions": 1, "radius": 0.5},
            "casts_shadow": False,
        })

    # Flowers
    flower_specs = [
        ((-1.4, 0.02, -1.2), "flower_pink"),
        ((1.8, 0.02, -2.2), "flower_yellow"),
        ((-0.6, 0.01, -3.0), "flower_pink"),
        ((2.6, 0.02, -0.8), "flower_yellow"),
        ((-2.2, 0.02, -2.6), "flower_blue"),
    ]
    for i, (pos, mat) in enumerate(flower_specs):
        # stem
        objects.append({
            "id": f"stem_{i}",
            "shape": "cylinder",
            "material": "stem",
            "position": [pos[0], pos[1] + 0.12, pos[2]],
            "scale": [0.03, 0.24, 0.03],
            "casts_shadow": False,
        })
        # petals
        objects.append({
            "id": f"flower_{i}",
            "shape": "icosphere",
            "material": mat,
            "position": [pos[0], pos[1] + 0.26, pos[2]],
            "scale": [0.09, 0.05, 0.09],
            "params": {"subdivisions": 1, "radius": 0.5},
            "casts_shadow": False,
        })
        # center
        objects.append({
            "id": f"flower_c_{i}",
            "shape": "icosphere",
            "material": "flower_center",
            "position": [pos[0], pos[1] + 0.28, pos[2]],
            "scale": [0.035, 0.035, 0.035],
            "params": {"subdivisions": 1, "radius": 0.5},
            "casts_shadow": False,
        })

    # --- Carrot (the target) ---
    carrot_pos = [1.35, 0.0, -1.4]
    objects.append({
        "id": "carrot_body",
        "shape": "cone",
        "material": "carrot",
        "position": [carrot_pos[0], 0.18, carrot_pos[2]],
        "rotation": [180, 0, 0],
        "scale": [0.16, 0.36, 0.16],
    })
    # leafy top
    for j, (rx, rz, h) in enumerate([(-0.05, 0.0, 0.22), (0.04, -0.04, 0.18), (0.03, 0.05, 0.20)]):
        objects.append({
            "id": f"carrot_leaf_{j}",
            "shape": "cone",
            "material": "carrot_leaf",
            "position": [carrot_pos[0] + rx, 0.42 + h/2 - 0.11, carrot_pos[2] + rz],
            "rotation": [0, j * 40, (j - 1) * 18],
            "scale": [0.04, h, 0.08],
            "casts_shadow": False,
        })
    # magical glow around carrot
    objects.append({
        "id": "carrot_glow",
        "shape": "sphere",
        "material": "carrot_glow",
        "position": [carrot_pos[0], 0.22, carrot_pos[2]],
        "scale": [0.32, 0.32, 0.32],
        "casts_shadow": False,
        "path": [
            {"t": 0.0, "position": [carrot_pos[0], 0.22, carrot_pos[2]], "scale": 0.28},
            {"t": 2.0, "position": [carrot_pos[0], 0.24, carrot_pos[2]], "scale": 0.36},
            {"t": 4.0, "position": [carrot_pos[0], 0.22, carrot_pos[2]], "scale": 0.28},
            {"t": 6.0, "position": [carrot_pos[0], 0.24, carrot_pos[2]], "scale": 0.36},
            {"t": 8.0, "position": [carrot_pos[0], 0.22, carrot_pos[2]], "scale": 0.30},
            {"t": 10.0, "position": [carrot_pos[0], 0.24, carrot_pos[2]], "scale": 0.38},
            {"t": 12.0, "position": [carrot_pos[0], 0.22, carrot_pos[2]], "scale": 0.30},
        ],
    })

    # --- Rabbit (stylized) ---
    # Base position: sitting near left, facing toward carrot (+x, -z slightly)
    # We'll animate with a shared hop path for the whole body.
    base = [-1.4, 0.0, -0.8]
    hops = [
        {"t0": 4.2, "t1": 4.9, "dx": 0.75, "dy": 0.0, "dz": -0.18, "height": 0.32},
        {"t0": 6.8, "t1": 7.5, "dx": 0.70, "dy": 0.0, "dz": -0.18, "height": 0.30},
    ]
    body_path = build_hop_path(base, hops)

    def part(offset, extra_path=None):
        p = offset_path(body_path, offset)
        if extra_path:
            # overlay extra motion (not used now)
            pass
        return p

    # Body
    objects.append({
        "id": "rabbit_body",
        "shape": "superellipsoid",
        "material": "rabbit_fur",
        "position": [base[0], 0.32, base[2]],
        "rotation": [0, 0, -10],
        "scale": [0.42, 0.34, 0.36],
        "params": {"e1": 0.55, "e2": 0.65, "segments": 20, "rings": 14},
        "path": part((0.0, 0.32, 0.0)),
    })
    # Belly
    objects.append({
        "id": "rabbit_belly",
        "shape": "sphere",
        "material": "rabbit_belly",
        "position": [base[0] + 0.08, 0.26, base[2] + 0.02],
        "scale": [0.26, 0.24, 0.26],
        "path": part((0.08, 0.26, 0.02)),
    })
    # Head
    objects.append({
        "id": "rabbit_head",
        "shape": "sphere",
        "material": "rabbit_fur",
        "position": [base[0] + 0.28, 0.58, base[2]],
        "scale": [0.34, 0.32, 0.32],
        "path": part((0.28, 0.58, 0.0)),
    })
    # Cheek fluff left/right
    objects.append({
        "id": "rabbit_cheek_l",
        "shape": "sphere",
        "material": "rabbit_belly",
        "position": [base[0] + 0.34, 0.50, base[2] + 0.12],
        "scale": [0.12, 0.10, 0.10],
        "path": part((0.34, 0.50, 0.12)),
    })
    objects.append({
        "id": "rabbit_cheek_r",
        "shape": "sphere",
        "material": "rabbit_belly",
        "position": [base[0] + 0.34, 0.50, base[2] - 0.12],
        "scale": [0.12, 0.10, 0.10],
        "path": part((0.34, 0.50, -0.12)),
    })

    # Ears
    ear_l_base = (0.22, 0.92, 0.10)
    ear_r_base = (0.22, 0.92, -0.10)
    # ears perk: start a bit lower/tilted, perk up at t=2.0-2.8, relax slightly after hop
    def ear_path(ebase, side=1):
        bx, by, bz = base[0] + ebase[0], ebase[1], base[2] + ebase[2]
        # combine body hops and a small perk motion
        p = []
        # build manually with ear perk
        ear_offset_y = -0.08  # relaxed
        # before perk
        p.append({"t": 0.0, "position": [bx, by + ear_offset_y, bz]})
        p.append({"t": 1.8, "position": [bx, by + ear_offset_y, bz]})
        # perk up
        p.append({"t": 2.4, "position": [bx, by + 0.04, bz + side * 0.01]})
        p.append({"t": 4.0, "position": [bx, by + 0.02, bz]})
        # follow hops by adding body displacement
        # hop 1
        p.append({"t": 4.2, "position": [bx, by - 0.02, bz]})
        p.append({"t": 4.55, "position": [bx + 0.375, by + 0.32 + 0.04, bz - 0.09]})
        p.append({"t": 4.9, "position": [bx + 0.75, by - 0.02, bz - 0.18]})
        p.append({"t": 5.1, "position": [bx + 0.75, by + 0.01, bz - 0.18]})
        p.append({"t": 6.6, "position": [bx + 0.75, by + 0.01, bz - 0.18]})
        # hop 2
        p.append({"t": 6.8, "position": [bx + 0.75, by - 0.02, bz - 0.18]})
        p.append({"t": 7.15, "position": [bx + 1.10, by + 0.30 + 0.04, bz - 0.27]})
        p.append({"t": 7.5, "position": [bx + 1.45, by - 0.02, bz - 0.36]})
        p.append({"t": 7.7, "position": [bx + 1.45, by + 0.02, bz - 0.36]})
        # curious lean forward (ears forward)
        p.append({"t": 9.0, "position": [bx + 1.45, by + 0.03, bz - 0.36]})
        p.append({"t": 10.0, "position": [bx + 1.52, by - 0.02, bz - 0.36 + side * 0.0]})
        p.append({"t": 12.0, "position": [bx + 1.52, by - 0.01, bz - 0.36]})
        return p

    for side, name, zoff in [(1, "l", 0.10), (-1, "r", -0.10)]:
        objects.append({
            "id": f"rabbit_ear_{name}",
            "shape": "superellipsoid",
            "material": "rabbit_fur",
            "position": [base[0] + 0.22, 0.92, base[2] + zoff],
            "rotation": [8, 0, side * 12],
            "scale": [0.10, 0.42, 0.08],
            "params": {"e1": 0.25, "e2": 0.45, "segments": 14, "rings": 10},
            "path": ear_path((0.22, 0.92, zoff), side=side),
        })
        objects.append({
            "id": f"rabbit_ear_inner_{name}",
            "shape": "superellipsoid",
            "material": "rabbit_inner_ear",
            "position": [base[0] + 0.25, 0.90, base[2] + zoff + side * 0.005],
            "rotation": [8, 0, side * 12],
            "scale": [0.05, 0.30, 0.03],
            "params": {"e1": 0.25, "e2": 0.45, "segments": 12, "rings": 8},
            "path": ear_path((0.25, 0.90, zoff + side * 0.005), side=side),
        })

    # Eyes
    for side, name, zoff in [(1, "l", 0.10), (-1, "r", -0.10)]:
        objects.append({
            "id": f"rabbit_eye_{name}",
            "shape": "sphere",
            "material": "eye_dark",
            "position": [base[0] + 0.42, 0.62, base[2] + zoff],
            "scale": [0.045, 0.05, 0.04],
            "path": part((0.42, 0.62, zoff)),
        })
        # eye highlight
        objects.append({
            "id": f"rabbit_eye_hl_{name}",
            "shape": "sphere",
            "material": "eye_highlight",
            "position": [base[0] + 0.445, 0.635, base[2] + zoff + side * 0.005],
            "scale": [0.015, 0.015, 0.015],
            "path": part((0.445, 0.635, zoff + side * 0.005)),
        })

    # Nose
    objects.append({
        "id": "rabbit_nose",
        "shape": "sphere",
        "material": "nose_pink",
        "position": [base[0] + 0.46, 0.55, base[2]],
        "scale": [0.05, 0.04, 0.045],
        "path": part((0.46, 0.55, 0.0)),
    })
    # Mouth line / whisker dots (tiny)
    for side, zoff in [(1, 0.05), (-1, -0.05), (1, 0.09), (-1, -0.09)]:
        objects.append({
            "id": f"whisker_dot_{side}_{abs(int(zoff*100))}",
            "shape": "sphere",
            "material": "whisker",
            "position": [base[0] + 0.43, 0.52, base[2] + zoff],
            "scale": [0.012, 0.012, 0.012],
            "path": part((0.43, 0.52, zoff)),
        })

    # Tail
    objects.append({
        "id": "rabbit_tail",
        "shape": "icosphere",
        "material": "rabbit_belly",
        "position": [base[0] - 0.24, 0.34, base[2]],
        "scale": [0.14, 0.14, 0.14],
        "params": {"subdivisions": 2, "radius": 0.5, "noise": 0.08, "seed": 7},
        "path": part((-0.24, 0.34, 0.0)),
    })

    # Feet (front/back, left/right) - simple spheres
    feet = [
        ("front_l", (0.22, 0.08, 0.16)),
        ("front_r", (0.22, 0.08, -0.16)),
        ("back_l", (-0.12, 0.08, 0.18)),
        ("back_r", (-0.12, 0.08, -0.18)),
    ]
    for name, off in feet:
        objects.append({
            "id": f"rabbit_foot_{name}",
            "shape": "sphere",
            "material": "rabbit_fur",
            "position": [base[0] + off[0], off[1], base[2] + off[2]],
            "scale": [0.11, 0.07, 0.13],
            "path": part(off),
        })

    # --- Camera ---
    camera = {
        "fov": 42,
        "keys": [
            {"t": 0.0,  "position": [-3.2, 1.35, 3.8], "target": [-0.8, 0.55, -0.9]},
            {"t": 2.5,  "position": [-2.6, 1.20, 3.4], "target": [-0.6, 0.58, -1.0]},
            {"t": 5.0,  "position": [-1.8, 1.05, 3.0], "target": [-0.1, 0.52, -1.0]},
            {"t": 7.2,  "position": [-1.2, 0.95, 2.8], "target": [0.45, 0.48, -1.1]},
            {"t": 9.5,  "position": [-0.6, 0.82, 2.4], "target": [0.95, 0.42, -1.2]},
            {"t": 12.0, "position": [-0.2, 0.78, 2.2], "target": [1.15, 0.40, -1.3]},
        ],
    }

    scene = {
        "name": "rabbit_meadow_carrot_moon",
        "description": "A stylized rabbit notices a glowing carrot in a moonlit meadow, hops toward it, and sniffs it. Rendered by video_engine.three_d (our in-repo engine).",
        "duration": 12.0,
        "fps": 12,
        "width": 480,
        "height": 270,
        "camera": camera,
        "objects": objects,
        "materials": {
            "grass":         {"albedo": [0.22, 0.42, 0.18], "roughness": 0.95, "metallic": 0.0},
            "hill":          {"albedo": [0.10, 0.18, 0.16], "roughness": 1.0},
            "hill2":         {"albedo": [0.08, 0.15, 0.14], "roughness": 1.0},
            "moon":          {"albedo": [1.0, 0.98, 0.88], "emission": 2.8, "emission_colour": [1.0, 0.97, 0.85], "roughness": 0.4},
            "moon_glow":     {"albedo": [0.8, 0.86, 1.0], "emission": 0.4, "emission_colour": [0.75, 0.85, 1.0], "roughness": 1.0, "opacity": 0.35},
            "star":          {"albedo": [1.0, 1.0, 1.0], "emission": 3.5, "emission_colour": [1.0, 0.98, 0.92], "roughness": 0.2},
            "stem":          {"albedo": [0.18, 0.45, 0.16], "roughness": 0.9},
            "flower_pink":   {"albedo": [0.95, 0.55, 0.72], "roughness": 0.7},
            "flower_yellow": {"albedo": [0.98, 0.86, 0.28], "roughness": 0.7},
            "flower_blue":   {"albedo": [0.45, 0.62, 0.95], "roughness": 0.7},
            "flower_center": {"albedo": [1.0, 0.88, 0.35], "roughness": 0.6},
            "carrot":        {"albedo": [0.95, 0.45, 0.12], "roughness": 0.65},
            "carrot_leaf":   {"albedo": [0.20, 0.62, 0.20], "roughness": 0.8},
            "carrot_glow":   {"albedo": [1.0, 0.65, 0.20], "emission": 1.2, "emission_colour": [1.0, 0.62, 0.18], "roughness": 0.3, "opacity": 0.30},
            "rabbit_fur":    {"albedo": [0.93, 0.90, 0.86], "roughness": 0.85},
            "rabbit_belly":  {"albedo": [0.98, 0.96, 0.93], "roughness": 0.9},
            "rabbit_inner_ear": {"albedo": [0.96, 0.72, 0.74], "roughness": 0.85},
            "eye_dark":      {"albedo": [0.06, 0.05, 0.05], "roughness": 0.25, "metallic": 0.1},
            "eye_highlight": {"albedo": [1.0, 1.0, 1.0], "emission": 1.5, "emission_colour": [1.0, 1.0, 1.0], "roughness": 0.1},
            "nose_pink":     {"albedo": [0.92, 0.58, 0.60], "roughness": 0.5},
            "whisker":       {"albedo": [0.75, 0.72, 0.70], "roughness": 0.6},
        },
        "lights": [
            {"type": "directional", "direction": [-0.6, -0.8, -0.4], "colour": [0.55, 0.62, 1.0], "intensity": 0.35},
            {"type": "directional", "direction": [0.4, -0.5, 0.6], "colour": [0.35, 0.42, 0.75], "intensity": 0.12},
            {"type": "point", "position": [-2.8, 3.8, -8.0], "colour": [0.75, 0.82, 1.0], "intensity": 2.4, "radius": 0.8},
            {"type": "point", "position": [1.35, 0.45, -1.2], "colour": [1.0, 0.62, 0.20], "intensity": 1.8, "radius": 0.25},
            {"type": "point", "position": [0.0, 1.2, 1.5], "colour": [0.85, 0.88, 1.0], "intensity": 0.8, "radius": 0.8},
        ],
        "environment": {
            "ambient": [0.08, 0.10, 0.16],
            "sky": [[0.02, 0.03, 0.08], [0.10, 0.16, 0.32]],
            "fog": {"colour": [0.05, 0.07, 0.12], "density": 0.035},
        },
        "render": {"samples": 1, "supersample": 1.0, "shadows": True, "aperture": 0.0, "exposure": 1.25},
    }

    out = Path(__file__).with_name("rabbit_meadow.json")
    out.write_text(json.dumps(scene, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out} ({len(objects)} objects)")


if __name__ == "__main__":
    main()
