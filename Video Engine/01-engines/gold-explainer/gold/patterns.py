"""GOLD patterns — the scene units of the WWI intro v2 (the reference the user approved as flawless), extracted VERBATIM
from engine/ww1_intro_v2.py and only parameterised (content → arguments). Same drawing code, same order, same numbers.
Proof: projects/ww1/video.py rebuilds the WWI intro from these units and tools/regress.py compares it frame-by-frame
with the original script (must be identical). DO NOT "improve" a pattern without re-running the regression.

Every factory returns a Scene(t0, t1, fn) where fn(t) -> PIL RGBA frame (absolute video time t, like the original).
Times are ABSOLUTE video seconds (take them from the VO word timestamps: tools/words.py).

Units (what each one MEANS → when to use it; see GOLD_PATTERNS.md for the full sentence→unit table):
  checklist_cards  — a list of demands/conditions/requirements being accepted one by one (counter n/N), one refused item
  document_reveal  — the exact wording of a document/clause, words appear in sync with the VO, stamp verdict, rush-in
  map_shot         — ANY map moment: camera keys over the tilted relief map + timed layers (fills, labels, cities,
                     arrows, rings, stamps, headlines, badges, night, ring-wave, panels, legend, path, title slam)
  calendar_flip    — a date, and "N days earlier/later" (pages tear in sequence, −N DAYS counter)
  title_hit        — introducing a person/title + the event that hits them (crack + stamp + flash + shake)
  chain_break      — "not one automatic X" / a chain of actors that breaks → the real cause slams in
  choice_cards     — 3–5 decisions/factors/steps, each lands on its VO word, camera follows, then reveals all
"""
import math, datetime as dt
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import mapkit as M
from mapkit import W, H, P, Cam, lerp_cam
import fxkit as X
from fxkit import clamp, prog, ease_out, ease_io, ease_back, put, text_layer, font

FPS = 30

def _r(x): return round(x, 6)   # derived times (t0+0.2 …) rounded so they equal the literals the gold used — keeps regression exact

class Scene:
    def __init__(self, t0, t1, fn, name=""):
        self.t0, self.t1, self.fn, self.name = t0, t1, fn, name
    def __call__(self, t): return self.fn(t)

# ------------------------------------------------------------------ geography config (replaces the WWI globals)
class Geo:
    """countries: {key: dict(geom='name in world_1914.geojson', color=(r,g,b), label=('TEXT', lon, lat), flag='DE'|None)}
       cities: {'NAME': (lon, lat)}"""
    def __init__(self, countries, cities):
        self.C = countries; self.cities = cities
    def col(self, k): return self.C[k]["color"]
    def wpt(self, name): return P(*self.cities[name])

def cam_at(lon, lat, z, tilt=28, rot=0.0):
    x, y = P(lon, lat); return Cam(x, y, z, rot, tilt)

