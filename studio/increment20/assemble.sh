#!/usr/bin/env bash
# Mux the rendered frames and the procedural score into the deliverable MP4.
set -euo pipefail
cd "$(dirname "$0")"

FFMPEG="${FFMPEG:-$(/home/user/b/.venv/bin/python -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')}"
OUT="${1:-deliverables/how-a-message-travels.mp4}"
mkdir -p deliverables

"$FFMPEG" -hide_banner -loglevel error -y \
  -framerate 30 -start_number 0 -i frames/f%05d.png \
  -i audio/sfx.wav \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high -level 4.1 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart -shortest \
  -metadata title="How a message travels from your phone to another person's phone" \
  -metadata comment="Illustrative reconstruction; simplified network, not a literal trace." \
  "$OUT"
echo "wrote $OUT"
