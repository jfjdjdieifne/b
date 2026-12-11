"""Nultrace WWI intro v2 — kinetic editorial direction built on the existing GOLD map/timeline engine.

Commands: preview | sheet | mix | render | encode | all
The edit keeps the approved historical hook and no-music rule; only the teaser is being revised.
"""
import sys, math, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
BUILD = Path("/home/user/build/ww1_hook_demo_v2")
OUT = HERE / "NULTRACE_WWI_Intro_Teaser_V2.mp4"
VOICE = ASSETS / "voice_hook_v5_en.mp3"
MIX = BUILD / "hook_mix_v2.wav"
VOICE_COMPACT = BUILD / "voice_compact_v2.wav"
SFX_TRACK = BUILD / "sfx_track_v2.wav"
WORLD_GEO = Path("/home/user/engine/assets/geo/world_1914.geojson")

# Reuse the working GOLD-derived 1914 map, camera, texture, fonts and timeline helpers.
sys.path.insert(0, str(HERE))
import render_hook as r
from patterns import map_label as draw_map_label

W, H, FPS = r.W, r.H, r.FPS
DUR = 37.60
VOICE_DELAY = 0.18
TRANSITION = 0.27
GOLD = (236, 183, 97)
COPPER = (223, 92, 66)
TEAL = (64, 205, 200)
PALE = (245, 235, 213)
INK = (8, 15, 20)

# Use only the unwatermarked National Library of Poland public-domain photograph; alternates carry visible LIFE marks or uncertain terms.
PHOTO_MAIN = Image.open(r.PHOTO).convert("RGB")
PHOTO_MAIN_FIT = ImageOps.fit(PHOTO_MAIN, (W, H), method=Image.Resampling.LANCZOS, centering=(.52, .48))
PHOTO_MAIN_FIT = ImageEnhance.Contrast(PHOTO_MAIN_FIT).enhance(1.10)


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(t): return r.ease_io(clamp(t))
def prog(t, a, b): return clamp((t-a)/max(1e-6, b-a))
def mix(a, b, p): return a + (b-a)*p


def draw_text(base, text, cx, cy, size, color=PALE, font_name="BebasNeue-Regular.ttf",
              alpha=1.0, scale=1.0, rot=0, shadow=.35, stroke=0, stroke_fill=INK):
    if alpha <= .001: return
    layer = r.text_layer(text, font_name, size, fill=color, stroke=stroke, stroke_fill=stroke_fill)
    r.X.put(base, layer, cx, cy, alpha=alpha, scale=scale, rot=rot, shadow=shadow, sh_blur=12)


