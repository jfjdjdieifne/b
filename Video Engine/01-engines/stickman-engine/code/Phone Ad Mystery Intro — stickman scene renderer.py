#!/usr/bin/env python3
"""Full intro rebuild using the approved independent stick-man drawing engine.
Continuous drawn-on figures, props, diagrams, real-source citation boards, and tracked camera.
No card-slideshow renderer; does not touch studio engine, director, library, or plan.json.
"""
from pathlib import Path
import json, math, subprocess, wave
import imageio_ffmpeg
from engine import Sketch, W, H, INK, MUTED, RED, OCHRE, TEAL, PAPER, smooth
# Convenience: scene authors may pass either (x,y) or x,y for hand-lettered labels.
_original_text = Sketch.text
def _scene_text(self, txt, *args, **kwargs):
    if args and isinstance(args[0], (tuple, list)):
        return _original_text(self, txt, *args, **kwargs)
    x, y, start, dur, *tail = args
    return _original_text(self, txt, (x, y), start, dur, *tail, **kwargs)
Sketch.text = _scene_text
ROOT=Path('/home/user/studio'); PROJ=ROOT/'projects/phone_ad_mystery_intro'; FONT=ROOT/'assets/fonts/Caveat.ttf'
FPS=30; OUT=PROJ/'renders/intro_stickman.mp4'

def stroke(s,pts,t,d=.5,c=INK,w=3,seed=0): s.stroke(pts,t,d,c,w,seed)
def title(s,txt,y=70,t=.08,c=INK,size=36,seed=1): s.text(txt,(W/2,y),t,.65,size,c,rotate=-1,seed=seed)
def cage(s,x,y,t,scale=1,seed=1):
    w=90*scale; h=100*scale
    s.stroke([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2),(x-w/2,y-h/2)],t,.8,INK,3,seed)
    for i in range(1,5): s.stroke([(x-w/2+i*w/5,y-h/2),(x-w/2+i*w/5,y+h/2)],t+.3,.5,MUTED,2,seed+i)
    s.stroke([(x-w/2-10*scale,y+h/2),(x+w/2+10*scale,y+h/2)],t+.65,.25,OCHRE,4,seed+8)
    s.circle(x,y-h*.65,11*scale,9*scale,t+.7,.25,TEAL,2,seed+9)
    s.stroke([(x,y-h*.56),(x-10*scale,y-h*.48),(x-16*scale,y-h*.57)],t+.85,.25,TEAL,2,seed+10)
def phone_back(s,x,y,start,dur,scale=1,seed=0):
    w=72*scale;h=118*scale
    pts=[(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2),(x-w/2,y-h/2)]
    s.stroke(pts,start,dur,INK,3,seed)
    s.circle(x+w*.25,y-h*.28,4*scale,4*scale,start+dur*.55,dur*.18,TEAL,2,seed+1)
    s.circle(x+w*.10,y-h*.28,4*scale,4*scale,start+dur*.62,dur*.18,TEAL,2,seed+2)

def document(s,x,y,t,year,lines,source,seed=10):
    w=310;h=220
    s.box((x-w/2,y-h/2,x+w/2,y+h/2),t,.6,INK,3,seed,fill=(255,253,247))
    s.text('SOURCE RECORD',(x,y-h/2+24),t+.55,.32,22,TEAL,seed=seed+1)
    s.stroke([(x-w/2+25,y-h/2+50),(x+w/2-25,y-h/2+50)],t+.8,.25,OCHRE,3,seed+2)
    s.text(year,(x-w/2+82,y-h/2+78),t+1.0,.35,25,RED,seed=seed+3)
    for i,line in enumerate(lines): s.text(line,(x,y-h/2+112+i*28),t+1.25+i*.18,.3,22,INK,seed=seed+4+i)
    s.text(source,(x,y+h/2-20),t+2.1,.35,16,MUTED,seed=seed+15)
