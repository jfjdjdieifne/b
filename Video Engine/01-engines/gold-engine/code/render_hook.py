"""Nultrace WWI hook demo v1 — built on the installed GOLD timeline/map patterns.

Run:
  python3 render_hook.py preview
  python3 render_hook.py sheet
  python3 render_hook.py render
  python3 render_hook.py encode
  python3 render_hook.py all

The demo is intentionally limited to the opening hook. It is not the older 51-second cut.
No music is used: the mix contains narration plus three quiet, short sound effects only.
"""
import os, sys, math, json, subprocess, wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
BUILD = Path("/home/user/build/ww1_hook_demo")
OUT = HERE / "NULTRACE_WWI_Intro_Teaser_V1.mp4"
VOICE = ASSETS / "voice_hook_v3_en.mp3"
MIX = BUILD / "hook_mix.wav"
PHOTO = ASSETS / "archduke_franz_ferdinand_sarajevo_national_library_pd.jpg"
WORLD_GEO = Path("/home/user/engine/assets/geo/world_1914.geojson")

sys.path.insert(0, "/home/user/engine/gold")
sys.path.insert(0, "/home/user/engine")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
import fxkit as X
import mapkit as M
from patterns import (Geo, Scene, cam_at, map_shot, Label, City, Headline,
                      Custom, LiftFn, Arrow)
from timeline import Video, render, encode, preview, sheet
from fxkit import font, text_layer, put, prog, ease_io, ease_out, ease_back

W, H, FPS = 1920, 1080, 30
DUR = 31.15
VOICE_DELAY = 0.32
TRANSITION = 0.36

# Gold/teal/copper palette; 1914 boundaries and the existing GOLD relief-map renderer.
CREAM = (245, 231, 202)
GOLD = (232, 174, 88)
COPPER = (211, 99, 62)
TEAL = (83, 164, 157)
INK = (10, 20, 25)


def text_center(draw, xy, text, f, fill, anchor="mm", stroke_width=0, stroke_fill=(0,0,0)):
    draw.text(xy, text, font=f, fill=fill, anchor=anchor,
              stroke_width=stroke_width, stroke_fill=stroke_fill)


def rgba_overlay(img, alpha, color=(0,0,0)):
    lay = Image.new("RGBA", img.size, (*color, int(255*max(0,min(1,alpha)))))
    img.alpha_composite(lay)
    return img


def map_xy(lon, lat, scale=1):
    # Equirectangular world panel, clipped to 85N–60S; source shapes are the project's 1914 GeoJSON.
    top, mh = 148*scale, 784*scale
    return ((lon + 180.0) / 360.0 * W * scale,
            top + (85.0 - lat) / 145.0 * mh)


def _polygons(g):
    if g.geom_type == "Polygon":
        return [g]
    if hasattr(g, "geoms"):
        out = []
        for item in g.geoms:
            out.extend(_polygons(item))
        return out
    return []


def _unwrap_ring(coords):
    out = []
    prev = None
    shift = 0.0
    for lon, lat, *rest in coords:
        lon = float(lon)
        if prev is None:
            cur = lon
        else:
            cur = lon + shift
            while cur - prev > 180:
                shift -= 360
                cur -= 360
            while cur - prev < -180:
                shift += 360
                cur += 360
        out.append((cur, float(lat)))
        prev = cur
    return out


_WORLD_BASE = None

