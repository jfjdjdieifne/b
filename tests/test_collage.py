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
