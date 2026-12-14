import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from video_engine.adapters.chromium_scene import ChromiumSceneAdapter


def make_project(root: Path) -> Path:
    (root / "tools").mkdir()
    (root / "tools" / "build_scene.py").write_text("# renderer")
    return root


class ChromiumProbeTests(unittest.TestCase):
    def test_script_presence_alone_is_not_availability(self):
        """Regression: probe used to report available=True with no playwright/chromium."""
        with tempfile.TemporaryDirectory() as directory:
            adapter = ChromiumSceneAdapter(make_project(Path(directory)))
            with patch("video_engine.capabilities._module_installed", return_value=False), patch(
                "video_engine.capabilities._playwright_chromium", return_value=None
            ), patch("video_engine.capabilities._which", return_value=None):
                probe = adapter.probe()
        self.assertFalse(probe["available"])
        self.assertFalse(probe["checks"]["playwright_module"])
        self.assertIn("playwright_module", probe["reason"])

    def test_available_only_when_the_whole_chain_is_present(self):
        with tempfile.TemporaryDirectory() as directory:
            adapter = ChromiumSceneAdapter(make_project(Path(directory)))
            with patch("video_engine.capabilities._module_installed", return_value=True), patch(
                "video_engine.capabilities._playwright_chromium", return_value="/opt/chromium/chrome"
            ), patch("video_engine.capabilities._which", return_value="/usr/bin/ffmpeg"):
                probe = adapter.probe()
        self.assertTrue(probe["available"], probe)
        self.assertEqual(probe["checks"]["chromium_browser"], "/opt/chromium/chrome")

    def test_missing_browser_is_reported_separately_from_missing_modules(self):
        with tempfile.TemporaryDirectory() as directory:
            adapter = ChromiumSceneAdapter(make_project(Path(directory)))
            with patch("video_engine.capabilities._module_installed", return_value=True), patch(
                "video_engine.capabilities._playwright_chromium", return_value=None
            ), patch("video_engine.capabilities._which", return_value="/usr/bin/ffmpeg"):
                probe = adapter.probe()
        self.assertFalse(probe["available"])
        self.assertEqual(probe["reason"], "missing: chromium_browser")


if __name__ == "__main__":
    unittest.main()
