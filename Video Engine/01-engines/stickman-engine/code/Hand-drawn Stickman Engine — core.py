"""Minimal hand-drawn explainer primitives for a stick-figure documentary style.

The engine is separate from studio/engine, director/, and library/. It draws every frame
from vector paths on a paper canvas; lines reveal progressively and receive a restrained
frame-to-frame pen wobble. Scene makers can compose paths, labels, arrows and stick figures.
"""
from __future__ import annotations
import math, random
from PIL import Image, ImageDraw, ImageFont

W, H = 960, 540
PAPER = (245, 241, 229)
INK = (35, 40, 42)
MUTED = (116, 117, 108)
RED = (177, 54, 48)
OCHRE = (184, 133, 55)
TEAL = (62, 121, 119)


def clamp(x): return max(0.0, min(1.0, x))
def smooth(x):
    x = clamp(x); return x*x*(3-2*x)

def circle_points(cx, cy, rx, ry=None, n=36, phase=0):
    ry = rx if ry is None else ry
    return [(cx+rx*math.cos(phase+2*math.pi*i/n), cy+ry*math.sin(phase+2*math.pi*i/n)) for i in range(n+1)]

def partial_path(points, frac):
    frac = clamp(frac)
    if len(points)<2 or frac<=0: return []
    lengths=[]; total=0.0
    for a,b in zip(points,points[1:]):
        d=math.hypot(b[0]-a[0],b[1]-a[1]); lengths.append(d); total+=d
    goal=total*frac; out=[points[0]]
    for (a,b),d in zip(zip(points,points[1:]),lengths):
        if goal<=0: break
        if d<=goal:
            out.append(b); goal-=d
        else:
            u=goal/d; out.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)); break
    return out

