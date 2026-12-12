"""
scenes.py — the shot library. Each function turns one scene dict from the spec
into objects on the board. Add a new scene type here and every film can use it.

Every builder receives (board, scene, pal, fps) and lays out on the 16x9 board.
Timing rules: inside a scene, t is seconds from the scene start.
"""
from __future__ import annotations

import math

from . import theme as T


def _f(scene, t, fps):
    return int(round((scene["t0"] + t) * fps))


def _dur(scene):
    return scene["t1"] - scene["t0"]


def count_up(b, x, y, size, color, values, groups, fps, z=0.25, weight="bold"):
    """One text object per value, shown in its own window -> a real counter."""
    objs = []
    for v, (a, c) in zip(values, groups):
        o = b.text(v, x, y, size, color, z=z, weight=weight)
        b.hide_window(o, int(a), int(c))
        objs.append(o)
    return objs


# --------------------------------------------------------------------- title
def title(b, sc, pal, fps):
    k = sc.get("kicker", "")
    if k:
        o = b.text(k, 0, 1.62, T.SIZE["kicker"], pal["accent"], track=0.30)
        b.fade(o, _f(sc, 0.10, fps), None, 10, 10)
        b.key_loc(o, [(_f(sc, 0.10, fps) - 6, (0, 1.50, 0.2)), (_f(sc, 0.10, fps), (0, 1.62, 0.2))])

    head = b.text(sc["headline"], 0, 0.20, sc.get("size", T.SIZE["headline"]), pal["ink"], z=0.22)
    b.fade(head, _f(sc, 0.34, fps), None, 12, 10)
    b.key_loc(head, [(_f(sc, 0.34, fps) - 10, (0, -0.10, 0.22)), (_f(sc, 0.34, fps), (0, 0.20, 0.22))])

    rule = b.rect(0, -0.98, 2.4, 0.05, pal["accent"], z=0.2, radius=0.02)
    b.fade(rule, _f(sc, 0.62, fps), None, 6, 6)
    b.key_scale(rule, [(_f(sc, 0.62, fps) - 4, (0.01, 1, 1)), (_f(sc, 0.62, fps) + 8, (1, 1, 1))])

    sub = sc.get("sub")
    if sub:
        o = b.text(sub, 0, -1.52, T.SIZE["sub"], pal["dim"], weight="reg", z=0.2)
        b.fade(o, _f(sc, 0.86, fps), None, 12, 10)


# ---------------------------------------------------------------------- flow
def flow(b, sc, pal, fps):
    """Three nodes and the arrows between them: the classic 'where money goes'."""
    nodes = sc["nodes"]
    n = len(nodes)
    span = 4.9
    xs = [(-span * (n - 1) / 2) + i * span for i in range(n)]
    y = 0.45
    cards = []
    for i, nd in enumerate(nodes):
        x = xs[i]
        tone = pal["panel2"] if i % 2 == 0 else pal["panel"]
        card = b.rect(x, y, 3.3, 1.55, tone, z=0.05, radius=0.10)
        top = b.rect(x, y + 0.70, 3.3, 0.07, pal["accent"] if i == 0 else pal.get("accent2", pal["accent"]),
                     z=0.06, radius=0.02)
        lab = b.text(nd["label"], x, y + 0.24, T.SIZE["label"], pal["dim"], track=0.16, z=0.1)
        val = b.text(nd["value"], x, y - 0.22, 0.62, pal["ink"], z=0.1)
        for o, d in ((card, 0), (top, 3), (lab, 5), (val, 7)):
            b.fade(o, _f(sc, 0.28 + i * 0.46 + d * 0.012, fps), None, 8, 8)
        b.key_scale(card, [(_f(sc, 0.28 + i * 0.46, fps) - 5, (0.94, 0.86, 1)),
                           (_f(sc, 0.28 + i * 0.46, fps) + 9, (1, 1, 1))])
        cards.append((x, y))

    for i in range(n - 1):
        a = (xs[i] + 1.68, y)
        c = (xs[i + 1] - 1.72, y)
        edge = sc.get("edges", [{}] * (n - 1))[i]
        col = pal["accent"] if i == 0 else pal.get("accent2", pal["accent"])
        ar = b.arrow(a, c, 0.055, col, head=0.24, z=0.04)
        b.key_scale(ar, [(_f(sc, 0.40 + i * 0.46, fps), (0.001, 1, 1)),
                         (_f(sc, 0.40 + i * 0.46 + 0.34, fps), (1, 1, 1))])
        if edge.get("label"):
            o = b.text(edge["label"], (a[0] + c[0]) / 2, y + 0.30, T.SIZE["micro"], col, z=0.12)
            b.fade(o, _f(sc, 0.52 + i * 0.46, fps), None, 8, 8)

    note = sc.get("note")
    if note:
        o = b.text(note["text"], 0, -1.55, note.get("size", 0.46), pal["ink"], z=0.2)
        b.fade(o, _f(sc, note.get("at", 1.9), fps), None, 12, 8)
        if note.get("sub"):
            s = b.text(note["sub"], 0, -2.12, T.SIZE["label"], pal["dim"], weight="reg", z=0.2)
            b.fade(s, _f(sc, note.get("at", 1.9) + 0.16, fps), None, 12, 8)


