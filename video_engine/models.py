"""Typed production graph models; deliberately dependency-free."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict, fields, is_dataclass
from typing import Any
import json


def _build(model, payload, *, strict, context, unknown):
    """Instantiate a dataclass from a director-supplied dict.

    A language model will always emit fields the schema does not know yet
    ("lens", "mood", "notes"...). Failing with an opaque ``TypeError`` turned a
    usable plan into a crash, so unknown keys are collected and reported while
    the known fields are built. ``strict=True`` restores hard failure.
    """
    known = {f.name for f in fields(model)}
    extra = sorted(set(payload) - known)
    if extra:
        unknown[context] = extra
    return model(**{key: value for key, value in payload.items() if key in known})

@dataclass(frozen=True)
class Evidence:
    id: str
    claim: str
    source_url: str
    publisher: str = ""
    published_at: str = ""
    accessed_at: str = ""
    rights: str = "unknown"
    confidence: str = "unverified"
    excerpt_or_timecode: str = ""

@dataclass
class CameraState:
    position: tuple[float, float, float] = (0.0, 0.0, 0.0)
    target: tuple[float, float, float] = (0.0, 0.0, -1.0)
    focal_length_mm: float = 50.0
    focus_target: str = ""
    movement: str = "static"

@dataclass
class Action:
    subject: str
    verb: str
    mechanism: str = ""
    start_seconds: float = 0.0
    duration_seconds: float = 1.0
    state_before: dict[str, Any] = field(default_factory=dict)
    state_after: dict[str, Any] = field(default_factory=dict)

@dataclass
class Transition:
    kind: str
    motivation: str
    next_shot_id: str | None = None
    continuity_contract: str = ""

@dataclass
class Shot:
    id: str
    beat_id: str
    purpose: str
    medium: str
    scene_id: str
    camera_start: CameraState = field(default_factory=CameraState)
    camera_end: CameraState = field(default_factory=CameraState)
    actions: list[Action] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list)
    asset_ids: list[str] = field(default_factory=list)
    audio_cues: list[dict[str, Any]] = field(default_factory=list)
    transition_out: Transition = field(default_factory=lambda: Transition("end", "end of sequence"))
    continuity_in: str = ""
    continuity_out: str = ""
    estimated_seconds: float = 4.0

@dataclass
class ProductionJob:
    job_id: str
    title: str
    language: str
    aspect_ratio: str = "16:9"
    fps: int = 24
    width: int = 1920
    height: int = 1080
    shots: list[Shot] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict[str, Any], *, strict: bool = False) -> "ProductionJob":
        unknown: dict[str, list[str]] = {}
        shots=[]
        for item in raw.get("shots", []):
            d=dict(item)
            d["camera_start"]=_build(CameraState,d.get("camera_start",{}),strict=strict,context=f"{d.get('id','?')}.camera_start",unknown=unknown)
            d["camera_end"]=_build(CameraState,d.get("camera_end",{}),strict=strict,context=f"{d.get('id','?')}.camera_end",unknown=unknown)
            d["actions"]=[_build(Action,a,strict=strict,context=f"{d.get('id','?')}.action",unknown=unknown) for a in d.get("actions", [])]
            d["transition_out"]=_build(Transition,d.get("transition_out", {"kind":"end","motivation":"end"}),strict=strict,context=f"{d.get('id','?')}.transition_out",unknown=unknown)
            shots.append(_build(Shot,d,strict=strict,context=str(d.get("id","?")),unknown=unknown))
        if strict and unknown:
            detail = "; ".join(f"{where}: {names}" for where, names in sorted(unknown.items()))
            raise ValueError(f"unknown field(s) in plan: {detail}")
        metadata=dict(raw.get("metadata", {}))
        if unknown:
            metadata.setdefault("unrecognised_fields", {}).update(unknown)
        return cls(job_id=raw["job_id"], title=raw["title"], language=raw.get("language","en"),
                   aspect_ratio=raw.get("aspect_ratio","16:9"), fps=int(raw.get("fps",24)),
                   width=int(raw.get("width",1920)), height=int(raw.get("height",1080)), shots=shots,
                   evidence=[_build(Evidence,e,strict=strict,context="evidence",unknown=unknown) for e in raw.get("evidence",[])],
                   metadata=metadata)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def save(self, path: str) -> None:
        with open(path,"w",encoding="utf-8") as f: json.dump(self.to_dict(),f,ensure_ascii=False,indent=2)

    @classmethod
    def load(cls, path: str) -> "ProductionJob":
        with open(path,encoding="utf-8") as f: return cls.from_dict(json.load(f))
