#!/usr/bin/env python3
"""
heist.py — 24s film: vault / corridor / alley / street / car / skyline.

WHY THIS FILE EXISTS
  lockout.py proved the pipeline builds a real, lit, coloured room. This one adds
  a jointed human figure with an authored run cycle, a round vault door, a
  rain-slick alley, a city street with a car, and a skyline that dies in a wave.

FACE NOTE
  The close-up is a masked face: knit fabric, goggles, rim light. That is what
  reads as real at this render budget; an uncovered face reads as a doll.

Run:
  LD_LIBRARY_PATH=/home/user/build/blender_libs python heist.py --still 2.0
  LD_LIBRARY_PATH=/home/user/build/blender_libs python heist.py --frames 576
"""
from __future__ import annotations

import argparse
import math
import os
import random
from pathlib import Path

import bpy
from PIL import Image, ImageDraw, ImageFont

OUT = Path(os.environ.get("HS_OUT", "/home/user/build/heist"))
TEX = Path("/home/user/build/heist_tex")
FONT = "/tmp/g/youtube_documentary/assets_global/fonts/DejaVuSans-Bold.ttf"

W, H, FPS, DUR = 1280, 720, 24, 24.0
TAU = math.tau

CAR_SET = (60.0, 0.0, 0.0)
SKY_SET = (150.0, 0.0, 0.0)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def lerp(a, b, k):
    return a + (b - a) * k


# ============================================================ textures

def _save(img, name):
    TEX.mkdir(parents=True, exist_ok=True)
    p = TEX / name
    img.save(p)
    return p


def tex_concrete(name, base=(64, 62, 60), seed=2, panels=True):
    size = 1024
    img = Image.new("RGB", (size, size), base)
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for _ in range(size * 10):
        x, y = rnd.randrange(size), rnd.randrange(size)
        v = rnd.randint(-14, 14)
        d.point((x, y), fill=tuple(max(0, min(255, c + v)) for c in base))
    for _ in range(160):
        x, y = rnd.randrange(size), rnd.randrange(size)
        r = rnd.randint(6, 44)
        v = rnd.randint(-8, 8)
        d.ellipse([x - r, y - r, x + r, y + r],
                  fill=tuple(max(0, min(255, c + v)) for c in base))
    if panels:
        for i in range(1, 4):
            y = int(size * i / 4)
            d.line([(0, y), (size, y)], fill=tuple(max(0, c - 18) for c in base), width=3)
            d.line([(0, y + 3), (size, y + 3)], fill=tuple(min(255, c + 12) for c in base), width=2)
        for i in range(1, 3):
            x = int(size * i / 3)
            d.line([(x, 0), (x, size)], fill=tuple(max(0, c - 14) for c in base), width=2)
    for _ in range(26):
        x, y = rnd.randrange(size), rnd.randrange(size)
        d.ellipse([x, y, x + 5, y + 5], fill=tuple(max(0, c - 26) for c in base))
    return _save(img, name)


