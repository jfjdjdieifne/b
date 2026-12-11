"""Nultrace WWI intro V5.1 — semantic micro-cues + authored transition handoffs.

This is a revision of the accepted V5 visual direction, not a rebuild of the film.
Keep the existing VO+SFX WAV byte-identical; no music is mixed. Render and encode
are separate commands so the low-memory sandbox does not OOM.

  python3 render_hook_v5_1.py preview
  python3 render_hook_v5_1.py sheet
  python3 render_hook_v5_1.py render
  python3 render_hook_v5_1.py encode
  python3 render_hook_v5_1.py info
"""
from __future__ import annotations
import sys, os, math, subprocess, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
MIX = ASSETS / "hook_mix_from_handoff.wav"
OUT = Path("/home/user/NULTRACE_WWI_Intro_Teaser_V5_1.mp4")
BUILD_NAME = "nultrace_wwi_intro_v5_1_micro_cues"
DUR = 49.06666666666667
FPS, W, H = 30, 1920, 1080
VOICE_OFFSET = 0.32

sys.path.insert(0, "/home/user/engine/gold")
sys.path.insert(0, "/home/user/engine")
sys.path.insert(0, str(HERE))
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
import fxkit as X
import mapkit as M
from patterns import Geo, Scene, cam_at, chain_break, ease_back
from timeline import Video, render, preview, sheet
from fxkit import font, text_layer, put, prog, ease_out, ease_io
import reference_render_hook as V1   # only its checked 1914 world-map builder is reused

# -----------------------------------------------------------------------------
# Project palette and VO timeline

CREAM = (246, 235, 214)
GOLD = (232, 174, 88)
COPPER = (211, 99, 62)
TEAL = (83, 164, 157)
INK = (7, 17, 22)
RED = (198, 47, 51)
WHITE = (250, 247, 238)

# Raw word timestamps from voice_hook_v4_en.words.md; V() adds the unchanged +0.32 s cue offset.
def V(t): return round(float(t) + VOICE_OFFSET, 6)

# -----------------------------------------------------------------------------
# Checked 1914 geography for the Europe scenes

DE, AH, RS, RU, FR, UK, BE = (
    "German Empire", "Austro-Hungarian Empire", "Serbia", "Russian Empire",
    "France", "United Kingdom of Great Britain and Ireland", "Belgium")
COUNTRY_COLORS = {
    DE: (198, 57, 56), AH: (225, 137, 50), RS: (66, 139, 207),
    RU: (51, 153, 128), FR: (80, 112, 205), UK: (151, 94, 166), BE: (230, 195, 77),
}
COUNTRY_LABELS = {
    DE: ("GERMANY", 10.5, 51.2), AH: ("AUSTRIA-HUNGARY", 17.5, 47.5),
    RS: ("SERBIA", 21.0, 43.6), RU: ("RUSSIA", 33.0, 55.5),
    FR: ("FRANCE", 2.6, 46.9), UK: ("BRITAIN", -1.6, 52.7), BE: ("BELGIUM", 4.5, 50.75),
}
FLAGS = {DE: "DE", AH: "AH", RS: "RS", RU: "RU", FR: "FR", UK: "UK", BE: "BE"}
CITY = {
    "LONDON": (-0.1276, 51.5072), "PARIS": (2.3522, 48.8566),
    "BERLIN": (13.4050, 52.5200), "VIENNA": (16.3738, 48.2082),
    "BELGRADE": (20.4489, 44.7866), "SARAJEVO": (18.4131, 43.8563),
    "ST PETERSBURG": (30.3351, 59.9343), "BRUSSELS": (4.3517, 50.8503),
}
GEO = Geo(
    {k: dict(color=COUNTRY_COLORS[k], label=COUNTRY_LABELS[k], flag=FLAGS[k]) for k in COUNTRY_COLORS},
    CITY,
)
EUROPE_CAM = cam_at(15.0, 50.0, 0.48, 27, -0.5)
EUROPE_BASE, _ = M.render_map(EUROPE_CAM, {k: (v, 1.0) for k, v in COUNTRY_COLORS.items()}, {}, night=0.0)
EUROPE_BASE = EUROPE_BASE.convert("RGBA")
EUROPE_NEUTRAL, _ = M.render_map(EUROPE_CAM, {}, {}, night=0.0)
EUROPE_NEUTRAL = EUROPE_NEUTRAL.convert("RGBA")

# -----------------------------------------------------------------------------
# Reusable graphic helpers

def _stage(t, key="blue"):
    if key == "red":
        return X.stage(t, inner=(125, 39, 31), outer=(22, 7, 8), smoke_col=(214, 100, 63),
                       cx=.48, cy=.42, smoke_amt=.29, seed=44, relief=.48, lift=1.18)
    if key == "gold":
        return X.stage(t, inner=(116, 73, 26), outer=(21, 10, 4), smoke_col=(221, 137, 57),
                       cx=.52, cy=.42, smoke_amt=.25, seed=31, relief=.50, lift=1.10)
    if key == "teal":
        return X.stage(t, inner=(37, 100, 102), outer=(5, 15, 21), smoke_col=(65, 150, 156),
                       cx=.48, cy=.42, smoke_amt=.22, seed=21, relief=.48, lift=1.03)
    return X.stage(t, inner=(33, 75, 91), outer=(5, 13, 20), smoke_col=(90, 133, 157),
                   cx=.49, cy=.42, smoke_amt=.22, seed=27, relief=.48, lift=1.08)

def _blend_in(base, overlay, alpha=1.0):
    if alpha <= 0: return base
    if alpha >= 1: base.alpha_composite(overlay); return base
    lay = overlay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * max(0, min(1, alpha)))))
    base.alpha_composite(lay)
    return base

def _text(img, text, xy, size, color=WHITE, family="BebasNeue-Regular.ttf", anchor="mm",
          stroke=3, stroke_color=(7, 14, 18, 220), alpha=1.0, track=0):
    if alpha <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.text(xy, text, font=font(family, size), fill=(*color, int(255*max(0,min(1,alpha)))),
           anchor=anchor, stroke_width=stroke, stroke_fill=stroke_color, spacing=4)
    if track:
        # Explicit tracking for monospaced/uppercase labels, drawn as single characters.
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        f = font(family, size); widths = [d.textlength(c, font=f) for c in text]
        total = sum(widths) + track * max(0, len(text)-1)
        x0 = xy[0] - total/2 if anchor == "mm" else xy[0]
        y0 = xy[1] - size/2
        x = x0
        for ch, cw in zip(text, widths):
            d.text((x, y0), ch, font=f, fill=(*color, int(255*max(0,min(1,alpha)))),
                   stroke_width=stroke, stroke_fill=stroke_color)
            x += cw + track
    img.alpha_composite(lay)

def _topline(img, left, right=None, alpha=0.96, accent=GOLD):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    a = int(230*max(0,min(1,alpha)))
    d.line([(74, 82), (1846, 82)], fill=(*accent, int(a*.6)), width=2)
    d.text((86, 46), left, font=font("IBMPlexMono-Bold.ttf", 21), fill=(*CREAM, a), anchor="lm",
           stroke_width=2, stroke_fill=(4,10,14,190))
    if right:
        d.text((1834, 46), right, font=font("IBMPlexMono-Regular.ttf", 18), fill=(220,225,218,a), anchor="rm",
               stroke_width=2, stroke_fill=(4,10,14,190))
    img.alpha_composite(lay)

def _line(img, pts, color, width=4, alpha=1.0, glow=0):
    if len(pts) < 2 or alpha <= 0: return
    lay = Image.new("RGBA", img.size, (0,0,0,0))
    ImageDraw.Draw(lay).line(pts, fill=(*color, int(255*max(0,min(1,alpha)))), width=width, joint="curve")
    if glow:
        g = lay.filter(ImageFilter.GaussianBlur(glow)); img.alpha_composite(g)
    img.alpha_composite(lay)

def _partial(pts, p):
    if len(pts) < 2: return pts
    p = max(0.0, min(1.0, p)); n = max(2, min(len(pts), int(2 + (len(pts)-2)*p)))
    return pts[:n]

