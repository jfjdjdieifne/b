"""Validate story graph, temporal order and motivated scene handoffs."""
from collections import defaultdict, deque
from .models import ProductionJob

class ContinuityError(ValueError): pass

def validate_job(job: ProductionJob) -> list[str]:
    errors=[]; by_id={s.id:s for s in job.shots}
    if len(by_id)!=len(job.shots): errors.append("shot IDs must be unique")
    if job.fps<=0 or job.width<=0 or job.height<=0: errors.append("invalid delivery dimensions or fps")
    evidence={e.id for e in job.evidence}
    for s in job.shots:
        if s.estimated_seconds<=0: errors.append(f"{s.id}: duration must be positive")
        missing=set(s.evidence_ids)-evidence
        if missing: errors.append(f"{s.id}: unknown evidence IDs {sorted(missing)}")
        nxt=s.transition_out.next_shot_id
        if nxt and nxt not in by_id: errors.append(f"{s.id}: missing next shot {nxt}")
        if nxt and not s.transition_out.motivation.strip(): errors.append(f"{s.id}: transition has no motivation")
        if nxt and not s.continuity_out: errors.append(f"{s.id}: continuity_out is required for handoff to {nxt}")
        if nxt and not by_id[nxt].continuity_in: errors.append(f"{nxt}: continuity_in is required")
        if nxt and s.continuity_out != by_id[nxt].continuity_in:
            errors.append(f"{s.id}->{nxt}: continuity contract mismatch")
    # Detect cycles and unreachable shots; a film may have several sequences only when declared.
    incoming=defaultdict(int)
    for s in job.shots:
        if s.transition_out.next_shot_id: incoming[s.transition_out.next_shot_id]+=1
    roots=[s.id for s in job.shots if incoming[s.id]==0]
    if job.shots and not roots: errors.append("shot graph contains a cycle")
    visited=set(); queue=deque(roots)
    while queue:
        sid=queue.popleft()
        if sid in visited: continue
        visited.add(sid); nxt=by_id[sid].transition_out.next_shot_id
        if nxt: queue.append(nxt)
    if len(visited)!=len(job.shots): errors.append(f"unreachable shots: {sorted(set(by_id)-visited)}")
    return errors

def require_valid(job: ProductionJob) -> None:
    errors=validate_job(job)
    if errors: raise ContinuityError("\\n".join(errors))