# ---------------------------------------------------------------------- bars
def bars(b, sc, pal, fps):
    """Two or three bars growing from a baseline, with a highlighted gap."""
    items = sc["items"]
    base_y = -2.05
    max_h = 3.15
    vmax = max(it["value"] for it in items) or 1.0
    n = len(items)
    gap = 4.2 if n <= 2 else 3.2
    xs = [(-gap * (n - 1) / 2) + i * gap for i in range(n)]

    axis = b.line((-6.4, base_y), (6.4, base_y), 0.022, pal["dim"], z=0.03)
    b.fade(axis, _f(sc, 0.05, fps), None, 8, 8)

    for i, it in enumerate(items):
        h = max(0.05, max_h * it["value"] / vmax)
        col = pal.get(it.get("color", "accent"), pal["accent"])
        bar = b.bar(xs[i], base_y, 1.5, h, col, z=0.06)
        b.key_scale(bar, [(_f(sc, 0.22 + i * 0.20, fps), (1, 0.001, 1)),
                          (_f(sc, 0.22 + i * 0.20 + 0.55, fps), (1, 1, 1))])
        lab = b.text(it["label"], xs[i], base_y - 0.42, T.SIZE["label"], pal["dim"], track=0.10, z=0.1)
        b.fade(lab, _f(sc, 0.30 + i * 0.20, fps), None, 8, 8)
        v = b.text(it["value_label"], xs[i], base_y + h + 0.42, T.SIZE["number_sm"], pal["ink"], z=0.1)
        b.fade(v, _f(sc, 0.62 + i * 0.20, fps), None, 8, 8)

    gap = sc.get("gap")
    if gap:
        # bracket between the two bar tops: the visual argument of the scene
        tops = [base_y + max(0.05, max_h * it["value"] / vmax) for it in items]
        gx = gap.get("x", 3.0)
        lo, hi = min(tops), max(tops)
        b.fade(b.line((gx - 0.22, lo), (gx + 0.22, lo), 0.03, pal["dim"], z=0.08), _f(sc, gap.get("at", 1.0), fps), None, 6, 6)
        b.fade(b.line((gx - 0.22, hi), (gx + 0.22, hi), 0.03, pal["dim"], z=0.08), _f(sc, gap.get("at", 1.0), fps), None, 6, 6)
        b.fade(b.line((gx, lo), (gx, hi), 0.03, pal["accent"], z=0.08), _f(sc, gap.get("at", 1.0) + 0.12, fps), None, 6, 6)
        lab = b.text(gap.get("label", ""), gx + 0.55, (lo + hi) / 2, T.SIZE["label"], pal["accent"], z=0.1, align="LEFT")
        b.fade(lab, _f(sc, gap.get("at", 1.0) + 0.3, fps), None, 8, 8)

    note = sc.get("note")
    if note:
        o = b.text(note["text"], note.get("x", 0), note.get("y", 2.55), note.get("size", 0.50),
                   pal.get(note.get("color", "accent"), pal["accent"]), z=0.2)
        b.fade(o, _f(sc, note.get("at", 1.3), fps), None, 10, 8)


# ------------------------------------------------------------------- counter
def counter(b, sc, pal, fps):
    """A big number that counts, with blocks stacking up beside it."""
    steps = sc["steps"]                      # [{"value": "€100", "at": 0.2, "label": "deposit"}]
    x_num = -3.4
    for i, st in enumerate(steps):
        end = steps[i + 1]["at"] if i + 1 < len(steps) else _dur(sc) + 1
        o = b.text(st["value"], x_num, 0.55, T.SIZE["number"], pal["ink"], z=0.22)
        b.hide_window(o, _f(sc, st["at"], fps), _f(sc, min(end, _dur(sc)), fps))
        n = b.text(st.get("label", ""), x_num, -0.55, T.SIZE["label"], pal["dim"], track=0.14, z=0.2)
        b.hide_window(n, _f(sc, st["at"], fps), _f(sc, min(end, _dur(sc)), fps))

    caption = sc.get("caption")
    if caption:
        o = b.text(caption, x_num, -1.55, T.SIZE["body"], pal["ink"], weight="reg", z=0.2)
        b.fade(o, _f(sc, sc.get("caption_at", 0.9), fps), None, 12, 8)

    # stacked blocks on the right
    blocks = sc.get("blocks", [])
    bx, by = 3.6, -1.9
    for i, bl in enumerate(blocks):
        h = bl.get("h", 0.62)
        y = by + i * (h + 0.10)
        card = b.rect(bx, y + h / 2, 3.0, h, pal.get(bl.get("color", "panel2"), pal["panel2"]),
                      z=0.05, radius=0.05)
        lab = b.text(bl["label"], bx, y + h / 2, T.SIZE["micro"], pal["ink"], z=0.1)
        at = bl.get("at", 0.4 + i * 0.30)
        for o, d in ((card, 0), (lab, 0.05)):
            b.fade(o, _f(sc, at + d, fps), None, 8, 8)
        b.key_scale(card, [(_f(sc, at, fps) - 4, (0.85, 0.7, 1)), (_f(sc, at, fps) + 8, (1, 1, 1))])


