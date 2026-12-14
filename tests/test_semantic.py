"""The word-locked engine: classification, alignment and one composed frame."""
import unittest

import numpy as np

from video_engine.semantic import frame as F
from video_engine.semantic import render as R
from video_engine.semantic.align import Word, align


class ClassifyTest(unittest.TestCase):
    def test_sentence_types(self):
        self.assertEqual(R.classify("من تسعة وتمانين لتلاتة وتسعين خمسة وعشرين ألف كولومبي ماتوا"), "chronology")
        self.assertEqual(R.classify("الكوكايين كان يمشي جوا من ميدلين لفلوريدا"), "place")
        # money has no shot of its own yet: without a place or two dates it is a number
        self.assertEqual(R.classify("رشاوي لميّة من السياسيين والشرطة"), "number")

    def test_numbers_are_read_not_invented(self):
        self.assertEqual(R.number_in("فوربس سنة 1989 سابع أغنى راجل"), 1989)
        self.assertEqual(R.number_in("خمسطعشر طن في الشهر"), 15)
        self.assertIsNone(R.number_in("دولة جوه الدولة"))


class AlignTest(unittest.TestCase):
    def test_boundaries_are_monotonic_and_cover_the_clip(self):
        rate = 16000
        t = np.arange(rate * 3) / rate
        signal = np.sin(2 * np.pi * 220 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 3 * t)))
        result = align(signal, rate, "واحد اثنين تلاتة".split())
        self.assertEqual(len(result.words), 3)
        self.assertAlmostEqual(result.words[0].start, 0.0, places=2)
        self.assertAlmostEqual(result.words[-1].end, 3.0, delta=0.05)
        starts = [word.start for word in result.words]
        self.assertEqual(starts, sorted(starts))
        self.assertTrue(all(word.span > 0.05 for word in result.words))
        self.assertTrue(0.0 <= result.confidence <= 1.0)


class FrameTest(unittest.TestCase):
    def test_a_frame_draws_the_words_that_have_been_said(self):
        words = [Word("فوربس", 0.0, 0.5, 0), Word("سنة", 0.5, 0.9, 1),
                 Word("تسعة", 0.9, 1.4, 2), Word("وتمانين", 1.4, 2.1, 3)]
        scene = R.Scene(index=0, total=1, key="number", sentence="فوربس سنة تسعة وتمانين",
                        words=words, seconds=2.1, target=89)
        R.layout(scene, 640, 360)
        self.assertEqual(len(scene.length[0][0]) + sum(len(line) for line, _ in scene.length[1:]), 4)
        plate = R.plate_for(640, 360, seed=3)
        early = F.draw_scene(scene, 0.2, plate, 640, 360)
        late = F.draw_scene(scene, 2.0, plate, 640, 360)
        self.assertEqual(late.size, (640, 360))
        self.assertGreater(np.abs(np.asarray(late, dtype=int) - np.asarray(early, dtype=int)).mean(), 1.0)
        finished = F.finish(late, 12)
        self.assertEqual(finished.shape, (360, 640, 3))


if __name__ == "__main__":
    unittest.main()
