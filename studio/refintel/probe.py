"""
probe.py — reading a video without trusting it.

Everything downstream (features, cuts, camera, audio) starts here: exact frame
rate, exact duration, and two decoders that stream rather than load.

Only ffmpeg is assumed (imageio-ffmpeg ships one). No OpenCV, no moviepy.
"""
from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import numpy as np

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:                                        # pragma: no cover
    FFMPEG = "ffmpeg"


def _run(args, **kw):
    return subprocess.run(args, capture_output=True, **kw)


@dataclass
class Media:
    path: str
    width: int
    height: int
    fps: float
    duration: float
    has_audio: bool
    video_codec: str = ""
    audio_channels: int = 0
    audio_rate: int = 0

    @property
    def nframes(self) -> int:
        return int(round(self.duration * self.fps))

    def as_dict(self):
        return self.__dict__ | {"nframes": self.nframes}


_DUR = re.compile(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)")
_VID = re.compile(r"Stream #\d+:\d+.*?Video: (\w+).*?(\d{2,5})x(\d{2,5}).*?(\d+(?:\.\d+)?) fps")
_AUD = re.compile(r"Stream #\d+:\d+.*?Audio: (\w+).*?, (\d+) Hz, (\w+)")


def probe(path) -> Media:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(p)
    r = _run([FFMPEG, "-hide_banner", "-i", str(p)])
    txt = r.stderr.decode("utf-8", "replace")
    m = _DUR.search(txt)
    if not m:
        raise ValueError(f"cannot read duration: {p}")
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    v = _VID.search(txt)
    if not v:
        raise ValueError(f"no video stream: {p}")
    w, h = int(v.group(2)), int(v.group(3))
    fps = float(v.group(4)) if v.group(4) else 25.0
    a = _AUD.search(txt)
    chans = {"mono": 1, "stereo": 2}.get(a.group(3), 2) if a else 0
    return Media(str(p), w, h, fps, dur, bool(a), v.group(1),
                 chans, int(a.group(2)) if a else 0)


def iter_frames(media: Media, fps: float, width: int, height: int,
                start: float = 0.0, end: float | None = None):
    """Yield (t, rgb uint8 HxWx3) at `fps`, downscaled to width x height."""
    end = media.duration if end is None else end
    vf = (f"fps={fps},scale={width}:{height}:flags=area")
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-ss", f"{max(0, start):.3f}",
           "-i", media.path]
    if end is not None and end < media.duration:
        cmd += ["-t", f"{max(0.02, end - start):.3f}"]
    cmd += ["-vf", vf, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n = width * height * 3
    i = 0
    try:
        while True:
            buf = proc.stdout.read(n)
            if not buf or len(buf) < n:
                break
            yield start + i / fps, np.frombuffer(buf, np.uint8).reshape(height, width, 3)
            i += 1
    finally:
        proc.stdout.close()
        proc.kill()


def decode_audio(media: Media, sr: int = 16000) -> np.ndarray:
    """Mono float32 in [-1, 1]."""
    if not media.has_audio:
        return np.zeros(int(media.duration * sr), dtype=np.float32)
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-i", media.path,
           "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    r = _run(cmd)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()
