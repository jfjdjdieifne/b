import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from video_engine.capabilities import (
    STATUS_LADDER,
    Capability,
    CapabilityBook,
    CapabilityError,
    default_catalog,
    probe_environment,
)


class LadderTests(unittest.TestCase):
    def setUp(self):
        self.book = CapabilityBook(".")
        self.book.define(
            Capability(name="demo", implementation="video_engine/cli.py", status="discovered")
        )

    def test_cannot_claim_runnable_without_a_passing_probe(self):
        with self.assertRaises(CapabilityError) as ctx:
            self.book.set_status("demo", "runnable")
        self.assertIn("probe", str(ctx.exception))

    def test_cannot_skip_a_rung(self):
        with self.assertRaises(CapabilityError):
            self.book.set_status("demo", "tested", evidence={"tests": {"passed": 3, "failed": 0}})

    def test_tested_requires_recorded_passing_tests(self):
        self.book.set_status("demo", "runnable", evidence={"probe": {"ok": True}})
        with self.assertRaises(CapabilityError):
            self.book.set_status("demo", "tested", evidence={"tests": {"passed": 0, "failed": 0}})
        self.book.set_status("demo", "tested", evidence={"tests": {"passed": 4, "failed": 0}})
        self.assertEqual(self.book.get("demo").status, "tested")

    def test_quality_verified_requires_named_human_review_of_an_artifact(self):
        self.book.set_status("demo", "runnable", evidence={"probe": {"ok": True}})
        self.book.set_status("demo", "tested", evidence={"tests": {"passed": 1, "failed": 0}})
        with self.assertRaises(CapabilityError):
            self.book.set_status("demo", "quality_verified", evidence={"artifact": "out.mp4"})
        self.book.set_status(
            "demo",
            "quality_verified",
            evidence={
                "artifact": "out.mp4",
                "reviewed_by": "reviewer-name",
                "reviewed_at": "2026-12-11T00:00:00Z",
                "findings": "cut timing wrong at 00:12",
            },
        )
        self.assertEqual(self.book.get("demo").rank, STATUS_LADDER.index("quality_verified"))
        self.assertEqual(len(self.book.get("demo").history), 3)

    def test_cannot_verify_before_testing(self):
        self.book.set_status("demo", "runnable", evidence={"probe": {"ok": True}})
        with self.assertRaises(CapabilityError):
            self.book.set_status(
                "demo",
                "quality_verified",
                evidence={"artifact": "a", "reviewed_by": "r", "reviewed_at": "t", "findings": "f"},
            )

    def test_unknown_status_rejected(self):
        with self.assertRaises(CapabilityError):
            self.book.set_status("demo", "probably-fine")

    def test_blockers_explain_what_is_missing(self):
        book = default_catalog(".")
        blockers = book.blockers(["character_animation"], minimum="runnable")
        self.assertEqual(len(blockers), 1)
        self.assertEqual(blockers[0]["status"], "unavailable")
        self.assertIn("rigged", blockers[0]["reason"])
        self.assertEqual(book.blockers(["not-even-declared"])[0]["status"], "unregistered")

    def test_require_raises_for_unavailable_capability(self):
        with self.assertRaises(CapabilityError):
            default_catalog(".").require("character_animation")

    def test_save_and_load_round_trip(self):
        book = default_catalog(".")
        book.set_status("media_encode", "discovered")
        with tempfile.TemporaryDirectory() as directory:
            path = book.save(Path(directory) / "caps.json")
            raw = json.loads(path.read_text())
            self.assertEqual(raw["schema"], 2)
            self.assertIn("media_encode", raw["capabilities"])
            loaded = CapabilityBook.load(path)
        self.assertEqual(loaded.get("media_encode").status, "discovered")
        self.assertEqual(set(loaded.capabilities), set(book.capabilities))


