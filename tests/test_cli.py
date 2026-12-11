import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from video_engine.cli import main


PLAN = {
    "job_id": "cli-demo",
    "title": "cli",
    "shots": [
        {
            "id": "s1",
            "beat_id": "b",
            "purpose": "p",
            "medium": "three_d",
            "scene_id": "sc",
            "actions": [{"subject": "adam", "verb": "walk"}],
        }
    ],
}


class CliTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.job_path = Path(self.directory.name) / "job.json"
        self.job_path.write_text(json.dumps(PLAN))

    def tearDown(self):
        self.directory.cleanup()

    def test_capabilities_json_has_evidence_and_summary(self):
        target = Path(self.directory.name) / "caps.json"
        with patch("builtins.print") as printed, patch(
            "video_engine.capabilities._which", return_value=None
        ), patch("video_engine.capabilities._module_installed", return_value=False), patch(
            "video_engine.capabilities._playwright_chromium", return_value=None
        ):
            code = main(["capabilities", "--root", self.directory.name, "--json", "--save", str(target)])
        self.assertEqual(code, 0)
        self.assertTrue(target.is_file())
        saved = json.loads(target.read_text())
        self.assertEqual(saved["schema"], 2)
        self.assertGreaterEqual(len(saved["capabilities"]), 15)

    def test_coverage_blocks_a_plan_that_needs_a_rigged_character(self):
        with patch("builtins.print") as printed:
            code = main(["coverage", str(self.job_path), "--root", self.directory.name])
        self.assertEqual(code, 1)
        text = "".join(str(call.args[0]) for call in printed.call_args_list if call.args)
        self.assertIn("character_animation", text)
        self.assertIn("BLOCKED", text)

    def test_validate_strict_fails_where_validate_alone_passes(self):
        with patch("builtins.print"):
            self.assertEqual(main(["validate", str(self.job_path)]), 0)
            self.assertEqual(main(["validate", str(self.job_path), "--strict", "--root", self.directory.name]), 1)

    def test_probe_keeps_legacy_keys(self):
        with patch("builtins.print") as printed:
            self.assertEqual(main(["probe", "--root", self.directory.name]), 0)
        payload = printed.call_args.args[0]
        for key in ("available", "ffmpeg", "ffprobe", "targets"):
            self.assertIn(key, payload)


if __name__ == "__main__":
    unittest.main()
