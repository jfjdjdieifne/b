"""
kit.py — the parts bin. Every visual element of an explainer is built here once
and reused by every film: text, cards, bars, rings, flow arrows, photos, wipes.

All materials are emission-based so colour is exact (Standard view transform) and
rendering is fast. Alpha is a Mix Shader, so fades are real transparency.
"""
from __future__ import annotations

import math
from pathlib import Path

import bpy

from . import theme as T


def _mesh(name, verts, faces, mat, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob


class Board:
    """Owns the scene, the palette and every factory."""

    def __init__(self, pal: dict, fps=24):
        self.pal = pal
        self.fps = fps
        self.mats = []

    # ------------------------------------------------------------ materials
    def mat(self, color, alpha=1.0, strength=1.0):
        m = bpy.data.materials.new("m")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color, 1)
        em.inputs["Strength"].default_value = strength
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.name = "alpha"
        mix.inputs[0].default_value = alpha
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        self.mats.append(m)
        return m

    def photo_mat(self, path, tint=None, tint_k=0.0, alpha=1.0):
        m = bpy.data.materials.new("photo")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(path))
        tex.extension = "EXTEND"
        em = nt.nodes.new("ShaderNodeEmission")
        if tint and tint_k > 0:
            mx = nt.nodes.new("ShaderNodeMixRGB")
            mx.blend_type = "MIX"
            mx.inputs[0].default_value = tint_k
            mx.inputs[2].default_value = (*tint, 1)
            nt.links.new(tex.outputs["Color"], mx.inputs[1])
            nt.links.new(mx.outputs["Color"], em.inputs["Color"])
        else:
            nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.name = "alpha"
        mix.inputs[0].default_value = alpha
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        self.mats.append(m)
        return m

    # ------------------------------------------------------------ primitives
    def rect(self, x, y, w, h, color, z=0.0, radius=0.0, alpha=1.0,
             strength=1.0, name="rect", origin="center"):
        m = self.mat(color, alpha, strength)
        if radius > 0:
            verts, faces = self._rounded(w, h, radius, origin)
        else:
            x0, x1 = (-w / 2, w / 2) if origin == "center" else (0.0, w)
            y0, y1 = -h / 2, h / 2
            verts = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
            faces = [(0, 1, 2, 3)]
        ob = _mesh(name, verts, faces, m)
        ob.location = (x, y, z)
        return ob

    @staticmethod
    def _rounded(w, h, r, origin):
        r = min(r, w / 2, h / 2)
        x0, x1 = (-w / 2, w / 2) if origin == "center" else (0.0, w)
        y0, y1 = -h / 2, h / 2
        pts = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0),
                           (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            for i in range(9):
                a = math.radians(a0 + i * 90 / 8)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a), 0))
        return pts, [tuple(range(len(pts)))]

    def bar(self, x, y0, w, h, color, z=0.0, alpha=1.0, radius=0.05):
        """Vertical bar whose origin is its base (scales upward)."""
        m = self.mat(color, alpha)
        r = min(radius, w / 2, h / 2) if h > 0.001 else 0
        verts, faces = self._rounded_bar(w, h, r)
        ob = _mesh("bar", verts, faces, m)
        ob.location = (x, y0, z)
        return ob

    @staticmethod
    def _rounded_bar(w, h, r):
        if r <= 0:
            return [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)], [(0, 1, 2, 3)]
        pts = []
        for cx, cy, a0 in ((w / 2 - r, r, -90), (w / 2 - r, h - r, 0),
                           (-w / 2 + r, h - r, 90), (-w / 2 + r, r, 180)):
            for i in range(9):
                a = math.radians(a0 + i * 90 / 8)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a), 0))
        return pts, [tuple(range(len(pts)))]

    def line(self, a, b, thickness, color, z=0.05, alpha=1.0):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        m = self.mat(color, alpha)
        verts = [(0, -thickness / 2, 0), (length, -thickness / 2, 0),
                 (length, thickness / 2, 0), (0, thickness / 2, 0)]
        ob = _mesh("line", verts, [(0, 1, 2, 3)], m)
        ob.location = (a[0], a[1], z)
        ob.rotation_euler = (0, 0, ang)
        return ob                                    # scale.x = draw-on

    def arrow(self, a, b, thickness, color, head=0.26, z=0.05, alpha=1.0):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        m = self.mat(color, alpha)
        sx, sy = math.sin(ang), -math.cos(ang)
        bx, by = length - head, 0.0
        verts = [(0, -thickness / 2, 0), (bx, -thickness / 2, 0),
                 (bx, -head * 0.55, 0), (length, 0, 0), (bx, head * 0.55, 0),
                 (bx, thickness / 2, 0), (0, thickness / 2, 0)]
        ob = _mesh("arrow", verts, [(0, 1, 2, 3, 4, 5, 6)], m)
        ob.location = (a[0], a[1], z)
        ob.rotation_euler = (0, 0, ang)
        return ob

    def ring(self, x, y, r_out, thickness, color, z=0.05, alpha=1.0, seg=64, start=0.0):
        m = self.mat(color, alpha)
        verts, faces = [], []
        for i in range(seg + 1):
            a = start + math.tau * i / seg
            for rr in (r_out - thickness, r_out):
                verts.append((rr * math.cos(a), rr * math.sin(a), 0))
        for i in range(seg):
            b = i * 2
            faces.append((b, b + 1, b + 3, b + 2))
        ob = _mesh("ring", verts, faces, m)
        ob.location = (x, y, z)
        return ob

    def arc(self, x, y, r, thickness, color, start=90.0, sweep=360.0, z=0.05, alpha=1.0):
        seg = max(3, int(abs(sweep) / 3))
        m = self.mat(color, alpha)
        verts, faces = [], []
        for i in range(seg + 1):
            a = math.radians(start + sweep * i / seg)
            for rr in (r - thickness, r):
                verts.append((rr * math.cos(a), rr * math.sin(a), 0))
        for i in range(seg):
            b = i * 2
            faces.append((b, b + 1, b + 3, b + 2))
        ob = _mesh("arc", verts, faces, m)
        ob.location = (x, y, z)
        return ob

    def text(self, body, x, y, size, color, z=0.2, weight="bold", align="CENTER",
             track=0.0, alpha=1.0, name="txt"):
        cu = bpy.data.curves.new(name, "FONT")
        try:
            cu.font = bpy.data.fonts.load(T.FONT_BOLD if weight == "bold" else T.FONT_REG)
        except Exception:
            pass
        cu.body = body if track <= 0 else (" " * 0 + body)
        cu.align_x = align
        cu.align_y = "CENTER"
        cu.size = size
        cu.space_character = 1.0 + track
        cu.space_line = 0.86
        m = self.mat(color, alpha)
        ob = bpy.data.objects.new(name, cu)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(m)
        ob.location = (x, y, z)
        return ob

    def photo(self, path, x, y, w, h, z=0.0, tint=None, tint_k=0.0, alpha=1.0):
        m = self.photo_mat(path, tint, tint_k, alpha)
        verts = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
        ob = _mesh("photo", verts, [(0, 1, 2, 3)], m)
        uv = ob.data.uv_layers.new(name="UVMap")
        for i, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = (u, v)
        ob.location = (x, y, z)
        return ob

    # ------------------------------------------------------------ animation
    @staticmethod
    def alpha_of(ob, value, frame):
        m = ob.data.materials[0]
        mix = m.node_tree.nodes["alpha"]
        mix.inputs[0].default_value = value
        mix.inputs[0].keyframe_insert("default_value", frame=frame)

    def fade(self, ob, f_in, f_out=None, dur_in=8, dur_out=8, peak=1.0):
        self.alpha_of(ob, 0.0, max(0, int(f_in) - dur_in))
        self.alpha_of(ob, peak, int(f_in))
        if f_out is not None:
            self.alpha_of(ob, peak, int(f_out))
            self.alpha_of(ob, 0.0, int(f_out) + dur_out)

    @staticmethod
    def key_loc(ob, keys):
        for f, loc in keys:
            ob.location = loc
            ob.keyframe_insert("location", frame=f)

    @staticmethod
    def key_scale(ob, keys):
        for f, s in keys:
            ob.scale = s if isinstance(s, (tuple, list)) else (s, s, s)
            ob.keyframe_insert("scale", frame=f)

    @staticmethod
    def hide_window(ob, f0, f1):
        """Object exists only inside [f0, f1] — keeps the timeline clean."""
        ob["auto_windowed"] = 1
        for f, hidden in ((0, True), (max(0, f0 - 1), True), (f0, False), (f1, False),
                          (f1 + 1, True)):
            ob.hide_render = hidden
            ob.keyframe_insert("hide_render", frame=f)
