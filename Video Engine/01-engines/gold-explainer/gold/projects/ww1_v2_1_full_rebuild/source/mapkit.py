"""mapkit — reusable cinematic map engine for explainer / documentary videos.

Root-fix for the "PowerPoint map" problem (see /home/user/EXPLAINER_VISUAL_SYSTEM.md):
  * real terrain (Natural Earth shaded relief, public domain) re-projected to Lambert conic
  * textured sea with shallow-water glow, land with relief shading + paper noise
  * meaning-coded saturated faction colours, animated per country
  * 2.5D camera: centre / zoom / rotation / TILT (true perspective, vectors stay crisp)
  * "lifted" countries: extruded side wall + drop shadow + bright rim
  * vector borders, arcs/arrows, rings, pins drawn in screen space (crisp at any zoom)
All screen work happens at 1920x1080; masks are drawn at 2x and reduced (anti-aliased).
"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from shapely.geometry import shape, Polygon, MultiPolygon, box
from shapely import affinity

W, H = 1920, 1080
BASE = os.path.dirname(os.path.abspath(__file__))
GEO = os.path.join(BASE, "assets", "geo")
FONTS = os.path.join(BASE, "assets", "fonts")
_ff = {}
def font(name, size):
    k = (name, int(size))
    if k not in _ff: _ff[k] = ImageFont.truetype(os.path.join(FONTS, name), int(size))
    return _ff[k]

# ------------------------------------------------------------------ projection (Lambert conformal conic)
P1, P2, LAT0, LON0 = math.radians(40), math.radians(60), math.radians(50), math.radians(15)
_n = math.log(math.cos(P1) / math.cos(P2)) / math.log(math.tan(math.pi/4 + P2/2) / math.tan(math.pi/4 + P1/2))
_F = math.cos(P1) * math.tan(math.pi/4 + P1/2) ** _n / _n
_rho0 = _F / math.tan(math.pi/4 + LAT0/2) ** _n
R = 70 * 180 / math.pi          # ~70 world px per degree of latitude
WX0, WY0 = 1500.0, 1300.0       # world px offset so the region is positive
WORLD_W, WORLD_H = 4600, 3400
TX0, TY0 = -300.0, -500.0       # texture pixel (0,0) = world (TX0,TY0)

def proj(lon, lat):
    lon = np.radians(np.asarray(lon, float)); lat = np.radians(np.asarray(lat, float))
    rho = _F / np.tan(np.pi/4 + lat/2) ** _n
    th = _n * (lon - LON0)
    return WX0 + R * rho * np.sin(th), WY0 - R * (_rho0 - rho * np.cos(th))

def unproj(wx, wy):
    x = (np.asarray(wx, float) - WX0) / R; y = (WY0 - np.asarray(wy, float)) / R
    rho = np.sign(_n) * np.sqrt(x*x + (_rho0 - y)**2)
    th = np.arctan2(x, _rho0 - y)
    lat = 2*np.arctan((_F/rho) ** (1/_n)) - np.pi/2
    return np.degrees(LON0 + th/_n), np.degrees(lat)

def P(lon, lat):
    x, y = proj(lon, lat); return float(x), float(y)

# ------------------------------------------------------------------ world texture (built once, cached as PNG)
def build_world_texture():
    cache = os.path.join(GEO, "world_tex_lcc.png")
    if os.path.exists(cache):
        return Image.open(cache).convert("RGB")
    from scipy.ndimage import map_coordinates, distance_transform_edt
    Image.MAX_IMAGE_PIXELS = None
    rel = np.asarray(Image.open(os.path.join(GEO, "relief_eu.png"))).astype(np.float32)  # lon -20..75, lat 75..25 @60px/deg
    shade = np.zeros((WORLD_H, WORLD_W), np.float32)
    for y0 in range(0, WORLD_H, 250):             # chunked to keep RAM low
        yy, xx = np.mgrid[y0:min(WORLD_H, y0+250), 0:WORLD_W].astype(np.float32)
        lon, lat = unproj(xx + TX0, yy + TY0)
        sx = (lon + 20) * 60; sy = (75 - lat) * 60
        shade[y0:y0+250] = map_coordinates(rel, [sy, sx], order=1, mode="nearest")
    shade = np.clip((shade / 206.0 - 1.0) * 1.15 + 1.0, 0.45, 1.3)   # 1.0 = flat
    s8 = np.clip((shade - 0.45) / 0.85 * 255, 0, 255).astype(np.uint8)
    # land mask (all features) for coast glow
    land = Image.new("L", (WORLD_W, WORLD_H), 0); d = ImageDraw.Draw(land)
    for nm, g in GEOMS_ALL:
        for poly in _polys(g):
            d.polygon([(x - TX0, y - TY0) for x, y in zip(*poly.exterior.xy)], fill=255)
    la = np.asarray(land) > 127
    dist = distance_transform_edt(~la)
    glow = np.clip(1 - dist / 90.0, 0, 1) ** 1.6
    g8 = (glow * 255).astype(np.uint8)
    rng = np.random.default_rng(7); acc = np.zeros((WORLD_H, WORLD_W), np.float32)
    for gs, amp in [(12, .45), (40, .3), (140, .17), (500, .08)]:
        g = rng.random((int(WORLD_H/WORLD_W*gs)+2, gs+2)).astype(np.float32)
        acc += np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((WORLD_W, WORLD_H), Image.BICUBIC)).astype(np.float32)/255*amp
    n8 = np.clip((acc - acc.min()) / (np.ptp(acc) + 1e-6) * 255, 0, 255).astype(np.uint8)
    tex = Image.merge("RGB", [Image.fromarray(s8), Image.fromarray(g8), Image.fromarray(n8)])
    tex.save(cache)
    return tex

# ------------------------------------------------------------------ geometry
def _polys(g):
    if isinstance(g, Polygon): return [g]
    if isinstance(g, MultiPolygon): return list(g.geoms)
    if hasattr(g, "geoms"): return [p for x in g.geoms for p in _polys(x)]
    return []

def _load_geoms():
    gj = json.load(open(os.path.join(GEO, "world_1914.geojson")))
    out = {}
    for f in gj["features"]:
        nm = str(f["properties"].get("NAME"))
        try: g = shape(f["geometry"])
        except Exception: continue
        minx, miny, maxx, maxy = g.bounds
        if maxx < -30 or minx > 75 or maxy < 25 or miny > 75: continue
        from shapely.ops import transform
        try:
            g = g.buffer(0).intersection(box(-28, 26, 78, 76))
            parts = [p for p in _polys(g) if not p.is_empty]
            if not parts: continue
            g = MultiPolygon(parts) if len(parts) > 1 else parts[0]
            gp = transform(lambda x, y, z=None: proj(np.asarray(x), np.asarray(y)), g)
            gp = gp.simplify(0.7, preserve_topology=True).buffer(0)
        except Exception as e:
            continue
        out.setdefault(nm, []).append(gp)
    res = []
    for nm, gs in out.items():
        from shapely.ops import unary_union
        res.append((nm, unary_union(gs)))
    return res

GEOMS_ALL = _load_geoms()
GEOM = dict(GEOMS_ALL)
BOUNDS = {nm: g.bounds for nm, g in GEOMS_ALL}
TEX = build_world_texture()

# ------------------------------------------------------------------ camera
class Cam:
    """cx,cy world px at screen centre; z = screen px per world px; rot deg; tilt deg (0=top-down)."""
    def __init__(self, cx, cy, z, rot=0.0, tilt=0.0, D=2200.0):
        self.cx, self.cy, self.z, self.rot, self.tilt, self.D = cx, cy, z, rot, tilt, D
        r = math.radians(rot); self.cr, self.sr = math.cos(r), math.sin(r)
        t = math.radians(tilt); self.ct, self.st = math.cos(t), math.sin(t)

    def uv(self, wx, wy):
        dx = (np.asarray(wx, float) - self.cx) * self.z; dy = (np.asarray(wy, float) - self.cy) * self.z
        return dx*self.cr - dy*self.sr, dx*self.sr + dy*self.cr

    def fwd(self, wx, wy):
        u, v = self.uv(wx, wy)
        zd = np.maximum(self.D - v*self.st, self.D*0.08)
        f = self.D / zd
        return W/2 + u*f, H/2 + v*self.ct*f

    def scale_at(self, wx, wy):
        u, v = self.uv(wx, wy); return self.z * self.D / max(self.D - v*self.st, self.D*0.08)

    def inv(self, sx, sy):
        a = (np.asarray(sy, float) - H/2) / self.D
        v = a*self.D / (self.ct + a*self.st)
        u = (np.asarray(sx, float) - W/2) * (self.D - v*self.st) / self.D
        dx = (u*self.cr + v*self.sr) / self.z; dy = (-u*self.sr + v*self.cr) / self.z
        return dx + self.cx, dy + self.cy

    def homography_coeffs(self):
        """PIL PERSPECTIVE coeffs mapping output(screen) -> input(world texture)"""
        src = [(0, 0), (W, 0), (W, H), (0, H)]
        dst = [(float(a) - TX0, float(b) - TY0) for a, b in (self.inv(x, y) for x, y in src)]
        A, b = [], []
        for (x, y), (X, Y) in zip(src, dst):
            A.append([x, y, 1, 0, 0, 0, -X*x, -X*y]); b.append(X)
            A.append([0, 0, 0, x, y, 1, -Y*x, -Y*y]); b.append(Y)
        return np.linalg.solve(np.array(A), np.array(b)).tolist()

    def clipbox(self):
        """world-space polygon covering what's safely projectable around the screen"""
        vmax = min(5000.0, 0.85*self.D/max(self.st, 1e-3))
        corners = [(-6000, -9000), (6000, -9000), (6000, vmax), (-6000, vmax)]
        pts = []
        for u, v in corners:
            dx = (u*self.cr + v*self.sr)/self.z; dy = (-u*self.sr + v*self.cr)/self.z
            pts.append((dx + self.cx, dy + self.cy))
        return Polygon(pts)

