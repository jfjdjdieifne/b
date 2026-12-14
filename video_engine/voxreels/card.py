"""LongForm.tsx's card layout, drawn with Pillow.

The composition's geometry is kept in its own units (1920×1080) and scaled once,
so the anchors below are the ones in the repository: title at y=120, the yellow
answer box pinned at y=400, details in a band from y=660 to the header margin.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw

from . import overlay as O
from . import theme as T


@dataclass
class Word:
    text: str
    start: float          # ms within the card
    segment: int          # 0 title, 1 answer, 2.. details
    marked: bool = False


@dataclass
class Card:
    id: str
    main: str
    section: str
    topic: str
    author: str
    title: str
    answer: str
    captions: list[str] = field(default_factory=list)  # revealed, not karaoke-synced
    marked: list[str] = field(default_factory=list)   # words the marker underlines
    seconds: float = 6.0
    words: list[Word] = field(default_factory=list)

    def segments(self) -> list[list[str]]:
        # spoken words only: karaoke must line up with the voice, so captions are
        # deliberately outside the timing model
        return [self.title.split(), self.answer.split()]

    def time_words(self) -> None:
        """Spread the measured clip over its words by character weight.

        The repository gets exact timings from TTS word boundaries; without an ASR
        pass here the distribution is proportional, so a word can land up to a few
        tenths of a second from the voice. Stated, not hidden.
        """
        segs = self.segments()
        flat = [(text, index) for index, seg in enumerate(segs) for text in seg]
        weights = [max(1, len(text)) for text, _ in flat]
        total_ms = self.seconds * 1000.0
        cursor = 0.0
        self.words = []
        for (text, index), weight in zip(flat, weights):
            span = total_ms * weight / sum(weights)
            self.words.append(Word(text, cursor, index, text in self.marked))
            cursor += span


def _fit(words: list[str], max_width: float, max_height: float, line_height: float,
         start: int, floor: int, scale: T.Scale) -> tuple[ImageFont, float, list[list[str]]]:
    size = start * scale.s
    while size > floor * scale.s:
        face = O.font(size, 800)
        lines = O.wrap_words(words, face, max_width, face.getlength(" "))
        if len(lines) * size * line_height <= max_height:
            return face, size, lines
        size *= 0.94
    face = O.font(floor * scale.s, 800)
    return face, floor * scale.s, O.wrap_words(words, face, max_width, face.getlength(" "))


def draw_card(card: Card, t_ms: float, scale: T.Scale, width: int, height: int,
              frame_index: int, index: int, total: int, base: Image.Image) -> Image.Image:
    frame = base.copy()
    draw = ImageDraw.Draw(frame, "RGBA")
    s = scale.s
    content_left = T.LAYOUT["content_left"] * s
    content_width = width - content_left * 2

    # ---- header: breadcrumb left, author right (Header.tsx)
    header_face = O.font(T.FONTS["header"] * s, 500)
    breadcrumb = O.display_text(" · ".join(part for part in (card.section, card.topic) if part))
    reveal = min(1.0, t_ms / 600.0)
    draw.text((content_left, T.LAYOUT["header_margin"] * s), breadcrumb, font=header_face,
              fill=T.COLORS["ink"] + (int(170 * reveal),))
    if card.author:
        author = O.display_text(card.author)
        draw.text((width - content_left, T.LAYOUT["header_margin"] * s), author, font=header_face,
                  fill=T.COLORS["ink"] + (int(170 * reveal),), anchor="ra")

    title_words = [word for word in card.words if word.segment == 0]
    answer_words = [word for word in card.words if word.segment == 1]
    detail_words = [word for word in card.words if word.segment >= 2]
    words_by_segment: dict[int, list[Word]] = {}
    for word in card.words:
        words_by_segment.setdefault(word.segment, []).append(word)

    def opacity_of(word: Word) -> float:
        if t_ms < word.start:
            return T.KARAOKE_IDLE_OPACITY
        ramp = min(1.0, (t_ms - word.start) / 120.0)
        return T.KARAOKE_IDLE_OPACITY + (1.0 - T.KARAOKE_IDLE_OPACITY) * ramp

    title_top = T.LAYOUT["title_top"] * s
    answer_top = T.LAYOUT["answer_top"] * s
    gap = 40 * s
    title_budget = answer_top - title_top - gap
    face, size, lines = _fit([word.text for word in title_words], content_width, title_budget,
                             T.TITLE_LINE_HEIGHT, T.FONTS["title"], 48, scale)
    line_step = size * T.TITLE_LINE_HEIGHT
    y = title_top
    for line in lines:
        boxes = O.draw_line_rtl(draw, line, face, content_left + content_width, y, T.COLORS["ink"],
                               per_word=lambda text: next((opacity_of(w) for w in title_words
                                                           if w.text == text), 1.0))
        for word, box in boxes:
            entry = next((w for w in title_words if w.text == word), None)
            if entry and entry.marked:
                progress = max(0.0, min(1.0, (t_ms - entry.start) / T.MARKER["draw_ms"]))
                O.marker_stroke(draw, box, word, frame_index, progress, scale)
        y += line_step

    # ---- answer box: pinned at y=400, silkscreen misregistration behind it
    box_visible = bool(answer_words) and t_ms >= min(word.start for word in answer_words) - 150
    if box_visible and answer_words:
        aface, asize, alines = _fit([word.text for word in answer_words],
                                    content_width - 2 * T.ANSWER_PAD_H * s - 24 * s,
                                    (T.LAYOUT["detail_band_top"] - T.LAYOUT["answer_top"]) - gap
                                    - 2 * T.ANSWER_PAD_V * s, T.ANSWER_LINE_HEIGHT,
                                    T.FONTS["answer"], 34, scale)
        box_h = len(alines) * asize * T.ANSWER_LINE_HEIGHT + 2 * T.ANSWER_PAD_V * s
        box = [content_left, answer_top, content_left + content_width, answer_top + box_h]
        fade = min(1.0, max(0.0, (t_ms - (min(w.start for w in answer_words) - 150)) / 300.0))
        shift = 8 * s
        for offset, colour in (((shift, shift), T.COLORS["marker"] + (int(102 * fade),)),
                               ((-shift, -shift), T.COLORS["header"] + (int(77 * fade),))):
            draw.rectangle([box[0] + offset[0], box[1] + offset[1],
                            box[2] + offset[0], box[3] + offset[1]], fill=colour)
        draw.rectangle(box, fill=T.COLORS["answer_bg"] + (int(255 * fade),))
        line_y = answer_top + T.ANSWER_PAD_V * s
        for line in alines:
            O.draw_line_rtl(draw, line, aface, content_left + content_width - T.ANSWER_PAD_H * s, line_y,
                            T.COLORS["ink"], opacity=fade,
                            per_word=lambda text: next((opacity_of(w) for w in answer_words
                                                        if w.text == text), 1.0))
            line_y += asize * T.ANSWER_LINE_HEIGHT
        box_bottom = box[3]
    else:
        box_bottom = answer_top

    # ---- captions: the supporting line, revealed once the answer has landed
    detail_top = max(T.LAYOUT["detail_band_top"] * s, box_bottom + gap)
    band_bottom = height - (T.LAYOUT["header_margin"] * s) - 40 * s
    cursor = detail_top
    indent = T.LAYOUT["detail_indent"] * s
    reveal_at = card.seconds * 1000.0 * 0.72
    for caption in card.captions:
        if t_ms < reveal_at:
            continue
        fade = min(1.0, max(0.0, (t_ms - reveal_at) / 300.0))
        face, size, lines = _fit(caption.split(), content_width - indent,
                                 max(1.0, band_bottom - cursor), 1.4, T.FONTS["detail"], 30, scale)
        for line in lines:
            if cursor + size * 1.4 > band_bottom + size:
                break
            O.draw_line_rtl(draw, line, face, content_left + content_width, cursor,
                            T.COLORS["ink"], opacity=0.86 * fade)
            cursor += size * 1.4

    # ---- progress: dots and a zero-padded counter (ProgressBar.tsx)
    dot = T.PROGRESS["dot_size"] * s
    gap_px = T.PROGRESS["dot_gap"] * s
    counter_face = O.font(T.PROGRESS["font_size"] * s, 600, O.SERIF_FONT)
    counter = f"{index + 1:02d} / {total:02d}"
    dots_width = total * dot + (total - 1) * gap_px
    counter_width = counter_face.getlength(counter)
    total_width = dots_width + 21 * s + counter_width
    left = (width - total_width) / 2
    baseline = height - T.LAYOUT["header_margin"] * s
    draw.text((left, baseline), counter, font=counter_face, fill=T.COLORS["ink"] + (140,), anchor="ls")
    for position in range(total):
        x = left + 21 * s + counter_width + position * (dot + gap_px)
        if position < index:
            draw.ellipse([x, baseline - dot, x + dot, baseline], fill=T.COLORS["ink"])
        elif position == index:
            draw.ellipse([x, baseline - dot, x + dot, baseline], fill=(17, 17, 17, 120))
        else:
            draw.ellipse([x, baseline - dot, x + dot, baseline], fill=(17, 17, 17, 46))
    return frame


def base_plate(width: int, height: int, scale: T.Scale) -> Image.Image:
    """bg + paper mottle + dot grid — the static stock every card sits on."""
    plate = Image.new("RGB", (width, height), T.COLORS["bg"])
    draw = ImageDraw.Draw(plate, "RGBA")
    O.grid_dots(draw, width, height, scale)
    arr = np.asarray(plate, dtype=np.float32) / 255.0
    arr *= O.paper_texture(width, height, scale)[..., None]
    return Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8))


def finish(frame: Image.Image, frame_index: int, progress: float) -> np.ndarray:
    """Grain, vignette and the whole-film push-in, in the repository's order."""
    arr = np.asarray(frame, dtype=np.float32) / 255.0
    arr = O.overlay_blend(arr, O.grain_overlay(frame_index, frame.width, frame.height), T.GRAIN["opacity"])
    arr *= (1.0 - O.vignette_mask(frame.width, frame.height))[..., None]
    out = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8))
    return np.asarray(O.push_in(out, progress))
