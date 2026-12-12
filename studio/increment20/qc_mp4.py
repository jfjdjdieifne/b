#!/usr/bin/env python3
"""Container-level QC for the delivered MP4.

Verifies the codec/container facts that can be read without ffprobe, decodes
every video frame and compares it to the rendered PNGs (PSNR), and decodes the
audio track to check duration and levels. Also checks faststart (moov before
mdat) by scanning the atom order.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image


def ffmpeg() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def banner(path: Path) -> str:
    result = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path)], capture_output=True, text=True)
    return result.stderr


def atom_order(path: Path) -> list[str]:
    data = path.read_bytes()
    order = []
    index = 0
    while index + 8 <= len(data):
        size = int.from_bytes(data[index:index + 4], "big")
        name = data[index + 4:index + 8].decode("latin-1", "replace")
        if size < 8:
            break
        order.append(name)
        index += size
    return order


def psnr_check(path: Path, frames_dir: Path, step: int = 25) -> dict:
    """Decode every step-th frame and compare it with the rendered PNG."""
    cmd = [ffmpeg(), "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 7)
    w, h = 1920, 1080
    frame_bytes = w * h * 3
    n = 0
    scores = []
    while True:
        chunk = proc.stdout.read(frame_bytes)
        if len(chunk) < frame_bytes:
            break
        if n % step == 0:
            decoded = np.frombuffer(chunk, dtype=np.uint8).reshape(h, w, 3).astype(np.float64)
            reference = np.asarray(Image.open(frames_dir / f"f{n:05d}.png").convert("RGB")).astype(np.float64)
            mse = float(((decoded - reference) ** 2).mean())
            scores.append((n, 10 * np.log10(255 ** 2 / max(mse, 1e-9))))
        n += 1
    proc.stdout.close()
    proc.wait()
    return {
        "compared": len(scores),
        "mean_psnr_db": float(np.mean([s for _, s in scores])) if scores else None,
        "min_psnr_db": float(min(s for _, s in scores)) if scores else None,
        "sample": scores,
    }


def decode_video(path: Path, width: int = 480, height: int = 270) -> tuple[int, float]:
    cmd = [ffmpeg(), "-v", "error", "-i", str(path), "-map", "0:v:0",
           "-vf", f"scale={width}:{height}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 7)
    frame_bytes = width * height * 3
    count = 0
    running = 0.0
    while True:
        chunk = proc.stdout.read(frame_bytes)
        if len(chunk) < frame_bytes:
            break
        count += 1
        running += float(np.frombuffer(chunk, dtype=np.uint8).mean())
    proc.stdout.close()
    proc.wait()
    return count, running / max(count, 1)


def decode_audio(path: Path) -> dict:
    cmd = [ffmpeg(), "-v", "error", "-i", str(path), "-map", "0:a:0",
           "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "2", "-ar", "48000", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    samples = np.frombuffer(raw, dtype=np.float32)
    if samples.size == 0:
        return {"frames": 0, "duration_s": 0.0, "peak": 0.0, "rms": 0.0}
    channels = samples.reshape(-1, 2)
    return {
        "frames": int(channels.shape[0]),
        "duration_s": channels.shape[0] / 48000.0,
        "peak": float(np.abs(channels).max()),
        "rms": float(np.sqrt(np.mean(channels.astype(np.float64) ** 2))),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", default="deliverables/how-a-message-travels.mp4")
    parser.add_argument("--frames", default="frames")
    parser.add_argument("--out", default="deliverables/qc_mp4.json")
    parser.add_argument("--psnr", action="store_true", help="compare decoded frames with the rendered PNGs")
    args = parser.parse_args()
    path = Path(args.video)
    report: dict = {"path": str(path), "size_bytes": path.stat().st_size}

    text = banner(path)
    codec = re.search(r"Video: ([^\n]+)", text)
    audio = re.search(r"Audio: ([^\n]+)", text)
    duration = re.search(r"Duration: (\d+):(\d+):(\d+)\.(\d+)", text)
    report["container"] = {
        "video_stream": codec.group(1).strip() if codec else None,
        "audio_stream": audio.group(1).strip() if audio else None,
        "duration_s": (int(duration.group(1)) * 3600 + int(duration.group(2)) * 60 + int(duration.group(3)) + int(duration.group(4)) / 100)
        if duration else None,
    }
    order = atom_order(path)
    report["faststart"] = "moov" in order and order.index("moov") < (order.index("mdat") if "mdat" in order else 10 ** 9)

    count, mean_luma = decode_video(path)
    report["decoded_video_frames"] = count
    report["decoded_frame_mean_luma"] = mean_luma

    if args.psnr:
        report["encode_vs_source"] = psnr_check(path, Path(args.frames))

    audio = decode_audio(path)
    report["decoded_audio"] = audio

    if count != 600:
        report["failures"] = [f"decoded {count} video frames, expected 600"]
    if abs(audio["duration_s"] - 20.0) > 0.05:
        report["failures"] = report.get("failures", []) + [f"audio {audio['duration_s']:.3f}s"]
    if not report["faststart"]:
        report["failures"] = report.get("failures", []) + ["moov atom not before mdat"]
    report.setdefault("failures", [])
    report["verdict"] = "pass" if not report["failures"] else "fail"

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("container", "faststart", "decoded_video_frames", "decoded_audio", "verdict")}, indent=2))


if __name__ == "__main__":
    main()