class ProbeTests(unittest.TestCase):
    def test_probe_reports_every_check_and_a_reason_on_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            (root / "tools" / "build_scene.py").write_text("# renderer")
            with patch("video_engine.capabilities._module_installed", return_value=False), patch(
                "video_engine.capabilities._playwright_chromium", return_value=None
            ), patch("video_engine.capabilities._which", return_value=None):
                report = probe_environment(root)
        chromium = report["targets"]["chromium_scene"]
        self.assertFalse(chromium["ok"])
        self.assertFalse(chromium["checks"]["playwright_module"])
        self.assertTrue(chromium["checks"]["entrypoint"])
        for missing in ("playwright_module", "numpy", "pillow", "chromium_browser", "ffmpeg"):
            self.assertIn(missing, chromium["reason"])
        self.assertFalse(report["targets"]["ffmpeg"]["ok"])

    def test_probe_promotes_to_runnable_only_when_the_chain_passes(self):
        book = default_catalog(".")
        failing = {
            "generated_at": "2026-12-11T00:00:00Z",
            "project_root": ".",
            "python": "3.11",
            "targets": {
                "ffmpeg": {"ok": True, "checks": {"ffmpeg": "/usr/bin/ffmpeg", "ffprobe": "/usr/bin/ffprobe"}, "reason": ""},
                "ffprobe": {"ok": True, "checks": {"ffprobe": "/usr/bin/ffprobe"}, "reason": ""},
                "blender": {"ok": False, "checks": {"executable": None}, "reason": "blender executable not on PATH"},
                "chromium_scene": {
                    "ok": False,
                    "checks": {"entrypoint": "/repo/tools/build_scene.py", "playwright_module": False, "numpy": False, "pillow": False, "chromium_browser": None, "ffmpeg": "/usr/bin/ffmpeg"},
                    "reason": "missing: playwright_module, numpy, pillow, chromium_browser",
                },
                "node": {"ok": True, "checks": {"node": "/usr/bin/node"}, "reason": ""},
            },
        }
        with patch("video_engine.capabilities.probe_environment", return_value=failing):
            book.probe()
        self.assertEqual(book.get("media_encode").status, "runnable")
        self.assertEqual(book.get("three_d_render").status, "discovered")
        self.assertEqual(book.get("scene_render_2d").status, "discovered")
        self.assertIn("playwright", book.blockers(["scene_render_2d"])[0]["reason"])
        # an unavailable capability with no implementation stays unavailable
        self.assertEqual(book.get("character_animation").status, "unavailable")

    def test_probe_never_downgrades_a_verified_artifact_record_silently(self):
        book = CapabilityBook(".")
        book.define(Capability(name="media_encode", implementation="video_engine/adapters/ffmpeg.py", status="discovered"))
        book.set_status("media_encode", "runnable", evidence={"probe": {"ok": True}})
        book.set_status("media_encode", "tested", evidence={"tests": {"passed": 2, "failed": 0}})
        book.set_status(
            "media_encode",
            "quality_verified",
            evidence={"artifact": "a.mp4", "reviewed_by": "r", "reviewed_at": "t", "findings": "fine"},
        )
        failing = {"generated_at": "x", "project_root": ".", "python": "3.11",
                   "targets": {"ffmpeg": {"ok": False, "checks": {"ffmpeg": None, "ffprobe": None}, "reason": "missing"}}}
        with patch("video_engine.capabilities.probe_environment", return_value=failing):
            book.probe()
        capability = book.get("media_encode")
        self.assertEqual(capability.status, "discovered")
        # history is not erased: the earlier verification is still auditable
        self.assertTrue(any(step["to"] == "quality_verified" for step in capability.history))
        self.assertEqual(capability.evidence["reviewed_by"], "r")
        self.assertFalse(capability.evidence["probe"]["ok"])


if __name__ == "__main__":
    unittest.main()


class CompositeBackendTests(unittest.TestCase):
    """One capability, two backends: the claim must record which one served it."""

    def report(self, chromium_ok, compositor_ok):
        return {
            "generated_at": "2026-12-11T00:00:00Z",
            "project_root": ".",
            "python": "3.11",
            "targets": {
                "ffmpeg": {"ok": False, "checks": {"ffmpeg": None}, "reason": "ffmpeg not on PATH"},
                "ffprobe": {"ok": False, "checks": {"ffprobe": None}, "reason": "missing"},
                "blender": {"ok": False, "checks": {"executable": None}, "reason": "blender not on PATH"},
                "chromium_scene": {"ok": chromium_ok, "checks": {"entrypoint": None}, "reason": "" if chromium_ok else "missing: playwright_module"},
                "frame_compositor": {"ok": compositor_ok, "checks": {"numpy": compositor_ok}, "reason": "" if compositor_ok else "numpy missing"},
                "node": {"ok": False, "checks": {"node": None}, "reason": "node not on PATH"},
            },
        }

    def test_compositor_backend_makes_2d_runnable_and_says_so(self):
        book = default_catalog(".")
        with patch("video_engine.capabilities.probe_environment", return_value=self.report(False, True)):
            book.probe()
        capability = book.get("scene_render_2d")
        self.assertEqual(capability.status, "runnable")
        probe = capability.evidence["probe"]
        self.assertEqual(probe["mode"], "frame_compositor")
        self.assertFalse(probe["backends"]["chromium_scene"]["ok"])
        self.assertTrue(probe["backends"]["frame_compositor"]["ok"])

    def test_no_backend_keeps_it_discovered(self):
        book = default_catalog(".")
        with patch("video_engine.capabilities.probe_environment", return_value=self.report(False, False)):
            book.probe()
        self.assertEqual(book.get("scene_render_2d").status, "discovered")
        # the module exists, so a failing probe leaves it discoverable, never runnable
        self.assertEqual(book.get("frame_compositor").status, "discovered")

    def test_chromium_is_preferred_when_both_work(self):
        book = default_catalog(".")
        with patch("video_engine.capabilities.probe_environment", return_value=self.report(True, True)):
            book.probe()
        self.assertEqual(book.get("scene_render_2d").evidence["probe"]["mode"], "chromium_scene")
