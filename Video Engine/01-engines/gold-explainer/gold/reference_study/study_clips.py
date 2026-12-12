#!/usr/bin/env python3
"""Reference-study ingest for the educational-clips folder.

For each manifest video: decodes the complete source frame stream, samples a 2 fps
(0.5 s) visual ledger, writes 24-frame timecoded contact sheets, and measures
8 Hz inter-frame motion signals. The motion metrics are triage aids, never a
substitute for visual review. No source video is modified.

Usage: python3 study_clips.py [--root /home/user/build/reference_inputs]
Requires: opencv-python, numpy, Pillow.
"""
from __future__ import annotations
import argparse, csv, json, math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
MANIFEST = BASE / 'manifest.json'
OUT = BASE
FONT_PATHS = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf']

def font(sz=13):
    for p in FONT_PATHS:
        try: return ImageFont.truetype(p,sz)
        except Exception: pass
    return ImageFont.load_default()
F=font(13)

def tc(t):
    m=int(t//60); s=t-60*m
    return f'{m:02d}:{s:05.2f}'

def make_sheet(items, path, cols=4, rows=6, thumb=(256,144)):
    if not items: return
    tw,th=thumb; label=22; pad=4
    page=Image.new('RGB',(cols*(tw+pad)+pad,rows*(th+label+pad)+pad),(15,18,24))
    d=ImageDraw.Draw(page)
    for j,(t,img) in enumerate(items):
        x=pad+(j%cols)*(tw+pad); y=pad+(j//cols)*(th+label+pad)
        page.paste(img,(x,y)); d.text((x+3,y+th+2),tc(t),font=F,fill=(244,244,239))
    page.save(path,quality=90,optimize=True)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',default='/home/user/build/reference_inputs');ap.add_argument('--sample-fps',type=float,default=2.0);ap.add_argument('--motion-hz',type=float,default=8.0)
    a=ap.parse_args(); root=Path(a.root)
    man=json.loads(MANIFEST.read_text())
    all_summary=[]
    for row in man['videos']:
        rid=row['ref']; src=root/f'{rid}.mp4'; od=OUT/rid
        od.mkdir(parents=True,exist_ok=True)
        if not src.exists(): raise FileNotFoundError(src)
        cap=cv2.VideoCapture(str(src))
        if not cap.isOpened(): raise RuntimeError(f'cannot decode {src}')
        fps=cap.get(cv2.CAP_PROP_FPS) or 24.0; nframes=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); w=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration=nframes/fps if fps else row['duration_s']
        # Full decode; collect sparse views at 2fps and motion summaries at 8Hz.
        samples=[]; motion=[]; cuts=[]; prev_small=None; prev_hist=None; prev_motion_gray=None; last_sample=-1
        sample_step=max(1,int(round(fps/a.sample_fps))); motion_step=max(1,int(round(fps/a.motion_hz)))
        idx=0;diffs=[]
        while True:
            ok,bgr=cap.read()
            if not ok: break
            t=idx/fps
            small=cv2.resize(bgr,(192,108),interpolation=cv2.INTER_AREA)
            gray=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY)
            # At every source frame: histogram-cut cue and frame-change cue.
            hist=cv2.calcHist([small],[0,1,2],None,[8,8,8],[0,256,0,256,0,256])
            hist=cv2.normalize(hist,hist).flatten()
            if prev_small is not None:
                diff=float(cv2.absdiff(gray,prev_small).mean())
                hdist=float(cv2.compareHist(hist,prev_hist,cv2.HISTCMP_BHATTACHARYYA))
                diffs.append((t,diff,hdist))
                if hdist>0.45 and diff>22:
                    if not cuts or t-cuts[-1]['time_s']>0.12:
                        cuts.append({'time_s':round(t,4),'hist_bhatta':round(hdist,4),'gray_delta_mean':round(diff,3)})
            else: diff=0.0; hdist=0.0
            # One still every half-second, with original aspect ratio fitted to a fixed canvas.
            if idx%sample_step==0:
                rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB); im=Image.fromarray(rgb); im.thumbnail((256,144))
                canvas=Image.new('RGB',(256,144),(8,10,14)); canvas.paste(im,((256-im.width)//2,(144-im.height)//2))
                samples.append((round(t,4),canvas))
            # At 8Hz, estimate how much changes and whether activity is local or frame-wide.
            if idx%motion_step==0:
                if prev_motion_gray is None: flowmag=0.0; active=0.0; mean_delta=0.0
                else:
                    flow=cv2.calcOpticalFlowFarneback(prev_motion_gray,gray,None,0.5,2,9,2,5,1.1,0)
                    mag=cv2.magnitude(flow[...,0],flow[...,1])
                    flowmag=float(np.mean(mag)); active=float(np.mean(mag>0.35)); mean_delta=float(cv2.absdiff(gray,prev_motion_gray).mean())
                motion.append((round(t,4),round(flowmag,5),round(active,5),round(mean_delta,4)))
                prev_motion_gray=gray
            prev_small=gray;prev_hist=hist;idx+=1
        cap.release()
        # page the 2fps ledger (24 frames = 12 seconds per page); every half-second is represented.
        sd=od/'filmstrip_2fps'; sd.mkdir(exist_ok=True)
        for k in range(0,len(samples),24):
            make_sheet(samples[k:k+24],sd/f'p{k//24+1:03d}.jpg',cols=4,rows=6)
        # Persist quantitative signals, cuts, and method limits.
        with (od/'motion_8hz.csv').open('w',newline='') as f:
            wr=csv.writer(f);wr.writerow(['time_s','flow_magnitude_px_per_sample','active_pixel_fraction','gray_delta_mean']);wr.writerows(motion)
        json.dump({'ref':rid,'source_name':row['drive_name'],'drive_id':row['drive_id'],'frames_decoded':idx,'fps':fps,'duration_s':duration,'width':w,'height':h,'sample_fps':a.sample_fps,'sample_count':len(samples),'candidate_cuts':cuts,'cut_detector_note':'Candidates use low-resolution histogram + frame-difference thresholds; transitions/dissolves require human confirmation.','motion_note':'8Hz dense-flow indicators are triage signals; not semantic mover counts and not a substitute for the 15fps visual strip.'},open(od/'metrics.json','w'),ensure_ascii=False,indent=2)
        all_summary.append({'ref':rid,'frames':idx,'fps':fps,'duration_s':round(duration,3),'size':[w,h],'halfsecond_samples':len(samples),'candidate_cuts':len(cuts),'motion_rows':len(motion),'pages':math.ceil(len(samples)/24)})
        print(rid,idx,f'{fps:.3f}fps',f'{duration:.2f}s',f'samples={len(samples)} cuts?={len(cuts)} pages={math.ceil(len(samples)/24)}',flush=True)
    json.dump({'sample_fps':a.sample_fps,'motion_hz':a.motion_hz,'videos':all_summary},open(OUT/'STUDY_SUMMARY.json','w'),ensure_ascii=False,indent=2)

if __name__=='__main__': main()
