#!/usr/bin/env python3
"""
flow_world.py — 12s cinematic 3D technique demo, Cycles CPU, Blender bpy module.

PURPOSE: demonstrate the studio's visual-storytelling capabilities that the
flat cartographic study could not show:
  - a connected 3D world (not a board of slides)
  - continuous camera travel + tracking (no cuts)
  - cause -> effect: each node lights only when the token arrives
  - depth of field, parallax layers, reflective floor, bloom
  - typography that appears on arrival, not as subtitles
  - a match-style reveal at the end (pull back to the whole network)

NO factual claim about any real company, person, amount or event is asserted.
This is a visual-technique demo, not a documentary statement.

Run:
  LD_LIBRARY_PATH=/home/user/build/blender_libs python flow_world.py --still 4.0
  LD_LIBRARY_PATH=/home/user/build/blender_libs python flow_world.py --frames 240
"""
from __future__ import annotations

import argparse
import math
import os
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
FONT = "/tmp/g/youtube_documentary/assets_global/fonts/DejaVuSans-Bold.ttf"
FONT_R = "/tmp/g/youtube_documentary/assets_global/fonts/DejaVuSans.ttf"
OUT = Path(os.environ.get("FLOW_OUT", "/home/user/build/flow_world"))

W, H, FPS, DUR = 1280, 720, 24, 12.0
NODES = [(-6.2, 0.0), (-2.6, 2.4), (1.4, -1.1), (5.2, 1.4), (8.2, -2.2)]
LABELS = ["SOURCE", "BANK", "FACTORY", "MARKET", "YOU"]
ACCENT = [(0.35, 0.72, 0.68), (0.82, 0.62, 0.24), (0.42, 0.66, 0.78),
          (0.84, 0.45, 0.30), (0.92, 0.78, 0.42)]

# token arrival times (seconds) — 5 hops across 12s
ARRIVE = [1.55, 3.85, 6.15, 8.45, 10.55]


def smooth(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ease_io(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def ramp(t, a, b):
    return ease_io((t - a) / max(1e-6, b - a))


def token_pos(t: float):
    """Piecewise smooth path along node chain with eased dwells."""
    full = [(-8.6, -1.9)] + NODES
    tt = [0.2] + ARRIVE
    for i in range(len(tt) - 1):
        if t <= tt[i]:
            return full[i]
        if t < tt[i + 1]:
            k = ramp(t, tt[i], tt[i + 1])
            (x0, y0), (x1, y1) = full[i], full[i + 1]
            # arc upward mid-flight: money "lifts" between institutions
            lift = math.sin(math.pi * k) * 1.15
            return (x0 + (x1 - x0) * k, y0 + (y1 - y0) * k + lift)
    return full[-1]


def cam_at(t: float):
    """One continuous move: low wide -> track the token -> push in -> pull back out."""
    tx, ty = token_pos(t)
    # base tracking position, kept behind-left of the token
    x = tx - 4.6
    y = -10.4
    z = 3.05
    look = (tx + 0.9, ty + 0.10, 0.55)

    # opening: drift in slowly from further out and lower
    k_in = ramp(t, 0.0, 2.2)
    x += (1 - k_in) * 1.6
    z += (1 - k_in) * -0.55
    y += (1 - k_in) * 1.4

    # mid: rise a little for parallax over the network
    z += math.sin(math.pi * min(1.0, t / 11.0)) * 0.35

    # push in on the market node
    k_push = ramp(t, 7.2, 8.6) * (1 - ramp(t, 9.6, 10.5))
    x += k_push * (NODES[3][0] - tx) * 0.55
    y += k_push * 2.1
    z += k_push * 0.35
    look = (look[0], look[1], look[2] + k_push * 0.1)

    # ending: pull back to the whole connected world (the reveal)
    k_out = ramp(t, 10.2, 12.0)
    x += k_out * (-1.2 - x * 0.06)
    y -= k_out * 6.6
    z += k_out * 2.9
    look = (look[0] * (1 - k_out) + 0.6 * k_out,
            look[1] * (1 - k_out) + 0.0 * k_out,
            look[2] * (1 - k_out) + 0.3 * k_out)
    return (x, y, z), look


# ---------------------------------------------------------------- helpers

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, base, rough=0.45, metal=0.0, emit=None, emit_str=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    m.diffuse_color = (*base, 1)
    return m


def bevel(obj, width=0.02, seg=2):
    md = obj.modifiers.new("bev", "BEVEL")
    md.width = width
    md.segments = seg
    md.limit_method = "ANGLE"
    return obj


def hex_node(i, color, glow_key):
    """A beveled hexagonal pad with an emissive inner disc that can light up."""
    x, y = NODES[i]
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.98, depth=0.34, location=(x, y, 0.17))
    pad = bpy.context.object
    pad.name = f"pad{i}"
    pad.rotation_euler[2] = math.radians(30)
    bevel(pad, 0.035, 3)
    pad.data.materials.append(mat(f"padm{i}", (0.045, 0.055, 0.075), rough=0.18, metal=0.85))

    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.80, depth=0.06, location=(x, y, 0.345))
    disc = bpy.context.object
    disc.name = f"disc{i}"
    disc.rotation_euler[2] = math.radians(30)
    dm = mat(f"discm{i}", (0.01, 0.012, 0.016), rough=0.3, metal=0.2, emit=color, emit_str=0.0)
    disc.data.materials.append(dm)

    bpy.ops.mesh.primitive_torus_add(location=(x, y, 0.375), major_radius=0.86, minor_radius=0.017,
                                     major_segments=6, minor_segments=8)
    ring = bpy.context.object
    ring.name = f"ring{i}"
    ring.data.materials.append(mat(f"ringm{i}", color, rough=0.25, metal=1.0,
                                  emit=color, emit_str=0.6))
    return pad, disc, ring, dm


