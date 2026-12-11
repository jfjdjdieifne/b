import os
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from video_engine.adapters.ffmpeg import FFmpegAdapter, concat_entries


class ConcatEntriesTests(unittest.TestCase):
    def test_every_entry_is_newline_terminated(self):
        listing = concat_entries(["/a/one.mp4", "/a/two.mp4"])
        self.assertEqual(listing, "file '/a/one.mp4'\nfile '/a/two.mp4'\n")
        self.assertNotIn("\\n", listing)  # regression: a literal backslash-n broke the demuxer

    def test_single_quote_in_path_is_escaped_for_the_demuxer(self):
        listing = concat_entries(["/a/it's.mp4"])
        self.assertEqual(listing, "file '/a/it'\\''s.mp4'\n")

    def test_assemble_writes_a_real_newline_separated_listing(self):
        captured = {}

        def fake_run(argv, timeout=3600):
            listing = [arg for arg in argv if arg.endswith(".txt")][0]
            captured["content"] = Path(listing).read_bytes()
            captured["argv"] = argv
            return {"argv": argv, "returncode": 0}

        with tempfile.TemporaryDirectory() as directory:
            first = os.path.join(directory, "1.mp4")
            second = os.path.join(directory, "2.mp4")
            for path in (first, second):
                Path(path).write_bytes(b"x")
            with patch("video_engine.adapters.ffmpeg.run_tool", fake_run):
                FFmpegAdapter().assemble([first, second], os.path.join(directory, "out.mp4"))
        content = captured["content"]
        self.assertEqual(content.count(b"\n"), 2)
        self.assertNotIn(b"\\n", content)
        self.assertEqual(captured["argv"][:5], ["ffmpeg", "-hide_banner", "-y", "-f", "concat"])


if __name__ == "__main__":
    unittest.main()
