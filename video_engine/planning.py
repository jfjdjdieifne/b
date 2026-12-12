"""Map a director's production plan onto capabilities the engine really has.

The failure mode this module exists to prevent: an LLM writes a beautiful
storyboard ("Adam turns, his face shifts from curiosity to surprise; the brass
mechanism rotates") that no code can execute, and the plan is then reported as
"ready". Every medium, action and audio cue below must resolve to a registered
capability; anything that does not is a *blocker with a reason*, not a wish.

Usage::

    book = default_catalog(root); book.probe()
    result = assess(job, book)
    if result["status"] != "ready":
        for blocker in result["blockers"]:
            print(blocker["capability"], blocker["reason"])
"""
from __future__ import annotations

from typing import Any

from .capabilities import CapabilityBook
from .models import ProductionJob

#: Visual medium declared on a shot -> capability that must exist to render it.
MEDIUM_CAPABILITIES: dict[str, str] = {
    "three_d": "three_d_render",
    "3d": "three_d_render",
    "cg": "three_d_render",
    "render_3d": "three_d_render",
    "two_d": "scene_render_2d",
    "2d": "scene_render_2d",
    "2.5d": "scene_render_2d",
    "motion_graphics": "scene_render_2d",
    "typography": "scene_render_2d",
    "map": "scene_render_2d",
    "diagram": "scene_render_2d",
    "timeline": "scene_render_2d",
    "chart": "scene_render_2d",
    "archive": "archive_acquisition",
    "footage": "archive_acquisition",
    "photo": "archive_acquisition",
    "photograph": "archive_acquisition",
    "generated_image": "generative_image_provider",
    "generated_video": "generative_video_provider",
}

#: A camera move is its own capability: no camera-choreography module exists yet.
CAMERA_SUBJECTS = {"camera", "cam", "lens"}
CAMERA_VERBS = {
    "approach", "dolly", "dolly_in", "dolly_out", "track", "tracking", "pan", "tilt",
    "orbit", "crane", "zoom", "push", "pull", "follow", "rise", "lower", "handheld",
    "static", "hold",
}

#: Action verb -> capability required to perform it.
ACTION_CAPABILITIES: dict[str, str] = {
    "walk": "character_animation",
    "walks": "character_animation",
    "run": "character_animation",
    "turn": "character_animation",
    "turns": "character_animation",
    "reach": "character_animation",
    "reaches": "character_animation",
    "grab": "character_animation",
    "sit": "character_animation",
    "stand": "character_animation",
    "fight": "character_animation",
    "talk": "lip_sync",
    "speak": "lip_sync",
    "whisper": "lip_sync",
    "open": "mechanical_simulation",
    "close": "mechanical_simulation",
    "rotate": "mechanical_simulation",
    "rotates": "mechanical_simulation",
    "activate": "mechanical_simulation",
    "unlock": "mechanical_simulation",
    "react": "facial_performance",
    "smile": "facial_performance",
    "frown": "facial_performance",
    "blink": "facial_performance",
    "gasp": "facial_performance",
    "look": "facial_performance",
}

#: Audio cue kind -> capability.
AUDIO_CAPABILITIES: dict[str, str] = {
    "narration": "speech_generation",
    "vo": "speech_generation",
    "dialogue": "lip_sync",
    "music": "music_generation",
    "score": "music_generation",
    "sfx": "sound_design",
    "foley": "sound_design",
    "ambience": "sound_design",
    "ambient": "sound_design",
}

#: Capabilities needed to deliver *any* film at all.
DELIVERY_CAPABILITIES = ("media_encode", "media_inspect")


def _norm(value: Any) -> str:
    return str(value or "").strip().lower().replace("-", "_").replace(" ", "_")