def build_global_map():
    """Render 1914 political boundaries from the local GeoJSON; no external map tile/API."""
    global _WORLD_BASE
    if _WORLD_BASE is not None:
        return _WORLD_BASE
    cache = BUILD / "world_map_1914.png"
    if cache.exists():
        _WORLD_BASE = Image.open(cache).convert("RGBA")
        return _WORLD_BASE
    from shapely.geometry import shape
    S = 2
    # Deep-blue ocean gradient and a quiet radial glow.
    yy, xx = np.mgrid[0:H*S, 0:W*S].astype(np.float32)
    dx = (xx/(W*S)-0.48); dy = (yy/(H*S)-0.44)
    glow = np.clip(1.0 - np.sqrt((dx*1.15)**2 + (dy*1.45)**2)*1.4, 0, 1)
    rng = np.random.default_rng(22)
    # Low-frequency ocean texture survives the 480p QC sampling; the fine grain alone would vanish on a phone.
    coarse = rng.normal(0, 1.0, (68, 120)).astype(np.float32)
    coarse_img = Image.fromarray(np.uint8(np.clip(coarse*24+128,0,255)),"L").resize((W*S,H*S),Image.Resampling.BICUBIC)
    ocean_texture = (np.asarray(coarse_img).astype(np.float32)-128)/24*5.5
    noise = rng.normal(0, 0.8, (H*S, W*S)).astype(np.float32) + ocean_texture
    base = np.empty((H*S, W*S, 3), dtype=np.uint8)
    for ch, (lo, hi) in enumerate(((7,16),(19,34),(25,42))):
        base[:,:,ch] = np.clip(lo + (hi-lo)*glow + noise, 0, 255).astype(np.uint8)
    im = Image.fromarray(base, "RGB").convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    # Graticule, lightly visible and correctly aligned to lat/lon.
    grid = (120, 176, 205, 46)
    for lon in range(-150, 181, 30):
        x, _ = map_xy(lon, 0, S)
        d.line([(x, 142*S), (x, 940*S)], fill=grid, width=1*S)
    for lat in (-60,-30,0,30,60):
        _, y = map_xy(0, lat, S)
        d.line([(0, y), (W*S, y)], fill=grid, width=1*S)
    # Countries: muted green-blue with thin borders; no alliance colors on a map spanning 1914–18.
    sea = (7, 19, 25, 255)
    land = (28, 148, 158, 255)
    border = (100, 151, 154, 200)
    coast = (139, 175, 178, 225)
    data = json.loads(WORLD_GEO.read_text())
    for feat in data["features"]:
        try:
            geom = shape(feat["geometry"])
        except Exception:
            continue
        for poly in _polygons(geom):
            pts = _unwrap_ring(poly.exterior.coords)
            if len(pts) < 4:
                continue
            for shift in (-360.0, 0.0, 360.0):
                xy = [map_xy(lon+shift, lat, S) for lon,lat in pts]
                # avoid pathological polygons outside the latitude crop
                if max(y for _,y in xy) < 120*S or min(y for _,y in xy) > 950*S:
                    continue
                d.polygon(xy, fill=land)
                # Coast and country lines are deliberately quiet; the map stays legible under labels.
                d.line(xy, fill=border, width=1*S, joint="curve")
    # brighter outline around the coast silhouettes, retained from country outlines above
    # gentle edge falloff for a cinematic map rather than a flat slide
    im = im.resize((W,H), Image.Resampling.LANCZOS)
    # Fine map grain at a very low opacity.
    grain = np.random.default_rng(8).normal(0, 1.0, (H,W)).astype(np.float32)
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    a += grain[:,:,None]
    im = Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert("RGBA")
    BUILD.mkdir(parents=True, exist_ok=True)
    im.save(cache)
    _WORLD_BASE = im
    return _WORLD_BASE


def global_land_overlay(opacity=.72):
    """Transparent high-chroma 1914 land/border layer, leaving the textured stage visible as ocean."""
    base=build_global_map().copy().convert("RGBA")
    rgb=np.asarray(base.convert("RGB"))
    mask=((rgb[:,:,1] > rgb[:,:,0]*1.25) & (rgb[:,:,1] > 68) & (rgb[:,:,2] > 68))
    alpha=(mask.astype(np.uint8)*int(255*opacity))
    base.putalpha(Image.fromarray(alpha,"L"))
    return base


def geo_to_canvas(lon, lat):
    x,y = map_xy(lon,lat,1)
    return (float(x),float(y))


