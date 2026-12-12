import io
import unittest
from unittest.mock import patch

try:
    import numpy as np
    from PIL import Image

    from video_engine.graphics import compositor as gfx
    HAVE_GRAPHICS = True
except Exception:  # numpy/Pillow absent: the capability is simply unavailable
    HAVE_GRAPHICS = False


class EasingTests(unittest.TestCase):
    def test_clamp_and_lerp(self):
        self.assertEqual(gfx.clamp01(-3), 0.0)
        self.assertEqual(gfx.clamp01(3), 1.0)
        self.assertEqual(gfx.lerp(10, 20, 0.25), 12.5)

    def test_ease_out_cubic_endpoints_and_monotonicity(self):
        self.assertAlmostEqual(gfx.ease_out_cubic(0), 0.0)
        self.assertAlmostEqual(gfx.ease_out_cubic(1), 1.0)
        values = [gfx.ease_out_cubic(i / 20) for i in range(21)]
        self.assertEqual(values, sorted(values))

    def test_ease_in_out_is_symmetric(self):
        for t in (0.1, 0.25, 0.4):
            self.assertAlmostEqual(gfx.ease_in_out_cubic(t) + gfx.ease_in_out_cubic(1 - t), 1.0, places=6)

    def test_window_envelope(self):
        self.assertEqual(gfx.window(0.5, 1.0, 2.0), 0.0)
        self.assertEqual(gfx.window(2.5, 1.0, 2.0), 0.0)
        self.assertEqual(gfx.window(1.5, 1.0, 2.0, fade=0.1), 1.0)

    def test_mix_endpoints(self):
        self.assertEqual(gfx.mix((0, 0, 0), (255, 255, 255), 1.0), (255, 255, 255))
        self.assertEqual(gfx.mix((10, 20, 30), (200, 200, 200), 0.0), (10, 20, 30))


@unittest.skipUnless(HAVE_GRAPHICS, "numpy/Pillow not installed")
class CanvasTests(unittest.TestCase):
    def test_frame_has_requested_size(self):
        canvas = gfx.Canvas(320, 180, supersample=1.5)
        self.assertEqual(canvas.frame().size, (320, 180))

    def test_vertical_gradient_darkens_downwards(self):
        canvas = gfx.Canvas(40, 60, supersample=1.0).vertical_gradient((10, 10, 10), (200, 200, 200))
        pixels = np.asarray(canvas.frame())
        self.assertLess(pixels[1, 20].mean(), pixels[-2, 20].mean() - 50)

    def test_rectangle_paints_its_box(self):
        canvas = gfx.Canvas(100, 100, supersample=1.0).vertical_gradient((0, 0, 0), (0, 0, 0))
        canvas.rect((20, 20, 60, 60), fill=(255, 0, 0))
        pixels = np.asarray(canvas.frame())
        self.assertGreater(pixels[40, 40, 0], 240)
        self.assertLess(pixels[5, 5, 0], 10)

    def test_text_changes_pixels(self):
        blank = np.asarray(gfx.Canvas(300, 120, 1.0).vertical_gradient((0, 0, 0), (0, 0, 0)).frame())
        canvas = gfx.Canvas(300, 120, 1.0).vertical_gradient((0, 0, 0), (0, 0, 0))
        canvas.text((20, 30), "A MESSAGE", 48, (255, 255, 255))
        self.assertGreater(np.asarray(canvas.frame()).sum(), blank.sum())
        self.assertEqual(canvas.measure("A MESSAGE", 48)[0] > 100, True)

    def test_glow_brightens_its_centre(self):
        canvas = gfx.Canvas(200, 200, 1.0).vertical_gradient((0, 0, 0), (0, 0, 0))
        canvas.glow(100, 100, 60, (255, 255, 255), intensity=0.8)
        pixels = np.asarray(canvas.frame())
        self.assertGreater(pixels[100, 100].mean(), pixels[5, 5].mean() + 20)

    def test_vignette_darkens_corners_not_centre(self):
        canvas = gfx.Canvas(200, 200, 1.0).vertical_gradient((120, 120, 120), (120, 120, 120))
        before = np.asarray(canvas.frame()).copy()
        canvas.vignette(0.8)
        after = np.asarray(canvas.frame())
        self.assertLess(after[2, 2].mean(), before[2, 2].mean())
        self.assertAlmostEqual(float(after[100, 100].mean()), float(before[100, 100].mean()), delta=12)

    def test_save_writes_a_png(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            path = gfx.Canvas(64, 36, 1.0).vertical_gradient((1, 2, 3), (9, 9, 9)).save(Path(directory) / "f.png")
            self.assertTrue(path.is_file())
            self.assertEqual(Image.open(path).size, (64, 36))


@unittest.skipUnless(HAVE_GRAPHICS, "numpy/Pillow not installed")
class RenderTests(unittest.TestCase):
    class ReadableStdin(io.BytesIO):
        """Keeps the piped bytes inspectable after render_video closes stdin."""

        def close(self):
            self.flush()

    class FakeProcess:
        def __init__(self, argv):
            self.argv = argv
            self.stdin = RenderTests.ReadableStdin()
            self.stderr = io.BytesIO(b"")
            self.frames = 0

        def wait(self):
            return 0

    def test_probe_reports_each_dependency(self):
        report = gfx.probe()
        for key in ("available", "renderer", "checks"):
            self.assertIn(key, report)
        for key in ("numpy", "pillow", "ffmpeg", "fonts"):
            self.assertIn(key, report["checks"])

    def test_refuses_without_ffmpeg(self):
        with patch("video_engine.graphics.compositor.ffmpeg_binary", return_value=None):
            with self.assertRaises(RuntimeError):
                gfx.render_video(lambda t: gfx.Canvas(8, 8, 1.0), "/tmp/x.mp4")

    def test_pipes_requested_frame_count_as_rgb24(self):
        captured = {}

        def fake_popen(argv, **kwargs):
            process = RenderTests.FakeProcess(argv)
            captured["process"] = process
            return process

        with patch("video_engine.graphics.compositor.ffmpeg_binary", return_value="/usr/bin/ffmpeg"), \
                patch("video_engine.graphics.compositor.subprocess.Popen", side_effect=fake_popen):
            result = gfx.render_video(lambda t: gfx.Canvas(16, 9, 1.0), "/tmp/out.mp4",
                                      fps=10, seconds=0.5, width=16, height=9)

        argv = captured["process"].argv
        self.assertEqual(argv[:6], ["/usr/bin/ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f"])
        self.assertIn("rgb24", argv)
        self.assertEqual(result["frames"], 5)
        self.assertEqual(result["seconds"], 0.5)
        self.assertEqual(len(captured["process"].stdin.getvalue()), 5 * 16 * 9 * 3)


if __name__ == "__main__":
    unittest.main()
