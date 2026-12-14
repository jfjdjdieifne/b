#!/usr/bin/env python3
"""Audit 0.5-second visual-ledger coverage for every reference clip."""
import csv,json,math
from pathlib import Path
BASE=Path(__file__).resolve().parent
m=json.loads((BASE/'manifest.json').read_text()); summary=json.loads((BASE/'STUDY_SUMMARY.json').read_text())
by={x['ref']:x for x in summary['videos']}; rows=[];errors=[]
for src in m['videos']:
 r=src['ref'];s=by[r];fps=s['fps'];n=s['frames'];dur=n/fps
 # samples use every round(fps/2) decoded frame; match the generator.
 step=max(1,round(fps/2)); expected=list(range(0,n,step)); got=s['halfsecond_samples']
 if got!=len(expected):errors.append(f'{r}: expected {len(expected)} samples, got {got}')
 pages=math.ceil(got/24); actual=len(list((BASE/r/'filmstrip_2fps').glob('p*.jpg')))
 if actual!=pages:errors.append(f'{r}: expected {pages} pages, got {actual}')
 for j,fi in enumerate(expected):
  rows.append([r,j,round(fi/fps,4),fi,f'filmstrip_2fps/p{j//24+1:03d}.jpg',j%24])
with (BASE/'FRAME_COVERAGE.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['ref','sample_index','time_s','source_frame_index','sheet_relative_path','cell_index']);w.writerows(rows)
micro_events=0
for x in m['videos']:
 p=BASE/x['ref']/'micro_review'/'events.csv'
 if p.exists():
  with p.open(newline='') as f: micro_events += max(0,sum(1 for _ in csv.reader(f))-1)
report={'videos':len(m['videos']),'samples_expected_and_recorded':len(rows),'sampling':'decoded source frames at ~2 fps (one every ~0.5 s); see FRAME_COVERAGE.csv','micro_review_event_strips':micro_events,'errors':errors,'status':'PASS' if not errors else 'FAIL'}
(BASE/'COVERAGE_AUDIT.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2));raise SystemExit(bool(errors))
