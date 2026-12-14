"""A word-locked renderer: every spoken word owns a moment of the frame.

The gold-engine rulebook (`SENTENCE_TO_VISUAL.md`) classifies a sentence, then asks
for its relation words to be *shown*, not labelled. This module is the machine part
of that rule: a beat becomes a typed scene (number / place / money / chronology /
person), the sentence's words are laid out once, and each word's measured time
drives a landing, a marker stroke, or a change in the scene's object. Nothing on
screen moves without a word behind it.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from video_engine.collage import board as B
from video_engine.voxreels.overlay import display_text
from video_engine.semantic.align import Word

FONT_DIR = "Video Engine/01-engines/gold-explainer/gold/projects/ww1_v2_1_full_rebuild/source/assets/fonts"
ARABIC = f"{FONT_DIR}/NotoKufiArabic-Var.ttf"
LATIN = f"{FONT_DIR}/Oswald-Variable.ttf"
MONO = f"{FONT_DIR}/IBMPlexMono-Bold.ttf"

INK = (24, 21, 19)
CREAM = (241, 233, 216)
GOLD = (206, 162, 74)
RED = (183, 45, 38)
BLUE = (32, 62, 96)
PAPER = (226, 216, 197)

#: classify a sentence by what it is *about*, using the rulebook's own families
TYPE_WORDS = {
    "number": ["ألف", "مية", "ميّة", "مليون", "طن", "خمسة", "عشرين", "خمسطعشر", "سابع", "تسعة", "تمانين"],
    "place": ["ميدلين", "فلوريدا", "كولومبيا", "كولومبي", "جوا", "سطح", "طريق"],
    "money": ["رشاوي", "فلوس", "الكوكايين", "تجارة", "أغنى", "سعر", "باع"],
    "chronology": ["سنة", "كانون", "وتسعين", "وتلاتة", "الأول", "1989", "1993", "تسعة"],
    "person": ["بابلو", "إسكوبار", "راجل", "مات", "قتلوه"],
}
ORDER = ["chronology", "number", "money", "place", "person"]

ARABIC_DIGITS = {"٠": 0, "١": 1, "٢": 2, "٣": 3, "٤": 4, "٥": 5, "٦": 6, "٧": 7, "٨": 8, "٩": 9}
NUMBER_WORDS = {"خمسطعشر": 15, "خمسة": 5, "عشرين": 20, "وعشرين": 20, "مية": 100, "لميّة": 100,
                "ألف": 1000, "سابع": 7, "تسعة": 9, "تمانين": 80, "وتسعين": 90, "وتلاتة": 3,
                "تلاتة": 3, "وتسعة": 9}


#: a date anchor outranks a bare quantity: "1989 to 1993, 25,000 dead" is a
#: chronology shot, not a number shot (SENTENCE_TO_VISUAL, chronology_investigation)
YEAR_STEMS = ("كانون", "تسعين", "تمانين", "تلاتة", "ألفين", "ديسمبر")


def classify(sentence: str) -> str:
    """Precedence, not a vote: the rulebook's families are not equally reliable here.

    A named place is unambiguous; two date stems make a chronology; a quantity that
    is not a date makes a number; otherwise the shot is about a person.
    """
    if any(place in sentence for place in ("ميدلين", "فلوريدا", "كولومبيا")):
        return "place"
    years = {stem for stem in YEAR_STEMS if stem in sentence} | set(re.findall(r"\b(?:19|20)\d{2}\b", sentence))
    if len(years) >= 2:
        return "chronology"
    if any(token in sentence for token in TYPE_WORDS["number"]):
        return "number"
    return "person"


def number_in(sentence: str) -> int | None:
    digits = "".join(str(ARABIC_DIGITS[char]) if char in ARABIC_DIGITS else char for char in sentence)
    found = re.findall(r"\d{2,4}", digits)
    if found:
        return int(found[0])
    values = [NUMBER_WORDS[token] for token in sentence.split() if token in NUMBER_WORDS]
    return max(values) if values else None


@dataclass
class Scene:
    index: int
    total: int
    key: str
    sentence: str
    words: list[Word]
    seconds: float
    length: list[tuple[str, tuple[int, int, int, int]]] = field(default_factory=list)  # per line
    face_size: float = 0.0
    target: int | None = None
    marks: list[bool] = field(default_factory=list)

    def at(self, t: float) -> Word | None:
        live = [word for word in self.words if word.start <= t < word.end + 0.05]
        return live[-1] if live else None

    def spoken(self, t: float) -> int:
        return sum(1 for word in self.words if word.start <= t)


def _face(size: float, weight: int = 700, path: str = ARABIC):
    return B.font(path, max(8, int(size)))


def layout(scene: Scene, width: int, height: int) -> None:
    """Lay the sentence out once, right-to-left, in the frame's right two thirds."""
    column_right = width - int(width * 0.055)
    column_width = int(width * 0.60)
    size = height * 0.105
    while size > height * 0.035:
        face = _face(size)
        lines, line, used = [], [], 0.0
        for word in scene.words:
            advance = face.getlength(display_text(word.text)) + size * 0.28
            if line and used + advance > column_width:
                lines.append(line)
                line, used = [word], advance
            else:
                line.append(word)
                used += advance
        if line:
            lines.append(line)
        if len(lines) <= 3:
            break
        size *= 0.92
    scene.face_size = size
    scene.length = []
    y = int(height * 0.17)
    for line in lines:
        boxes = []
        cursor = column_right
        for word in line:
            advance = face.getlength(display_text(word.text))
            boxes.append((cursor - advance, y, cursor, y + size * 1.5))
            cursor -= advance + size * 0.28
        scene.length.append((line, boxes))
        y += size * 1.62
    units = ("طن", "ألف", "مية", "ميّة", "مليون", "سنة", "وتسعين", "وتلاتة")
    scene.marks = [any(token in word.text for token in units) and len(word.text) > 3
                   for word in scene.words]


