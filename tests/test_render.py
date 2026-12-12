"""Tests for the deterministic 2D render layer.

These cover the primitives the film pipeline relies on: easing, camera
projection, depth-band compositing, transitions, word timing and procedural
audio. They do not judge aesthetics.
"""
from __future__ import annotations

import math
import unittest

import numpy as np
from PIL import Image

from video_engine.render import audio, camera, easing, layers, narration, scene, shapes, text, transitions


class EasingTests(unittest.TestCase):
    def test_clamp_and_smoothstep_endpoints(self):
        self.assertEqual(easing.clamp01(-1), 0.0)
        self.assertEqual(easing.clamp01(2), 1.0)
        self.assertEqual(easing.smoothstep(0.0), 0.0)
        self.assertEqual(easing.smoothstep(1.0), 1.0)
        self.assertAlmostEqual(easing.smoothstep(0.5), 0.5, places=6)

    def test_key_track_interpolates_and_holds(self):
        track = easing.KeyTrack([easing.Key(0.0, 10.0, easing.linear), easing.Key(2.0, 30.0, easing.linear)])
        self.assertAlmostEqual(track(0.5), 15.0, places=6)
        self.assertEqual(track(-1.0), 10.0)
        self.assertEqual(track(3.0), 30.0)

    def test_value_track_preserves_dimension(self):
        track = easing.ValueTrack()
        track.add(0.0, (0.0, 0.0, 1.0))
        track.add(1.0, (10.0, 20.0, 0.5))
        self.assertEqual(len(track(0.5)), 3)
        self.assertAlmostEqual(track(0.5)[0], 5.0, places=6)

    def test_window_is_zero_outside(self):
        self.assertEqual(easing.window(0.5, 1.0, 2.0), 0.0)
        self.assertEqual(easing.window(1.5, 1.0, 2.0), 1.0)


class CameraTests(unittest.TestCase):
    def test_identity_at_frame_centre(self):
        image = Image.new("RGB", (64, 36), (255, 0, 0))
        track = camera.CameraTrack()
        track.move(0.0, 32, 18, zoom=1.0)
        out = camera.apply_camera(image, track.at(0.0), depth=1.0)
        self.assertEqual(out.getpixel((32, 18)), (255, 0, 0))

    def test_zoom_crops(self):
        image = Image.new("RGB", (64, 36), (0, 255, 0))
        image.paste(Image.new("RGB", (8, 8), (0, 0, 255)), (28, 14))
        track = camera.CameraTrack()
        track.move(0.0, 32, 18, zoom=2.0)
        out = camera.apply_camera(image, track.at(0.0), depth=1.0)
        self.assertEqual(out.getpixel((32, 18)), (0, 0, 255))

    def test_parallax_changes_with_depth(self):
        image = Image.new("RGB", (64, 36), (255, 255, 255))
        for x in range(64):
            image.putpixel((x, 0), (x * 4, x * 4, x * 4))
        track = camera.CameraTrack()
        track.move(0.0, 20, 18, zoom=1.0)
        near = camera.apply_camera(image, track.at(0.0), depth=1.0)
        far = camera.apply_camera(image, track.at(0.0), depth=0.0)
        self.assertNotEqual(near.tobytes(), far.tobytes())

    def test_defocus_is_noop_at_zero(self):
        image = Image.new("RGB", (32, 32), (10, 20, 30))
        self.assertEqual(camera.defocus(image, 0.0).tobytes(), image.tobytes())


class LayerTests(unittest.TestCase):
    def test_band_index(self):
        self.assertEqual(layers.band_index(0.0), 0)
        self.assertEqual(layers.band_index(0.5), 1)
        self.assertEqual(layers.band_index(0.99), 2)

    def test_near_layer_composites_over_far(self):
        far = layers.VectorLayer("far", 0.1, draw=lambda d, t: d.rectangle([0, 0, 32, 32], fill=(255, 0, 0, 255)))
        near = layers.VectorLayer("near", 0.9, draw=lambda d, t: d.rectangle([0, 0, 16, 32], fill=(0, 0, 255, 255)))
        canvas = layers.composite_band([far, near], 0.0, (32, 32))
        self.assertEqual(canvas.getpixel((8, 8)), (0, 0, 255, 255))
        self.assertEqual(canvas.getpixel((24, 8)), (255, 0, 0, 255))

    def test_sprite_anchor(self):
        sprite = Image.new("RGBA", (10, 10), (255, 255, 255, 255))
        position = easing.ValueTrack()
        position.add(0.0, (16.0, 16.0))
        layer = layers.SpriteLayer("s", 0.9, image=sprite, position=position, anchor=(0.5, 0.5))
        canvas = layers.composite_band([layer], 0.0, (32, 32))
        self.assertEqual(canvas.getpixel((16, 16)), (255, 255, 255, 255))
        self.assertEqual(canvas.getpixel((0, 0)), (0, 0, 0, 0))

    def test_occluder_slab_covers_and_exits(self):
        edge = easing.KeyTrack()
        edge.add(0.0, -20.0)
        edge.add(1.0, 40.0)
        layer = layers.OccluderLayer("panel", 0.9, edge=edge, slab=True, thickness=20.0)
        canvas = layers.composite_band([layer], 0.0, (32, 32))
        self.assertEqual(canvas.getpixel((5, 5))[3], 0)
        canvas = layers.composite_band([layer], 0.5, (32, 32))
        self.assertEqual(canvas.getpixel((16, 16))[3], 255)