def draw_chip(base, x, y, w, h, text, accent=GOLD, alpha=1.0, size=23, fill=(5, 14, 20, 220)):
    if alpha <= .001: return
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(p, "RGBA")
    a = int(255*alpha)
    d.rounded_rectangle((1, 1, w-2, h-2), 12, fill=(*fill[:3], int(fill[3]*alpha)), outline=(*accent, a), width=2)
    d.rectangle((1, 1, 8, h-2), fill=(*accent, a))
    d.text((22, h//2), text, font=r.font("IBMPlexMono-Bold.ttf", size), fill=(245, 236, 217, a), anchor="lm")
    r.X.put(base, p, x+w/2, y+h/2, alpha=1.0, shadow=.25, sh_blur=8)


def title_hit(base, t, text, start, end, cx, cy, size, color=PALE, accent=GOLD, direction=1,
              font_name="BebasNeue-Regular.ttf", out_start=None, out_end=None):
    p = r.ease_out(prog(t, start, end))
    if out_start is not None:
        p *= 1-ease(prog(t,out_start,out_end or (out_start+.20)))
    if p <= 0: return
    dx = direction*(1-p)*240
    # compact line and title arrive together; text remains on screen rather than zooming unreadably.
    d = ImageDraw.Draw(base, "RGBA")
    d.line((cx-280+dx, cy+size*.58, cx+280+dx, cy+size*.58), fill=(*accent, int(210*p)), width=4)
    draw_text(base, text, cx+dx, cy, size, color, font_name, alpha=p, scale=.90+.10*p,
              rot=direction*(1-p)*1.6, shadow=.55, stroke=2, stroke_fill=(4, 9, 12, 205))


def vignette(img, strength=.28):
    # Soft radial edge falloff as a separate layer; leaves faces/text unobscured near center.
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx=(xx-W*.5)/(W*.72); ny=(yy-H*.5)/(H*.72)
    edge=np.clip((nx*nx+ny*ny-.32)*strength,0,.42)
    arr=np.asarray(img.convert("RGB")).astype(np.float32)
    arr*=1-edge[:,:,None]
    return Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).convert("RGBA")


def opening_scene(t):
    # One authentic archival frame, driven by a deliberate push-and-pan—not a reenactment of the assassination.
    move=ease(prog(t,.08,3.62))
    img=r.X.cam2d(PHOTO_MAIN_FIT.convert("RGBA"),z=1.035+.215*move,
                  cx=.49+.052*move,cy=.53-.035*move,rot=-.08+.22*move).convert("RGBA")
    img=vignette(img,.42)
    # Left-side shadow pocket gives the kinetic headline contrast without covering the people/car.
    shade=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(shade,"RGBA")
    for i in range(30):
        x=i*24; sd.rectangle((x,0,x+24,H),fill=(3,10,15,max(0,78-int(i*2.45))))
    img.alpha_composite(shade)
    d=ImageDraw.Draw(img,"RGBA")
    # Fast editorial frame marks and a moving scan line.
    d.line((76,92,1844,92),fill=(236,183,97,150),width=2)
    d.line((76,988,1844,988),fill=(236,183,97,95),width=2)
    scan_x=int(130+1640*prog(t,.18,3.5))
    d.line((scan_x,110,scan_x,950),fill=(245,194,108,62),width=2)
    d.line((scan_x+7,110,scan_x+7,950),fill=(54,199,195,35),width=1)
    d.text((92,54),"NULTRACE  /  ARCHIVE 01",font=r.font("IBMPlexMono-Bold.ttf",18),fill=(244,229,198,225),anchor="lm")
    d.text((1828,54),"SARAJEVO  ·  28 JUN 1914",font=r.font("IBMPlexMono-Bold.ttf",18),fill=(244,229,198,225),anchor="rm")
    # The first phrase is punctuated by words, not a static title card.
    title_hit(img,t,"ONE",.14,.40,300,305,126,color=PALE,accent=GOLD,direction=-1,out_start=1.88,out_end=2.08)
    title_hit(img,t,"ASSASSINATION",.40,.76,450,436,88,color=(255,224,163),accent=COPPER,direction=1,out_start=1.88,out_end=2.08)
    p2=r.ease_out(prog(t,2.02,2.42))
    if p2>0:
        # The second phrase replaces, rather than stacks on, the first pair; no opaque title card.
        title_hit(img,t,"EUROPE",2.08,2.48,470,335,112,color=PALE,accent=TEAL,direction=-1,out_start=3.34,out_end=3.58)
        title_hit(img,t,"MOVED",2.42,2.82,425,455,142,color=(255,225,169),accent=COPPER,direction=1,out_start=3.34,out_end=3.58)
    # Archival caption is explicit, legible and subordinate to the photo.
    cap=r.ease_out(prog(t,.28,.58))
    d=ImageDraw.Draw(img,"RGBA")
    d.text((98,940),"FRANZ FERDINAND AND SOPHIE LEAVE CITY HALL",font=r.font("IBMPlexMono-Bold.ttf",18),fill=(240,231,214,int(230*cap)),anchor="lm")
    d.text((1824,1024),"SOURCE: NATIONAL LIBRARY OF POLAND · PUBLIC DOMAIN",font=r.font("Inter-Regular.ttf",14),fill=(226,223,210,int(190*cap)),anchor="rm")
    return img


# Short, true 1914 event rail; the sequence shows decisions over weeks, not a deterministic domino chain.
CRISIS_EVENTS=[
    (3.92,"28 JUN","ASSASSINATION",(236,183,97)),
    (4.62,"23 JUL","ULTIMATUM",(64,205,200)),
    (5.28,"28 JUL","WAR DECLARED",(223,92,66)),
    (5.98,"4 AUG","BRITAIN DECLARES WAR",(244,210,116)),
]

def draw_crisis_overlay(ov,c):
    t=c.t; d=ImageDraw.Draw(ov,"RGBA")
    # Geographic moves are anchored to actual cities; arcs draw only as the dates arrive.
    arcs=[("SARAJEVO","BELGRADE",COPPER,3.95,4.75),
          ("VIENNA","BELGRADE",COPPER,4.58,5.45),
          ("BERLIN","VIENNA",GOLD,5.12,5.95),
          ("LONDON","BRUSSELS",TEAL,5.82,6.64)]
    for a,b,col,ta,tb in arcs:
        p=r.ease_out(prog(t,ta,tb))
        if p<=0: continue
        pts=r.M.arc_points(c.cam,c.geo.wpt(a),c.geo.wpt(b),bend=.16,n=58,t1=p)
        r.M.line_blend(ov,pts,(*col,int(220*p)),5)
        if p>.58:
            x,y=pts[-1]; q=.5+.5*math.sin(t*8)
            r.M.ring(ov,(x,y),12+8*q,col,width=3,alpha=.72)
    # Sarajevo / Vienna / Belgrade pins are all on verified land.
    for nm,col,st in [("SARAJEVO",GOLD,3.85),("BELGRADE",COPPER,4.52),("VIENNA",GOLD,5.02)]:
        p=r.ease_out(prog(t,st,st+.22))
        if p>0:
            xy=c.cam.fwd(*c.geo.wpt(nm)); r.M.pin(ov,xy,color=col,r=9+5*p,pulse=.7)
    # Cinematic lower rail, not a slide: dates and labels travel with a moving signal.
    panel=Image.new("RGBA",(W,270),(0,0,0,0)); pd=ImageDraw.Draw(panel,"RGBA")
    pd.rectangle((0,18,W,270),fill=(3,10,15,198))
    pd.line((92,20,1828,20),fill=(236,183,97,105),width=2)
    pd.text((100,54),"THE JULY CRISIS",font=r.font("IBMPlexMono-Bold.ttf",20),fill=(236,183,97,235),anchor="lm")
    pd.text((1818,54),"DECISIONS ACCELERATE",font=r.font("IBMPlexMono-Regular.ttf",17),fill=(177,204,198,225),anchor="rm")
    xs=[185,700,1170,1700]; yy=126
    rail_p=prog(t,3.92,6.62)
    px=xs[0]+(xs[-1]-xs[0])*ease(rail_p)
    pd.line((xs[0],yy,xs[-1],yy),fill=(135,153,151,90),width=4)
    pd.line((xs[0],yy,px,yy),fill=(236,183,97,225),width=5)
    for i,(tm,date,label,col) in enumerate(CRISIS_EVENTS):
        reveal=r.ease_out(prog(t,tm,tm+.22))
        if reveal<=0: continue
        x=xs[i]; pulse=.5+.5*math.sin((t-tm)*9)
        rr=10+4*pulse if t<tm+.75 else 10
        pd.ellipse((x-rr,yy-rr,x+rr,yy+rr),fill=(*col,int(230*reveal)),outline=(255,241,215,int(235*reveal)),width=2)
        pd.text((x,164),date,font=r.font("IBMPlexMono-Bold.ttf",22),fill=(*col,int(255*reveal)),anchor="ma")
        # Use two short lines to keep the caption legible on phones.
        lab=label.split(" ")
        if len(label)>14:
            cut=max(1,len(lab)//2); lines=[" ".join(lab[:cut])," ".join(lab[cut:])]
        else: lines=[label]
        for j,line in enumerate(lines):
            pd.text((x,202+j*26),line,font=r.font("Oswald-Variable.ttf",20),fill=(245,238,221,int(225*reveal)),anchor="ma")
    # Moving signal head on the rail.
    pd.ellipse((px-11,yy-11,px+11,yy+11),outline=(255,224,151,230),width=3)
    r.X.put(ov,panel,W/2,H-135,alpha=r.ease_out(prog(t,3.76,4.02)),shadow=.20,sh_blur=10)
    # The headline gives the visual a verbal hook while the map remains the subject.
    title_hit(ov,t,"A CRISIS BECAME A WAR",4.02,4.40,960,190,82,color=PALE,accent=COPPER,direction=1)


CRISIS_KEYS=[
    (3.72,r.cam_at(18.41,43.85,1.36,35,-.8),r.ease_out),
    (4.50,r.cam_at(18.7,44.4,1.10,33,0),r.ease_io),
    (5.45,r.cam_at(16.8,46.7,.86,30,0),r.ease_io),
    (7.02,r.cam_at(16.2,49.0,.66,28,0),r.ease_io),
]
CRISIS_SCENE=r.map_shot(3.72,7.02,r.GEO,CRISIS_KEYS,[r.Custom(draw_crisis_overlay)],base_fills=r.COL,
                        whip_cam=True,post=dict(z=(3.72,7.02,.025),hits=[(5.28,.25)],shake_amp=5,
                                                flash=[(5.28,.10,.10,(250,211,145))]))


def world_nations_scene(t):
    base=r.build_global_map().copy().convert("RGBA")
    route=Image.new("RGBA",(W,H),(0,0,0,0)); rd=ImageDraw.Draw(route,"RGBA")
    origin=r.geo_to_canvas(*r._SARAJEVO)
    for i,(name,lon,lat) in enumerate(r._WORLD_ENDPOINTS):
        ta=7.12+i*.19; tb=ta+.92
        if t<ta: continue
        pts=r.great_circle(r._SARAJEVO[0],r._SARAJEVO[1],lon,lat,n=86)
        p=r.ease_out(prog(t,ta,tb)); col=r._ROUTE_COLORS[i]
        r.path_partial(rd,pts,p,(*col,int(225*p)),width=4)
        if p>.72:
            x,y=pts[-1]; pulse=.5+.5*math.sin(t*7+i)
            rr=7+5*pulse
            rd.ellipse((x-rr-13,y-rr-13,x+rr+13,y+rr+13),outline=(*col,115),width=2)
            rd.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(*col,245),outline=(255,240,214,255),width=2)
        # Small courier-light advances along each route; it represents connections, not 30 locations.
        idx=max(1,min(len(pts)-1,int(p*(len(pts)-1))))
        if p>.04:
            x,y=pts[idx]; rd.ellipse((x-4,y-4,x+4,y+4),fill=(*col,220))
    glow=route.filter(ImageFilter.GaussianBlur(10))
    base.alpha_composite(glow); base.alpha_composite(route)
    z=1.10-.11*ease(prog(t,7.02,10.65))
    frame=r.X.cam2d(base,z=z,cx=.49+.015*math.sin((t-7)*.65),cy=.50,rot=.22*math.sin((t-7)*.4)).convert("RGBA")
    # Camera settles on a planetary field; a sweep keeps the map alive under the counter.
    d=ImageDraw.Draw(frame,"RGBA")
    d.line((86,84,1834,84),fill=(236,183,97,125),width=2)
    d.text((96,54),"GLOBAL DECLARATIONS",font=r.font("IBMPlexMono-Bold.ttf",20),fill=(243,229,202,235),anchor="lm")
    d.text((1820,54),"1914—1918  /  1914 BOUNDARIES",font=r.font("IBMPlexMono-Regular.ttf",17),fill=(172,201,196,225),anchor="rm")
    # Counter: rises rapidly, then locks on the sourced, rounded count.
    p=ease(prog(t,7.38,9.38)); n=min(30,int(30*p))
    count="30+" if p>=.985 else f"{n}"
    pan=Image.new("RGBA",(710,300),(0,0,0,0)); pd=ImageDraw.Draw(pan,"RGBA")
    pd.rounded_rectangle((2,2,708,298),22,fill=(4,13,19,224),outline=(236,183,97,235),width=3)
    pd.rectangle((2,2,16,298),fill=(223,92,66,245))
    pd.text((56,152),count,font=r.font("BebasNeue-Regular.ttf",186),fill=(255,223,157,250),anchor="lm")
    pd.text((364,111),"NATIONS",font=r.font("BebasNeue-Regular.ttf",55),fill=(248,239,221,246),anchor="lm")
    pd.text((366,166),"DECLARED WAR",font=r.font("Oswald-Variable.ttf",31),fill=(239,228,205,240),anchor="lm")
    pd.text((366,224),"DURING 1914–1918",font=r.font("IBMPlexMono-Regular.ttf",17),fill=(185,204,194,225),anchor="lm")
    panel_alpha=ease(prog(t,7.18,7.55))
    r.X.put(frame,pan,470-(1-panel_alpha)*470,816,alpha=panel_alpha,scale=.93+.07*panel_alpha,rot=-1.2*(1-panel_alpha),shadow=.6,sh_blur=20)
    # A sweep of light crosses the map after the counter locks.
    sweep_x=int(mix(-100,2020,prog(t,9.25,10.25)))
    sd=ImageDraw.Draw(frame,"RGBA")
    sd.line((sweep_x,140,sweep_x-170,940),fill=(255,216,138,75),width=4)
    sd.line((sweep_x+12,140,sweep_x-158,940),fill=(255,216,138,28),width=14)
    return frame


def death_scene_v2(t):
    bg=r.X.stage(t,inner=(23,70,69),outer=(3,9,15),smoke_col=(147,79,47),cx=.48,cy=.42,
                   smoke_amt=.16,seed=91,relief=.48,lift=1.0).convert("RGBA")
    world=r.global_land_overlay(.55)
    world=r.X.cam2d(world,z=1.08+.025*prog(t,10.7,16.15),cx=.50,cy=.51,rot=.24*math.sin(t*.42)).convert("RGBA")
    bg.alpha_composite(world)
    # Expanding estimate rings—abstract and memorial, not one dot per person.
    d=ImageDraw.Draw(bg,"RGBA")
    p=prog(t,11.45,13.10); ep=ease(p)
    exit_fade=1-ease(prog(t,15.92,16.15))
    cx,cy=W*.50,H*.43
    for i in range(4):
        rp=(.15+.85*((p+i*.22)%1))*min(W,H)*.64
        alpha=int((24+42*(1-((p+i*.22)%1)))*exit_fade)
        d.ellipse((cx-rp,cy-rp,cx+rp,cy+rp),outline=(239,187,105,alpha),width=2)
    # Number rolls fast from zero to the estimate, then holds. It is labelled approximate.
    count=int(16_000_000*ep/100_000)*100_000
    num="≈16,000,000" if p>=.995 else f"≈{count:,}"
    count_layer=r.text_layer(num,"BebasNeue-Regular.ttf",160,fill=(255,240,205),stroke=2,stroke_fill=(12,24,25,170))
    y=420-(1-ep)*35
    r.X.put(bg,count_layer,W/2,y,alpha=r.ease_out(prog(t,11.1,11.58))*exit_fade,scale=.90+.10*ep,shadow=.75,sh_blur=26)
    # Bar fills on the narrator's beat; it is a visual meter, not a casualty breakdown.
    bar=Image.new("RGBA",(1080,34),(0,0,0,0)); bd=ImageDraw.Draw(bar,"RGBA")
    bd.rounded_rectangle((1,1,1078,32),15,fill=(9,19,23,225),outline=(236,183,97,190),width=2)
    bd.rounded_rectangle((5,5,5+int(1068*ep),28),11,fill=(223,92,66,230))
    r.X.put(bg,bar,W/2,570,alpha=r.ease_out(prog(t,11.5,11.85))*exit_fade,shadow=.25,sh_blur=8)
    cap_p=r.ease_out(prog(t,11.7,12.0))*exit_fade
    d=ImageDraw.Draw(bg,"RGBA")
    d.text((W/2,672),"ESTIMATED MILITARY + CIVILIAN DEATHS",font=r.font("Oswald-Variable.ttf",39),fill=(250,239,219,int(245*cap_p)),anchor="mm")
    d.text((W/2,729),"APPROXIMATE TOTAL  ·  SOURCES AND DEFINITIONS VARY",font=r.font("IBMPlexMono-Regular.ttf",20),fill=(195,211,198,int(215*cap_p)),anchor="mm")
    d.text((92,62),"DEATHS — NOT ALL CASUALTIES",font=r.font("IBMPlexMono-Bold.ttf",18),fill=(236,183,97,int(220*cap_p)),anchor="lm")
    # Controlled push-in and light falloff; the statistic is allowed a sober beat.
    bg=r.X.cam2d(bg,z=1.0+.025*ease(prog(t,12.6,16.05)),cx=.5,cy=.48,rot=.12*math.sin(t*.5)).convert("RGBA")
    return bg


def draw_spark_overlay(ov,c):
    t=c.t; d=ImageDraw.Draw(ov,"RGBA")
    nodes=["SARAJEVO","BELGRADE","VIENNA","BERLIN","PARIS","LONDON","ST PETERSBURG"]
    pairs=[("SARAJEVO","BELGRADE",COPPER),("BELGRADE","VIENNA",COPPER),("VIENNA","BERLIN",GOLD),
           ("BERLIN","PARIS",TEAL),("PARIS","LONDON",TEAL), ("PARIS","ST PETERSBURG",TEAL)]
    for i,(a,b,col) in enumerate(pairs):
        ta=16.18+i*.18; p=ease(prog(t,ta,17.1+i*.12))
        if p>0:
            pts=r.M.arc_points(c.cam,c.geo.wpt(a),c.geo.wpt(b),bend=.19,n=56,t1=p)
            r.M.line_blend(ov,pts,(*col,int(185*p)),4)
    xy=c.cam.fwd(*c.geo.wpt("SARAJEVO")); p=ease(prog(t,16.15,16.75))*(1-ease(prog(t,18.36,18.70))); pulse=.5+.5*math.sin((t-16.15)*15)
    if p>0:
        r.M.pin(ov,xy,color=(255,219,137),r=11+5*pulse,pulse=.9)
        for i in range(3):
            rr=20+((t-16.2)*100+i*32)%150
            r.M.ring(ov,xy,rr,(255,172,89),width=3,alpha=max(0,125-rr*.48)/255)
        lx,ly=xy[0]+105,xy[1]-28
        d.line((xy[0]+14,xy[1]-4,lx-12,ly+5),fill=(255,219,137,int(220*p)),width=2)
        r.M.label(ov,"SARAJEVO",(lx,ly),size=25,color=(255,244,220),fnt="IBMPlexMono-Bold.ttf",track=0,alpha=p,stroke=3,anchor="lm")
    title_hit(ov,t,"ONLY THE SPARK",16.60,17.08,960,160,88,color=(255,224,168),accent=COPPER,direction=1,out_start=18.38,out_end=18.66)
    ptag=ease(prog(t,17.25,17.65))*(1-ease(prog(t,18.38,18.66)))
    draw_chip(ov,1180,825,570,62,"A WIDER CRISIS ALREADY IN MOTION",accent=TEAL,alpha=ptag,size=17)


SPARK_KEYS=[
    (16.15,r.cam_at(18.41,43.85,1.30,35,-.6),r.ease_out),
    (17.35,r.cam_at(17.7,46.0,.98,31,0),r.ease_io),
    (18.90,r.cam_at(16.4,48.5,.72,28,0),r.ease_io),
]
SPARK_SCENE=r.map_shot(16.15,18.90,r.GEO,SPARK_KEYS,[r.Custom(draw_spark_overlay)],base_fills=r.COL,
                       whip_cam=True,post=dict(z=(16.15,18.90,.025),hits=[(16.25,.18)],shake_amp=4,
                                               flash=[(16.18,.11,.10,(255,196,111))]))


def hud_title(ov,t,text,start,end,sub=None,accent=GOLD,cy=155,size=86):
    p=ease(prog(t,start,end))
    if p<=0: return
    d=ImageDraw.Draw(ov,"RGBA")
    # slim accent blade anchors the word to the moving geography.
    x0=114+(1-p)*190
    d.rectangle((int(x0),cy-size*.55,int(x0+10),cy+size*.55),fill=(*accent,int(235*p)))
    draw_text(ov,text,960+(1-p)*165,cy,size,(250,239,218),alpha=p,scale=.92+.08*p,rot=(1-p)*1.8,shadow=.55,stroke=2)
    if sub:
        d.text((960+(1-p)*165,cy+size*.69),sub,font=r.font("IBMPlexMono-Bold.ttf",20),fill=(245,235,215,int(245*p)),anchor="mm",stroke_width=3,stroke_fill=(4,9,12,int(220*p)))


def draw_systems_overlay(ov,c):
    t=c.t; d=ImageDraw.Draw(ov,"RGBA")
    d.line((82,76,1838,76),fill=(236,183,97,110),width=2)
    d.text((92,45),"EUROPE  /  1914 BORDERS  ·  DECISIONS, NOT DESTINY",font=r.font("IBMPlexMono-Bold.ttf",17),fill=(240,226,199,225),anchor="lm")
    d.text((1828,45),"1914—1918",font=r.font("IBMPlexMono-Regular.ttf",17),fill=(171,201,196,220),anchor="rm")

    if t<21.55:
        # Real pre-war links animate over the accurate 1914 map; the visual explicitly avoids inevitability.
        pairs=[("BERLIN","VIENNA",GOLD),("LONDON","PARIS",TEAL),("PARIS","ST PETERSBURG",TEAL)]
        for i,(a,b,col) in enumerate(pairs):
            start=18.96+i*.22; p=ease(prog(t,start,start+.48))
            if p>0:
                pts=r.M.arc_points(c.cam,c.geo.wpt(a),c.geo.wpt(b),bend=.19,n=60,t1=p)
                r.M.line_blend(ov,pts,(*col,int(230*p)),5)
                if p>.8:
                    x,y=pts[-1]; r.M.pin(ov,(x,y),color=col,r=8,pulse=.5)
        for nm,st in [(r.DE,19.05),(r.AH,19.15),(r.FR,19.3),(r.UK,19.38),(r.RU,19.5),(r.RS,19.55)]:
            p=ease(prog(t,st,st+.24))*(1-prog(t,21.22,21.48))
            draw_map_label(ov,c.cam,c.geo,nm,alpha=p,size=23,flag=False)
        hud_title(ov,t,"ALLIANCES?",18.95,19.28,"DID THEY DRAW COUNTRIES INTO WAR?",accent=TEAL,cy=176,size=92)
        draw_chip(ov,82,835,570,62,"PACT ≠ AUTOMATIC ENTRY",accent=GOLD,alpha=ease(prog(t,19.65,19.9)),size=19)
        # Two editorial line groups reveal as a visual key, not a claim of automatic causation.
        keyp=ease(prog(t,19.42,20.1))
        for j,(lab,col) in enumerate([("BERLIN—VIENNA",GOLD),("LONDON—PARIS—ST PETERSBURG",TEAL)]):
            x=1250; y=475+j*62
            d.line((x,y,x+72*keyp,y),fill=(*col,int(220*keyp)),width=6)
            d.text((x+94,y),lab,font=r.font("IBMPlexMono-Bold.ttf",17),fill=(246,236,217,int(225*keyp)),anchor="lm")

    elif t<23.95:
        # Schematic crossing forecasts—no invented quote, telegram, or named leader.
        hud_title(ov,t,"MISREAD RIVALS?",21.58,21.86,"EXPECTATION MEETS REALITY",accent=COPPER,cy=175,size=82)
        p=ease(prog(t,21.7,23.35))
        # The lanes are clearly tagged SCHEMATIC and do not map a specific operation.
        d.rounded_rectangle((150,730,825,836),18,fill=(4,15,20,208),outline=(*TEAL,int(205*p)),width=2)
        d.rounded_rectangle((1095,730,1770,836),18,fill=(4,15,20,208),outline=(*COPPER,int(205*p)),width=2)
        d.text((190,766),"EXPECTED",font=r.font("BebasNeue-Regular.ttf",42),fill=(*TEAL,int(240*p)),anchor="lm")
        d.text((190,810),"THE OTHER SIDE'S NEXT MOVE",font=r.font("IBMPlexMono-Regular.ttf",15),fill=(226,236,225,int(210*p)),anchor="lm")
        d.text((1135,766),"ACTUAL",font=r.font("BebasNeue-Regular.ttf",42),fill=(*COPPER,int(240*p)),anchor="lm")
        d.text((1135,810),"EVENTS OUTRUN ASSUMPTIONS",font=r.font("IBMPlexMono-Regular.ttf",15),fill=(226,236,225,int(210*p)),anchor="lm")
        # Opposing vector paths cross over the moving map, then separate; schematic, not an asserted battle route.
        a=(180,690); b=(1740,400); c1=(180,400); d1=(1740,690)
        q=prog(t,21.78,22.95)
        r.M.draw_arrow(ov,[(a[0],a[1]),(mix(a[0],b[0],q),mix(a[1],b[1],q))],TEAL,width=7,head=25,glow=True,alpha=.86)
        r.M.draw_arrow(ov,[(c1[0],c1[1]),(mix(c1[0],d1[0],q),mix(c1[1],d1[1],q))],COPPER,width=7,head=25,glow=True,alpha=.88)
        d.text((1730,1020),"SCHEMATIC VISUAL · NO HISTORIC QUOTE",font=r.font("IBMPlexMono-Regular.ttf",14),fill=(214,215,203,150),anchor="rm")

    elif t<28.45:
        # A feedback loop of choices, not a single deterministic domino chain.
        hud_title(ov,t,"ESCALATION",24.00,24.28,"EACH MOVE NARROWS THE ROOM",accent=COPPER,cy=165,size=96)
        p=ease(prog(t,24.08,27.95))
        # Rings pulse around real capitals as decision labels enter in sequence.
        for nm,start,col in [("BELGRADE",24.08,COPPER),("VIENNA",25.04,GOLD),("BERLIN",26.05,TEAL)]:
            q=ease(prog(t,start,start+.32))
            if q>0:
                xy=c.cam.fwd(*c.geo.wpt(nm)); r.M.pin(ov,xy,color=col,r=10+4*math.sin(t*9),pulse=.8)
                for j in range(2):
                    rad=18+((t-start)*105+j*56)%130
                    r.M.ring(ov,xy,rad,col,width=3,alpha=max(0,145-rad*.7)/255)
        steps=[("ULTIMATUM",24.18), ("MOBILISATION",25.18), ("DECLARATIONS",26.18)]
        xs=[260,960,1660]; yy=828
        d.line((xs[0],yy,xs[-1],yy),fill=(223,92,66,int(110*p)),width=4)
        for i,(label,st) in enumerate(steps):
            q=ease(prog(t,st,st+.34)); x=xs[i]+(1-q)*(-190 if i%2==0 else 190)
            if q>0:
                d.rounded_rectangle((int(x-250),yy-45,int(x+250),yy+48),16,fill=(7,15,19,int(220*q)),outline=(223,92,66,int(235*q)),width=3)
                d.text((x,yy+2),label,font=r.font("BebasNeue-Regular.ttf",38),fill=(255,235,212,int(245*q)),anchor="mm")
                if i<2 and t>st+.25:
                    p2=ease(prog(t,st+.25,st+.85))
                    r.M.draw_arrow(ov,[(x+240,yy),(x+350*p2,yy)],GOLD,width=5,head=22,glow=True,alpha=.90*p2)
        # A returning arc hints at counter-moves and feedback.
        if t>26.45:
            pp=ease(prog(t,26.45,28.10)); d.arc((530,300,1390,920),190,190+155*pp,fill=(64,205,200,int(185*pp)),width=5)
            d.text((960,953),"COUNTER-MOVE  →  NEXT DECISION",font=r.font("IBMPlexMono-Bold.ttf",17),fill=(166,219,210,int(225*pp)),anchor="mm")

    elif t<33.05:
        # 11 November 1918 is labelled specifically as the Western Front armistice.
        p=ease(prog(t,28.48,28.78))
        stamp=Image.new("RGBA",(680,112),(0,0,0,0)); sd=ImageDraw.Draw(stamp,"RGBA")
        sd.rounded_rectangle((4,4,676,108),10,fill=(4,12,17,175),outline=(223,92,66,int(235*p)),width=4)
        sd.text((340,56),"11 NOV 1918  ·  WESTERN FRONT ARMISTICE",font=r.font("IBMPlexMono-Bold.ttf",23),fill=(255,224,188,int(245*p)),anchor="mm")
        r.X.put(ov,stamp,W/2,280,alpha=p,scale=.84+.16*p,rot=-1.8*(1-p),shadow=.55,sh_blur=16)
        # network lines recede toward silence
        title_hit(ov,t,"WHO WON?",30.44,30.68,960,505,136,color=PALE,accent=GOLD,direction=-1,out_start=31.10,out_end=31.34)
        if t>31.22:
            fade=1-prog(t,32.52,32.88)
            title_hit(ov,t,"WHAT DID VICTORY COST?",31.38,31.72,960,620,80,color=(255,225,194),accent=COPPER,direction=1,out_start=32.48,out_end=32.78)
            d.text((960,742),"THE ESTIMATE: ≈16 MILLION DEATHS",font=r.font("IBMPlexMono-Bold.ttf",19),fill=(238,214,181,int(210*fade)),anchor="mm")

    else:
        # Rewind to the eve of the story without revealing what comes next.
        title_hit(ov,t,"WHAT DID IT BUY?",33.00,33.28,960,195,84,color=PALE,accent=TEAL,direction=1,out_start=33.88,out_end=34.12)
        p=ease(prog(t,34.28,36.1))
        # Date rail moves backward from armistice to the Sarajevo visit.
        d.line((180,900,1740,900),fill=(181,198,187,100),width=3)
        x=mix(1650,270,p)
        d.line((x,865,x,930),fill=(236,183,97,245),width=5)
        d.ellipse((x-11,889,x+11,911),fill=(255,224,153,245))
        d.text((1660,947),"1918",font=r.font("IBMPlexMono-Bold.ttf",18),fill=(220,229,215,195),anchor="mm")
        d.text((270,947),"1914",font=r.font("IBMPlexMono-Bold.ttf",18),fill=(255,224,153,245),anchor="mm")
        draw_chip(ov,95,820,480,62,"REWIND  /  BACK TO 1914",accent=GOLD,alpha=ease(prog(t,34.28,34.58)),size=18)
        if t>35.55:
            # Archival inset returns as the destination of the camera journey.
            q=ease(prog(t,35.48,36.15))
            crop=ImageOps.fit(PHOTO_MAIN,(600,360),method=Image.Resampling.LANCZOS,centering=(.52,.48)).convert("RGBA")
            panel=Image.new("RGBA",(632,418),(0,0,0,0)); pd=ImageDraw.Draw(panel,"RGBA")
            pd.rounded_rectangle((2,2,630,416),12,fill=(4,12,17,240),outline=(236,183,97,240),width=3)
            panel.alpha_composite(crop,(16,16))
            pd.text((28,390),"SARAJEVO · 28 JUNE 1914",font=r.font("IBMPlexMono-Bold.ttf",16),fill=(246,231,198,235),anchor="lm")
            r.X.put(ov,panel,1500+(1-q)*420,635,alpha=q,scale=.92+.08*q,rot=1.2*(1-q),shadow=.70,sh_blur=20)
            title_hit(ov,t,"BEFORE THE SHOT",36.12,36.54,640,550,92,color=(255,226,174),accent=COPPER,direction=-1,out_start=37.28,out_end=37.50)
            # Pin remains on Sarajevo while the map camera settles.
            xy=c.cam.fwd(*c.geo.wpt("SARAJEVO")); r.M.pin(ov,xy,color=(255,218,137),r=12,pulse=.8)


SYSTEM_KEYS=[
    (16.15,r.cam_at(18.41,43.85,1.28,35,-.5),r.ease_out),
    (18.90,r.cam_at(16.9,48.2,.72,28,0),r.ease_io),
    (21.55,r.cam_at(16.4,49.8,.92,31,.6),r.ease_io),
    (23.95,r.cam_at(18.0,46.0,1.03,33,-.3),r.ease_io),
    (28.45,r.cam_at(15.4,49.1,.62,27,0),r.ease_io),
    (33.05,r.cam_at(16.7,48.6,.70,29,0),r.ease_io),
    (34.28,r.cam_at(18.0,46.2,.82,32,0),r.ease_io),
    (36.15,r.cam_at(18.41,43.85,1.35,35,0),r.ease_io),
    (37.60,r.cam_at(18.41,43.85,1.34,35,0),r.ease_io),
]
SYSTEMS_SCENE=r.map_shot(16.15,37.60,r.GEO,SYSTEM_KEYS,[r.Custom(draw_systems_overlay)],base_fills=r.COL,
                         whip_cam=True,post=dict(z=(16.15,37.60,.018),hits=[(18.90,.24),(21.55,.20),(23.95,.36),(28.45,.14),(33.05,.28)],
                                                 shake_amp=5,flash=[(23.95,.07,.11,(255,191,135)),(28.45,.06,.10,(245,220,177))]))


VISUALS=[
    (0.00,3.72,"archive",opening_scene),
    (3.72,7.02,"july-crisis",CRISIS_SCENE.fn),
    (7.02,10.70,"global-declarations",world_nations_scene),
    (10.70,16.15,"estimated-deaths",death_scene_v2),
    (16.15,18.90,"spark",SPARK_SCENE.fn),
    (18.90,37.60,"decisions-armistice-rewind",SYSTEMS_SCENE.fn),
]
TRANSITION_MODES={1:"whip",2:"whip",3:"flash",4:"flash",5:"whip"}


def wipe_transition(old,new,p,mode="whip"):
    p=ease(p)
    old=old.convert("RGBA"); new=new.convert("RGBA")
    if mode=="whip":
        old=r.X.whip(old,.16*(1-p),direction=1).convert("RGBA")
        new=r.X.whip(new,.16*p,direction=-1).convert("RGBA")
    elif mode=="flash":
        old=r.X.cam2d(old,z=1+.025*p,cx=.5,cy=.5,rot=-.25*p).convert("RGBA")
        new=r.X.cam2d(new,z=1+.03*(1-p),cx=.5,cy=.5,rot=.3*(1-p)).convert("RGBA")
    # Diagonal moving seam: one image replaces the other instead of ghosting two headlines together.
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    softness=118.0
    boundary=p*(W+softness)-softness/2
    coord=xx+.16*(yy-H/2)
    alpha=np.clip((boundary-coord+softness/2)/softness,0,1)
    mask=Image.fromarray(np.uint8(alpha*255),"L")
    out=Image.composite(new,old,mask).convert("RGBA")
    # Brief warm edge light gives the wipe a physical travel direction.
    if .06<p<.94:
        edge=Image.new("RGBA",(W,H),(0,0,0,0)); ed=ImageDraw.Draw(edge,"RGBA")
        x_top=boundary-.16*(0-H/2); x_bot=boundary-.16*(H-H/2)
        ed.line((x_top,0,x_bot,H),fill=(255,218,145,150),width=4)
        out.alpha_composite(edge.filter(ImageFilter.GaussianBlur(10)))
        out.alpha_composite(edge)
    if mode=="flash":
        strength=.18*(math.sin(math.pi*p)**5)
        if strength>.005: out=r.X.flash(out,strength,(255,219,158)).convert("RGBA")
    return out


def composite_frame(t):
    idx=0
    for i,(a,b,name,fn) in enumerate(VISUALS):
        if a<=t<b: idx=i; break
        if t>=b: idx=min(i+1,len(VISUALS)-1)
    a,b,name,fn=VISUALS[idx]
    curr=fn(t).convert("RGBA")
    if idx>0 and t<a+TRANSITION:
        pa,pb,pname,pfn=VISUALS[idx-1]
        old=pfn(max(pa,pb-1/FPS)).convert("RGBA")
        curr=wipe_transition(old,curr,prog(t,a,a+TRANSITION),TRANSITION_MODES.get(idx,"whip"))
    # Opener starts almost immediately with voice; no long black hold.
    if t<.16:
        curr=Image.blend(Image.new("RGBA",(W,H),(0,0,0,255)),curr,ease(prog(t,0,.16)))
    if t>DUR-.20:
        curr=Image.blend(curr,Image.new("RGBA",(W,H),(0,0,0,255)),ease(prog(t,DUR-.20,DUR)))
    return curr


VIDEO=r.Video([r.Scene(0,DUR,composite_frame,"nultrace_wwi_hook_v2")],DUR,build="ww1_hook_demo_v2",fps=FPS,audio=str(MIX))
VIDEO.build=str(BUILD)


def write_wav(path,audio,sr=44100):
    audio=np.asarray(audio,dtype=np.float32); audio=np.clip(audio,-1,1)
    pcm=(audio*32767).astype(np.int16)
    with wave.open(str(path),"wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(pcm.tobytes())


def create_sfx_track():
    sr=44100; total=int(DUR*sr); rng=np.random.default_rng(225)
    track=np.zeros(total,dtype=np.float32)
    def add_burst(start,kind,gain):
        if kind=="click":
            n=int(.115*sr); tt=np.arange(n)/sr
            wave=.22*np.exp(-tt*60)*np.sin(2*np.pi*142*tt)+.075*np.exp(-tt*88)*rng.normal(0,1,n)
        elif kind=="stamp":
            n=int(.24*sr); tt=np.arange(n)/sr
            wave=(.24*np.exp(-tt*27)*np.sin(2*np.pi*68*tt)+.055*np.exp(-tt*44)*rng.normal(0,1,n))
        elif kind=="paper":
            n=int(.34*sr); tt=np.arange(n)/sr; raw=rng.normal(0,1,n)
            filt=np.convolve(raw,np.ones(120)/120,mode="same")
            env=np.sin(np.pi*np.clip(tt/.34,0,1))**1.7
            wave=(.5*raw+.5*filt)*env
            wave=wave/(np.max(np.abs(wave))+1e-6)*.17
        else:  # soft whoosh: filtered noise only, no tonal/looping bed
            n=int(.48*sr); tt=np.arange(n)/sr; raw=rng.normal(0,1,n)
            filt=np.convolve(raw,np.ones(220)/220,mode="same")
            env=np.sin(np.pi*np.clip(tt/.48,0,1))**2.2
            wave=(.35*raw+.65*filt)*env
            wave=wave/(np.max(np.abs(wave))+1e-6)*.19
        i=int(start*sr); n=min(len(wave),total-i)
        if n>0: track[i:i+n]+=wave[:n]*gain
    events=[(.17,"click",.45),(3.52,"whoosh",.52),(5.23,"stamp",.34),(6.68,"whoosh",.34),
            (10.57,"whoosh",.28),(11.54,"stamp",.24),(16.02,"whoosh",.38),(18.82,"click",.24),
            (21.45,"click",.22),(23.84,"whoosh",.27),(28.38,"stamp",.24),(33.02,"whoosh",.28),
            (35.55,"paper",.22)]
    for e in events: add_burst(*e)
    BUILD.mkdir(parents=True,exist_ok=True)
    write_wav(SFX_TRACK,track,sr)
    return str(SFX_TRACK)


def mix_audio():
    BUILD.mkdir(parents=True,exist_ok=True)
    ff=__import__("imageio_ffmpeg").get_ffmpeg_exe()
    # Compress only excess silence between phrases; preserve the selected voice's pitch and articulation.
    silence_filter=("silenceremove=start_periods=1:start_duration=0.10:start_threshold=-42dB:start_silence=0.02:"
                    "stop_periods=-1:stop_duration=0.18:stop_threshold=-42dB:stop_silence=0.18,asetpts=N/SR/TB")
    subprocess.check_call([ff,"-y","-v","error","-i",str(VOICE),"-af",silence_filter,
                           "-ac","1","-ar","44100","-c:a","pcm_s16le",str(VOICE_COMPACT)])
    create_sfx_track()
    fc=f"[0:a]volume=1.0,adelay={int(VOICE_DELAY*1000)}:all=1[vo];[1:a]volume=1.0[fx];" \
       f"[vo][fx]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.92,apad,atrim=0:{DUR:.2f}[a]"
    subprocess.check_call([ff,"-y","-v","error","-i",str(VOICE_COMPACT),"-i",str(SFX_TRACK),
                           "-filter_complex",fc,"-map","[a]","-ac","2","-ar","44100","-c:a","pcm_s16le",str(MIX)])
    print("mixed selected energetic narration + restrained SFX only; no music:",MIX)
    return str(MIX)


def encode_v2():
    if not MIX.exists(): mix_audio()
    ff=__import__("imageio_ffmpeg").get_ffmpeg_exe()
    cmd=[ff,"-y","-v","error","-threads","1","-framerate",str(FPS),"-i",str(BUILD/"frames"/"f%05d.jpg"),"-i",str(MIX),
         "-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","veryfast","-tune","film",
         "-crf","21","-maxrate","8M","-bufsize","16M","-threads:v","1","-pix_fmt","yuv420p",
         "-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(OUT)]
    subprocess.check_call(cmd)
    print("wrote",OUT)
    return str(OUT)


def verify_all_markers():
    from shapely.geometry import Point, shape
    data=__import__("json").loads(WORLD_GEO.read_text())
    geoms=[]
    for f in data["features"]:
        try: geoms.append(shape(f["geometry"]))
        except Exception: pass
    checks={"Sarajevo":r._SARAJEVO, **{n:(lo,la) for n,lo,la in r._WORLD_ENDPOINTS},
            "Vienna":r.GEO.cities["VIENNA"],"Belgrade":r.GEO.cities["BELGRADE"],"Berlin":r.GEO.cities["BERLIN"],
            "Brussels":r.GEO.cities["BRUSSELS"],"St Petersburg":r.GEO.cities["ST PETERSBURG"]}
    bad=[]
    for name,(lon,lat) in checks.items():
        p=Point(lon,lat)
        if not any(g.buffer(.15).contains(p) for g in geoms): bad.append((name,lon,lat))
    if bad: raise RuntimeError(f"Map marker(s) fail the land-mask check: {bad}")
    print("LAND-MARKER CHECK OK:",", ".join(checks))


def main():
    BUILD.mkdir(parents=True,exist_ok=True)
    verify_all_markers()
    cmd=sys.argv[1] if len(sys.argv)>1 else "help"
    if cmd=="preview":
        r.preview(VIDEO,[.35,.75,1.5,2.65,3.9,4.8,5.6,6.5,7.3,8.9,10.1,11.3,12.5,14.8,16.5,17.8,19.5,20.8,22.5,24.2,25.7,27.6,29.2,30.8,32.1,33.4,35.0,36.5,37.3])
    elif cmd=="sheet":
        times=[i*.5 for i in range(int(DUR*2)+1)]
        r.sheet(VIDEO,times,"hook_v2_contact_0.5s.jpg",cols=7,w=274)
    elif cmd=="mix": mix_audio()
    elif cmd=="render": r.render(VIDEO,workers=2)
    elif cmd=="encode": encode_v2()
    elif cmd=="all": mix_audio(); r.render(VIDEO,workers=2); encode_v2()
    else: print("usage: render_hook_v2.py preview | sheet | mix | render | encode | all")

if __name__=="__main__": main()