def scene(s,idx,u,dur):
    # Title/lead is written onto the page, not placed as a static slide.
    if idx==0:
        title(s,'A TOPIC. A PHONE. AN UNSETTLING MATCH.',52,.08,TEAL,32)
        s.stickman(185,344,.15,1.35,'talk',.88,INK,11);s.stickman(365,344,.55,1.2,'listen',.88,INK,21)
        s.stroke([(105,418),(457,418)],.9,.35,INK,3,31)
        s.bubble((130,132,435,200),.95,.65,'“A parrot?”',44,TEAL)
        phone_back(s,590,358,1.25,.8,.9,53);s.text('FACE DOWN',(590,435),1.9,.35,23,MUTED,seed=55)
        s.box((720,240,880,386),2.15,.65,INK,3,66,fill=(253,251,244));cage(s,800,307,2.55,.62,67)
        s.text('LATER: A CAGE AD?',800,425,2.95,.45,24,RED,seed=70)
    elif idx==1:
        title(s,'THE HYPOTHETICAL FEED',58,.08,TEAL,35)
        s.stickman(145,360,.1,1.15,'talk',.75,INK,1);s.bubble((70,125,365,192),.6,.6,'“Thinking of a parrot”',5,TEAL)
        s.phone(548,350,.45,.8,1.35,24)
        s.box((475,285,624,360),1.1,.65,TEAL,2,30,fill=(255,253,247));s.text('NO BIRD SEARCH',(550,306),1.55,.4,19,TEAL,seed=32)
        s.box((695,222,895,415),1.7,.75,INK,3,40,fill=(255,253,247));cage(s,795,300,2.05,.70,41)
        s.text('ILLUSTRATIVE AD',(795,382),2.85,.4,19,RED,seed=51)
        s.arrow((635,314),(681,314),3.05,.35,OCHRE,4,60)
    elif idx==2:
        title(s,'THE MATCH GRABS YOUR ATTENTION',62,.1,RED,34)
        s.stickman(250,365,.2,1.3,'listen',.9,INK,3);s.phone(475,350,.5,.8,1.25,30)
        cage(s,740,300,1.0,.95,70);s.circle(740,300,88,88,1.8,.6,RED,4,80)
        s.text('A STRIKING MATCH IS STILL A CLUE',(480,463),2.8,.45,27,INK,seed=90)
    elif idx==3:
        title(s,'TWO QUESTIONS — NOT A VERDICT',58,.08,TEAL,35)
        s.stickman(480,360,.1,1.15,'listen',.92,INK,15)
        s.circle(480,195,27,27,.8,.45,RED,4,17);s.text('?',(480,194, ),.95,.25,38,RED,seed=19)
        s.stroke([(480,228),(245,285)],1.4,.5,OCHRE,4,20);s.stroke([(480,228),(715,285)],1.7,.5,RED,4,21)
        s.box((80,285,395,370),2.0,.55,INK,3,23,fill=(255,253,247));s.text('COINCIDENCE?',238,327,2.35,.35,30,OCHRE,seed=24)
        s.box((565,285,880,370),2.2,.55,INK,3,25,fill=(255,253,247));s.text('PHONE LISTENING?',722,327,2.55,.35,27,RED,seed=26)
        s.text('We have a question. We do not yet have a cause.',480,442,3.05,.45,23,MUTED,seed=27)
    elif idx==4:
        title(s,'FIRST QUESTION: COINCIDENCE?',55,.08,TEAL,34)
        s.stickman(220,365,.12,1.0,'listen',.82,INK,31);s.phone(430,350,.4,.7,1.2,35)
        s.stroke([(315,291),(430,291)],.85,.4,OCHRE,4,36)
        s.circle(520,242,27,27,1.05,.4,RED,4,37);s.text('?',(520,242),1.25,.3,36,RED,seed=38)
        s.bubble((560,132,870,205),1.5,.5,'“Just coincidence?”',39,TEAL)
        s.text('A plausible question — not an answer.',715,330,2.1,.4,23,MUTED,seed=40)
    elif idx==5:
        title(s,'SECOND QUESTION: WAS IT LISTENING?',55,.08,RED,31)
        s.phone(360,338,.1,.65,1.35,41)
        # The microphone and sound marks are question symbols, not evidence.
        s.box((600,170,666,278),.55,.5,RED,3,42,fill=(255,253,247));s.circle(633,156,19,19,.95,.3,RED,3,43)
        for j in range(3):
            r=44+j*20;s.stroke([(673,175-r*.08),(690+r,220),(673,265+r*.08)],1.25+j*.18,.4,OCHRE,3,45+j)
        s.bubble((710,125,900,205),1.85,.45,'A question.',46,RED)
        s.text('The illustration asks what happened; it does not show that it did.',480,430,2.3,.42,22,INK,seed=50)
    elif idx==6:
        title(s,'A REAL TECHNOLOGY — A SPECIFIC USE',54,.08,TEAL,33)
        s.box((42,200,250,360),.15,.6,INK,3,1,fill=(255,253,247));s.text('TV AD',(146,379),.75,.35,23,TEAL,seed=3)
        s.stroke([(85,260),(115,235),(145,285),(175,240),(210,270)],.9,.55,RED,3,4)
        s.arrow((260,278),(345,278),1.1,.45,OCHRE,4,10)
        s.box((350,200,560,360),1.35,.55,INK,3,12,fill=(255,253,247))
        for j in range(5): s.stroke([(385+j*31,240),(385+j*31,318)],1.75+j*.08,.32,TEAL if j%2 else INK,4,15+j)
        s.text('HIDDEN SOUND MARKER',(455,385),2.3,.4,21,TEAL,seed=23)
        s.arrow((570,278),(656,278),2.5,.42,OCHRE,4,25)
        s.phone(755,305,2.8,.8,1.15,27);s.text('APP MIC',(755,390),3.45,.35,22,TEAL,seed=31)
        s.text('Marker detection ≠ understanding your conversation.',480,462,3.7,.4,23,RED,seed=32)
    elif idx==7:
        title(s,'WHAT THE FTC ACTUALLY DOCUMENTED',58,.08,TEAL,34)
        s.stickman(145,373,.1,1.0,'talk',.75,INK,1)
        document(s,635,297,.25,'MARCH 2016',['Warning letters to 12','app developers over','SilverPush code.'],'FTC · official release · Mar 17, 2016',5)
        s.arrow((267,284),(440,284),1.5,.55,OCHRE,4,30)
        s.text('The letters described apps that appeared to contain the code.',480,457,2.8,.45,23,INK,seed=40)
    elif idx==8:
        title(s,'A SIGNAL CAN BE A MARKER — NOT A CHAT',58,.08,TEAL,32)
        s.box((45,200,248,358),.12,.55,INK,3,1,fill=(255,253,247));s.text('TV AD',(147,378),.7,.3,22,TEAL,seed=2)
        s.arrow((258,280),(345,280),.9,.4,OCHRE,4,5)
        s.box((350,200,560,358),1.1,.55,INK,3,6,fill=(255,253,247))
        for j in range(5): s.stroke([(385+j*30,240),(385+j*30,315)],1.35+j*.06,.3,INK,4,10+j)
        s.arrow((570,280),(652,280),1.75,.38,OCHRE,4,18);s.phone(755,307,2.0,.75,1.1,20)
        s.text('The analogy: like a barcode a microphone can detect.',480,445,2.5,.45,23,INK,seed=30)
    elif idx==9:
        title(s,'DOCUMENTED  /  SUSPECTED',58,.08,TEAL,36)
        s.box((48,155,430,390),.15,.55,INK,3,1,fill=(255,253,247));s.text('DOCUMENTED',(239,194),.65,.35,29,TEAL,seed=2)
        s.box((90,230,388,333),1.0,.5,TEAL,2,3,fill=(245,241,229));s.text('FTC · 2016',(239,255),1.25,.35,25,INK,seed=4);s.text('warning letters',(239,297),1.65,.35,23,MUTED,seed=5)
        s.box((530,155,912,390),.2,.55,INK,3,20,fill=(255,253,247));s.text('SUSPECTED',(721,194),.7,.35,29,RED,seed=21)
        s.stickman(720,350,.9,1.0,'listen',.72,INK,22);s.bubble((635,229,815,280),1.1,.4,'“my chat?”',23,RED)
        s.text('Let’s keep the public record separate from the fear.',480,442,2.0,.45,23,INK,seed=26)
    elif idx==10:
        title(s,'TWELVE DEVELOPERS. ONE PUBLIC ACTION.',58,.08,TEAL,32)
        # Animated 3x4 matrix of generic app/developer tiles; no fabricated brand logos.
        for j in range(12):
            col=j%4; row=j//4; x=110+col*160; y=176+row*68; st=.12+j*.22
            s.box((x-34,y-22,x+34,y+22),st,.32,INK,2,100+j,fill=(255,253,247))
            s.phone(x,y,st+.12,.30,.20,120+j)
        s.text('12 APP DEVELOPERS RECEIVED WARNING LETTERS',(480,425),2.85,.48,24,RED,seed=140)
        s.text('The number is developers — not recorded conversations.',480,462,3.35,.4,20,MUTED,seed=141)
    elif idx==11:
        title(s,'HOW THE MARKER DETECTOR WORKED',55,.08,TEAL,32)
        s.box((38,193,245,350),.1,.5,INK,3,1,fill=(255,253,247));s.text('TV AD',(141,374),.7,.3,22,TEAL,seed=2)
        s.stroke([(73,272),(101,247),(130,291),(159,247),(193,275)],.75,.55,RED,3,4)
        s.arrow((254,272),(326,272),1.3,.42,OCHRE,4,5)
        s.box((333,193,558,350),1.65,.5,INK,3,6,fill=(255,253,247))
        for j in range(6): s.stroke([(365+j*29,232),(365+j*29,310)],2.0+j*.08,.38,TEAL if j%2 else INK,4,10+j)
        s.text('HIDDEN MARKER',(445,374),2.8,.3,21,TEAL,seed=20)
        s.arrow((567,272),(640,272),3.0,.42,OCHRE,4,21)
        s.phone(737,300,3.25,.8,1.08,25);s.text('APP MIC',(737,376),4.0,.3,22,TEAL,seed=30)
        s.box((792,213,923,347),4.25,.45,RED,2,33,fill=(255,253,247));s.text('DETECT',(858,263),4.75,.28,18,RED,seed=34)
        s.text('Like a barcode: a known signal, not the words of your chat.',480,448,5.0,.45,22,INK,seed=40)
    elif idx==12:
        title(s,'A SPECIFIC CAPABILITY IS NOT PROOF OF CHAT RECORDING',55,.08,RED,29)
        s.stickman(150,365,.1,1.0,'listen',.72,INK,1)
        document(s,690,284,.2,'MARCH 2016',['SilverPush code in apps','could detect markers in TV ads'],'FTC · official warning-letter release',3)
        s.arrow((272,287),(348,287),1.1,.35,OCHRE,4,20)
        s.stroke([(386,230),(436,280)],1.6,.45,RED,4,21);s.stroke([(436,230),(386,280)],1.8,.45,RED,4,22)
        s.text('The letters did not establish that ordinary conversations were recorded.',480,456,2.2,.45,21,INK,seed=24)
    elif idx==13:
        title(s,'A SEPARATE FTC STORY — YEARS LATER',56,.08,TEAL,31)
        s.stroke([(145,210),(815,210)],.35,.45,OCHRE,5,5)
        s.circle(205,210,16,16,.55,.3,RED,3,6);s.circle(755,210,16,16,1.1,.3,RED,3,7)
        s.text('2016',(205,162),.8,.4,31,RED,seed=8);s.text('2026',(755,162),1.25,.4,31,RED,seed=9)
        s.box((65,260,425,378),1.5,.5,INK,3,10,fill=(255,253,247));s.text('SILVERPUSH',(245,294),1.9,.4,25,TEAL,seed=11);s.text('TV-ad sound markers',(245,342),2.3,.4,22,INK,seed=12)
        s.box((535,260,895,378),2.1,.5,INK,3,13,fill=(255,253,247));s.text('“ACTIVE LISTENING”',(715,294),2.45,.4,23,RED,seed=14);s.text('marketing claims',(715,342),2.8,.4,22,INK,seed=15)
        s.text('Different cases; neither explains this specific ad.',480,447,3.05,.4,23,MUTED,seed=16)
    elif idx==14:
        title(s,'THE FTC SAID THE SERVICE WAS NOT BASED ON VOICE DATA',56,.08,TEAL,29)
        document(s,630,298,.2,'FTC ORDER',['“Active Listening” marketing','claim settlement','Service not based on voice data'],'FTC · official release · 2026',20)
        s.stickman(220,372,.2,1.0,'listen',.75,INK,2)
        s.arrow((300,294),(430,294),1.6,.4,OCHRE,4,10)
        s.text('That finding does not establish that phones secretly recorded customers.',480,457,2.6,.45,22,RED,seed=13)
    elif idx==15:
        title(s,'THE AD IS REAL. THE CAUSE IS STILL A HYPOTHESIS.',55,.08,RED,29)
        s.phone(235,328,.2,.8,1.0,1);s.box((145,270,325,350),.7,.45,TEAL,2,3,fill=(255,253,247));cage(s,235,310,1.1,.42,5)
        s.arrow((365,316),(458,316),1.45,.4,OCHRE,4,10)
        s.bubble((470,252,850,335),1.8,.55,'WHAT CONNECTED THE CLUES?',12,TEAL)
        s.text('Timing alone is not the missing evidence.',480,430,2.6,.45,24,INK,seed=20)
    else:
        title(s,'WHAT ELSE COULD CONNECT THE CLUES?',55,.08,TEAL,33)
        labs=['SEARCH','APP USE','PURCHASE','SHARED DEVICE'];xs=[145,365,595,815]
        for j,(x,l) in enumerate(zip(xs,labs)):
            st=.2+j*.32;s.box((x-70,200,x+70,326),st,.38,INK,3,30+j,fill=(255,253,247))
            s.circle(x-5,244,18,18,st+.25,.3,TEAL,3,40+j);s.stroke([(x+9,258),(x+29,279)],st+.45,.25,TEAL,4,50+j)
            s.text(l,(x,350),st+.55,.3,21,INK,seed=60+j)
        s.text('Next: test explanations against the evidence.',480,441,2.65,.4,25,RED,seed=70)