class TransitionTests(unittest.TestCase):
    def test_crossfade_endpoints(self):
        red = Image.new("RGBA", (8, 8), (255, 0, 0, 255))
        blue = Image.new("RGBA", (8, 8), (0, 0, 255, 255))
        self.assertEqual(transitions.crossfade(red, blue, 0.0).getpixel((0, 0)), (255, 0, 0, 255))
        self.assertEqual(transitions.crossfade(red, blue, 1.0).getpixel((0, 0)), (0, 0, 255, 255))

    def test_occlusion_reveals_second(self):
        red = Image.new("RGBA", (16, 8), (255, 0, 0, 255))
        blue = Image.new("RGBA", (16, 8), (0, 0, 255, 255))
        revealed = transitions.occlusion_wipe(red, blue, 1.0)
        self.assertEqual(revealed.getpixel((15, 0)), (0, 0, 255, 255))

    def test_focus_handoff_defocuses_outgoing(self):
        red = Image.new("RGBA", (16, 16), (255, 0, 0, 255))
        blue = Image.new("RGBA", (16, 16), (0, 0, 255, 255))
        out = transitions.focus_handoff(red, blue, 0.5, first_blur=12.0, second_blur=12.0)
        self.assertEqual(out.size, (16, 16))


class TypographyTests(unittest.TestCase):
    def test_tracking_widens(self):
        font = text.FontBook.from_directory("Video Engine/01-engines/gold-explainer/gold/projects/ww1_v2_1_full_rebuild/source/assets/fonts").font("Inter-Regular", 24)
        self.assertGreater(text.text_width("AV", font, 4.0), text.text_width("AV", font, 0.0))

    def test_wrap_keeps_words(self):
        font = text.FontBook.from_directory("Video Engine/01-engines/gold-explainer/gold/projects/ww1_v2_1_full_rebuild/source/assets/fonts").font("Inter-Regular", 20)
        lines = text.wrap_text("a b c d", font, text.text_width("a b", font))
        self.assertEqual(" ".join(lines), "a b c d")


class NarrationTests(unittest.TestCase):
    def test_word_grid_is_monotonic(self):
        track = narration.build_track([narration.NarrationLine("one two three.", 0.0)])
        self.assertEqual(len(track.words), 4)
        starts = [word.start for word in track.words]
        self.assertEqual(starts, sorted(starts))
        self.assertGreater(track.words[-1].end, track.words[0].start)

    def test_punctuation_adds_pause(self):
        plain = narration.build_track([narration.NarrationLine("one two", 0.0)])
        punctuated = narration.build_track([narration.NarrationLine("one. two", 0.0)])
        self.assertEqual(plain.words[1].text, "two")
        self.assertEqual(punctuated.words[2].text, "two")
        self.assertGreater(punctuated.words[2].start, plain.words[1].start)

    def test_fit_track_spans_window(self):
        track = narration.fit_track(narration.build_track([narration.NarrationLine("a b c d e", 0.0)]), 1.0, 3.0)
        self.assertAlmostEqual(track.words[0].start, 1.0, places=6)
        self.assertAlmostEqual(track.words[-1].end, 3.0, places=6)


class AudioTests(unittest.TestCase):
    def test_render_is_deterministic(self):
        first = audio.render_cue(audio.Cue("whoosh", 0.2, 0.3, params={"seed": 5}))
        second = audio.render_cue(audio.Cue("whoosh", 0.2, 0.3, params={"seed": 5}))
        self.assertTrue(np.allclose(first, second))

    def test_stereo_shape_and_gain(self):
        bus = audio.mix([audio.Cue("ping", 0.0, 0.2, gain=0.5)], 0.5)
        self.assertEqual(bus.shape, (24000, 2))
        self.assertGreater(float(np.abs(bus).max()), 0.0)

    def test_unknown_cue_raises(self):
        with self.assertRaises(ValueError):
            audio.render_cue(audio.Cue("nope", 0.0, 0.1))


class SceneTests(unittest.TestCase):
    def test_render_produces_rgb_frame(self):
        film_scene = scene.Scene(width=96, height=54, supersample=1.0, haze=(0.0, 0.0, 0.0))
        film_scene.add(layers.VectorLayer("bg", 0.0, draw=lambda d, t: d.rectangle([0, 0, 95, 53], fill=(12, 20, 34, 255))))
        frame = film_scene.render(0.0)
        self.assertEqual(frame.mode, "RGB")
        self.assertEqual(frame.size, (96, 54))

    def test_overlay_draws_on_top(self):
        film_scene = scene.Scene(width=96, height=54, supersample=1.0, haze=(0.0, 0.0, 0.0))

        def overlay(draw, t, scale):
            draw.rectangle([0, 0, 5, 5], fill=(255, 255, 255))

        film_scene.overlay = overlay
        frame = film_scene.render(0.0)
        self.assertEqual(frame.getpixel((2, 2)), (255, 255, 255))

    def test_camera_clamped_view_has_no_transparent_edges(self):
        film_scene = scene.Scene(width=96, height=54, supersample=1.0, haze=(0.0, 0.0, 0.0))
        film_scene.add(layers.VectorLayer("bg", 0.0, draw=lambda d, t: d.rectangle([0, 0, 95, 53], fill=(12, 20, 34, 255))))
        film_scene.move(0.0, 10, 10, zoom=1.4)
        world = film_scene.render_world(0.0)
        alpha = np.asarray(world)[:, :, 3]
        self.assertGreater(float(alpha[:, 0].mean()), 0.0)
        self.assertGreater(float(alpha[-1, :].mean()), 0.0)


if __name__ == "__main__":
    unittest.main()
