"""
synth.py — a reference film with a known answer key.

You cannot trust an analyser you have never marked. This module renders a short
clip whose edit is fully specified — cut points, camera moves, a dissolve, a
sound bridge, a fade — so `verify.py` can score the analyser against truth
instead of against its own opinion.

The clip is deliberately NOT one of the user's references: it exists only to
calibrate the instruments.
"""
from __future__ import annotations

import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:                                            # pragma: no cover
    FFMPEG = "ffmpeg"

W, H, FPS = 640, 360, 24

TRUTH = {
    "name": "synth_groundtruth",
    "fps": FPS, "width": W, "height": H, "duration": 12.0,
    "cuts": [2.0, 4.0, 6.0, 8.0],
    "transitions": {"2.0": "hard_cut", "4.0": "hard_cut", "6.0": "hard_cut", "8.0": "dissolve"},
    "fade_out": [10.0, 11.4],
    "shots": [
        {"t_in": 0.0, "t_out": 2.0, "camera": "static", "content": "title card"},
        {"t_in": 2.0, "t_out": 4.0, "camera": "pan_right", "content": "map plate, camera pans right"},
        {"t_in": 4.0, "t_out": 6.0, "camera": "push_in", "content": "push into a region"},
        {"t_in": 6.0, "t_out": 8.0, "camera": "static", "content": "lower third over a plate"},
        {"t_in": 8.0, "t_out": 12.0, "camera": "pan_right", "content": "second plate drifting, fade out"},
    ],
    "audio": {"silence_from": 10.0, "onset_at": [6.0], "bed": "tonal"},
}


def _font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              str(Path(__file__).resolve().parents[1] / "assets" / "fonts" / "DejaVuSans-Bold.ttf")):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _plate(kind: str, w=1400, h=800) -> Image.Image:
    """A wide, detailed plate we can pan across (detail matters for motion)."""
    rng = np.random.default_rng(4)
    base = np.zeros((h, w, 3), np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    if kind == "map":
        base[..., 0] = 0.10 + 0.35 * (xx / w)
        base[..., 1] = 0.16 + 0.30 * (yy / h)
        base[..., 2] = 0.22 + 0.18 * (1 - xx / w)
        img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        for _ in range(120):
            x0, y0 = rng.integers(0, w), rng.integers(0, h)
            x1, y1 = x0 + rng.integers(20, 160), y0 + rng.integers(20, 120)
            d.rectangle([x0, y0, x1, y1], outline=(120, 160, 200), width=2)
        for _ in range(40):
            x, y = rng.integers(0, w), rng.integers(0, h)
            d.ellipse([x, y, x + rng.integers(6, 26), y + rng.integers(6, 26)], fill=(230, 180, 90))
    else:
        base[..., 0] = 0.35 + 0.2 * np.sin(xx / 90)
        base[..., 1] = 0.22 + 0.15 * np.sin(yy / 60)
        base[..., 2] = 0.30 + 0.1 * np.cos((xx + yy) / 45)
        img = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(img)
        for _ in range(60):
            x, y = rng.integers(0, w), rng.integers(0, h)
            d.ellipse([x, y, x + rng.integers(10, 90), y + rng.integers(10, 90)],
                      fill=tuple(int(v) for v in rng.integers(80, 240, 3)))
    return img


def build(out_mp4, out_truth=None):
    out_mp4 = Path(out_mp4)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    title = Image.new("RGB", (W, H), (12, 16, 24))
    d = ImageDraw.Draw(title)
    d.text((W // 2, H // 2 - 18), "REFERENCE", font=_font(48), fill=(240, 244, 250), anchor="mm")
    d.text((W // 2, H // 2 + 30), "a film with a known answer key", font=_font(20),
           fill=(150, 160, 175), anchor="mm")

    map_plate = _plate("map")
    art_plate = _plate("art")
    plate_b = _plate("map").rotate(180)

    fade = Image.new("RGB", (W, H), (0, 0, 0))
    n = int(TRUTH["duration"] * FPS)
    frames_dir = out_mp4.parent / "_synth_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    for i in range(n):
        t = i / FPS
        if t < 2.0:                                        # static title
            fr = title
        elif t < 4.0:                                      # pan right across the plate
            u = (t - 2.0) / 2.0
            x0 = int(40 + u * 560)
            fr = map_plate.crop((x0, 200, x0 + W, 200 + H))
        elif t < 6.0:                                      # push in
            u = (t - 4.0) / 2.0
            cw, ch = int(W * (1 - 0.28 * u)), int(H * (1 - 0.28 * u))
            cx, cy = 900, 420
            fr = art_plate.crop((cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2)).resize((W, H))
        elif t < 8.0:                                      # lower third
            fr = art_plate.crop((300, 220, 300 + W, 220 + H)).copy()
            dd = ImageDraw.Draw(fr)
            dd.rectangle([0, H - 96, W, H], fill=(8, 10, 14))
            dd.text((28, H - 74), "THE INVASION BEGINS", font=_font(30), fill=(250, 250, 250))
            dd.text((28, H - 34), "June 1941 — 3.8 million men", font=_font(18), fill=(255, 176, 58))
        elif t < 9.0:                                      # dissolve
            u = (t - 8.0) / 1.0
            a = art_plate.crop((300, 220, 300 + W, 220 + H))
            b = plate_b.crop((200, 150, 200 + W, 150 + H))
            fr = Image.blend(a, b, u)
        else:                                              # second plate, fade to black
            x0 = 200 + int((t - 9.0) * 12)
            fr = plate_b.crop((x0, 150, x0 + W, 150 + H))
            k = min(1.0, max(0.0, 1 - (t - 10.0) / 1.4))
            fr = Image.blend(fade, fr, k)
        if fr.size != (W, H) or fr.mode != "RGB":
            fr = fr.convert("RGB").resize((W, H))
        fr.save(frames_dir / f"{i:04d}.png")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-framerate", str(FPS), "-i", str(frames_dir / "%04d.png"),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", str(out_mp4)], check=True)

    # ---- audio: tonal bed, beep exactly on the 6.0 cut, silence from 10.0
    sr = 16000
    tt = np.arange(int(TRUTH["duration"] * sr)) / sr
    sig = 0.16 * np.sin(2 * np.pi * 110 * tt) + 0.07 * np.sin(2 * np.pi * 164.8 * tt)
    sig += 0.03 * np.sin(2 * np.pi * 220 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.5 * tt))
    beep = np.exp(-6 * (tt - 6.0)) * (tt >= 6.0)
    sig += 0.35 * np.sin(2 * np.pi * 880 * tt) * beep
    sig[tt >= 10.0] = 0.0
    pcm = (np.clip(sig, -1, 1) * 32767).astype("<i2")
    wav = out_mp4.with_suffix(".wav")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())

    muxed = out_mp4.with_name(out_mp4.stem + "_av.mp4")
    subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(out_mp4),
                    "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-shortest", str(muxed)], check=True)
    muxed.replace(out_mp4)
    wav.unlink(missing_ok=True)

    if out_truth:
        import json
        Path(out_truth).write_text(json.dumps(TRUTH, indent=2), encoding="utf-8")
    return out_mp4


if __name__ == "__main__":
    print(build("/home/user/build/refs/synth_groundtruth.mp4",
                "/home/user/b/studio/refintel/fixtures/synth_groundtruth.json"))