def _dashed(img, pts, color, width=4, dash=14, gap=11, alpha=1.0, p=1.0):
    pts = _partial(pts, p)
    if len(pts) < 2: return
    lay = Image.new("RGBA", img.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    phase = 0.0; draw_on = True
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0]-a[0], b[1]-a[1]; length = math.hypot(dx,dy)
        if length < 1: continue
        ux, uy = dx/length, dy/length; pos = 0.0
        while pos < length:
            limit = dash if draw_on else gap
            step = min(length-pos, limit-phase)
            if draw_on and step > 0:
                d.line([(a[0]+ux*pos,a[1]+uy*pos),(a[0]+ux*(pos+step),a[1]+uy*(pos+step))],
                       fill=(*color,int(255*max(0,min(1,alpha)))),width=width)
            pos += step; phase += step
            if phase >= limit - .01:
                draw_on = not draw_on; phase = 0.0
    img.alpha_composite(lay)

def _city_xy(name, cam=EUROPE_CAM): return cam.fwd(*M.P(*CITY[name]))

def _map_pin(img, name, label=None, color=GOLD, alpha=1.0, size=25, side="r", dy=-20):
    if alpha <= 0: return
    x,y = _city_xy(name)
    M.pin(img,(x,y),color,r=8,pulse=0)
    if label:
        lx = x + (20 if side == "r" else -20)
        M.label(img,label,(lx,y+dy),size=size,color=CREAM,alpha=alpha,stroke=4,anchor="lm" if side == "r" else "rm")

def _arc(img, a, b, color, p=1.0, width=4, bend=.20, dashed=False, alpha=1.0, arrow=False):
    pts = M.arc_points(EUROPE_CAM, M.P(*a), M.P(*b), bend=bend, n=88, t1=max(.02,min(1,p)))
    if dashed:
        _dashed(img,pts,color,width=width,dash=14,gap=10,alpha=alpha,p=1.0)
    elif arrow:
        M.draw_arrow(img,pts,color=color,width=width,head=30,alpha=alpha,glow=True)
    else:
        _line(img,pts,color,width=width,alpha=alpha,glow=5)
    return pts

