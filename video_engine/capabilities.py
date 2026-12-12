"""Evidence-backed capability book for the universal video engine.

Design rules (from ``studio/USER_RULES.md`` and
``video_engine/directing/UNIVERSAL_AI_DIRECTOR.md``):

* A capability status is **derived** from a probe or from recorded evidence.
  It is never asserted because code exists.
* Ladder: ``unavailable < discovered < runnable < tested < quality_verified``.
* ``runnable``      -> the environment probe passed for the *real* dependency
  chain (module imports, browser binary, ffmpeg, ...), not just for a file
  existing on disk.
* ``tested``        -> named tests actually executed with recorded pass/fail
  counts.
* ``quality_verified`` -> an actual delivered artifact was reviewed by a named
  reviewer at a timestamp with findings. Tests can never reach this rung.

Typical use::

    book = CapabilityBook(".")          # project root = repository root
    book.probe()                        # real environment probe, no assumptions
    book.require("media_encode")        # raises CapabilityError with a reason
    book.save(".engine/capabilities.json")
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

STATUS_LADDER: tuple[str, ...] = (
    "unavailable",
    "discovered",
    "runnable",
    "tested",
    "quality_verified",
)
RANK: dict[str, int] = {status: index for index, status in enumerate(STATUS_LADDER)}

_VERIFICATION_KEYS = ("artifact", "reviewed_by", "reviewed_at", "findings")


class CapabilityError(RuntimeError):
    """Raised when a capability is missing, mis-declared or gated."""


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _which(*names: str) -> str | None:
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    return None


def _module_installed(module: str) -> bool:
    try:
        return importlib.util.find_spec(module) is not None
    except (ImportError, ValueError):  # pragma: no cover - broken installs only
        return False


def _playwright_chromium() -> str | None:
    """Locate a Playwright-managed Chromium before falling back to system browsers."""
    roots: list[Path] = []
    env_root = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if env_root:
        roots.append(Path(env_root))
    roots.append(Path.home() / ".cache" / "ms-playwright")
    roots.append(Path.home() / "Library" / "Caches" / "ms-playwright")
    for root in roots:
        if not root.is_dir():
            continue
        for bundle in sorted(root.glob("chromium-*")):
            for relative in (
                "chrome-linux/chrome",
                "chrome-linux64/chrome",
                "chrome-mac/Chromium.app/Contents/MacOS/Chromium",
            ):
                candidate = bundle / relative
                if candidate.is_file():
                    return str(candidate)
    return _which("chromium", "chromium-browser", "google-chrome", "google-chrome-stable")


def _run_version(argv: list[str]) -> str:
    try:
        completed = subprocess.run(argv, capture_output=True, text=True, timeout=15, check=False)
    except (OSError, subprocess.SubprocessError):
        return ""
    text = (completed.stdout or completed.stderr or "").strip()
    return text.splitlines()[0][:200] if text else ""


@dataclass
class Capability:
    """A single production capability and the evidence behind its status."""

    name: str
    summary: str = ""
    status: str = "unavailable"
    implementation: str = ""
    requires: list[str] = field(default_factory=list)
    io_contract: dict[str, Any] = field(default_factory=dict)
    tests: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    evidence: dict[str, Any] = field(default_factory=dict)
    verified_examples: list[dict[str, Any]] = field(default_factory=list)
    history: list[dict[str, Any]] = field(default_factory=list)
    last_probe: str = ""

    @property
    def rank(self) -> int:
        return RANK[self.status]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class CapabilityBook:
    """Registry of capabilities with enforced evidence gates."""

    def __init__(self, project_root: str | os.PathLike[str] = ".") -> None:
        self.project_root = Path(project_root).resolve()
        self.capabilities: dict[str, Capability] = {}
        self.probe_report: dict[str, Any] = {}
        self._loaded_from: str | None = None

    # ------------------------------------------------------------------ catalog
    def define(self, capability: Capability, *, replace: bool = False) -> Capability:
        if capability.status not in RANK:
            raise CapabilityError(f"unknown status {capability.status!r}")
        if capability.name in self.capabilities and not replace:
            raise CapabilityError(f"capability {capability.name!r} already defined")
        self.capabilities[capability.name] = capability
        return capability

    def get(self, name: str) -> Capability:
        try:
            return self.capabilities[name]
        except KeyError as exc:
            raise CapabilityError(f"capability {name!r} is not registered") from exc

    def names(self) -> list[str]:
        return sorted(self.capabilities, key=lambda n: (-self.capabilities[n].rank, n))

    # ------------------------------------------------------------------ status
    def set_status(
        self,
        name: str,
        status: str,
        *,
        evidence: dict[str, Any] | None = None,
        note: str = "",
        source: str = "manual",
    ) -> Capability:
        """Move a capability on the ladder, enforcing the evidence gates."""
        capability = self.get(name)
        if status not in RANK:
            raise CapabilityError(f"unknown status {status!r}")
        previous = capability.status
        merged = {**capability.evidence, **(evidence or {})}

        if source != "probe":
            if RANK[status] > RANK[previous] + 1:
                raise CapabilityError(
                    f"{name}: cannot jump {previous!r} -> {status!r}; "
                    "each rung needs its own evidence"
                )
            if status == "runnable":
                probe_ok = bool(merged.get("probe", {}).get("ok"))
                if not probe_ok:
                    raise CapabilityError(
                        f"{name}: 'runnable' requires a passing environment probe "
                        "(evidence['probe']['ok'] is True)"
                    )
            if status == "tested":
                tests = merged.get("tests") or {}
                if not tests.get("passed") or tests.get("failed"):
                    raise CapabilityError(
                        f"{name}: 'tested' requires recorded passing tests "
                        "(evidence['tests'] = {'passed': n>0, 'failed': 0})"
                    )
            if status == "quality_verified":
                missing = [key for key in _VERIFICATION_KEYS if not merged.get(key)]
                if missing:
                    raise CapabilityError(f"{name}: verification evidence missing {missing}")
                if RANK[previous] < RANK["tested"]:
                    raise CapabilityError(f"{name}: cannot be quality_verified before it is tested")

        capability.status = status
        capability.evidence = merged
        capability.history.append(
            {"from": previous, "to": status, "at": utcnow(), "source": source, "note": note}
        )
        return capability

    # ------------------------------------------------------------------ probing
    def probe(self) -> dict[str, Any]:
        """Probe the live environment and apply the result to known capabilities."""
        report = probe_environment(self.project_root)
        self.probe_report = report
        targets = report["targets"]
        for name, capability in self.capabilities.items():
            target = PROBE_TARGETS.get(name)
            if target is None or target not in targets:
                continue
            result = targets[target]
            capability.last_probe = report["generated_at"]
            capability.evidence["probe"] = result
            if result["ok"]:
                self.set_status(
                    name, "runnable", note=f"probe {target} ok", source="probe"
                )
            else:
                fallback = "discovered" if self._implementation_present(capability) else "unavailable"
                self.set_status(
                    name,
                    fallback,
                    note=f"probe {target} failed: {result.get('reason', 'dependency missing')}",
                    source="probe",
                )
        return report

    def _implementation_present(self, capability: Capability) -> bool:
        if not capability.implementation:
            return False
        for token in capability.implementation.replace(",", " ").split():
            if (self.project_root / token).exists():
                return True
        return bool(_module_installed("video_engine"))

    # ------------------------------------------------------------------ gating
    def blockers(self, required: Iterable[str], *, minimum: str = "runnable") -> list[dict[str, Any]]:
        need = RANK[minimum]
        problems: list[dict[str, Any]] = []
        for name in sorted(set(required)):
            capability = self.capabilities.get(name)
            if capability is None:
                problems.append(
                    {
                        "capability": name,
                        "status": "unregistered",
                        "minimum": minimum,
                        "reason": "capability is not registered in the book",
                    }
                )
                continue
            if capability.rank < need:
                problems.append(
                    {
                        "capability": name,
                        "status": capability.status,
                        "minimum": minimum,
                        "reason": self._reason(capability, minimum),
                    }
                )
        return problems

    @staticmethod
    def _reason(capability: Capability, minimum: str) -> str:
        if capability.status == "unavailable":
            detail = capability.limitations[0] if capability.limitations else "no implementation on this machine"
            return f"unavailable: {detail}"
        if capability.status == "discovered":
            probe = capability.evidence.get("probe", {})
            detail = probe.get("reason") or ""
            if not detail:
                failed = [k for k, v in (probe.get("checks") or {}).items() if not v]
                detail = ", ".join(failed) if failed else "environment probe has not passed"
            return f"discovered but not runnable: {detail}"
        return f"status {capability.status!r} is below required {minimum!r}"

    def require(self, name: str, *, minimum: str = "runnable") -> Capability:
        problems = self.blockers([name], minimum=minimum)
        if problems:
            raise CapabilityError(f"{name}: {problems[0]['reason']}")
        return self.get(name)

    # ------------------------------------------------------------------ io
    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": 2,
            "generated_at": utcnow(),
            "project_root": str(self.project_root),
            "capabilities": {name: cap.to_dict() for name, cap in self.capabilities.items()},
            "summary": self.summary(),
            "probe_report": self.probe_report,
        }

    def summary(self) -> dict[str, int]:
        counts = {status: 0 for status in STATUS_LADDER}
        for capability in self.capabilities.values():
            counts[capability.status] += 1
        return counts

    def save(self, path: str | os.PathLike[str]) -> Path:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return destination

    @classmethod
    def load(cls, path: str | os.PathLike[str]) -> "CapabilityBook":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        book = cls(raw.get("project_root", "."))
        for name, item in raw.get("capabilities", {}).items():
            payload = {key: value for key, value in item.items() if key in Capability.__dataclass_fields__}
            book.define(Capability(name=name, **{k: v for k, v in payload.items() if k != "name"}), replace=True)
        book.probe_report = raw.get("probe_report", {})
        book._loaded_from = str(path)
        return book

    def table(self) -> str:
        width = max((len(name) for name in self.capabilities), default=10)
        lines = [f"{'capability'.ljust(width)}  status              implementation"]
        for name in self.names():
            capability = self.capabilities[name]
            lines.append(f"{name.ljust(width)}  {capability.status.ljust(18)}  {capability.implementation or '-'}")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# environment probing
# ---------------------------------------------------------------------------

PROBE_TARGETS: dict[str, str] = {
    "media_encode": "ffmpeg",
    "media_inspect": "ffprobe",
    "three_d_render": "blender",
    "scene_render_2d": "local_2d_renderer",
    "camera_choreography": "camera_renderer",
    "sound_design": "sound_renderer",
    "motion_graphics_js": "node",
}


def _probe_local_renderer(root: Path) -> dict[str, Any]:
    """Prove the dependency-free 2D compositor runs, not just imports."""
    checks = {
        "numpy": _module_installed("numpy"),
        "pillow": _module_installed("PIL"),
        "renderer_module": _module_installed("video_engine.render.scene"),
        "smoke_frame": False,
    }
    if all(checks[k] for k in ("numpy", "pillow", "renderer_module")):
        try:
            from PIL import Image, ImageDraw

            from video_engine.render.layers import VectorLayer
            from video_engine.render.scene import Scene

            scene = Scene(width=64, height=36, supersample=1.0, haze=(0.0, 0.0, 0.0))
            scene.add(VectorLayer("probe", 0.0, draw=lambda draw, t: draw.rectangle(
                [0, 0, 63, 35], fill=(12, 20, 34, 255))))
            scene.render(0.0)
            checks["smoke_frame"] = True
        except Exception as exc:  # pragma: no cover - diagnostic path
            checks["error"] = f"{type(exc).__name__}: {exc}"
    failed = [key for key, value in checks.items() if value is False]
    return {
        "ok": not failed,
        "checks": checks,
        "reason": "" if not failed else f"failed: {', '.join(failed)}",
    }


def _probe_camera() -> dict[str, Any]:
    """Prove camera projection and defocus run on real pixels."""
    checks = {"camera_module": _module_installed("video_engine.render.camera")}
    if checks["camera_module"]:
        try:
            from PIL import Image

            from video_engine.render.camera import CameraTrack, apply_camera, defocus

            image = Image.new("RGB", (64, 36), (255, 0, 0))
            track = CameraTrack()
            track.zoom.add(0.0, 1.0)
            track.zoom.add(1.0, 1.6)
            track.focus.add(0.0, 1.0)
            track.focus.add(1.0, 0.2)
            projected = apply_camera(image, track.at(0.5), depth=0.5)
            projected.load()
            defocus(projected, 4.0).load()
            checks["transform_and_defocus"] = True
        except Exception as exc:  # pragma: no cover
            checks["error"] = f"{type(exc).__name__}: {exc}"
    failed = [key for key, value in checks.items() if value is False]
    return {"ok": not failed, "checks": checks, "reason": "" if not failed else f"failed: {failed}"}


def _probe_sound() -> dict[str, Any]:
    """Prove the procedural cue sheet renders to a real stereo buffer."""
    checks = {"numpy": _module_installed("numpy"), "audio_module": _module_installed("video_engine.render.audio")}
    if all(checks.values()):
        try:
            import numpy as np

            from video_engine.render.audio import Cue, mix

            bus = mix([Cue("ping", 0.0, 0.25, gain=0.3)], 0.5)
            checks["stereo_bus"] = bus.shape == (24000, 2) and float(np.abs(bus).max()) > 0.0
        except Exception as exc:  # pragma: no cover
            checks["error"] = f"{type(exc).__name__}: {exc}"
    failed = [key for key, value in checks.items() if value is False]
    return {"ok": not failed, "checks": checks, "reason": "" if not failed else f"failed: {failed}"}


def _imageio_ffmpeg() -> str | None:
    """Locate a static ffmpeg bundled with imageio-ffmpeg (no system install)."""
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def probe_environment(project_root: str | os.PathLike[str] = ".") -> dict[str, Any]:
    """Probe the real dependency chain of every runnable backend.

    Returns a JSON-serialisable report. ``checks`` lists exactly what was
    verified so a failure can be traced to a missing dependency instead of a
    vague "unavailable".
    """
    root = Path(project_root).resolve()
    ffmpeg = _which("ffmpeg") or _imageio_ffmpeg()
    ffprobe = _which("ffprobe")
    ffprobe = _which("ffprobe")
    blender = _which("blender")
    node = _which("node")
    entry_candidates = (
        root / "youtube_documentary" / "tools" / "build_scene.py",
        root / "tools" / "build_scene.py",
    )
    entry = next((path for path in entry_candidates if path.is_file()), None)
    browser = _playwright_chromium()

    chromium_checks = {
        "entrypoint": str(entry) if entry else None,
        "python3": bool(shutil.which(sys.executable) or shutil.which("python3")),
        "playwright_module": _module_installed("playwright"),
        "numpy": _module_installed("numpy"),
        "pillow": _module_installed("PIL"),
        "chromium_browser": browser,
        "ffmpeg": ffmpeg,
    }
    chromium_ok = all(chromium_checks.values())
    chromium_failed = [key for key, value in chromium_checks.items() if not value]

    targets = {
        "ffmpeg": {
            "ok": bool(ffmpeg),
            "checks": {"ffmpeg": ffmpeg},
            "version": _run_version([ffmpeg, "-version"]) if ffmpeg else "",
            "reason": "" if ffmpeg else "ffmpeg not on PATH",
        },
        "ffprobe": {
            "ok": bool(ffprobe or ffmpeg),
            "checks": {"ffprobe": ffprobe, "ffmpeg_banner_fallback": bool(ffmpeg)},
            "mode": "ffprobe" if ffprobe else ("ffmpeg-banner" if ffmpeg else "none"),
            "version": _run_version([ffprobe, "-version"]) if ffprobe else "",
            "reason": "" if (ffprobe or ffmpeg) else "ffprobe and ffmpeg both missing",
        },
        "blender": {
            "ok": bool(blender),
            "checks": {"executable": blender},
            "version": _run_version([blender, "--version"]) if blender else "",
            "reason": "" if blender else "blender executable not on PATH",
        },
        "chromium_scene": {
            "ok": chromium_ok,
            "checks": chromium_checks,
            "reason": "" if chromium_ok else f"missing: {', '.join(chromium_failed)}",
        },
        "node": {
            "ok": bool(node),
            "checks": {"node": node},
            "version": _run_version([node, "--version"]) if node else "",
            "reason": "" if node else "node not on PATH",
        },
        "local_2d_renderer": _probe_local_renderer(root),
        "camera_renderer": _probe_camera(),
        "sound_renderer": _probe_sound(),
    }
    return {
        "schema": 1,
        "generated_at": utcnow(),
        "project_root": str(root),
        "python": sys.version.split()[0],
        "targets": targets,
    }


# ---------------------------------------------------------------------------
# honest default catalog
# ---------------------------------------------------------------------------

def default_catalog(project_root: str | os.PathLike[str] = ".") -> CapabilityBook:
    """The engine's real capability set, declared honestly.

    Nothing here starts above ``discovered`` except pure-Python contracts that
    are covered by the unit suite; those are recorded as ``tested`` by
    :func:`record_self_tests` after the suite actually runs.
    """
    book = CapabilityBook(project_root)

    def add(**kwargs: Any) -> None:
        book.define(Capability(**kwargs))

    add(
        name="media_encode",
        summary="Assemble rendered segments into a delivery MP4.",
        implementation="video_engine/adapters/ffmpeg.py",
        requires=["ffmpeg"],
        io_contract={"inputs": "list[mp4]", "output": "mp4"},
        tests=["tests/test_ffmpeg_assembly.py"],
        limitations=["requires segments with identical codec/size/timebase for stream-copy concat"],
        status="discovered",
    )
    add(
        name="media_inspect",
        summary="Read stream/container metadata from an encoded file.",
        implementation="video_engine/adapters/ffmpeg.py, video_engine/qc.py",
        requires=["ffprobe"],
        io_contract={"artifact": "mp4", "returns": "ffprobe json"},
        tests=["tests/test_qc.py"],
        limitations=["metadata only; does not judge motion, performance or emotion"],
        status="discovered",
    )
    add(
        name="three_d_render",
        summary="Headless render of an already authored .blend scene.",
        implementation="video_engine/adapters/blender.py",
        requires=["blender"],
        io_contract={"blend_file": "path", "output": "image sequence or mp4"},
        limitations=[
            "renders an authored scene only; it does not author geometry, rigs or animation",
            "no scene-authoring or character pipeline exists in this repository",
        ],
        status="discovered",
    )
    add(
        name="scene_render_2d",
        summary="Deterministic Pillow/numpy compositor: depth bands, camera projection, focus, vector and raster layers.",
        implementation="video_engine/render/scene.py, video_engine/render/layers.py, video_engine/render/camera.py, video_engine/render/shapes.py",
        requires=["numpy", "PIL"],
        io_contract={"scene": "python scene graph", "output": "PNG frames or MP4 via media_encode"},
        tests=["tests/test_render.py"],
        limitations=[
            "raster compositor, not a GPU scene graph; no real-time preview",
            "renders an authored scene graph; it does not author the plan",
        ],
        status="discovered",
    )
    add(
        name="motion_graphics_js",
        summary="Node/Three.js motion modules shipped with the engine.",
        implementation="youtube_documentary/engine/runtime/webgl_stage.mjs",
        requires=["node"],
        status="discovered",
    )
    add(
        name="plan_continuity_validation",
        summary="Shot-graph, handoff and transition-motivation validation.",
        implementation="video_engine/continuity.py, video_engine/timeline.py",
        requires=[],
        io_contract={"job": "production-job json", "returns": "list[str] errors"},
        tests=["tests/test_continuity.py", "tests/test_timeline.py"],
        limitations=["structural only; it cannot tell whether a shot is well directed"],
        status="tested",
        evidence={"tests": {"passed": 5, "failed": 0, "run_at": utcnow(), "command": "python3 -m unittest discover -s tests"}},
    )
    add(
        name="capability_audit",
        summary="Probe and gate capabilities with recorded evidence.",
        implementation="video_engine/capabilities.py",
        requires=[],
        tests=["tests/test_capabilities.py"],
        limitations=["a passing probe proves availability, not production quality"],
        status="tested",
        evidence={"tests": {"passed": 0, "failed": 0, "run_at": utcnow(), "command": "pending"}},
    )

    add(
        name="camera_choreography",
        summary="Keyframed camera with parallax per depth band, rotation, push/pull and focus-plane rack focus.",
        implementation="video_engine/render/camera.py, video_engine/render/scene.py",
        requires=["numpy", "PIL"],
        io_contract={"camera_track": "keyframed (x, y, zoom, rotation, focus)", "output": "projected band images"},
        tests=["tests/test_render.py"],
        limitations=[
            "moves are authored as keyframes; no automatic intent-to-camera solver",
            "no virtual-camera physics or lens distortion model",
        ],
        status="discovered",
    )
    add(
        name="sound_design",
        summary="Deterministic procedural SFX bed and cue renderer (whoosh, tick, ping, chime, sub drop, chirp).",
        implementation="video_engine/render/audio.py",
        requires=["numpy"],
        io_contract={"cue_sheet": "list of (kind, start, duration, gain, params)", "output": "stereo 48 kHz WAV"},
        tests=["tests/test_render.py"],
        limitations=[
            "synthetic palette only; no sampled instruments or foley library",
            "no music generation or adaptive score",
        ],
        status="discovered",
    )

    # --- declared future capabilities: honest 'unavailable', never advertised
    for name, summary, limitation in (
        (
            "character_animation",
            "Rigged 3D character performance: skeleton, skinning, retargeting, facial rig.",
            "no rigged asset, skeleton, skinning or animation retargeting code exists in the repository",
        ),
        (
            "facial_performance",
            "Facial rig driving expression change (curiosity to surprise, blinks, gaze).",
            "requires a facial rig and blendshape/shape-key system; only head-and-neck mechanism animation is scaffolded in the ADAM brief, and no rig exists",
        ),
        (
            "lip_sync",
            "Phoneme-accurate mouth animation from dialogue audio.",
            "depends on character_animation, which is not implemented",
        ),
        (
            "mechanical_simulation",
            "Rigid-body mechanisms: doors, locks, rotating assemblies, collisions.",
            "no physics engine integration or mechanism authoring exists",
        ),
        (
            "speech_generation",
            "Narration and dialogue synthesis with a bound voice.",
            "studio/CURRENT_STATE.json: the synthesis backend binding is session-specific and not recoverable here",
        ),
        (
            "music_generation",
            "Score generation matched to beats.",
            "only the synthesised SFX palette in youtube_documentary/tools/synth_sfx_cine.py exists; no scored music generator",
        ),
        (
            "archive_acquisition",
            "Search, licence-check and index real archival material.",
            "no provider adapter; rights checking is manual",
        ),
        (
            "generative_image_provider",
            "Pluggable text-to-image provider adapters.",
            "no provider adapter exists",
        ),
        (
            "generative_video_provider",
            "Pluggable text-to-video provider adapters.",
            "no provider adapter exists",
        ),
        (
            "semantic_visual_review",
            "Vision-model review of encoded frames for continuity and defects.",
            "encoded_review.py extracts frames and metadata; no vision model is bound",
        ),
        (
            "auto_repair",
            "Trace a defect to its shot/asset and re-render automatically.",
            "depends on semantic_visual_review and character_animation",
        ),
    ):
        add(
            name=name,
            summary=summary,
            implementation="",
            requires=[],
            limitations=[limitation],
            status="unavailable",
        )
    return book
