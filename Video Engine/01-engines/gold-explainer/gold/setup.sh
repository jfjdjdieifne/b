#!/usr/bin/env bash
set -euo pipefail
GOLD_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE="$(cd "$GOLD_DIR/../.." && pwd)"
python3 -m pip install --upgrade pip
python3 -m pip install -r "$GOLD_DIR/requirements.txt"
python3 - <<PY
import json, PIL, numpy, scipy, imageio_ffmpeg, cv2, shapely, jsonschema
from pathlib import Path
print('GOLD dependencies OK')
print('ffmpeg:', imageio_ffmpeg.get_ffmpeg_exe())
print('opencv:', cv2.__version__)
print('shapely:', shapely.__version__)
schema=json.loads(Path('$GOLD_DIR/scene_beat.schema.json').read_text())
ledger=json.loads(Path('$GOLD_DIR/example_beat_ledger.json').read_text())
jsonschema.Draft202012Validator(schema).validate(ledger)
print('beat schema + example OK')
PY
PYTHONPATH="$WORKSPACE" python3 -m unittest discover -s "$GOLD_DIR/tests" -v
python3 "$GOLD_DIR/validate_beat_ledger.py" "$GOLD_DIR/example_beat_ledger.json"
PROJECT_SOURCE="$GOLD_DIR/projects/ww1_v2_1_full_rebuild/source"
PYTHONPATH="$PROJECT_SOURCE" python3 - <<'PY'
import mapkit, fxkit
print('WWI project mapkit/fxkit imports OK:', mapkit.GEO)
PY
python3 "$GOLD_DIR/reference_study/coverage_audit.py"
