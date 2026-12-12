"""Compile a validated dossier into an explanation plan the engine can test.

Order of operations — each step can refuse:

1. ``validate_dossier``: is the research fit to build a film from?
2. ``topological_order``: what must the viewer understand first?
3. ``choose_representation``: what is the best honest visual for each idea?
4. ``planning.assess``: can this engine actually render it here and now?

A compiled plan is a *plan*: it states the intended film, the evidence behind
every claim, which parts are illustration, and which parts are blocked. It never
claims that anything has been rendered or viewed.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from ..capabilities import CapabilityBook, RANK
from ..models import ProductionJob
from ..planning import assess
from .dossier import Dossier, topological_order, validate_dossier
from .strategy import RepresentationChoice, choose_representation


@dataclass
class Beat:
    index: int
    id: str
    concept_id: str
    title: str
    takeaway: str
    kind: str
    difficulty: int
    seconds: float
    prerequisites: list[str]
    representation: dict[str, Any]
    claims: list[dict[str, Any]]
    labels_required: list[str] = field(default_factory=list)
    narrative_role: str = "explain"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ExplanationPlan:
    subject: str
    language: str
    audience: str
    minimum: str
    valid: bool
    validation: dict[str, Any]
    order: list[str]
    beats: list[Beat]
    total_seconds: float
    target_seconds: float
    producible: bool
    blockers: list[dict[str, Any]]
    capabilities: dict[str, str] = field(default_factory=dict)
    delivery_notes: list[str] = field(default_factory=list)
    shots: list[dict[str, Any]] = field(default_factory=list)
    review_limit: str = (
        "This is a compiled explanation plan. No frame has been rendered and no footage viewed or heard. "
        "'producible' means every required capability is in the required state on this machine, nothing more."
    )

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["beats"] = [beat.to_dict() for beat in self.beats]
        return payload


def _claim_view(dossier: Dossier, claim_ids: list[str]) -> list[dict[str, Any]]:
    view = []
    for claim_id in claim_ids:
        claim = dossier.claim(claim_id)
        if claim is None:
            view.append({"id": claim_id, "text": "(missing claim)", "status": "unknown", "framing": ""})
            continue
        view.append({
            "id": claim.id,
            "text": claim.text,
            "status": claim.status,
            "framing": claim.framing,
            "label_required": claim.must_label() and bool(claim.framing),
            "sources": list(claim.source_ids),
        })
    return view


def compile_explanation(
    dossier: Dossier,
    book: CapabilityBook,
    *,
    minimum: str = "runnable",
) -> ExplanationPlan:
    """Build the ordered explanation plan, or explain why it cannot be built."""
    report = validate_dossier(dossier)
    capabilities = {name: book.get(name).status for name in book.capabilities}

    if not report.ok:
        return ExplanationPlan(
            subject=dossier.subject,
            language=dossier.language,
            audience=dossier.audience,
            minimum=minimum,
            valid=False,
            validation=report.to_dict(),
            order=[],
            beats=[],
            total_seconds=0.0,
            target_seconds=dossier.target_seconds,
            producible=False,
            blockers=[{"capability": "dossier", "status": "invalid", "reason": error, "shots": []}
                      for error in report.errors],
            capabilities=capabilities,
        )

    order, cycle = topological_order(dossier)
    if cycle:  # defensive: validate_dossier already rejected cycles
        raise ValueError(f"prerequisite cycle: {' -> '.join(cycle)}")

    beats: list[Beat] = []
    shots: list[dict[str, Any]] = []
    speech = book.capabilities.get("speech_generation")
    speech_runnable = bool(speech) and RANK.get(speech.status, 0) >= RANK[minimum]
    narration_note = ""
    if not speech_runnable:
        narration_note = (
            "No speech backend is runnable on this machine, so narration is delivered as a "
            "word-timed caption track; audio cues are limited to procedural sound design."
        )
    for index, concept_id in enumerate(order, start=1):
        concept = dossier.concept(concept_id)
        assert concept is not None
        choice: RepresentationChoice = choose_representation(concept, dossier, book, minimum=minimum)
        labels: list[str] = []
        if choice.chosen and choice.chosen in {"three_d_cutaway", "three_d_assembly", "generated_illustration"}:
            labels.append("Illustration - reconstructed, not archival footage")
        if choice.chosen == "character_scene":
            labels.append("Dramatic reconstruction - not archival footage")

        beats.append(
            Beat(
                index=index,
                id=f"b{index:02d}",
                concept_id=concept.id,
                title=concept.name,
                takeaway=concept.takeaway or concept.summary,
                kind=concept.kind,
                difficulty=int(concept.difficulty),
                seconds=concept.seconds_needed(),
                prerequisites=list(concept.prerequisite_ids),
                representation=choice.to_dict(),
                claims=_claim_view(dossier, concept.claim_ids),
                labels_required=labels,
            )
        )
        shots.append(
            {
                "id": concept.id,
                "beat_id": f"b{index:02d}",
                "purpose": concept.takeaway or concept.name,
                "medium": choice.medium or "typography",
                "scene_id": f"{dossier.subject}:{concept.id}"[:120],
                "actions": [],
                "audio_cues": [{"kind": "narration"}] if speech_runnable else [{"kind": "sfx"}],
                "estimated_seconds": concept.seconds_needed(),
            }
        )

    job = ProductionJob.from_dict({
        "job_id": f"explain:{dossier.subject}"[:80],
        "title": dossier.subject,
        "language": dossier.language,
        "shots": shots,
    })
    result = assess(job, book, minimum=minimum, include_delivery=True)

    return ExplanationPlan(
        subject=dossier.subject,
        language=dossier.language,
        audience=dossier.audience,
        minimum=minimum,
        valid=True,
        validation=report.to_dict(),
        order=order,
        beats=beats,
        total_seconds=sum(beat.seconds for beat in beats),
        target_seconds=dossier.target_seconds,
        producible=result["status"] == "ready",
        blockers=result["blockers"],
        capabilities=capabilities,
        delivery_notes=[narration_note] if narration_note else [],
        shots=shots,
    )


def explain_plan(plan: ExplanationPlan) -> str:
    """Render a compiled plan as text a producer can act on."""
    lines: list[str] = [f"Explanatory film: {plan.subject} ({plan.audience}, {plan.language})"]
    if not plan.valid:
        lines.append("DOSSIER REJECTED:")
        lines.extend(f"  - {error}" for error in plan.validation.get("errors", []))
        return "\n".join(lines)

    lines.append(
        f"reading order: {' > '.join(plan.order)}  "
        f"| {len(plan.beats)} beats, ~{plan.total_seconds:.0f}s of {plan.target_seconds:.0f}s target"
    )
    for beat in plan.beats:
        representation = beat.representation
        state = "OK" if representation.get("available") else "BLOCKED"
        fallback = ""
        if representation.get("degraded"):
            fallback = f" (degraded from {representation['intended']})"
        lines.append(
            f"{beat.id} [{beat.kind}, difficulty {beat.difficulty}, {beat.seconds:.0f}s] "
            f"{beat.title} -> {representation.get('chosen') or 'none'} [{state}]{fallback}"
        )
        lines.append(f"    takeaway: {beat.takeaway}")
        unlabelled = [claim for claim in beat.claims if claim["status"] in ("disputed", "uncertain")]
        for claim in unlabelled:
            flag = "labeled" if claim["label_required"] else "UNLABELED"
            lines.append(f"    claim ({claim['status']}, {flag}): {claim['text']}")
        for label in beat.labels_required:
            lines.append(f"    on-screen label: {label}")
        if representation.get("blocked_reason"):
            lines.append(f"    why blocked: {representation['blocked_reason']}")

    warnings = plan.validation.get("warnings", [])
    if warnings:
        lines.append("warnings:")
        lines.extend(f"  - {warning}" for warning in warnings)
    if plan.blockers:
        lines.append("producibility blockers:")
        for blocker in plan.blockers:
            shots = ", ".join(blocker.get("shots") or []) or "-"
            lines.append(f"  - {blocker['capability']}: {blocker['reason']} [concepts: {shots}]")
        lines.append("=> BLOCKED: this plan cannot be produced on this machine as specified.")
    else:
        lines.append("=> every represented idea maps to a capability at the required state")
    for note in plan.delivery_notes:
        lines.append(f"delivery note: {note}")
    lines.append(plan.review_limit)
    return "\n".join(lines)
