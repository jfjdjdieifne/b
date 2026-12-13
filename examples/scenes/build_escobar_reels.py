"""A 30-second explainer built with the vox-styled-reels card grammar.

The visual system is the repository's (see `video_engine/voxreels/theme.py` for the
constants and their provenance); the deck is an Arabic Escobar deck in the same
`cards/*.json` shape the repository reads; the narration is generated per card and
measured, so each card's karaoke runs on the clip's real length.

    python3 examples/scenes/build_escobar_reels.py --preview   # five stills
    python3 examples/scenes/build_escobar_reels.py --render    # the film
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from video_engine.collage import board as B  # noqa: E402
from video_engine.voxreels import card as C  # noqa: E402
from video_engine.voxreels import overlay as O  # noqa: E402
from video_engine.voxreels import theme as T  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
OUT = ROOT / "out"
VO = OUT / "vo"
SFX = ROOT / "assets" / "voxreels_sfx"
SCALE = T.Scale(1280, 720)
GAP = 0.18

DECK = [
    dict(id="forbes-1989", main="Board Review", section="من ملفات ميدلين", topic="المال",
         author="الأرشيف",
         title="فوربس ١٩٨٩",
         answer="بابلو إسكوبار سابع أغنى راجل في العالم",
         captions=["من ميدلين. الثروة من الكوكايين، مش من الذهب."],
         marked=["فوربس", "العالم"]),
    dict(id="the-route", main="Board Review", section="من ملفات ميدلين", topic="الطريق",
         author="الأرشيف",
         title="طريق الكوكايين",
         answer="من ميدلين لفلوريدا، خمسطعشر طن في الشهر",
         captions=["طيارات صغيرة، وأحواض سباحة فاضية."],
         marked=["فلوريدا"]),
    dict(id="state-within", main="Board Review", section="من ملفات ميدلين", topic="السلطة",
         author="الأرشيف",
         title="دولة جوه الدولة",
         answer="رشاوي لميّة من السياسيين والشرطة",
         captions=["الرشاوي وصلت للمؤسسة نفسها، مش للأفراد بس."],
         marked=["رشاوي"]),
    dict(id="the-war", main="Board Review", section="من ملفات ميدلين", topic="الحرب",
         author="الأرشيف",
         title="١٩٨٩ – ١٩٩٣",
         answer="خمسة وعشرين ألف كولومبي ماتوا",
         captions=["الحرب عليه كلّفت البلد جيل كامل."],
         marked=["خمسة"]),
    dict(id="dec-1993", main="Board Review", section="من ملفات ميدلين", topic="النهاية",
         author="الأرشيف",
         title="٢ ديسمبر ١٩٩٣",
         answer="مات على سطح في ميدلين",
         captions=["بس الشبكة اللي بناها عاشت بعده."],
         marked=["ميدلين"]),
]


def duration(path: Path) -> float:
    out = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    match = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", out)
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def trim(src: Path, dst: Path) -> float:
    """Drop the TTS lead-in and tail so the cards butt up against each other."""
    span = duration(src)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(src), "-ss", "0.18", "-to", f"{span - 0.30:.2f}",
                    "-af", "afade=t=in:st=0:d=0.03,afade=t=out:st=" + f"{span - 0.48:.2f}" + ":d=0.15",
                    str(dst)], check=True)
    return duration(dst)


def build_audio(clips: list[Path], total: float) -> Path:
    """Voice, the repository's own SFX on the reveals, and its music bed."""
    beats, offsets, cursor = [], [], 0.0
    for index, clip in enumerate(clips):
        length = duration(clip)
        offsets.append(cursor)
        beats.append(clip)
        cursor += length + GAP
    concat = VO / "reels_voice.m4a"
    inputs = "".join(f"[{i}:a]" for i in range(len(beats)))
    subprocess.run([FFMPEG, "-y", "-v", "error", *[arg for path in beats for arg in ("-i", str(path))],
                    "-filter_complex", f"{inputs}concat=n={len(beats)}:v=0:a=1[out]", "-map", "[out]",
                    str(concat)], check=True)
    mix = ["[0:a]volume=1.0[v]"]
    labels = ["[v]"]
    inputs = ["-i", str(concat)]
    stream = 1
    for index, offset in enumerate(offsets):
        inputs += ["-i", str(SFX / ("Tink.m4a" if index % 2 == 0 else "Pop.m4a"))]
        mix.append(f"[{stream}:a]adelay={int(offset * 1000)}|{int(offset * 1000)},volume=0.5[s{index}]")
        labels.append(f"[s{index}]")
        stream += 1
    inputs += ["-i", str(SFX / "bg_music.mp3")]
    music_index = stream
    mix.append(f"[{music_index}:a]volume=0.10,atrim=0:{total:.2f},afade=t=in:st=0:d=0.8,"
               f"afade=t=out:st={max(0.0, total - 1.6):.2f}:d=1.6[m]")
    labels.append("[m]")
    mix.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest[a]")
    mixed = VO / "reels_mix.m4a"
    subprocess.run([FFMPEG, "-y", "-v", "error", *inputs, "-filter_complex", ";".join(mix),
                    "-map", "[a]", "-t", f"{total:.2f}", "-c:a", "aac", "-b:a", "160k", str(mixed)], check=True)
    return mixed