def lerp(a, b, t): return a + (b - a) * t
def lerp_cam(c0, c1, e):
    # zoom interpolated geometrically
    z = c0.z * (c1.z / c0.z) ** e
    return Cam(lerp(c0.cx, c1.cx, e), lerp(c0.cy, c1.cy, e), z, lerp(c0.rot, c1.rot, e), lerp(c0.tilt, c1.tilt, e), c0.D)

# ------------------------------------------------------------------ rendering helpers
SEA_DEEP = np.array([14, 40, 62], np.float32) / 255
SEA_SHALLOW = np.array([38, 112, 128], np.float32) / 255
LAND = np.array([214, 198, 160], np.float32) / 255   # warm parchment, shaded by relief

def _screen_polys(cam, geom, clip):
    try: g = geom.intersection(clip)
    except Exception: return []
    out = []
    for p in _polys(g):
        if p.is_empty: continue
        xs, ys = p.exterior.xy
        sx, sy = cam.fwd(np.asarray(xs), np.asarray(ys))
        holes = []
        for r in p.interiors:
            hx, hy = r.xy; hsx, hsy = cam.fwd(np.asarray(hx), np.asarray(hy)); holes.append(list(zip(hsx, hsy)))
        out.append((list(zip(sx, sy)), holes))
    return out