def keys_cam(t, keys):
    """keys: [(time, Cam, ease)] piecewise"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, c0, _), (t1, c1, e) in zip(keys, keys[1:]):
        if t <= t1: return lerp_cam(c0, c1, e(prog(t, t0, t1)))
    return keys[-1][1]

# ------------------------------------------------------------------ shared overlay widgets (verbatim)
def map_label(ov, cam, geo, nm, alpha=1.0, size=None, sub=None, lift=0, flag=True):
    if alpha <= 0: return
    txt, lo, la = geo.C[nm]["label"]; x, y = cam.fwd(*P(lo, la)); y -= lift
    sz = size or int(clamp(46*math.sqrt(cam.z/0.6), 40, 80))
    M.label(ov, txt, (x, y), size=sz, alpha=alpha, sub=sub)
    if flag and geo.C[nm].get("flag"):
        f = X.flag(geo.C[nm]["flag"], int(sz*1.05), int(sz*0.7))
        tw = ImageDraw.Draw(Image.new("L", (4, 4))).textlength(txt, font=font("BebasNeue-Regular.ttf", sz))
        put(ov, f, x - tw/2 - sz*0.75, y, alpha=alpha, shadow=0.5, sh_off=(3, 5), sh_blur=5)

def city(ov, cam, geo, name, alpha=1.0, color=(255, 236, 170), pulse=0.0, size=40, side="r", sub=None):
    if alpha <= 0: return
    x, y = cam.fwd(*geo.wpt(name))
    lay = Image.new("RGBA", ov.size, (0, 0, 0, 0)); M.pin(lay, (x, y), color, r=9, pulse=pulse)
    off = 22 if side == "r" else -22
    M.label(lay, name, (x + off, y), size=size, anchor="lm" if side == "r" else "rm", stroke=4, color=(255, 250, 238), sub=None)
    if sub: M.label(lay, sub, (x + off, y + size*0.8), size=int(size*0.62), anchor="lm" if side == "r" else "rm", stroke=3, color=(255, 214, 120), fnt="Oswald-Variable.ttf")
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v*alpha)))
    ov.alpha_composite(lay)

def headline(ov, t, t_in, date, text, t_out=None, y=86, accent=(214, 40, 40)):
    """contextual headline bar: gold date + full sentence (never a lone abstract word)"""
    p = ease_out(prog(t, t_in, t_in + 0.35))
    if t_out is not None: p *= 1 - ease_io(prog(t, t_out - 0.25, t_out))
    if p <= 0: return
    dl = text_layer(date, "BebasNeue-Regular.ttf", 50, fill=(255, 206, 96)) if date else None
    tl = text_layer(text, "BebasNeue-Regular.ttf", 66, fill=(255, 255, 255))
    w = tl.width + (dl.width + 30 if dl else 0) + 60; h = 96
    bar = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(bar)
    d.rounded_rectangle([0, 0, w-1, h-1], 14, fill=(14, 10, 12, 215)); d.rectangle([0, 0, 12, h], fill=(*accent, 255))
    x = 36
    if dl: bar.alpha_composite(dl, (x, (h - dl.height)//2 + 2)); x += dl.width + 18; d.line([(x - 8, 22), (x - 8, h - 22)], fill=(255, 206, 96, 180), width=3); x += 10
    bar.alpha_composite(tl, (x, (h - tl.height)//2))
    put(ov, bar, W/2, y - (1 - p)*140, alpha=p, shadow=0.6)

def world_circle(cam, c, r, n=90):
    a = np.linspace(0, 2*np.pi, n); xs = c[0] + r*np.cos(a); ys = c[1] + r*np.sin(a)
    sx, sy = cam.fwd(xs, ys); return list(zip(sx, sy))

def stamp_at(ov, img, x, y, t, t0, dur=0.14):
    if t < t0: return
    p = prog(t, t0, t0 + dur); sc = 2.3 - 1.3*ease_out(p)
    put(ov, img, x, y, alpha=min(1, p*2.5), scale=sc, shadow=0.5)

def map_frame(cam, fills, lifts, night=0.0):
    img, _ = M.render_map(cam, fills, lifts, night=night)
    return img.convert("RGBA")

# ================================================================== 1. CHECKLIST CARDS
def checklist_cards(t0, t1, title, subtitle, items, ticks, flagged=None, counter_label="ACCEPTED", counter_t=None, note=None,
                    stage=dict(inner=(150, 30, 26), outer=(22, 5, 6), smoke_col=(240, 110, 60), smoke_amt=0.4), rush_to=None, cw=320, ch=250):
    """items: list of short strings (≤ 10); ticks: [(item_index, time)]; flagged: (item_index, time) → pulsing red frame + '?';
    rush_to: item index the camera rushes into during the last 0.65 s (the next scene starts INSIDE it)."""
    n = len(items); cols = min(5, n)
    def _card(i):
        c = X.paper_card(cw, ch); d = ImageDraw.Draw(c)
        d.text((22, 12), f"{i+1:02d}", font=font("BebasNeue-Regular.ttf", 64), fill=(170, 30, 30))
        for k, ln in enumerate(X.wrap(items[i], "Oswald-Variable.ttf", 29, cw - 44)):
            d.text((22, 96 + k*36), ln, font=font("Oswald-Variable.ttf", 29), fill=(40, 28, 20))
        return c
    CARDS = [_card(i) for i in range(n)]
    rows = (n + cols - 1)//cols; y0 = 585 - (rows - 1)*145          # 2 rows → 440 (the WWI layout); 1 row → centred
    XY = [(960 + (i % cols - (cols - 1)/2)*350, y0 + (i//cols)*290) for i in range(n)]
    CHK = X.check_icon(96)
    TT = title_layer = text_layer(title, "BebasNeue-Regular.ttf", 84, fill=(255, 244, 222))
    ST = text_layer(subtitle, "Oswald-Variable.ttf", 36, fill=(255, 206, 96))
    ct = counter_t if counter_t is not None else t0 + 0.3
    def fn(t):
        img = X.stage(t, **stage)
        hp = ease_out(prog(t, _r(t0 + 0.05), _r(t0 + 0.5)))
        put(img, text_layer(title, "BebasNeue-Regular.ttf", 84, fill=(255, 244, 222)), W/2, 120 - (1-hp)*60, alpha=hp)
        put(img, text_layer(subtitle, "Oswald-Variable.ttf", 36, fill=(255, 206, 96)), W/2, 196, alpha=prog(t, _r(t0 + 0.3), _r(t0 + 0.7)), shadow=0.4)
        n_acc = 0
        for i in range(n):
            ti = t0 + 0.12 + i*0.06; p = prog(t, ti, ti + 0.45)
            if p <= 0: continue
            x, y = XY[i]; e = ease_back(p)
            rot = (1 - e)*(8 if i % 2 else -8) + (0.8 if i % 3 == 0 else -0.6)
            put(img, CARDS[i], x, y + (1 - e)*260, alpha=min(1, p*2), rot=rot, shadow=0.55)
            if flagged and i == flagged[0] and t > flagged[1]:
                pulse = 0.5 + 0.5*math.sin((t - flagged[1])*14)
                fr = Image.new("RGBA", (cw + 24, ch + 24), (0, 0, 0, 0))
                ImageDraw.Draw(fr).rounded_rectangle([2, 2, cw + 21, ch + 21], 22, outline=(255, 50, 40, int(160 + 95*pulse)), width=8)
                put(img, fr, x, y, shadow=0)
                put(img, text_layer("?", "BebasNeue-Regular.ttf", 120, fill=(230, 40, 36)), x + cw/2 - 40, y - ch/2 + 50, shadow=0.4)
        for k, (i, tk) in enumerate(ticks):
            if t >= tk:
                n_acc += 1; p = prog(t, tk, tk + 0.18); x, y = XY[i]
                put(img, CHK, x + cw/2 - 44, y - ch/2 + 44, scale=0.2 + 0.8*ease_back(p), shadow=0.5)
        if t > ct:
            pn = Image.new("RGBA", (700, 120), (0, 0, 0, 0)); dp = ImageDraw.Draw(pn)
            dp.rounded_rectangle([0, 0, 699, 119], 20, fill=(10, 24, 14, 210), outline=(90, 220, 130, 255), width=3)
            dp.text((40, 60), counter_label, font=font("BebasNeue-Regular.ttf", 64), fill=(220, 245, 226), anchor="lm")
            dp.text((660, 60), f"{n_acc}/{n}", font=font("BebasNeue-Regular.ttf", 100), fill=(90, 230, 130), anchor="rm")
            put(img, pn, W/2, 920, alpha=prog(t, ct, ct + 0.3), shadow=0.5)
            if note and n_acc == len(ticks): put(img, text_layer(note, "Oswald-Variable.ttf", 30, fill=(255, 230, 200)), W/2, 1012, alpha=prog(t, ticks[-1][1], ticks[-1][1] + .3), shadow=.4)
        X.dust(img, t)
        z = 1.0 + 0.05*ease_io(prog(t, t0, t1 - 0.7)); cx, cy = 0.5, 0.5
        q = prog(t, _r(t1 - 0.65), t1) if rush_to is not None else 0
        if q > 0:
            e = q**2.2; z = z*(1 - e) + 3.2*e; cx = 0.5 + (XY[rush_to][0]/W - 0.5)*ease_io(q*1.4); cy = 0.5 + (XY[rush_to][1]/H - 0.5)*ease_io(q*1.4)
        out = X.cam2d(img, z=z, cx=cx, cy=cy, rot=0.6 - 1.0*prog(t, t0, t1))
        if q > 0.4: out = X.zoom_blur(out.convert("RGB"), (q - 0.4)*1.6).convert("RGBA")
        return out
    return Scene(t0, t1, fn, "checklist_cards")

# ================================================================== 2. DOCUMENT REVEAL
def document_reveal(t0, t1, heading, words, lines, caption, stamp_text, stamp_t, stamp_xy=(1480, 300),
                    sil_geom=None, sil_color=(74, 160, 236), sil_label=None, magnifier=None, rush_t=None,
                    stage=dict(inner=(128, 22, 30), outer=(22, 4, 8), smoke_col=(200, 90, 70), smoke_amt=0.3, seed=6), dust_seed=12):
    """words: [(word, time)] appear in sync with the VO; lines: [[word idx...], ...]; sil_geom: geojson name for a silhouette
    medallion on the document; magnifier: (t_a, t_b) sweep; sil_label: (text, time); rush_t: camera rushes into the silhouette."""
    DOC_W, DOC_H = 1300, 640
    DOC = X.paper_card(DOC_W, DOC_H, tint=(240, 230, 204))
    ImageDraw.Draw(DOC).text((60, 34), heading, font=font("BebasNeue-Regular.ttf", 96), fill=(170, 30, 30))
    ImageDraw.Draw(DOC).line([(60, 150), (740, 150)], fill=(170, 30, 30), width=4)
    SIL = None
    if sil_geom:
        _p = M._polys(M.GEOM[sil_geom]); SIL = X.silhouette([list(zip(*p.exterior.xy)) for p in _p], 330, fill=sil_color)
    STAMP = X.stamp(stamp_text, 150, rot=-11)
    MAG = X.icon("magnifier", 200, col=(40, 30, 24))
    HITS = [(stamp_t, 1.0)]
    def fn(t):
        img = X.stage(t, **stage)
        doc = DOC.copy(); d = ImageDraw.Draw(doc)
        f = font("Oswald-Variable.ttf", 60)
        for li, idxs in enumerate(lines):
            x = 60
            for wi in idxs:
                w_, tw = words[wi]; p = prog(t, tw, tw + 0.22)
                col = tuple(int(a_ + (b_ - a_)*ease_out(p)) for a_, b_ in zip((196, 184, 160), (34, 24, 18)))
                d.text((x, 190 + li*112 - ease_out(p)*4*(1 - p)), w_, font=f, fill=col)
                x += d.textlength(w_ + " ", font=f)
        sil_c = (1010, 400)
        if SIL is not None:
            doc.alpha_composite(SIL, (sil_c[0] - 165, sil_c[1] - 165))
            if magnifier and t > magnifier[0]:
                p = ease_io(prog(t, magnifier[0], magnifier[1]))
                mx = sil_c[0] - 40 + math.sin(p*3.0)*60; my = sil_c[1] - 30 + p*40
                doc.alpha_composite(MAG, (int(mx - 70), int(my - 70)))
            if sil_label and t > sil_label[1]:
                ImageDraw.Draw(doc).text((sil_c[0], 600), sil_label[0], font=font("BebasNeue-Regular.ttf", 44), fill=(30, 70, 140), anchor="mm")
        put(img, doc, W/2, 560, shadow=0.6, sh_blur=18)
        put(img, text_layer(caption, "Oswald-Variable.ttf", 36, fill=(255, 230, 196)), W/2, 940, alpha=prog(t, _r(t0 + 0.2), _r(t0 + 0.6)), shadow=.5)
        stamp_at(img, STAMP, stamp_xy[0], stamp_xy[1], t, stamp_t)
        X.dust(img, t, seed=dust_seed)
        z = 1.25 - 0.25*ease_out(prog(t, t0, _r(t0 + 0.4))) + 0.06*ease_io(prog(t, _r(t0 + 0.4), _r(t1 - 0.6))); cx, cy = 0.5, 0.5
        q = prog(t, rush_t, t1) if rush_t is not None else 0
        if q > 0:
            sx, sy = (W/2 - DOC_W/2 + sil_c[0])/W, (560 - DOC_H/2 + sil_c[1])/H
            e = q**2.4; z = z*(1 - e) + 7.0*e; cx = 0.5 + (sx - 0.5)*ease_io(q*1.3); cy = 0.5 + (sy - 0.5)*ease_io(q*1.3)
        out = X.cam2d(img, z=z, cx=cx, cy=cy, rot=-0.5 + 0.8*prog(t, t0, t1), shake=X.shake_at(t, HITS, 26))
        out = X.flash(out, 0.45*(1 - prog(t, stamp_t, stamp_t + 0.25)) if t >= stamp_t else 0, col=(255, 60, 40))
        if q > 0.35: out = X.zoom_blur(out.convert("RGB"), (q - 0.35)*1.4).convert("RGBA")
        return out
    return Scene(t0, t1, fn, "document_reveal")

# ================================================================== 3. MAP SHOT (+ layer vocabulary)
class Ctx:   # what layers see each frame
    def __init__(self, t, cam, geo, lifts, night, state): self.t, self.cam, self.geo, self.lifts, self.night, self.s = t, cam, geo, lifts, night, state

class Layer:
    def lift(self, t, lifts, state): pass      # modify lifts BEFORE the map renders
    def fill(self, t, fills): pass             # modify fills BEFORE the map renders
    def draw(self, ov, c): pass                # draw AFTER the map renders (order = list order)

class FillIn(Layer):
    """country fades in to its colour at time t (fade s)"""
    def __init__(self, key, t, fade=0.3, color=None): self.k, self.t0, self.fd, self.col = key, t, fade, color
    def fill(self, t, fills):
        if self.t0 is None: fills[self.k] = (self.col or self._geo.col(self.k), 1)
        elif t > self.t0: fills[self.k] = (self.col or self._geo.col(self.k), ease_io(prog(t, self.t0, self.t0 + self.fd)))
class FillFlash(Layer):
    """country flashes a colour for a moment (a hit on it)"""
    def __init__(self, key, t, dur=0.35, color=(255, 246, 210)): self.k, self.t0, self.d, self.col = key, t, dur, color
    def fill(self, t, fills):
        if self.t0 < t < self.t0 + self.d: fills[self.k] = (self.col, 1)
class LiftFn(Layer):
    """lifts[key] computed by fn(t) (return None = no lift entry) — e.g. pop: lambda t: 4 + 10*ease_back(prog(t, T, T+.45)) if t > T else None"""
    def __init__(self, key, fn): self.k, self.f = key, fn
    def lift(self, t, lifts, state):
        v = self.f(t)
        if v is not None: lifts[self.k] = v
class Label(Layer):
    """country label (+ flag) with alpha = alpha_fn(t); lift follows the country's lift unless lift given"""
    def __init__(self, key, alpha_fn, size=None, lift=None, flag=True, cond=None):
        self.k, self.a, self.size, self.lft, self.flag, self.cond = key, alpha_fn, size, lift, flag, cond
    def draw(self, ov, c):
        if self.cond and not self.cond(c.t): return
        lift = self.lft(c.t) if callable(self.lft) else (self.lft if self.lft is not None else c.lifts.get(self.k, 0))
        map_label(ov, c.cam, c.geo, self.k, alpha=self.a(c.t), size=self.size, lift=lift, flag=self.flag)
