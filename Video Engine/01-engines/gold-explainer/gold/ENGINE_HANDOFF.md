# GOLD Engine — complete operating handoff for a future agent

The next agent should be able to enter with no previous chat context and understand where to start, what is allowed, how to design, how to render, and how to verify. Read `README.md` first; this file is the procedural companion.

## 1. Environment / invariants

- Project root: `/home/user/engine/gold/`.
- Outputs and caches: `/home/user/build/` (scratch/render outputs may be excluded from workspace snapshots; never store the only copy of a source/approved artifact there).
- Shared standards: `standards/`; reference observations: `reference_study/`; project sources: `projects/<project>/`.
- Final user-facing delivery lives in the user's Drive folder when requested. Keep the durable source, notes, schema, tests, and QA evidence in `engine/gold/`.
- Never edit an existing source branch or mix unless the user expressly authorizes that exact edit. For WWI V2.1, protect original V2/V3/V5.1 assets and mixes; use `projects/ww1_v2_1_full_rebuild/` only.
- The user’s visual constitution overrides every style guide or example. References teach grammar, not shot copying.
- Do not claim “frame-by-frame human checked” if only a detector/sample report exists. Do not claim “final” before user approval and full playback review.

## 2. Start-up read sequence

1. `README.md`.
2. `standards/EXPLAINER_VISUAL_SYSTEM.md` and `standards/DIRECTING_RULEBOOK.md`.
3. `STYLE_BIBLE.md` and `DIRECTING_DECISION_TREE.md`.
4. `reference_study/README.md`, `OBSERVATIONS_AR.md`, plus the particular reference strip/contact sheet for the required technique.
5. The target project's `README.md`, voice/timing source, shot treatment, asset provenance, and branch restrictions.
6. Relevant pattern/API source and tests. Run tests before relying on a primitive.

## 3. From VO to build (mandatory order)

### Gate A — source truth

- Find the exact current VO, transcript/word timings, SFX/music stems, claims, and source list.
- Verify exact durations/offsets; do not reconstruct from memory or a previous render.
- Assign stable asset IDs and source/provenance to every archive/map/image.
- Write down factual uncertainties and prohibited claims before drawing.

### Gate B — beat ledger

For every spoken phrase or meaningful sound, write an entry in the scene-beat schema. Each entry names: exact words and time, intent, actor/action/target, intended visual evidence or metaphor, scene-world, layer stack, camera path, text, color/material, transition in/out, and QC checks. Validate the ledger with `python3 engine/gold/validate_beat_ledger.py <ledger.json>` before rendering.

A beat is not a cut. A single long scene may contain several beat rows, each with a different action/camera state. Conversely, a true evidence cut can be a standalone beat. Avoid both extremes: one static picture for an entire paragraph, and arbitrary cuts every word.

### Gate C — art direction / treatment

- Choose a small number of visual worlds that fit the actual content: atlas, evidence page, physical mechanism, product/object world, archival/live action, human/emotional image, or an authored metaphor.
- For each world, draw a blockout with all layers, object attachments, camera waypoints, light direction, typography, and exit anchor.
- The shot treatment must say why each object is the correct visual, not just what to draw.
- Plan at least one appropriate mode change per major section; don't force all scenes into the same map/card/diagram.
- Specify every text match cut as exact lock, text-to-object, or designed morph. Run its validator and inspect the frame strip.

### Gate D — small review render

- Build a 5–12s prototype of the highest-risk movement/transition at delivery aspect ratio, 30fps, target finish, and representative type size.
- Inspect native-resolution stills, all rendered frames in the excerpt, and normal-speed playback. Validate timing, camera acceleration, object persistence, map geometry, word legibility, crop, transition vector, visual richness, and all layer motion.
- Do not begin a full-resolution full-duration render if the representative shot is still a flat card/slideshow or if the camera path has not been inspected.

### Gate E — full render / audio

- Use `gold/timeline.py` or a project-local renderer. `timeline.Video` expects `Scene` objects with `t0`, `t1`, and a frame function. It writes resumable JPEGs under `/home/user/build/gold/<build>/frames/` and encodes with the bundled FFmpeg selected by `imageio-ffmpeg`.
- Start at 1280×720 and 30fps for complex Pillow scenes unless a measured test proves higher resolution is safe. A previous 1920×1080 render was killed; don't repeat that before benchmarking.
- Render one heavy job at a time; use resumable frame files and separate scratch directories. Record exact dependency versions and render parameters in `build_meta.json`.
- Preserve the VO and SFX routing selected by the user. Remove/retain music only as explicitly specified. Never let SFX mask the VO; run loudness/true-peak checks.

### Gate F — QC and delivery

1. Automated frame integrity: dimensions/FPS/duration, missing frames, decode errors, black frames, duplicate/frozen spans, overexposure, clipping, type within safe frame, audio present and correctly timed.
2. Motion review: sample every 0.5s and inspect all cut/whip/flash/text-match event strips at high frame rate; compare scene vectors and object anchors.
3. Visual review: watch full cut at normal speed; then inspect each transition, every number/date/document, each map label, and each emotional/archival moment at native resolution.
4. Audio review: listen end-to-end, not only to waveform metrics. Check VO continuity, SFX cause/level, music-bed rule, tails, and channel layout.
5. Fact review: cross-check dates/borders/numbers/labels against primary or reputable sources; qualify estimates.
6. Save review report, coverage ledger, full render metadata, and outstanding caveats in the project folder.
7. Upload to Drive if requested; verify the uploaded asset opens/plays. Provide Drive link(s). Say “review cut” until the user approves it.

## 4. Existing engine and reusable modules

- `timeline.py`: scene timing, render, encode, still preview and contact sheet. It uses the shared `engine/fxkit.py`; note that its generic patterns are still Pillow/RGB-oriented.
- `audio.py`: procedural music/SFX `Score`. Use only when the project requests it; do not replace original VO/SFX without approval.
- `patterns.py`: legacy gold patterns extracted from approved WWI V2. Keep them regression-identical; do not treat them as the default design palette for V2.1 or future unrelated films.
- `text_match_cut.py`: exact same-word/date, registered text handoff. Unit tests: `PYTHONPATH=/home/user python -m unittest engine.gold.tests.test_text_match_cut -v`.
- `reference_study/study_clips.py`: full video decode, 2fps contact ledger, 8Hz optical-flow triage.
- `reference_study/micro_review.py`: 15fps event strips around detected edits/motion peaks.
- `reference_study/coverage_audit.py`: coverage audit. Current 16-clip study: 14,599 decoded frames, 1,047 half-second samples, 108 motion/edit strips, PASS.

## 5. Technology and reproducibility

Required packages are listed in `requirements.txt`; bootstrap with `bash engine/gold/setup.sh`. Keep rendering deterministic where possible: fixed seeds for noise/particle systems, stable frame-time functions, no per-frame random redraws without a seeded time model, and explicit fonts/asset versions. Build frame N from absolute time N/FPS, not from accumulated state, so a frame can be re-rendered in any order. Unit-test motion primitives and negative cases.

## 6. Meaning of a successful gate

An automated PASS only means the checked invariant passed. It does not prove taste, narrative clarity, historical truth, legibility on a real phone, or that a cut feels professional. Human review and user approval are separate, required steps.
