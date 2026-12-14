"""The junction compiler must choose transitions from evidence, not by taste."""
from __future__ import annotations

import unittest

import numpy as np

from video_engine.sequence import edit
from video_engine.sequence.edit import (ShotRender, assemble, boundary_features,
                                        choose_transition, render_transition)


def _frame(height: int = 90, width: int = 160, fill: int = 18) -> np.ndarray:
    return np.full((height, width, 3), fill, dtype=np.uint8)


def _with_disc(centre=(0.5, 0.5), radius=10, fill=18, disc=220, height=90, width=160) -> np.ndarray:
    frame = _frame(height, width, fill)
    yy, xx = np.mgrid[0:height, 0:width]
    mask = np.hypot(xx - centre[0] * (width - 1), yy - centre[1] * (height - 1)) <= radius
    frame[mask] = disc
    return frame


def _shot(name: str, frames, world: str = "w1") -> ShotRender:
    return ShotRender(name=name, frames=frames, fps=24, world=world)


class SubjectContinuityTests(unittest.TestCase):
    def test_same_subject_in_the_same_place_becomes_an_iris(self) -> None:
        # the two shots must not be *the same frame*, or the correct answer is a cut
        a = _shot("a", [_with_disc((0.45, 0.5), 14, fill=18) for _ in range(3)])
        b = _shot("b", [_with_disc((0.47, 0.51), 16, fill=40) for _ in range(3)])
        transition = choose_transition(boundary_features(a, b))
        self.assertEqual(transition.kind, "match_shape")
        self.assertEqual(transition.reason["rule"], "subject continuity")

    def test_a_flat_frame_has_no_subject_to_carry(self) -> None:
        a = _shot("a", [_frame() for _ in range(3)])
        b = _shot("b", [_frame() for _ in range(3)])
        self.assertEqual(choose_transition(boundary_features(a, b)).kind, "cut")


class MotionTests(unittest.TestCase):
    def test_a_shared_screen_direction_becomes_a_whip(self) -> None:
        frames_a = [_with_disc((0.30 + 0.06 * i, 0.5), 12) for i in range(4)]
        frames_b = [_with_disc((0.35 + 0.06 * i, 0.5), 12) for i in range(4)]
        transition = choose_transition(boundary_features(_shot("a", frames_a), _shot("b", frames_b)))
        self.assertIn(transition.kind, {"whip"})
        self.assertEqual(transition.reason["rule"], "aligned motion")

    def test_opposing_motion_does_not_become_a_whip(self) -> None:
        frames_a = [_with_disc((0.30 + 0.06 * i, 0.5), 12) for i in range(4)]
        frames_b = [_with_disc((0.70 - 0.06 * i, 0.5), 12) for i in range(4)]
        self.assertNotEqual(choose_transition(boundary_features(_shot("a", frames_a), _shot("b", frames_b))).kind,
                            "whip")


class ScaleTests(unittest.TestCase):
    def test_a_big_scale_jump_becomes_a_zoom(self) -> None:
        a = _shot("a", [_with_disc((0.5, 0.5), 6) for _ in range(3)])
        b = _shot("b", [_with_disc((0.5, 0.5), 26) for _ in range(3)])
        transition = choose_transition(boundary_features(a, b))
        self.assertEqual(transition.kind, "zoom")
        self.assertIn(transition.reason["direction"], {"in", "out"})


class SubjectScaleTests(unittest.TestCase):
    """A big, close subject is still a subject: the first version rejected it."""

    def test_a_frame_filling_subject_is_detected(self) -> None:
        frame = _with_disc((0.5, 0.55), 34, fill=25, disc=240, height=90, width=160)
        cx, cy, radius, confidence = edit._subject(frame)
        self.assertGreater(radius, 0.1)
        self.assertGreater(confidence, 0.2)

    def test_a_wide_shot_and_its_close_up_read_as_a_scale_jump(self) -> None:
        a = _shot("wide", [_with_disc((0.45, 0.55), 8) for _ in range(3)])
        b = _shot("close", [_with_disc((0.5, 0.55), 32) for _ in range(3)])
        transition = choose_transition(boundary_features(a, b))
        self.assertEqual(transition.kind, "zoom")
        self.assertEqual(transition.reason["direction"], "in")


class WorldChangeTests(unittest.TestCase):
    def test_a_new_world_with_a_new_exposure_dips_through_light(self) -> None:
        a = _shot("a", [_frame(fill=12) for _ in range(3)], world="night")
        b = _shot("b", [_frame(fill=105) for _ in range(3)], world="day")
        transition = choose_transition(boundary_features(a, b))
        self.assertEqual(transition.kind, "dip")

    def test_the_same_world_never_dips(self) -> None:
        a = _shot("a", [_frame(fill=12) for _ in range(3)], world="night")
        b = _shot("b", [_frame(fill=105) for _ in range(3)], world="night")
        self.assertNotEqual(choose_transition(boundary_features(a, b)).kind, "dip")


class RepeatTests(unittest.TestCase):
    def test_the_same_transition_twice_in_a_row_is_avoided(self) -> None:
        a = _shot("a", [_with_disc((0.45, 0.5), 14, fill=18) for _ in range(3)])
        b = _shot("b", [_with_disc((0.46, 0.5), 15, fill=38) for _ in range(3)])
        features = boundary_features(a, b)
        first = choose_transition(features)
        second = choose_transition(features, previous=first.kind)
        self.assertEqual(first.kind, "match_shape")
        self.assertNotEqual(second.kind, "match_shape")
        self.assertTrue(second.reason.get("repeat_avoidance"))
        self.assertIn("avoid", second.reason["rule"])


class RenderingTests(unittest.TestCase):
    def test_every_transition_returns_usable_frames(self) -> None:
        start = _with_disc((0.4, 0.5), 12)
        end = _with_disc((0.6, 0.5), 14, fill=60)
        cases = [
            ("cut", 0, {}),
            ("whip", 6, {"motion_b": [0.3, 0.0]}),
            ("zoom", 8, {"direction": "in"}),
            ("match_shape", 8, {"centre": [0.5, 0.5]}),
            ("dip", 10, {}),
        ]
        for kind, count, reason in cases:
            frames = render_transition(start, end, type("T", (), {"kind": kind, "frames": count,
                                                                  "reason": reason})())
            self.assertEqual(len(frames), count, kind)
            for frame in frames:
                self.assertEqual(frame.shape, start.shape, kind)
                self.assertEqual(frame.dtype, np.uint8, kind)
                self.assertGreater(float(frame.max()), 0.0, f"{kind} produced a black bridge")

    def test_assemble_keeps_shot_content_and_records_the_junction(self) -> None:
        a = _shot("a", [_with_disc((0.45, 0.5), 14) for _ in range(4)])
        b = _shot("b", [_with_disc((0.46, 0.5), 15) for _ in range(4)])
        film = assemble([a, b])
        self.assertEqual(len(film.junctions), 1)
        self.assertEqual(film.junctions[0]["from"], "a")
        self.assertIn("reason", film.junctions[0])
        self.assertGreaterEqual(len(film.frames), 8)
        self.assertAlmostEqual(film.seconds, len(film.frames) / 24)


if __name__ == "__main__":
    unittest.main()