class City(Layer):
    def __init__(self, name, alpha_fn, cond=None, **kw): self.n, self.a, self.cond, self.kw = name, alpha_fn, cond, kw
    def draw(self, ov, c):
        if self.cond and not self.cond(c.t): return
        kw = {k: (v(c.t) if callable(v) else v) for k, v in self.kw.items()}
        city(ov, c.cam, c.geo, self.n, alpha=self.a(c.t), **kw)
class Arrow(Layer):
    """arc arrow between two cities (or [lon,lat]) drawn over [ta, tb]; alpha_fn for fade-out; cond limits its life"""
    def __init__(self, a, b, ta, tb, bend=0.3, color=(255, 64, 52), width=18, head=40, alpha_fn=None, cond=None, outline=None):
        self.a, self.b, self.ta, self.tb, self.bend, self.col, self.w, self.hd, self.af, self.cond, self.ol = a, b, ta, tb, bend, color, width, head, alpha_fn, cond, outline
    def _pt(self, geo, x): return geo.wpt(x) if isinstance(x, str) else P(*x)
    def draw(self, ov, c):
        p = prog(c.t, self.ta, self.tb)
        if p > 0 and (self.cond is None or self.cond(c.t)):
            kw = dict(color=self.col, width=self.w, head=self.hd)
            if self.af is not None: kw["alpha"] = self.af(c.t)
            if self.ol is not None: kw["outline"] = self.ol
            M.draw_arrow(ov, M.arc_points(c.cam, self._pt(c.geo, self.a), self._pt(c.geo, self.b), self.bend, t1=ease_io(p)), **kw)
