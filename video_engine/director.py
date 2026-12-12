"""Semantic director boundary. The LLM plans; deterministic code validates and executes."""
from typing import Protocol, Any
from .capabilities import CapabilityBook
from .models import ProductionJob
from .continuity import require_valid

class Director(Protocol):
    def create_job(self, brief: dict[str, Any], tools: dict[str, Any]) -> ProductionJob: ...

class PlanningError(RuntimeError): pass

class DirectorGateway:
    """Accepts structured plans from Arena; never pretends to be a language model."""
    REQUIRED_BEAT_FIELDS={"id","narrative","viewer_takeaway","visual_reasoning"}
    def normalize_plan(self, raw: dict[str, Any], *, strict_fields: bool = False) -> ProductionJob:
        if not isinstance(raw,dict): raise PlanningError("director output must be a JSON object")
        if not raw.get("job_id") or not raw.get("shots"): raise PlanningError("plan requires job_id and at least one shot")
        try:
            job=ProductionJob.from_dict(raw, strict=strict_fields)
        except ValueError as exc:
            raise PlanningError(str(exc)) from exc
        require_valid(job)
        return job

    def normalize_and_assess(self, raw: dict[str, Any], book: CapabilityBook,
                             *, minimum: str = "runnable", strict_fields: bool = False) -> dict[str, Any]:
        """Normalize a plan and immediately test it against real capabilities.

        Returns the job plus the coverage assessment so a caller can report
        blockers instead of queueing work the engine cannot do.
        """
        from .planning import assess
        job=self.normalize_plan(raw, strict_fields=strict_fields)
        return {"job": job, "assessment": assess(job, book, minimum=minimum)}

    @staticmethod
    def directing_instructions() -> str:
        return """For every sentence/claim, infer viewer takeaway and choose the visual medium that best explains it. """ \
        """Do not map every sentence to one shot. Group ideas into dramatic beats. Build a causal visual argument: """ \
        """evidence appears, camera reveals relationships, actions demonstrate consequences. Choose among verified """ \
        """archive, live footage, photographs, maps, typography, diagrams, 2D/2.5D, true 3D and character performance. """ \
        """Each shot must define spatial state, action, camera start/end, audio cues, evidence IDs and continuity in/out. """ \
        """Transitions must state motivation and a precise handoff contract (subject, screen direction, motion, focus, """ \
        """location or shape). Avoid arbitrary motion and gratuitous cuts; use cuts when motivated. Never fabricate archive, """ \
        """quotes, sources or physical capabilities. Mark illustrative reconstruction clearly."""
