# studio/refintel — reference intelligence

Reads a reference film and produces evidence-backed craft knowledge, then plans
new films with only what the engine can actually execute.

```bash
# analyse one reference
.venv/bin/python -m studio.refintel.cli analyze path/to/ref.mp4 --out out/ref1

# analyse a whole library and mine techniques
.venv/bin/python -m studio.refintel.cli batch refs/

# plan a film from a brief (see verify.TRANSFER_BRIEF for the shape)
.venv/bin/python -m studio.refintel.cli plan brief.json

# run the five marked tests (renders its own answer key first)
.venv/bin/python -m studio.refintel.cli verify
```

* design and honesty rules: `docs/REFINTEL.md`
* technique cards: `data/techniques.json`
* engine limits that gate every plan: `data/capabilities.json`

Dependencies: `numpy`, `pillow`, `imageio-ffmpeg` (ffmpeg ships inside the last one).
