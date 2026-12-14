#!/usr/bin/env bash
# Install a usable ffmpeg without root, without apt and without any paid API.
#
#   bash tools/install_media_toolchain.sh
#   export PATH="$HOME/.local/bin:$PATH"
#   python3 -m video_engine.cli probe
#
# It installs the PyPI wheel `imageio-ffmpeg`, which bundles a static ffmpeg
# build, and symlinks the binary onto PATH.
#
# Limitations you must not paper over:
#   * the wheel ships ffmpeg only, not ffprobe. video_engine/adapters/ffmpeg.py
#     then inspects media by parsing ffmpeg's stream banner and marks the result
#     ("source": "ffmpeg-banner"). For full ffprobe data install ffprobe from
#     your distribution or a CI image.
#   * the bundled binary is a third-party FFmpeg build; its licence is FFmpeg's
#     (LGPL/GPL depending on the build). Record it in your asset/provenance log
#     if you ship it.
#   * this provides encoding/assembly/QC only. It does not make Blender,
#     Chromium, Playwright, character rigs or camera choreography available.
set -euo pipefail

DEST="${DEST:-$HOME/.local/bin}"
PIP_FLAGS="${PIP_FLAGS:---user}"
mkdir -p "$DEST"

if ! python3 -c "import imageio_ffmpeg" >/dev/null 2>&1; then
  echo "installing imageio-ffmpeg (PyPI) ..."
  python3 -m pip install --quiet $PIP_FLAGS imageio-ffmpeg \
    || python3 -m pip install --quiet --break-system-packages imageio-ffmpeg
fi

FFMPEG_PATH="$(python3 -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')"
ln -sf "$FFMPEG_PATH" "$DEST/ffmpeg"

echo "ffmpeg -> $DEST/ffmpeg ($($DEST/ffmpeg -version | head -1))"
if command -v ffprobe >/dev/null 2>&1; then
  echo "ffprobe: $(command -v ffprobe)"
else
  echo "ffprobe: NOT installed - QC will use the ffmpeg-banner fallback"
fi
echo "next: export PATH=\"$DEST:\$PATH\" && python3 -m video_engine.cli capabilities"
