"""A PowerPoint deck, authored as a deck and rendered as the film.

The user asked for PowerPoint instead of the bespoke engine. So the source of truth
here is a real `.pptx`: 16:9, PowerPoint's own inch grid, one statement per slide,
speaker notes carrying the narration. The video is the *same deck* drawn at
96 px per inch (which is exactly 1280×720), with the entrance behaviour the deck
would have in a show: the headline types on, the numeral counts, the rule draws.

    python3 examples/scenes/build_escobar_pptx.py            # deck + film
    python3 examples/scenes/build_escobar_pptx.py --pptx     # deck only
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from video_engine.collage import board as B  # noqa: E402
from video_engine.semantic import render as R  # noqa: E402
from video_engine.voxreels.overlay import display_text  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
OUT = ROOT / "out"
W, H, FPS, DPI = 1280, 720, 30, 96

INK = (20, 17, 15)
CREAM = (242, 234, 216)
GOLD = (201, 162, 39)
RED = (183, 51, 44)
PORTRAIT = ROOT / "image-search" / "pablo-escobar-mugshot-black-and-white-po-1.jpg"


@dataclass
class Slide:
    kicker: str
    headline: str
    seconds: float
    tone: str = "cream"          # cream | ink
    numeral: str | None = None
    footnote: str | None = None
    image: Path | None = None
    notes: str = ""
    rule: bool = True
    variant: str = "statement"     # statement | numeric

    @property
    def ink(self) -> tuple[int, int, int]:
        return CREAM if self.tone == "ink" else INK

    @property
    def paper(self) -> tuple[int, int, int]:
        return (18, 15, 13) if self.tone == "ink" else CREAM


DECK = [
    Slide("ملفات ميدلين · 2026", "بابلو إسكوبار", 2.4, "ink", footnote="من ميدلين إلى الحرب — ٣٠ ثانية",
          notes="Opener. Hold; no motion except the rule drawing."),
    Slide("01 · المال", "سابع أغنى راجل في العالم", 3.0, "cream", numeral="7",
          footnote="فوربس · ١٩٨٩", image=PORTRAIT, variant="numeric",
          notes="The number is the picture; his print sits behind it, dimmed."),
    Slide("01 · المال", "دخل القائمة قبل الرصاص", 2.9, "ink", footnote="الثروة من الكوكايين، مش من الذهب"),
    Slide("02 · الطريق", "خمسطعشر طن في الشهر", 3.2, "cream", numeral="15", footnote="ميدلين ← فلوريدا",
          variant="numeric"),
    Slide("02 · الطريق", "خط واحد ما بينطر", 3.3, "ink", footnote="طيارات صغيرة · أحواض سباحة فاضية"),
    Slide("03 · السلطة", "ميّة من السياسيين والشرطة", 2.6, "cream", numeral="100",
          footnote="رشاوي · انتخابات · حراسة", variant="numeric"),
    Slide("03 · السلطة", "دولة جوه الدولة", 2.5, "ink", footnote="المؤسسة كانت شريكة، مش ضحية"),
    Slide("04 · الحرب", "خمسة وعشرين ألف كولومبي", 2.6, "cream", numeral="25,000", footnote="١٩٨٩ – ١٩٩٣",
          variant="numeric"),
    Slide("04 · الحرب", "الحرب على راجل واحد", 2.4, "ink", footnote="البلد دفع التمن كله"),
    Slide("05 · النهاية", "٢ ديسمبر ١٩٩٣", 4.2, "ink", footnote="مات على سطح في ميدلين", image=PORTRAIT),
    Slide("05 · النهاية", "بس الشبكة عاشت", 3.4, "cream", footnote="اللي بناها ما ماتش معه",
          notes="Last line. The deck ends on the mechanism, not the man."),
]

L = {"margin": 0.72, "kicker_y": 0.52, "headline_y": 2.9, "headline_w": 8.6,
     "numeral_y": 1.1, "rule_y": 6.35, "foot_y": 6.55}


def _shapes(slide: Slide) -> list[dict]:
    """The deck's geometry, in inches — one list consumed by both outputs."""
    out = []
    numeric = slide.variant == "numeric" and slide.numeral
    out.append(dict(kind="kicker", x=L["margin"], y=L["kicker_y"], w=8.0, h=0.4,
                    text=slide.kicker, px=15, colour=slide.ink, weight=600))
    if slide.numeral:
        size = 150 if len(slide.numeral) <= 2 else (112 if len(slide.numeral) <= 5 else 86)
        out.append(dict(kind="numeral", x=8.85 if numeric else 0.72, y=L["numeral_y"] + (1.2 if numeric else 0),
                        w=3.9, h=1.9, text=slide.numeral, px=size, colour=GOLD, weight=800, latin=True))
    out.append(dict(kind="headline", x=L["margin"], y=L["headline_y"] + (0.35 if numeric else 0),
                    w=7.0 if numeric else L["headline_w"], h=2.6,
                    text=slide.headline, px=54, colour=slide.ink, weight=800))
    if slide.rule:
        out.append(dict(kind="rule", x=L["margin"], y=L["rule_y"], w=3.2, h=0.03, colour=GOLD))
    if slide.footnote:
        out.append(dict(kind="footer", x=L["margin"], y=L["foot_y"], w=9.0, h=0.4,
                        text=slide.footnote, px=15, colour=slide.ink, weight=400))
    return out


