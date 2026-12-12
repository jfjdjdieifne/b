#!/usr/bin/env python3
"""
lockout.py — 12s 3D explainer in a real, modelled, coloured place.

WHY THIS VERSION EXISTS
  The previous cut explained the idea with dots, rectangles and an arrow-shaped
  door. That is a diagram, not a film. Here the same true story is told inside a
  built environment: a server aisle with real racks, cabling, ceiling trays,
  status LEDs, and at the end an actual door — leaf, recessed panels, lever
  handle, hinges, kick plate, threshold, badge reader and exit sign.

STORY (documented public record; no invented numbers)
  4 October 2021. The company withdrew its own routes from the internet.
  Services vanished, and because internal systems rode the same network, staff
  reportedly could not use badge readers to get into buildings and fix it.

VISUAL ARGUMENT
  Living aisle (colour, blinking LEDs)  ->  one withdrawal  ->
  the rack lights die in a wave that chases the camera  ->
  the camera reaches a real door whose reader turns red  ->
  pull back: one red light left in the dark.

Run:
  LD_LIBRARY_PATH=/home/user/build/blender_libs python lockout.py --still 2.0
  LD_LIBRARY_PATH=/home/user/build/blender_libs python lockout.py --frames 288
"""
from __future__ import annotations

import argparse
import math
import os
import random
from pathlib import Path

import bpy
from PIL import Image, ImageDraw

OUT = Path(os.environ.get("LK_OUT", "/home/user/build/lockout"))
TEX = Path("/home/user/build/lockout_tex")
FONT = "/tmp/g/youtube_documentary/assets_global/fonts/DejaVuSans-Bold.ttf"
W, H, FPS, DUR = 1280, 720, 24, 12.0

AISLE_HALF = 1.55
RACK_W, RACK_D, RACK_H = 0.78, 1.05, 2.08
N_RACKS = 10
Y0 = 0.6
DOOR_Y = 17.0
DOOR_X = 0.0

T_KILL = 2.9          # first rack dies
KILL_SPREAD = 4.2     # last rack dies at T_KILL + KILL_SPREAD
T_DOOR = 8.7          # badge flips red

TEAL = (0.18, 0.78, 0.82)
AMBER = (0.98, 0.62, 0.20)
RED = (0.92, 0.14, 0.12)
COOL = (0.72, 0.86, 1.0)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def lerp(a, b, k):
    return a + (b - a) * k


def lerp3(a, b, k):
    return tuple(lerp(a[i], b[i], k) for i in range(3))


# ------------------------------------------------------------------ textures

def rack_front_texture(path: Path, seed: int) -> Path:
    """A rack face: brushed steel door, vent slats, unit gaps, dense status LEDs."""
    px_w, px_h = 256, 768
    img = Image.new("RGB", (px_w, px_h), (14, 18, 23))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    # door plates per rack unit
    for u in range(14):
        top = 18 + u * 52
        shade = 26 + rnd.randint(0, 10)
        d.rectangle([10, top, px_w - 10, top + 46], fill=(shade, shade + 3, shade + 7))
        d.rectangle([10, top, px_w - 10, top + 2], fill=(48, 54, 62))
        # perforated vent band
        for vx in range(26, px_w - 24, 7):
            d.point((vx, top + 34), fill=(6, 8, 10))
            d.point((vx, top + 37), fill=(6, 8, 10))
        # status LEDs
        for i in range(3):
            lx = 24 + i * 16
            c = rnd.choice([(60, 235, 210), (40, 200, 255), (255, 160, 40),
                            (255, 70, 60), (90, 255, 140)])
            if rnd.random() < 0.22:
                c = (26, 30, 34)
            d.rectangle([lx, top + 10, lx + 6, top + 16], fill=c)
        # a couple of wide indicator bars
        if rnd.random() < 0.5:
            d.rectangle([150, top + 9, 226, top + 13], fill=(30, 120, 150))
    # side rails
    d.rectangle([0, 0, 9, px_h], fill=(20, 24, 29))
    d.rectangle([px_w - 9, 0, px_w, px_h], fill=(20, 24, 29))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    return path


