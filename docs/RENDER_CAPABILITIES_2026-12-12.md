# Render layer — capability extension (2026-12-12)

The engine previously could *plan* a cinematic explainer and *validate* a plan, but
the 2D renderer was declared `discovered` because the only implementation
assumed a Chromium/Playwright stack that is not present in this environment.
This increment adds a deterministic, dependency-light renderer and wires it into
the capability book. It builds on the existing plan/validate machinery; no
working module was rewritten.

## What was added

`video_engine/render/` — a compositor and its primitives:

| Module | Responsibility |
|---|---|
| `easing.py` | pure time→value maps (cubic, expo, spring, pulse) and keyframed `KeyTrack`/`ValueTrack`; deterministic, no wall clock |
| `text.py` | measured typography: glyph advances, optical tracking, greedy wrap, baseline paragraphs, word-run highlighting |
| `shapes.py` | resolution-independent vector helpers (rounded rects, rings, dashed lines, soft glows, luminous polylines) |
| `layers.py` | `VectorLayer`, `SpriteLayer`, `OccluderLayer`; depth-band compositing; source-over sprite paste; slab occlusion |
| `camera.py` | keyframed camera with per-band parallax, rotation, and a focus plane that drives per-band defocus |
| `transitions.py` | `crossfade`, `focus_handoff`, `occlusion_wipe`, `match_move` — each with a stated explanatory job |
| `audio.py` | deterministic procedural cue synthesis (whoosh, tick, ping, chime, sub drop, chirp, drone bed) and stereo mixing to WAV |
| `narration.py` | word-level timing grid (syllable heuristic + punctuation rests) and `fit_track` for authored durations |
| `scene.py` | the frame pipeline: draw bands → project through camera → defocus → merge far-to-near → downsample → finish |

`video_engine/capabilities.py` now probes these backends for real:

- `scene_render_2d` → `local_2d_renderer` (imports + a 64×36 smoke frame)
- `camera_choreography` → `camera_renderer` (projection + defocus on real pixels)
- `sound_design` → `sound_renderer` (stereo bus synthesis)

`ffmpeg` discovery also falls back to the static binary shipped with
`imageio-ffmpeg`, so the delivery path is probed even when ffmpeg is not on
`PATH`.

## Capability status (honest ladder)

`unavailable < discovered < runnable < tested < quality_verified`

At the end of this increment:

- `scene_render_2d`, `camera_choreography`, `sound_design` — `tested` (115 unit tests,
  0 failures, recorded in `.engine/capabilities.json`).
- `quality_verified` — **0 capabilities**. No named reviewer has approved a
  delivered artifact; unit tests cannot reach that rung by design.
- `three_d_render` — still `discovered` (no Blender binary); `character_animation`,
  `lip_sync`, `facial_performance`, `mechanical_simulation`, `speech_generation`,
  `music_generation`, `semantic_visual_review`, `auto_repair` remain `unavailable`.

## What this does *not* claim

- The renderer is a raster compositor, not a GPU scene graph; there is no real-time
  preview and no physics.
- Camera moves are authored keyframes; nothing solves a camera path from intent.
- There is no vision model in this environment, so QC is geometric and statistical
  (frame counts, temporal deltas, ink probes). Aesthetic judgement is not machine-verified.
- There is no speech backend. Narration is delivered as a word-timed caption track;
  the `explain` compiler records this in `delivery_notes` and downgrades the audio
  requirement from `speech_generation` to `sound_design` rather than silently
  promising a voice that does not exist.
- `semantic_visual_review` and `auto_repair` remain unavailable; defects are found by
  the numeric QC and by the editor, not by an automatic repair loop.

## Short-form runtime model

`Concept.duration_override` lets an authored short-form cut allocate measured
screen time per idea instead of `6 + 4 × difficulty`. The default long-form model is
unchanged; the 20-second test uses the override because five concepts at the
heuristic minimum would exceed the runtime budget by construction.
