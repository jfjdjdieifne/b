"""Author a scene from the set-piece library, then write it as JSON data."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from video_engine.three_d import sets


def backbone() -> dict:
    objects = []
    gates = sets.arcade("gate", "stone", count=7, first_z=-2.0, spacing=7.4,
                        span=7.6, height=6.0, thickness=0.26, taper=0.97)
    for index, gate in enumerate(gates):
        gate["material"] = "stone" if index % 2 else "stone_lit"
    objects += gates
    # a thin emissive bead line running along each arch: the signal itself, drawn in space
    for index in range(0, 6):
        objects.append(sets.arch(f"gate_edge_{index}", "edge", centre=(0.0, 0.0, -2.0 - index * 7.4 - 0.14),
                                 span=7.6 * 0.97 ** index, height=6.0 * 0.97 ** index,
                                 thickness=0.045, depth=0.05))
    objects += [
        sets.pylon("pylon_l", "metal", base=(-5.4, -0.4, -6.0), height=9.2, width=1.35, depth=1.1),
        sets.pylon("pylon_r", "metal", base=(5.4, -0.4, -6.0), height=9.2, width=1.35, depth=1.1),
        sets.pylon("pylon_far", "metal", base=(0.0, -0.4, -34.0), height=12.0, width=1.6, depth=1.4),
        sets.dish("dish_l", "metal", centre=(-5.4, 9.4, -6.0), radius=1.15, depth=0.42, rotation=[-40, 28, 0]),
        sets.dish("dish_r", "metal", centre=(5.4, 9.4, -6.0), radius=1.15, depth=0.42, rotation=[-40, -28, 0]),
    ]
    objects.append({
        "id": "ground", "shape": "terrain", "material": "wet",
        "position": [0, -0.05, -12], "casts_shadow": False,
        "params": {"size": 90, "divisions": 36, "amplitude": 0.014, "seed": 5},
    })

    # the conduit the message travels through: a curve with real sway
    path = []
    for i in range(90):
        u = i / 89
        z = 4.0 - 40.0 * u
        path.append([1.5 * math.sin(u * 4.4), 1.55 + 0.45 * math.sin(u * 2.2), z])
    objects.append(sets.conduit("conduit", "plasma", path, radius=0.032, sides=8))
    objects.append(sets.conduit("conduit_core", "plasma_hot", path, radius=0.02, sides=6))

    objects.append(sets.shard("packet", "amber", centre=(0, 1.6, 2.0), size=0.30,
                              path=[{"t": 0.0, "position": [0.0, 1.60, 2.4]},
                                    {"t": 2.5, "position": [1.05, 1.85, -6.5], "scale": 0.30},
                                    {"t": 5.6, "position": [-0.85, 1.30, -17.0], "scale": 0.22}]))
    objects.append(sets.shard("packet_b", "amber_dim", centre=(0, 1.5, 0.0), size=0.16,
                              path=[{"t": 0.0, "position": [1.2, 1.9, -2.5]},
                                    {"t": 3.0, "position": [0.4, 1.55, -13.0]},
                                    {"t": 5.6, "position": [0.9, 1.7, -24.0]}]))
    objects.append(sets.shard("packet_c", "amber_dim", centre=(0, 1.5, 0.0), size=0.11,
                              path=[{"t": 0.0, "position": [-1.1, 1.3, 1.0]},
                                    {"t": 3.4, "position": [-0.6, 1.5, -10.0]},
                                    {"t": 5.6, "position": [-1.4, 1.9, -22.0]}]))
    for index, gate_material in enumerate(("plasma", "plasma_hot")):
        objects.append({
            "id": f"gate_glow_{index}", "shape": "torus", "material": "plasma",
            "position": [0.0, 1.75, -3.2 - index * 12.0], "rotation": [90, 0, 0],
            "scale": [0.42, 0.42, 0.42], "path": [
                {"t": 0.0, "position": [0.0, 1.75, -3.2 - index * 12.0], "scale": 0.9},
                {"t": 5.6, "position": [0.0, 1.75, -3.2 - index * 12.0], "scale": 1.25},
            ],
        })

    return {
        "name": "backbone",
        "duration": 6.0, "fps": 24, "width": 1280, "height": 720,
        "metadata": {
            "subject": "the physical backbone a message crosses",
            "authored_with": "video_engine.three_d.sets (sweeps, lofts, lathes, helices, displaced shells)",
            "note": "no photographs, no stills, no primitives-only staging",
        },
        "camera": {
            "fov": 46,
            "shake": {"amplitude": 0.035, "frequency": 0.5},
            "keys": [
                {"t": 0.0, "position": [4.2, 3.4, 14.0], "target": [0.3, 2.6, -5.0]},
                {"t": 1.8, "position": [2.2, 2.7, 9.0], "target": [0.2, 2.15, -8.0]},
                {"t": 3.6, "position": [0.6, 2.05, 4.2], "target": [0.0, 1.80, -12.0]},
                {"t": 5.6, "position": [-0.8, 1.98, -0.8], "target": [0.2, 1.72, -17.0]},
            ],
        },
        "objects": objects,
        "materials": {
            "wet":       {"albedo": [0.045, 0.050, 0.060], "roughness": 0.18, "metallic": 0.6},
            "stone":     {"albedo": [0.11, 0.12, 0.14], "roughness": 0.72},
            "stone_lit": {"albedo": [0.16, 0.17, 0.20], "roughness": 0.66},
            "edge":      {"albedo": [0.35, 0.85, 1.0], "emission": 0.7, "emission_colour": [0.30, 0.80, 1.0], "roughness": 0.3},
            "metal":     {"albedo": [0.62, 0.66, 0.72], "roughness": 0.32, "metallic": 0.9},
            "plasma":    {"albedo": [0.10, 0.62, 0.92], "emission": 1.1, "emission_colour": [0.22, 0.78, 1.0], "roughness": 0.25},
            "plasma_hot":{"albedo": [0.85, 0.95, 1.0], "emission": 2.4, "emission_colour": [0.65, 0.92, 1.0], "roughness": 0.2},
            "amber":     {"albedo": [1.0, 0.62, 0.24], "emission": 3.4, "emission_colour": [1.0, 0.62, 0.22], "roughness": 0.18},
            "amber_dim": {"albedo": [1.0, 0.55, 0.20], "emission": 1.7, "emission_colour": [1.0, 0.55, 0.18], "roughness": 0.25},
        },
        "lights": [
            {"type": "directional", "direction": [-0.35, -0.75, -0.55], "colour": [0.62, 0.74, 1.0], "intensity": 9.0},
            {"type": "point", "position": [1.8, 3.6, 8.0], "colour": [0.80, 0.86, 1.0], "intensity": 90, "radius": 2.0},
            {"type": "point", "position": [-4.4, 2.4, -1.6], "colour": [1.0, 0.60, 0.28], "intensity": 55, "radius": 1.2},
            {"type": "directional", "direction": [0.30, -0.35, 0.90], "colour": [0.35, 0.55, 1.0], "intensity": 0.55},
            {"type": "point", "position": [0.0, 2.1, -2.2], "colour": [1.0, 0.55, 0.20], "intensity": 11, "radius": 0.8},
            {"type": "point", "position": [0.0, 2.2, -9.6], "colour": [0.30, 0.68, 1.0], "intensity": 10, "radius": 0.8},
            {"type": "point", "position": [0.0, 2.4, -17.0], "colour": [1.0, 0.50, 0.18], "intensity": 9, "radius": 0.8},
            {"type": "point", "position": [0.0, 2.6, -24.4], "colour": [0.28, 0.62, 1.0], "intensity": 8, "radius": 0.8},
            {"type": "point", "position": [-5.4, 6.0, -2.0], "colour": [0.30, 0.45, 1.0], "intensity": 7, "radius": 1.4},
        ],
        "environment": {
            "ambient": [0.035, 0.045, 0.070],
            "sky": [[0.006, 0.010, 0.020], [0.035, 0.070, 0.130]],
            "fog": {"colour": [0.010, 0.020, 0.038], "density": 0.030},
        },
        "render": {"samples": 3, "supersample": 1.0, "shadows": True, "aperture": 0.025, "exposure": 0.6},
    }


if __name__ == "__main__":
    destination = Path(__file__).with_name("backbone.json")
    destination.write_text(json.dumps(backbone(), indent=2) + "\n")
    print("wrote", destination)