def _paper_label(text, size=25, color=(41,33,26), fill=(239,229,207,235), border=(111,81,55,190), pad=18):
    t = text_layer(text,"BebasNeue-Regular.ttf",size,fill=color,track=1)
    w,h=t.width+pad*2,t.height+pad
    card=Image.new("RGBA",(w,h),(0,0,0,0));d=ImageDraw.Draw(card)
    d.rounded_rectangle([0,0,w-1,h-1],10,fill=fill,outline=border,width=2)
    card.alpha_composite(t,((w-t.width)//2,(h-t.height)//2))
    return card

def _place_photo_card():
    raw = Image.open(ASSETS / "archduke_franz_ferdinand_sarajevo_national_library_pd.jpg").convert("RGB")
    card = X.paper_card(520, 650, tint=(241,232,208), r=18)
    photo = ImageOps.fit(raw,(460,270),method=Image.Resampling.LANCZOS,centering=(.48,.42)).convert("RGBA")
    card.alpha_composite(photo,(30,34))
    d = ImageDraw.Draw(card)
    d.line([(30,322),(490,322)],fill=(157,46,43,210),width=4)
    d.text((30,350),"FRANZ FERDINAND",font=font("BebasNeue-Regular.ttf",45),fill=(32,25,20))
    d.text((30,412),"ARCHDUKE · 1914",font=font("Oswald-Variable.ttf",30),fill=(102,67,42))
    d.text((30,500),"28 JUNE  ·  SARAJEVO",font=font("IBMPlexMono-Bold.ttf",22),fill=(157,42,41))
    d.rounded_rectangle([30,555,200,620],12,outline=(105,78,55,200),width=2)
    d.text((115,586),"ID FILE",font=font("BebasNeue-Regular.ttf",30),fill=(51,40,29),anchor="mm")
    return card

PHOTO_CARD = _place_photo_card()

# -----------------------------------------------------------------------------
# Scene 1: one shot → location → Europe begins moving

def _street_map_panel(t, static=False):
    w,h = 680,520
    panel = X.paper_card(w,h,tint=(238,226,198),r=18)
    d=ImageDraw.Draw(panel)
    d.text((34,24),"SARAJEVO",font=font("BebasNeue-Regular.ttf",39),fill=(41,31,24))
    d.text((36,69),"CITY PLAN · 1914",font=font("IBMPlexMono-Regular.ttf",17),fill=(99,75,54))
    d.line([(32,100),(648,100)],fill=(99,75,54,130),width=2)
    # Authored street plan: quiet secondary streets plus one emphasized route; not a claimed survey map.
    street=Image.new("RGBA",(w,h),(0,0,0,0));sd=ImageDraw.Draw(street)
    roads=[[(48,160),(175,184),(315,166),(610,196)],[(48,220),(195,244),(360,219),(635,250)],
           [(50,300),(200,281),(350,318),(620,297)],[(55,370),(210,348),(340,385),(625,365)],
           [(125,120),(145,230),(132,345),(165,455)],[(250,120),(272,210),(260,335),(292,450)],
           [(396,120),(372,220),(405,330),(392,454)],[(530,125),(548,225),(522,345),(558,450)]]
    for idx,road in enumerate(roads): sd.line(road,fill=(88,74,57,105 if idx%2 else 145),width=3 if idx%2 else 4,joint="curve")
    # A single route draws from the Sarajevo locator into the later Europe map.
    route_p=1.0 if static else ease_out(prog(t,1.28,2.56))
    route=[(108,405),(190,365),(265,338),(333,286),(438,247),(548,208)]
    pts=_partial(route,route_p)
    if len(pts)>1: sd.line(pts,fill=(190,48,50,220),width=6,joint="curve")
    px,py=route[min(len(route)-1,max(0,int(route_p*(len(route)-1))))]
    r=14+12*(.5+.5*math.sin(t*5)) if not static else 16
    sd.ellipse([px-r-4,py-r-4,px+r+4,py+r+4],outline=(190,48,50,200),width=3)
    sd.ellipse([px-9,py-9,px+9,py+9],fill=(196,47,51,255),outline=(255,245,225,255),width=3)
    panel.alpha_composite(street)
    # The city plan crossfades into the same pin on the actual 1914 Europe map on “Europe”.
    q=0.0 if static else ease_io(prog(t,2.60,3.15))
    if q>0:
        inner=EUROPE_BASE.resize((620,348),Image.Resampling.LANCZOS).convert("RGBA")
        map_layer=inner.copy()
        map_layer.putalpha(map_layer.getchannel("A").point(lambda v:int(v*q)))
        panel.alpha_composite(map_layer,(30,142))
        reveal=Image.new("RGBA",inner.size,(0,0,0,0));rd=ImageDraw.Draw(reveal)
        # Same Sarajevo pin at the map location; its route now has continental context.
        mx,my=_city_xy("SARAJEVO")
        ix=30+mx*620/W; iy=142+my*348/H
        rr=10+7*(1 if static else .5+.5*math.sin(t*5))
        rd.ellipse([ix-rr-4,iy-rr-4,ix+rr+4,iy+rr+4],outline=(198,47,51,int(220*q)),width=3)
        rd.ellipse([ix-8,iy-8,ix+8,iy+8],fill=(198,47,51,int(255*q)),outline=(255,245,225,int(255*q)),width=3)
        # Outward lines on “starts / move”.
        mprog=1.0 if static else ease_out(prog(t,3.18,4.10))
        for nm,col in [("VIENNA",GOLD),("BERLIN",COPPER),("BELGRADE",TEAL)]:
            ax,ay=ix,iy
            bx,by=_city_xy(nm); bx=30+bx*620/W; by=142+by*348/H
            n=max(2,int(2+(40-2)*mprog));line=[(ax+(bx-ax)*k/39,ay+(by-ay)*k/39) for k in range(n)]
            rd.line(line,fill=(*col,int(225*q)),width=3)
            x,y=line[-1];rd.ellipse([x-5,y-5,x+5,y+5],fill=(*col,int(255*q)))
        panel.alpha_composite(reveal,(30,142))
        d=ImageDraw.Draw(panel)
        d.rectangle([0,0,w,116],fill=(238,226,198,255))
        d.text((34,24),"EUROPE · 1914",font=font("BebasNeue-Regular.ttf",39),fill=(41,31,24))
        d.text((36,69),"ONE EVENT · A WIDER SYSTEM",font=font("IBMPlexMono-Regular.ttf",17),fill=(99,75,54))
        d.line([(32,100),(648,100)],fill=(99,75,54,130),width=2)
    return panel

def opening_scene(t, static=False, reveal_system=False):
    img=_stage(t,"red")
    _topline(img,"NULTRACE · THE FIRST WORLD WAR","28 JUNE 1914",alpha=.95,accent=(220,170,93))
    p=1.0 if static else ease_out(prog(t,.06,.52))
    card=PHOTO_CARD.copy()
    put(img,card,430-(1-p)*120,560+(1-p)*55,alpha=p,scale=.88+.12*p,rot=-2.2+1.2*p,shadow=.66,sh_blur=16)
    mp=1.0 if static else ease_out(prog(t,1.18,1.62))
    panel=_street_map_panel(t,static=static)
    put(img,panel,1370+(1-mp)*160,560+(1-mp)*65,alpha=mp,scale=.90+.10*mp,rot=1.3-1.1*mp,shadow=.66,sh_blur=18)
    # “One shot in Sarajevo”: only one impact marker is visible, placed in the city plan.
    if static:
        pshot=1.0
    else:
        pshot=ease_out(prog(t,V(0.48),V(1.50)))
    if pshot>0:
        sx,sy=1160,560
        rr=16+95*ease_out(prog(t,V(0.48),V(1.18)))
        overlay=Image.new("RGBA",img.size,(0,0,0,0));od=ImageDraw.Draw(overlay)
        od.ellipse([sx-rr,sy-rr*.56,sx+rr,sy+rr*.56],outline=(255,202,119,int(200*pshot)),width=4)
        od.ellipse([sx-9,sy-9,sx+9,sy+9],fill=(198,47,51,int(255*pshot)),outline=(255,245,225,int(255*pshot)),width=3)
        img.alpha_composite(overlay)
    # “And” is a true connector: one continuous ink line bridges the photo ID and map pin.
    q=1.0 if static else ease_out(prog(t,V(2.24),V(2.86)))
    if q>0:
        path=[(670,540),(800,525),(945,535),(1080,548),(1160,560)]
        pts=_partial(path,q)
        _line(img,pts,GOLD,width=5,alpha=.88,glow=7)
        if len(pts)>1:
            x,y=pts[-1];M.pin(img,(x,y),GOLD,r=8,pulse=0)
    # “Already in place” is saved for the rewind, where the same route's underlayer is revealed.
    if reveal_system:
        lay=Image.new("RGBA",img.size,(0,0,0,0))
        _line(lay,[(980,430),(1190,420),(1360,470),(1510,445)],TEAL,4,.52,0)
        _line(lay,[(1020,650),(1160,625),(1350,660),(1530,625)],GOLD,4,.55,0)
        img.alpha_composite(lay)
    X.dust(img,t,n=36,seed=19,color=(247,211,153),amt=.46)
    return img

# -----------------------------------------------------------------------------
# Scene 2: chain-break pattern (unchanged GOLD unit) + explicit contrast/causal cues

CHAIN = chain_break(
    4.55, 8.85,
    # Keep the GOLD unit's timed headline inside its safe width. “But” is the divider;
    # “one” stays attached to the single Sarajevo source node; the snap visualizes “cannot explain”.
    [("ONE",V(4.80),(255,192,105)),("ASSASSINATION",V(4.94),WHITE)],
    [("AH","AUSTRIA-HUNGARY"),("RS","SERBIA"),("RU","RUSSIA"),("DE","GERMANY"),("FR","FRANCE"),("UK","BRITAIN")],
    V(5.78), ("NOT A SINGLE CAUSE",V(6.76)), "WORLD WAR", V(7.96),
    stage=dict(inner=(32,72,134),outer=(4,10,24),smoke_col=(78,142,190),smoke_amt=.23,seed=18)
)

def chain_scene(t):
    img=CHAIN(t).convert("RGBA")
    # A single Sarajevo source node remains visible while the chain breaks.
    p=ease_out(prog(t,V(4.94),V(5.50)))
    if p>0:
        badge=_paper_label("SARAJEVO · ONE SHOT",25,fill=(237,225,199,240))
        put(img,badge,290,454,alpha=p,scale=.86+.14*p,rot=-1.2,shadow=.45,sh_blur=8)
        _line(img,[(290,485),(315,530),(380,570)],COPPER,4,p,3)
        M.pin(img,(380,570),COPPER,r=8,pulse=0)
    # “But” makes a visible contrast pivot: a broken brass rule separates the single event from the wider chain.
    bp=ease_out(prog(t,V(4.80),V(5.12)))
    if bp>0 and t<V(5.50):
        lay=Image.new("RGBA",img.size,(0,0,0,0));d=ImageDraw.Draw(lay)
        aa=int(215*(1-prog(t,V(5.18),V(5.50))))
        xmid=int(960-220+440*bp)
        d.line([(xmid-210,405),(xmid-70,405)],fill=(238,184,95,aa),width=4)
        d.line([(xmid+70,405),(xmid+210,405)],fill=(238,184,95,aa),width=4)
        d.ellipse([xmid-215,400,xmid-205,410],fill=(238,184,95,aa))
        d.ellipse([xmid+205,400,xmid+215,410],fill=(238,184,95,aa))
        img.alpha_composite(lay)
        butp=bp*(1-prog(t,V(5.18),V(5.50)))
        _text(img,"BUT",(xmid,380),42,(255,192,105),alpha=butp,stroke=4)
    # “Explain” reorganizes the fallen links into three distinct factors; the single-cause path stays broken.
    cp=ease_out(prog(t,V(6.76),V(7.18)))
    if cp>0:
        labels=[("ALLIANCES",520),("MOBILISATION",960),("IMPERIAL RIVALRIES",1400)]
        for text,cx in labels:
            card=_paper_label(text,25,fill=(235,227,207,238))
            put(img,card,cx,935,alpha=cp,scale=.88+.12*cp,shadow=.35,sh_blur=6)
    return img

# -----------------------------------------------------------------------------
# Scene 3: alliance map — solid treaty and dashed entente lines remain distinct

def alliance_scene(t):
    img=EUROPE_BASE.copy()
    # camera drift is applied to the entire map composition so labels and routes stay registered.
    p=ease_io(prog(t,8.85,12.35))
    # Country/capital labels stay sparse and land-anchored.
    _topline(img,"EUROPE · 1914","ALLIANCES PULL CAPITALS TOGETHER",alpha=.97,accent=GOLD)
    starts=[("BERLIN","VIENNA",GOLD,V(9.35),False),
            ("PARIS","ST PETERSBURG",TEAL,V(9.52),False),
            ("LONDON","PARIS",(220,226,214),V(9.70),True),
            ("LONDON","ST PETERSBURG",(220,226,214),V(9.90),True)]
    for a,b,col,st,dashed in starts:
        q=ease_out(prog(t,st,st+.58))
        pts=M.arc_points(EUROPE_CAM,M.P(*CITY[a]),M.P(*CITY[b]),bend=.18,n=84,t1=max(.02,q))
        if q>0:
            if dashed:_dashed(img,pts,col,width=4,dash=14,gap=10,alpha=.95)
            else:_line(img,pts,col,4,.95,glow=6)
            # A small travel bead makes the relation active, not a static line.
            if st<t<st+.9:
                x,y=pts[-1];M.pin(img,(x,y),col,r=6,pulse=0)
    # Pins and labels for the named capitals.
    for nm,label,col,side in [("LONDON","LONDON",(215,221,207),"l"),("PARIS","PARIS",TEAL,"l"),
                              ("BERLIN","BERLIN",COPPER,"r"),("VIENNA","VIENNA",GOLD,"r"),
                              ("ST PETERSBURG","ST PETERSBURG",TEAL,"r")]:
        alpha=ease_out(prog(t,V(9.24),V(9.75)))
        _map_pin(img,nm,label,col,alpha,size=26,side=side,dy=-22)
    # Government markers are pulled into a crisis boundary on “pull / into”.
    center=(M.P(15.3,49.2)); cx,cy=EUROPE_CAM.fwd(*center)
    pp=ease_out(prog(t,V(9.96),V(11.10)))
    if pp>0:
        # The crisis boundary is drawn first; markers travel across it rather than teleporting.
        M.ring(img,(cx,cy),74+26*math.sin(t*5),RED,width=5,alpha=.36+.45*pp)
        for nm,col in [("BERLIN",COPPER),("VIENNA",GOLD),("LONDON",(220,226,214))]:
            sx,sy=_city_xy(nm)
            q=prog(t,V(9.96),V(11.10))
            x=sx+(cx-sx)*q; y=sy+(cy-sy)*q
            M.draw_arrow(img,[(sx,sy),(x,y)],color=col,width=5,head=18,alpha=.46,glow=False)
            M.pin(img,(x,y),col,r=7,pulse=0)
    if t>=V(11.10):
        pcr=ease_out(prog(t,V(11.10),V(11.60)))
        _text(img,"CRISIS",(cx,cy-104),36,RED,anchor="mm",alpha=pcr,stroke=4)
    # Correct legend. Labels are large enough to read; key distinguishes treaty from entente.
    leg=Image.new("RGBA",img.size,(0,0,0,0));d=ImageDraw.Draw(leg)
    d.rounded_rectangle([65,925,620,1030],18,fill=(6,13,20,210),outline=(238,222,190,80),width=2)
    d.line([(96,963),(174,963)],fill=(*GOLD,245),width=5)
    d.text((195,963),"FORMAL ALLIANCE",font=font("IBMPlexMono-Bold.ttf",18),fill=(*CREAM,245),anchor="lm")
    _dashed(leg,[(96,1000),(174,1000)],(220,226,214),width=4,dash=10,gap=8,alpha=.95)
    d.text((195,1000),"ENTENTE",font=font("IBMPlexMono-Bold.ttf",18),fill=(*CREAM,245),anchor="lm")
    img.alpha_composite(leg)
    img=X.cam2d(img,z=1.0+.018*ease_io(prog(t,8.85,12.35)),cx=.5+.01*math.sin(p*math.pi),cy=.50,rot=-.12+.24*p).convert("RGBA")
    return img

# -----------------------------------------------------------------------------
# Scene 4: three decision cards + physical wager + next-step advance + stamp

def _make_decision_card(title,subtitle,color,icon_kind):
    w,h=390,540
    c=X.paper_card(w,h,tint=(242,233,211),r=18)
    d=ImageDraw.Draw(c)
    d.rounded_rectangle([2,2,w-3,258],16,fill=(*color,255))
    d.rectangle([0,236,w,268],fill=(*color,255))
    icon=X.icon(icon_kind,190,col=(255,249,231),acc=(34,28,24))
    c.alpha_composite(icon,((w-190)//2,25))
    d.text((w/2,318),title,font=font("BebasNeue-Regular.ttf",56 if len(title)<12 else 49),fill=(27,22,18),anchor="mm")
    for i,line in enumerate(X.wrap(subtitle,"Oswald-Variable.ttf",28,w-50)):
        d.text((w/2,388+i*36),line,font=font("Oswald-Variable.ttf",28),fill=(90,61,40),anchor="mm")
    return c

DECISION_CARDS=[
    _make_decision_card("ULTIMATUM","Vienna's final demand",(209,129,53),"scroll"),
    _make_decision_card("MOBILISE","Armies take the next step",(39,147,131),"soldiers"),
    _make_decision_card("WAR","The gamble: it will be the last",(196,49,57),"plan"),
]
LAST_STAMP=X.stamp("LAST STEP?",35,color=(185,42,48),rot=-6,w_pad=34)

def decision_scene(t):
    img=_stage(t,"gold")
    _topline(img,"A SERIES OF DECISIONS","JULY–AUGUST 1914",alpha=.96,accent=GOLD)
    targets=[(360,590),(960,590),(1560,590)]
    starts=[12.35,V(12.90),V(14.26)]
    # The rail is revealed left-to-right; each card is born from the previous decision.
    rail_p=ease_out(prog(t,V(12.90),V(14.46)))
    rail=Image.new("RGBA",img.size,(0,0,0,0));rd=ImageDraw.Draw(rail)
    x0,x1=targets[0][0],targets[2][0]
    rd.line([(x0,890),(x0+(x1-x0)*rail_p,890)],fill=(202,155,78,170),width=4)
    for i,(cx,cy) in enumerate(targets):
        if t>=starts[i]:
            q=ease_out(prog(t,starts[i],starts[i]+.30))
            # “next / step” advances the middle card along the rail, visibly not by a camera zoom.
            advance=22*ease_io(prog(t,V(14.26),V(14.46))) if i==1 else 0
            y=cy+(1-q)*280
            put(img,DECISION_CARDS[i],cx+advance,y,alpha=min(1,q*1.8),scale=.92+.08*q,
                rot=(1-q)*(7 if i%2 else -7),shadow=.64,sh_blur=15)
            # Small connector pins on the rail make order explicit.
            if rail_p>0:
                x=cx+advance
                M.pin(img,(x,890),[GOLD,TEAL,RED][i],r=7,pulse=0)
    # “Leaders gamble”: a brass wager token rolls toward the next-step card.
    gp=ease_out(prog(t,V(12.94),V(13.42)))
    if gp>0:
        cx=960;cy=365+165*(1-gp)
        overlay=Image.new("RGBA",(110,110),(0,0,0,0));d=ImageDraw.Draw(overlay)
        d.ellipse([8,8,102,102],fill=(200,151,61,255),outline=(255,232,170,255),width=5)
        d.ellipse([21,21,89,89],outline=(113,68,24,210),width=3)
        d.text((55,55),"?",font=font("BebasNeue-Regular.ttf",58),fill=(79,47,20),anchor="mm")
        put(img,overlay,cx,cy,alpha=gp,rot=360*gp,shadow=.55)
    # A narrow moving highlight marks “the next step” in the queue.
    if t>=V(14.26):
        q=ease_out(prog(t,V(14.26),V(14.46)))
        x=960+q*600
        M.ring(img,(x,890),25,GOLD,width=4,alpha=.55)
    # “Last” lands as an actual stamp on the lower white area of the WAR card, below its subtitle.
    sp=ease_out(prog(t,V(15.16),V(15.48)))
    if sp>0:
        put(img,LAST_STAMP,1560,810,alpha=min(1,sp*1.5),scale=2.0-1.0*sp,rot=-6,shadow=.45,sh_blur=6)
        M.ring(img,(1560,810),34+42*sp,RED,width=4,alpha=.60*(1-sp))
    X.dust(img,t,n=32,seed=24,color=(255,225,167),amt=.40)
    return img

# -----------------------------------------------------------------------------
# Scene 5: war begins; control fails; routes branch

def fronts_scene(t):
    img=EUROPE_BASE.copy()
    _topline(img,"FROM ONE CRISIS TO SEPARATE FRONTS","1914",alpha=.96,accent=RED)
    # “But” reverses the apparent last-card trajectory. The routes begin only after the threshold.
    if t>=V(16.38):
        bp=ease_out(prog(t,V(16.38),V(16.70)))
        if bp>0:
            tab=_paper_label("LAST STEP?",30,fill=(240,229,208,236))
            put(img,tab,1570,180,alpha=1-bp,scale=1.08-.08*bp,rot=4*(1-bp),shadow=.40)
            _line(img,[(1390,180),(1570,180)],RED,5,bp,3)
    # “Once” is a gate; the marker crosses it at “war begins”.
    gate_p=ease_out(prog(t,V(16.66),V(17.22)))
    if gate_p>0:
        gate=Image.new("RGBA",img.size,(0,0,0,0));d=ImageDraw.Draw(gate)
        x=960
        d.line([(x,250),(x,720)],fill=(255,231,182,int(210*gate_p)),width=5)
        d.ellipse([x-20,470,x+20,510],fill=(RED[0],RED[1],RED[2],int(255*gate_p)),outline=(255,244,222,int(255*gate_p)),width=3)
        img.alpha_composite(gate)
    war_p=ease_out(prog(t,V(17.34),V(17.66)))
    if war_p>0:
        center=_city_xy("SARAJEVO")
        M.ring(img,center,35+180*ease_out(prog(t,V(17.34),V(18.15))),RED,width=6,alpha=.78*(1-.3*war_p))
    # Different fronts draw out in their own directions; no single route implies inevitability.
    routes=[("VIENNA","BELGRADE",COPPER,V(17.44),.22),
            ("BERLIN","PARIS",RED,V(17.66),.32),
            ("BERLIN","ST PETERSBURG",GOLD,V(18.02),.26),
            ("VIENNA","SARAJEVO",TEAL,V(18.26),.18)]
    for a,b,col,st,bend in routes:
        q=ease_out(prog(t,st,st+.72))
        if q>0:
            pts=M.arc_points(EUROPE_CAM,M.P(*CITY[a]),M.P(*CITY[b]),bend=bend,n=90,t1=max(.02,q))
            M.draw_arrow(img,pts,color=col,width=12,head=30,alpha=.80,glow=True,outline=(10,17,22))
    for nm,lab,col,side in [("SARAJEVO","SARAJEVO",COPPER,"l"),("VIENNA","VIENNA",GOLD,"r"),
                            ("BERLIN","BERLIN",RED,"r"),("PARIS","PARIS",TEAL,"l"),
                            ("ST PETERSBURG","ST PETERSBURG",GOLD,"r")]:
        _map_pin(img,nm,lab,col,alpha=ease_out(prog(t,V(17.0),V(17.5))),size=24,side=side,dy=-20)
    # The control rail appears on “who can control”; its handles fail while the fronts keep moving.
    cp=ease_out(prog(t,V(18.66),V(19.22)))
    if cp>0:
        panel=Image.new("RGBA",(img.width,img.height),(0,0,0,0));d=ImageDraw.Draw(panel)
        d.rounded_rectangle([80,830,610,1010],20,fill=(5,12,17,205),outline=(229,216,190,150),width=2)
        d.text((112,858),"CONTROL?",font=font("BebasNeue-Regular.ttf",35),fill=(241,230,209,235),anchor="lm")
        for j,x in enumerate([205,345,485]):
            d.ellipse([x-17,922-17,x+17,922+17],fill=(31,25,19,255),outline=(232,174,88,240),width=4)
            lever=math.sin((t-19.0)*8+j)*23 if t>19.0 else 0
            d.line([(x,922),(x+lever,882)],fill=(225,213,187,240),width=7)
            d.ellipse([x+lever-8,874,x+lever+8,890],fill=(RED[0],RED[1],RED[2],245))
        # On “control”, handles disconnect from the moving route; branches continue unsteered.
        fail=ease_out(prog(t,V(19.22),V(19.55)))
        if fail>0:
            d.line([(164,994),(530,994)],fill=(RED[0],RED[1],RED[2],int(210*fail)),width=5)
            d.line([(333,966),(370,1002)],fill=(255,220,200,int(240*fail)),width=4)
            d.line([(370,966),(333,1002)],fill=(255,220,200,int(240*fail)),width=4)
        img.alpha_composite(panel)
    # “Where it goes?” writes its own forks on the map while the control panel is inert.
    if t>=V(19.36):
        wp=ease_out(prog(t,V(19.36),V(20.18)))
        _text(img,"WHERE DOES IT GO?",(1230,930),42,WHITE,anchor="mm",alpha=wp,stroke=4)
        fork=[(1180,735),(1280,680),(1410,650),(1515,585),(1650,555)]
        pts=_partial(fork,wp)
        if len(pts)>1:_line(img,pts,RED,6,.88,4)
    img=X.cam2d(img,z=1.0+.024*ease_io(prog(t,16.45,20.85)),cx=.49+.015*math.sin(t),cy=.5,rot=-.1+.2*prog(t,16.45,20.85)).convert("RGBA")
    return img

# -----------------------------------------------------------------------------
# Scene 6: global roll call; the 1914–18 rail is deliberately unfinished

WORLD_BASE = None
WORLD_POINTS = [
    ("UNITED STATES",-98.0,38.0,(222,110,83),V(21.55)),
    ("BRITAIN",-1.6,52.5,(232,174,88),V(21.75)),
    ("EGYPT / AFRICA",31.0,26.0,(81,179,167),V(21.95)),
    ("OTTOMAN FRONT",35.0,39.0,(211,99,62),V(22.15)),
    ("JAPAN",139.0,36.0,(118,198,186),V(22.35)),
    ("SOUTH AFRICA",25.0,-29.0,(90,180,160),V(22.55)),
    ("AUSTRALIA",134.0,-25.0,(118,198,186),V(22.75)),
]

def _world_xy(lon,lat): return V1.geo_to_canvas(lon,lat)

def world_scene(t):
    global WORLD_BASE
    if WORLD_BASE is None: WORLD_BASE=V1.build_global_map().copy().convert("RGBA")
    img=WORLD_BASE.copy()
    # “Before it is over”: the time rail's 1918 endpoint stays ahead of the playhead.
    _topline(img,"DECLARATIONS ACROSS THE WAR","REPRESENTATIVE ANCHORS",alpha=.95,accent=GOLD)
    for i,(name,lon,lat,col,st) in enumerate(WORLD_POINTS):
        q=ease_out(prog(t,st,st+.35))
        if q<=0: continue
        x,y=_world_xy(lon,lat)
        M.ring(img,(x,y),8+28*q,col,width=3,alpha=.55*(1-q))
        M.pin(img,(x,y),col,r=8,pulse=0)
        # Labels are selectively staggered, enlarged for mobile legibility, and kept clear of one another.
        if q>.65:
            layout={
                "UNITED STATES":(18,-22,"lm"), "BRITAIN":(22,-22,"lm"),
                "EGYPT / AFRICA":(-16,27,"rm"), "OTTOMAN FRONT":(22,-27,"lm"),
                "JAPAN":(-18,-22,"rm"), "SOUTH AFRICA":(18,26,"lm"),
                "AUSTRALIA":(-20,22,"rm"),
            }
            dx,dy,anchor=layout[name]
            M.label(img,name,(x+dx,y+dy),size=24,color=CREAM,alpha=min(1,(q-.55)/.3),stroke=4,anchor=anchor)
    # Counter: a threshold passes thirty and resolves to 30+, not an exact total.
    cp=ease_out(prog(t,V(22.76),V(23.42)))
    panel=Image.new("RGBA",(430,245),(0,0,0,0));d=ImageDraw.Draw(panel)
    d.rounded_rectangle([0,0,429,244],18,fill=(5,11,16,235),outline=(232,174,88,230),width=3)
    d.rectangle([0,0,429,10],fill=(198,47,51,255))
    if cp<.92: num=str(int(round(30*cp)))
    else:num="30+"
    d.text((54,54),num,font=font("BebasNeue-Regular.ttf",124),fill=(236,183,92,255),anchor="lm")
    d.text((246,84),"NATIONS",font=font("BebasNeue-Regular.ttf",48),fill=WHITE,anchor="lm")
    d.text((246,137),"DECLARE WAR",font=font("Oswald-Variable.ttf",27),fill=(236,226,205,245),anchor="lm")
    d.text((54,205),"A ROLL CALL, NOT A COMPLETE LIST",font=font("IBMPlexMono-Regular.ttf",14),fill=(210,212,201,205),anchor="lm")
    put(img,panel,284,744,alpha=ease_out(prog(t,V(22.76),V(23.08))),shadow=.58,sh_blur=18)
    # Time rail: moving marker stops short of 1918 on “before it is over”.
    rail=Image.new("RGBA",img.size,(0,0,0,0));rd=ImageDraw.Draw(rail)
    x0,x1=575,1815;y=961
    rd.line([(x0,y),(x1,y)],fill=(230,177,91,210),width=3)
    for lab,frac in [("1914",0),("1915",.34),("1917",.72),("1918",1)]:
        x=x0+(x1-x0)*frac
        rd.line([(x,y-11),(x,y+11)],fill=(247,226,183,210),width=3)
        rd.text((x,y+30),lab,font=font("IBMPlexMono-Bold.ttf",18),fill=(233,227,209,230),anchor="mm")
    q=ease_out(prog(t,V(21.14),V(23.90)))
    hx=x0+(x1-x0)*(.08+.78*q)
    rd.ellipse([hx-13,y-13,hx+13,y+13],fill=(198,47,51,255),outline=(255,243,216,255),width=3)
    # 1918 remains clearly ahead; a cap marks the uncompleted period.
    rd.line([(x1-44,y-31),(x1-44,y+31)],fill=(245,238,221,180),width=2)
    img.alpha_composite(rail)
    if t>V(21.14):
        p=ease_out(prog(t,V(21.14),V(21.46)))
        _text(img,"BEFORE THE END",(1210,875),24,CREAM,alpha=p,stroke=2,stroke_color=(4,12,16,220),family="IBMPlexMono-Bold.ttf")
    X.dust(img,t,n=44,seed=41,color=(186,225,221),amt=.32)
    return img

# -----------------------------------------------------------------------------
# Scene 7: estimate ledger; two categories remain distinct and the number remains approximate

LEDGER = X.paper_card(1480,630,tint=(239,229,207),r=20)

def ledger_scene(t):
    img=_stage(t,"teal")
    # A quiet, low-opacity map connects the human scale to the previous world map without becoming a photo background.
    if WORLD_BASE is not None:
        ghost=WORLD_BASE.copy(); ghost.putalpha(ghost.getchannel("A").point(lambda v:int(v*.24))); img.alpha_composite(ghost)
    card=LEDGER.copy();d=ImageDraw.Draw(card)
    d.rectangle([0,0,1479,9],fill=(197,47,51,255))
    d.text((54,35),"ONE ESTIMATE",font=font("IBMPlexMono-Bold.ttf",22),fill=(118,66,43))
    d.text((54,93),"MILITARY",font=font("BebasNeue-Regular.ttf",47),fill=(48,41,34))
    d.text((780,93),"CIVILIAN",font=font("BebasNeue-Regular.ttf",47),fill=(48,41,34))
    # These are symbolic, non-counting marks; no single mark is a person.
    for colx,accent,phase in [(125,(162,59,50),0),(850,(64,131,126),.18)]:
        q=ease_out(prog(t,V(26.70+phase),V(27.60+phase)))
        for row in range(3):
            yy=174+row*53
            for j in range(7):
                px=colx+j*54
                alpha=int(190*q*(.72+.28*math.sin(t*2+j+row)))
                d.line([(px,yy),(px,yy+29)],fill=(*accent,alpha),width=4)
            # separators are rules, not numeric axes.
            d.line([(colx-18,yy+39),(colx+360,yy+39)],fill=(91,81,67,70),width=2)
    d.line([(738,150),(738,375)],fill=(116,98,76,100),width=3)
    d.text((738,272),"+",font=font("BebasNeue-Regular.ttf",75),fill=(147,91,51),anchor="mm")
    # Number resolves as an approximation; “around” never snaps to false precision.
    q=ease_out(prog(t,V(28.36),V(29.72)))
    num=text_layer("≈16,000,000","BebasNeue-Regular.ttf",116,fill=(31,31,29))
    mask=Image.new("L",num.size,0);md=ImageDraw.Draw(mask);md.rectangle([0,0,int(num.width*q),num.height],fill=255)
    num.putalpha(Image.eval(num.getchannel("A"),lambda v:v))
    num.putalpha(ImageChops_multiply(num.getchannel("A"),mask))
    card.alpha_composite(num,(190,410))
    d=ImageDraw.Draw(card)
    d.text((190,555),"ESTIMATED MILITARY + CIVILIAN DEATHS",font=font("Oswald-Variable.ttf",27),fill=(81,67,52))
    # Source/definition tabs move apart at “vary” without inventing conflicting totals.
    tp=ease_out(prog(t,V(31.34),V(32.0)))
    for i,label in enumerate(["SOURCE","SCOPE","DEFINITION"]):
        tx=420+i*310+(i-1)*tp*70
        tab=_paper_label(label,20,fill=(224,215,197,245),border=(116,102,83,180),pad=14)
        put(card,tab,tx,607,alpha=tp,scale=.92+.08*tp,shadow=.25,sh_blur=4)
    # Small, clear caveat inside safe margins.
    d.text((1450,602),"SYMBOLIC MARKS · NOT TO SCALE",font=font("IBMPlexMono-Regular.ttf",14),fill=(95,83,67),anchor="rm")
    put(img,card,960,555,alpha=ease_out(prog(t,25.45,25.85)),scale=.94+.06*ease_out(prog(t,25.45,26.25)),shadow=.70,sh_blur=20)
    X.dust(img,t,n=28,seed=52,color=(221,224,196),amt=.26)
    return img

# ImageChops imported lazily to keep module imports simple.
def ImageChops_multiply(a,b):
    from PIL import ImageChops
    return ImageChops.multiply(a,b)

# -----------------------------------------------------------------------------
# Scene 8: Versailles sheet; ceasefire, unresolved balance, cost, consequence

TREATY = X.paper_card(1500,700,tint=(242,233,212),r=18)
# Compact, legible treaty sheet carried into the rewind; do not use the blank paper template.
TREATY_MINI = TREATY.copy()
_mini_d = ImageDraw.Draw(TREATY_MINI)
_mini_d.rectangle([0,0,1499,10],fill=(198,47,51,255))
_mini_d.text((64,36),"TREATY OF VERSAILLES",font=font("BebasNeue-Regular.ttf",58),fill=(154,49,46))
_mini_d.text((68,110),"PEACE TERMS · 28 JUNE 1919",font=font("IBMPlexMono-Bold.ttf",21),fill=(56,49,39))
_mini_d.line([(64,157),(1436,157)],fill=(76,67,54,110),width=2)
_mini_d.text((68,190),"THE GUNS FALL SILENT",font=font("IBMPlexMono-Regular.ttf",20),fill=(80,72,59))
_mini_d.line([(74,270),(1244,270)],fill=(104,101,89,150),width=3)
_mini_d.text((76,610),"SIGNATURE",font=font("IBMPlexMono-Regular.ttf",16),fill=(96,79,58))
_mini_d.line([(185,604),(340,598),(520,610),(690,598),(900,608),(1120,596),(1390,602)],fill=(45,73,107,225),width=5,joint="curve")
_mini_d.text((750,670),"A PEACE SIGNED — CONSEQUENCES STILL UNRESOLVED",font=font("IBMPlexMono-Regular.ttf",22),fill=(74,67,55),anchor="mm")
def treaty_scene(t):
    img=_stage(t,"blue")
    card=TREATY.copy();d=ImageDraw.Draw(card)
    d.rectangle([0,0,1499,10],fill=(198,47,51,255))
    d.text((64,38),"TREATY OF VERSAILLES",font=font("BebasNeue-Regular.ttf",58),fill=(154,49,46))
    d.text((68,112),"PEACE TERMS · 28 JUNE 1919",font=font("IBMPlexMono-Bold.ttf",21),fill=(56,49,39))
    d.line([(64,157),(1436,157)],fill=(76,67,54,110),width=2)
    # The front line stops exactly on “silent”; it does not imply that all consequences end.
    stop=ease_out(prog(t,V(33.80),V(34.42)))
    d.text((68,198),"THE GUNS FALL SILENT",font=font("IBMPlexMono-Regular.ttf",20),fill=(80,72,59))
    yfront=284
    if stop<1:
        d.line([(74,yfront),(74+1170*(1-stop),yfront)],fill=(183,57,52,220),width=6)
        for k in range(7):
            x=120+k*155
            d.line([(x,yfront-20),(x,yfront+20)],fill=(121,53,47,165),width=3)
    else:
        d.line([(74,yfront),(1244,yfront)],fill=(104,101,89,110),width=3)
    # “Who has really won?” balance: both sides remain level and unanswered.
    bp=ease_out(prog(t,V(35.30),V(36.52)))
    bx,by=1090,410
    d.line([(bx,by-112),(bx,by+65)],fill=(126,95,52,220),width=8)
    d.polygon([(bx-34,by-106),(bx+34,by-106),(bx,by-145)],fill=(174,131,64,245))
    d.line([(bx-222,by-66),(bx+222,by-66)],fill=(134,101,56,230),width=7)
    for sx in [-1,1]:
        xx=bx+sx*190
        d.line([(xx,by-66),(xx,by+15),(xx-62,by+60),(xx+62,by+60)],fill=(132,100,57,205),width=4)
        d.arc([xx-73,by+30,xx+73,by+108],0,180,fill=(132,100,57,230),width=5)
        d.ellipse([xx-32,by+18,xx+32,by+80],fill=(211,167,90,225),outline=(104,75,35,240),width=3)
    # The balance stays level; question mark appears, no winner is asserted.
    _text(card,"WHO HAS REALLY WON?",(560,388),42,(38,32,26),alpha=bp,stroke=1,stroke_color=(255,255,255,80))
    # “Cost” opens a ledger field beneath the scale.
    cp=ease_out(prog(t,V(38.0),V(38.52)))
    if cp>0:
        d.rounded_rectangle([70,495,815,642],12,fill=(226,216,194,190),outline=(124,95,64,170),width=2)
        d.text((98,512),"WHAT DID VICTORY COST?",font=font("BebasNeue-Regular.ttf",34),fill=(80,51,40))
        for i in range(5):
            xx=112+i*128
            d.line([(xx,580),(xx,619)],fill=(143,63,54,int(210*cp)),width=5)
    # The signature line becomes an outgoing motion path on “set in motion”.
    mp=ease_out(prog(t,V(39.98),V(40.70)))
    d.text((76,664),"SIGNATURE",font=font("IBMPlexMono-Regular.ttf",16),fill=(96,79,58))
    if mp>0:
        pts=[(185,648),(340,642),(520,654),(690,642),(900,652),(1120,640),(1390,646)]
        n=max(2,int(2+(len(pts)-2)*mp))
        d.line(pts[:n],fill=(45,73,107,225),width=5,joint="curve")
        if mp<1:
            x,y=pts[n-1];d.ellipse([x-7,y-7,x+7,y+7],fill=(198,47,51,255))
    _text(card,"A PEACE SIGNED — CONSEQUENCES STILL UNRESOLVED",(750,670),22,(74,67,55),family="IBMPlexMono-Regular.ttf",alpha=.84,stroke=0)
    put(img,card,960,550,alpha=ease_out(prog(t,32.60,32.95)),scale=.96+.04*ease_out(prog(t,32.60,33.20)),shadow=.70,sh_blur=20)
    # Page label/date tab, not an archival photo.
    stamp=X.stamp("VERSAILLES · 1919",36,color=(174,49,48),rot=6,w_pad=32)
    put(img,stamp,1515,248,alpha=ease_out(prog(t,32.9,33.4)),scale=.95,shadow=.3,sh_blur=4)
    X.dust(img,t,n=26,seed=62,color=(224,224,203),amt=.24)
    return img

# -----------------------------------------------------------------------------
# Scene 9: a true rewind; the phrase is embodied action, not a normal cut

def rewind_scene(t):
    img=_stage(t,"blue")
    _topline(img,"TRACE THE CONSEQUENCE BACKWARD","28 JUNE 1914 · PRE-SHOT STATE",alpha=.96,accent=GOLD)
    # Versailles sheet is carried forward from the previous shot as a small physical object.
    mini=TREATY_MINI.resize((570,266),Image.Resampling.LANCZOS).convert("RGBA")
    put(img,mini,465,310,alpha=.96,scale=1.0,rot=-1.2,shadow=.52,sh_blur=11)
    # Signature/ink path, carried continuously from treaty into the rewind rail.
    path=[(180,540),(360,522),(540,538),(720,523),(900,539),(1080,525),(1260,540),(1450,520),(1700,538)]
    rev=ease_out(prog(t,V(42.90),V(44.12)))
    # Forward-drawn ink before the rewind cue; it visibly retracts as “go back” is spoken.
    forward=1.0-ease_out(prog(t,V(43.68),V(44.12)))
    if t<V(43.68): forward=ease_out(prog(t,V(40.20),V(42.70)))
    n=max(2,int(2+(len(path)-2)*max(.02,forward)))
    _line(img,path[:n],(55,91,129),5,.92,glow=4)
    # Magnifying glass searches and follows the line at “to find out”.
    mp=ease_io(prog(t,V(41.98),V(42.70)))
    if mp>0:
        x=1470-930*mp;y=502+18*math.sin(mp*math.pi)
        lens=X.icon("magnifier",130,col=(236,205,145),acc=RED)
        put(img,lens,x,y,alpha=mp,scale=.85+.15*mp,rot=-10+8*mp,shadow=.45)
        M.ring(img,(x-12,y-18),40+18*mp,GOLD,width=3,alpha=.55)
    # “We have to”: latch closes around one track and rules out random direction changes.
    latch=ease_out(prog(t,V(43.30),V(43.84)))
    if latch>0:
        lay=Image.new("RGBA",img.size,(0,0,0,0));d=ImageDraw.Draw(lay)
        x=1330-250*latch
        d.rounded_rectangle([x-28,500,x+28,580],12,fill=(166,122,56,int(235*latch)),outline=(255,233,174,int(255*latch)),width=4)
        d.line([(x,518),(x,562)],fill=(42,35,25,int(255*latch)),width=7)
        img.alpha_composite(lay)
    # A reverse-running date rail makes “go back” unmistakable.
    rail=Image.new("RGBA",img.size,(0,0,0,0));d=ImageDraw.Draw(rail)
    x0,x1=370,1600;y=760
    d.line([(x0,y),(x1,y)],fill=(234,181,97,190),width=4)
    d.text((x1,y+42),"VERSAILLES · 1919",font=font("IBMPlexMono-Bold.ttf",18),fill=(230,220,199,220),anchor="rm")
    d.text((x0,y+42),"SARAJEVO · 1914",font=font("IBMPlexMono-Bold.ttf",18),fill=(230,220,199,220),anchor="lm")
    # Reverse playhead moves from right to left only on the words “go back”.
    rb=ease_io(prog(t,V(43.68),V(44.68)))
    play_x=x1-(x1-x0)*rb
    d.ellipse([play_x-14,y-14,play_x+14,y+14],fill=(198,47,51,255),outline=(255,244,220,255),width=3)
    # The underlying pre-existing alliance system is revealed on “already in place”.
    ap=ease_out(prog(t,V(44.50),V(45.62)))
    if ap>0:
        layer=Image.new("RGBA",img.size,(0,0,0,0))
        # A compact map inset is unmasked beneath the later treaty/decision surface.
        inset=EUROPE_BASE.resize((730,410),Image.Resampling.LANCZOS).convert("RGBA")
        inset.putalpha(inset.getchannel("A").point(lambda v:int(v*.86*ap)))
        img.alpha_composite(inset,(595,290))
        # Show pre-existing formal/entente lines before the event, not an inevitable route.
        for a,b,col,dashed in [("BERLIN","VIENNA",GOLD,False),("PARIS","ST PETERSBURG",TEAL,False),
                               ("LONDON","PARIS",CREAM,True),("LONDON","ST PETERSBURG",CREAM,True)]:
            pts=M.arc_points(EUROPE_CAM,M.P(*CITY[a]),M.P(*CITY[b]),bend=.18,n=80,t1=1.0)
            scaled=[(595+x*730/W,290+y*410/H) for x,y in pts]
            if dashed:_dashed(img,scaled,col,width=3,dash=12,gap=9,alpha=.78*ap)
            else:_line(img,scaled,col,4,.84*ap,glow=3)
        # Cards reverse to their earlier order and settle under the network.
        for i,label in enumerate(["WAR PLAN","MOBILISATION","ULTIMATUM"]):
            p=ease_out(prog(t,V(44.50+i*.16),V(45.10+i*.16)))
            tab=_paper_label(label,22,fill=(238,229,209,245),border=(122,92,60,180),pad=16)
            put(img,tab,710+i*250,680,alpha=ap*p,scale=.88+.12*p,rot=(i-1)*2,shadow=.4,sh_blur=5)
    # “Before the shot”: a calendar reaches the pre-event date and the impact ripple contracts to one pin.
    bp=ease_out(prog(t,V(45.66),V(46.46)))
    cal=Image.new("RGBA",(300,322),(0,0,0,0));cd=ImageDraw.Draw(cal)
    cd.rounded_rectangle([2,2,297,319],18,fill=(241,231,208,255),outline=(76,63,47,255),width=3)
    cd.rounded_rectangle([2,2,297,91],18,fill=(198,47,51,255));cd.rectangle([2,66,297,96],fill=(198,47,51,255))
    cd.text((150,48),"JUNE 1914",font=font("BebasNeue-Regular.ttf",42),fill=WHITE,anchor="mm")
    cd.text((150,201),"28",font=font("BebasNeue-Regular.ttf",138),fill=(23,20,18),anchor="mm")
    cd.text((150,277),"SUNDAY",font=font("BebasNeue-Regular.ttf",36),fill=(145,51,49),anchor="mm")
    put(img,cal,1520,504,alpha=bp,scale=.82+.18*bp,rot=2*(1-bp),shadow=.5)
    _text(img,"−1,826 DAYS",(1520,730),38,WHITE,alpha=bp,stroke=4)
    shotp=ease_out(prog(t,V(46.00),V(46.78)))
    if shotp>0:
        x,y=EUROPE_CAM.fwd(*M.P(*CITY["SARAJEVO"]))
        sx,sy=700+x*730/W,290+y*410/H
        for k in range(3):
            r=(1-shotp)*(30+k*24)
            if r>1:M.ring(img,(sx,sy),r,COPPER,width=3,alpha=.7*(1-shotp))
        M.pin(img,(sx,sy),COPPER,r=8,pulse=0)
    # The closing composition bookends the opening; the system remains visible underneath.
    if t>=V(46.78):
        p=ease_out(prog(t,V(46.78),V(47.22)))
        openimg=opening_scene(3.7,static=True,reveal_system=True)
        img=Image.blend(img,openimg,p)
        _text(img,"BEFORE THE SHOT",(960,940),42,CREAM,alpha=p,stroke=4)
    # Fade to black; the final two frames are forced pure black in composite().
    if t>48.55:
        img=Image.blend(img,Image.new("RGBA",(W,H),(0,0,0,255)),ease_io(prog(t,48.55,49.00)))
    X.dust(img,t,n=26,seed=73,color=(207,221,226),amt=.22)
    return img

# -----------------------------------------------------------------------------
# Semantic transition bridges: each has an outgoing element → transformation → incoming element

SEGMENTS=[
    (0.00,4.55,opening_scene,"opening"),
    (4.55,8.85,chain_scene,"chain"),
    (8.85,12.35,alliance_scene,"alliances"),
    (12.35,16.45,decision_scene,"decisions"),
    (16.45,20.85,fronts_scene,"fronts"),
    (20.85,25.45,world_scene,"world"),
    (25.45,32.60,ledger_scene,"ledger"),
    (32.60,41.10,treaty_scene,"treaty"),
    (41.10,DUR,rewind_scene,"rewind"),
]
TRANSITION_HALF=.18

def _bridge_overlay(img,index,t,q):
    """Draw the named visual handoff over the transition, never a generic wipe alone."""
    q=max(0,min(1,q)); d=ImageDraw.Draw(img,"RGBA")
    if index==0:  # Sarajevo route becomes the first chain link.
        pts=[(1160,560),(1040,560),(940,570),(830,590),(720,600)]
        pp=ease_io(q);n=max(2,int(2+(len(pts)-2)*pp))
        _line(img,pts[:n],GOLD,6,.92,glow=7)
        x,y=pts[n-1];M.pin(img,(x,y),COPPER,r=9,pulse=0)
    elif index==1:  # loose chain links resolve into the alliance/capital network.
        pp=ease_io(q)
        for a,b,col in [("BERLIN","VIENNA",GOLD),("PARIS","ST PETERSBURG",TEAL)]:
            pts=M.arc_points(EUROPE_CAM,M.P(*CITY[a]),M.P(*CITY[b]),bend=.18,n=80,t1=max(.02,pp))
            _line(img,pts,col,4,.74,glow=5)
        if q>.55:
            cx,cy=EUROPE_CAM.fwd(*M.P(15.3,49.2));M.ring(img,(cx,cy),48+48*q,RED,width=4,alpha=.75*(1-q))
    elif index==2:  # alliance lines pull down into the card rail.
        pp=ease_io(q)
        for i,x0 in enumerate([720,960,1200]):
            x1=[360,960,1560][i]
            pts=[(x0,520),(x0+(x1-x0)*.5,650),(x1,850)]
            _line(img,_partial(pts,pp),[GOLD,TEAL,RED][i],5,.85,glow=5)
            if len(_partial(pts,pp))>1:
                x,y=_partial(pts,pp)[-1];M.pin(img,(x,y),[GOLD,TEAL,RED][i],r=7,pulse=0)
    elif index==3:  # LAST STEP? stamp impact expands into front arrows.
        pp=ease_out(q);cx,cy=1560,810
        M.ring(img,(cx,cy),35+450*pp,RED,width=6,alpha=.85*(1-q))
        for angle in [-2.45,-1.7,-.75]:
            r=280*pp;ex=cx+math.cos(angle)*r;ey=cy+math.sin(angle)*r
            _line(img,[(cx,cy),(ex,ey)],RED,5,.78*pp,glow=4)
    elif index==4:  # European arrows continue through the frame as the world map opens.
        pp=ease_io(q);pts=[(1530,525),(1670,500),(1800,470),(1940,445)]
        _line(img,_partial(pts,pp),GOLD,6,.9,glow=7)
        if len(_partial(pts,pp))>1:
            x,y=_partial(pts,pp)[-1];M.pin(img,(x,y),GOLD,r=8,pulse=0)
    elif index==5:  # world markers lift and become ledger tally marks.
        pp=ease_io(q)
        for x,y in [(720,490),(880,525),(1040,475),(1200,510),(1360,475)]:
            yy=y+(285-y)*pp
            d.line([(x,yy-18),(x,yy+18)],fill=(232,174,88,int(230*(1-.25*q))),width=4)
            d.ellipse([x-6,yy-6,x+6,yy+6],fill=(198,47,51,int(245*(1-q))))
    elif index==6:  # ledger's rule becomes the treaty page edge.
        pp=ease_out(q);x0=960-740*pp;x1=960+740*pp
        d.rounded_rectangle([x0,260,x1,850],18,outline=(241,229,203,int(190*pp)),width=4)
        d.line([(x0+45,340),(x1-45,340)],fill=(198,47,51,int(180*pp)),width=5)
    elif index==7:  # signature ink reverses into the same dated rail.
        pp=1-ease_io(q);pts=[(1680,540),(1450,530),(1230,545),(1010,530),(790,545),(570,530),(350,545)]
        _line(img,_partial(pts,pp),TEAL,5,.86,glow=5)
        if pp>0:
            x,y=_partial(pts,pp)[-1];M.pin(img,(x,y),RED,r=7,pulse=0)
    return img

def composite_frame(t):
    t=max(0.0,min(DUR-1/FPS,float(t)))
    # Semantically matched transition overlap; outgoing/incoming are each clamped at the cut.
    for i in range(1,len(SEGMENTS)):
        a=SEGMENTS[i][0]
        if a-TRANSITION_HALF <= t <= a+TRANSITION_HALF:
            pa,pb,pfn,_=SEGMENTS[i-1];ca,cb,cfn,_=SEGMENTS[i]
            q=ease_io(prog(t,a-TRANSITION_HALF,a+TRANSITION_HALF))
            prev_t=min(pb-1/FPS,max(pa,t))
            next_t=max(ca,min(cb-1/FPS,t))
            A=pfn(prev_t).convert("RGBA");B=cfn(next_t).convert("RGBA")
            out=Image.blend(A,B,q)
            return _bridge_overlay(out,i-1,t,q)
    for a,b,fn,_ in SEGMENTS:
        if a<=t<b:return fn(t).convert("RGBA")
    return rewind_scene(DUR-1/FPS).convert("RGBA")

VIDEO=Video([Scene(0,DUR,composite_frame,"nultrace_wwi_micro_cues_v5_1")],DUR,
            build=BUILD_NAME,fps=FPS,grain=2.7,audio=str(MIX))

# -----------------------------------------------------------------------------
# File operations and checks

def _sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def verify_inputs():
    if not MIX.exists():raise FileNotFoundError(f"Required exact VO+SFX source mix missing: {MIX}")
    mix_hash=_sha(MIX)
    expected="f81a92f4c08b900adf0c84143eb927ba0c64eb5d6ad3492b74c14ff547e015f8"
    if mix_hash!=expected:raise RuntimeError(f"Mix hash mismatch: {mix_hash}")
    vo_hash=_sha(ASSETS/"voice_hook_v4_en.mp3")
    print(f"VO SHA-256 {vo_hash}; mix SHA-256 {mix_hash}; exact source WAV retained; no music.")
    return True

def encode_v5_1(out=OUT):
    verify_inputs()
    ff=__import__("imageio_ffmpeg").get_ffmpeg_exe()
    frames=Path(VIDEO.build)/"frames"/"f%05d.jpg"
    cmd=[ff,"-y","-v","error","-threads","1","-framerate",str(FPS),"-i",str(frames),"-i",str(MIX),
         "-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","veryfast","-tune","film",
         "-crf","20","-maxrate","14M","-bufsize","28M","-threads:v","2","-pix_fmt","yuv420p",
         "-c:a","aac","-b:a","192k","-movflags","+faststart",str(out)]
    subprocess.check_call(cmd)
    print("WROTE",out,"bytes",out.stat().st_size,"sha256",_sha(out))
    return out

def main():
    cmd=sys.argv[1] if len(sys.argv)>1 else "help"
    BUILD=Path(VIDEO.build);BUILD.mkdir(parents=True,exist_ok=True)
    if cmd=="preview":
        ts=[.5,1.3,2.8,3.9,5.3,6.1,7.4,8.6,9.8,10.7,11.8,12.8,13.4,14.3,15.6,16.7,17.7,19.2,
            20.3,21.3,22.1,23.3,24.6,25.8,27.2,29.2,31.6,33.8,35.8,38.3,40.5,41.3,42.5,43.7,44.3,
            45.2,46.2,47.5,48.7,49.0]
        preview(VIDEO,ts)
    elif cmd=="sheet":
        ts=[i*.5 for i in range(int(DUR*2)+1)]
        sheet(VIDEO,ts,"v5_1_micro_cue_contact_0.5s.jpg",cols=6,w=320)
    elif cmd=="render":
        verify_inputs()
        render(VIDEO,workers=2)
    elif cmd=="encode":encode_v5_1()
    elif cmd=="info":
        verify_inputs();print("dur",DUR,"fps",FPS,"frames",round(DUR*FPS),"out",OUT)
    else:print("usage: render_hook_v5_1.py preview | sheet | render | encode | info")

if __name__=="__main__":main()