def _rgb(rgb: tuple[int, int, int]) -> RGBColor:
    return RGBColor(*rgb)


def write_pptx(path: Path) -> dict:
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
    blank = deck.slide_layouts[6]
    for index, slide in enumerate(DECK):
        page = deck.slides.add_slide(blank)
        background = page.background.fill
        background.solid()
        background.fore_color.rgb = _rgb(slide.paper)
        if slide.image and slide.image.exists():
            picture = page.shapes.add_picture(str(slide.image), Inches(8.05), Inches(0.9),
                                              height=Inches(5.4))
            # a soft scrim keeps the headline legible over the print
            scrim = page.shapes.add_shape(1, Inches(7.9), Inches(0.9), Inches(4.7), Inches(5.4))
            scrim.fill.solid()
            scrim.fill.fore_color.rgb = _rgb(slide.paper)
            scrim.fill.transparency = 0.55 if slide.tone == "cream" else 0.45
            scrim.line.fill.background()
        for shape in _shapes(slide):
            if shape["kind"] == "rule":
                line = page.shapes.add_shape(1, Inches(shape["x"]), Inches(shape["y"]),
                                             Inches(shape["w"]), Inches(0.03))
                line.fill.solid()
                line.fill.fore_color.rgb = _rgb(shape["colour"])
                line.line.fill.background()
                continue
            box = page.shapes.add_textbox(Inches(shape["x"]), Inches(shape["y"]),
                                          Inches(shape["w"]), Inches(shape["h"]))
            frame = box.text_frame
            frame.word_wrap = True
            frame.margin_left = frame.margin_right = 0
            frame.paragraph = None
            paragraph = frame.paragraphs[0]
            paragraph.alignment = 3  # right
            run = paragraph.add_run()
            run.text = display_text(shape["text"]) if not shape.get("latin") else shape["text"]
            run.font.size = Pt(shape["px"])
            run.font.bold = shape["weight"] >= 700
            run.font.name = "Oswald" if shape.get("latin") else "Noto Kufi Arabic"
            run.font.color.rgb = _rgb(shape["colour"])
        page.notes_slide.notes_text_frame.text = slide.notes or ""
        # a show needs a clock: every slide advances on its own after `seconds`
        xml = page._element
        transition = xml.makeelement(
            "{http://schemas.openxmlformats.org/presentationml/2006/main}transition",
            {"advClick": "0", "advTm": str(int(slide.seconds * 1000))})
        xml.append(transition)
        page.notes_slide.notes_text_frame.text = (slide.notes or "") + \
            f"\n\nAdvance after {slide.seconds:.1f}s."
    path.parent.mkdir(parents=True, exist_ok=True)
    deck.save(str(path))
    return {"slides": len(DECK), "path": str(path), "bytes": path.stat().st_size,
            "seconds": round(sum(slide.seconds for slide in DECK), 2)}


# --------------------------------------------------------------------------- the film
_IMAGE_CACHE: dict[str, Image.Image] = {}


def _wrap(words: list[str], face, max_width: float) -> list[list[str]]:
    lines, line, used = [], [], 0.0
    for word in words:
        advance = face.getlength(display_text(word)) + face.size * 0.26
        if line and used + advance > max_width:
            lines.append(line)
            line, used = [word], advance
        else:
            line.append(word)
            used += advance
    if line:
        lines.append(line)
    return lines


def _slide_image(slide: Slide) -> Image.Image | None:
    if not slide.image or not slide.image.exists():
        return None
    key = str(slide.image)
    if key not in _IMAGE_CACHE:
        image = Image.open(slide.image).convert("RGB")
        target_h = int(5.4 * DPI)
        image = image.resize((int(image.size[0] * target_h / image.size[1]), target_h), Image.LANCZOS)
        image = B.halftone(image, cell=3, strength=0.5).convert("RGBA")
        image.putalpha(image.split()[-1].point(lambda value: int(value * 0.30)))
        _IMAGE_CACHE[key] = image
    return _IMAGE_CACHE[key]