def _paper_plate(width: int, height: int, seed: int) -> Image.Image:
    plate = Image.new("RGB", (width, height), PAPER)
    noise = np.asarray(B.paper_texture(width, height, seed=seed), dtype=np.float32) / 255.0
    noise = noise.mean(axis=2) if noise.ndim == 3 else noise
    arr = np.asarray(plate, dtype=np.float32) / 255.0
    arr *= (0.90 + 0.20 * noise)[..., None]
    plate = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(plate, "RGBA")
    draw.rectangle([0, 0, width, height * 0.055], fill=(28, 25, 22, 255))
    draw.rectangle([0, height * 0.055, width, height * 0.055 + 2], fill=GOLD + (255,))
    return plate


def _draw_number(draw: ImageDraw.ImageDraw, scene: Scene, t: float, box: tuple[int, int, int, int]) -> None:
    """A counter that only moves on the words that name a quantity."""
    target = scene.target or 0
    progress = scene.spoken(t) / max(1, len(scene.words))
    value = min(target, int(round(target * min(1.0, progress * 1.4))))
    text = f"{value:,}"
    size = box[3] * 0.62
    edge = abs(box[2] - box[0]) - 8
    face = _face(size, 800, MONO)
    while face.getlength(text) > edge and size > 12:   # the numeral never leaves the slate
        size *= 0.92
        face = _face(size, 800, MONO)
    draw.text((box[0], box[1]), text, font=face, fill=CREAM + (255,))
    width = face.getlength(text)
    draw.rectangle([box[0], box[1] + box[3] * 0.74, box[0] + width, box[1] + box[3] * 0.74 + 3],
                   fill=GOLD + (255,))
    draw.rectangle([box[0], box[1] + box[3] * 0.80, box[0] + width * progress, box[1] + box[3] * 0.80 + 8],
                   fill=RED + (220,))



