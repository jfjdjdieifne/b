#!/usr/bin/env python3
"""
blackout.py — 12s 3D explainer with a real story and a real causal chain.

STORY (documented public record, no invented figures):
  4 October 2021. Facebook's own networks were withdrawn from the internet's
  routing table. The company's services disappeared, and because internal
  systems rode the same network, staff reportedly could not use badge readers
  to enter buildings to fix it. Roughly six hours.

VISUAL ARGUMENT (this is the point, not decoration):
  1. A connected network is alive            -> the thing that exists
  2. One withdrawal at the centre            -> the cause
  3. Darkness spreads outward in waves       -> the cascade (cause -> effect)
  4. The camera travels out to a physical door whose reader dies too
                                             -> the consequence nobody expects
  5. Pull back: one red light left in a dark network  -> the earned payoff

Everything is one continuous camera move in one connected world (no cuts),
matching the studio's one-shot / continuity model.

Run:
  LD_LIBRARY_PATH=/home/user/build/blender_libs python blackout.py --still 3.0
  LD_LIBRARY_PATH=/home/user/build/blender_libs python blackout.py --frames 288
"""
from __future__ import annotations

import argparse
import math
import os
from pathlib import Path

import bpy

OUT = Path(os.environ.get("BK_OUT", "/home/user/build/blackout"))
FONT = "/tmp/g/youtube_documentary/assets_global/fonts/DejaVuSans-Bold.ttf"
W, H, FPS, DUR = 1280, 720, 24, 12.0

TEAL = (0.24, 0.66, 0.74)
GOLD = (0.95, 0.78, 0.42)
RED = (0.86, 0.16, 0.14)
INK = (0.90, 0.92, 0.94)

# cascade timing: hub dies, then each ring falls
T_HUB = 4.55
RING_LAG = 0.62
# door moment
T_DOOR = 8.85


