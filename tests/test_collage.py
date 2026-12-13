"""The collage board must be deterministic, layered and physical."""
from __future__ import annotations

import unittest

import numpy as np

from video_engine.collage.board import Board, Camera, Element, damped_settle, ease_out_back


class CollageTests(unittest.TestCase):
    def board(self) -> Board:
        board = Board(160, 90, seed=5)
        board.add(Element("paper", (128, 72), 0.0, 0.1, depth=0.1, params={"w": 300, "h": 180}))
        board.add(Element("card", (128, 72), 0.2, 0.5, depth=0.9,
                          params={"text": "TEST", "size": 10, "from": "left"}))
        return board

    def test_an_element_is_invisible_before_it_enters(self) -> None:
        board = self.board()
        empty = board.render(0.05, Camera())
        later = board.render(0.9, Camera())
        self.assertLess(float(np.asarray(empty).std()), float(np.asarray(later).std()) + 1e-6)
        self.assertGreater(float(np.asarray(later).std()), 1.0)

    def test_die_at_removes_a_paper_again(self) -> None:
        board = self.board()
        board.elements[1].die_at = 1.0
        self.assertFalse(board.elements[1].alive(1.2))
        self.assertTrue(board.elements[1].alive(0.8))

    def test_rendering_is_deterministic(self) -> None:
        first = self.board().render(0.7, Camera())
        second = self.board().render(0.7, Camera())
        self.assertTrue(np.array_equal(first, second))

    def test_camera_zoom_changes_the_crop(self) -> None:
        board = self.board()
        wide = board.render(0.9, Camera(zoom=1.0))
        close = board.render(0.9, Camera(zoom=1.8))
        self.assertFalse(np.array_equal(wide, close))

    def test_easings_land_on_their_endpoints(self) -> None:
        self.assertAlmostEqual(ease_out_back(1.0), 1.0, places=6)
        self.assertAlmostEqual(damped_settle(1.0), 1.0, places=6)
        self.assertLess(abs(damped_settle(0.0)), 1e-6)


if __name__ == "__main__":
    unittest.main()


class EvidenceWallTest(unittest.TestCase):
    """Threads, censorship bars, a photographic wall and the print finish."""

    def test_wall_string_and_redaction_render(self):
        import numpy as np
        from video_engine.collage.board import Board, Camera, Element, print_finish

        board = Board(160, 90, seed=5)
        board.add(Element("wall", (128, 72), 0.0, 0.2, depth=0.1,
                          params={"path": "image-search/crops/bill_1.jpg", "w": 300, "h": 170}))
        board.add(Element("string", (0, 0), 0.2, 0.8, depth=0.99,
                          params={"a": (40, 30), "b": (110, 60), "sag": 8}))
        board.add(Element("redaction", (80, 60), 0.6, 0.4, depth=1.0, params={"w": 40, "h": 6}))
        late = board.render(1.0, Camera())
        early = board.render(0.0, Camera())
        self.assertGreater(float(np.abs(late.astype(int) - early.astype(int)).mean()), 2.0)

        finished = print_finish(late, seed=3)
        self.assertEqual(finished.shape, late.shape)
        self.assertNotEqual(int(finished.sum()), int(late.sum()))

    def test_strings_are_drawn_between_their_pins(self):
        import numpy as np
        from video_engine.collage.board import Board, Camera, Element

        board = Board(160, 90, seed=5)
        board.add(Element("string", (0, 0), 0.0, 0.1, depth=1.0,
                          params={"a": (30, 40), "b": (130, 40), "sag": 10}))
        frame = board.render(1.0, Camera())
        row = frame[40, 20:140].astype(int).sum(axis=1)
        self.assertLess(row.min(), 660)  # something dark crossed the middle of the frame
