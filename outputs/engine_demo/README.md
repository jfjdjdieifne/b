# Engine demo — 16s cartographic (v3 design study)

**Produced by the real engine, not by hand-made mockups.**

Source: `jfjdjdieifne/g` → `youtube_documentary/tools/ww2demo_v3.py`
(registered in `engine/ENGINES.json` as `cartographic_continuity`, status `partial`)

| File | What |
|---|---|
| `escobar_ww2drive_v3_design_test.mp4` | 16s · 1920×1080 · 24fps · H.264 + AAC |
| `filmstrip_16s.jpg` | 2fps filmstrip of the whole film (engine's own output) |
| `QA_dossier.json` | engine's `reference_motion.py` analysis |
| `motion_metrics_0.5s.json` | per-0.5s camera metrics (zoom/pan/rotation) |
| `director_PLAN_escobar.md` | output of `tools/director.py` on the demo script |
| `frame_*.jpg` / `f_*.jpg` | stills |

## Environment fixes needed
- No system ffmpeg → used `imageio_ffmpeg` bundled binary (engine's own fallback).
- `ww2demo.py` hardcodes ROOT `/home/user/g` → symlinked.
- No Chromium → WebGL renderers (`render_webgl_profile.mjs`, `build_scene.py`) not runnable here.
