import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from video_engine.adapters.chromium_scene import ChromiumSceneAdapter


class ChromiumSceneAdapterTests(unittest.TestCase):
    def test_execute_uses_existing_positional_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            (root / "tools" / "build_scene.py").write_text("# existing renderer")
            (root / "scenes").mkdir()
            (root / "scenes" / "shot.json").write_text("{}")
            adapter = ChromiumSceneAdapter(root)
            with patch("video_engine.adapters.chromium_scene.run_tool", return_value={"returncode": 0}) as run:
                adapter.execute({
                    "scene_config": "scenes/shot.json",
                    "output_name": "shot_test.mp4",
                    "poster_time": 2.5,
                }, directory)
            argv = run.call_args.args[0]
            self.assertEqual(argv[0:2], ["python3", str(root / "tools" / "build_scene.py")])
            self.assertEqual(argv[2], str(root / "scenes" / "shot.json"))
            self.assertEqual(argv[3:], ["shot_test.mp4", "2.5"])
            self.assertNotIn("--output", argv)

    def test_rejects_config_path_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            adapter = ChromiumSceneAdapter(root)
            self.assertTrue(any("inside" in error for error in adapter.validate({"scene_config": "../outside.json"})))

    def test_requires_scene_config(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(ChromiumSceneAdapter(directory).validate({}), ["scene_config is required"])


if __name__ == "__main__":
    unittest.main()