class Sketch:
    def __init__(self, t, frame, font_path):
        self.t=float(t); self.frame=int(frame); self.im=Image.new('RGB',(W,H),PAPER)
        self.d=ImageDraw.Draw(self.im,'RGBA'); self.font_path=font_path
        # Quiet paper grain and ruled guide marks, consistent across frames.
        rng=random.Random(19)
        for _ in range(900):
            x=rng.randrange(W); y=rng.randrange(H); a=rng.randrange(4,15)
            self.d.point((x,y),fill=(82,74,57,a))
        self.d.line([(32,38),(928,38)],fill=(80,72,58,30),width=1)
        self.d.line([(32,502),(928,502)],fill=(80,72,58,26),width=1)
        self.rng=random.Random(1000+self.frame)

    def font(self,size): return ImageFont.truetype(self.font_path,size=size)

    def stroke(self, points, start, dur, color=INK, width=3, seed=0, reveal=True):
        if self.t < start: return
        k=smooth((self.t-start)/max(0.001,dur)) if reveal else 1.0
        pts=partial_path(points,k)
        if len(pts)<2: return
        rr=random.Random(seed+self.frame*7)
        # Two near-parallel passes simulate an imperfect hand-drawn pencil line.
        for pass_i,(dx,dy,alpha,wscale) in enumerate([(0,0,250,1.0),(rr.uniform(-1.3,1.3),rr.uniform(-1.1,1.1),95,0.72)]):
            pp=[(x+dx+rr.uniform(-0.35,0.35),y+dy+rr.uniform(-0.35,0.35)) for x,y in pts]
            c=tuple(color[:3])+(alpha,)
            self.d.line(pp,fill=c,width=max(1,int(width*wscale)),joint='curve')
            r=max(1,int(width*wscale/2))
            for x,y in (pp[0],pp[-1]): self.d.ellipse((x-r,y-r,x+r,y+r),fill=c)

    def circle(self,cx,cy,rx,ry,start,dur,color=INK,width=3,seed=0):
        self.stroke(circle_points(cx,cy,rx,ry,42,phase=-math.pi/2),start,dur,color,width,seed)

    def text(self,txt,xy,start,dur,size=29,color=INK,anchor='mm',rotate=0,seed=0):
        k=smooth((self.t-start)/max(0.001,dur))
        if k<=0:return
        f=self.font(size); box=f.getbbox(txt); pad=8
        layer=Image.new('RGBA',(box[2]-box[0]+pad*2,box[3]-box[1]+pad*2),(0,0,0,0))
        ld=ImageDraw.Draw(layer); ld.text((pad-box[0],pad-box[1]),txt,font=f,fill=tuple(color)+(int(255*k),),stroke_width=0)
        if rotate:
            rr=random.Random(seed+self.frame); layer=layer.rotate(rotate+rr.uniform(-0.8,0.8),resample=Image.Resampling.BICUBIC,expand=True)
        x,y=xy; self.im.paste(layer,(int(x-layer.width/2),int(y-layer.height/2)),layer); self.d=ImageDraw.Draw(self.im,'RGBA')

    def arrow(self,a,b,start,dur,color=OCHRE,width=4,seed=0):
        x1,y1=a; x2,y2=b; self.stroke([a,b],start,dur,color,width,seed)
        ang=math.atan2(y2-y1,x2-x1); L=17
        for j,da in enumerate((2.55,-2.55)):
            p=(x2+L*math.cos(ang+da),y2+L*math.sin(ang+da))
            self.stroke([b,p],start+dur*.72,dur*.22,color,width,seed+40+j)

    def box(self,xyxy,start,dur,color=INK,width=3,seed=0,fill=None):
        x1,y1,x2,y2=xyxy
        if fill:
            k=smooth((self.t-start)/max(0.001,dur)); self.d.rectangle((x1,y1,x2,y2),fill=tuple(fill)+(int(230*k),))
        paths=[[(x1,y1),(x2,y1)],[(x2,y1),(x2,y2)],[(x2,y2),(x1,y2)],[(x1,y2),(x1,y1)]]
        for i,p in enumerate(paths): self.stroke(p,start+i*dur*.05,dur*.7,color,width,seed+i)

    def bubble(self,xyxy,start,dur,text=None,seed=0,color=INK):
        x1,y1,x2,y2=xyxy
        # hand-shaped speech balloon with a tail
        pts=[(x1+18,y1+3),(x2-18,y1),(x2,y1+18),(x2-4,y2-18),(x2-22,y2),(x1+52,y2),(x1+30,y2+20),(x1+34,y2-2),(x1+12,y2-4),(x1,y1+20),(x1+18,y1+3)]
        self.stroke(pts,start,dur,color,3,seed)
        if text:self.text(text,((x1+x2)/2,(y1+y2)/2),start+dur*.55,dur*.3,27,color,seed=seed+10)

    def stickman(self,x,y,start,dur,pose='talk',scale=1.0,color=INK,seed=0):
        r=24*scale; head=(x,y-92*scale); body=(x,y-66*scale); hip=(x,y+5*scale)
        self.circle(*head,r,r,start,dur*.32,color,3,seed)
        self.stroke([body,hip],start+dur*.15,dur*.32,color,3,seed+1)
        if pose=='talk': arms=[[(x,y-48*scale),(x-29*scale,y-28*scale),(x-51*scale,y-10*scale)],[(x,y-48*scale),(x+26*scale,y-29*scale),(x+45*scale,y-45*scale)]]
        else: arms=[[(x,y-48*scale),(x-30*scale,y-20*scale),(x-39*scale,y+4*scale)],[(x,y-48*scale),(x+29*scale,y-20*scale),(x+40*scale,y+4*scale)]]
        for i,p in enumerate(arms): self.stroke(p,start+dur*(.25+i*.05),dur*.24,color,3,seed+2+i)
        legs=[[(x,hip[1]),(x-24*scale,y+37*scale),(x-31*scale,y+69*scale)],[(x,hip[1]),(x+22*scale,y+37*scale),(x+30*scale,y+69*scale)]]
        for i,p in enumerate(legs): self.stroke(p,start+dur*(.52+i*.05),dur*.26,color,3,seed+5+i)
        return (x,y+75*scale)

    def phone(self,x,y,start,dur,scale=1.0,seed=0):
        pts=[(x-40*scale,y-62*scale),(x+39*scale,y-65*scale),(x+42*scale,y+48*scale),(x-38*scale,y+53*scale),(x-40*scale,y-62*scale)]
        self.stroke(pts,start,dur,INK,3,seed); self.stroke([(x-25*scale,y-42*scale),(x+22*scale,y+32*scale)],start+dur*.48,dur*.25,TEAL,3,seed+1)
        self.circle(x,y+42*scale,3*scale,3*scale,start+dur*.72,dur*.15,INK,2,seed+2)

    def browser(self,x,y,start,dur,scale=1.0,seed=0):
        x1=x-55*scale;y1=y-38*scale;x2=x+55*scale;y2=y+38*scale
        self.box((x1,y1,x2,y2),start,dur,INK,3,seed)
        self.stroke([(x1,y1+14*scale),(x2,y1+14*scale)],start+dur*.3,dur*.12,INK,2,seed+3)
        for i in range(3): self.circle(x1+12*scale+i*12*scale,y1+7*scale,2*scale,2*scale,start+dur*.31,dur*.08,RED if i==0 else OCHRE,2,seed+5+i)
        self.stroke([(x1+15*scale,y1+28*scale),(x2-15*scale,y1+28*scale)],start+dur*.48,dur*.12,TEAL,3,seed+9)

    def receipt(self,x,y,start,dur,scale=1.0,seed=0):
        w=52*scale;h=72*scale
        pts=[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x+w*.25,y+h*.43),(x,y+h/2),(x-w*.25,y+h*.43),(x-w/2,y+h/2),(x-w/2,y-h/2)]
        self.stroke(pts,start,dur,INK,3,seed)
        for i in range(3): self.stroke([(x-w*.27,y-h*.15+i*17*scale),(x+w*.22,y-h*.15+i*17*scale)],start+dur*(.35+i*.08),dur*.12,MUTED,2,seed+10+i)

    def arrowhead(self,xy,start,dur,color=RED,seed=0):
        x,y=xy; self.stroke([(x-14,y-10),(x+14,y+10)],start,dur,color,4,seed);self.stroke([(x-14,y+10),(x+14,y-10)],start+dur*.2,dur,color,4,seed+1)

    def export(self): return self.im