def floor_texture(path: Path) -> Path:
    """Polished industrial floor: cool grey, faint mottling + panel joints."""
    px = 1024
    img = Image.new("RGB", (px, px), (34, 38, 43))
    d = ImageDraw.Draw(img)
    rnd = random.Random(4)
    for _ in range(2600):
        x, y = rnd.randrange(px), rnd.randrange(px)
        v = rnd.randint(-9, 9)
        d.point((x, y), fill=(34 + v, 38 + v, 43 + v))
    for i in range(0, px, 256):
        d.line([(i, 0), (i, px)], fill=(24, 27, 31), width=3)
        d.line([(0, i), (px, i)], fill=(24, 27, 31), width=3)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    return path


def wall_texture(path: Path) -> Path:
    px_w, px_h = 512, 512
    img = Image.new("RGB", (px_w, px_h), (52, 50, 48))
    d = ImageDraw.Draw(img)
    rnd = random.Random(9)
    for _ in range(5000):
        x, y = rnd.randrange(px_w), rnd.randrange(px_h)
        v = rnd.randint(-10, 10)
        d.point((x, y), fill=(52 + v, 50 + v, 48 + v))
    for y in range(0, px_h, 128):
        d.line([(0, y), (px_w, y)], fill=(40, 38, 37), width=2)
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)
    return path


# ------------------------------------------------------------------ materials

def mat(name, base, rough=0.5, metal=0.0, emit=None, emit_str=0.0):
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


