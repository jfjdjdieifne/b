import unittest
from unittest.mock import patch

from video_engine.qc import _parse_rate, inspect_delivery


def info(video=True, audio=True, rate="24/1", duration="10.0"):
    streams = []
    if video:
        streams.append({"codec_type": "video", "width": 1920, "height": 1080, "avg_frame_rate": rate})
    if audio:
        streams.append({"codec_type": "audio", "channels": 2})
    return {"streams": streams, "format": {"duration": duration}}


class RateParsingTests(unittest.TestCase):
    def test_parses_rational_rate(self):
        self.assertEqual(_parse_rate("30000/1001"), 30000 / 1001)

    def test_unknown_rates_are_none_not_zero(self):
        for value in ("N/A", "0/0", "", None, "abc"):
            self.assertIsNone(_parse_rate(value), value)


class DeliveryInspectionTests(unittest.TestCase):
    def check(self, payload, **kwargs):
        with patch("video_engine.qc.FFmpegAdapter.inspect", return_value=payload):
            return inspect_delivery("out.mp4", **kwargs)

    def test_pass_on_expected_delivery(self):
        result = self.check(info(), expected_width=1920, expected_height=1080, expected_fps=24)
        self.assertEqual(result["status"], "pass", result["findings"])

    def test_reports_missing_streams(self):
        result = self.check(info(video=False, audio=False))
        self.assertEqual(result["status"], "fail")
        self.assertTrue(any("missing video" in finding for finding in result["findings"]))
        self.assertTrue(any("missing audio" in finding for finding in result["findings"]))

    def test_unreadable_frame_rate_is_a_finding_not_a_pass(self):
        result = self.check(info(rate="N/A"), expected_fps=24)
        self.assertEqual(result["status"], "fail")
        self.assertTrue(any("frame rate" in finding for finding in result["findings"]))

    def test_unreadable_duration_is_a_finding(self):
        result = self.check(info(duration="N/A"))
        self.assertTrue(any("duration" in finding for finding in result["findings"]))

    def test_never_claims_visual_review(self):
        result = self.check(info())
        self.assertIn("metadata only", result["review_limit"])


if __name__ == "__main__":
    unittest.main()
