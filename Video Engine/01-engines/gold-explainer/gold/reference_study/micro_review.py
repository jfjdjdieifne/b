#!/usr/bin/env python3
"""Create 15fps frame strips around detected edits and strongest motion peaks.

The 2fps ledger covers every half second; this second pass samples much more
closely around edit/motion events. A human must inspect the strips; detections are
not asserted to be cuts or camera moves without visual confirmation.
"""
import csv,json,math
from pathlib import Path
import cv2
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent; ROOT=Path('/home/user/build/reference_inputs')
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
def tc(t): return f'{int(t//60):02d}:{t%60:05.2f}'
def main():
 man=json.loads((BASE/'manifest.json').read_text())
 for row in man['videos']:
  rid=row['ref']; od=BASE/rid; md=json.loads((od/'metrics.json').read_text());m=list(csv.DictReader(open(od/'motion_8hz.csv')))
  candidates=[]
  for c in md['candidate_cuts']: candidates.append((c['time_s'],'candidate-edit'))
  peaks=sorted(m,key=lambda x:float(x['flow_magnitude_px_per_sample']),reverse=True)
  npeak=0
  for x in peaks:
   t=float(x['time_s'])
   if t<0.35 or t>row['duration_s']-0.35: continue
   if any(abs(t-u)<0.75 for u,_ in candidates): continue
   if any(abs(t-u)<1.0 for u,_ in [(q[0],q[1]) for q in candidates if q[1]=='motion-peak']): continue
   candidates.append((t,'motion-peak'));npeak+=1
   if npeak>=4:break
  # limit dense high-cut sections while preserving temporal coverage
  candidates.sort()
  if len(candidates)>12:
   cuts=[c for c in candidates if c[1]=='candidate-edit']
   peaks=[c for c in candidates if c[1]=='motion-peak']
   # retain up to 8 evenly distributed candidate edits + up to 4 strongest sampled peaks already in time order
   if len(cuts)>8:
    cuts=[cuts[round(i*(len(cuts)-1)/7)] for i in range(8)]
   candidates=sorted(cuts+peaks)
  cap=cv2.VideoCapture(str(ROOT/f'{rid}.mp4'));fps=cap.get(cv2.CAP_PROP_FPS) or 30
  rows=[]
  for j,(t,kind) in enumerate(candidates):
   tiles=[]
   for k in range(12):
    dt=(k-4.0)/15.0; tt=max(0,min(row['duration_s']-1/fps,t+dt));cap.set(cv2.CAP_PROP_POS_MSEC,tt*1000);ok,bgr=cap.read()
    if not ok:continue
    rgb=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB);im=Image.fromarray(rgb);im.thumbnail((160,90));cell=Image.new('RGB',(160,112),(8,10,14));cell.paste(im,((160-im.width)//2,0));ImageDraw.Draw(cell).text((3,93),tc(tt),font=F,fill='white');tiles.append(cell)
   rows.append((t,kind,tiles))
  cap.release();odir=od/'micro_review';odir.mkdir(exist_ok=True)
  for page0 in range(0,len(rows),6):
   group=rows[page0:page0+6];S=Image.new('RGB',(6+12*162,6+len(group)*130),(17,19,25));d=ImageDraw.Draw(S)
   for r,(t,kind,tiles) in enumerate(group):
    y=4+r*130;d.text((4,y+3),f'{tc(t)} {kind}',font=F,fill=(255,215,100))
    for c,im in enumerate(tiles):S.paste(im,(165+c*162,y+17))
   S.save(odir/f'events_{page0//6+1:02d}.jpg',quality=88,optimize=True)
  with open(odir/'events.csv','w',newline='') as f:
   wr=csv.writer(f);wr.writerow(['time_s','type','strip_page','strip_row']);
   for j,(t,kind,_) in enumerate(rows):wr.writerow([round(t,4),kind,f'events_{j//6+1:02d}.jpg',j%6])
  print(rid,'events',len(rows))
if __name__=='__main__':main()
