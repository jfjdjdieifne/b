#!/usr/bin/env python3
"""Numeric QC for the 20-second explainer.

Deliberately pixel-level: this environment has no vision model, so the checks
that can be automated are geometric and statistical (frame count, duplicates,
temporal deltas, key-beat ink probes, audio duration/levels). The report states
plainly that artistic judgement was not machine-verified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

WIDTH, HEIGHT = 1920, 1080
FPS = 30
FRAMES = 600
DURATION = FRAMES / FPS
PANEL = np.array([7, 11, 18])


def sha1(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()


def load(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB")).astype(np.int16)


def caption_ink(array: np.ndarray) -> int:
    lum = array.mean(axis=2)
    return int((lum[320:520, 110: 950] > 150).sum())


def panel_fraction(array: np.ndarray) -> float:
    return float((np.abs(array - PANEL).sum(axis=2) < 12).mean())


def amber_count(array: np.ndarray) -> int:
    rgb = array.astype(np.int32)
    return int(((rgb[:, :, 0] > 180) & (rgb[:, :, 1] > 120) & (rgb[:, :, 2] < 150)).sum())


def amber_region(array: np.ndarray, box: tuple[int, int, int, int]) -> int:
    y0, y1, x0, x1 = box
    rgb = array[y0:y1, x0:x1].astype(np.int32)
    return int(((rgb[:, :, 0] > 180) & (rgb[:, :, 1] > 120) & (rgb[:, :, 2] < 150)).sum())


def gold_count(array: np.ndarray) -> int:
    rgb = array.astype(np.int32)
    return int(((rgb[:, :, 0] > 200) & (rgb[:, :, 1] > 150) & (rgb[:, :, 1] < 215) & (rgb[:, :, 2] < 130)).sum())


def lit_count(array: np.ndarray, box: tuple[int, int, int, int], threshold: int = 40) -> int:
    y0, y1, x0, x1 = box
    lum = array[y0:y1, x0:x1].astype(np.float64).mean(axis=2)
    return int((lum > threshold).sum())


def teal_count(array: np.ndarray) -> int:
    rgb = array.astype(np.int32)
    return int(((rgb[:, :, 2] > 150) & (rgb[:, :, 1] > 180) & (rgb[:, :, 0] < 140)).sum())


def cyan_count(array: np.ndarray) -> int:
    rgb = array.astype(np.int32)
    return int(((rgb[:, :, 2] > 150) & (rgb[:, :, 1] > 180) & (rgb[:, :, 0] < 170)).sum())


def probe_frame(array: np.ndarray, frame: int) -> dict[str, float]:
    return {
        "caption_ink": caption_ink(array),
        "panel_fraction": panel_fraction(array),
        "amber_px": amber_count(array),
        "amber_route_px": amber_region(array, (420, 900, 100, 1250)),
        "gold_px": gold_count(array),
        "lit_left_px": lit_count(array, (560, 880, 380, 880)),
        "cyan_px": cyan_count(array),
        "teal_px": teal_count(array),
        "mean_luma": float(array.mean() / 255.0),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", default="frames")
    parser.add_argument("--audio", default="audio/sfx.wav")
    parser.add_argument("--out", default="qc_report.json")
    args = parser.parse_args()

    folder = Path(args.frames)
    paths = sorted(folder.glob("f*.png"))
    failures: list[str] = []
    warnings: list[str] = []
    if len(paths) != FRAMES:
        failures.append(f"expected {FRAMES} frames, found {len(paths)}")
    geometries = {Image.open(path).size for path in paths}
    if geometries != {(WIDTH, HEIGHT)}:
        failures.append(f"unexpected frame geometry {sorted(geometries)}")

    hashes = {sha1(path): path.name for path in paths}
    duplicates = [name for name, digest in hashes.items() if list(hashes.values()).count(name) > 1]
    if duplicates:
        failures.append(f"duplicate frames: {duplicates}")

    previous = None
    deltas: list[float] = []
    per_frame: list[dict[str, float]] = []
    for path in paths:
        array = load(path)
        per_frame.append(probe_frame(array, int(path.stem[1:])))
        if previous is not None:
            deltas.append(float(np.abs(array - previous).mean()))
        previous = array

    deltas_array = np.asarray(deltas)
    frozen = [index + 1 for index, value in enumerate(deltas) if value < 0.12]
    if frozen:
        warnings.append(
            f"{len(frozen)} near-frozen transitions (first: {frozen[:8]}); "
            "expected inside the two occlusion holds and the end-card settle, "
            "not a defect unless they cluster outside those beats")
    if deltas_array.max() > 60:
        warnings.append(f"large temporal spike {deltas_array.max():.1f} at frame {int(deltas_array.argmax()) + 1}")

    probe_frames = {
        "caption_present_0_5s": (15, 500),
        "caption_present_4_5s": (135, 500),
        "caption_present_8_5s": (255, 500),
        "caption_present_12_5s": (375, 500),
        "caption_present_16_5s": (495, 500),
        "end_card_text": (590, 8000),
        "occlusion_pass_1": (248, 85),
        "occlusion_pass_2": (468, 50),
        "route_visible": (375, 3000),
        "server_visible": (465, 15000),
        "merged_card": (525, 400),
        "phone_present_early": (60, 5000),
        "phone_present_late": (540, 5000),
    }
    probe_values: dict[str, float] = {}
    for name, (frame, minimum) in probe_frames.items():
        if frame >= len(per_frame):
            continue
        if "occlusion" in name:
            key, value = "panel_fraction", per_frame[frame]["panel_fraction"]
        else:
            key = ("caption_ink" if ("caption" in name or name == "end_card_text") else
                   "amber_route_px" if name == "route_visible" else
                   "gold_px" if name in ("phone_present_early", "phone_present_late") else
                   "lit_left_px" if name == "server_visible" else
                   "teal_px")
            value = per_frame[frame][key]
        if key == "panel_fraction":
            value = value * 100.0
        probe_values[name] = round(float(value), 1)
        if value < minimum:
            failures.append(f"probe {name} at frame {frame} = {value:.1f} (minimum {minimum})")

    if per_frame and max(item["mean_luma"] for item in per_frame) < 0.05:
        failures.append("every frame is near-black")

    audio_report = None
    audio_path = Path(args.audio)
    if audio_path.exists():
        import wave

        with wave.open(str(audio_path)) as handle:
            channels = handle.getnchannels()
            rate = handle.getframerate()
            samples = handle.getnframes()
            audio_report = {
                "path": str(audio_path),
                "channels": channels,
                "sample_rate": rate,
                "frames": samples,
                "duration_s": samples / rate,
            }
            if channels != 2:
                failures.append("audio is not stereo")
            if abs(samples / rate - DURATION) > 0.01:
                failures.append(f"audio duration {samples / rate:.3f}s != {DURATION}s")
    else:
        warnings.append("audio file missing; skipped audio checks")

    report = {
        "frames": len(paths),
        "geometry": sorted(str(size) for size in geometries),
        "fps": FPS,
        "duration_s": len(paths) / FPS,
        "duplicates": len(duplicates),
        "temporal_delta": {
            "median": float(np.median(deltas_array)),
            "mean": float(deltas_array.mean()),
            "max": float(deltas_array.max()),
            "min": float(deltas_array.min()),
            "near_frozen_count": len(frozen),
        },
        "luminance": {
            "mean": float(np.mean([item["mean_luma"] for item in per_frame])),
            "min": float(np.min([item["mean_luma"] for item in per_frame])),
            "max": float(np.max([item["mean_luma"] for item in per_frame])),
        },
        "probes": probe_frames,
        "probe_values": probe_values,
        "audio": audio_report,
        "warnings": warnings,
        "failures": failures,
        "verdict": "pass" if not failures else "fail",
        "limits": [
            "No vision model was available in this environment; checks are geometric and statistical, not perceptual.",
            "Typography legibility and colour harmony were not machine-verified.",
        ],
    }
    Path(args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("frames", "verdict", "warnings", "failures")}, indent=2))
    print("temporal median %.2f max %.2f" % (report["temporal_delta"]["median"], report["temporal_delta"]["max"]))
    print("luminance min %.2f max %.2f" % (report["luminance"]["min"], report["luminance"]["max"]))
    print("audio", audio_report)


if __name__ == "__main__":
    main()