def build_deck(clips: list[Path]) -> tuple[list[C.Card], float]:
    cards, cursor = [], 0.0
    for entry, clip in zip(DECK, clips):
        card = C.Card(**entry)
        card.seconds = duration(clip)
        card.time_words()
        cards.append(card)
        cursor += card.seconds + GAP
    return cards, cursor


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()

    trimmed = []
    for index in range(1, 6):
        dst = VO / f"reels_trim_{index}.m4a"
        trimmed.append(dst if dst.exists() else Path(_trim_to(dst, VO / f"r2_{index}.mp3")))
    cards, total = build_deck(trimmed)
    plate = C.base_plate(SCALE.width, SCALE.height, SCALE)
    print("cards", [(card.id, round(card.seconds, 2)) for card in cards], "total", round(total, 2))

    if args.preview:
        tiles = []
        cursor = 0.0
        for index, card in enumerate(cards):
            for fraction in (0.35, 0.75):
                frame = C.draw_card(card, card.seconds * 1000 * fraction, SCALE, SCALE.width, SCALE.height,
                                    int((cursor + card.seconds * fraction) * T.FPS), index, len(cards), plate)
                tiles.append(Image.fromarray(C.finish(frame, int((cursor + card.seconds * fraction) * T.FPS),
                                                      (cursor + card.seconds * fraction) / total)))
            cursor += card.seconds + GAP
        width, height = tiles[0].size
        sheet = Image.new("RGB", (width, height * len(tiles)), (0, 0, 0))
        for index, tile in enumerate(tiles):
            sheet.paste(tile, (0, index * height))
        sheet.save("/tmp/reels_preview.png")
        print("preview", sheet.size, len(tiles), "frames")
        return 0

    started = time.time()
    audio = build_audio(trimmed, total)
    frame_count = int(round(total * T.FPS))
    render_cards: list[tuple[int, C.Card, int, int]] = []
    frames = []
    cursor = 0.0
    for index, card in enumerate(cards):
        start = round(cursor * T.FPS)
        stop = round((cursor + card.seconds + GAP) * T.FPS)
        render_cards.append((index, card, start, stop))
        cursor += card.seconds + GAP
    for global_index in range(frame_count):
        entry = next((item for item in render_cards if item[2] <= global_index < item[3]), render_cards[-1])
        index, card, start, stop = entry
        local_ms = (global_index - start) / T.FPS * 1000.0
        frame = C.draw_card(card, local_ms, SCALE, SCALE.width, SCALE.height, global_index, index, len(cards), plate)
        frames.append(C.finish(frame, global_index, global_index / frame_count))
    encoded = B.write_frames(frames, OUT / "escobar_reels.mp4", fps=T.FPS, audio=str(audio))
    encoded["render_seconds"] = round(time.time() - started, 1)
    encoded["cards"] = [{"id": card.id, "seconds": round(card.seconds, 2)} for card in cards]
    (OUT / "escobar_reels.json").write_text(json.dumps(encoded, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(encoded, indent=2, ensure_ascii=False))
    return 0


def _trim_to(dst: Path, src: Path) -> str:
    trim(src, dst)
    return str(dst)


if __name__ == "__main__":
    raise SystemExit(main())
