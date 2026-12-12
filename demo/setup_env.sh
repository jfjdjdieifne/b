#!/usr/bin/env bash
# Rebuild the headless render toolchain (the sandbox resets .venv and /home/user/build).
# Idempotent. Requires network to pypi + github only.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv 2>/dev/null || true
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet pillow numpy imageio-ffmpeg matplotlib \
    opencv-python-headless arabic_reshaper python-bidi fonttools
[ -d /tmp/g ] || git clone --depth 1 -q https://github.com/jfjdjdieifne/g.git /tmp/g
ln -sfn /tmp/g /home/user/g
[ -d .venv/lib/python3*/site-packages/bpy ] || .venv/bin/pip install --quiet "bpy==4.2.0"
# hash-verified headless system libraries (the engine's own bootstrap)
(cd /tmp/g/youtube_documentary && /home/user/b/.venv/bin/python tools/bootstrap_bpy_headless.py)
echo "toolchain ready: LD_LIBRARY_PATH=/home/user/build/blender_libs"
