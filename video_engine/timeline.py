"""Editorial timeline primitives: explicit overlaps, sound bridges and transition intent."""
from dataclasses import dataclass, asdict
from typing import Literal

@dataclass(frozen=True)
class Clip:
    id: str
    source: str
    source_in: float
    duration: float
    timeline_start: float
    track: str = "V1"
    role: str = "picture"
    gain_db: float = 0.0

@dataclass(frozen=True)
class Edit:
    kind: Literal["cut","dissolve","match_move","whip_pan","occlusion","focus_handoff","sound_bridge","map_flythrough","continuous_camera"]
    from_clip: str
    to_clip: str
    duration: float
    motivation: str
    continuity_keys: tuple[str,...] = ()

class Timeline:
    def __init__(self): self.clips=[]; self.edits=[]
    def add_clip(self, clip: Clip):
        if clip.duration<=0 or clip.source_in<0 or clip.timeline_start<0: raise ValueError("invalid clip timing")
        if any(c.id==clip.id for c in self.clips): raise ValueError(f"duplicate clip {clip.id}")
        self.clips.append(clip)
    def add_edit(self, edit: Edit):
        ids={c.id for c in self.clips}
        if edit.from_clip not in ids or edit.to_clip not in ids: raise ValueError("edit references unknown clip")
        if edit.duration<0: raise ValueError("negative transition duration")
        if not edit.motivation.strip(): raise ValueError("every transition needs narrative motivation")
        self.edits.append(edit)
    def validate(self):
        errors=[]
        for clip in self.clips:
            if clip.timeline_start+clip.duration<clip.timeline_start: errors.append(f"{clip.id}: timeline overflow")
        for edit in self.edits:
            a=next(c for c in self.clips if c.id==edit.from_clip); b=next(c for c in self.clips if c.id==edit.to_clip)
            if edit.duration>min(a.duration,b.duration): errors.append(f"{edit.from_clip}->{edit.to_clip}: transition longer than a clip")
            if edit.kind in {"match_move","continuous_camera","focus_handoff","occlusion"} and not edit.continuity_keys:
                errors.append(f"{edit.from_clip}->{edit.to_clip}: continuity keys required for {edit.kind}")
        return errors
    def to_dict(self): return {"clips":[asdict(c) for c in self.clips],"edits":[asdict(e) for e in self.edits]}