class HitRings(Layer):
    """3 expanding rings + optional stamp at a city when it is hit"""
    def __init__(self, city_name, t, stamp=None, stamp_off=(260, 60), color=(255, 90, 60)):
        self.c, self.t0, self.st, self.off, self.col = city_name, t, X.stamp(stamp, 120, rot=-8) if stamp else None, stamp_off, color
    def draw(self, ov, c):
        if c.t > self.t0:
            bx, by = c.cam.fwd(*c.geo.wpt(self.c)); q = prog(c.t, self.t0, self.t0 + 0.9)
            for k in range(3): M.ring(ov, (bx, by), 20 + (q*1.3 - k*0.18)*300, self.col, width=8, alpha=(1 - q)*(1 if q*1.3 - k*0.18 > 0 else 0))
            if self.st is not None: stamp_at(ov, self.st, bx + self.off[0], by + self.off[1], c.t, self.t0)
class Headline(Layer):
    def __init__(self, t_in, date, text, t_out=None, y=86, accent=(214, 40, 40), cond=None): self.a = (t_in, date, text, t_out, y, accent); self.cond = cond
    def draw(self, ov, c):
        if self.cond and not self.cond(c.t): return
        t_in, date, text, t_out, y, accent = self.a; headline(ov, c.t, t_in, date, text, t_out=t_out, y=y, accent=accent)
class BreakingBadge(Layer):
    """a status badge on a country ('NEUTRAL', 'SAFE', 'LEGAL') that snaps in two at t_break"""
    def __init__(self, lonlat, text, t_in, t_break, lift_key=None, y_off=70, cond=None):
        self.ll, self.ti, self.tb, self.lk, self.yo, self.cond = lonlat, t_in, t_break, lift_key, y_off, cond
        T = text_layer(text, "BebasNeue-Regular.ttf", 64, fill=(20, 20, 24)); w, h = T.width + 40, T.height + 10
        b = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(b).rounded_rectangle([0, 0, w-1, h-1], 12, fill=(250, 248, 240, 245), outline=(20, 20, 24, 255), width=4)
        b.alpha_composite(T, (20, 5)); self.NB = b
    def draw(self, ov, c):
        if self.cond and not self.cond(c.t): return
        NB = self.NB; t = c.t
        bx, by = c.cam.fwd(*P(*self.ll)); by -= c.lifts.get(self.lk, 0) - self.yo
        if t < self.tb: put(ov, NB, bx, by, alpha=prog(t, self.ti, self.ti + .3), shadow=.5)
        else:
            q = prog(t, self.tb, self.tb + 0.9); hw = NB.width//2
            L_ = NB.crop((0, 0, hw, NB.height)); R_ = NB.crop((hw, 0, NB.width, NB.height))
            put(ov, L_, bx - hw/2 - q*60, by + q*q*220, alpha=1 - q, rot=q*25, shadow=.4)
            put(ov, R_, bx + hw/2 + q*60, by + q*q*240, alpha=1 - q, rot=-q*30, shadow=.4)
class NightGlow(Layer):
    """city lights when the map is in night mode"""
    def __init__(self, names, cond=None): self.names, self.cond = names, cond
    def draw(self, ov, c):
        if self.cond and not self.cond(c.t): return
        if c.night > 0.05:
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(gl)
            for nm in self.names:
                x, y = c.cam.fwd(*c.geo.wpt(nm))
                for r_, a_ in [(30, 40), (14, 120), (6, 255)]: d.ellipse([x - r_, y - r_, x + r_, y + r_], fill=(255, 210, 120, int(a_*c.night)))
            ov.alpha_composite(gl.filter(ImageFilter.GaussianBlur(3)))
class RingWave(Layer):
    """a shock wave from a city: countries rise as it passes (lift) + 3 rings drawn; grow over [ta, tb], settle until t_end"""
    def __init__(self, city_name, ta, tb, t_end, centers, r_max=1900, cond_draw=None, draw_here=True):
        self.c, self.ta, self.tb, self.te, self.cent, self.rm, self.cd, self.here = city_name, ta, tb, t_end, centers, r_max, cond_draw, draw_here
    def drawer(self, cond=None):
        """a separate handle to draw the rings at a later position in the layer list (lift must happen before the map)"""
        rw = self
        class _D(Layer):
            def draw(self, ov, c):
                if cond is None or cond(c.t): rw._draw(ov, c)
        return _D()
    def lift(self, t, lifts, state):
        state["ring_r"] = None
        if t > self.ta:
            ring_r = self.rm*ease_io(prog(t, self.ta, self.tb)); state["ring_r"] = ring_r
            sc = self._geo.wpt(self.c)
            for nm, cxy in self.cent:
                dd = math.dist(sc, P(*cxy)); lifts[nm] = max(lifts.get(nm, 0), 14*clamp((ring_r - dd)/300) * (1 - 0.5*prog(t, self.tb, self.te)))
    def draw(self, ov, c):
        if not self.here: return
        if self.cd and not self.cd(c.t): return
        self._draw(ov, c)
    def _draw(self, ov, c):
        ring_r = c.s.get("ring_r")
        if ring_r is not None and ring_r < self.rm - 10:
            cxy = c.geo.wpt(self.c); q = prog(c.t, self.ta, self.tb)
            for k in range(3):
                rr = ring_r - k*120
                if rr > 10: M.line_blend(ov, world_circle(c.cam, cxy, rr), (255, 120, 60, int(255*(1 - q)*(1 - k*0.3))), 8 - k*2)
