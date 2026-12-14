"""Choose the visual representation that best explains an idea — honestly.

The rule this module enforces: a representation is chosen for what it *explains*,
and it is only promised if the engine can render it. Both facts are returned, so
a plan never hides a downgrade behind a pretty description.

Example: "how a nuclear reactor cools itself" prefers a 3D cutaway. If
``three_d_render`` is not runnable the engine says so and offers the best
available fallback (an animated diagram) instead of quietly shipping a slide,
and it never offers archive footage for something that is a process.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from ..capabilities import RANK, CapabilityBook
from .dossier import Claim, Concept, Dossier


@dataclass(frozen=True)
class Representation:
    name: str
    medium: str          # value handed to ProductionJob.shots[i].medium
    capability: str      # capability that must be runnable to render it
    rationale: str
    limitations: tuple[str, ...] = ()
    requires_evidence: bool = False   # must be backed by archival sources
    illustrates: bool = False         # must be labelled "illustration/reconstruction"


REPRESENTATIONS: dict[str, Representation] = {
    "three_d_cutaway": Representation(
        name="three_d_cutaway",
        medium="three_d",
        capability="three_d_render",
        rationale="A cutaway in real 3D space shows internal geometry and spatial relationships that no flat diagram can hold.",
        limitations=("needs authored geometry and materials per subject", "expensive to iterate"),
        illustrates=True,
    ),
    "three_d_assembly": Representation(
        name="three_d_assembly",
        medium="three_d",
        capability="three_d_render",
        rationale="Exploded/assembled 3D parts make a mechanism's order and fit legible.",
        limitations=("needs part-level models", "animation of the assembly is a separate capability"),
        illustrates=True,
    ),
    "character_scene": Representation(
        name="character_scene",
        medium="three_d",
        capability="character_animation",
        rationale="A performed human decision is more persuasive than a diagram of it.",
        limitations=("requires a rigged character pipeline", "must be labelled as reconstruction"),
        illustrates=True,
    ),
    "animated_diagram": Representation(
        name="animated_diagram",
        medium="diagram",
        capability="scene_render_2d",
        rationale="Motion paths, flow and step order are clearest as a controlled 2D diagram.",
        limitations=("weak at depth and real-world scale",),
    ),
    "geo_map": Representation(
        name="geo_map",
        medium="map",
        capability="scene_render_2d",
        rationale="Geography is only understood when the viewer sees where it is relative to what they know.",
        limitations=("the repository ships one geo dataset (assets_global/geo/latam_10m.json); other regions need data",),
    ),
    "timeline": Representation(
        name="timeline",
        medium="timeline",
        capability="scene_render_2d",
        rationale="Sequence and simultaneity read instantly on a single axis.",
        limitations=("cannot carry cause; pair it with a causal diagram",),
    ),
    "comparison_chart": Representation(
        name="comparison_chart",
        medium="typography",
        capability="scene_render_2d",
        rationale="Magnitude only lands when the viewer can compare it to a known baseline.",
        limitations=("chart literacy varies; annotate the unit and baseline",),
    ),
    "typographic_statement": Representation(
        name="typographic_statement",
        medium="typography",
        capability="scene_render_2d",
        rationale="A single number or phrase, held, is the strongest punctuation between two explanations.",
        limitations=("carries no explanation on its own",),
    ),
    "archive_footage": Representation(
        name="archive_footage",
        medium="archive",
        capability="archive_acquisition",
        rationale="Real footage is the only honest way to show that something actually happened.",
        limitations=("licence and provenance must be cleared per clip",),
        requires_evidence=True,
    ),
    "portrait_photograph": Representation(
        name="portrait_photograph",
        medium="photo",
        capability="archive_acquisition",
        rationale="A face is evidence of a person; a redrawn face is a claim about them.",
        limitations=("portrait rights are often restricted",),
        requires_evidence=True,
    ),
    "generated_illustration": Representation(
        name="generated_illustration",
        medium="generated_image",
        capability="generative_image_provider",
        rationale="Useful when no real image exists and a labelled illustration communicates structure faster.",
        limitations=("must be labelled as generated", "cannot be used as evidence"),
        illustrates=True,
    ),
}

#: Preference order per concept kind; the first entry is the ideal.
KIND_PREFERENCE: dict[str, tuple[str, ...]] = {
    "process": ("three_d_cutaway", "animated_diagram", "typographic_statement"),
    "structure": ("three_d_cutaway", "generated_illustration", "animated_diagram", "typographic_statement"),
    "causal_chain": ("animated_diagram", "timeline", "typographic_statement"),
    "comparison": ("comparison_chart", "animated_diagram", "typographic_statement"),
    "magnitude": ("comparison_chart", "typographic_statement"),
    "geography": ("geo_map", "animated_diagram", "typographic_statement"),
    "chronology": ("timeline", "archive_footage", "typographic_statement"),
    "network": ("animated_diagram", "three_d_cutaway", "typographic_statement"),
    "actor": ("portrait_photograph", "archive_footage", "character_scene", "typographic_statement"),
    "abstract": ("animated_diagram", "comparison_chart", "typographic_statement"),
}


@dataclass
class RepresentationChoice:
    concept_id: str
    intended: str | None
    chosen: str | None
    medium: str
    capability: str
    rationale: str
    limitations: list[str] = field(default_factory=list)
    degraded: bool = False
    available: bool = False
    rejected: list[dict[str, Any]] = field(default_factory=list)
    blocked_reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _evidence_backed(concept: Concept, dossier: Dossier) -> bool:
    """True when this concept's claims are carried by an archive-kind source."""
    archive_ids = {source.id for source in dossier.sources if source.kind == "archive"}
    for claim_id in concept.claim_ids:
        claim: Claim | None = dossier.claim(claim_id)
        if claim and claim.visual_evidence and set(claim.source_ids) & archive_ids:
            return True
    return False