def requirements_for_job(job: ProductionJob) -> dict[str, dict[str, Any]]:
    """Collect the capability requirements implied by a plan.

    Returns ``{capability: {"shots": [...], "reasons": [...]}}``. Unknown
    media/verbs/cues become ``unmapped_*`` pseudo-capabilities so they surface
    as blockers instead of being silently dropped.
    """
    requirements: dict[str, dict[str, Any]] = {}

    def note(capability: str, shot_id: str, reason: str) -> None:
        entry = requirements.setdefault(capability, {"shots": [], "reasons": []})
        if shot_id not in entry["shots"]:
            entry["shots"].append(shot_id)
        if reason not in entry["reasons"]:
            entry["reasons"].append(reason)

    for shot in job.shots:
        medium = _norm(shot.medium)
        medium_capability = MEDIUM_CAPABILITIES.get(medium)
        if medium_capability:
            note(medium_capability, shot.id, f"medium={shot.medium}")
        else:
            note(
                f"unmapped_medium:{medium or 'empty'}",
                shot.id,
                f"shot medium {shot.medium!r} has no capability mapping",
            )
        camera_movement = _norm(getattr(shot.camera_start, "movement", "static"))
        if camera_movement not in ("", "static") or shot.camera_start != shot.camera_end:
            note("camera_choreography", shot.id, f"camera movement={camera_movement or 'move'}")
        for action in shot.actions:
            verb = _norm(action.verb)
            if _norm(action.subject) in CAMERA_SUBJECTS:
                note("camera_choreography", shot.id, f"camera action={action.verb}")
                continue
            verb_capability = ACTION_CAPABILITIES.get(verb)
            if verb_capability:
                note(verb_capability, shot.id, f"action={action.verb} ({action.subject})")
            else:
                note(
                    f"unmapped_action:{verb or 'empty'}",
                    shot.id,
                    f"action verb {action.verb!r} has no capability mapping",
                )
            if action.mechanism:
                note("mechanical_simulation", shot.id, f"mechanism={action.mechanism}")
        for cue in shot.audio_cues:
            kind = _norm(cue.get("kind") or cue.get("type") or cue.get("role") or "")
            cue_capability = AUDIO_CAPABILITIES.get(kind)
            if cue_capability:
                note(cue_capability, shot.id, f"audio={kind}")
            elif kind:
                note(
                    f"unmapped_audio:{kind}",
                    shot.id,
                    f"audio cue {kind!r} has no capability mapping",
                )
    return requirements


def assess(
    job: ProductionJob,
    book: CapabilityBook,
    *,
    minimum: str = "runnable",
    include_delivery: bool = True,
) -> dict[str, Any]:
    """Decide whether this plan can actually be produced right now."""
    requirements = requirements_for_job(job)
    required = set(requirements)
    if include_delivery:
        for name in DELIVERY_CAPABILITIES:
            required.add(name)
            requirements.setdefault(name, {"shots": [], "reasons": ["delivery pipeline"]})

    blockers: list[dict[str, Any]] = []
    for name in sorted(required):
        if name.startswith("unmapped_"):
            blockers.append(
                {
                    "capability": name,
                    "status": "unmapped",
                    "minimum": minimum,
                    "reason": requirements[name]["reasons"][0],
                    "shots": requirements[name]["shots"],
                }
            )
    registered = {name for name in required if not name.startswith("unmapped_")}
    for problem in book.blockers(registered, minimum=minimum):
        problem["shots"] = requirements.get(problem["capability"], {}).get("shots", [])
        problem["reasons"] = requirements.get(problem["capability"], {}).get("reasons", [])
        blockers.append(problem)

    return {
        "job_id": job.job_id,
        "title": job.title,
        "shots": len(job.shots),
        "minimum": minimum,
        "status": "blocked" if blockers else "ready",
        "requirements": requirements,
        "blockers": blockers,
        "review_limit": (
            "plan-to-capability coverage only. 'ready' means the engine has the "
            "capabilities, not that the film will be good, or that anything has "
            "been rendered or viewed."
        ),
    }


def explain(result: dict[str, Any]) -> str:
    """Human-readable summary of :func:`assess` output."""
    lines = [
        f"plan {result['job_id']} ({result['shots']} shots): {result['status'].upper()}",
    ]
    if result["blockers"]:
        lines.append("blockers:")
        for blocker in result["blockers"]:
            shots = ", ".join(blocker.get("shots") or []) or "-"
            lines.append(f"  - {blocker['capability']}: {blocker['reason']} [shots: {shots}]")
    else:
        lines.append("all planned media, actions and audio cues map to capabilities at "
                     f"'{result['minimum']}' or above")
    lines.append(result["review_limit"])
    return "\n".join(lines)