class CounterPanel(Layer):
    """big counting number panel (e.g. 37 DAYS): counts over [ca, cb], visible alpha_fn"""
    def __init__(self, value, unit, sub, ca, cb, alpha_fn, xy=(300, 250), cond=None):
        self.v, self.u, self.sub, self.ca, self.cb, self.a, self.xy, self.cond = value, unit, sub, ca, cb, alpha_fn, xy, cond
    def draw(self, ov, c):
        if self.cond and not self.cond(c.t): return
        cp = prog(c.t, self.ca, self.cb); n = int(round(self.v*ease_out(cp))); a = self.a(c.t)
        panel = Image.new("RGBA", (470, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(panel)
        d.rounded_rectangle([0, 0, 469, 329], 20, fill=(12, 10, 14, 200)); d.rectangle([0, 0, 469, 10], fill=(214, 40, 40))
        num = X.gradient_fill(text_layer(str(n), "BebasNeue-Regular.ttf", 210, fill="white"), (255, 226, 130), (230, 120, 40))
        panel.alpha_composite(num, (40, 10)); d.text((250, 70), self.u, font=font("BebasNeue-Regular.ttf", 96), fill=(255, 255, 255))
        d.text((235, 290), self.sub, font=font("Oswald-Variable.ttf", 32), fill=(255, 220, 170), anchor="mm")
        put(ov, panel, self.xy[0], self.xy[1], alpha=a, shadow=.6)
        c.s["panel_alpha"] = a
class Legend(Layer):
    """colour legend panel bottom-right. rows: [([colors], TITLE, sub)]"""
    def __init__(self, t0, title, rows, alpha_fn): self.t0, self.title, self.rows, self.a = t0, title, rows, alpha_fn
    def draw(self, ov, c):
        if c.t <= self.t0: return
        p = ease_out(prog(c.t, self.t0, self.t0 + .4))*self.a(c.t)
        if p <= 0: return
        rows = self.rows; pw, ph = 600, 60 + len(rows)*82
        pn = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(pn)
        d.rounded_rectangle([0, 0, pw-1, ph-1], 20, fill=(12, 10, 14, 205))
        d.text((30, 18), self.title, font=font("BebasNeue-Regular.ttf", 40), fill=(255, 206, 96))
        for i, (cols, title, sub) in enumerate(rows):
            y = 70 + i*82
            for k, cc in enumerate(cols): d.rounded_rectangle([30 + k*30, y + 8, 30 + k*30 + 26, y + 56], 6, fill=cc, outline=(255, 255, 255), width=2)
            d.text((170, y), title, font=font("BebasNeue-Regular.ttf", 44), fill="white")
            d.text((170, y + 44), sub, font=font("Oswald-Variable.ttf", 24), fill=(220, 214, 200))
        put(ov, pn, W - pw/2 - 50 + (1 - p)*120, H - ph/2 - 50, alpha=p, shadow=.6)
class QuestionBar(Layer):
    """two-tone question bar at the top ('SO WHAT CHANGED AT ' + 'EACH STEP?')"""
    def __init__(self, white, gold, t_in, t_out): self.w, self.g, self.ti, self.to = white, gold, t_in, t_out
    def draw(self, ov, c):
        t = c.t
        if t < self.to:
            q = text_layer(self.w, "BebasNeue-Regular.ttf", 92, fill=(255, 255, 255))
            q2 = text_layer(self.g, "BebasNeue-Regular.ttf", 92, fill=(255, 206, 96))
            a = prog(t, self.ti, self.ti + 0.3)*(1 - prog(t, self.to - 0.3, self.to))
            bw = q.width + q2.width + 40
            bar = Image.new("RGBA", (bw, 130), (0, 0, 0, 0)); ImageDraw.Draw(bar).rounded_rectangle([0, 0, bw - 1, 129], 18, fill=(12, 10, 14, 205))
            bar.alpha_composite(q, (20, 4)); bar.alpha_composite(q2, (20 + q.width - 10, 4))
            put(ov, bar, W/2, 130, alpha=a, shadow=.6)
class PathOfSteps(Layer):
    """numbered glowing path through cities = the chain of decisions/steps; draws over [ta, tb], fades over [fa, fb]"""
    def __init__(self, cities, texts, offsets, ta, tb, fa, fb): self.cs, self.tx, self.off, self.ta, self.tb, self.fa, self.fb = cities, texts, offsets, ta, tb, fa, fb
    def draw(self, ov, c):
        p = prog(c.t, self.ta, self.tb)
        if p <= 0: return
        cam = c.cam; wpt = c.geo.wpt; PATH = self.cs
        pts = []
        for a_, b_ in zip(PATH, PATH[1:]):
            A, B = wpt(a_), wpt(b_)
            for s in np.linspace(0, 1, 20): pts.append((A[0] + (B[0] - A[0])*s, A[1] + (B[1] - A[1])*s))
        n = max(2, int(len(pts)*p)); sx, sy = cam.fwd(np.array([q[0] for q in pts[:n]]), np.array([q[1] for q in pts[:n]]))
        fade = 1 - prog(c.t, self.fa, self.fb)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.line(list(zip(sx, sy)), fill=(255, 214, 110, int(255*fade)), width=7, joint="curve")
        g = lay.filter(ImageFilter.GaussianBlur(8)); ov.alpha_composite(g); ov.alpha_composite(lay)
        bl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(bl)
        for k, nm in enumerate(PATH):
            if p*(len(PATH) - 1) >= k - 0.01:
                x, y = cam.fwd(*wpt(nm))
                d2.ellipse([x - 24, y - 24, x + 24, y + 24], fill=(20, 14, 10, 235), outline=(255, 214, 110, 255), width=4)
                d2.text((x, y), str(k + 1), font=font("BebasNeue-Regular.ttf", 36), fill=(255, 230, 160), anchor="mm")
                lx, ly, anc = self.off[k]
                d2.text((x + lx, y + ly), self.tx[k], font=font("BebasNeue-Regular.ttf", 36), fill=(255, 248, 230), anchor=anc, stroke_width=4, stroke_fill=(16, 10, 8))
        if fade < 1: bl.putalpha(bl.getchannel("A").point(lambda v: int(v*fade)))
        ov.alpha_composite(bl)
class GrowCircle(Layer):
    """'a regional crisis' circle that then grows to the whole world. alpha over [aa, ab]→ fade [fa, fb]; grow [ga, gb]"""
    def __init__(self, lonlat, label, aa, ab, fa, fb, ga, gb, r0=210, r1=2200, label_until_r=600):
        self.ll, self.lb, self.aa, self.ab, self.fa, self.fb, self.ga, self.gb, self.r0, self.r1, self.lr = lonlat, label, aa, ab, fa, fb, ga, gb, r0, r1, label_until_r
    def draw(self, ov, c):
        t = c.t
        if t > self.aa:
            r = self.r0 + self.r1*ease_io(prog(t, self.ga, self.gb))
            a = prog(t, self.aa, self.ab)*(1 - prog(t, self.fa, self.fb))
            cc = P(*self.ll)
            if a > 0: M.line_blend(ov, world_circle(c.cam, cc, r), (255, 90, 60, int(255*a)), 8)
            x, y = c.cam.fwd(cc[0], cc[1] + r)
            if r < self.lr: M.label(ov, self.lb, (x, y + 40), size=54, color=(255, 200, 170), alpha=a)
class TitleSlam(Layer):
    """the film title slams in over a darkened smoky map (kicker above, line below)"""
    def __init__(self, t, title_layer, kicker, line, seed=30):
        self.t0, self.T, self.k, self.l, self.seed = t, title_layer, kicker, line, seed
    def draw(self, ov, c):
        t = c.t
        if t > self.t0:
            p = prog(t, self.t0, self.t0 + .2)
            dark = Image.new("RGBA", (W, H), (6, 4, 4, int(150*ease_io(prog(t, self.t0, self.t0 + .5))))); ov.alpha_composite(dark)
            sm = X.stage(t, inner=(0, 0, 0), outer=(0, 0, 0), smoke_col=(255, 200, 150), smoke_amt=0.25, seed=self.seed)
            sm.putalpha(Image.fromarray((np.asarray(sm.convert("L")).astype(np.float32)*1.0).astype(np.uint8))); ov.alpha_composite(sm)
            put(ov, text_layer(self.k, "Oswald-Variable.ttf", 50, fill=(255, 238, 214), track=4), W/2, 380, alpha=prog(t, self.t0 + .2, self.t0 + .6), shadow=.6)
            put(ov, self.T, W/2, 560, scale=1.6 - 0.6*ease_out(p), alpha=min(1, p*3), shadow=.8, sh_blur=20)
            put(ov, text_layer(self.l, "PlayfairDisplay-Variable.ttf", 46, fill=(240, 228, 206)), W/2, 740, alpha=prog(t, self.t0 + .6, self.t0 + 1.1), shadow=.6)
class Custom(Layer):
    """escape hatch: fn(ov, ctx) draws anything (keep it in the project file, promote to a Layer when reused twice)"""
    def __init__(self, fn): self.f = fn
    def draw(self, ov, c): self.f(ov, c)

def map_shot(t0, t1, geo, camkeys, layers, base_fills=None, night_fn=None, whip_cam=False, post=None):
    """camkeys: [(time, cam_at(lon, lat, zoom, tilt, rot), ease)]; base_fills: {key: color} always on (insertion order kept);
    layers: list of Layer objects (fills/lifts first, then drawing in list order);
    night_fn(t) → 0..1 map night; whip_cam: motion-blur when the camera moves fast (continuous map journeys);
    post: dict(z=(a, b, amount) zoom drift, hits=[(t, amp)], shake_amp=22, flash=[(t, a, dur, col)], fade_black=(a, b)) → cam2d after."""
    for L in layers: L._geo = geo
    def fn(t):
        cam = keys_cam(t, camkeys)
        fills = {k: (c, 1) for k, c in (base_fills or {}).items()}
        for L in layers: L.fill(t, fills)
        night = night_fn(t) if night_fn else 0.0
        lifts = {}; state = {}
        for L in layers: L.lift(t, lifts, state)
        img = map_frame(cam, fills, lifts, night=night)
        if whip_cam:
            cp = keys_cam(t - 1/FPS, camkeys); px, py = cp.fwd(cam.cx, cam.cy); vx = W/2 - px
            amt = clamp((abs(vx) - 25)/150)
            if amt > 0.02: img = X.whip(img, amt*0.8, 1 if vx > 0 else -1).convert("RGBA")
        ov = img; c = Ctx(t, cam, geo, lifts, night, state)
        for L in layers: L.draw(ov, c)
        if post is None: return ov
        z = 1.0
        if post.get("z"): a, b, amt = post["z"]; z = 1 + amt*prog(t, a, b)
        kw = dict(shake=X.shake_at(t, post.get("hits", []), post.get("shake_amp", 22)))
        out = X.cam2d(ov, z=z, **kw) if post.get("z") else X.cam2d(ov, **kw)
        for (ft, fa, fd, fc) in post.get("flash", []):
            if t > ft: out = X.flash(out, fa*(1 - prog(t, ft, ft + fd)), fc) if fc is not None else X.flash(out, fa*(1 - prog(t, ft, ft + fd)))
        if post.get("fade_black") and t > post["fade_black"][0]:
            a, b = post["fade_black"]; out = Image.blend(out.convert("RGB"), Image.new("RGB", (W, H), (0, 0, 0)), prog(t, a, b)).convert("RGBA")
        return out
    return Scene(t0, t1, fn, "map_shot")

# ================================================================== 4. CALENDAR FLIP
def calendar_flip(t0, t1, date, flip_days, flip_a, flip_b, before_texts, flip_header, drop_dur=0.32, direction=-1,
                  stage=dict(inner=(14, 104, 122), outer=(2, 16, 24), smoke_col=(90, 200, 210), smoke_amt=0.3, cx=0.45, seed=8)):
    """date: datetime.date shown first (drops in); pages tear for flip_days over [flip_a, flip_b] (direction −1 = backwards);
    before_texts: [(text, kind 'title'|'line', y, t)] on the right before the flip; flip_header shown with the −N DAYS counter."""
    def cal_page(d):
        pg = X.paper_card(560, 660, tint=(246, 240, 228), r=16); dr = ImageDraw.Draw(pg)
        dr.rounded_rectangle([0, 0, 559, 150], 16, fill=(196, 30, 36)); dr.rectangle([0, 120, 559, 150], fill=(196, 30, 36))
        dr.text((280, 76), d.strftime("%B %Y").upper(), font=font("BebasNeue-Regular.ttf", 92), fill="white", anchor="mm")
        dr.text((280, 380), str(d.day), font=font("BebasNeue-Regular.ttf", 400), fill=(30, 22, 18), anchor="mm")
        dr.text((280, 600), d.strftime("%A").upper(), font=font("Oswald-Variable.ttf", 50), fill=(120, 30, 30), anchor="mm")
        for x in (120, 440): dr.ellipse([x - 16, -10, x + 16, 22], fill=(60, 50, 44))
        return pg
    _pages = {}
    def page(d):
        if d not in _pages: _pages[d] = cal_page(d)
        return _pages[d]
    HITS = [(t0 + drop_dur, 0.5)]
    sgn = 1 if direction < 0 else -1
    def fn(t):
        img = X.stage(t, **stage)
        p_drop = prog(t, t0, t0 + drop_dur); y = -500 + (560 + 500)*ease_back(p_drop, 1.2) if p_drop < 1 else 560
        fp = prog(t, flip_a, flip_b)
        if fp <= 0:
            put(img, page(date), 820, y, shadow=0.6, sh_blur=20, rot=-2)
        else:
            n = flip_days; k = min(n, int(fp*n)); frac = fp*n - k
            cur = date - sgn*dt.timedelta(days=k); nxt = date - sgn*dt.timedelta(days=min(n, k + 1))
            put(img, page(nxt if k < n else cur), 820, 560, shadow=0.6, sh_blur=20, rot=-2)
            if k < n:
                pg = page(cur); sh = max(10, int(pg.height*(1 - frac)))
                fl = pg.resize((pg.width, sh)); fl = Image.fromarray((np.asarray(fl).astype(np.float32)*np.array([1 - .45*frac]*3 + [1])).astype(np.uint8))
                put(img, fl, 820, 560 - pg.height/2 + sh/2, rot=-2, shadow=0.5)
        for (txt, kind, yy, tt) in before_texts:
            if t > before_texts[0][3] and fp < 0.05:
                if kind == "title": put(img, text_layer(txt, "BebasNeue-Regular.ttf", 64, fill=(255, 214, 120)), 1460, yy, alpha=prog(t, tt, tt + 0.28), shadow=.5)
                else: put(img, text_layer(txt, "Oswald-Variable.ttf", 44, fill=(240, 240, 236)), 1460, yy, alpha=prog(t, tt, tt + 0.3), shadow=.5)
        if fp > 0:
            put(img, text_layer(flip_header[0], "BebasNeue-Regular.ttf", 70, fill=(255, 214, 120)), 1470, 450, alpha=prog(t, flip_header[1], flip_header[2] if len(flip_header) > 2 else flip_header[1] + 0.3), shadow=.5)
            days = int(min(flip_days, fp*flip_days))
            put(img, text_layer(f"{'−' if direction < 0 else '+'}{days} DAYS", "BebasNeue-Regular.ttf", 140, fill=(255, 255, 255), stroke=3, stroke_fill=(20, 10, 10)), 1470, 590, shadow=.5)
        X.dust(img, t, seed=14, color=(220, 240, 255))
        z = 1.0 + 0.08*ease_io(prog(t, t0, t1))
        return X.cam2d(img, z=z, cx=0.48, rot=1.2 - 2.0*prog(t, t0, t1), shake=X.shake_at(t, HITS, 16))
    return Scene(t0, t1, fn, "calendar_flip")

# ================================================================== 5. TITLE HIT (person + the event that hits)
def title_hit(t0, t1, icon_kind, name, name_t, role, role_t, line2, line2_t, hit_t, stamp_text,
              stage_before=dict(inner=(140, 24, 38)), stage_after=dict(inner=(160, 14, 14)), stage_common=dict(outer=(16, 4, 10), smoke_col=(230, 150, 90), smoke_amt=0.3, seed=10),
              crack_xy=(1240, 330)):
    ICON = X.icon(icon_kind, 230, col=(236, 196, 96), acc=(200, 30, 40))
    STAMP = X.stamp(stamp_text, 120, rot=-7)
    HITS = [(hit_t, 1.2)]
    def fn(t):
        shot = t >= hit_t
        img = X.stage(t, **(stage_after if shot else stage_before), **stage_common)
        put(img, ICON, W/2, 250, alpha=prog(t, _r(t0 + 0.05), _r(t0 + 0.4)), scale=0.9 + 0.1*ease_out(prog(t, _r(t0 + 0.05), _r(t0 + 0.5))), shadow=.6)
        nm = text_layer(name, "PlayfairDisplay-Variable.ttf", 92, fill=(250, 238, 214))
        put(img, X.gradient_fill(nm, (255, 240, 210), (226, 184, 110)), W/2, 470, alpha=prog(t, name_t, name_t + 0.34), shadow=.6)
        put(img, text_layer(role, "Oswald-Variable.ttf", 38, fill=(255, 206, 96)), W/2, 560, alpha=prog(t, *(role_t if isinstance(role_t, tuple) else (role_t, role_t + 0.3))), shadow=.5)
        if line2: put(img, text_layer(line2, "PlayfairDisplay-Variable.ttf", 64, fill=(240, 226, 204)), W/2, 680, alpha=prog(t, line2_t, line2_t + 0.25), shadow=.6)
        if shot:
            cr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cr); cx_, cy_ = crack_xy
            rng = np.random.default_rng(3)
            for k in range(14):
                a = rng.random()*6.28; L = 120 + rng.random()*380; pts = [(cx_, cy_)]
                for s in range(5):
                    pts.append((pts[-1][0] + math.cos(a + rng.normal(0, .25))*L/5, pts[-1][1] + math.sin(a + rng.normal(0, .25))*L/5))
                d.line(pts, fill=(255, 255, 255, 200), width=3)
            d.ellipse([cx_ - 18, cy_ - 18, cx_ + 18, cy_ + 18], fill=(10, 6, 6, 255), outline=(255, 255, 255, 220), width=4)
            img.alpha_composite(cr)
            stamp_at(img, STAMP, W/2, 870, t, hit_t + 0.02)
        X.dust(img, t, seed=16)
        z = 1.0 + 0.07*ease_io(prog(t, t0, t1))
        out = X.cam2d(img, z=z, rot=-0.8 + 1.4*prog(t, t0, t1), shake=X.shake_at(t, HITS, 30))
        if shot: out = X.flash(out, 0.9*(1 - prog(t, hit_t, hit_t + 0.18)))
        return out
    return Scene(t0, t1, fn, "title_hit")

# ================================================================== 6. CHAIN BREAK
def chain_break(t0, t1, words, nodes, break_t, sub, slam, slam_t,
                stage=dict(inner=(36, 76, 150), outer=(4, 10, 24), smoke_col=(110, 160, 240), smoke_amt=0.3, seed=18)):
    """words: [(WORD, time, color)] headline that builds word-by-word; nodes: [(flag_code, NAME)]; the chain links snap at break_t;
    sub: (text, time) small line; slam: the real cause word that slams in at slam_t."""
    n = len(nodes)
    MEDS = [X.medallion(c, 92) for c, _ in nodes]
    MX = [960 + (i - (n - 1)/2)*310 for i in range(n)]; MY = 600
    def link_img(vertical):
        w, h = (86, 46) if not vertical else (86, 18)
        im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([4, 4, w + 3, h + 3], h//2, outline=(196, 200, 210, 255), width=11 if not vertical else 8)
        d.rounded_rectangle([7, 6, w, h//2], h//4 + 1, outline=(250, 250, 255, 160), width=3)
        return im
    LK = [link_img(False), link_img(True)]
    rngc = np.random.default_rng(21); LINKS = []
    for i in range(n - 1):
        for k in range(3):
            x = MX[i] + 100 + (k + 0.5)*(MX[i+1] - MX[i] - 200)/3
            LINKS.append((x, k % 2, rngc.normal(0, 520), -rngc.random()*700 - 200, rngc.normal(0, 720)))
    HITS = [(break_t, 1.2)]
    def fn(t):
        img = X.stage(t, **stage)
        if t < slam_t:
            layers = [text_layer(w, "BebasNeue-Regular.ttf", 110, fill=c) for w, _, c in words]
            tot = sum(l.width for l in layers) - 0; x = W/2 - tot/2
            for (w, tw, c), l in zip(words, layers):
                p = prog(t, tw, tw + .2)
                if p > 0: put(img, l, x + l.width/2, 230 + (1 - ease_out(p))*40, alpha=p*(1 - prog(t, break_t, break_t + .3)), shadow=.5)
                x += l.width
        dim = 1 - 0.55*prog(t, slam_t, slam_t + .3)
        if t < break_t:
            for j, (x, vert, *_rest) in enumerate(LINKS):
                p = prog(t, t0 + 0.4 + j*0.045, t0 + 0.6 + j*0.045)
                if p > 0: put(img, LK[vert], x, MY, alpha=p, shadow=.6, sh_blur=6)
        else:
            dtb = t - break_t
            for x, vert, vx, vy, vr in LINKS:
                put(img, LK[vert], x + vx*dtb, MY + vy*dtb + 1400*dtb*dtb, rot=vr*dtb, alpha=clamp(1 - dtb*1.2), shadow=.5, sh_blur=6)
            sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sp); rs = np.random.default_rng(5)
            for k in range(80):
                i = k % (n - 1); x0 = (MX[i] + MX[i+1])/2; a = rs.random()*6.28; v = 300 + rs.random()*900
                x = x0 + math.cos(a)*v*dtb; y = MY + math.sin(a)*v*dtb + 600*dtb*dtb
                if dtb < 0.7: d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 220, 140, int(255*(1 - dtb/0.7))))
            img.alpha_composite(sp.filter(ImageFilter.GaussianBlur(1)))
        for i in range(n):
            p = prog(t, t0 + i*0.06, t0 + 0.3 + i*0.06)
            if p > 0:
                put(img, MEDS[i], MX[i], MY, alpha=p*dim, scale=0.6 + 0.4*ease_back(p), shadow=.6)
                put(img, text_layer(nodes[i][1], "BebasNeue-Regular.ttf", 40, fill=(240, 236, 226)), MX[i], MY + 135, alpha=p*dim, shadow=.5)
        if t > sub[1]:
            put(img, text_layer(sub[0], "Oswald-Variable.ttf", 50, fill=(240, 236, 226)), W/2, 330, alpha=prog(t, sub[1], sub[1] + 0.18), shadow=.5)
        if t > slam_t:
            p = prog(t, slam_t, slam_t + .16)
            ch = X.gradient_fill(text_layer(slam, "BebasNeue-Regular.ttf", 280, fill="white", stroke=4, stroke_fill=(60, 30, 0)))
            put(img, ch, W/2, 560, scale=1.8 - 0.8*ease_out(p), alpha=min(1, p*3), shadow=.7)
        X.dust(img, t, seed=20, color=(220, 230, 255))
        z = 1.0 + 0.06*ease_io(prog(t, t0, t1))
        out = X.cam2d(img, z=z, rot=0.6 - 1.0*prog(t, t0, t1), shake=X.shake_at(t, HITS + [(slam_t, .6)], 26))
        if t > break_t: out = X.flash(out, 0.5*(1 - prog(t, break_t, break_t + .2)))
        return out
    return Scene(t0, t1, fn, "chain_break")

# ================================================================== 7. CHOICE CARDS
def choice_cards(t0, t1, title, cards, reveal_a, reveal_b,
                 stage=dict(inner=(128, 72, 20), outer=(18, 9, 2), smoke_col=(250, 170, 60), smoke_amt=0.32, seed=22)):
    """cards: [(icon_kind, TITLE, sub, color, time)] each lands on its VO word; the camera follows the active card and
    pulls back to reveal all over [reveal_a, reveal_b]."""
    def choice_card(kind, title_, sub, col):
        w, h = 390, 520; c = X.paper_card(w, h, tint=(242, 232, 210)); d = ImageDraw.Draw(c)
        d.rounded_rectangle([0, 0, w - 1, 280], 18, fill=col); d.rectangle([0, 250, w - 1, 280], fill=col)
        c.alpha_composite(X.icon(kind, 220, col=(255, 248, 232), acc=(30, 24, 20)), ((w - 220)//2, 30))
        ft = font("BebasNeue-Regular.ttf", 66 if len(title_) < 14 else 54)
        d.text((w/2, 340), title_, font=ft, fill=(30, 22, 18), anchor="mm")
        for k, ln in enumerate(X.wrap(sub, "Oswald-Variable.ttf", 30, w - 50)):
            d.text((w/2, 410 + k*40), ln, font=font("Oswald-Variable.ttf", 30), fill=(90, 60, 40), anchor="mm")
        return c
    nC = len(cards)
    CC = [choice_card(k, ti, s, c) for k, ti, s, c, _ in cards]
    CCX = [960 + (i - (nC - 1)/2)*440 for i in range(nC)]
    def fn(t):
        img = X.stage(t, **stage)
        put(img, text_layer(title, "BebasNeue-Regular.ttf", 76, fill=(255, 214, 120)), W/2, 175, alpha=prog(t, t0, t0 + 0.3), shadow=.5)
        active = -1
        for i, (_, _, _, _, ti) in enumerate(cards):
            if t >= ti - 0.05: active = i
        for i, (_, _, _, col, ti) in enumerate(cards):
            p = prog(t, ti - 0.05, ti + 0.2)
            if p <= 0: continue
            e = ease_out(p); rot = (1 - e)*(10 if i % 2 else -10) + (-1.5 if i % 2 else 1.5)
            cd = CC[i]
            if i != active and active >= 0:
                cd = cd.copy(); cd = Image.fromarray((np.asarray(cd).astype(np.float32)*np.array([.78, .78, .78, 1])).astype(np.uint8))
            if i == active:
                gl = Image.new("RGBA", (cd.width + 80, cd.height + 80), (0, 0, 0, 0))
                ImageDraw.Draw(gl).rounded_rectangle([20, 20, cd.width + 60, cd.height + 60], 30, fill=(*col, 140))
                put(img, gl.filter(ImageFilter.GaussianBlur(22)), CCX[i], 600, alpha=p, shadow=0)
            put(img, cd, CCX[i], 600 - (1 - e)*320, scale=1.25 - 0.25*e, rot=rot, alpha=min(1, p*2), shadow=.65, sh_blur=16)
        X.dust(img, t, seed=24)
        tx = CCX[max(0, active)] / W if active >= 0 else 0.5
        follow = 1 - ease_io(prog(t, reveal_a, reveal_b))
        cx = 0.5 + (tx - 0.5)*0.55*follow
        z = 1.0 + 0.11*follow*ease_io(prog(t, t0, t0 + 0.5))
        hits = [(ti + 0.12, .45) for *_, ti in cards]
        return X.cam2d(img, z=z, cx=cx, rot=0.4 - 0.8*prog(t, t0, t1), shake=X.shake_at(t, hits, 14))
    return Scene(t0, t1, fn, "choice_cards")