def choose_representation(
    concept: Concept,
    dossier: Dossier,
    book: CapabilityBook,
    *,
    minimum: str = "runnable",
) -> RepresentationChoice:
    """Pick the best honest representation for one concept."""
    preference = KIND_PREFERENCE.get(concept.kind, ("animated_diagram", "typographic_statement"))
    rejected: list[dict[str, Any]] = []
    evidence_backed = _evidence_backed(concept, dossier)

    viable: list[Representation] = []
    for name in preference:
        representation = REPRESENTATIONS[name]
        if representation.requires_evidence and not evidence_backed:
            rejected.append({
                "representation": name,
                "capability": representation.capability,
                "reason": "no archival source with visual evidence backs this concept; using it would fabricate evidence",
            })
            continue
        viable.append(representation)

    if not viable:
        return RepresentationChoice(
            concept_id=concept.id,
            intended=None,
            chosen=None,
            medium="",
            capability="",
            rationale="",
            rejected=rejected,
            blocked_reason="every candidate representation for this concept was rejected",
        )

    intended = viable[0]
    runnable: Representation | None = None
    statuses: list[str] = []
    for representation in viable:
        capability = book.capabilities.get(representation.capability)
        status = capability.status if capability else "unregistered"
        statuses.append(f"{representation.name}[{representation.capability}]={status}")
        if capability and RANK.get(status, 0) >= RANK[minimum]:
            runnable = representation
            break
        rejected.append({
            "representation": representation.name,
            "capability": representation.capability,
            "reason": f"capability {representation.capability} is {status} (needs {minimum})",
        })

    chosen = runnable or intended
    degraded = bool(runnable and runnable.name != intended.name)
    return RepresentationChoice(
        concept_id=concept.id,
        intended=intended.name,
        chosen=chosen.name,
        medium=chosen.medium,
        capability=chosen.capability,
        rationale=chosen.rationale,
        limitations=list(chosen.limitations),
        degraded=degraded,
        available=runnable is not None,
        rejected=rejected,
        blocked_reason=(
            ""
            if runnable
            else "no viable candidate is runnable here: " + ", ".join(statuses)
        ),
    )