def path_tube(a, b, lift, color):
    """Beveled curve between two nodes, arcing up by `lift`."""
    cu = bpy.data.curves.new(f"path{id(b)}", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.017
    cu.bevel_resolution = 3
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    pts = [(a[0], a[1], 0.38), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.38 + lift), (b[0], b[1], 0.38)]
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(f"tube{id(b)}", cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat(f"tubem{id(b)}", color, rough=0.35, metal=0.6, emit=color, emit_str=0.12))
    return ob


def add_text(body, loc, size=0.40, color=(0.94, 0.94, 0.92), rot_z=0.0, font=FONT):
    cu = bpy.data.curves.new(f"t{body[:6]}", "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = 0.006
    try:
        cu.font = bpy.data.fonts.load(font)
    except Exception:
        pass
    ob = bpy.data.objects.new(f"txt_{body[:8]}", cu)
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, math.radians(rot_z))
    bpy.context.collection.objects.link(ob)
    m = mat(f"tm_{body[:8]}", (0.02, 0.02, 0.02), rough=0.5, emit=color, emit_str=0.0)
    ob.data.materials.append(m)
    return ob, m


def bake_key(obj, path, value, frame):
    if path == "location":
        obj.location = value
    elif path == "rotation_euler":
        obj.rotation_euler = value
    obj.keyframe_insert(data_path=path, frame=frame)


# ---------------------------------------------------------------- scene

