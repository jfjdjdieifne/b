#!/usr/bin/env python3
"""Cross-field checks for GOLD beat ledgers (stdlib only; schema remains the source of structure)."""
import json,sys
from pathlib import Path
REQ_TOP=['schema_version','project_id','fps','frame_size','duration_s','beats']
REQ_BEAT=['id','t0_s','t1_s','vo','intent','claim','visual_world','visual_action','visual_reason','sources','layers','camera','text','transition_in','transition_out','qc']
REQ_TRANS=['type','semantic_reason']
def fail(msg,errs): errs.append(msg)
def main(path):
 p=Path(path); data=json.loads(p.read_text()); errs=[]
 for k in REQ_TOP:
  if k not in data: fail(f'missing top-level field: {k}',errs)
 if errs: return errs
 if data['schema_version']!='gold-beat/1.0':fail('unsupported schema_version',errs)
 dur=float(data['duration_s']); beats=data['beats']
 if not beats: fail('beats must not be empty',errs)
 seen=set(); prev=None
 for i,b in enumerate(beats):
  label=b.get('id',f'index_{i}')
  for k in REQ_BEAT:
   if k not in b:fail(f'{label}: missing {k}',errs)
  if any(k not in b for k in REQ_BEAT):continue
  if label in seen:fail(f'{label}: duplicate id',errs)
  seen.add(label)
  t0=float(b['t0_s']);t1=float(b['t1_s']);v0=float(b['vo']['start_s']);v1=float(b['vo']['end_s'])
  if not 0<=t0<t1<=dur+1e-6:fail(f'{label}: invalid picture span {t0}–{t1}',errs)
  if not 0<=v0<v1<=dur+1e-6:fail(f'{label}: invalid VO span {v0}–{v1}',errs)
  if len(b['layers'])<2:fail(f'{label}: fewer than two purposeful visual layers',errs)
  roles={l.get('role') for l in b['layers']}
  if not ({'world','hero','evidence','route','type','foreground'} & roles):fail(f'{label}: no world/hero/evidence/route/type layer',errs)
  for l in b['layers']:
   m=l.get('motion',{});a=m.get('start_s',t0);z=m.get('end_s',t1)
   if not a<z:fail(f'{label}/{l.get("id")}: empty motion interval',errs)
   if a<t0-1e-5 or z>t1+1e-5:fail(f'{label}/{l.get("id")}: motion outside beat bounds',errs)
  cam=b['camera']; keys=cam.get('keyframes',[])
  if cam.get('mode')=='moving' and len(keys)<2:fail(f'{label}: moving camera needs 2+ keyframes',errs)
  if cam.get('mode')=='locked' and ('locked' not in cam.get('reason','').lower() and 'still' not in cam.get('reason','').lower()):fail(f'{label}: locked camera needs an explicit stillness reason',errs)
  times=[float(k['t_s']) for k in keys]
  if times!=sorted(times):fail(f'{label}: camera keyframes not time-sorted',errs)
  if any(t<t0-1e-4 or t>t1+1e-4 for t in times):fail(f'{label}: camera keyframe outside beat bounds',errs)
  claim=b['claim']; sources=b['sources']
  if claim.get('confidence') not in ('nonfactual_metaphor',) and not sources:fail(f'{label}: factual/qualified claim has no source',errs)
  if claim.get('confidence')=='unverified' and sources:pass
  if any(s.get('type')=='unknown' for s in sources) and claim.get('confidence')!='unverified':fail(f'{label}: source type unknown but claim not marked unverified',errs)
  for tn in ('transition_in','transition_out'):
   tr=b[tn]
   for k in REQ_TRANS:
    if k not in tr:fail(f'{label}/{tn}: missing {k}',errs)
   typ=tr.get('type')
   if typ in ('continuous_camera','world_line','text_match','text_to_object','object_match','material_handoff') and (not tr.get('out_anchor') or not tr.get('in_anchor')):fail(f'{label}/{tn}: semantic transition needs outgoing and incoming anchors',errs)
   if typ=='text_match' and (not tr.get('match_word') or not tr.get('anchor_box')):fail(f'{label}/{tn}: text_match needs match_word and normalized anchor_box',errs)
  for tx in b['text']:
   if tx['end_s']<=tx['start_s']:fail(f'{label}: text cue has invalid duration',errs)
   if tx['read_hold_s']>tx['end_s']-tx['start_s']+1e-5:fail(f'{label}: text hold exceeds visible duration',errs)
  if prev and b['transition_in'].get('type')=='text_match':
   old=prev['transition_out'].get('match_word')
   new=b['transition_in'].get('match_word')
   if prev['transition_out'].get('type')!='text_match' or old!=new:fail(f'{label}: incoming text_match does not pair with prior outgoing match_word',errs)
  prev=b
 return errs
if __name__=='__main__':
 if len(sys.argv)!=2: print('usage: python3 engine/gold/validate_beat_ledger.py LEDGER.json');sys.exit(2)
 errors=main(sys.argv[1])
 if errors:
  print('FAIL');print('\n'.join(' - '+e for e in errors));sys.exit(1)
 print('PASS: required structure and cross-field invariants validated')
