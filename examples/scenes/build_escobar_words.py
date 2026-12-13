"""Escobar, 30 s, rendered by the word-locked engine.

Input is a script and five measured voice clips. The engine classifies each
sentence (`SENTENCE_TO_VISUAL` families), aligns the spoken words to the audio,
and gives every word a moment: a landing, a marker stroke, or a change in the
sentence's visual object. Nothing is timed by hand.

    python3 examples/scenes/build_escobar_words.py --preview
    python3 examples/scenes/build_escobar_words.py --render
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
from video_engine.semantic import frame as F  # noqa: E402
from video_engine.semantic import render as R  # noqa: E402
from video_engine.semantic.align import align, load_mono  # noqa: E402

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
OUT = ROOT / "out"
VO = OUT / "vo"
W, H, FPS = 1280, 720, 30
GAP = 0.22

BEATS = [
    "فوربس سنة تسعة وتمانين بابلو إسكوبار سابع أغنى راجل في العالم",
    "الكوكايين كان يمشي جوا من ميدلين لفلوريدا خمسطعشر طن في الشهر",
    "رشاوي لميّة من السياسيين والشرطة دولة جوه الدولة",
    "من تسعة وتمانين لتلاتة وتسعين خمسة وعشرين ألف كولومبي ماتوا",
    "تاني كانون الأول تسعة وتسعين وتلاتة مات على سطح في ميدلين بس شبكته عاشت",
]


def duration(path: Path) -> float:
    out = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True).stderr
    match = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", out)
    hours, minutes, seconds = (float(part) for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds


def build_scenes(script: list[dict] | None = None) -> tuple[list[R.Scene], float]:
    """Any script works: a list of {text, audio}. Nothing here is Escobar-specific."""
    beats = script or [{"text": text, "audio": str(VO / f"reels_trim_{index + 1}.m4a")}
                       for index, text in enumerate(BEATS)]
    scenes, cursor = [], 0.0
    for index, beat in enumerate(beats):
        sentence = beat["text"]
        clip = Path(beat["audio"])
        samples, rate = load_mono(str(clip))
        result = align(samples, rate, sentence.split())
        lengths = duration(clip)
        scene = R.Scene(index=index, total=len(beats), key=R.classify(sentence), sentence=sentence,
                        words=result.words, seconds=lengths, target=R.number_in(sentence))
        for word in scene.words:
            word.start += cursor
            word.end += cursor
        R.layout(scene, W, H)
        scenes.append(scene)
        cursor += lengths + GAP
    return scenes, cursor


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--script", help="JSON file with {beats:[{text, audio}]} for any other film")
    parser.add_argument("--out", default="out/escobar_words.mp4")
    args = parser.parse_args()

    script = json.loads(Path(args.script).read_text())["beats"] if args.script else None
    scenes, total = build_scenes(script)
    print("scenes", [(scene.key, round(scene.seconds, 2), len(scene.words)) for scene in scenes],
          "total", round(total, 2))
    plate = R.plate_for(W, H, seed=11)

    if args.preview:
        tiles = []
        for scene in scenes:
            start = scene.words[0].start
            for fraction in (0.45, 0.95):
                t = start + scene.seconds * fraction
                frame = F.draw_scene(scene, t, plate, W, H)
                tiles.append(Image.fromarray(F.finish(frame, int(t * FPS))))
        sheet = Image.new("RGB", (W, H * len(tiles)), (0, 0, 0))
        for index, tile in enumerate(tiles):
            sheet.paste(tile, (0, index * H))
        sheet.save("/tmp/words_preview.png")
        print("preview", sheet.size)
        return 0

    started = time.time()
    audio = VO / "words_mix.m4a"
    inputs = [arg for index in range(1, 6) for arg in ("-i", str(VO / f"reels_trim_{index}.m4a"))]
    pads = ";".join(f"[{index}:a]apad=pad_dur={GAP}[p{index}]" for index in range(5))
    subprocess.run([FFMPEG, "-y", "-v", "error", *inputs, "-filter_complex",
                    pads + ";" + "".join(f"[p{index}]" for index in range(5)) + "concat=n=5:v=0:a=1[a]",
                    "-map", "[a]", "-c:a", "aac", "-b:a", "160k", str(audio)], check=True)

    frames = []
    frame_count = int(round(total * FPS))
    for index in range(frame_count):
        t = index / FPS
        # word starts are absolute, so the scene is drawn on the mix's clock
        scene = next((scene for scene in scenes
                      if scene.words[0].start <= t < scene.words[0].start + scene.seconds + GAP),
                     scenes[-1])
        frames.append(F.finish(F.draw_scene(scene, t, plate, W, H), index))
    encoded = B.write_frames(frames, ROOT / args.out if not Path(args.out).is_absolute() else args.out,
                             fps=FPS, audio=str(audio))
    report = {
        "output": encoded["output"], "seconds": encoded["seconds"], "fps": FPS, "bytes": encoded["bytes"],
        "render_seconds": round(time.time() - started, 1),
        "scenes": [{"key": scene.key, "seconds": round(scene.seconds, 2), "target": scene.target,
                    "words": [{"w": word.text, "start": round(word.start, 3), "end": round(word.end, 3)}
                              for word in scene.words]} for scene in scenes],
    }
    (OUT / "escobar_words.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({key: report[key] for key in ("output", "seconds", "bytes", "render_seconds")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