def tracked(im,u,idx):
    # Ken Burns-style push with pan targets: tracks across the live drawing rather than card zoom.
    big=im.resize((1056,594))
    max_push=[.10,.10,.11,.10,.08,.08,.04,.05,.04,.07,.05,.04,.05,.08,.05,.09,.08]
    z=1.0+max_push[idx]*smooth(u)
    cw=int(W*1.10/z);ch=int(H*1.10/z)
    # Pan/focus travel follows the drawn action (conversation → phone, TV → marker → handset).
    paths=[(.40,.61),(.40,.62),(.56,.72),(.50,.50),(.40,.55),(.46,.63),(.25,.74),(.52,.61),(.24,.73),(.40,.60),(.50,.50),(.24,.75),(.38,.58),(.38,.65),(.43,.60),(.38,.62),(.50,.50)]
    a,b=paths[idx];fx=a+(b-a)*smooth(u)
    fy=.49+.025*math.sin(math.pi*u)
    cx=int(fx*1056);cy=int(fy*594);x=max(0,min(1056-cw,cx-cw//2));y=max(0,min(594-ch,cy-ch//2))
    return big.crop((x,y,x+cw,y+ch)).resize((W,H))

plan=json.load(open(PROJ/'renders/plan.json')); shots=plan['shots']
# retain the exact already-approved English VO and duration, with no music.
D=92.37; ff=imageio_ffmpeg.get_ffmpeg_exe(); voice=str(PROJ/'voice.mp3')
cmd=[ff,'-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',voice,'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar','48000','-t',str(D),'-movflags','+faststart',str(OUT)]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
try:
    total=round(D*FPS); starts=[s.get('t0',0) for s in shots];ends=[s.get('t1',D) for s in shots]
    for fi in range(total):
        t=fi/FPS; idx=next((j for j,(a,b) in enumerate(zip(starts,ends)) if a<=t<b),len(shots)-1)
        a,b=starts[idx],ends[idx]; local=max(0,t-a);dur=max(.1,b-a);u=max(0,min(1,local/dur))
        # Compress reveal timing on brief spoken beats so every drawn element lands before the cut.
        scale=max(1.0,5.0/dur); draw_t=local*scale
        sk=Sketch(draw_t,fi,str(FONT));scene(sk,idx,u,dur);fr=tracked(sk.export(),u,idx)
        if idx>0 and t-a<.18:
            pdur=max(.1,ends[idx-1]-starts[idx-1]);pscale=max(1.0,5.0/pdur);pend=pdur*pscale
            prevsk=Sketch(pend,fi-1,str(FONT));scene(prevsk,idx-1,1,pdur)
            import PIL.Image
            fr=PIL.Image.blend(tracked(prevsk.export(),1,idx-1),fr,(t-a)/.18)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close();err=proc.stderr.read();rc=proc.wait()
    if rc:raise RuntimeError(err.decode('utf-8','replace'))
finally:
    if proc.poll() is None:proc.kill()
print(f'RENDERED {OUT} frames={total} scenes={len(shots)}')