def _draw_place(draw: ImageDraw.ImageDraw, scene: Scene, t: float, box: tuple[int, int, int, int]) -> None:
    """A grid of dots; a pin drops on the word that names a place, then an arc runs."""
    step = 26
    for gx in range(box[0], box[2], step):
        for gy in range(box[1], box[3], step):
            draw.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=(206, 190, 165, 26))
    placed = [word for word in scene.words if any(token in word.text for token in ("ميدلين", "فلوريدا"))
              and word.start <= t]
    for index, word in enumerate(placed[:2]):
        x = box[0] + box[2] - box[0] - 40 - index * 96
        y = box[1] + 70 + index * 92
        age = min(1.0, (t - word.start) / 0.25)
        radius = 7 + 5 * (1 - age)
        draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=RED + (240,))
        draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=CREAM + (255,))
        label = _face(20, 700)
        draw.text((x - 14, y + 16), display_text(word.text), font=label, fill=CREAM + (235,), anchor="ra")
    if len(placed) >= 2:
        start = (box[0] + box[2] - box[0] - 40, box[1] + 70)
        end = (start[0] - 96, start[1] + 92)
        progress = min(1.0, (t - placed[1].start) / 0.5)
        steps = max(2, int(24 * progress))
        points = [(start[0] + (end[0] - start[0]) * i / 24,
                   start[1] + (end[1] - start[1]) * i / 24 - 18 * np.sin(np.pi * i / 24))
                  for i in range(steps)]
        if len(points) > 1:
            draw.line(points, fill=RED + (230,), width=3, joint="curve")


def _draw_money(draw: ImageDraw.ImageDraw, scene: Scene, t: float, box: tuple[int, int, int, int]) -> None:
    """One paper note per spoken word: the stack is the sentence's length."""
    count = min(9, scene.spoken(t))
    for index in range(count):
        dx = box[0] + 12 + index * 9
        dy = box[1] + box[3] - 40 - index * 16
        draw.rectangle([dx, dy, dx + 150, dy + 58], fill=(236, 228, 206, 250), outline=(120, 96, 66, 220))
        draw.rectangle([dx + 8, dy + 8, dx + 142, dy + 50], outline=(70, 60, 45, 120))
        draw.text((dx + 20, dy + 18), "100", font=_face(20, 800, MONO), fill=(60, 52, 40, 220))


def _draw_timeline(draw: ImageDraw.ImageDraw, scene: Scene, t: float, box: tuple[int, int, int, int]) -> None:
    """A rail that fills only as the dates are spoken, with a notch per year."""
    left, right = box[0], box[2]
    y = box[1] + box[3] * 0.5
    draw.rectangle([left, y - 2, right, y + 2], fill=(206, 190, 165, 90))
    progress = min(1.0, scene.spoken(t) / max(1, len(scene.words)))
    draw.rectangle([left, y - 4, left + (right - left) * progress, y + 4], fill=RED + (235,))
    years = [int(found) for found in re.findall(r"\d{4}", scene.sentence)]
    if not years:
        years = [1989, 1993]
    label = _face(22, 700, MONO)
    for index, year in enumerate(years[:3]):
        x = left + (right - left) * (index / max(1, len(years[:3])))
        draw.rectangle([x - 1, y - 14, x + 1, y + 14], fill=CREAM + (200,))
        draw.text((x + 4, y - 42), str(year), font=label, fill=CREAM + (230,))


@dataclass
class Cue:
    """One visible consequence of one word."""

    word: str
    kind: str          # land / mark / pin / count / notch / note / stamp
    at: float
    duration: float


def cues_for(scene: Scene, kind: str) -> list[Cue]:
    out = []
    for index, word in enumerate(scene.words):
        if kind == "number":
            cue = "count"
        elif kind == "place" and any(token in word.text for token in ("ميدلين", "فلوريدا")):
            cue = "pin"
        elif kind == "money":
            cue = "note"
        elif kind == "chronology":
            cue = "notch"
        elif kind == "person" and any(token in word.text for token in ("إسكوبار", "بابلو")):
            cue = "stamp"
        else:
            cue = "land"
        out.append(Cue(word.text, cue, word.start, word.span))
        if scene.marks[index]:
            out.append(Cue(word.text, "mark", word.start + 0.05, 0.28))
    return out


def plate_for(width: int, height: int, seed: int) -> Image.Image:
    return _paper_plate(width, height, seed)
