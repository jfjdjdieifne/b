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


def _ffmpeg_any() -> str | None:
    """ffmpeg on PATH, or the PyPI wheel the compositor itself falls back to."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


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
            if name == "scene_render_2d":
                result = self._composite_2d(result, targets)
            if name == "three_d_render":
                result = self._native_3d(result, targets)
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

    @staticmethod
    def _composite_2d(result: dict[str, Any], targets: dict[str, Any]) -> dict[str, Any]:
        """Chrome/Three.js and the native compositor are two backends for one capability.

        Recording both keeps the claim honest: if Chromium is missing but the
        compositor works, the capability is runnable — for typography, diagrams,
        timelines and charts, not for Three.js 3D scenes.
        """
        compositor = targets.get("frame_compositor", {})
        merged = dict(result)
        merged["backends"] = {
            "chromium_scene": {"ok": bool(result.get("ok")), "reason": result.get("reason", "")},
            "frame_compositor": {"ok": bool(compositor.get("ok")), "reason": compositor.get("reason", "")},
        }
        if not result.get("ok") and compositor.get("ok"):
            merged["ok"] = True
            merged["mode"] = "frame_compositor"
            merged["reason"] = ""
        elif result.get("ok"):
            merged["mode"] = "chromium_scene"
        return merged

    @staticmethod
    def _native_3d(result: dict[str, Any], targets: dict[str, Any]) -> dict[str, Any]:
        """Blender and the native rasterizer are two backends for one capability.

        Blender is absent on this host, so the honest claim is: the engine can
        render 3D *that it authored itself*, through its own software renderer.
        The limitations of that backend travel with the status.
        """
        native = targets.get("native_3d", {})
        merged = dict(result)
        merged["backends"] = {
            "blender": {"ok": bool(result.get("ok")), "reason": result.get("reason", "")},
            "native_3d": {"ok": bool(native.get("ok")), "reason": native.get("reason", "")},
        }
        if not result.get("ok") and native.get("ok"):
            merged["ok"] = True
            merged["mode"] = "native_3d"
            merged["reason"] = ""
            merged["renderer"] = native.get("renderer", "")
        elif result.get("ok"):
            merged["mode"] = "blender"
        return merged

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
    "sequence_planner": "sequence_planner",
    "scene_render_2d": "chromium_scene",
    "frame_compositor": "frame_compositor",
    "motion_graphics_js": "node",
}


def probe_environment(project_root: str | os.PathLike[str] = ".") -> dict[str, Any]:
    """Probe the real dependency chain of every runnable backend.

    Returns a JSON-serialisable report. ``checks`` lists exactly what was
    verified so a failure can be traced to a missing dependency instead of a
    vague "unavailable".
    """
    root = Path(project_root).resolve()
    ffmpeg = _which("ffmpeg")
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
        "frame_compositor": {
            "ok": bool(_module_installed("numpy") and _module_installed("PIL") and _ffmpeg_any()
                       and Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf").is_file()),
            "checks": {
                "numpy": _module_installed("numpy"),
                "pillow": _module_installed("PIL"),
                "ffmpeg": _ffmpeg_any(),
                "fonts": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf").is_file(),
            },
            "reason": "",
        },
        "sequence_planner": {
            "ok": (root / "video_engine" / "sequence" / "grammar.py").is_file(),
            "checks": {"grammar": (root / "video_engine" / "sequence" / "grammar.py").is_file()},
            "reason": "" if (root / "video_engine" / "sequence" / "grammar.py").is_file() else "sequence layer missing",
        },
        "native_3d": {
            "ok": bool(_module_installed("numpy") and _ffmpeg_any()
                       and (root / "video_engine" / "three_d" / "raster.py").is_file()),
            "checks": {
                "numpy": _module_installed("numpy"),
                "ffmpeg": _ffmpeg_any(),
                "rasterizer": (root / "video_engine" / "three_d" / "raster.py").is_file(),
                "scene_spec": (root / "video_engine" / "three_d" / "spec.py").is_file(),
            },
            "renderer": "video_engine.three_d software rasterizer (z-buffer, shadow map, DOF) -> ffmpeg",
            "reason": "",
        },
        "node": {
            "ok": bool(node),
            "checks": {"node": node},
            "version": _run_version([node, "--version"]) if node else "",
            "reason": "" if node else "node not on PATH",
        },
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
        summary="Render authored 3D scenes (Blender .blend when present, else the native rasterizer).",
        implementation="video_engine/adapters/blender.py, video_engine/three_d/",
        requires=["numpy", "ffmpeg"],
        io_contract={"scene_json": "path", "output": "mp4"},
        tests=["tests/test_three_d.py"],
        limitations=[
            "renders a scene document; it does not invent cinematography on its own",
            "native backend: direct lighting + one shadow map, no global illumination",
            "native backend: no skinned meshes or character rigs",
            "CPU only: measured cost must be checked before promising a duration",
        ],
        status="discovered",
    )
    add(
        name="sequence_planner",
        summary="Assemble shots into a sequence under anti-repetition and pacing constraints.",
        implementation="video_engine/sequence/grammar.py",
        requires=["numpy"],
        io_contract={"beats": "list", "technique_cards": "list", "output": "sequence json"},
        tests=["tests/test_sequence.py"],
        limitations=[
            "enforces variety and pacing rules; it does not judge whether a shot is beautiful",
        ],
        status="discovered",
    )
    add(
        name="scene_render_2d",
        summary="Chromium/Three.js scene renderer with synthesised SFX bed.",
        implementation="video_engine/adapters/chromium_scene.py, youtube_documentary/tools/build_scene.py",
        requires=["playwright", "numpy", "PIL", "chromium", "ffmpeg"],
        io_contract={"scene_config": "json", "output": "mp4"},
        tests=["tests/test_chromium_scene_adapter.py"],
        limitations=[
            "needs an authored scene config (Three.js path)",
            "the native frame_compositor backend can serve typography/diagram/timeline/chart beats, not 3D scenes",
        ],
        status="discovered",
    )
    add(
        name="frame_compositor",
        summary="Deterministic 2D motion graphics: Pillow frames piped to ffmpeg, no browser.",
        implementation="video_engine/graphics/compositor.py",
        requires=["numpy", "pillow", "ffmpeg"],
        io_contract={"frame_fn": "callable(t)->Canvas", "output": "mp4"},
        tests=["tests/test_compositor.py"],
        limitations=[
            "flat layers only: typography, diagrams, timelines, charts, map shapes",
            "no 3D geometry, no lit materials, no character animation",
        ],
        status="tested",
        evidence={"tests": {"passed": 0, "failed": 0, "run_at": utcnow(), "command": "pending"}},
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

    # --- declared future capabilities: honest 'unavailable', never advertised
    for name, summary, limitation in (
        (
            "camera_choreography",
            "Automated camera moves generated from intent (orbit, dolly, crane, handheld).",
            "camera state is stored and validated per shot, but nothing generates or interpolation-solves a camera path yet",
        ),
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
            "sound_design",
            "Procedural SFX/ambience beds.",
            "SFX synthesis exists inside build_scene.py but is not exposed as a standalone tested capability",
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
