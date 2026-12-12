"""Research dossier: what the engine is allowed to claim *before* it visualises.

A cinematic explainer fails for two different reasons, and they need different
gates:

1. **Epistemic** — the film states something that is not established, or
   presents a reconstruction as archive. That is caught here: every claim needs
   a source, disputed claims need explicit framing, reconstructions are labelled
   and can never be cited as evidence.
2. **Productional** — the film promises a visual language the engine cannot
   render. That is caught by ``video_engine.planning`` after compiling a plan.

This module owns (1). It is deliberately data-only: it does not research
anything and it does not invent sources. A research layer (LLM + web provider,
or a human) fills the dossier; this code decides whether the dossier is fit to
build a film from.
"""
from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from typing import Any, Iterable

#: How a claim may be presented in the film.
CLAIM_STATUSES = ("established", "disputed", "uncertain", "reconstructed", "editorial")
#: Statuses that must never be narrated as plain fact.
NON_FACTUAL = ("disputed", "uncertain", "reconstructed", "editorial")

CONCEPT_KINDS = (
    "process",       # something works step by step (how a reactor cools itself)
    "structure",     # anatomy of a thing (layers of the atmosphere, a cell)
    "causal_chain",  # A caused B caused C (the July Crisis)
    "comparison",    # scale/contrast between things (GDP, casualties, speed)
    "magnitude",     # a single number that must be felt
    "geography",     # where it happened
    "chronology",    # when it happened, in order
    "network",       # many nodes and links (the internet, trade, alliances)
    "actor",         # a person or organisation and their decisions
    "abstract",      # a quantity or relation with no physical form (inflation)
)


class DossierError(ValueError):
    """Raised when a dossier cannot be parsed at all."""


@dataclass
class Source:
    id: str
    title: str
    publisher: str
    url: str
    accessed_at: str
    published_at: str = ""
    rights: str = "unknown"
    kind: str = "reference"  # reference | archive | dataset | interview
    excerpt: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Claim:
    """A single statement the film may make."""

    id: str
    text: str
    status: str = "established"
    source_ids: list[str] = field(default_factory=list)
    confidence: str = "medium"  # high | medium | low | unverified
    framing: str = ""           # required when status is not 'established'
    reconstruction_note: str = ""  # required when status == 'reconstructed'
    visual_evidence: bool = False  # True only if a source contains usable imagery

    def must_label(self) -> bool:
        return self.status in NON_FACTUAL


@dataclass
class Concept:
    """Something the viewer must understand; the unit of explanation."""

    id: str
    name: str
    summary: str
    kind: str = "process"
    difficulty: int = 2          # 1 (trivial) .. 5 (needs scaffolding)
    prerequisite_ids: list[str] = field(default_factory=list)
    claim_ids: list[str] = field(default_factory=list)
    takeaway: str = ""
    must_not_simplify_beyond: str = ""
    duration_override: float = 0.0

    def seconds_needed(self) -> float:
        """Rough screen time: harder ideas need more room to land.

        ``duration_override`` lets an authored short-form cut allocate measured
        screen time per idea instead of the difficulty heuristic; it is opt-in
        so the default runtime model for long-form films is unchanged.
        """
        if self.duration_override > 0:
            return float(self.duration_override)
        return 6.0 + 4.0 * max(1, min(5, int(self.difficulty)))


@dataclass
class CausalEdge:
    cause_id: str
    effect_id: str
    mechanism: str = ""
    claim_ids: list[str] = field(default_factory=list)