def mat_tex(name, image_path, rough=0.55, metal=0.3, emit_boost=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    img = bpy.data.images.load(str(image_path))
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = emit_boost
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def emis(m):
    return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


def key_strength(m, pairs):
    for f, v in pairs:
        emis(m).default_value = v
        emis(m).keyframe_insert("default_value", frame=f)


def panel(x, y, w, h, material, facing=-1.0, name="panel"):
    """Vertical aisle-facing quad with upright UVs (v = height, u = width)."""
    me = bpy.data.meshes.new(name)
    y0, y1 = y - w / 2, y + w / 2
    verts = [(x, y0, 0.0), (x, y1, 0.0), (x, y1, h), (x, y0, h)]
    if facing > 0:
        verts = list(reversed(verts))
    me.from_pydata(verts, [], [(0, 1, 2, 3)])
    me.update()
    me.materials.append(material)
    uv = me.uv_layers.new(name="UVMap")
    coords = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for li, loop in enumerate(me.loops):
        uv.data[li].uv = coords[loop.vertex_index % 4]
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def bevel(o, w=0.012, seg=2):
    md = o.modifiers.new("bev", "BEVEL")
    md.width = w
    md.segments = seg
    md.limit_method = "ANGLE"
    md.angle_limit = math.radians(45)
    return o


def box(loc, scale, material=None, name="b", bev=0.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = scale
    o.name = name
    if material:
        o.data.materials.append(material)
    if bev:
        bevel(o, bev, 2)
    return o


def cyl(loc, r, depth, material, rot=(0, 0, 0), verts=24, name="c"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc)
    o = bpy.context.object
    o.rotation_euler = rot
    o.name = name
    o.data.materials.append(material)
    return o


# ------------------------------------------------------------------ build

def build(samples=4, res=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    TEX.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.max_bounces = 2
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.samples = samples
    sc.render.resolution_x = W
    sc.render.resolution_y = H
    sc.render.resolution_percentage = int(res * 100)
    sc.render.fps = FPS
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"

    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.016, 0.024, 1)

    # ---------------- floor with real texture
    floor_tex = floor_texture(TEX / "floor.png")
    fl = bpy.data.materials.new("floor")
    fl.use_nodes = True
    nt = fl.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(floor_tex))
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Metallic"].default_value = 0.35
    bpy.ops.mesh.primitive_plane_add(size=90, location=(0, DOOR_Y * 0.5, 0))
    bpy.context.object.data.materials.append(fl)

    # ---------------- warm + cool key lighting (the colour of the place)
    bpy.ops.object.light_add(type="AREA", location=(-3.2, 6.0, 2.9))
    a1 = bpy.context.object
    a1.data.energy = 420
    a1.data.size = 5.0
    a1.data.color = (0.42, 0.78, 1.0)      # cold server blue

    bpy.ops.object.light_add(type="AREA", location=(3.2, 10.5, 2.9))
    a2 = bpy.context.object
    a2.data.energy = 360
    a2.data.size = 4.0
    a2.data.color = (1.0, 0.52, 0.22)      # warm hazard amber

    bpy.ops.object.light_add(type="AREA", location=(0.0, 15.4, 2.2))
    a3 = bpy.context.object
    a3.data.energy = 220
    a3.data.size = 2.4
    a3.data.color = (1.0, 0.86, 0.62)

    # ceiling strip lights (visible fixtures)
    strip = mat("strip", (0.9, 0.95, 1.0), rough=0.3, emit=(0.72, 0.90, 1.0), emit_str=7.0)
    for yy in (3.0, 7.0, 11.0, 15.0):
        box((0.0, yy, 2.72), (0.34, 1.5, 0.05), strip, f"strip{yy}", bev=0.01)

    # ---------------- server racks
    body = mat("rackbody", (0.055, 0.062, 0.072), rough=0.42, metal=0.72)
    rail = mat("rackrail", (0.10, 0.11, 0.13), rough=0.3, metal=0.9)
    cbl_m = mat("cable", (0.03, 0.035, 0.045), rough=0.6)
    rack_mats = []
    for si, sx in enumerate((-1, 1)):
        for i in range(N_RACKS):
            y = Y0 + i * (RACK_W + 0.02)
            x = sx * (AISLE_HALF + RACK_D * 0.5)
            box((x, y, RACK_H * 0.5), (RACK_D, RACK_W, RACK_H), body, f"rk{si}_{i}", bev=0.018)
            # steel side rails
            box((x - sx * (RACK_D * 0.5 + 0.006), y, RACK_H * 0.5),
                (0.02, 0.03, RACK_H), rail, f"rl{si}_{i}", bev=0.005)
            # textured front, facing the aisle
            tex_path = rack_front_texture(TEX / f"front_{si}_{i}.png", 100 + si * 50 + i)
            fm = mat_tex(f"rf{si}_{i}", tex_path, rough=0.55, metal=0.55, emit_boost=2.1)
            rack_mats.append((fm, y))
            panel(x - sx * (RACK_D * 0.5 + 0.008), y, RACK_W - 0.03, RACK_H - 0.04,
                  fm, facing=-sx, name=f"fp{si}_{i}")

    rack_mats.sort(key=lambda p: p[1])

    # patch cables hanging between rack tops — the "alive" detail
    for si, sx in enumerate((-1, 1)):
        for i in range(N_RACKS - 1):
            y = Y0 + i * (RACK_W + 0.02) + RACK_W * 0.5
            x = sx * (AISLE_HALF + RACK_D * 0.35)
            for k in range(3):
                z0 = RACK_H - 0.06 - k * 0.05
                cu = bpy.data.curves.new(f"cb{si}{i}{k}", "CURVE")
                cu.dimensions = "3D"
                cu.bevel_depth = 0.011
                sp = cu.splines.new("BEZIER")
                sp.bezier_points.add(2)
                pts = [(x, y - 0.22, z0), (x, y + 0.02, z0 - 0.16), (x, y + 0.26, z0)]
                for bp, p in zip(sp.bezier_points, pts):
                    bp.co = p
                    bp.handle_left_type = bp.handle_right_type = "AUTO"
                ob = bpy.data.objects.new(f"cbo{si}{i}{k}", cu)
                bpy.context.collection.objects.link(ob)
                ob.data.materials.append(cbl_m)

    # cable trays overhead
    tray = mat("tray", (0.09, 0.10, 0.12), rough=0.45, metal=0.8)
    for sx in (-1, 1):
        box((sx * 0.95, DOOR_Y * 0.45, 2.42), (0.26, 12.0, 0.05), tray, f"tray{sx}", bev=0.008)

    # ---------------- the DOOR (the thing that has to be real)
    wall_tex = wall_texture(TEX / "wall.png")
    wm = mat_tex("wall", wall_tex, rough=0.72, metal=0.05, emit_boost=0.0)
    steel = mat("steel", (0.35, 0.37, 0.40), rough=0.28, metal=1.0)
    brass = mat("brass", (0.72, 0.55, 0.26), rough=0.22, metal=1.0)
    paint = mat("doorpaint", (0.12, 0.21, 0.25), rough=0.42, metal=0.45)
    dark = mat("dark", (0.02, 0.025, 0.03), rough=0.6)

    OW, OH = 1.02, 2.12          # opening
    # wall segments around the opening
    box((-3.1, DOOR_Y + 0.09, 1.6), (5.2, 0.18, 3.2), wm, "wallL", bev=0.0)
    box((3.1, DOOR_Y + 0.09, 1.6), (5.2, 0.18, 3.2), wm, "wallR", bev=0.0)
    box((DOOR_X, DOOR_Y + 0.09, 2.62), (OW, 0.18, 0.96), wm, "wallTop", bev=0.0)
    # baseboard
    box((-3.1, DOOR_Y - 0.02, 0.06), (5.2, 0.05, 0.12), mat("bb", (0.07, 0.07, 0.08), 0.5), "bbL", bev=0.005)
    box((3.1, DOOR_Y - 0.02, 0.06), (5.2, 0.05, 0.12), mat("bb2", (0.07, 0.07, 0.08), 0.5), "bbR", bev=0.005)

    # frame: two jambs + head, slightly proud of the wall
    box((DOOR_X - OW / 2 - 0.035, DOOR_Y - 0.02, OH / 2), (0.07, 0.16, OH), steel, "jambL", bev=0.006)
    box((DOOR_X + OW / 2 + 0.035, DOOR_Y - 0.02, OH / 2), (0.07, 0.16, OH), steel, "jambR", bev=0.006)
    box((DOOR_X, DOOR_Y - 0.02, OH + 0.035), (OW + 0.14, 0.16, 0.07), steel, "head", bev=0.006)
    # threshold
    box((DOOR_X, DOOR_Y - 0.02, 0.012), (OW + 0.14, 0.20, 0.024), steel, "thresh", bev=0.004)

    # leaf
    leaf = box((DOOR_X, DOOR_Y + 0.03, OH / 2), (OW - 0.02, 0.055, OH - 0.03), paint, "leaf", bev=0.008)
    # recessed panels (raised frames on the face)
    for pz, ph in ((1.62, 0.72), (0.62, 0.86)):
        box((DOOR_X, DOOR_Y - 0.012, pz), (OW - 0.20, 0.020, ph), paint, f"panel{pz}", bev=0.006)
        box((DOOR_X, DOOR_Y - 0.010, pz), (OW - 0.30, 0.014, ph - 0.10), mat("panelin", (0.13, 0.22, 0.26), 0.45, 0.4), f"pi{pz}", bev=0.005)
    # kick plate
    box((DOOR_X, DOOR_Y - 0.010, 0.20), (OW - 0.22, 0.012, 0.30), steel, "kick", bev=0.004)

    # hinges: three real barrels on the left jamb
    for hz in (0.42, 1.10, 1.80):
        cyl((DOOR_X - OW / 2 + 0.012, DOOR_Y - 0.03, hz), 0.021, 0.14, brass,
            rot=(0, math.radians(90), 0), name=f"hinge{hz}")

    # handle: backplate + rose + lever + spindle (not a box)
    box((DOOR_X + OW / 2 - 0.16, DOOR_Y - 0.055, 1.02), (0.055, 0.016, 0.30), steel, "plate", bev=0.004)
    cyl((DOOR_X + OW / 2 - 0.16, DOOR_Y - 0.085, 1.02), 0.045, 0.045, brass,
        rot=(math.radians(90), 0, 0), name="rose")
    box((DOOR_X + OW / 2 - 0.30, DOOR_Y - 0.115, 1.02), (0.26, 0.032, 0.036), brass, "lever", bev=0.014)
    box((DOOR_X + OW / 2 - 0.435, DOOR_Y - 0.115, 1.02), (0.055, 0.030, 0.050), brass, "lend", bev=0.012)
    cyl((DOOR_X + OW / 2 - 0.16, DOOR_Y - 0.068, 1.02), 0.016, 0.075, steel,
        rot=(math.radians(90), 0, 0), name="spindle")

    # badge reader on the right, with housing + face + status lamp
    bx, bz = DOOR_X + OW / 2 + 0.30, 1.15
    box((bx, DOOR_Y - 0.10, bz), (0.11, 0.055, 0.17), mat("rdbody", (0.05, 0.055, 0.06), 0.35, 0.7), "rdbody", bev=0.006)
    face = mat("rdf", (0.02, 0.02, 0.02), 0.2, emit=(0.22, 0.95, 0.45), emit_str=3.2)
    box((bx, DOOR_Y - 0.132, bz), (0.075, 0.008, 0.10), face, "rdf", bev=0.002)
    lamp = mat("lamp", (0.02, 0.02, 0.02), 0.3, emit=(0.25, 0.98, 0.50), emit_str=9.0)
    cyl((bx, DOOR_Y - 0.135, bz + 0.055), 0.012, 0.012, lamp, rot=(math.radians(90), 0, 0), name="lamp")
    bpy.ops.object.light_add(type="POINT", location=(bx, DOOR_Y - 0.30, bz))
    rlight = bpy.context.object
    rlight.data.energy = 9
    rlight.data.color = (0.30, 1.0, 0.52)
    rlight.data.shadow_soft_size = 0.06

    # exit sign above the door
    exitm = mat("exit", (0.05, 0.05, 0.05), 0.4, emit=(0.20, 1.0, 0.42), emit_str=3.6)
    box((DOOR_X, DOOR_Y - 0.06, OH + 0.34), (0.62, 0.05, 0.20), exitm, "exit", bev=0.008)

    # ---------------- typography (in front of the lens)
    texts = []
    for body, size in [("4 OCTOBER 2021", 0.30),
                       ("ONE ROUTE WAS WITHDRAWN", 0.20),
                       ("THEY WATCHED IT DIE", 0.20),
                       ("EVEN THE DOORS", 0.155),
                       ("ABOUT SIX HOURS", 0.30)]:
        cu = bpy.data.curves.new("t" + body[:6], "FONT")
        cu.body = body
        cu.size = size
        cu.align_x = "CENTER"
        cu.align_y = "CENTER"
        cu.extrude = 0.003
        try:
            cu.font = bpy.data.fonts.load(FONT)
        except Exception:
            pass
        ob = bpy.data.objects.new("txt_" + body[:6], cu)
        bpy.context.collection.objects.link(ob)
        m = mat("tm" + body[:6], (0.02, 0.02, 0.02), 0.5, emit=(0.95, 0.97, 1.0), emit_str=0.0)
        ob.data.materials.append(m)
        texts.append((ob, m))
    TXT_CUES = [(0.65, 2.45, 2.35, 0.34), (2.85, 4.90, 2.30, 0.30),
                (5.20, 7.40, 2.25, 0.30), (8.25, 10.00, 2.70, 0.80),
                (10.45, 12.0, 2.80, 0.30)]

    # ---------------- camera path down the aisle
    cd = bpy.data.cameras.new("cam")
    cd.lens = 26
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 2.4
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam

    WAY = [
        (0.0,  (0.10, -4.6, 1.62), (0.0, 5.0, 1.18)),
        (3.0,  (0.05, 0.4, 1.58),  (0.0, 8.5, 1.15)),
        (6.2,  (0.0, 5.6, 1.55),   (0.0, 13.0, 1.20)),
        (8.2,  (0.05, 10.6, 1.52), (0.0, DOOR_Y, 1.25)),
        (9.6,  (0.10, 12.2, 1.52), (0.0, DOOR_Y, 1.20)),
        (10.9, (0.25, 11.3, 1.72), (0.0, DOOR_Y, 1.16)),
        (12.0, (0.60, 8.4, 2.05),  (0.0, DOOR_Y, 1.10)),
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
        cd.dof.focus_distance = max(2.0, math.hypot(dx, dy, dz) * 0.85)
        cd.dof.keyframe_insert("focus_distance", frame=f)
        for (ob, _), (a, b, dist, up) in zip(texts, TXT_CUES):
            live = (a - 0.12) <= t <= (b + 0.10)
            ob.hide_render = not live
            ob.keyframe_insert("hide_render", frame=f)
            fl_ = math.hypot(dx, dy, dz) or 1.0
            fx, fy, fz = dx / fl_, dy / fl_, dz / fl_
            ob.location = (pos[0] + fx * dist, pos[1] + fy * dist, pos[2] + fz * dist + up)
            ob.keyframe_insert("location", frame=f)
            ob.rotation_euler = (rx, 0, ry)
            ob.keyframe_insert("rotation_euler", frame=f)

    # ---------------- cascade: rack faces die front-to-back, chasing the camera
    y_min = rack_mats[0][1]
    y_max = rack_mats[-1][1]
    for fm, y in rack_mats:
        k = (y - y_min) / max(1e-6, (y_max - y_min))
        t_kill = T_KILL + k * KILL_SPREAD
        f0 = int(t_kill * FPS)
        # alive: flicker once, then hard drop, then a dim ember
        key_strength(fm, [(0, 2.1), (f0 - 10, 2.1), (f0 - 5, 0.8),
                          (f0, 0.10), (f0 + 6, 0.035)])
    # ceiling strips step down with the same wave
    for i, s in enumerate([ob for ob in bpy.data.objects if ob.name.startswith("strip")]):
        pass
    # (strip fixtures share one material; dim them globally as the wave passes the middle)
    f_mid = int((T_KILL + KILL_SPREAD * 0.55) * FPS)
    key_strength(strip, [(0, 7.0), (f_mid, 7.0), (f_mid + 30, 1.2)])

    # ---------------- the badge refuses
    f_door = int(T_DOOR * FPS)
    bs = emis(face)
    bs.default_value = 3.2
    bs.keyframe_insert("default_value", frame=f_door - 5)
    bs.default_value = 0.25
    bs.keyframe_insert("default_value", frame=f_door + 1)
    for k, v in [(f_door + 4, 5.0), (f_door + 8, 0.5), (f_door + 12, 6.5), (f_door + 16, 3.0)]:
        bs.default_value = v
        bs.keyframe_insert("default_value", frame=k)
    col = face.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    col.default_value = (0.22, 0.95, 0.45, 1)
    col.keyframe_insert("default_value", frame=f_door)
    col.default_value = (0.95, 0.12, 0.10, 1)
    col.keyframe_insert("default_value", frame=f_door + 3)
    ls = emis(lamp)
    ls.default_value = 9.0
    ls.keyframe_insert("default_value", frame=f_door)
    ls.default_value = 14.0
    ls.keyframe_insert("default_value", frame=f_door + 4)
    lc = lamp.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    lc.default_value = (0.25, 0.98, 0.50, 1)
    lc.keyframe_insert("default_value", frame=f_door)
    lc.default_value = (1.0, 0.12, 0.08, 1)
    lc.keyframe_insert("default_value", frame=f_door + 3)
    rl = rlight.data
    rl.energy = 9
    rl.keyframe_insert("energy", frame=f_door)
    rl.energy = 22
    rl.keyframe_insert("energy", frame=f_door + 5)
    rl.color = (0.30, 1.0, 0.52)
    rl.keyframe_insert("color", frame=f_door)
    rl.color = (1.0, 0.16, 0.12)
    rl.keyframe_insert("color", frame=f_door + 3)

    # ---------------- text cues
    cues = TXT_CUES
    for (ob, m), (a, b, _d, _u) in zip(texts, cues):
        fa, fb = int(a * FPS), int(b * FPS)
        key_strength(m, [(0, 0.0), (fa - 6, 0.0), (fa + 8, 2.8),
                         (fb - 8, 2.8), (fb + 4, 0.0)])

    # ---------------- compositor
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rn = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "FOG_GLOW"
    gl.quality = "HIGH"
    gl.threshold = 0.75
    gl.size = 7
    gl.mix = -0.40
    ld = nt.nodes.new("CompositorNodeLensdist")
    ld.inputs["Distortion"].default_value = -0.010
    ld.inputs["Dispersion"].default_value = 0.014
    cp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rn.outputs["Image"], gl.inputs["Image"])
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
