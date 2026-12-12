"""Word-level timing model for narration and caption tracks.

The engine has no speech backend in this environment, so narration timing is
authored rather than measured. This module turns a script into an explicit,
auditable word grid: every word gets its own start and end time, punctuation
gets a pause, and the whole line can be fitted to a target duration. Scene
elements are then bound to word indices (``packets`` -> the words "burst" and
"packets"), which is what makes the picture and the voice -- or the caption
track standing in for it -- change on the same frame.

The heuristic is deliberately simple and reproducible: syllable-like vowel
groups drive duration, punctuation drives rests. It is a *timing model*, not a
claim about anyone's delivery.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Iterable, Sequence

_TOKEN = re.compile(r"[A-Za-z0-9'’\-]+|[^\sA-Za-z0-9]", re.UNICODE)
_VOWELS = "aeiouyàáâäãåèéêëìíîïòóôöõùúûüýÿæœ"


def _syllables(word: str) -> int:
    letters = [char for char in word.lower() if char.isalpha()]
    if not letters:
        return 0
    groups = 0
    previous_vowel = False
    for char in letters:
        vowel = char in _VOWELS
        if vowel and not previous_vowel:
            groups += 1
        previous_vowel = vowel
    if letters and letters[-1] in "ed" and groups > 1 and not letters[-1] == "e":
        groups -= 1
    return max(1, groups)


@dataclass
class WordTiming:
    index: int
    text: str
    line: int
    start: float
    end: float
    syllables: int


@dataclass
class NarrationLine:
    text: str
    start: float
    pause_after: float = 0.35


@dataclass
class NarrationTrack:
    lines: list[NarrationLine] = field(default_factory=list)
    words: list[WordTiming] = field(default_factory=list)
    rate_scale: float = 1.0

    def __len__(self) -> int:
        return len(self.words)

    def word_at(self, t: float) -> int | None:
        """Index of the highlighted word at time ``t`` (or None between lines)."""
        for word in self.words:
            if word.start <= t < word.end:
                return word.index
        return None

    def line_at(self, t: float) -> int | None:
        for line_index, line in enumerate(self.lines):
            if line.start <= t:
                return line_index
        return None

    def text_at(self, t: float) -> str:
        """The words spoken so far (used for cumulative caption rendering)."""
        spoken = [word.text for word in self.words if word.end <= t + 1e-9]
        return " ".join(spoken)


def _punctuation_pause(token: str) -> float:
    stripped = token.strip()
    if stripped in {".", "!", "?"}:
        return 0.42
    if stripped in {":", ";", "—", "–"}:
        return 0.30
    if stripped == ",":
        return 0.18
    if stripped == "...":
        return 0.34
    return 0.0


def build_track(
    lines: Sequence[NarrationLine],
    *,
    base_word: float = 0.085,
    per_syllable: float = 0.165,
    rate_scale: float = 1.0,
) -> NarrationTrack:
    """Lay out words sequentially, honouring punctuation and line pauses."""
    track = NarrationTrack(lines=list(lines), rate_scale=rate_scale)
    clock = 0.0
    for line_index, line in enumerate(lines):
        if line_index == 0:
            clock = line.start
        else:
            clock = max(clock, line.start)
        for token in _TOKEN.findall(line.text):
            duration = (base_word + per_syllable * _syllables(token)) / rate_scale
            pause = _punctuation_pause(token) / rate_scale
            track.words.append(
                WordTiming(
                    index=len(track.words),
                    text=token,
                    line=line_index,
                    start=clock,
                    end=clock + duration,
                    syllables=_syllables(token),
                )
            )
            clock += duration + pause
        clock += line.pause_after
    return track


def fit_track(track: NarrationTrack, start: float, end: float) -> NarrationTrack:
    """Scale word durations (not the authored pauses) to span ``start..end``."""
    if not track.words:
        return track
    origin = track.words[0].start
    natural = track.words[-1].end - origin
    target = end - start
    if natural <= 0 or target <= 0:
        return track
    scale = target / natural
    for word in track.words:
        word.start = start + (word.start - origin) * scale
        word.end = start + (word.end - origin) * scale
    track.rate_scale = scale
    return track


def words_in_range(track: NarrationTrack, start: float, end: float) -> list[WordTiming]:
    return [word for word in track.words if word.start < end and word.end > start]
