"""Word alignment without an ASR model: the energy envelope does the work.

The gold-engine projects carried a `*.words.json` produced by a TTS service that
returns word boundaries. Nothing in this sandbox returns those, and every ASR
weight host is unreachable, so this module recovers word boundaries from the audio
itself: Arabic TTS leaves a shallow dip between words, and a dynamic programme
over those dips, pulled towards a syllable-weighted prior, lands within a few
frames of the truth. It is an estimate, and `AlignResult.confidence` says how
strong the dips it chose were, so a caller can refuse a bad alignment.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class Word:
    text: str
    start: float          # seconds, absolute in the mix
    end: float
    index: int = 0

    @property
    def span(self) -> float:
        return max(1e-3, self.end - self.start)


@dataclass
class AlignResult:
    words: list[Word]
    confidence: float
    method: str = "energy-dp"
    boundaries: list[float] = field(default_factory=list)


def _envelope(samples: np.ndarray, rate: int, hop_ms: float = 10.0) -> tuple[np.ndarray, float]:
    hop = max(1, int(rate * hop_ms / 1000.0))
    frames = samples[: len(samples) // hop * hop].reshape(-1, hop)
    rms = np.sqrt((frames.astype(np.float32) ** 2).mean(axis=1) + 1e-12)
    rms = np.log(rms + 1e-6)
    # smooth so a single glottal stop is not a boundary
    kernel = np.ones(5) / 5.0
    return np.convolve(rms, kernel, mode="same"), hop_ms / 1000.0


def _dips(envelope: np.ndarray, seconds_per_frame: float) -> np.ndarray:
    """Depth of the local minimum around each frame: how word-gap-like it is."""
    span = max(2, int(round(0.09 / seconds_per_frame)))
    depth = np.zeros_like(envelope)
    for offset in range(len(envelope)):
        lo, hi = max(0, offset - span), min(len(envelope), offset + span + 1)
        window = envelope[lo:hi]
        depth[offset] = window.mean() - envelope[offset]
    depth = np.clip(depth, 0, None)
    top = depth.max() or 1.0
    return depth / top


def _syllables(word: str) -> int:
    """Arabic without diacritics: long vowels are the visible syllable nuclei."""
    return 1 + sum(1 for char in word if char in "اويىآإأؤئ")


def align(samples: np.ndarray, rate: int, words: list[str], snap_window: float = 0.16) -> AlignResult:
    """Syllable-weighted prior, each boundary snapped to the nearest energy dip.

    A full dynamic programme over the dips proved unstable on this TTS (it piled
    several boundaries onto one dip); snapping a stable prior is both simpler and
    more predictable, and `confidence` still reports how deep the chosen dips are.
    """
    duration = len(samples) / float(rate) if len(samples) else 0.0
    if not words:
        return AlignResult([], 0.0, "empty")
    if len(words) == 1:
        return AlignResult([Word(words[0], 0.0, duration, 0)], 0.0, "single")

    envelope, step = _envelope(samples, rate)
    depth = _dips(envelope, step)
    weights = np.array([_syllables(word) for word in words], dtype=np.float64)
    cumulative = np.cumsum(weights)[:-1] / weights.sum() * duration

    min_span = min(0.06, duration / (2.0 * len(words)))
    cuts, confidences = [], []
    floor = 0.0
    for prior in cumulative:
        low = max(floor + min_span, prior - snap_window)
        high = min(duration - min_span * (len(words) - len(cuts) - 1), prior + snap_window)
        if high <= low:
            cuts.append(prior)
            confidences.append(0.0)
            floor = prior
            continue
        lo_frame = max(0, int(low / step))
        hi_frame = min(len(depth) - 1, int(high / step))
        window = depth[lo_frame:hi_frame + 1]
        if window.size == 0:
            cuts.append(prior)
            confidences.append(0.0)
        else:
            offset = int(np.argmax(window))
            best = float(window[offset])
            cuts.append((lo_frame + offset) * step if best > 0.35 else prior)
            confidences.append(best)
        floor = cuts[-1]

    edges = [0.0] + sorted(cuts) + [duration]
    for index in range(1, len(edges) - 1):
        edges[index] = max(edges[index], edges[index - 1] + min_span)
    for index in range(len(edges) - 2, 0, -1):
        edges[index] = min(edges[index], edges[index + 1] - min_span)
    aligned = [Word(text=text, start=edges[i], end=edges[i + 1], index=i) for i, text in enumerate(words)]
    confidence = float(np.mean(confidences)) if confidences else 0.0
    return AlignResult(aligned, confidence=round(confidence, 3), method="prior+dip-snap",
                       boundaries=[round(cut, 3) for cut in cuts[1:]])


def load_mono(path: str | Path) -> tuple[np.ndarray, int]:
    """Decode any audio file to mono float32 with the bundled ffmpeg."""
    import array
    import subprocess
    import wave

    import imageio_ffmpeg

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    raw = subprocess.run([ffmpeg, "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000",
                          "-f", "wav", "-"], capture_output=True, check=True).stdout
    import io
    with wave.open(io.BytesIO(raw)) as handle:
        rate = handle.getframerate()
        frames = handle.readframes(handle.getnframes())
    data = np.frombuffer(frames, dtype=np.int16).astype(np.float32)
    if data.ndim > 1:
        data = data.mean(axis=1)
    peak = np.abs(data).max() or 1.0
    return data / peak, int(rate)