def ease(x):
    x = max(0.0, min(1.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def lerp(a, b, k):
    return a + (b - a) * k


def lerp3(a, b, k):
    return tuple(lerp(a[i], b[i], k) for i in range(3))


# ---------------------------------------------------------------- scene bits

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, base, rough=0.45, metal=0.0, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    m.diffuse_color = (*base, 1)
    return m


def emis(m):
    return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


def key_strength(m, frames_values):
    """Sparse keys with linear interpolation: cheap for many materials."""
    for f, v in frames_values:
        emis(m).default_value = v
        emis(m).keyframe_insert("default_value", frame=f)


def ring(radius, count, z=0.16, rot=0.0):
    pts = []
    for i in range(count):
        a = rot + 2 * math.pi * i / count
        pts.append((radius * math.cos(a), radius * math.sin(a), z))
    return pts


def dots(points, radius, material, name):
    meshes = []
    for p in points:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=radius, location=p)
        ob = bpy.context.object
        ob.data.materials.append(material)
        meshes.append(ob)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in meshes:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    out = bpy.context.view_layer.objects.active
    out.name = name
    return out


def links(splines_pts, material, name, bevel=0.012):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel
    cu.bevel_resolution = 2
    for a, b in splines_pts:
        sp = cu.splines.new("POLY")
        sp.points.add(1)
        sp.points[0].co = (a[0], a[1], a[2], 1)
        sp.points[1].co = (b[0], b[1], b[2], 1)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def text_obj(body, size, color=INK, strength=0.0):
    cu = bpy.data.curves.new("t" + body[:6], "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = 0.004
    try:
        cu.font = bpy.data.fonts.load(FONT)
    except Exception:
        pass
    ob = bpy.data.objects.new("txt_" + body[:6], cu)
    bpy.context.collection.objects.link(ob)
    m = mat("tm" + body[:6], (0.02, 0.02, 0.02), rough=0.5, emit=color, emit_str=strength)
    ob.data.materials.append(m)
    return ob, m


# ---------------------------------------------------------------- build

def build(samples=4, res=1.0):
    clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.max_bounces = 2
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.samples = samples
    sc.render.resolution_x = W
    sc.render.resolution_y = H
    sc.render.resolution_percentage = int(res * 100)
    sc.render.fps = FPS
    sc.view_settings.view_transform = "Filmic"
    sc.view_settings.look = "Medium High Contrast"

    # ---- world + floor
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.016, 0.022, 0.034, 1)

    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0))
    bpy.context.object.data.materials.append(
        mat("floor", (0.012, 0.017, 0.026), rough=0.30, metal=0.60))

    # ---- lighting
    bpy.ops.object.light_add(type="AREA", location=(-7, -9, 9))
    k = bpy.context.object
    k.data.energy = 420
    k.data.size = 12
    k.data.color = (0.80, 0.90, 1.0)

    bpy.ops.object.light_add(type="AREA", location=(6, 14, 6))
    r = bpy.context.object
    r.data.energy = 260
    r.data.size = 8
    r.data.color = (1.0, 0.72, 0.55)

    # ---- network layers (hub + 3 rings)
    layers = []
    hub_pt = (0.0, 0.0, 0.22)
    ring_pts = [
        ring(3.1, 8, 0.18, 0.2),
        ring(6.0, 14, 0.18, 0.0),
        ring(9.2, 18, 0.18, 0.1),
    ]

    hub_m = mat("hub", (0.05, 0.06, 0.07), rough=0.25, metal=0.7, emit=GOLD, emit_str=9.0)
    hub = dots([hub_pt], 0.30, hub_m, "hub")

    ring_mats = []
    for i, pts in enumerate(ring_pts):
        m = mat(f"r{i}", (0.04, 0.05, 0.06), rough=0.3, metal=0.6,
                emit=TEAL, emit_str=5.0 - i * 1.1)
        dots(pts, 0.17 - i * 0.02, m, f"ring{i}")
        ring_mats.append(m)

    # links: hub->r1, r1->r2 (nearest), r2->r3
    link_mats = []
    def build_links(inner, outer, name, strength):
        pairs = []
        for o in outer:
            best = min(inner, key=lambda p: (p[0] - o[0]) ** 2 + (p[1] - o[1]) ** 2)
            pairs.append((best, o))
        m = mat("lm" + name, (0.03, 0.05, 0.06), rough=0.35, metal=0.4,
                emit=TEAL, emit_str=strength)
        links(pairs, m, name)
        link_mats.append(m)

    build_links([hub_pt], ring_pts[0], "l1", 2.4)
    build_links(ring_pts[0], ring_pts[1], "l2", 1.7)
    build_links(ring_pts[1], ring_pts[2], "l3", 1.1)

    # ---- the door (the consequence) at the edge of the same world
    DOOR = (0.0, 12.4, 0.0)
    frame_m = mat("doorframe", (0.05, 0.055, 0.065), rough=0.35, metal=0.75)
    for dx, dz, sx, sz in [(-0.95, 1.35, 0.09, 2.7), (0.95, 1.35, 0.09, 2.7),
                           (0.0, 2.66, 1.98, 0.09), (0.0, 0.02, 1.98, 0.06)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(DOOR[0] + dx, DOOR[1], DOOR[2] + dz))
        ob = bpy.context.object
        ob.scale = (sx, 0.12, sz)
        ob.data.materials.append(frame_m)

    # wall: gives the door a room, so it is a place and not a floating rectangle
    bpy.ops.mesh.primitive_plane_add(size=26, location=(DOOR[0], DOOR[1] + 0.55, 4.2))
    wall = bpy.context.object
    wall.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.mesh.primitive_plane_add(size=26, location=(DOOR[0], DOOR[1] + 0.52, 2.7))
    wall2 = bpy.context.object
    wall2.rotation_euler = (math.radians(90), 0, 0)
    wall2.scale = (1, 0.42, 1)
    wall2.location[2] = 2.2
    wall2.data.materials.append(mat("wall", (0.030, 0.036, 0.048), rough=0.55, metal=0.15))
    wall.data.materials.append(mat("wallb", (0.024, 0.029, 0.039), rough=0.6, metal=0.1))

    # faint emissive reveal on the door frame so the silhouette still reads in the dark
    frame_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.25, 0.34, 0.42, 1)
    frame_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.30

    bpy.ops.mesh.primitive_cube_add(size=1, location=(DOOR[0] + 1.02, DOOR[1] - 0.10, 1.28))
    panel = bpy.context.object
    panel.scale = (0.13, 0.05, 0.20)
    panel_m = mat("badge", (0.02, 0.02, 0.02), rough=0.4,
                  emit=(0.20, 0.95, 0.45), emit_str=7.0)
    panel.data.materials.append(panel_m)
    bpy.ops.object.light_add(type="POINT", location=(DOOR[0] + 1.02, DOOR[1] - 0.55, 1.30))
    panel_light = bpy.context.object
    panel_light.data.energy = 12
    panel_light.data.color = (0.30, 0.95, 0.50)
    panel_light.data.shadow_soft_size = 0.2

    # ---- typography (billboarded, one idea at a time)
    texts = []
    for body, size in [("4 OCTOBER 2021", 0.40),
                       ("ONE ROUTE WAS WITHDRAWN", 0.235),
                       ("THE NETWORK WENT DARK", 0.235),
                       ("EVEN THE DOORS", 0.205),
                       ("ABOUT SIX HOURS", 0.360)]:
        ob, m = text_obj(body, size)
        texts.append((ob, m))
    # captions live in front of the lens (framing guaranteed), not at fixed world spots
    TXT_CUES = [(0.75, 2.55, 4.6, 0.52), (2.95, 4.60, 4.3, 0.60),
                (5.05, 7.55, 4.1, 0.64), (8.30, 10.10, 4.0, 0.72),
                (10.55, 12.0, 4.2, 0.55)]

    # ---- camera
    cd = bpy.data.cameras.new("cam")
    cd.lens = 38
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 3.2
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam

    # camera waypoints: (time, position, look-at)
    WAY = [
        (0.0,  (0.0, -15.2, 4.1),  (0.0, 0.0, 0.15)),
        (2.2,  (0.0, -12.6, 3.0),  (0.0, 0.0, 0.15)),
        (4.4,  (1.1, -7.4, 2.15),  (0.0, 0.0, 0.20)),
        (6.6,  (2.1, -9.6, 4.35),  (0.0, 0.4, 0.10)),
        (8.4,  (1.3, -1.2, 2.30),  (0.2, 6.5, 0.55)),
        (9.6,  (0.7, 4.7, 2.10),   (0.9, 12.4, 1.35)),
        (10.8, (1.0, 3.9, 2.35),   (1.0, 12.4, 1.30)),
        (12.0, (2.2, 0.4, 3.90),   (0.6, 12.4, 1.20)),
    ]

    def cam_state(t):
        if t <= WAY[0][0]:
            return WAY[0][1], WAY[0][2]
        if t >= WAY[-1][0]:
            return WAY[-1][1], WAY[-1][2]
        for i in range(len(WAY) - 1):
            t0, p0, l0 = WAY[i]
            t1, p1, l1 = WAY[i + 1]
            if t0 <= t <= t1:
                k = ease((t - t0) / (t1 - t0))
                return lerp3(p0, p1, k), lerp3(l0, l1, k)
        return WAY[-1][1], WAY[-1][2]

    # ---- bake camera + billboards
    n = int(DUR * FPS)
    for f in range(n + 1):
        t = f / FPS
        pos, look = cam_state(t)
        cam.location = pos
        cam.keyframe_insert("location", frame=f)
        dx, dy, dz = look[0] - pos[0], look[1] - pos[1], look[2] - pos[2]
        ry = math.atan2(-dx, dy)
        rx = math.atan2(math.hypot(dx, dy), -dz)
        cam.rotation_euler = (rx, 0, ry)
        cam.keyframe_insert("rotation_euler", frame=f)
        cd.dof.focus_distance = max(2.5, math.hypot(dx, dy, dz) * 0.92)
        cd.dof.keyframe_insert("focus_distance", frame=f)
        fwd = (dx, dy, dz)
        flen = math.hypot(*fwd) or 1.0
        fwd = (fwd[0] / flen, fwd[1] / flen, fwd[2] / flen)
        for (ob, _), (a, b, dist, up) in zip(texts, TXT_CUES):
            live = (a - 0.12) <= t <= (b + 0.10)
            ob.hide_render = not live
            ob.keyframe_insert("hide_render", frame=f)
            ob.location = (pos[0] + fwd[0] * dist,
                           pos[1] + fwd[1] * dist,
                           pos[2] + fwd[2] * dist + up)
            ob.keyframe_insert("location", frame=f)
            ob.rotation_euler = (rx, 0, ry)
            ob.keyframe_insert("rotation_euler", frame=f)

    # ---- cascade (sparse keys = cheap)
    f_hub = int(T_HUB * FPS)
    key_strength(hub_m, [(0, 9.0), (f_hub - 3, 9.0), (f_hub + 10, 0.35)])
    for i, m in enumerate(ring_mats):
        t = T_HUB + RING_LAG * (i + 1)
        f0 = int(t * FPS)
        base = 5.0 - i * 1.1
        key_strength(m, [(0, base), (f0 - 3, base), (f0 + 12, 0.10)])
    for i, m in enumerate(link_mats):
        t = T_HUB + RING_LAG * (i + 1)
        f0 = int(t * FPS)
        base = [2.4, 1.7, 1.1][i]
        key_strength(m, [(0, base), (f0 - 3, base), (f0 + 14, 0.02)])

    # resist: the badge stays green until the cascade arrives, then goes red
    f_door = int(T_DOOR * FPS)
    bs = emis(panel_m)
    bs.default_value = 7.0
    bs.keyframe_insert("default_value", frame=0)
    bs.default_value = 7.0
    bs.keyframe_insert("default_value", frame=f_door - 6)
    bs.default_value = 0.4
    bs.keyframe_insert("default_value", frame=f_door + 2)
    # blink twice, then hold red
    for k, v in [(f_door + 5, 9.0), (f_door + 9, 0.6), (f_door + 13, 11.0), (f_door + 17, 5.5)]:
        bs.default_value = v
        bs.keyframe_insert("default_value", frame=k)
    col = panel_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    col.default_value = (0.20, 0.95, 0.45, 1)
    col.keyframe_insert("default_value", frame=f_door - 1)
    col.default_value = (0.95, 0.16, 0.12, 1)
    col.keyframe_insert("default_value", frame=f_door + 3)
    pl = panel_light.data
    pl.energy = 12
    pl.keyframe_insert("energy", frame=f_door - 1)
    pl.energy = 26
    pl.keyframe_insert("energy", frame=f_door + 4)

    # ---- text cues (one layer at a time)
    cues = [(0.75, 2.55), (2.95, 4.60), (5.05, 7.55), (8.30, 10.10), (10.55, 12.0)]
    for (ob, m), (a, b) in zip(texts, cues):
        fa, fb = int(a * FPS), int(b * FPS)
        key_strength(m, [(0, 0.0), (fa - 6, 0.0), (fa + 8, 2.6),
                         (fb - 8, 2.6), (fb + 4, 0.0)])

    # ---- compositor: bloom + vignette-ish dispersion
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "FOG_GLOW"
    gl.quality = "HIGH"
    gl.threshold = 0.80
    gl.size = 8
    gl.mix = -0.30
    ld = nt.nodes.new("CompositorNodeLensdist")
    ld.inputs["Distortion"].default_value = -0.006
    ld.inputs["Dispersion"].default_value = 0.010
    cp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], ld.inputs["Image"])
    nt.links.new(ld.outputs["Image"], cp.inputs["Image"])

    sc.frame_start = 0
    sc.frame_end = n
    OUT.mkdir(parents=True, exist_ok=True)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 40
    return sc, cam


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--frames", type=int, default=None)
    ap.add_argument("--samples", type=int, default=4)
    ap.add_argument("--res", type=float, default=1.0)
    a = ap.parse_args()

    sc, cam = build(a.samples, a.res)
    if a.still is not None:
        sc.frame_set(int(a.still * FPS))
        sc.render.filepath = str(OUT / f"still_{a.still:.1f}.png")
        bpy.ops.render.render(write_still=True)
        print("STILL", sc.render.filepath, flush=True)
        return

    n = a.frames if a.frames else int(DUR * FPS)
    for f in range(n):
        sc.frame_set(f)
        sc.render.filepath = str(OUT / f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    print("DONE", n, flush=True)


if __name__ == "__main__":
    main()