# --------------------------------------------------------------------- photo
def photo(b, sc, pal, fps, asset_dir):
    """A real image, slowly pushed — the 'documentary still' beat."""
    from pathlib import Path
    path = Path(sc["image"])
    if not path.is_absolute():
        path = Path(asset_dir) / path.name
    p = b.photo(path, 0, 0, 17.6, 9.9, z=-0.30, tint=pal["bg_bottom"], tint_k=sc.get("tint", 0.0))
    f0, f1 = _f(sc, 0, fps), _f(sc, _dur(sc), fps)
    d = sc.get("drift", 1.0)
    b.key_scale(p, [(f0, (1.0, 1.0, 1)), (f1, (1.0 + 0.07 * d, 1.0 + 0.07 * d, 1))])
    b.key_loc(p, [(f0, (sc.get("x", 0.0), 0.0, -0.30)),
                  (f1, (sc.get("x", 0.0) - 0.45 * d, 0.12 * d, -0.30))])

    # grade: dark band bottom + accent rule
    band = b.rect(0, -3.15, 17.6, 3.6, pal["bg_bottom"], z=-0.20, alpha=0.86)
    b.fade(band, f0, None, 10, 8, peak=0.86)

    head = sc.get("headline")
    if head:
        o = b.text(head, -7.35, -2.55, sc.get("size", 0.58), pal["ink"], z=0.1, align="LEFT")
        b.fade(o, _f(sc, sc.get("at", 0.55), fps), None, 12, 8)
        b.key_loc(o, [(_f(sc, sc.get("at", 0.55), fps) - 8, (-7.35, -2.78, 0.1)),
                      (_f(sc, sc.get("at", 0.55), fps), (-7.35, -2.55, 0.1))])
        rule = b.rect(-7.35 + 1.3, -1.62, 2.6, 0.045, pal["accent"], z=0.1, radius=0.02)
        b.fade(rule, _f(sc, sc.get("at", 0.55) + 0.18, fps), None, 8, 8)
        b.key_scale(rule, [(_f(sc, sc.get("at", 0.55) + 0.18, fps) - 4, (0.01, 1, 1)),
                           (_f(sc, sc.get("at", 0.55) + 0.18, fps) + 8, (1, 1, 1))])
    sub = sc.get("sub")
    if sub:
        o = b.text(sub, -7.35, -3.30, T.SIZE["micro"], pal["dim"], weight="reg", z=0.1, align="LEFT")
        b.fade(o, _f(sc, sc.get("at", 0.55) + 0.30, fps), None, 12, 8)


# --------------------------------------------------------------------- outro
def outro(b, sc, pal, fps):
    head = b.text(sc["headline"], 0, 0.62, sc.get("size", T.SIZE["headline_sm"]), pal["ink"], z=0.22)
    b.fade(head, _f(sc, 0.10, fps), None, 12, 8)
    b.key_loc(head, [(_f(sc, 0.10, fps) - 8, (0, 0.40, 0.22)), (_f(sc, 0.10, fps), (0, 0.62, 0.22))])

    rule = b.rect(0, 0.02, 3.0, 0.05, pal["accent"], z=0.2, radius=0.02)
    b.fade(rule, _f(sc, 0.34, fps), None, 6, 6)
    b.key_scale(rule, [(_f(sc, 0.34, fps) - 4, (0.01, 1, 1)), (_f(sc, 0.34, fps) + 8, (1, 1, 1))])

    chips = sc.get("chips", [])
    if chips:
        n = len(chips)
        span = 3.5
        for i, c in enumerate(chips):
            x = (-span * (n - 1) / 2) + i * span
            card = b.rect(x, -1.45, 3.0, 1.05, pal["panel"], z=0.05, radius=0.10)
            a = b.text(c["a"], x, -1.22, T.SIZE["label"], pal["accent"], z=0.1)
            d = b.text(c["b"], x, -1.76, T.SIZE["micro"], pal["dim"], weight="reg", z=0.1)
            for o, dd in ((card, 0.0), (a, 0.06), (d, 0.10)):
                b.fade(o, _f(sc, 0.50 + i * 0.16 + dd, fps), None, 8, 8)


BUILDERS = {
    "title": title,
    "flow": flow,
    "bars": bars,
    "counter": counter,
    "photo": photo,
    "outro": outro,
}
