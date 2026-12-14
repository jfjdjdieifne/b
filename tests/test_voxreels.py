"""The vox-styled-reels port: constants, shaping, timing and one drawn card."""
import unittest

import numpy as np

from video_engine.voxreels import card as C
from video_engine.voxreels import overlay as O
from video_engine.voxreels import theme as T


class ThemeTest(unittest.TestCase):
    def test_constants_are_the_repository_values(self):
        self.assertEqual(T.COLORS["bg"], (245, 242, 232))
        self.assertEqual(T.COLORS["marker"], (200, 48, 42))
        self.assertEqual(T.COLORS["answer_bg"], (232, 192, 24))
        self.assertEqual(T.GRAIN["opacity"], 0.06)
        self.assertEqual(T.PAPER["opacity"], 0.06)
        self.assertEqual(T.VIGNETTE["opacity"], 0.18)
        self.assertEqual(T.CAMERA["push_in_scale"], 1.015)
        self.assertEqual(T.FPS, 30)


class ShapingTest(unittest.TestCase):
    def test_arabic_is_shaped_and_ordered(self):
        shaped = O.display_text("بابلو إسكوبار")
        self.assertNotEqual(shaped, "بابلو إسكوبار")
        self.assertTrue(any("\ufe70" <= char <= "\ufeff" for char in shaped))

    def test_wrap_keeps_every_word(self):
        face = O.font(40, 800)
        words = "من ميدلين لفلوريدا خمسطعشر طن في الشهر".split()
        lines = O.wrap_words(words, face, 200, 8)
        self.assertEqual([word for line in lines for word in line], words)
        self.assertGreater(len(lines), 1)


class TimingTest(unittest.TestCase):
    def test_words_are_monotonic_and_fill_the_card(self):
        card = C.Card(id="t", main="m", section="s", topic="t", author="a",
                      title="فوربس ١٩٨٩", answer="سابع أغنى راجل في العالم", seconds=6.0)
        card.time_words()
        starts = [word.start for word in card.words]
        self.assertEqual(starts, sorted(starts))
        self.assertLess(starts[-1], 6000)
        self.assertTrue(all(word.segment in (0, 1) for word in card.words))


class DrawTest(unittest.TestCase):
    def test_a_card_is_drawn_and_finished(self):
        scale = T.Scale(640, 360)
        plate = C.base_plate(640, 360, scale)
        card = C.Card(id="t", main="m", section="من ملفات ميدلين", topic="المال", author="الأرشيف",
                      title="فوربس ١٩٨٩", answer="سابع أغنى راجل في العالم",
                      captions=["من ميدلين."], marked=["فوربس"], seconds=6.0)
        card.time_words()
        empty = np.asarray(plate).astype(int)
        frame = C.draw_card(card, 4000.0, scale, 640, 360, 120, 0, 5, plate)
        self.assertGreater(np.abs(np.asarray(frame).astype(int) - empty).mean(), 1.5)
        finished = C.finish(frame, 120, 0.5)
        self.assertEqual(finished.shape, (360, 640, 3))
        self.assertNotEqual(int(finished.sum()), int(np.asarray(frame).sum()))


if __name__ == "__main__":
    unittest.main()