def _visible(nm, clipb):
    bx = BOUNDS[nm]; cb = clipb.bounds
    return not (bx[2] < cb[0] or bx[0] > cb[2] or bx[3] < cb[1] or bx[1] > cb[3])

def mask_of(polys, dx=0, dy=0, ss=2):
    m = Image.new("L", (W*ss, H*ss), 0); d = ImageDraw.Draw(m)
    for ext, holes in polys:
        if len(ext) < 3: continue
        d.polygon([((x+dx)*ss, (y+dy)*ss) for x, y in ext], fill=255)
        for h in holes:
            if len(h) >= 3: d.polygon([((x+dx)*ss, (y+dy)*ss) for x, y in h], fill=0)
    return m.reduce(ss) if ss > 1 else m

def render_map(cam, fills, lifts=None, night=0.0, border_alpha=0.55, extra_rims=None, desat_neutral=0.0):
    """fills: {country: (rgb tuple 0-255, strength 0..1)}; lifts: {country: lift px (screen)}.
    returns RGB PIL image (no overlays/text)."""
    lifts = lifts or {}
    tex = TEX.transform((W, H), Image.PERSPECTIVE, cam.homography_coeffs(), Image.BILINEAR, fillcolor=(140, 0, 128))
    t = np.asarray(tex).astype(np.float32) / 255
    S = 0.45 + t[..., 0] * 0.85          # relief shade (1=flat)
    G = t[..., 1]; N = t[..., 2]
    clip = cam.clipbox()
    # ---- sea
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    sea = SEA_DEEP[None, None] * (0.80 + 0.35*yy) + (SEA_SHALLOW - SEA_DEEP)[None, None] * (G[..., None] ** 1.2)
    sea = sea * (0.90 + 0.22*N[..., None])
    # ---- land
    land_polys = []; by_name = {}
    for nm, g in GEOMS_ALL:
        if _visible(nm, clip):
            pl = _screen_polys(cam, g, clip); by_name[nm] = pl; land_polys += pl
    LM = np.asarray(mask_of(land_polys)).astype(np.float32)[..., None] / 255
    Sl = S[..., None]
    shadeL = np.clip(Sl, 0.5, 1.3) ** 1.35
    land = LAND[None, None] * shadeL * (0.92 + 0.16*N[..., None])
    if desat_neutral:
        g_ = land.mean(2, keepdims=True); land = land + (g_ - land) * desat_neutral
    img = sea * (1 - LM) + land * LM
    # coastline dark edge + soft land shadow on the sea
    cache_polys = {}
    for nm, (rgb, a) in fills.items():
        if a <= 0.001 or nm not in GEOM or not _visible(nm, clip) or nm in lifts: continue
        pl = _screen_polys(cam, GEOM[nm], clip); cache_polys[nm] = pl
        M = np.asarray(mask_of(pl)).astype(np.float32)[..., None] / 255 * a
        col = np.array(rgb, np.float32)[None, None] / 255
        colored = col * shadeL * (0.93 + 0.14*N[..., None]) * 1.08
        img = img * (1 - M) + colored * M
    # ---- lifted countries (extruded)
    lift_list = sorted([(nm, L) for nm, L in lifts.items() if nm in GEOM and _visible(nm, clip)], key=lambda x: x[1])
    for nm, L in lift_list:
        rgb, a = fills.get(nm, ((220, 210, 190), 1.0))
        pl = _screen_polys(cam, GEOM[nm], clip); cache_polys[nm] = pl
        base = mask_of(pl)
        # drop shadow (grows with lift)
        sh = mask_of(pl, dx=L*0.35, dy=L*0.9).filter(ImageFilter.GaussianBlur(4 + L*0.6))
        Ms = np.asarray(sh).astype(np.float32)[..., None] / 255 * 0.55 * min(1, L/8 + 0.2)
        img = img * (1 - Ms)
        col = np.array(rgb, np.float32)[None, None] / 255
        # side wall: union of base shifted 0..L, darker
        if L > 1.5:
            wall = Image.new("L", (W, H), 0)
            for k in range(0, int(L)+1, max(1, int(L/6))):
                wall = Image.fromarray(np.maximum(np.asarray(wall), np.asarray(mask_of(pl, dy=-k, ss=1))))
            Mw = np.asarray(wall).astype(np.float32)[..., None] / 255
            img = img * (1 - Mw) + (col * 0.42 * (0.9 + 0.1*N[..., None])) * Mw
        top = mask_of(pl, dy=-L)
        Mt = np.asarray(top).astype(np.float32)[..., None] / 255 * a
        Sshift = np.roll(shadeL, -int(L), axis=0); Nshift = np.roll(N, -int(L), axis=0)[..., None]
        colored = col * Sshift * (0.93 + 0.14*Nshift) * 1.12
        img = img * (1 - Mt) + colored * Mt
        # bright rim
        rim = np.asarray(top.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255
        img = img + rim * 1.6 * (np.array([1, .97, .9])[None, None] * 0.6)
    # ---- borders (all, thin) at 2x
    ov = Image.new("L", (W*2, H*2), 0); d = ImageDraw.Draw(ov)
    bw = max(2, int(2.2*min(2.0, cam.z/0.55)))
    for nm, pl in by_name.items():
        off = -lifts.get(nm, 0) if nm in lifts else 0
        for ext, holes in pl:
            if len(ext) > 2:
                d.line([(x*2, (y+off)*2) for x, y in ext] + [(ext[0][0]*2, (ext[0][1]+off)*2)], fill=255, width=bw)
    B = np.asarray(ov.reduce(2)).astype(np.float32)[..., None] / 255 * border_alpha
    img = img * (1 - B) + np.array([0.18, 0.12, 0.09])[None, None] * B
    # ---- atmosphere: haze toward the horizon (tilt) + warm key light
    if cam.tilt > 1:
        hz = np.clip(1 - yy*1.6, 0, 1) ** 2 * min(1, cam.tilt/30) * 0.55
        img = img * (1 - hz) + np.array([0.62, 0.70, 0.78])[None, None] * hz
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
    light = 1.0 + 0.10*(1 - np.sqrt((xx-0.3)**2 + (yy-0.15)**2))
    img = img * light
    if night > 0:
        g_ = img.mean(2, keepdims=True)
        nimg = (g_*0.35 + img*0.25) * np.array([0.55, 0.75, 1.25])[None, None]
        img = img * (1 - night) + nimg * night
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)), cache_polys