def _slide_frame(slide: Slide, t: float, index: int) -> Image.Image:
    """Draw the same geometry at 96 px per inch — 13.333 in × 96 = 1280 px exactly."""
    frame = Image.new("RGB", (W, H), slide.paper)
    draw = ImageDraw.Draw(frame, "RGBA")
    image = _slide_image(slide)
    if image is not None and slide.numeral != "7":
        frame.paste(image, (int(8.05 * DPI), int(0.9 * DPI)), image)
    for shape in _shapes(slide):
        x, y = int(shape["x"] * DPI), int(shape["y"] * DPI)
        if shape["kind"] in ("headline", "kicker", "footer"):
            face = R._face(shape["px"] * DPI / 72.0, shape["weight"])
            words = shape["text"].split()
            reveal = min(1.0, max(0.15, (t - 0.12) / 0.9)) if shape["kind"] == "headline" else 1.0
            shown = max(1, int(round(len(words) * reveal)))
            lines = _wrap(words[:shown], face, shape["w"] * DPI)
            step = shape["px"] * DPI / 72.0 * 1.32
            for row, line in enumerate(lines):
                draw.text((x, y + row * step), display_text(" ".join(line)), font=face,
                          fill=shape["colour"] + (255,))
        elif shape["kind"] == "numeral":
            size = shape["px"] * DPI / 72.0
            face = R._face(size, 800, R.MONO)
            while face.getlength(shape["text"]) > shape["w"] * DPI and size > 20:
                size *= 0.92
                face = R._face(size, 800, R.MONO)
            draw.text((x, y), shape["text"], font=face, fill=shape["colour"] + (255,))
        elif shape["kind"] == "rule":
            grow = min(1.0, t / 0.45)
            draw.rectangle([x, y, x + int(shape["w"] * DPI * grow), y + 4], fill=shape["colour"] + (255,))
    # slide number, bottom right, the way a deck numbers itself
    draw.text((W - int(0.72 * DPI), int(6.85 * DPI)), f"{index + 1:02d}",
              font=R._face(13 * DPI / 72.0, 600, R.MONO), fill=slide.ink + (150,), anchor="ra")
    return frame


def render_film(pptx_report: dict, audio: Path) -> dict:
    started = time.time()
    frames, starts = [], []
    cursor = 0.0
    for index, slide in enumerate(DECK):
        starts.append(cursor)
        count = int(round(slide.seconds * FPS))
        for local in range(count):
            t = local / FPS
            frame = _slide_frame(slide, t, index)
            if index > 0 and local < 6:           # PowerPoint's push-up transition
                previous = _slide_frame(DECK[index - 1], slide.seconds, index - 1)
                offset = int(H * (1 - (local + 1) / 6))
                frame.paste(previous, (0, -offset))
                frame.paste(_slide_frame(slide, t, index), (0, H - offset))
            frames.append(B.print_finish(np.asarray(frame), grain=2.6, vignette=0.10,
                                         register=0.0, seed=index * 40 + local))
        cursor += slide.seconds
    encoded = B.write_frames(frames, OUT / "escobar_pptx.mp4", fps=FPS, audio=str(audio))
    encoded.update({"render_seconds": round(time.time() - started, 1), "deck": pptx_report})
    return encoded


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pptx", action="store_true")
    args = parser.parse_args()
    deck_path = OUT / "escobar_deck.pptx"
    report = write_pptx(deck_path)
    print(json.dumps(report, indent=2))
    if args.pptx:
        return 0
    audio = OUT / "vo" / "words_mix.m4a"
    if not audio.exists():
        print("missing audio mix; run build_escobar_words.py --render first")
        return 1
    voice = float(subprocess.run([FFMPEG, "-hide_banner", "-i", str(audio)], capture_output=True,
                                 text=True).stderr.split("Duration:")[1].split(",")[0].split(":")[2])
    deck_seconds = sum(slide.seconds for slide in DECK)
    fit = voice / deck_seconds
    for slide in DECK:
        slide.seconds = round(slide.seconds * fit, 3)
    encoded = render_film(report, audio)
    (OUT / "escobar_pptx.json").write_text(json.dumps(encoded, indent=2) + "\n")
    print(json.dumps({key: encoded[key] for key in ("output", "seconds", "bytes", "render_seconds")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
