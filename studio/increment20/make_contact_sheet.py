#!/usr/bin/env python3
"""A twelve-frame contact sheet for the QC record."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from PIL import Image, ImageDraw

from video_engine.render.text import FontBook

FONT_DIR = "Video Engine/01-engines/gold-explainer/gold/projects/ww1_v2_1_full_rebuild/source/assets/fonts"
TILE_W, TILE_H = 480, 270


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", default="frames")
    parser.add_argument("--out", default="deliverables/contact_sheet.png")
    args = parser.parse_args()
    folder = Path(args.frames)
    picks = [15, 75, 135, 195, 255, 315, 375, 435, 495, 555, 585, 599]
    tiles = []
    for frame in picks:
        path = folder / f"f{frame:05d}.png"
        image = Image.open(path).convert("RGB").resize((TILE_W, TILE_H), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (TILE_W, TILE_H + 22), (10, 14, 26))
        canvas.paste(image, (0, 22))
        draw = ImageDraw.Draw(canvas)
        mono = FontBook.from_directory(FONT_DIR).font("IBMPlexMono-Regular", 12)
        draw.text((10, 6), f"{frame / 30:05.2f}s  ·  frame {frame:03d}", font=mono, fill=(180, 196, 220))
        tiles.append(canvas)
    rows = 3
    cols = (len(tiles) + rows - 1) // rows
    sheet = Image.new("RGB", (cols * TILE_W + (cols + 1) * 12, rows * (TILE_H + 22) + (rows + 1) * 12), (6, 10, 18))
    for index, tile in enumerate(tiles):
        row, col = divmod(index, cols)
        x = 12 + col * (TILE_W + 12)
        y = 12 + row * (TILE_H + 34)
        sheet.paste(tile, (x, y))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"wrote {out} ({sheet.size[0]}x{sheet.size[1]})")


if __name__ == "__main__":
    main()