# ------------------------------------------------------------------ overlay primitives (screen space, on RGBA)
def arc_points(cam, a, b, bend=0.25, n=64, t1=1.0):
    """world points a,b -> projected quadratic arc (bends 'up' on screen). t1 = draw progress"""
    ax, ay = a; bx, by = b
    mx, my = (ax+bx)/2, (ay+by)/2
    dx, dy = bx-ax, by-ay; L = math.hypot(dx, dy)
    cx_, cy_ = mx - dy/L*L*bend*(1 if dx >= 0 else -1)*0 + 0, my - L*bend  # control point above midpoint
    ts = np.linspace(0, t1, max(2, int(n*t1)))
    X = (1-ts)**2*ax + 2*(1-ts)*ts*cx_ + ts**2*bx
    Y = (1-ts)**2*ay + 2*(1-ts)*ts*cy_ + ts**2*by
    sx, sy = cam.fwd(X, Y); return list(zip(sx, sy))

def draw_arrow(ov, pts, color=(255, 70, 60), width=14, head=34, glow=True, alpha=1.0, outline=None):
    if outline is not None and len(pts) >= 2:
        draw_arrow(ov, pts, outline, width + 10, head + 14, glow=False, alpha=alpha)
    """thick tapered arrow with glow along screen pts (RGBA overlay, 1x)"""
    if len(pts) < 2: return ov
    lay = Image.new("RGBA", ov.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    n = len(pts)
    for i in range(n-1):
        w = max(2, int(width * (0.35 + 0.65*i/(n-1))))
        d.line([pts[i], pts[i+1]], fill=(*color, int(255*alpha)), width=w)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    ang = math.atan2(y1-y0, x1-x0)
    tip = (x1 + math.cos(ang)*head*0.6, y1 + math.sin(ang)*head*0.6)
    l = (x1 + math.cos(ang+2.5)*head*0.7, y1 + math.sin(ang+2.5)*head*0.7)
    r = (x1 + math.cos(ang-2.5)*head*0.7, y1 + math.sin(ang-2.5)*head*0.7)
    d.polygon([tip, l, r], fill=(*color, int(255*alpha)))
    if glow:
        g = lay.filter(ImageFilter.GaussianBlur(10))
        ov.alpha_composite(g); ov.alpha_composite(g)
    # dark under-stroke for contrast
    sh = Image.new("RGBA", ov.size, (0, 0, 0, 0)); sh.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v*0.6)))
    ov.alpha_composite(sh, (3, 5))
    ov.alpha_composite(lay)
    return ov