def tex_brick(name, seed=3):
    size = 1024
    img = Image.new("RGB", (size, size), (52, 44, 41))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    bh, bw = 64, 150
    for row in range(size // bh + 1):
        off = (bw // 2) if row % 2 else 0
        for col in range(-1, size // bw + 1):
            x0 = col * bw + off
            y0 = row * bh
            v = rnd.randint(-16, 16)
            c = (96 + v, 58 + v // 2, 48 + v // 3)
            if rnd.random() < 0.12:
                c = (70 + v, 52 + v // 2, 46 + v // 3)
            d.rectangle([x0 + 2, y0 + 2, x0 + bw - 4, y0 + bh - 4], fill=c)
            for _ in range(26):
                px = rnd.randint(x0 + 4, x0 + bw - 6)
                py = rnd.randint(y0 + 4, y0 + bh - 6)
                vv = rnd.randint(-18, 18)
                d.point((px, py), fill=tuple(max(0, min(255, ch + vv)) for ch in c))
    return _save(img, name)


def tex_asphalt(name, seed=4):
    size = 1024
    base = (26, 27, 29)
    img = Image.new("RGB", (size, size), base)
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for _ in range(size * 14):
        x, y = rnd.randrange(size), rnd.randrange(size)
        v = rnd.randint(-8, 16)
        d.point((x, y), fill=tuple(max(0, min(255, c + v)) for c in base))
    for _ in range(90):
        x, y = rnd.randrange(size), rnd.randrange(size)
        r = rnd.randint(10, 60)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(32, 33, 35))
    return _save(img, name)


def tex_cash(name, seed=5):
    size = 512
    img = Image.new("RGB", (size, size), (150, 158, 138))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for i in range(0, size, 12):
        d.line([(0, i), (size, i)], fill=(120, 128, 110), width=2)
    for _ in range(1200):
        x, y = rnd.randrange(size), rnd.randrange(size)
        d.point((x, y), fill=(rnd.randint(110, 180), rnd.randint(130, 180), rnd.randint(110, 150)))
    d.rectangle([0, 190, size, 250], fill=(196, 190, 168))
    d.rectangle([0, 196, size, 214], fill=(80, 92, 84))
    return _save(img, name)


def tex_knit(name, seed=6):
    size = 512
    img = Image.new("RGB", (size, size), (46, 46, 50))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for y in range(0, size, 8):
        for x in range(0, size, 8):
            v = rnd.randint(-10, 16)
            d.rectangle([x, y, x + 6, y + 6], fill=(46 + v, 46 + v, 50 + v))
            d.point((x + 3, y + 2), fill=(66, 66, 72))
    return _save(img, name)


def tex_windows(name, seed=7, cols=10, rows=16, lit=0.55,
                wall=(30, 31, 36), warm=(255, 196, 120), cool=(140, 190, 255)):
    w, h = 512, 1024
    img = Image.new("RGB", (w, h), wall)
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    cw, ch = w // cols, h // rows
    for r in range(rows):
        for c in range(cols):
            x0, y0 = c * cw + int(cw * 0.18), r * ch + int(ch * 0.20)
            x1, y1 = c * cw + int(cw * 0.82), r * ch + int(ch * 0.78)
            if rnd.random() < lit:
                base = rnd.choice([warm, warm, cool, (255, 230, 180)])
                k = rnd.uniform(0.45, 1.0)
                col = tuple(int(v * k) for v in base)
                if rnd.random() < 0.22:
                    d.rectangle([x0, y0, x1, y1], fill=tuple(int(v * 0.7) for v in col))
                    d.rectangle([x0, y0, x1, (y0 + y1) // 2], fill=col)
                else:
                    d.rectangle([x0, y0, x1, y1], fill=col)
            else:
                d.rectangle([x0, y0, x1, y1], fill=(10, 12, 16))
            d.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], outline=(16, 16, 20), width=2)
    return _save(img, name)


def tex_sign(name, text, fg=(255, 60, 120), bg=(6, 6, 10), vertical=True, size=(256, 1024)):
    img = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 110)
    if vertical:
        y = 40
        for ch in text:
            bbox = d.textbbox((0, 0), ch, font=f)
            tw = bbox[2] - bbox[0]
            d.text(((size[0] - tw) / 2 - bbox[0], y), ch, font=f, fill=fg)
            y += 120
    else:
        bbox = d.textbbox((0, 0), text, font=f)
        d.text(((size[0] - (bbox[2] - bbox[0])) / 2 - bbox[0],
                (size[1] - (bbox[3] - bbox[1])) / 2 - bbox[1]), text, font=f, fill=fg)
    return _save(img, name)


def tex_bokeh(name, seed=11):
    w, h = 1024, 512
    img = Image.new("RGB", (w, h), (4, 6, 12))
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for _ in range(260):
        x, y = rnd.randrange(w), rnd.randrange(h)
        r = rnd.randint(6, 26)
        c = rnd.choice([(255, 190, 120), (150, 200, 255), (255, 90, 140), (255, 240, 200)])
        k = rnd.uniform(0.25, 1.0)
        d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(v * k) for v in c))
    return _save(img, name)


# ============================================================ materials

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


def mat_img(name, path, rough=0.6, metal=0.0, emit_str=0.0, bump=0.0, scale=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    tex.projection = "BOX"
    tex.projection_blend = 0.4
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit_str > 0:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit_str
    if bump > 0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.015
        nt.links.new(tex.outputs["Color"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if scale != 1.0:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    return m


def mat_noise(name, base, scale=40.0, rough=0.7, bump=0.35, detail=6.0, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*base, 1)
    return m


def emis(m):
    return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


def key_strength(m, pairs):
    for f, v in pairs:
        emis(m).default_value = v
        emis(m).keyframe_insert("default_value", frame=f)


def make_materials():
    M = {}
    M["concrete"] = mat_img("concrete", tex_concrete("concrete.png", (66, 64, 61)), rough=0.85, bump=0.5)
    M["concrete_dark"] = mat_img("concrete_dark", tex_concrete("concrete_dark.png", (44, 43, 43), seed=8),
                                 rough=0.88, bump=0.6)
    M["vault_floor"] = mat_img("vault_floor", tex_concrete("vault_floor.png", (52, 50, 48), seed=9),
                               rough=0.45, metal=0.25, bump=0.3)
    M["ceiling_dark"] = mat("ceiling_dark", (0.055, 0.055, 0.06), rough=0.9)
    M["steel"] = mat_noise("steel", (0.42, 0.44, 0.47), scale=90, rough=0.34, bump=0.25, metal=0.85)
    M["dark_steel"] = mat_noise("dark_steel", (0.13, 0.14, 0.16), scale=70, rough=0.42, bump=0.3, metal=0.8)
    M["brass"] = mat_noise("brass", (0.72, 0.52, 0.20), scale=80, rough=0.28, bump=0.2, metal=1.0)
    M["pipe"] = mat_noise("pipe", (0.30, 0.24, 0.19), scale=60, rough=0.55, bump=0.25, metal=0.7)
    M["cash"] = mat_img("cash", tex_cash("cash.png"), rough=0.8, bump=0.4)
    M["cab_inner"] = mat("cab_inner", (0.05, 0.05, 0.05), rough=0.9)
    M["breakers"] = mat_noise("breakers", (0.28, 0.28, 0.30), scale=120, rough=0.55, bump=0.2, metal=0.3)
    M["lever"] = mat("lever", (0.52, 0.06, 0.05), rough=0.40)
    M["module"] = mat_noise("module", (0.055, 0.056, 0.062), scale=90, rough=0.55, bump=0.3, metal=0.4)
    M["lamp_body"] = mat("lamp_body", (0.10, 0.10, 0.11), rough=0.4, metal=0.6)
    M["door_steel"] = mat_noise("door_steel", (0.22, 0.26, 0.30), scale=60, rough=0.4, bump=0.25, metal=0.75)
    M["door_steel2"] = mat_noise("door_steel2", (0.17, 0.20, 0.24), scale=70, rough=0.45, bump=0.25, metal=0.7)
    M["lamp_glow"] = mat("lamp_glow", (0.95, 0.92, 0.85), rough=0.3, emit=(1.0, 0.88, 0.72), emit_str=6.0)
    M["lamp_cage"] = mat("lamp_cage", (0.08, 0.08, 0.09), rough=0.5, metal=0.7)
    M["exit_sign"] = mat("exit_sign", (0.10, 0.45, 0.20), emit=(0.25, 1.0, 0.45), emit_str=4.0)
    M["brick"] = mat_img("brick", tex_brick("brick.png"), rough=0.9, bump=0.7)
    M["brick_dark"] = mat_img("brick_dark", tex_brick("brick_dark.png", seed=12), rough=0.92, bump=0.7)
    M["alley_floor"] = mat_img("alley_floor", tex_asphalt("alley.png"), rough=0.18, metal=0.45, bump=0.3)
    M["asphalt"] = mat_img("asphalt", tex_asphalt("asphalt.png", seed=13), rough=0.22, metal=0.4, bump=0.3)
    M["sidewalk"] = mat_img("sidewalk", tex_concrete("sidewalk.png", (72, 71, 68), seed=14, panels=False),
                            rough=0.35, metal=0.2, bump=0.4)
    M["neon_body"] = mat("neon_body", (0.04, 0.04, 0.05), rough=0.6, metal=0.4)
    M["neon"] = mat_img("neon", tex_sign("neon.png", "HOTEL", (255, 64, 140)),
                        rough=0.4, emit_str=5.0)
    M["dumpster"] = mat_noise("dumpster", (0.10, 0.20, 0.14), scale=50, rough=0.6, bump=0.3, metal=0.35)
    M["dumpster_dark"] = mat("dumpster_dark", (0.06, 0.12, 0.09), rough=0.65, metal=0.3)
    M["bag"] = mat_noise("bag", (0.05, 0.05, 0.055), scale=30, rough=0.35, bump=0.5)
    M["crate"] = mat_noise("crate", (0.28, 0.20, 0.12), scale=40, rough=0.8, bump=0.4)
    M["grate"] = mat_noise("grate", (0.14, 0.13, 0.12), scale=140, rough=0.6, bump=0.4, metal=0.6)
    M["puddle"] = mat("puddle", (0.02, 0.03, 0.04), rough=0.04, metal=0.9)
    M["rain"] = mat("rain", (0.55, 0.62, 0.75), rough=0.15, emit=(0.5, 0.6, 0.75), emit_str=0.35)

    # figure
    M["hoodie"] = mat_noise("hoodie", (0.055, 0.058, 0.068), scale=180, rough=0.82, bump=0.55, detail=8)
    M["pants"] = mat_noise("pants", (0.035, 0.036, 0.042), scale=160, rough=0.85, bump=0.5)
    M["boot"] = mat_noise("boot", (0.022, 0.022, 0.025), scale=120, rough=0.38, bump=0.35)
    M["glove"] = mat_noise("glove", (0.03, 0.03, 0.034), scale=200, rough=0.42, bump=0.4)
    M["skin"] = mat("skin", (0.36, 0.22, 0.16), rough=0.55)
    M["mask"] = mat_img("mask", tex_knit("knit.png"), rough=0.78, bump=1.0, scale=7.0)
    M["gframe"] = mat("gframe", (0.03, 0.03, 0.035), rough=0.35, metal=0.5)
    M["lens"] = mat("lens", (0.015, 0.02, 0.03), rough=0.05, metal=0.15)
    M["pack"] = mat_noise("pack", (0.075, 0.08, 0.055), scale=90, rough=0.85, bump=0.5)

    # street / car / city
    M["storefront"] = mat_img("storefront", tex_windows("store.png", seed=21, cols=4, rows=3, lit=0.8,
                                                        wall=(26, 24, 26)), rough=0.5, emit_str=1.6)
    M["facade"] = mat_img("facade", tex_windows("facade.png", seed=22, cols=12, rows=20, lit=0.45),
                          rough=0.7, bump=0.2)
    M["facade2"] = mat_img("facade2", tex_windows("facade2.png", seed=23, cols=9, rows=18, lit=0.6,
                                                  wall=(34, 32, 34)), rough=0.7, bump=0.2)
    M["car_body"] = mat("car_body", (0.045, 0.05, 0.06), rough=0.18, metal=0.85)
    M["car_glass"] = mat("car_glass", (0.01, 0.012, 0.02), rough=0.05, metal=0.2)
    M["tyre"] = mat_noise("tyre", (0.02, 0.02, 0.022), scale=100, rough=0.75, bump=0.4)
    M["headlight"] = mat("headlight", (1.0, 0.96, 0.85), emit=(1.0, 0.95, 0.82), emit_str=6.5)
    M["taillight"] = mat("taillight", (0.9, 0.05, 0.04), emit=(1.0, 0.06, 0.04), emit_str=5.0)
    M["plate"] = mat("plate", (0.8, 0.8, 0.78), rough=0.5)
    M["bokeh"] = mat_img("bokeh", tex_bokeh("bokeh.png"), rough=0.5, emit_str=1.4)
    M["seat"] = mat_noise("seat", (0.05, 0.05, 0.06), scale=140, rough=0.8, bump=0.5)
    M["car_int"] = mat("car_int", (0.03, 0.03, 0.035), rough=0.85)
    return M


# ============================================================ geometry

def mesh_obj(name, verts, faces, material, bevel_w=0.0, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(material)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if bevel_w > 0:
        md = ob.modifiers.new("bev", "BEVEL")
        md.width = bevel_w
        md.segments = 2
        md.limit_method = "ANGLE"
        md.angle_limit = math.radians(40)
    return ob


def box_geo(sx, sy, sz, c=(0, 0, 0)):
    x, y, z = sx / 2, sy / 2, sz / 2
    v = [(c[0] - x, c[1] - y, c[2] - z), (c[0] + x, c[1] - y, c[2] - z),
         (c[0] + x, c[1] + y, c[2] - z), (c[0] - x, c[1] + y, c[2] - z),
         (c[0] - x, c[1] - y, c[2] + z), (c[0] + x, c[1] - y, c[2] + z),
         (c[0] + x, c[1] + y, c[2] + z), (c[0] - x, c[1] + y, c[2] + z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
         (2, 3, 7, 6), (3, 0, 4, 7)]
    return v, f


def box(loc, scale, material=None, name="b", bev=0.01, smooth=False):
    v, f = box_geo(*scale)
    ob = mesh_obj(name, v, f, material, bevel_w=bev, smooth=smooth)
    ob.location = loc
    return ob


def loft(profile, seg=22, cap=True):
    """profile: [(z, rx, ry, cx, cy)] bottom -> top. Returns a smooth tube."""
    v, f = [], []
    rings = len(profile)
    for (z, rx, ry, cx, cy) in profile:
        for i in range(seg):
            a = TAU * i / seg
            v.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z))
    for r in range(rings - 1):
        b0, b1 = r * seg, (r + 1) * seg
        for i in range(seg):
            j = (i + 1) % seg
            f.append((b0 + i, b0 + j, b1 + j, b1 + i))
    if cap:
        f.append(tuple(range(seg - 1, -1, -1)))
        top = (rings - 1) * seg
        f.append(tuple(range(top, top + seg)))
    return v, f

def cyl(loc, r, depth, material, rot=(0, 0, 0), name="c", verts=24):
    """World-space cylinder centred on loc."""
    v, f = cyl_geo(r, r, depth, verts)
    v = [(x, y, z + depth / 2) for (x, y, z) in v]
    ob = mesh_obj(name, v, f, material)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def cyl_geo(r0, r1, length, seg=16):
    v, f = [], []
    for i in range(seg):
        a = TAU * i / seg
        v.append((r0 * math.cos(a), r0 * math.sin(a), 0))
    for i in range(seg):
        a = TAU * i / seg
        v.append((r1 * math.cos(a), r1 * math.sin(a), -length))
    for i in range(seg):
        j = (i + 1) % seg
        f.append((i, j, seg + j, seg + i))
    f.append(tuple(range(seg - 1, -1, -1)))
    f.append(tuple(range(seg, 2 * seg)))
    return v, f


def sphere_geo(r, seg=16, rings=10, scale=(1, 1, 1), c=(0, 0, 0)):
    v, f = [], []
    v.append((c[0], c[1], c[2] + r * scale[2]))
    for j in range(1, rings):
        phi = math.pi * j / rings
        for i in range(seg):
            th = TAU * i / seg
            v.append((c[0] + r * scale[0] * math.sin(phi) * math.cos(th),
                      c[1] + r * scale[1] * math.sin(phi) * math.sin(th),
                      c[2] + r * scale[2] * math.cos(phi)))
    v.append((c[0], c[1], c[2] - r * scale[2]))
    for i in range(seg):
        f.append((0, 1 + i, 1 + (i + 1) % seg))
    for j in range(rings - 2):
        base = 1 + j * seg
        for i in range(seg):
            a = base + i
            b = base + (i + 1) % seg
            f.append((a, a + seg, b + seg, b))
    last = 1 + (rings - 2) * seg
    for i in range(seg):
        f.append((len(v) - 1, last + (i + 1) % seg, last + i))
    return v, f


def xform(geo, rx=0.0, rz=0.0, off=(0, 0, 0), s=1.0):
    v, f = geo
    out = []
    cx, sx_ = math.cos(rx), math.sin(rx)
    cz, sz_ = math.cos(rz), math.sin(rz)
    for (x, y, z) in v:
        x, y, z = x * s, y * s, z * s
        y, z = y * cx - z * sx_, y * sx_ + z * cx
        x, y = x * cz - y * sz_, x * sz_ + y * cz
        out.append((x + off[0], y + off[1], z + off[2]))
    return out, f


def disc_geo(r, seg=24):
    v = [(0, 0, 0)]
    for i in range(seg):
        a = TAU * i / seg
        v.append((r * math.cos(a), r * math.sin(a), 0))
    f = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    return v, f


def plane_geo(w, h, facing=-1):
    v = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    if facing > 0:
        v = list(reversed(v))
    return v, [(0, 1, 2, 3)]


# ============================================================ figure

class Figure:
    """1.82 m jointed figure. Forward is -Y."""

    def __init__(self, M, name="hero"):
        self.M = M
        self.j = {}
        self.parts = []
        root = bpy.data.objects.new(f"{name}_root", None)
        root.empty_display_size = 0.1
        bpy.context.collection.objects.link(root)
        self.root = root
        self.root.location = (0, 0, 0.95)
        self._build()

    def _empty(self, key, parent, loc):
        e = bpy.data.objects.new(f"h_{key}", None)
        e.empty_display_size = 0.05
        bpy.context.collection.objects.link(e)
        e.parent = parent
        e.location = loc
        self.j[key] = e
        return e

    def _part(self, joint, name, geo, material, bev=0.0):
        v, f = geo
        ob = mesh_obj(name, v, f, material, bevel_w=bev)
        ob.parent = self.j[joint]
        self.parts.append(ob)
        return ob

    def _build(self):
        M = self.M
        self._empty("pelvis", self.root, (0, 0, 0))

        # torso: lofted, baggy hoodie — shoulders wider than waist
        torso = loft([
            (-0.055, 0.150, 0.112, 0, 0),
            (0.040, 0.162, 0.118, 0, 0),
            (0.140, 0.150, 0.110, 0, 0),   # waist
            (0.240, 0.168, 0.118, 0, 0),
            (0.330, 0.190, 0.126, 0, -0.004),
            (0.420, 0.196, 0.128, 0, -0.006),
            (0.470, 0.170, 0.112, 0, -0.004),
            (0.500, 0.095, 0.082, 0, 0),
        ], seg=24)
        self._part("pelvis", "torso", torso, M["hoodie"])

        self._empty("neck", self.j["pelvis"], (0, 0, 0.470))
        self._part("neck", "neck", cyl_geo(0.055, 0.052, 0.10), M["skin"])
        self._empty("head", self.j["neck"], (0, 0.004, 0.045))

        # head: balaclava
        self._part("head", "skull", sphere_geo(0.104, 24, 18, (1.0, 1.10, 1.16), (0, 0.006, 0.092)), M["mask"])
        self._part("head", "jaw", sphere_geo(0.088, 20, 14, (1.0, 1.05, 0.80), (0, -0.010, 0.045)), M["mask"])
        # eyes band + goggles (axis along -Y)
        for sx in (-1, 1):
            self._part("head", f"gframe{sx}",
                       xform(cyl_geo(0.056, 0.054, 0.028, 20), rx=math.pi / 2,
                             off=(sx * 0.047, -0.086, 0.108)), M["gframe"])
            self._part("head", f"lens{sx}",
                       xform(cyl_geo(0.044, 0.044, 0.006, 20), rx=math.pi / 2,
                             off=(sx * 0.047, -0.100, 0.108)), M["lens"])
        # goggle bridge + side buckles
        self._part("head", "gbridge", xform(box_geo(0.05, 0.02, 0.028), off=(0, -0.088, 0.108)), M["gframe"])
        for sx in (-1, 1):
            self._part("head", f"gbuckle{sx}",
                       xform(box_geo(0.028, 0.03, 0.045), off=(sx * 0.098, -0.050, 0.100)), M["gframe"])
        # knit seams: brow band and a stitched mouth line
        self._part("head", "seam_brow", xform(cyl_geo(0.104, 0.104, 0.020, 28), rx=math.pi / 2,
                                              off=(0, -0.004, 0.148)), M["gframe"])
        self._part("head", "seam_mouth", xform(box_geo(0.105, 0.014, 0.012),
                                               off=(0, -0.088, 0.062)), M["gframe"])
        # hood down: a thick knit collar rolled at the neck
        self._part("neck", "collar", loft([
            (-0.030, 0.100, 0.092, 0, 0.006),
            (0.010, 0.112, 0.100, 0, 0.008),
            (0.050, 0.096, 0.090, 0, 0.004),
        ], seg=20), M["hoodie"])
        # hood bunched on the shoulders
        self._part("pelvis", "hood_roll", loft([
            (0.400, 0.150, 0.108, 0, 0.012),
            (0.455, 0.150, 0.110, 0, 0.020),
            (0.500, 0.110, 0.086, 0, 0.012),
        ], seg=22), M["hoodie"])

        # backpack
        self._part("pelvis", "pack", loft([
            (0.120, 0.115, 0.055, 0, 0.150),
            (0.220, 0.135, 0.070, 0, 0.158),
            (0.330, 0.125, 0.062, 0, 0.150),
        ], seg=18), M["pack"])
        for sx in (-1, 1):
            self._part("pelvis", f"pstrap{sx}",
                       xform(box_geo(0.045, 0.014, 0.30), off=(sx * 0.075, -0.098, 0.300)), M["boot"])

        for side, sx in (("L", 1), ("R", -1)):
            self._empty(f"shoulder{side}", self.j["pelvis"], (sx * 0.178, 0, 0.400))
            self._part(f"shoulder{side}", f"deltoid{side}",
                       sphere_geo(0.072, 16, 12, (1.0, 0.95, 1.05), (sx * 0.008, 0, -0.010)), M["hoodie"])
            self._part(f"shoulder{side}", f"upperarm{side}",
                       loft([(-0.02, 0.060, 0.060, 0, 0), (-0.16, 0.052, 0.052, 0, 0),
                             (-0.29, 0.045, 0.045, 0, 0)], seg=14), M["hoodie"])
            self._part(f"shoulder{side}", f"elbowball{side}",
                       sphere_geo(0.048, 14, 10, (1, 1, 1), (0, 0, -0.29)), M["hoodie"])
            self._empty(f"elbow{side}", self.j[f"shoulder{side}"], (0, 0, -0.29))
            self._part(f"elbow{side}", f"forearm{side}",
                       loft([(0.0, 0.047, 0.047, 0, 0), (-0.13, 0.042, 0.042, 0, 0),
                             (-0.26, 0.034, 0.036, 0, 0)], seg=14), M["hoodie"])
            self._empty(f"hand{side}", self.j[f"elbow{side}"], (0, 0, -0.26))
            self._part(f"hand{side}", f"hand{side}",
                       loft([(-0.010, 0.040, 0.030, 0, 0), (-0.06, 0.043, 0.033, 0, -0.006),
                             (-0.115, 0.036, 0.026, 0, -0.014)], seg=14), M["glove"])
            self._empty(f"hip{side}", self.j["pelvis"], (sx * 0.098, 0, -0.030))
            self._part(f"hip{side}", f"thigh{side}",
                       loft([(0.02, 0.098, 0.092, 0, 0), (-0.20, 0.086, 0.082, 0, -0.004),
                             (-0.42, 0.068, 0.068, 0, 0)], seg=16), M["pants"])
            self._part(f"hip{side}", f"kneeball{side}",
                       sphere_geo(0.068, 14, 10, (1, 1, 1), (0, 0, -0.42)), M["pants"])
            self._empty(f"knee{side}", self.j[f"hip{side}"], (0, 0, -0.42))
            self._part(f"knee{side}", f"shin{side}",
                       loft([(0.0, 0.068, 0.068, 0, 0), (-0.18, 0.058, 0.058, 0, -0.004),
                             (-0.36, 0.050, 0.050, 0, 0)], seg=16), M["pants"])
            self._empty(f"ankle{side}", self.j[f"knee{side}"], (0, 0, -0.36))
            self._part(f"ankle{side}", f"boot{side}",
                       loft([(0.030, 0.058, 0.060, 0, 0), (-0.020, 0.060, 0.066, 0, -0.004),
                             (-0.070, 0.056, 0.105, 0, -0.028),
                             (-0.105, 0.050, 0.120, 0, -0.036)], seg=16), M["boot"])
            self._part(f"ankle{side}", f"sole{side}",
                       xform(box_geo(0.105, 0.245, 0.022), off=(0, -0.036, -0.118)), M["boot"])

    def set_pose(self, p):
        for e in self.j.values():
            e.rotation_euler = (0, 0, 0)
            e.location = (e.location.x, e.location.y, e.location.z)
        for k, v in p.items():
            if k in self.j and v is not None:
                self.j[k].rotation_euler = v

    def run(self, phase, lean=0.14):
        th = TAU * phase
        sw = math.sin(th)
        self.set_pose({
            "pelvis": (lean, 0, 0.05 * math.sin(th)),
            "neck": (-0.05, 0, 0),
            "head": (-0.05, 0, 0.03 * math.sin(th)),
            "shoulderL": (-0.95 * sw - 0.15, 0, 0.13),
            "shoulderR": (0.95 * sw - 0.15, 0, -0.13),
            "elbowL": (-1.35, 0, 0),
            "elbowR": (-1.35, 0, 0),
            "hipL": (0.72 * sw, 0, 0.03),
            "hipR": (-0.72 * sw, 0, -0.03),
            "kneeL": (0.35 + 1.05 * max(0.0, math.sin(th - 1.2)), 0, 0),
            "kneeR": (0.35 + 1.05 * max(0.0, math.sin(th - 1.2 + math.pi)), 0, 0),
            "ankleL": (-0.15, 0, 0),
            "ankleR": (-0.15, 0, 0),
        })

    def walk(self, phase):
        th = TAU * phase
        sw = math.sin(th)
        self.set_pose({
            "pelvis": (0.03, 0, 0.03 * sw),
            "neck": (-0.03, 0, 0),
            "shoulderL": (-0.42 * sw, 0, 0.10),
            "shoulderR": (0.42 * sw, 0, -0.10),
            "elbowL": (-0.55, 0, 0),
            "elbowR": (-0.55, 0, 0),
            "hipL": (0.40 * sw, 0, 0.02),
            "hipR": (-0.40 * sw, 0, -0.02),
            "kneeL": (0.10 + 0.55 * max(0.0, math.sin(th - 1.5)), 0, 0),
            "kneeR": (0.10 + 0.55 * max(0.0, math.sin(th - 1.5 + math.pi)), 0, 0),
            "ankleL": (-0.05, 0, 0),
            "ankleR": (-0.05, 0, 0),
        })

    def stand_dial(self, t):
        th = t * 2.2
        self.set_pose({
            "pelvis": (0.05, 0.02 * math.sin(th), 0),
            "neck": (-0.20, 0, 0.06),
            "head": (-0.05, 0, 0.10 * math.sin(th * 0.45)),
            "shoulderR": (-1.40 + 0.05 * math.sin(th), 0, -0.20),
            "elbowR": (-0.80 + 0.22 * math.sin(th), 0, 0),
            "shoulderL": (-0.15, 0, 0.18),
            "elbowL": (-0.50, 0, 0),
            "hipL": (0.05, 0, 0.05),
            "hipR": (-0.05, 0, -0.05),
            "kneeL": (0.10, 0, 0),
            "kneeR": (0.10, 0, 0),
            "ankleL": (-0.06, 0, 0),
            "ankleR": (-0.06, 0, 0),
        })

    def hold_module(self, t):
        th = t * 1.9
        self.set_pose({
            "pelvis": (0.03, 0.012 * math.sin(th), 0),
            "neck": (0.10, 0, 0),
            "head": (0.06, 0, 0.05 * math.sin(th * 0.7)),
            "shoulderL": (-0.55, 0, 0.30),
            "shoulderR": (-0.55, 0, -0.30),
            "elbowL": (-1.18, 0, 0.12),
            "elbowR": (-1.18, 0, -0.12),
            "hipL": (0.05, 0, 0.06),
            "hipR": (-0.05, 0, -0.06),
            "kneeL": (0.08, 0, 0),
            "kneeR": (0.08, 0, 0),
            "ankleL": (-0.04, 0, 0),
            "ankleR": (-0.04, 0, 0),
        })

    def reach_cabinet(self, t):
        self.set_pose({
            "pelvis": (0.10, 0, 0),
            "neck": (-0.16, 0, 0),
            "shoulderL": (-1.62, 0, 0.14),
            "elbowL": (-0.52, 0, 0),
            "shoulderR": (-0.22, 0, -0.16),
            "elbowR": (-0.50, 0, 0),
            "hipL": (0.10, 0, 0.04),
            "hipR": (-0.12, 0, -0.04),
            "kneeL": (0.16, 0, 0),
            "kneeR": (0.16, 0, 0),
        })

    def key(self, frame):
        self.root.keyframe_insert("location", frame=frame)
        self.root.keyframe_insert("rotation_euler", frame=frame)
        for e in self.j.values():
            e.keyframe_insert("rotation_euler", frame=frame)

    def place(self, loc, rot_z=0.0, z=0.95):
        self.root.location = (loc[0], loc[1], z)
        self.root.rotation_euler = (0, 0, rot_z)


# ============================================================ sets

def build_vault(M):
    """Vault room x[-3.75,3.75] y[0.35,7.55] z[0,3.5]; door in the front wall."""
    conc = M["concrete_dark"]
    box((0, 0.35, 1.75), (7.5, 0.7, 3.6), conc, "v_wall_front", bev=0.0)
    box((0, 7.7, 1.75), (7.5, 0.3, 3.6), conc, "v_wall_back", bev=0.0)
    box((-3.9, 4.0, 1.75), (0.3, 7.7, 3.6), conc, "v_wall_L", bev=0.0)
    box((3.9, 4.0, 1.75), (0.3, 7.7, 3.6), conc, "v_wall_R", bev=0.0)
    box((0, 4.0, 3.5), (7.8, 7.9, 0.3), M["ceiling_dark"], "v_ceil", bev=0.0)
    box((0, 4.0, -0.06), (7.8, 7.9, 0.2), M["vault_floor"], "v_floor", bev=0.0)

    steel, dsteel, brass = M["steel"], M["dark_steel"], M["brass"]
    # doorway cut is faked with a dark recess ring; the leaf + bolts swing on a pivot
    cyl((0, 0.55, 1.30), 1.36, 0.36, steel, rot=(math.pi / 2, 0, 0), name="door_surround", verts=48)
    pivot = bpy.data.objects.new("door_pivot", None)
    bpy.context.collection.objects.link(pivot)
    pivot.location = (-1.15, 0.42, 1.30)
    bpy.context.view_layer.update()
    door_parts = []
    leaf = cyl((0, 0.52, 1.30), 1.14, 0.5, dsteel, rot=(math.pi / 2, 0, 0), name="door_leaf", verts=48)
    door_parts.append(leaf)
    for i in range(24):
        a = TAU * i / 24
        door_parts.append(cyl((1.01 * math.cos(a), 0.255, 1.30 + 1.01 * math.sin(a)),
                              0.036, 0.11, steel, rot=(math.pi / 2, 0, 0), name=f"bolt{i}", verts=10))
    door_parts.append(cyl((0, 0.24, 1.30), 0.19, 0.14, brass, rot=(math.pi / 2, 0, 0), name="dial", verts=32))
    door_parts.append(cyl((0, 0.17, 1.30), 0.075, 0.10, dsteel, rot=(math.pi / 2, 0, 0), name="dial_knob", verts=20))
    for i in range(4):
        a = TAU * i / 4 + 0.4
        door_parts.append(box((0.56 * math.cos(a), 0.215, 1.30 + 0.56 * math.sin(a)),
                              (0.62, 0.045, 0.05), steel, f"spoke{i}", bev=0.01))
    door_parts.append(cyl((0, 0.19, 1.90), 0.30, 0.05, brass, rot=(math.pi / 2, 0, 0), name="wheel", verts=32))
    for i in range(3):
        a = TAU * i / 3
        door_parts.append(box((0.15 * math.cos(a), 0.195, 1.90 + 0.15 * math.sin(a)),
                              (0.32, 0.035, 0.045), brass, f"wspoke{i}", bev=0.008))
    for zz in (0.58, 1.30, 2.02):
        box((-1.15, 0.42, zz), (0.16, 0.42, 0.42), brass, "hinge", bev=0.01)
    for ob in door_parts:
        ob.parent = pivot
        ob.matrix_parent_inverse = pivot.matrix_world.inverted()

    # cash — untouched
    cashm = M["cash"]
    for ci, (cx, cy) in enumerate(((-2.95, 5.4), (-2.05, 5.4), (2.95, 5.4), (2.05, 5.4))):
        box((cx, cy, 0.55), (0.85, 1.5, 1.10), steel, f"cart{ci}", bev=0.02)
        for r in range(3):
            for s in range(6):
                box((cx - 0.30 + s * 0.12, cy, 1.16 + r * 0.10),
                    (0.105, 1.30, 0.09), cashm, f"cash{ci}{r}{s}", bev=0.004)
    for b in range(3):
        for s in range(5):
            box((-0.4 + s * 0.13, 6.7, 0.09 + b * 0.09), (0.11, 0.60, 0.08), cashm,
                f"floorcash{b}{s}", bev=0.004)

    # breaker cabinet (the real target) on the front wall
    box((0.0, 7.35, 1.60), (0.80, 0.36, 1.00), dsteel, "cabinet", bev=0.015)
    box((0.0, 7.16, 1.60), (0.70, 0.05, 0.88), M["cab_inner"], "cab_face", bev=0.006)
    for i in range(3):
        box((-0.23 + i * 0.23, 7.12, 1.80), (0.15, 0.07, 0.24), M["breakers"], f"brk{i}", bev=0.006)
        box((-0.23 + i * 0.23, 7.08, 1.74), (0.05, 0.06, 0.11), M["lever"], f"lev{i}", bev=0.004)
    box((0.0, 7.09, 1.26), (0.70, 0.04, 0.18), steel, "cab_vent", bev=0.004)

    # ladder, pipes
    for i in range(9):
        box((3.55, 1.4, 0.30 + i * 0.34), (0.06, 0.9, 0.035), steel, f"rung{i}", bev=0.004)
    box((3.80, 1.4, 1.80), (0.05, 0.06, 3.3), steel, "rail1", bev=0.004)
    box((3.30, 1.4, 1.80), (0.05, 0.06, 3.3), steel, "rail2", bev=0.004)
    box((0.6, 1.8, 3.36), (0.20, 6.0, 0.20), M["pipe"], "pipe1", bev=0.01)
    box((0.6, 5.6, 3.10), (0.14, 0.14, 0.6), M["pipe"], "pipe_drop", bev=0.006)

    # work lamp
    box((1.35, 2.35, 0.55), (0.05, 0.05, 1.10), steel, "lamp_stand", bev=0.004)
    box((1.35, 2.35, 0.06), (0.36, 0.36, 0.08), dsteel, "lamp_base", bev=0.006)
    cyl((1.35, 2.18, 1.16), 0.14, 0.20, M["lamp_body"], rot=(1.15, 0, 0), name="lamp_head", verts=24)
    bpy.ops.object.light_add(type="AREA", location=(1.33, 2.05, 1.18))
    wl = bpy.context.object
    wl.data.energy = 95
    wl.data.size = 0.30
    wl.data.color = (1.0, 0.70, 0.36)
    wl.rotation_euler = (1.15 + math.pi, 0, 0)

    # key + rim for the close-up, and a cold fill for the wide
    bpy.ops.object.light_add(type="AREA", location=(-0.75, 5.55, 1.98))
    k = bpy.context.object
    k.data.energy = 55
    k.data.size = 0.35
    k.data.color = (1.0, 0.78, 0.55)
    bpy.ops.object.light_add(type="AREA", location=(0.80, 7.05, 1.98))
    r = bpy.context.object
    r.data.energy = 80
    r.data.size = 0.6
    r.data.color = (0.50, 0.68, 1.0)
    bpy.ops.object.light_add(type="AREA", location=(0.2, 3.4, 3.15))
    f1 = bpy.context.object
    f1.data.energy = 130
    f1.data.size = 3.2
    f1.data.color = (0.55, 0.70, 1.0)
    return pivot


def build_corridor(M):
    w, h = 2.7, 3.0
    conc = M["concrete"]
    box((0, -4.55, -0.04), (w, 9.3, 0.08), conc, "c_floor", bev=0.0)
    box((0, -4.55, h), (w, 9.3, 0.26), M["ceiling_dark"], "c_ceil", bev=0.0)
    for sx in (-1, 1):
        box((sx * (w / 2 + 0.12), -4.55, 1.5), (0.24, 9.3, h), conc, f"c_wall{sx}", bev=0.0)
    for i, y in enumerate((-1.3, -3.8, -6.3, -8.5)):
        box((0, y, 2.84), (0.52, 0.74, 0.10), M["lamp_glow"], f"cfix{i}", bev=0.01)
        for b in range(3):
            box((0, y - 0.30 + b * 0.30, 2.76), (0.54, 0.02, 0.03), M["lamp_cage"], f"cbar{i}{b}", bev=0.003)
        bpy.ops.object.light_add(type="AREA", location=(0, y, 2.70))
        L = bpy.context.object
        L.data.energy = 55
        L.data.size = 0.55
        L.data.color = (1.0, 0.84, 0.64)
    for x in (-0.72, -0.46, 0.68):
        box((x, -4.55, 2.80), (0.13, 9.2, 0.13), M["pipe"], f"cpipe{x}", bev=0.02)
    # alley door at the end
    # door leaf standing open against the wall, so the corridor opens into the alley
    leaf = box((0.60, -9.95, 1.12), (0.10, 1.18, 2.24), M["door_steel"], "alley_door", bev=0.01)
    box((0.60, -9.95, 1.05), (0.06, 1.02, 2.02), M["door_steel2"], "alley_door_panel", bev=0.008)
    box((0.60, -10.45, 1.05), (0.05, 0.07, 0.17), M["steel"], "alley_handle", bev=0.006)
    box((0, -9.16, 2.48), (0.30, 0.07, 0.16), M["exit_sign"], "exit_sign", bev=0.01)


def build_alley(M):
    y0, y1 = -9.4, -19.6
    box((0, (y0 + y1) / 2, 0.02), (6.4, abs(y1 - y0), 0.08), M["alley_floor"], "a_floor", bev=0.0)
    for sx in (-1, 1):
        box((sx * 3.25, (y0 + y1) / 2, 4.5), (0.5, abs(y1 - y0) + 0.4, 9.0), M["brick"], f"a_wall{sx}", bev=0.0)
    box((0, y1 - 0.28, 4.5), (6.6, 0.5, 9.0), M["brick_dark"], "a_end_wall", bev=0.0)
    for i, (cx, cw) in enumerate(((-2.2, 2.6), (2.2, 2.6))):
        box((cx, y0 + 0.2, 4.5), (cw, 0.5, 9.0), M["brick_dark"], f"a_start_w{i}", bev=0.0)
    box((0, y0 + 0.2, 5.35), (1.8, 0.5, 7.3), M["brick_dark"], "a_start_head", bev=0.0)

    # neon sign on the left wall
    box((-3.04, -12.6, 3.55), (0.12, 0.78, 2.60), M["neon_body"], "neon_box", bev=0.01)
    sign = mesh_obj("neon", *plane_geo(0.70, 2.45, -1), M["neon"])
    sign.location = (-2.96, -12.6, 3.55)
    sign.rotation_euler = (0, math.radians(90), 0)
    bpy.ops.object.light_add(type="AREA", location=(-2.45, -12.6, 3.4))
    nl = bpy.context.object
    nl.data.energy = 340
    nl.data.size = 1.4
    nl.data.color = (1.0, 0.20, 0.45)
    # caged wall bulb over the dumpster
    box((2.95, -10.55, 2.55), (0.18, 0.18, 0.22), M["lamp_body"], "alley_bulb", bev=0.01)
    box((2.85, -10.55, 2.55), (0.06, 0.14, 0.16), M["lamp_glow"], "alley_glass", bev=0.01)
    bpy.ops.object.light_add(type="AREA", location=(2.72, -10.55, 2.52))
    ab = bpy.context.object
    ab.data.energy = 620
    ab.data.size = 0.30
    ab.data.color = (1.0, 0.72, 0.40)
    # second practical further down the alley
    box((-2.98, -15.60, 2.62), (0.16, 0.16, 0.20), M["lamp_body"], "alley_bulb2", bev=0.01)
    bpy.ops.object.light_add(type="AREA", location=(-2.80, -15.60, 2.55))
    ab2 = bpy.context.object
    ab2.data.energy = 520
    ab2.data.size = 0.30
    ab2.data.color = (1.0, 0.84, 0.62)
    # cool spill from the street mouth
    bpy.ops.object.light_add(type="AREA", location=(0.0, -19.0, 2.6))
    sp = bpy.context.object
    sp.data.energy = 420
    sp.data.size = 4.0
    sp.data.color = (0.55, 0.68, 1.0)

    box((2.35, -14.3, 0.62), (1.5, 1.15, 1.15), M["dumpster"], "dumpster", bev=0.03)
    box((2.35, -14.3, 1.22), (1.56, 1.20, 0.10), M["dumpster_dark"], "dump_lid", bev=0.02)
    for i in range(5):
        box((2.25 + (i % 3) * 0.28, -15.25 - (i // 3) * 0.32, 0.22),
            (0.42, 0.34, 0.42), M["bag"], f"bag{i}", bev=0.06)
    for i in range(3):
        box((-2.5, -16.2 + i * 0.72, 0.32), (0.62, 0.62, 0.62), M["crate"], f"crate{i}", bev=0.01)

    steel = M["steel"]
    for i in range(4):
        box((2.82, -11.0 - i * 2.2, 2.62), (0.95, 1.45, 0.06), M["grate"], f"fe_plat{i}", bev=0.004)
        for b in range(7):
            box((2.82, -11.7 + b * 0.24, 3.36), (0.95, 0.03, 0.03), steel, f"fe_rail{i}{b}", bev=0.002)
    box((2.95, -13.9, 5.6), (0.9, 0.09, 0.09), steel, "fe_beam", bev=0.004)

    for i, (px, py, r) in enumerate(((-1.4, -10.9, 0.95), (1.05, -13.3, 1.25),
                                     (-0.55, -16.1, 1.0), (1.9, -18.0, 0.8))):
        ob = mesh_obj(f"puddle{i}", *disc_geo(r, 24), M["puddle"])
        ob.location = (px, py, 0.062)

    box((2.92, -9.9, 1.95), (0.16, 3.0, 0.16), steel, "steam_pipe", bev=0.01)
    bpy.ops.object.light_add(type="POINT", location=(-1.0, -17.4, 1.5))
    gl = bpy.context.object
    gl.data.energy = 45
    gl.data.color = (0.45, 0.55, 1.0)
    bpy.ops.object.light_add(type="AREA", location=(0.8, -16.0, 3.2))
    tf = bpy.context.object
    tf.data.energy = 30
    tf.data.size = 2.4
    tf.data.color = (0.45, 0.55, 0.95)


def build_street(M):
    box((0, -25.2, 0.0), (46, 10.4, 0.10), M["asphalt"], "s_road", bev=0.0)
    box((0, -20.3, 0.08), (46, 1.6, 0.16), M["sidewalk"], "s_walk_near", bev=0.0)
    box((0, -30.6, 0.08), (46, 1.6, 0.16), M["sidewalk"], "s_walk_far", bev=0.0)
    for i in range(9):  # lane dashes
        box((-18 + i * 4.6, -25.2, 0.055), (2.2, 0.16, 0.02), M["plate"], f"dash{i}", bev=0.0)

    # near-side blocks (gap for the alley mouth at x +-3.2)
    for i, x in enumerate((-14, -8.4, 8.4, 14)):
        box((x, -19.5, 6.0), (10.6, 3.0, 12.0), M["facade2"], f"nblk{i}", bev=0.0)
    # far-side blocks
    for i, (x, w, h) in enumerate(((-16, 9, 16), (-6, 8, 11), (0, 7, 19), (7, 8, 13), (16, 10, 17))):
        box((x, -33.0, h / 2), (w, 4.0, h), M["facade"], f"fblk{i}", bev=0.0)
    # storefront glow strip on the far side
    box((0, -30.9, 1.6), (46, 0.2, 2.6), M["storefront"], "shops", bev=0.0)

    # street lamps
    lamp_lights = []
    for i, x in enumerate((-7.0, 0.5, 8.0)):
        box((x, -20.09, 3.3), (0.09, 0.09, 6.6), M["steel"], f"pole{i}", bev=0.004)
        box((x, -20.6, 6.55), (0.10, 1.1, 0.10), M["steel"], f"arm{i}", bev=0.004)
        box((x, -21.15, 6.40), (0.34, 0.55, 0.14), M["lamp_glow"], f"head{i}", bev=0.02)
        bpy.ops.object.light_add(type="AREA", location=(x, -21.2, 6.2))
        L = bpy.context.object
        L.data.energy = 520
        L.data.size = 0.7
        L.data.color = (1.0, 0.80, 0.55)
        L.rotation_euler = (math.pi, 0, 0)
        lamp_lights.append(L)

    bpy.ops.object.light_add(type="AREA", location=(0, -30.2, 2.2))
    sg = bpy.context.object
    sg.data.energy = 420
    sg.data.size = 12.0
    sg.data.color = (1.0, 0.82, 0.60)
    # traffic light + a bin, small life
    box((-3.6, -20.09, 1.9), (0.10, 0.10, 3.8), M["steel"], "tl_pole", bev=0.004)
    box((-3.6, -20.3, 3.7), (0.24, 0.24, 0.7), M["dark_steel"], "tl_box", bev=0.01)
    box((-3.6, -20.42, 3.55), (0.14, 0.03, 0.14), M["taillight"], "tl_red", bev=0.01)
    return lamp_lights


def build_car(M, cx=5.4, cy=-23.2):
    body = M["car_body"]
    box((cx, cy, 0.70), (4.40, 1.84, 0.60), body, "car_body", bev=0.12)
    box((cx, cy, 1.02), (3.60, 1.78, 0.30), body, "car_waist", bev=0.10)
    box((cx - 0.30, cy, 1.30), (2.20, 1.66, 0.42), M["car_glass"], "car_cabin", bev=0.12)
    box((cx - 0.30, cy, 1.50), (2.10, 1.60, 0.08), body, "car_roof", bev=0.06)
    for dx in (-1.42, 1.42):
        for dy in (-0.86, 0.86):
            cyl((cx + dx, cy + dy, 0.34), 0.34, 0.24, M["tyre"], rot=(math.pi / 2, 0, 0),
                name="wheel", verts=24)
            cyl((cx + dx, cy + dy, 0.34), 0.19, 0.26, M["steel"], rot=(math.pi / 2, 0, 0),
                name="rim", verts=16)
    # lights: front is +X
    for dy in (-0.62, 0.62):
        box((cx - 2.18, cy + dy, 0.80), (0.10, 0.42, 0.20), M["headlight"], "headlamp", bev=0.02)
        box((cx + 2.20, cy + dy, 0.86), (0.08, 0.40, 0.18), M["taillight"], "taillamp", bev=0.02)
    box((cx - 2.20, cy, 0.56), (0.10, 1.70, 0.20), M["dark_steel"], "bumper_f", bev=0.03)
    box((cx + 2.22, cy, 0.56), (0.10, 1.70, 0.20), M["dark_steel"], "bumper_r", bev=0.03)
    bpy.ops.object.light_add(type="AREA", location=(cx - 2.7, cy, 0.85))
    hl = bpy.context.object
    hl.data.energy = 55
    hl.data.size = 1.5
    hl.data.color = (1.0, 0.93, 0.80)
    hl.rotation_euler = (0, math.radians(-90), 0)
    bpy.ops.object.light_add(type="AREA", location=(cx + 2.5, cy, 0.9))
    tl = bpy.context.object
    tl.data.energy = 22
    tl.data.size = 1.4
    tl.data.color = (1.0, 0.12, 0.08)
    tl.rotation_euler = (0, math.radians(90), 0)
    return cx, cy


def build_car_interior(M):
    """Isolated set far away: rear seat, bag, hands, window with city bokeh."""
    ox, oy, oz = CAR_SET
    box((ox, oy, oz - 0.10), (2.6, 2.2, 0.10), M["car_int"], "ci_floor", bev=0.0)
    box((ox, oy + 1.05, oz + 0.55), (2.6, 0.12, 0.80), M["seat"], "ci_back", bev=0.08)
    box((ox, oy - 1.05, oz + 0.55), (2.6, 0.12, 0.80), M["seat"], "ci_frontback", bev=0.08)
    box((ox, oy - 0.55, oz + 0.30), (2.6, 1.0, 0.26), M["seat"], "ci_frontseat", bev=0.08)
    box((ox, oy, oz + 0.42), (2.4, 1.1, 0.16), M["seat"], "ci_rearseat", bev=0.06)
    box((ox, oy, oz + 1.35), (2.7, 2.2, 0.10), M["car_int"], "ci_roof", bev=0.04)
    for sx in (-1, 1):
        box((ox + sx * 1.30, oy, oz + 0.75), (0.10, 2.2, 1.0), M["car_int"], f"ci_door{sx}", bev=0.04)
        box((ox + sx * 1.26, oy + 0.1, oz + 0.85), (0.06, 0.9, 0.42), M["car_glass"], f"ci_win{sx}", bev=0.02)
    # the bag on the seat
    bag = box((ox - 0.10, oy - 0.05, oz + 0.60), (0.86, 0.42, 0.34), M["pack"], "duffel", bev=0.12)
    box((ox - 0.10, oy - 0.05, oz + 0.78), (0.88, 0.06, 0.06), M["boot"], "duffel_zip", bev=0.02)
    # breaker module lifted out of it
    box((ox - 0.10, oy + 0.02, oz + 0.86), (0.34, 0.22, 0.26), M["breakers"], "mod", bev=0.02)
    box((ox - 0.10, oy - 0.09, oz + 0.86), (0.26, 0.05, 0.20), M["lever"], "mod_lever", bev=0.01)
    # gloved hands
    for sx in (-0.22, 0.22):
        v, f = sphere_geo(0.075, 14, 10, (1.5, 0.75, 0.62), (ox - 0.10 + sx, oy - 0.06, oz + 0.80))
        mesh_obj("ci_hand", v, f, M["glove"])
    # city bokeh outside the left window
    bk = mesh_obj("bokeh", *plane_geo(3.0, 1.6, 1), M["bokeh"])
    bk.location = (ox - 2.2, oy + 0.2, oz + 0.95)
    bk.rotation_euler = (0, math.radians(-90), 0)
    bpy.ops.object.light_add(type="AREA", location=(ox - 1.6, oy, oz + 1.15))
    bl = bpy.context.object
    bl.data.energy = 70
    bl.data.size = 1.6
    bl.data.color = (0.55, 0.65, 1.0)
    bpy.ops.object.light_add(type="AREA", location=(ox + 0.8, oy - 0.9, oz + 1.30))
    kl = bpy.context.object
    kl.data.energy = 34
    kl.data.size = 0.6
    kl.data.color = (1.0, 0.72, 0.45)


def build_skyline(M):
    """Isolated set: a grid of blocks whose windows die in a wave."""
    ox, oy, oz = SKY_SET
    bands = []
    rnd = random.Random(31)
    for bi in range(7):
        mat_band = mat_img(f"band{bi}", tex_windows(f"band{bi}.png", seed=40 + bi, cols=6, rows=10,
                                                    lit=0.72, wall=(26, 28, 40)),
                           rough=0.8, emit_str=7.0)
        bands.append(mat_band)
    for i in range(46):
        bx = ox + rnd.uniform(-38, 38)
        by = oy - rnd.uniform(48, 165)
        depth = (by - oy)
        band = min(6, int(abs(depth) / 24.0))
        h = rnd.uniform(16, 58)
        box((bx, by, oz + h / 2), (rnd.uniform(6, 14), rnd.uniform(6, 14), h),
            bands[band], f"sky{i}", bev=0.0)
    box((ox, oy - 60, oz - 0.2), (200, 200, 0.2), mat("sky_ground", (0.02, 0.02, 0.025), rough=0.9), "sky_ground", bev=0.0)
    bpy.ops.object.light_add(type="AREA", location=(ox, oy - 40, oz + 60))
    sl = bpy.context.object
    sl.data.energy = 300
    sl.data.size = 40
    sl.data.color = (0.35, 0.45, 0.75)
    return bands


# ============================================================ captions

def caption(text, t0, t1, depth=3.0, up=0.72, size=0.20):
    """Text object parented to nothing; placed camera-relative each frame."""
    cu = bpy.data.curves.new(text, "FONT")
    cu.body = text
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = size
    cu.extrude = 0.004
    try:
        cu.font = bpy.data.fonts.load(FONT)
    except Exception:
        pass
    ob = bpy.data.objects.new(f"tx_{text[:8]}", cu)
    bpy.context.collection.objects.link(ob)
    m = bpy.data.materials.new(f"txm_{text[:8]}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Strength"].default_value = 3.2
    ob.data.materials.append(m)
    ob["t0"], ob["t1"], ob["depth"], ob["up"] = t0, t1, depth, up
    return ob


def build_rain(M):
    root = bpy.data.objects.new("rain_root", None)
    bpy.context.collection.objects.link(root)
    rnd = random.Random(77)
    for i in range(200):
        x = rnd.uniform(-6.5, 10.5)
        y = rnd.uniform(-30.5, -9.6)
        z = rnd.uniform(0.2, 9.0)
        v, f = box_geo(0.008, 0.008, 0.30)
        ob = mesh_obj(f"drop{i}", v, f, M["rain"], smooth=False)
        ob.location = (x, y, z)
        ob.rotation_euler = (0.06, 0.03, 0)
        ob.parent = root
    return root


# ============================================================ animation

def animate(sc, cam, fig, door_pivot, rain_root, bands, texts, lamp_lights=()):
    n = int(DUR * FPS)

    # ---- vault door swings away into the corridor
    for f, ang in ((0, 0.0), (92, 0.0), (112, math.radians(-78)), (n, math.radians(-78))):
        door_pivot.rotation_euler = (0, 0, ang)
        door_pivot.keyframe_insert("rotation_euler", frame=f)

    # ---- rain loops
    for f, z in ((0, 0.0), (12, -3.6), (24, -7.2)):
        rain_root.location = (0, 0, z)
        rain_root.keyframe_insert("location", frame=f)
    ad = rain_root.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            fc.modifiers.new("CYCLES")

    # ---- the street lamps go out, one by one
    for i, L in enumerate(lamp_lights):
        f0 = int((21.5 + i * 0.42) * FPS)
        for fr, e in ((0, 520), (f0, 520), (f0 + 6, 0.0), (n, 0.0)):
            L.data.energy = e
            L.data.keyframe_insert("energy", frame=fr)
    key_strength(bpy.data.materials["lamp_glow"], [(0, 6.0), (int(21.7 * FPS), 6.0),
                                                   (int(23.3 * FPS), 0.05), (n, 0.05)])

    # ---- skyline dies in a wave
    for bi, m in enumerate(bands):
        f0 = int((21.3 + bi * 0.26) * FPS)
        key_strength(m, [(0, 7.0), (f0, 7.0), (f0 + 8, 0.10), (n, 0.10)])

    # ---- figure + camera, frame by frame
    prev_shot = None
    for f in range(n + 1):
        t = f / FPS
        shot = shot_index(t)

        # ---------- figure
        if shot == 0:
            fig.place((0.02, 6.72, 0), 0.0)
            fig.hold_module(t)
        elif shot == 1:
            u = min(1.0, max(0.0, (t - 4.2) / 1.7))
            hx, hy = hero_xy(t)
            fig.place((hx, hy, 0), 0.0)
            if u < 1.0:
                fig.walk((t - 4.2) * 1.35)
            else:
                fig.stand_dial(t)
                fig.j["head"].rotation_euler = (0.0, 0, 0.0)
        elif shot == 2:
            hx, hy = hero_xy(t)
            fig.place((hx, hy, 0), math.pi)
            fig.run((t - 7.4) * 1.11)
        elif shot == 3:
            hx, hy = hero_xy(t)
            fig.place((hx, hy, 0), math.pi)
            fig.run((t - 10.6) * 1.44 + 0.4)
        elif shot == 4:
            if t < 15.9:
                hx, hy = hero_xy(t)
                fig.place((hx, hy, 0), math.pi / 2)
                fig.run((t - 13.9) * 1.55)
            else:
                u = min(1.0, (t - 15.9) / 1.2)
                fig.place((4.35, -22.3, 0), math.pi / 2)
                fig.set_pose({
                    "pelvis": (0.05, 0, 0),
                    "neck": (-0.05, 0, 0),
                    "shoulderR": (-1.35 * u - 0.2, 0, -0.2),
                    "elbowR": (-0.9 + 0.5 * u, 0, 0),
                    "shoulderL": (-0.15, 0, 0.16),
                    "elbowL": (-0.4, 0, 0),
                    "hipL": (0.12, 0, 0.04),
                    "hipR": (-0.10, 0, -0.04),
                    "kneeL": (0.12, 0, 0),
                    "kneeR": (0.12, 0, 0),
                })
        else:
            fig.place((4.35, -22.3, 0), math.pi / 2)
            fig.stand_dial(t)

        fig.key(f)

        # ---------- camera
        pos, look, lens, fstop = shot_camera(t, shot)
        cam.location = pos
        dx, dy, dz = look[0] - pos[0], look[1] - pos[1], look[2] - pos[2]
        ry = math.atan2(-dx, dy)
        rx = math.atan2(math.hypot(dx, dy), -dz)
        cam.rotation_euler = (rx, 0, ry)
        cam.data.lens = lens
        cam.data.dof.aperture_fstop = fstop
        dist = math.hypot(dx, dy, dz)
        cam.data.dof.focus_distance = dist * 0.96
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
        cam.data.dof.keyframe_insert("focus_distance", frame=f)

        # ---------- captions ride the camera
        fl = dist or 1.0
        for ob, (a, b) in texts:
            live = (a - 0.12) <= t <= (b + 0.10)
            ob.hide_render = not live
            ob.keyframe_insert("hide_render", frame=f)
            d = min(ob["depth"], max(0.55, dist * 0.55))
            k = d / 3.0
            ob.scale = (k, k, k)
            ob.location = (pos[0] + dx / fl * d, pos[1] + dy / fl * d,
                           pos[2] + dz / fl * d + 0.52 * k)
            ob.rotation_euler = (rx, 0, ry)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
            ob.keyframe_insert("scale", frame=f)
        prev_shot = shot


TXT_CUES = [
    ("2:41 AM", 0.55, 2.50),
    ("THE CASH STAYED ON THE CARTS", 4.70, 6.90),
    ("HE CAME FOR THE SWITCH", 8.10, 10.10),
    ("NO ALARM. NO MONEY.", 11.50, 13.40),
    ("WHAT HE CARRIED OUT", 18.30, 20.50),
    ("ELEVEN MINUTES", 22.10, 24.00),
]


def hero_xy(t):
    """Where the figure is at time t — used by both the rig and the camera."""
    if t < 4.2:
        return 0.02, 6.72
    if t < 7.4:
        k = ease(min(1.0, (t - 4.2) / 1.7))
        return 0.02 - 0.20 * k, 6.72 - 3.55 * k
    if t < 10.6:
        return 0.0, -0.9 - 2.0 * (t - 7.4)
    if t < 13.9:
        return 0.0, -9.55 - 2.60 * (t - 10.6)
    if t < 15.9:
        u = (t - 13.9) / 2.0
        return 0.05 + 4.30 * u, -19.9 - 2.35 * u
    return 4.35, -22.3


def shot_index(t):
    if t < 4.2:
        return 0
    if t < 7.4:
        return 1
    if t < 10.6:
        return 2
    if t < 13.9:
        return 3
    if t < 17.6:
        return 4
    if t < 21.0:
        return 5
    return 6


def shot_camera(t, shot):
    ox, oy, oz = CAR_SET
    sx, sy, sz = SKY_SET
    if shot == 0:  # masked close-up at the cabinet
        u = ease((t - 0.0) / 4.2)
        e = ease(u)
        pos = (lerp(0.42, 0.02, e), lerp(4.05, 5.15, e), lerp(1.66, 1.52, e))
        look = (0.02, 6.74, lerp(1.56, 1.50, e))
        return pos, look, lerp(48, 72, e), 2.2
    if shot == 1:  # wide: cash, open door, him leaving
        u = ease((t - 4.2) / 3.2)
        pos = (lerp(0.92, 0.80, u), lerp(2.42, 2.62, u), lerp(1.78, 1.72, u))
        look = (0.02, lerp(5.45, 5.10, u), lerp(1.24, 1.18, u))
        return pos, look, lerp(32, 36, u), 4.0
    if shot == 2:  # corridor run
        u = (t - 7.4) / 3.2
        hx, hy = hero_xy(t)
        pos = (lerp(0.10, 0.02, u), lerp(-3.55, -9.20, u), lerp(1.44, 1.56, u))
        look = (hx, hy, lerp(1.38, 1.28, u))
        return pos, look, 34, 2.4
    if shot == 3:  # alley, he passes the lens
        u = (t - 10.6) / 3.3
        hx, hy = hero_xy(t)
        if u < 0.40:
            k = ease(u / 0.40)
            pos = (lerp(1.12, 1.06, k), lerp(-12.30, -12.60, k), lerp(1.18, 1.28, k))
            return pos, (hx, hy, 1.30), 32, 2.6
        k = ease((u - 0.40) / 0.60)
        pos = (lerp(1.06, 0.62, k), lerp(-12.60, -15.30, k), lerp(1.28, 1.34, k))
        return pos, (hx, hy, lerp(1.30, 1.22, k)), lerp(32, 44, k), 2.6
    if shot == 4:  # street, the car
        u = (t - 13.9) / 3.7
        k = ease(min(1.0, u * 1.1))
        hx, hy = hero_xy(t)
        pos = (lerp(0.30, 0.80, k), lerp(-26.90, -26.55, k), lerp(1.72, 1.80, k))
        look = (hx * 0.75 + 0.6, hy * 0.62 - 8.4, lerp(1.30, 1.12, k))
        return pos, look, lerp(26, 36, k), 3.2
    if shot == 5:  # inside: the bag
        u = ease((t - 17.6) / 3.4)
        pos = (ox + lerp(0.58, 0.40, u), oy + lerp(-1.18, -0.96, u), oz + lerp(1.16, 1.06, u))
        look = (ox - 0.16, oy + 0.02, oz + lerp(0.80, 0.86, u))
        return pos, look, lerp(40, 46, u), 2.0
    # skyline
    u = ease((t - 21.0) / 3.0)
    pos = (lerp(-3.6, 0.2, u), lerp(-24.2, -24.4, u), lerp(1.36, 1.44, u))
    look = (lerp(6.0, 10.5, u), lerp(-28.4, -29.2, u), lerp(2.60, 2.20, u))
    return pos, look, lerp(28, 34, u), 5.0


# ============================================================ build

def build(samples=4, res=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    TEX.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.samples = samples
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.resolution_x = W
    sc.render.resolution_y = H
    sc.render.resolution_percentage = int(res * 100)
    sc.render.fps = FPS
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"

    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.012, 0.016, 0.026, 1)
    bg.inputs[1].default_value = 1.0

    M = make_materials()

    stage = int(os.environ.get("HS_STAGE", "9"))
    M = M
    door_pivot = build_vault(M) if stage >= 1 else bpy.data.objects.new("dp", None)
    if stage < 1:
        bpy.context.collection.objects.link(door_pivot)
    if stage >= 2:
        build_corridor(M)
    if stage >= 3:
        build_alley(M)
    lamp_lights = []
    if stage >= 4:
        lamp_lights = build_street(M)
    if stage >= 5:
        build_car(M)
        build_car_interior(M)
        bands = build_skyline(M)
    else:
        bands = []
    if stage >= 6:
        rain_root = build_rain(M)
    else:
        rain_root = bpy.data.objects.new("rain_root", None)
        bpy.context.collection.objects.link(rain_root)

    fig = Figure(M) if stage >= 8 else None

    # camera
    cd = bpy.data.cameras.new("cam")
    cd.lens = 50
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 2.0
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam

    held = [box((0.02, 6.34, 1.21), (0.36, 0.24, 0.30), M["module"], "held_module", bev=0.012),
            box((0.02, 6.21, 1.21), (0.26, 0.04, 0.22), M["lever"], "held_lever", bev=0.008),
            box((0.02, 6.34, 1.375), (0.30, 0.20, 0.05), M["dark_steel"], "held_top", bev=0.006)]
    for ob in held:
        ob.hide_render = False
        ob.keyframe_insert("hide_render", frame=0)
        ob.hide_render = True
        ob.keyframe_insert("hide_render", frame=101)

    texts = []
    if os.environ.get("HS_NOCAP") != "1":
        for txt, a, b in TXT_CUES:
            texts.append((caption(txt, a, b), (a, b)))

    animate(sc, cam, fig, door_pivot, rain_root, bands, texts, lamp_lights)

    # compositor: bloom + slight lens character
    sc.use_nodes = True
    nt = sc.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "BLOOM" if hasattr(gl, "glare_type") else "FOG_GLOW"
    try:
        gl.glare_type = "BLOOM"
    except Exception:
        gl.glare_type = "FOG_GLOW"
    gl.quality = "HIGH"
    gl.threshold = 0.85
    gl.size = 7
    gl.mix = -0.45
    ld = nt.nodes.new("CompositorNodeLensdist")
    ld.inputs["Distortion"].default_value = -0.008
    ld.inputs["Dispersion"].default_value = 0.012
    cp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], ld.inputs["Image"])
    nt.links.new(ld.outputs["Image"], cp.inputs["Image"])

    sc.frame_start = 0
    sc.frame_end = int(DUR * FPS)
    OUT.mkdir(parents=True, exist_ok=True)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 40
    return sc, cam


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--frames", type=int, default=None)
    ap.add_argument("--from", dest="f0", type=int, default=0)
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
    for f in range(a.f0, n):
        sc.frame_set(f)
        sc.render.filepath = str(OUT / f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        if f % 24 == 0:
            print("FRAME", f, flush=True)
    print("DONE", n, flush=True)


if __name__ == "__main__":
    main()
