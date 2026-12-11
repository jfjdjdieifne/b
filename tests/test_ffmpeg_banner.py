import unittest
from unittest.mock import patch

from video_engine.adapters.ffmpeg import _parse_banner
from video_engine.qc import inspect_delivery


BANNER = """Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'out.mp4':
  Metadata:
    major_brand     : isom
  Duration: 00:00:04.00, start: 0.000000, bitrate: 216 kb/s
  Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(tv, bt709), 1280x720 [SAR 1:1 DAR 16:9], 200 kb/s, 24 fps, 24 tbr, 12288 tbn (default)
  Stream #0:1[0x1](und): Audio: aac (LC) (mp4a / 0x6134706D), 44100 Hz, stereo, fltp, 128 kb/s (default)
At least one output file must be specified
"""


class BannerParsingTests(unittest.TestCase):
    def test_extracts_streams_and_duration(self):
        info = _parse_banner(BANNER)
        self.assertEqual(info["format"]["duration"], "4.000")
        video, audio = info["streams"]
        self.assertEqual((video["codec_type"], video["width"], video["height"]), ("video", 1280, 720))
        self.assertEqual(video["avg_frame_rate"], "24/1")
        self.assertEqual((audio["codec_type"], audio["channels"], audio["sample_rate"]), ("audio", 2, "44100"))

    def test_empty_banner_does_not_invent_streams(self):
        info = _parse_banner("no media here")
        self.assertEqual(info["streams"], [])
        self.assertIsNone(info["format"]["duration"])


class FallbackInspectionTests(unittest.TestCase):
    def test_qc_accepts_a_banner_report(self):
        with patch("video_engine.qc.FFmpegAdapter.inspect", return_value={**_parse_banner(BANNER), "source": "ffmpeg-banner"}):
            result = inspect_delivery("out.mp4", expected_width=1280, expected_height=720, expected_fps=24)
        self.assertEqual(result["status"], "pass", result["findings"])


if __name__ == "__main__":
    unittest.main()