@dataclass
class Dossier:
    subject: str
    concepts: list[Concept] = field(default_factory=list)
    claims: list[Claim] = field(default_factory=list)
    sources: list[Source] = field(default_factory=list)
    edges: list[CausalEdge] = field(default_factory=list)
    language: str = "en"
    audience: str = "general"
    target_seconds: float = 600.0
    metadata: dict[str, Any] = field(default_factory=dict)

    # ------------------------------------------------------------------ io
    @classmethod
    def from_dict(cls, raw: dict[str, Any], *, strict: bool = False) -> "Dossier":
        if not isinstance(raw, dict):
            raise DossierError("dossier must be a JSON object")
        if not raw.get("subject"):
            raise DossierError("dossier requires 'subject'")

        def build(model, payload, context):
            known = {f.name for f in model.__dataclass_fields__.values()}
            extra = sorted(set(payload) - known)
            if extra:
                if strict:
                    raise DossierError(f"{context}: unknown field(s) {extra}")
                raw.setdefault("metadata", {}).setdefault("unrecognised_fields", {})[context] = extra
            try:
                return model(**{k: v for k, v in payload.items() if k in known})
            except TypeError as error:
                raise DossierError(f"{context}: {error}") from error

        return cls(
            subject=raw["subject"],
            concepts=[build(Concept, item, f"concept:{item.get('id', '?')}") for item in raw.get("concepts", [])],
            claims=[build(Claim, item, f"claim:{item.get('id', '?')}") for item in raw.get("claims", [])],
            sources=[build(Source, item, f"source:{item.get('id', '?')}") for item in raw.get("sources", [])],
            edges=[build(CausalEdge, item, f"edge:{item.get('cause_id', '?')}") for item in raw.get("edges", [])],
            language=raw.get("language", "en"),
            audience=raw.get("audience", "general"),
            target_seconds=float(raw.get("target_seconds", 600.0)),
            metadata=raw.get("metadata", {}) or {},
        )

    @classmethod
    def load(cls, path: str, *, strict: bool = False) -> "Dossier":
        with open(path, encoding="utf-8") as handle:
            return cls.from_dict(json.load(handle), strict=strict)

    def save(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(self.to_dict(), handle, ensure_ascii=False, indent=2)

    def to_dict(self) -> dict[str, Any]:
        return {
            "subject": self.subject,
            "language": self.language,
            "audience": self.audience,
            "target_seconds": self.target_seconds,
            "concepts": [asdict(item) for item in self.concepts],
            "claims": [asdict(item) for item in self.claims],
            "sources": [asdict(item) for item in self.sources],
            "edges": [asdict(item) for item in self.edges],
            "metadata": self.metadata,
        }

    # ------------------------------------------------------------- lookups
    def concept(self, concept_id: str) -> Concept | None:
        return next((item for item in self.concepts if item.id == concept_id), None)

    def claim(self, claim_id: str) -> Claim | None:
        return next((item for item in self.claims if item.id == claim_id), None)


# ---------------------------------------------------------------------------
# validation
# ---------------------------------------------------------------------------

@dataclass
class ValidationReport:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def to_dict(self) -> dict[str, Any]:
        return {"status": "pass" if self.ok else "fail", "errors": self.errors, "warnings": self.warnings}


def _duplicates(values: Iterable[str]) -> list[str]:
    counts: dict[str, int] = defaultdict(int)
    for value in values:
        counts[value] += 1
    return sorted(value for value, count in counts.items() if count > 1)


def validate_dossier(dossier: Dossier) -> ValidationReport:
    """Check the dossier is research-complete and epistemically honest.

    Errors block production. Warnings do not, but they are reported to the
    reviewer because they are the kind of thing that becomes a factual error.
    """
    report = ValidationReport()

    if not dossier.concepts:
        report.errors.append("dossier has no concepts: nothing to explain")
    if dossier.target_seconds <= 0:
        report.errors.append("target_seconds must be positive")

    for label, ids in (
        ("concept", [item.id for item in dossier.concepts]),
        ("claim", [item.id for item in dossier.claims]),
        ("source", [item.id for item in dossier.sources]),
    ):
        for duplicate in _duplicates(ids):
            report.errors.append(f"duplicate {label} id: {duplicate}")

    concept_ids = {item.id for item in dossier.concepts}
    claim_ids = {item.id for item in dossier.claims}
    source_by_id = {item.id: item for item in dossier.sources}

    # --- sources
    for source in dossier.sources:
        if not source.url or not source.url.startswith(("http://", "https://")):
            report.errors.append(f"source {source.id}: needs an http(s) url")
        if not source.publisher:
            report.errors.append(f"source {source.id}: needs a publisher")
        if not source.accessed_at:
            report.errors.append(f"source {source.id}: needs accessed_at (retrieval date)")
        if any(token in source.url for token in ("example.org", "example.com", "localhost", "127.0.0.1")):
            report.warnings.append(
                f"source {source.id}: placeholder domain - this dossier is a schema demonstration, not research"
            )
        if source.rights in ("", "unknown", "unverified"):
            report.warnings.append(
                f"source {source.id}: rights are '{source.rights or 'empty'}' - do not use its imagery until cleared"
            )

    # --- claims
    for claim in dossier.claims:
        if claim.status not in CLAIM_STATUSES:
            report.errors.append(f"claim {claim.id}: unknown status {claim.status!r}")
        if not claim.text.strip():
            report.errors.append(f"claim {claim.id}: empty text")
        if not claim.source_ids and claim.status != "editorial":
            report.errors.append(f"claim {claim.id}: no sources (only 'editorial' may be unsourced)")
        for source_id in claim.source_ids:
            if source_id not in source_by_id:
                report.errors.append(f"claim {claim.id}: unknown source {source_id}")
        if claim.must_label() and not claim.framing.strip() and claim.status != "reconstructed":
            report.errors.append(
                f"claim {claim.id}: status '{claim.status}' requires framing text so the film cannot state it as fact"
            )
        if claim.status == "reconstructed" and not claim.reconstruction_note.strip():
            report.errors.append(f"claim {claim.id}: reconstruction requires reconstruction_note")
        if claim.status == "reconstructed" and claim.visual_evidence:
            report.errors.append(
                f"claim {claim.id}: a reconstruction cannot claim archival visual evidence"
            )
        if claim.confidence == "unverified" and claim.status == "established":
            report.warnings.append(f"claim {claim.id}: marked established but confidence is unverified")
        if claim.visual_evidence:
            usable = [source_by_id[s] for s in claim.source_ids if s in source_by_id]
            if not any(source.kind == "archive" for source in usable):
                report.warnings.append(
                    f"claim {claim.id}: visual_evidence set but no archive source backs it"
                )

    # --- concepts
    for concept in dossier.concepts:
        if concept.kind not in CONCEPT_KINDS:
            report.errors.append(f"concept {concept.id}: unknown kind {concept.kind!r}")
        if not 1 <= int(concept.difficulty) <= 5:
            report.errors.append(f"concept {concept.id}: difficulty must be 1..5")
        if not concept.takeaway.strip():
            report.warnings.append(f"concept {concept.id}: no viewer takeaway")
        for prereq in concept.prerequisite_ids:
            if prereq not in concept_ids:
                report.errors.append(f"concept {concept.id}: unknown prerequisite {prereq}")
        for claim_id in concept.claim_ids:
            if claim_id not in claim_ids:
                report.errors.append(f"concept {concept.id}: unknown claim {claim_id}")
        if not concept.claim_ids:
            report.warnings.append(f"concept {concept.id}: no claims - the explanation is ungrounded")

    # --- edges
    for edge in dossier.edges:
        if edge.cause_id not in concept_ids:
            report.errors.append(f"edge: unknown cause {edge.cause_id}")
        if edge.effect_id not in concept_ids:
            report.errors.append(f"edge: unknown effect {edge.effect_id}")
        for claim_id in edge.claim_ids:
            if claim_id not in claim_ids:
                report.errors.append(f"edge {edge.cause_id}->{edge.effect_id}: unknown claim {claim_id}")

    # --- ordering
    order, cycle = topological_order(dossier)
    if cycle:
        report.errors.append(f"prerequisite cycle: {' -> '.join(cycle)}")
    else:
        position = {concept_id: index for index, concept_id in enumerate(order)}
        for edge in dossier.edges:
            if edge.cause_id in position and edge.effect_id in position:
                if position[edge.cause_id] > position[edge.effect_id]:
                    report.warnings.append(
                        f"causal edge {edge.cause_id}->{edge.effect_id} appears after its effect; "
                        "add the cause as a prerequisite or expect an incoherent argument"
                    )

    # --- runtime budget
    needed = sum(concept.seconds_needed() for concept in dossier.concepts)
    if dossier.target_seconds and needed > dossier.target_seconds * 1.35:
        report.errors.append(
            f"{len(dossier.concepts)} concepts need ~{needed:.0f}s but the target is "
            f"{dossier.target_seconds:.0f}s: cut concepts or extend the runtime"
        )
    elif dossier.target_seconds and needed < dossier.target_seconds * 0.35:
        report.warnings.append(
            f"concepts need ~{needed:.0f}s of {dossier.target_seconds:.0f}s target: expect air, "
            "or the runtime target is wrong"
        )

    return report


def topological_order(dossier: Dossier) -> tuple[list[str], list[str] | None]:
    """Viewer reading order: what must be understood first, hardest last.

    Deterministic: ties break on (difficulty, id) so the same dossier always
    compiles to the same plan.
    """
    by_id = {concept.id: concept for concept in dossier.concepts}
    indegree = {concept_id: 0 for concept_id in by_id}
    dependents: dict[str, list[str]] = defaultdict(list)
    for concept in dossier.concepts:
        for prereq in concept.prerequisite_ids:
            if prereq in by_id:
                indegree[concept.id] += 1
                dependents[prereq].append(concept.id)

    ready = sorted((cid for cid, degree in indegree.items() if degree == 0),
                   key=lambda cid: (by_id[cid].difficulty, cid))
    order: list[str] = []
    while ready:
        current = ready.pop(0)
        order.append(current)
        for child in dependents[current]:
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
        ready.sort(key=lambda cid: (by_id[cid].difficulty, cid))

    if len(order) != len(by_id):
        remaining = [cid for cid in by_id if cid not in order]
        cycle = _find_cycle(by_id, remaining)
        return order, cycle
    return order, None


def _find_cycle(by_id: dict[str, Concept], candidates: list[str]) -> list[str]:
    """Return one concrete cycle for the error message."""
    for start in sorted(candidates):
        path: list[str] = []
        seen: set[str] = set()
        node = start
        while node is not None and node in by_id:
            if node in seen:
                return path[path.index(node):] + [node]
            seen.add(node)
            path.append(node)
            prereqs = [p for p in by_id[node].prerequisite_ids if p in by_id]
            node = prereqs[0] if prereqs else None
    return candidates
