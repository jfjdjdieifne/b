"""fxkit — non-map building blocks for explainer scenes (stages, cards, icons, flags, stamps, camera, finish).
Every non-map scene = textured stage (gradient+smoke+light) + subject + foreground dust + grain. Never a flat fill."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from mapkit import font, W, H

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_io(t): t = clamp(t); return t*t*(3 - 2*t)
def ease_back(t, s=1.7):
    t = clamp(t); t -= 1; return t*t*((s+1)*t + s) + 1
def prog(t, a, b): return clamp((t - a) / max(1e-6, b - a))

# ---------------------------------------------------------------- noise / smoke
SW, SH = 320, 180
_oct = {}
def _octaves(seed):
    if seed not in _oct:
        rng = np.random.default_rng(seed); o = []
        for gs, amp in [(4, .5), (9, .27), (18, .14), (36, .09)]:
            g = rng.random((gs*2+2, int(gs*16/9)*2+2)).astype(np.float32)
            o.append((np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((SW*2, SH*2), Image.BICUBIC)).astype(np.float32)/255, amp))
        _oct[seed] = o
    return _oct[seed]
def smoke(t, seed=1, speed=(0.03, -0.012)):
    acc = np.zeros((SH, SW), np.float32)
    for i, (big, amp) in enumerate(_octaves(seed)):
        k = 1 + i*0.6
        ox = int((t*speed[0]*k*SW) % SW); oy = int((t*speed[1]*k*SH) % SH)
        acc += big[oy:oy+SH, ox:ox+SW]*amp
    return acc
def up(a, size=(W, H)): return Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).resize(size, Image.BILINEAR)

_paper = None
def paper(w, h, tint=(236, 224, 196)):
    global _paper
    if _paper is None:
        rng = np.random.default_rng(3)
        acc = np.zeros((1200, 2000), np.float32)
        for gs, amp in [(6, .4), (30, .25), (120, .2), (600, .15)]:
            g = rng.random((int(gs*0.6)+2, gs+2)).astype(np.float32)
            acc += np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((2000, 1200), Image.BICUBIC)).astype(np.float32)/255*amp
        acc = (acc - acc.min())/np.ptp(acc)
        _paper = acc
    a = _paper[:h, :w] if h <= 1200 and w <= 2000 else np.asarray(up(_paper, (w, h))).astype(np.float32)/255
    col = np.array(tint, np.float32)[None, None] * (0.86 + 0.2*a[..., None])
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))

# ---------------------------------------------------------------- stage backgrounds
_rad = {}
def _radial(cx, cy):
    k = (cx, cy)
    if k not in _rad:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        _rad[k] = np.sqrt(((xx/W - cx)*1.6)**2 + (yy/H - cy)**2)
    return _rad[k]
_reliefs = {}
def _relief_crop(seed):
    """duotone-ready terrain texture (thematic depth layer): channel R=relief, G=coast glow"""
    if seed not in _reliefs:
        import mapkit as M
        rng = np.random.default_rng(seed)
        x0 = int(1200 + rng.random()*1200); y0 = int(900 + rng.random()*800)
        a = np.asarray(M.TEX.crop((x0, y0, x0 + 2200, y0 + 1240)).resize((2200, 1240))).astype(np.float32)/255
        sh = np.clip((a[..., 0] - 0.35)*1.6, 0, 1); gl = a[..., 1]
        v = np.clip(sh*0.75 + gl*0.45 + (a[..., 2] - 0.5)*0.35, 0, 1)
        _reliefs[seed] = np.asarray(Image.fromarray((v*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)/255
    return _reliefs[seed]

def stage(t, inner=(120, 30, 26), outer=(16, 6, 8), smoke_col=(220, 90, 60), cx=0.5, cy=0.42, smoke_amt=0.35, seed=4,
          relief=0.6, lift=1.45):
    """textured stage: radial gradient x duotone terrain (drifting) + tinted smoke. Never flat (EXPLAINER_VISUAL_SYSTEM §1)."""
    r = np.clip(_radial(cx, cy)/0.95, 0, 1)[..., None]
    inner_b = np.clip(np.array(inner, np.float32)*lift, 0, 255)
    base = inner_b*(1 - r) + np.array(outer, np.float32)*r
    if relief > 0:
        rel = _relief_crop(seed); ox = int(140 + 60*np.sin(t*0.05) + t*9) % 260; oy = int(80 + t*4) % 150
        v = rel[oy:oy + H, ox:ox + W][..., None]
        hi = np.clip(inner_b*1.35 + 20, 0, 255); lo = np.array(outer, np.float32)*0.8
        duo = lo + (hi - lo)*v
        base = base*(1 - relief) + duo*relief*(1.15 - 0.55*r)
    s = np.asarray(up(smoke(t, seed))).astype(np.float32)[..., None]/255
    m = np.clip((s - 0.38)*2.2, 0, 1)*smoke_amt
    base = base*(1 - m) + np.array(smoke_col, np.float32)*m*(1 - r*0.6)
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")

def dust(img, t, n=70, seed=9, color=(255, 230, 190), amt=1.0):
    """foreground floating particles (depth layer) — some bokeh-big & soft"""
    rng = np.random.default_rng(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        x0, y0 = rng.random()*W, rng.random()*H
        sp = 10 + rng.random()*40; r = 1 + rng.random()**4*9
        x = (x0 + t*sp*(0.6 + rng.random())) % W; y = (y0 - t*sp*0.5 + math.sin(t*0.7 + i)*12) % H
        a = int(255*amt*(0.25 + 0.5*rng.random())*(0.6 + 0.4*math.sin(t*1.3 + i)))
        d.ellipse([x-r, y-r, x+r, y+r], fill=(*color, max(0, a)))
    lay = lay.filter(ImageFilter.GaussianBlur(1.6))
    img.alpha_composite(lay); return img

# ---------------------------------------------------------------- text
def text_layer(txt, fnt, size, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), track=0):
    f = font(fnt, size)
    d0 = ImageDraw.Draw(Image.new("L", (4, 4)))
    if track:
        widths = [d0.textlength(c, font=f) for c in txt]; tw = sum(widths) + track*(len(txt)-1)
    else:
        tw = d0.textlength(txt, font=f)
    asc, desc = f.getmetrics(); pad = 12 + stroke
    im = Image.new("RGBA", (int(tw) + 2*pad, asc + desc + 2*pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if track:
        x = pad
        for c, w in zip(txt, widths):
            d.text((x, pad), c, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill); x += w + track
    else:
        d.text((pad, pad), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def gradient_fill(layer, top=(255, 214, 110), bot=(214, 120, 30)):
    a = layer.getchannel("A")
    gy = np.linspace(0, 1, layer.height, dtype=np.float32)[:, None, None]
    g = np.array(top, np.float32)*(1 - gy) + np.array(bot, np.float32)*gy
    im = Image.fromarray(np.repeat(g, layer.width, 1).astype(np.uint8)).convert("RGBA"); im.putalpha(a); return im

def put(base, im, cx, cy, alpha=1.0, scale=1.0, rot=0.0, shadow=0.6, sh_off=(6, 10), sh_blur=12):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width*scale)), max(1, int(im.height*scale))), Image.BICUBIC)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v*clamp(alpha))))
    x, y = int(cx - im.width/2), int(cy - im.height/2)
    if shadow > 0:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").point(lambda v: int(v*shadow)))
        sh = sh.filter(ImageFilter.GaussianBlur(sh_blur)); base.alpha_composite(sh, (x + sh_off[0], y + sh_off[1])) if _inside(base, sh, x+sh_off[0], y+sh_off[1]) else _paste_clip(base, sh, x+sh_off[0], y+sh_off[1])
    _paste_clip(base, im, x, y)
    return base
def _inside(base, im, x, y): return x >= 0 and y >= 0 and x + im.width <= base.width and y + im.height <= base.height
def _paste_clip(base, im, x, y):
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(base.width, x + im.width), min(base.height, y + im.height)
    if x1 <= x0 or y1 <= y0: return
    base.alpha_composite(im.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

def wrap(txt, fnt, size, maxw):
    f = font(fnt, size); d = ImageDraw.Draw(Image.new("L", (4, 4))); lines, cur = [], ""
    for w in txt.split():
        tst = (cur + " " + w).strip()
        if d.textlength(tst, font=f) <= maxw: cur = tst
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

# ---------------------------------------------------------------- cards / stamps / icons
def rounded(w, h, r, fill):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w-1, h-1], r, fill=fill); return im
def paper_card(w, h, tint=(238, 226, 198), r=18, edge=(120, 90, 60)):
    p = paper(w, h, tint).convert("RGBA"); m = rounded(w, h, r, (255, 255, 255, 255)).getchannel("A")
    p.putalpha(m); d = ImageDraw.Draw(p); d.rounded_rectangle([3, 3, w-4, h-4], r, outline=(*edge, 140), width=3)
    return p

def stamp(text, size=120, color=(214, 30, 36), rot=-12, w_pad=40):
    t = text_layer(text, "BebasNeue-Regular.ttf", size, fill=(*color, 255), track=6)
    w, h = t.width + w_pad, t.height + 10
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w-5, h-5], 12, outline=(*color, 255), width=max(6, size//14))
    im.alpha_composite(t, ((w - t.width)//2, (h - t.height)//2))
    # ink grit
    rng = np.random.default_rng(len(text)); a = np.asarray(im.getchannel("A")).astype(np.float32)
    grit = np.asarray(up(rng.random((40, 60)), (w, h))).astype(np.float32)/255
    a *= np.clip(grit*1.6 + 0.25, 0, 1); im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im.rotate(rot, Image.BICUBIC, expand=True)

def check_icon(s=90, col=(40, 170, 90)):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([2, 2, s-3, s-3], fill=(*col, 255), outline=(255, 255, 255, 255), width=4)
    d.line([(s*.27, s*.52), (s*.44, s*.68), (s*.74, s*.33)], fill=(255, 255, 255, 255), width=int(s*.11), joint="curve")
    return im
def x_icon(s=90, col=(214, 30, 36)):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([2, 2, s-3, s-3], fill=(*col, 255), outline=(255, 255, 255, 255), width=4)
    d.line([(s*.3, s*.3), (s*.7, s*.7)], fill="white", width=int(s*.11)); d.line([(s*.7, s*.3), (s*.3, s*.7)], fill="white", width=int(s*.11))
    return im

def flag(code, w=120, h=80):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def hstripes(cols):
        for i, c in enumerate(cols): d.rectangle([0, i*h/len(cols), w, (i+1)*h/len(cols)], fill=c)
    def vstripes(cols):
        for i, c in enumerate(cols): d.rectangle([i*w/len(cols), 0, (i+1)*w/len(cols), h], fill=c)
    if code == "DE": hstripes([(20, 20, 20), (245, 245, 245), (210, 30, 40)])
    elif code == "RU": hstripes([(245, 245, 245), (30, 70, 170), (210, 30, 40)])
    elif code == "RS": hstripes([(200, 30, 40), (30, 60, 150), (245, 245, 245)])
    elif code == "FR": vstripes([(30, 60, 160), (245, 245, 245), (220, 40, 50)])
    elif code == "BE": vstripes([(20, 20, 20), (250, 210, 40), (220, 40, 50)])
    elif code == "AH":
        for i, c in enumerate([(200, 30, 40), (245, 245, 245), (200, 30, 40)]): d.rectangle([0, i*h/3, w/2, (i+1)*h/3], fill=c)
        for i, c in enumerate([(200, 30, 40), (245, 245, 245), (40, 130, 70)]): d.rectangle([w/2, i*h/3, w, (i+1)*h/3], fill=c)
    elif code == "UK":
        d.rectangle([0, 0, w, h], fill=(20, 40, 120))
        d.line([(0, 0), (w, h)], fill="white", width=int(h*.2)); d.line([(w, 0), (0, h)], fill="white", width=int(h*.2))
        d.line([(0, 0), (w, h)], fill=(200, 30, 40), width=int(h*.07)); d.line([(w, 0), (0, h)], fill=(200, 30, 40), width=int(h*.07))
        d.rectangle([w*.42, 0, w*.58, h], fill="white"); d.rectangle([0, h*.36, w, h*.64], fill="white")
        d.rectangle([w*.455, 0, w*.545, h], fill=(200, 30, 40)); d.rectangle([0, h*.41, w, h*.59], fill=(200, 30, 40))
    # cloth shading + border
    a = np.asarray(im).astype(np.float32); xs = np.linspace(0, 1, w)[None, :, None]
    a[..., :3] *= 0.88 + 0.16*np.sin(xs*math.pi*2.2 + 0.6)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); ImageDraw.Draw(im).rectangle([0, 0, w-1, h-1], outline=(20, 14, 10, 255), width=3)
    return im

def medallion(code, r=110):
    s = r*2 + 16; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([4, 4, s-5, s-5], fill=(30, 24, 20, 255)); d.ellipse([10, 10, s-11, s-11], fill=(214, 172, 90, 255))
    f = flag(code, int(r*1.7), int(r*1.15))
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([20, 20, s-21, s-21], fill=255)
    lay = Image.new("RGBA", (s, s), (0, 0, 0, 0)); lay.alpha_composite(f.resize((s-40, s-40)), (20, 20))
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m)); im.alpha_composite(lay)
    hl = Image.new("RGBA", (s, s), (0, 0, 0, 0)); ImageDraw.Draw(hl).ellipse([30, 22, s-60, s//2], fill=(255, 255, 255, 50))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(8)))
    return im

def icon(kind, s=220, col=(250, 236, 205), acc=(214, 40, 40)):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = s/220
    lw = int(9*k)
    if kind == "scroll":
        d.rounded_rectangle([50*k, 30*k, 170*k, 190*k], 14*k, fill=(*col, 255), outline=(60, 40, 25, 255), width=lw//2)
        for i in range(6): d.line([(70*k, (62+i*20)*k), ((150 if i % 2 else 135)*k, (62+i*20)*k)], fill=(90, 70, 50, 255), width=int(5*k))
        d.ellipse([120*k, 150*k, 166*k, 196*k], fill=(*acc, 255)); d.ellipse([132*k, 162*k, 154*k, 184*k], fill=(150, 20, 20, 255))
    elif kind == "soldiers":
        for row, (yy, sc) in enumerate([(70, .8), (110, .9), (150, 1.0)]):
            for i in range(5):
                x = (30 + i*40 + row*6)*k; y = yy*k; r = 11*k*sc
                d.ellipse([x-r, y-r-18*k*sc, x+r, y+r-18*k*sc], fill=(*col, 255))
                d.rounded_rectangle([x-r*1.2, y-6*k, x+r*1.2, y+34*k*sc], 5*k, fill=(*col, 255))
                d.line([(x+r*1.4, y-36*k*sc), (x+r*1.4, y+30*k*sc)], fill=(*col, 255), width=int(4*k))
    elif kind == "plan":
        d.rounded_rectangle([20*k, 40*k, 200*k, 180*k], 10*k, fill=(*col, 255), outline=(60, 40, 25, 255), width=lw//2)
        d.line([(110*k, 40*k), (110*k, 180*k)], fill=(150, 130, 100, 255), width=int(3*k))
        pts = [(60*k, 150*k), (95*k, 95*k), (150*k, 80*k)]
        d.line(pts, fill=(*acc, 255), width=lw, joint="curve")
        d.polygon([(165*k, 75*k), (140*k, 66*k), (146*k, 96*k)], fill=(*acc, 255))
        for x, y in [(60, 150), (150, 140)]: d.line([(x*k-10*k, y*k-10*k), (x*k+10*k, y*k+10*k)], fill=(40, 40, 40, 255), width=int(5*k)); d.line([(x*k+10*k, y*k-10*k), (x*k-10*k, y*k+10*k)], fill=(40, 40, 40, 255), width=int(5*k))
    elif kind == "border":
        for y in range(20, 200, 26): d.line([(110*k, y*k), (110*k, (y+14)*k)], fill=(*col, 255), width=int(7*k))
        d.line([(30*k, 110*k), (170*k, 110*k)], fill=(*acc, 255), width=int(20*k))
        d.polygon([(200*k, 110*k), (160*k, 78*k), (160*k, 142*k)], fill=(*acc, 255))
    elif kind == "crown":
        pts = [(30, 160), (40, 70), (75, 115), (110, 50), (145, 115), (180, 70), (190, 160)]
        d.polygon([(x*k, y*k) for x, y in pts], fill=(*col, 255), outline=(90, 60, 10, 255))
        d.rounded_rectangle([28*k, 155*k, 192*k, 185*k], 6*k, fill=(*col, 255))
        for x, y in [(40, 70), (110, 50), (180, 70)]: d.ellipse([(x-11)*k, (y-11)*k, (x+11)*k, (y+11)*k], fill=(*acc, 255))
        for x in (70, 110, 150): d.ellipse([(x-8)*k, 162*k, (x+8)*k, 178*k], fill=(40, 90, 200, 255))
    elif kind == "magnifier":
        d.ellipse([30*k, 30*k, 140*k, 140*k], outline=(*col, 255), width=int(16*k))
        d.line([(125*k, 125*k), (195*k, 195*k)], fill=(*col, 255), width=int(26*k))
    return im

def silhouette(polys_xy, size=420, fill=(70, 156, 232), outline=(255, 255, 255)):
    xs = np.concatenate([np.array(p)[:, 0] for p in polys_xy]); ys = np.concatenate([np.array(p)[:, 1] for p in polys_xy])
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max(); sc = (size - 30)/max(x1 - x0, y1 - y0)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox = (size - (x1 - x0)*sc)/2; oy = (size - (y1 - y0)*sc)/2
    for p in polys_xy:
        d.polygon([((x - x0)*sc + ox, (y - y0)*sc + oy) for x, y in p], fill=(*fill, 255), outline=(*outline, 255))
    return im

# ---------------------------------------------------------------- camera on a composed frame
def cam2d(img, z=1.0, cx=0.5, cy=0.5, rot=0.0, shake=(0, 0)):
    """zoom about (cx,cy) fractions, rotate deg, shake px — affine, sub-pixel"""
    if z == 1 and rot == 0 and shake == (0, 0) and cx == .5 and cy == .5: return img
    z = max(1.0, z) * (1 + abs(rot)*0.022) * (1 + (0.02 if shake != (0, 0) and (abs(shake[0]) + abs(shake[1])) > 0.5 else 0))
    hw, hh = 0.5/z, 0.5/z
    cx = min(max(cx, hw), 1 - hw); cy = min(max(cy, hh), 1 - hh)
    a = math.radians(rot); c, s = math.cos(a)/z, math.sin(a)/z
    px, py = cx*W, cy*H
    # output (x,y) -> input: R^-1 (x - W/2) / z + p
    A = c; B = s; Cc = px - c*(W/2 + shake[0]) - s*(H/2 + shake[1])
    D = -s; E = c; F = py + s*(W/2 + shake[0]) - c*(H/2 + shake[1])
    return img.transform((W, H), Image.AFFINE, (A, B, Cc, D, E, F), Image.BICUBIC)

def shake_at(t, hits, amp=18, decay=7.0, freq=31):
    sx = sy = 0.0
    for th, k in hits:
        dt = t - th
        if 0 <= dt < 0.8:
            e = math.exp(-dt*decay)*amp*k
            sx += e*math.sin(dt*freq*6.28/6); sy += e*math.cos(dt*freq*1.3*6.28/6)
    return (sx, sy)

def flash(img, a, col=(255, 248, 235)):
    if a <= 0: return img
    return Image.blend(img.convert("RGB"), Image.new("RGB", (W, H), col), clamp(a)).convert(img.mode)

def whip(img, amt, direction=1):
    """directional motion blur for whip-pan transitions (amt 0..1)"""
    if amt <= 0.02: return img
    a = np.asarray(img.convert("RGB")).astype(np.float32); acc = np.zeros_like(a); n = 9
    sh = int(amt*160)
    for i in range(n):
        acc += np.roll(a, direction*int(sh*(i/(n-1) - 0.5)), axis=1)
    return Image.fromarray((acc/n).astype(np.uint8))

def zoom_blur(img, amt):
    if amt <= 0.02: return img
    acc = np.zeros((H, W, 3), np.float32); n = 7
    for i in range(n):
        acc += np.asarray(cam2d(img.convert("RGB"), z=1 + amt*0.25*i/(n-1))).astype(np.float32)
    return Image.fromarray((acc/n).astype(np.uint8))

_vig = None
def finish(img, t, grain=6.0, vignette=0.34, warm=(1.0, 1.0, 1.0)):
    global _vig
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx = (xx/W - .5)*2; dy = (yy/H - .5)*2
        _vig = (1 - vignette*np.clip(dx*dx*0.8 + dy*dy, 0, 1.6)/1.6)[..., None]
    a *= _vig; a *= np.array(warm, np.float32)[None, None]
    rng = np.random.default_rng(int(t*30) + 77)
    g = rng.normal(0, grain, (H//2, W//2)).astype(np.float32)
    a += np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