def great_circle(lon1,lat1,lon2,lat2,n=88):
    """Spherical interpolation for decorative connection arcs, projected from real coordinates."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    l1, l2 = math.radians(lon1), math.radians(lon2)
    v1 = np.array([math.cos(p1)*math.cos(l1), math.cos(p1)*math.sin(l1), math.sin(p1)])
    v2 = np.array([math.cos(p2)*math.cos(l2), math.cos(p2)*math.sin(l2), math.sin(p2)])
    dot = float(np.clip(np.dot(v1,v2),-1,1)); omega = math.acos(dot)
    pts=[]
    for u in np.linspace(0,1,n):
        if omega < 1e-6:
            v=(1-u)*v1+u*v2
        else:
            v=math.sin((1-u)*omega)/math.sin(omega)*v1 + math.sin(u*omega)/math.sin(omega)*v2
        v=v/np.linalg.norm(v)
        lon=math.degrees(math.atan2(v[1],v[0])); lat=math.degrees(math.atan2(v[2],math.hypot(v[0],v[1])))
        pts.append(geo_to_canvas(lon,lat))
    return pts


def path_partial(draw, pts, p, color, width=3):
    n = max(2, min(len(pts), int(2 + (len(pts)-2)*max(0,min(1,p)))))
    draw.line(pts[:n], fill=color, width=width, joint="curve")


def label_panel(img, x, y, width, height, kicker, main, sub, alpha=1.0):
    a = int(238*max(0,min(1,alpha)))
    panel = Image.new("RGBA", (width,height), (0,0,0,0)); d=ImageDraw.Draw(panel)
    d.rounded_rectangle([0,0,width-1,height-1], 18, fill=(5,13,17,a), outline=(*GOLD,a), width=2)
    d.rectangle([0,0,9,height], fill=(*COPPER,a))
    d.text((34,24), kicker, font=font("IBMPlexMono-Bold.ttf",20), fill=(222,190,135,a))
    main_layer = X.gradient_fill(text_layer(main,"BebasNeue-Regular.ttf",150,fill=(255,255,255)), (255,238,194),(222,152,67))
    # Right-align the headline area to keep the map visible.
    panel.alpha_composite(main_layer, (32,54))
    d.text((38,height-42), sub, font=font("Oswald-Variable.ttf",29), fill=(239,233,215,a))
    X.put(img, panel, x+width/2, y+height/2, alpha=1.0, shadow=.55, sh_blur=18)


def draw_top_kicker(img, text, alpha=1.0, right_text=None):
    a=int(220*max(0,min(1,alpha)))
    d=ImageDraw.Draw(img,"RGBA")
    d.line([(84,78),(1836,78)], fill=(232,174,88,int(a*.45)), width=2)
    d.text((90,45), text, font=font("IBMPlexMono-Bold.ttf",22), fill=(241,225,193,a), anchor="lm")
    if right_text:
        d.text((1828,45), right_text, font=font("IBMPlexMono-Regular.ttf",18), fill=(181,203,195,a), anchor="rm")


def photo_scene(t):
    raw=Image.open(PHOTO).convert("RGB")
    # Fill 16:9, preserving the full archival scene as much as possible.
    bg=ImageOps.fit(raw,(W,H),method=Image.Resampling.LANCZOS,centering=(0.50,0.46)).convert("RGBA")
    # Quiet archival grade, not a false restoration.
    bg=ImageEnhance.Contrast(bg.convert("RGB")).enhance(1.12).convert("RGBA")
    z=1.0+0.045*ease_io(prog(t,0.15,3.25))
    bg=X.cam2d(bg,z=z,cx=.52,cy=.49,rot=-0.15+0.3*prog(t,0.15,3.25)).convert("RGBA")
    # Soft lower/left legibility wash; photo remains the hero.
    shade=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(shade)
    sd.rectangle([0,0,W,95],fill=(4,13,17,95))
    sd.rectangle([0,800,W,H],fill=(3,8,11,150))
    for k in range(7):
        sd.rectangle([0,730+k*15,W,746+k*15],fill=(3,8,11,max(0,10-k)))
    bg.alpha_composite(shade)
    # Editorial frame lines and a clear location/date caption.
    d=ImageDraw.Draw(bg,"RGBA")
    d.line([(88,98),(1832,98)],fill=(232,174,88,175),width=2)
    alpha=ease_out(prog(t,0.25,0.75))
    d.text((92,52),"NULTRACE",font=font("Inter-Black.ttf",25),fill=(245,231,202,int(255*alpha)),anchor="lm")
    d.text((260,52),"THE FIRST WORLD WAR",font=font("IBMPlexMono-Regular.ttf",18),fill=(223,206,167,int(230*alpha)),anchor="lm")
    d.text((96,866),"SARAJEVO",font=font("BebasNeue-Regular.ttf",72),fill=(250,239,215,int(255*alpha)),anchor="lm")
    d.text((99,938),"28 JUNE 1914  ·  CITY HALL",font=font("IBMPlexMono-Bold.ttf",27),fill=(231,173,88,int(255*alpha)),anchor="lm")
    d.text((99,1000),"Franz Ferdinand and Sophie leave Sarajevo City Hall.",font=font("Inter-Regular.ttf",27),fill=(235,230,215,int(235*alpha)),anchor="lm")
    d.text((1825,1030),"NATIONAL LIBRARY OF POLAND  /  WIKIMEDIA COMMONS  ·  PUBLIC DOMAIN",
           font=font("Inter-Regular.ttf",18),fill=(225,220,204,int(215*alpha)),anchor="rm")
    return bg


_WORLD_ENDPOINTS = [
    ("LONDON", -0.1276, 51.5072),
    ("PARIS", 2.3522, 48.8566),
    ("NEW YORK", -74.0060, 40.7128),
    ("CAIRO", 31.2357, 30.0444),
    ("TOKYO", 139.6917, 35.6895),
    ("CAPE TOWN", 18.4241, -33.9249),
]
_ROUTE_COLORS=[(245,185,82),(70,197,218),(226,100,88),(244,209,87),(178,118,230),(75,197,154)]
_SARAJEVO=(18.4131,43.8563)


def global_scene(t):
    base=build_global_map()
    frame=base.copy()
    # Draw routes and endpoints as a geographic visual metaphor. All endpoints sit on land.
    route_layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(route_layer,"RGBA")
    t0=3.08
    sar=geo_to_canvas(*_SARAJEVO)
    p0=prog(t,t0,t0+0.34)
    r=8+20*ease_io(p0)
    d.ellipse([sar[0]-r,sar[1]-r,sar[0]+r,sar[1]+r],fill=(237,172,83,100),outline=(255,223,160,230),width=3)
    for i,(name,lon,lat) in enumerate(_WORLD_ENDPOINTS):
        ta=t0+0.22+i*0.18; tb=ta+0.62
        if t<=ta: continue
        pts=great_circle(_SARAJEVO[0],_SARAJEVO[1],lon,lat,n=74)
        p=prog(t,ta,tb); rc=_ROUTE_COLORS[i]
        path_partial(d,pts,p,(*rc,225),width=4)
        if p>0.88:
            x,y=pts[-1]; pulse=.5+.5*math.sin(t*5+i)
            rr=5+4*pulse
            d.ellipse([x-rr-8,y-rr-8,x+rr+8,y+rr+8],outline=(*rc,125),width=2)
            d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=(*rc,255),outline=(255,244,210,255),width=2)
    # Glow only the active linework; the basemap itself remains legible.
    glow=route_layer.filter(ImageFilter.GaussianBlur(9))
    frame.alpha_composite(glow); frame.alpha_composite(route_layer)
    z=1.0+0.018*ease_io(prog(t,3.0,5.4))
    frame=X.cam2d(frame,z=z,cx=.5,cy=.51).convert("RGBA")
    alpha=ease_out(prog(t,3.05,3.45))
    draw_top_kicker(frame,"WORLD AT WAR  ·  1914–1918",alpha,"1914 POLITICAL BOUNDARIES")
    # Location label at Sarajevo; pin is explicitly on the land polygon.
    sx,sy=geo_to_canvas(*_SARAJEVO)
    d=ImageDraw.Draw(frame,"RGBA")
    d.text((sx+22,sy-16),"SARAJEVO",font=font("IBMPlexMono-Bold.ttf",19),fill=(255,229,181,235),anchor="lm",
           stroke_width=2,stroke_fill=(4,12,16,220))
    # The count sits over open Pacific water; it does not cover any major landmass.
    panel_alpha=ease_out(prog(t,3.18,3.60))
    panel=Image.new("RGBA",(540,218),(0,0,0,0)); pd=ImageDraw.Draw(panel)
    pa=int(238*panel_alpha)
    pd.rounded_rectangle([0,0,539,217],20,fill=(4,13,18,pa),outline=(232,174,88,int(pa*.9)),width=2)
    pd.rectangle([0,0,9,217],fill=(211,99,62,pa))
    count=X.gradient_fill(text_layer("30+","BebasNeue-Regular.ttf",158,fill=(255,255,255)),(255,236,180),(218,146,60))
    panel.alpha_composite(count,(28,18))
    pd.text((310,76),"NATIONS",font=font("BebasNeue-Regular.ttf",49),fill=(250,240,222,pa),anchor="lm")
    pd.text((310,126),"DECLARED WAR",font=font("Oswald-Variable.ttf",27),fill=(226,208,176,pa),anchor="lm")
    pd.text((310,176),"1914–1918",font=font("IBMPlexMono-Regular.ttf",17),fill=(220,179,112,pa),anchor="lm")
    X.put(frame,panel,365,824,alpha=1.0,shadow=.6,sh_blur=20)
    return frame


def stat_scene(t):
    # A quiet, non-graphic memorial treatment: no battlefield bodies or shock imagery.
    bg=X.stage(t,inner=(34,73,70),outer=(5,12,17),smoke_col=(146,87,43),cx=.48,cy=.42,
               smoke_amt=.18,seed=21,relief=.44,lift=1.0)
    # A faint global map behind the number, so the stat feels connected to the spread of the war.
    world=global_land_overlay(.78)
    world=X.cam2d(world,z=1.04+.012*prog(t,5.6,8.8),cx=.5,cy=.50).convert("RGBA")
    bg.alpha_composite(world)
    # Fine ledger/ruler marks, purely graphic; they do not encode fabricated counts.
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay,"RGBA")
    for x in range(130,1810,70):
        d.line([(x,790),(x,838 if x%3 else 858)],fill=(215,187,137,45),width=2)
    d.line([(125,790),(1802,790)],fill=(215,187,137,72),width=2)
    for k in range(6):
        y=235+k*90
        d.line([(100,y),(1820,y)],fill=(177,201,190,16),width=1)
    bg.alpha_composite(lay)
    # Text is kept above the rule marks and uses DEATHS, not casualties.
    p=ease_out(prog(t,5.65,6.15))
    num=X.gradient_fill(text_layer("~16,000,000","BebasNeue-Regular.ttf",142,fill=(255,255,255)),(255,244,221),(223,168,91))
    X.put(bg,num,W/2,430,alpha=p,scale=.94+.06*p,shadow=.70,sh_blur=28)
    d=ImageDraw.Draw(bg,"RGBA")
    d.line([(430,544),(1490,544)],fill=(232,174,88,int(210*p)),width=3)
    d.text((W/2,612),"ESTIMATED MILITARY + CIVILIAN DEATHS",font=font("Oswald-Variable.ttf",41),fill=(248,239,220,int(248*p)),anchor="mm")
    d.text((W/2,679),"THE TOTAL IS AN ESTIMATE; SOURCES AND DEFINITIONS VARY",font=font("IBMPlexMono-Regular.ttf",22),fill=(203,212,196,int(210*p)),anchor="mm")
    d.text((90,66),"THE ESTIMATE COUNTS DEATHS, NOT ALL CASUALTIES",font=font("IBMPlexMono-Bold.ttf",20),fill=(232,174,88,int(215*p)),anchor="lm")
    # A small, restrained pulse that never implies a precise per-person count.
    if t<8.9:
        q=prog(t,5.95,8.5)
        d.arc([W/2-420,870,W/2+420,1030],start=190,end=350,fill=(232,174,88,int(70*(1-q))),width=2)
    return bg


# The map labels and coordinates are taken from the existing GOLD WWI project.
DE="German Empire"; AH="Austro-Hungarian Empire"; RS="Serbia"; RU="Russian Empire"
FR="France"; UK="United Kingdom of Great Britain and Ireland"; BE="Belgium"
COL={DE:(220,57,47), AH:(240,128,36), RS:(50,141,239), RU:(26,174,137), FR:(110,85,224), UK:(193,66,166), BE:(242,210,49)}
LBL={DE:("GERMAN EMPIRE",10.5,51.2), AH:("AUSTRO-HUNGARY",17.5,47.5), RS:("SERBIA",21.0,43.6),
     RU:("RUSSIAN EMPIRE",33.0,55.5), FR:("FRANCE",2.6,46.9), UK:("BRITAIN",-1.6,52.7), BE:("BELGIUM",4.5,50.75)}
GEO=Geo({k:dict(color=COL[k],label=LBL[k],flag=None) for k in COL},
        {"SARAJEVO":(18.4131,43.8563),"VIENNA":(16.3738,48.2082),"BELGRADE":(20.4489,44.7866),
         "BERLIN":(13.4050,52.5200),"ST PETERSBURG":(30.3351,59.9343),"PARIS":(2.3522,48.8566),
         "LONDON":(-0.1276,51.5072),"BRUSSELS":(4.3517,50.8503)})


def draw_europe_network(ov,c):
    """Subtle alliance/decision lines on the accurate 1914 European map. No arrows implying inevitability."""
    t=c.t
    # Lines in paired tints are mnemonic, not a legal-treaty map; the film later explains the distinctions.
    pairs=[("BERLIN","VIENNA",(235,163,89)),("LONDON","PARIS",(111,213,197)),
           ("PARIS","ST PETERSBURG",(111,213,197)),("VIENNA","BELGRADE",(220,110,78))]
    alpha=0
    if t<11.15: alpha=prog(t,9.18,9.65)*(1-prog(t,10.75,11.15))
    elif t<14.45: alpha=.34+.18*math.sin((t-11.15)*2)
    else: alpha=.42+0.48*ease_io(prog(t,14.45,18.3))
    for i,(a,b,col) in enumerate(pairs):
        A=c.geo.wpt(a); B=c.geo.wpt(b)
        pts=M.arc_points(c.cam,A,B,bend=.18+0.04*i,n=50,t1=1.0)
        M.line_blend(ov,pts,(*col,int(170*alpha)),4 if i<3 else 3)
    # A growing, but restrained, web of possible next moves during the escalation question.
    if t>14.6:
        p=prog(t,14.65,18.25)
        extra=[("BERLIN","PARIS"),("BERLIN","ST PETERSBURG"),("LONDON","BRUSSELS"),("VIENNA","BELGRADE")]
        for i,(a,b) in enumerate(extra):
            q=prog(t,14.75+i*.33,15.5+i*.33)*p
            pts=M.arc_points(c.cam,c.geo.wpt(a),c.geo.wpt(b),bend=.25,n=60,t1=max(.02,q))
            if q>0.02: M.line_blend(ov,pts,(232,174,88,int(130*q)),3)


map_keys=[
    (8.78,cam_at(16.0,50.0,0.50,26,0),ease_out),
    (10.9,cam_at(15.4,49.5,0.66,29,0),ease_io),
    (14.45,cam_at(15.0,49.1,0.73,30,-0.8),ease_io),
    (18.82,cam_at(12.6,50.2,0.54,27,0),ease_io),
]
map_layers=[
    Custom(draw_europe_network),
    Label(DE,lambda t:prog(t,8.95,9.35)*(1-prog(t,18.1,18.7)),size=31,flag=False),
    Label(AH,lambda t:prog(t,8.95,9.35)*(1-prog(t,18.1,18.7)),size=29,flag=False),
    Label(RS,lambda t:prog(t,8.95,9.35)*(1-prog(t,18.1,18.7)),size=27,flag=False),
    Label(RU,lambda t:prog(t,9.05,9.4)*(1-prog(t,18.1,18.7)),size=28,flag=False),
    Label(FR,lambda t:prog(t,9.05,9.4)*(1-prog(t,18.1,18.7)),size=27,flag=False),
    Label(UK,lambda t:prog(t,9.05,9.4)*(1-prog(t,18.1,18.7)),size=27,flag=False),
    City("SARAJEVO",lambda t:prog(t,9.1,9.45),size=28,color=(255,194,102),side="l",pulse=.4,sub="BOSNIA"),
    City("VIENNA",lambda t:prog(t,9.5,9.85)*(1-prog(t,11.0,11.25)),size=26,color=(255,230,185),side="r"),
    City("BELGRADE",lambda t:prog(t,9.5,9.85)*(1-prog(t,11.0,11.25)),size=26,color=(255,230,185),side="l"),
    Headline(9.35,"1914","WERE ALLIANCES ENOUGH TO EXPLAIN IT?",t_out=11.18,y=90,accent=GOLD),
    Headline(11.7,None,"DID LEADERS MISREAD THEIR RIVALS?",t_out=14.48,y=90,accent=TEAL),
    Headline(14.95,None,"COULD THEY CONTROL THE NEXT MOVE?",t_out=18.60,y=90,accent=COPPER),
]
DECISION_SCENE=map_shot(8.78,18.90,GEO,map_keys,map_layers,base_fills=COL,whip_cam=False,
                        post=dict(z=(8.78,18.90,.025),hits=[],shake_amp=0))


def question_scene(t):
    # Editorial index-card graphic, not a historic document. Built to ask, not answer.
    bg=X.stage(t,inner=(36,78,73),outer=(5,12,16),smoke_col=(151,82,44),cx=.50,cy=.42,
               smoke_amt=.20,seed=41,relief=.46,lift=1.0)
    # High-chroma 1914 coast/land texture moves behind the editorial card; it is not a 1918 border claim.
    world=global_land_overlay(.66)
    world=X.cam2d(world,z=1.04+.012*prog(t,18.9,24.3),cx=.48+.008*math.sin(t*.45),cy=.50).convert("RGBA")
    bg.alpha_composite(world)
    # Single illuminated paper card with rule lines; no invented records, signatures, or figures.
    card_rgb=X.paper(1440,520,tint=(242,208,150))
    card=card_rgb.convert("RGBA")
    cd=ImageDraw.Draw(card,"RGBA")
    cd.rounded_rectangle([2,2,1437,517],14,outline=(243,232,208,255),width=4)
    cd.rectangle([0,0,15,520],fill=(185,69,47,255))
    cd.rectangle([1425,0,1440,520],fill=(38,138,148,255))
    cd.text((66,57),"THE QUESTION",font=font("IBMPlexMono-Bold.ttf",22),fill=(93,90,76,240),anchor="lm")
    cd.line([(66,94),(1370,94)],fill=(89,101,92,115),width=2)
    cd.line([(66,438),(1370,438)],fill=(89,101,92,80),width=2)
    # Ruled marks are decorative only; they encode no number or outcome.
    for x in range(88,1370,42):
        cd.line([(x,458),(x,474 if x%4 else 489)],fill=(76,93,86,72),width=2)
    # A red line progresses like a pencil stroke, not a tally of lives or territory.
    stroke=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(stroke)
    p=prog(t,19.0,19.45)
    sd.line([(280,796),(280+1360*ease_io(p),796)],fill=(183,68,48,220),width=4)
    glow=stroke.filter(ImageFilter.GaussianBlur(8)); bg.alpha_composite(glow); bg.alpha_composite(stroke)
    # The card slides into the evidence light, with restrained rotation and depth.
    q=ease_out(prog(t,18.88,19.36))
    breath=math.sin((t-19.0)*1.35)
    x=960+(1-q)*560+9*breath; y=520+(1-q)*35+4*breath
    card_scale=(1.02-.02*q)*(1+.004*math.sin((t-19.0)*1.1))
    X.put(bg,card,x,y,alpha=q,scale=card_scale,rot=-1.1*(1-q)+.10*breath,shadow=.7,sh_blur=24)
    # Swap a single question at each narrated beat.
    if t<21.45:
        msg="WHO WON?"; sz=144
    elif t<23.04:
        msg="WHAT DID VICTORY COST?"; sz=82
    else:
        msg="WHAT DID IT BUY?"; sz=104
    msg_layer=text_layer(msg,"BebasNeue-Regular.ttf",sz,fill=(25,42,41))
    # Put the heading on the paper surface; animate each change as a small ink reveal.
    starts={"WHO WON?":19.28,"WHAT DID VICTORY COST?":21.74,"WHAT DID IT BUY?":23.18}
    st=starts[msg]; fade=ease_out(prog(t,st,st+.22))
    X.put(bg,msg_layer,960,530,alpha=q*fade,shadow=.18,sh_blur=4)
    # A moving index stroke marks the active question without adding unsupported claims.
    underline=0
    if msg=="WHO WON?": underline=prog(t,19.5,20.05)*440
    elif msg=="WHAT DID VICTORY COST?": underline=prog(t,21.85,22.3)*780
    else: underline=prog(t,23.28,23.55)*540
    d=ImageDraw.Draw(bg,"RGBA")
    d.line([(960-underline/2,670),(960+underline/2,670)],fill=(186,72,49,int(210*q)),width=4)
    d.text((90,66),"VICTORY  ·  COST  ·  CONSEQUENCE",font=font("IBMPlexMono-Bold.ttf",20),fill=(233,200,149,210),anchor="lm")
    # A slow push through the evidence card keeps this interstitial moving rather than reading as a static slide.
    return X.cam2d(bg,z=1.0+.028*ease_io(prog(t,19.15,24.1)),cx=.50,cy=.50,rot=.035*math.sin((t-19.0)*.7)).convert("RGBA")


# Final hook landing: return to the accurate 1914 Europe map; no ending/outcome reveal.
PRE_KEYS=[
    (24.30,cam_at(15.0,50.0,.50,26,0),ease_out),
    (27.10,cam_at(18.0,47.0,.71,29,0),ease_io),
    (30.90,cam_at(18.42,43.9,.95,29,0),ease_io),
]
def draw_prewar_network(ov,c):
    t=c.t
    # Thin links only, not arrows: a visual cue that institutions and alignments existed beforehand.
    p=prog(t,24.8,26.3)*(1-prog(t,29.1,30.5))
    for i,(a,b,col) in enumerate([("BERLIN","VIENNA",(230,156,82)),("PARIS","ST PETERSBURG",(100,207,191)),("LONDON","PARIS",(100,207,191))]):
        pts=M.arc_points(c.cam,c.geo.wpt(a),c.geo.wpt(b),bend=.16,n=64,t1=1.0)
        M.line_blend(ov,pts,(*col,int(120*p)),3)
PRE_LAYERS=[
    Custom(draw_prewar_network),
    Label(DE,lambda t:prog(t,24.5,25.2)*(1-prog(t,30.0,30.6)),size=30,flag=False),
    Label(AH,lambda t:prog(t,24.5,25.2)*(1-prog(t,30.0,30.6)),size=29,flag=False),
    Label(RS,lambda t:prog(t,24.5,25.2)*(1-prog(t,30.0,30.6)),size=26,flag=False),
    Label(FR,lambda t:prog(t,24.5,25.2)*(1-prog(t,30.0,30.6)),size=27,flag=False),
    Label(UK,lambda t:prog(t,24.5,25.2)*(1-prog(t,30.0,30.6)),size=27,flag=False),
    City("SARAJEVO",lambda t:prog(t,27.15,27.55),size=31,color=(255,199,103),side="l",pulse=.7,sub="BOSNIA"),
    City("VIENNA",lambda t:prog(t,25.8,26.15)*(1-prog(t,27.0,27.3)),size=25,color=(255,232,192),side="r"),
    Headline(25.02,"EUROPE · 1914","BEFORE THE SHOT",t_out=30.75,y=88,accent=GOLD),
]
PRE_SCENE=map_shot(24.30,31.15,GEO,PRE_KEYS,PRE_LAYERS,base_fills=COL,whip_cam=False,
                   post=dict(z=(24.3,31.15,.02),hits=[],shake_amp=0,fade_black=(30.92,31.15)))

# SFX-only track: camera click, map stamp, and paper shift; no tonal bed or music.
def write_wav(path, audio, sr=44100):
    audio=np.asarray(audio,dtype=np.float32)
    audio=np.clip(audio,-1,1)
    pcm=(audio*32767).astype(np.int16)
    with wave.open(str(path),"wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(pcm.tobytes())


def create_sfx():
    BUILD.mkdir(parents=True,exist_ok=True)
    sr=44100; rng=np.random.default_rng(303)
    # Short, low-level transient camera/mechanism click — not a musical tone.
    n=int(.14*sr); t=np.arange(n)/sr
    click=(.28*np.exp(-t*65)*np.sin(2*np.pi*110*t)+.10*np.exp(-t*100)*rng.normal(0,1,n))
    click=np.concatenate([click,np.zeros(int(.18*sr))])
    write_wav(BUILD/"sfx_click.wav",click,sr)
    # Soft paper movement: filtered noise with two small swells; no pitch or loop.
    n=int(.56*sr); t=np.arange(n)/sr
    raw=rng.normal(0,1,n)
    filt=np.convolve(raw,np.ones(180)/180,mode="same")
    env=(np.sin(np.pi*np.clip(t/.56,0,1))**1.4)*np.exp(-t*1.1)
    paper=.48*filt/(np.max(np.abs(filt))+1e-6)*env
    write_wav(BUILD/"sfx_paper.wav",paper,sr)
    # Gentle soft stamp at the world-map statistic; short broadband impact, kept under narration.
    n=int(.25*sr); t=np.arange(n)/sr
    noise=rng.normal(0,1,n)
    stamp=(.25*np.exp(-t*35)*np.sin(2*np.pi*62*t)+.06*np.exp(-t*48)*noise)
    stamp=np.concatenate([stamp,np.zeros(int(.12*sr))])
    write_wav(BUILD/"sfx_stamp.wav",stamp,sr)


def mix_audio():
    create_sfx()
    ff=__import__("imageio_ffmpeg").get_ffmpeg_exe()
    cmd=[ff,"-y","-v","error","-i",str(VOICE),"-i",str(BUILD/"sfx_click.wav"),"-i",str(BUILD/"sfx_stamp.wav"),"-i",str(BUILD/"sfx_paper.wav"),
         "-filter_complex",
         f"[0:a]volume=1.0,adelay={int(VOICE_DELAY*1000)}:all=1[vo];"
         "[1:a]volume=0.16,adelay=150:all=1[click];"
         "[2:a]volume=0.12,adelay=3340:all=1[stamp];"
         "[3:a]volume=0.13,adelay=19300:all=1[paper];"
         "[vo][click][stamp][paper]amix=inputs=4:duration=longest:normalize=0,alimiter=limit=0.92,apad,atrim=0:31.15[a]",
         "-map","[a]","-ac","2","-ar","44100","-c:a","pcm_s16le",str(MIX)]
    subprocess.check_call(cmd)
    print("mixed narration + restrained SFX only (no music):",MIX)
    return str(MIX)


VISUALS=[
    (0.00,3.45,"photo",photo_scene),
    (3.45,5.62,"global",global_scene),
    (5.62,8.88,"stat",stat_scene),
    (8.78,18.90,"decision-map",DECISION_SCENE.fn),
    (18.90,24.30,"questions",question_scene),
    (24.30,31.15,"prewar-map",PRE_SCENE.fn),
]

def composite_frame(t):
    idx=0
    for i,(a,b,name,fn) in enumerate(VISUALS):
        if a<=t<b:
            idx=i; break
        if t>=b: idx=min(i+1,len(VISUALS)-1)
    a,b,name,fn=VISUALS[idx]
    curr=fn(t).convert("RGBA")
    if idx>0 and t<a+TRANSITION:
        pa,pb,pname,pfn=VISUALS[idx-1]
        prev=pfn(max(pa,pb-1/FPS)).convert("RGBA")
        q=ease_io(prog(t,a,a+TRANSITION))
        curr=Image.blend(prev,curr,q)
    if t<.34:
        curr=Image.blend(Image.new("RGBA",(W,H),(0,0,0,255)),curr,ease_io(prog(t,0,.34)))
    return curr


VIDEO=Video([Scene(0,DUR,composite_frame,"nultrace_wwi_hook")],DUR,build="ww1_hook_demo_v1",fps=FPS,grain=3.2,audio=str(MIX))
VIDEO.build=str(BUILD)


def encode_hook(out=OUT):
    """Low-memory H.264 encode. GOLD's default medium preset was OOM-killed on this 2-CPU sandbox."""
    if not MIX.exists():
        mix_audio()
    ff=__import__("imageio_ffmpeg").get_ffmpeg_exe()
    cmd=[ff,"-y","-v","error","-threads","1","-framerate",str(FPS),
         "-i",str(BUILD/"frames"/"f%05d.jpg"),"-i",str(MIX),
         "-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","veryfast","-tune","film",
         "-crf","21","-maxrate","8M","-bufsize","16M","-threads:v","1","-pix_fmt","yuv420p",
         "-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(out)]
    subprocess.check_call(cmd)
    print("wrote",out)
    return str(out)


def verify_marker_land():
    from shapely.geometry import Point,shape
    data=json.loads(WORLD_GEO.read_text())
    geoms=[]
    for f in data["features"]:
        try: geoms.append(shape(f["geometry"]))
        except Exception: pass
    checks={"Sarajevo":_SARAJEVO, **{n:(lo,la) for n,lo,la in _WORLD_ENDPOINTS}}
    bad=[]
    for name,(lon,lat) in checks.items():
        p=Point(lon,lat)
        if not any(g.buffer(.15).contains(p) for g in geoms): bad.append((name,lon,lat))
    if bad:
        raise RuntimeError(f"Map marker(s) fail the land-mask check: {bad}")
    print("LAND-MARKER CHECK OK:",", ".join(checks))


def main():
    BUILD.mkdir(parents=True,exist_ok=True)
    verify_marker_land()
    cmd=sys.argv[1] if len(sys.argv)>1 else "help"
    if cmd=="preview":
        # One still per beat, useful for design iteration.
        preview(VIDEO,[0.7,1.8,3.0,3.8,4.7,5.8,6.6,8.2,9.8,12.4,16.2,19.8,22.2,23.6,25.2,27.5,30.4])
    elif cmd=="sheet":
        times=[i*.5 for i in range(0,63)]
        sheet(VIDEO,times,"hook_contact_0.5s.jpg",cols=7,w=274)
    elif cmd=="render":
        render(VIDEO,workers=2)
    elif cmd=="encode":
        encode_hook(str(OUT))
    elif cmd=="all":
        mix_audio(); render(VIDEO,workers=2); encode_hook(str(OUT))
    elif cmd=="mix":
        mix_audio()
    else:
        print("usage: render_hook.py preview | sheet | mix | render | encode | all")

if __name__=="__main__":
    main()