def ring(ov, xy, r, color=(255, 80, 60), width=6, alpha=1.0):
    """blended (ImageDraw on RGBA overwrites pixels, so draw on a small layer and composite)"""
    a = max(0, min(1, alpha))
    if a <= 0 or r <= 0: return
    x, y = xy; pad = width + 2; s = int(2*r + 2*pad)
    lay = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([pad, pad + r*0.18, pad + 2*r, pad + 2*r - r*0.18], outline=(*color, int(255*a)), width=width)
    blend(ov, lay, int(x - r - pad), int(y - r - pad))

def blend(base, im, x, y):
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(base.width, x + im.width), min(base.height, y + im.height)
    if x1 > x0 and y1 > y0: base.alpha_composite(im.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

def line_blend(base, pts, color, width):
    """alpha-correct polyline on RGBA base"""
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line(pts, fill=color, width=width, joint="curve")
    base.alpha_composite(lay)

def pin(ov, xy, color=(255, 220, 120), r=11, pulse=0.0):
    x, y = xy
    if pulse > 0:
        for k in range(3):
            p = (pulse + k/3) % 1
            ring(ov, xy, r + p*90, color, width=4, alpha=(1-p)*0.9)
    d = ImageDraw.Draw(ov)
    d.ellipse([x-r-4, y-r-4, x+r+4, y+r+4], fill=(20, 14, 10, 230))
    d.ellipse([x-r, y-r, x+r, y+r], fill=(*color, 255))

def label(ov, text, xy, size=54, color=(255, 255, 255), fnt="BebasNeue-Regular.ttf", track=3, alpha=1.0, stroke=5, anchor="mm", sub=None):
    """big readable map label with dark outline + soft shadow"""
    if alpha <= 0: return
    f = font(fnt, size)
    spaced = (" " if track >= 6 else "").join(text) if track >= 6 else text
    lay = Image.new("RGBA", ov.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text(xy, spaced, font=f, fill=(*color, 255), anchor=anchor, stroke_width=stroke, stroke_fill=(16, 10, 8, 255))
    if sub:
        d.text((xy[0], xy[1] + size*0.62), sub, font=font("Oswald-Variable.ttf", int(size*0.36)), fill=(240, 232, 214, 255), anchor="mt", stroke_width=3, stroke_fill=(16, 10, 8, 255))
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v*alpha)))
    sh = Image.new("RGBA", ov.size, (0, 0, 0, 0)); sh.putalpha(lay.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v*0.55)))
    ov.alpha_composite(sh, (4, 6)); ov.alpha_composite(lay)
