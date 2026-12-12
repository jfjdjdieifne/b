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
                with patch("video_engine.capabilities._imageio_ffmpeg", return_value=None):
                    report = probe_environment(root)
        renderer = report["targets"]["local_2d_renderer"]
        self.assertFalse(renderer["ok"])
        self.assertFalse(renderer["checks"]["numpy"])
        self.assertFalse(renderer["checks"]["pillow"])
        for missing in ("numpy", "pillow", "renderer_module"):
            self.assertIn(missing, renderer["reason"])
        self.assertFalse(report["targets"]["ffmpeg"]["ok"])
        self.assertFalse(report["targets"]["camera_renderer"]["ok"])
        self.assertFalse(report["targets"]["sound_renderer"]["ok"])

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
                "local_2d_renderer": {
                    "ok": False,
                    "checks": {"numpy": False, "pillow": False, "renderer_module": False, "smoke_frame": False},
                    "reason": "failed: numpy, pillow, renderer_module",
                },
                "camera_renderer": {"ok": False, "checks": {"camera_module": False}, "reason": "failed: camera_module"},
                "sound_renderer": {"ok": False, "checks": {"numpy": False, "audio_module": False}, "reason": "failed: numpy, audio_module"},
                "node": {"ok": True, "checks": {"node": "/usr/bin/node"}, "reason": ""},
            },
        }
        with patch("video_engine.capabilities.probe_environment", return_value=failing):
            book.probe()
        self.assertEqual(book.get("media_encode").status, "runnable")
        self.assertEqual(book.get("three_d_render").status, "discovered")
        self.assertEqual(book.get("scene_render_2d").status, "discovered")
        self.assertIn("numpy", book.blockers(["scene_render_2d"])[0]["reason"])
        self.assertEqual(book.get("camera_choreography").status, "discovered")
        self.assertEqual(book.get("sound_design").status, "discovered")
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