def build():
    clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.use_denoising = True
    sc.cycles.samples = 6
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.render.resolution_x = W
    sc.render.resolution_y = H
    sc.render.fps = FPS
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "Medium High Contrast"

    # dark reflective studio floor
    bpy.ops.mesh.primitive_plane_add(size=140, location=(0, 0, 0))
    floor = bpy.context.object
    floor.data.materials.append(mat("floor", (0.014, 0.020, 0.030), rough=0.24, metal=0.72))

    # faint emissive grid on the floor: depth cue + sense of scale
    for i in range(-14, 15):
        if abs(i) > 13:
            continue
        for axis in (0, 1):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
            g = bpy.context.object
            g.scale = (0.012, 26.0, 0.004) if axis == 0 else (26.0, 0.012, 0.004)
            g.location = (i * 2.0, 0, 0.004) if axis == 0 else (0, i * 2.0, 0.004)
            g.data.materials.append(mat(f"grid{i}{axis}", (0.02, 0.05, 0.06), rough=0.4,
                                        emit=(0.16, 0.34, 0.40), emit_str=0.55))

    # world: near-black with a faint cool tone
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.020, 0.028, 0.042, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

    # key light: large soft area from camera-left, warm
    bpy.ops.object.light_add(type="AREA", location=(-5.0, -7.0, 7.0))
    key = bpy.context.object
    key.data.energy = 1500
    key.data.size = 9.0
    key.data.color = (1.0, 0.93, 0.84)

    # rim light from behind, cool — carves silhouettes
    bpy.ops.object.light_add(type="AREA", location=(9.0, 7.5, 5.0))
    rim = bpy.context.object
    rim.data.energy = 1900
    rim.data.size = 7.0
    rim.data.color = (0.62, 0.80, 1.0)

    pads, discs, rings, dmats = [], [], [], []
    for i in range(len(NODES)):
        pad, disc, ring, dm = hex_node(i, ACCENT[i], i)
        pads.append(pad); discs.append(disc); rings.append(ring); dmats.append(dm)

    # connector tubes
    for i in range(len(NODES) - 1):
        path_tube(NODES[i], NODES[i + 1], 0.85, ACCENT[i])

    # parallax dust: tiny emissive cubes scattered at varied depth
    import random
    random.seed(7)
    dust = []
    for _ in range(70):
        px = random.uniform(-13, 13)
        py = random.uniform(-9, 10)
        pz = random.uniform(0.35, 4.2)
        s = random.uniform(0.010, 0.028)
        bpy.ops.mesh.primitive_cube_add(size=s, location=(px, py, pz))
        d = bpy.context.object
        d.data.materials.append(mat(f"dust{_}", ACCENT[_ % 5], rough=0.4,
                                    emit=ACCENT[_ % 5], emit_str=2.2))
        dust.append(d)

    # the travelling token: bright gold core + halo + real point light
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.135)
    core = bpy.context.object
    core.data.materials.append(mat("core", (1.0, 0.86, 0.55), rough=0.25, metal=0.0,
                                   emit=(1.0, 0.82, 0.42), emit_str=22.0))
    bpy.ops.object.light_add(type="POINT", location=(0, 0, 0.6))
    tok_light = bpy.context.object
    tok_light.data.energy = 90
    tok_light.data.color = (1.0, 0.80, 0.45)
    tok_light.data.shadow_soft_size = 0.35

    # motion trail: lagged ghosts that read as speed without motion blur cost
    trail = []
    for k in range(1, 13):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.115 * (1 - k / 15.0))
        gh = bpy.context.object
        st = max(0.02, 6.5 * (1 - k / 13.0))
        gh.data.materials.append(mat(f"tr{k}", (1.0, 0.8, 0.45), rough=0.55,
                                     emit=(1.0, 0.78, 0.40), emit_str=st))
        trail.append(gh)

    # typography per node, revealed on arrival
    texts = []
    for i, lab in enumerate(LABELS):
        x, y = NODES[i]
        ob, m = add_text(lab, (x, y - 1.28, 0.44), size=0.32)
        texts.append((ob, m))

    # title + closing line
    title, tmat = add_text("FOLLOW THE MONEY", (0.55, 1.2, 2.55), size=0.62)
    tmat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0

    # camera
    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 34
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = 7.0
    cam_data.dof.aperture_fstop = 2.8
    cam = bpy.data.objects.new("cam", cam_data)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam

    # bake per-frame animation (deterministic, no f-curve guessing)
    n = int(DUR * FPS)
    prev_disc = [0.0] * len(NODES)
    for f in range(n + 1):
        t = f / FPS
        tp = token_pos(t)
        core.location = (tp[0], tp[1], 0.30 + 0.14)
        core.keyframe_insert("location", frame=f)
        core.rotation_euler = (t * 1.7, t * 2.3, 0)
        core.keyframe_insert("rotation_euler", frame=f)
        tok_light.location = (tp[0], tp[1], 0.72)
        tok_light.keyframe_insert("location", frame=f)
        for k, gh in enumerate(trail, start=1):
            q = token_pos(max(0.0, t - k * 0.055))
            gh.location = (q[0], q[1], 0.44 + 0.14 * (1 - k / 13.0))
            gh.keyframe_insert("location", frame=f)

        pos, look = cam_at(t)
        cam.location = pos
        cam.keyframe_insert("location", frame=f)
        dx, dy, dz = look[0] - pos[0], look[1] - pos[1], look[2] - pos[2]
        # Blender camera looks down local -Z: forward = (-sin(ry)sin(rx), cos(ry)sin(rx), -cos(rx))
        ry = math.atan2(-dx, dy)
        rx = math.atan2(math.hypot(dx, dy), -dz)
        cam.rotation_euler = (rx, 0, ry)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam_data.dof.focus_distance = max(2.0, math.hypot(dx, dy, dz) - 0.9)
        cam_data.dof.keyframe_insert("focus_distance", frame=f)

        # node pulse: ignite on arrival, hold, then settle
        for i in range(len(NODES)):
            a = ARRIVE[i]
            lit = smooth((t - (a - 0.10)) / 0.45)
            settle = 1.0 - 0.45 * smooth((t - (a + 0.55)) / 1.1)
            v = lit * settle
            dmats[i].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.55 + 7.5 * v
            dmats[i].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert(
                "default_value", frame=f)
            s = 1.0 + 0.16 * (v - prev_disc[i]) if v > prev_disc[i] else 1.0
            prev_disc[i] = v
            txt_ob, txt_m = texts[i]
            txt_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.55 + 3.2 * v
            txt_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert(
                "default_value", frame=f)

    # title: billboarded, revealed with the final pull-back
    for f in range(n + 1):
        t = f / FPS
        v = smooth((t - 10.05) / 0.75)
        tmat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.4 * v
        tmat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert(
            "default_value", frame=f)
        title.hide_render = (v <= 0.001)
        title.keyframe_insert("hide_render", frame=f)
        title.rotation_euler = cam.rotation_euler.copy()
        title.keyframe_insert("rotation_euler", frame=f)
        title.scale = (1.0, 1.0, 1.0 + 0.04 * v)
        title.keyframe_insert("scale", frame=f)

    # compositor: bloom + subtle dispersion + vignette
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    glare = nt.nodes.new("CompositorNodeGlare")
    glare.glare_type = "FOG_GLOW"
    glare.quality = "HIGH"
    glare.threshold = 0.85
    glare.size = 8
    glare.mix = -0.25
    lens = nt.nodes.new("CompositorNodeLensdist")
    lens.inputs["Distortion"].default_value = -0.008
    lens.inputs["Dispersion"].default_value = 0.012
    comp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    nt.links.new(glare.outputs["Image"], lens.inputs["Image"])
    nt.links.new(lens.outputs["Image"], comp.inputs["Image"])

    sc.frame_start = 0
    sc.frame_end = n
    OUT.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(OUT / "f")
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 30
    return sc, cam


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--frames", type=int, default=None)
    ap.add_argument("--samples", type=int, default=6)
    ap.add_argument("--res", type=float, default=1.0)
    a = ap.parse_args()

    sc, cam = build()
    sc.cycles.samples = a.samples
    sc.render.resolution_percentage = int(a.res * 100)

    if a.still is not None:
        sc.frame_set(int(a.still * FPS))
        sc.render.filepath = str(OUT / f"still_{a.still:.1f}.png")
        bpy.ops.render.render(write_still=True)
        print("STILL", sc.render.filepath, flush=True)
        return

    n = a.frames if a.frames else int(DUR * FPS)
    sc.frame_end = n
    for f in range(n):
        sc.frame_set(f)
        sc.render.filepath = str(OUT / f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        if f % 12 == 0:
            print(f"FRAME {f}/{n}", flush=True)
    print("DONE", n, flush=True)


if __name__ == "__main__":
    main()
