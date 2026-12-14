# GOLD Engine — agent entry point

**Purpose:** reusable, reference-led 2D/2.5D explainer-video system. A new agent should start here, not by searching scattered project files.

## Read order (required)

1. `standards/EXPLAINER_VISUAL_SYSTEM.md` — constitutional visual law; overrides all templates.
2. `STYLE_BIBLE.md` — what premium execution means and the shared grammar of the observed references.
3. `DIRECTING_DECISION_TREE.md` — how to go from narration to correct objects, camera, and transitions.
4. `ENGINE_HANDOFF.md` — build workflow, project files, tests, QC, and approval states.
5. `reference_study/README.md` and `reference_study/OBSERVATIONS_AR.md` — study index and evidence from the user's 16 clips.
6. For each selected technique, read its own note and run its tests. `reference_study/TEXT_MATCH_CUT.md` is the entry point for the requested text match cut.
7. For a specific project, read its `projects/<project>/README.md`, beat sheet, source notes, and asset provenance before opening renderer code.
8. Create each project's ledger from `example_beat_ledger.json`; validate its structure against `scene_beat.schema.json` and run `python3 validate_beat_ledger.py <ledger.json>` for cross-field checks. The validator is deliberately not a substitute for human frame-by-frame review.

## Directory map

- `timeline.py` — scene timeline / frame evaluation / render / encode for the existing Pillow-based renderer.
- `audio.py` — reusable VO/music/SFX score object. Project-specific audio exceptions live in the project folder.
- `patterns.py` — **legacy, approved WWI V2 units**, with regression constraints. They are not a generic scene template and must not be used as a V2.1 visual base.
- `text_match_cut.py` — registered text-match transition primitive with strict semantic/shape checks.
- `scene_beat.schema.json`, `example_beat_ledger.json`, `validate_beat_ledger.py` — project beat-ledger contract, worked example, and cross-field validator.
- `requirements.txt`, `setup.sh` — dependency and reproducible setup/check entry point.
- `standards/` — constitution, directing rules, motion lab, method, and earlier technique bank.
- `reference_study/` — manifest, full 0.5s visual ledgers/contact sheets, 15fps event strips, motion metrics, observations, and previous full reference analyses.
- `projects/ww1_v2_1_full_rebuild/` — new independent WWI V2.1 treatment and source pack; no reused V2 video shots.

## Source and claim policy

- The videos in `reference_study/manifest.json` are owned/source items in the Drive folder `مراجع تعليمية`; only their visual grammar is learned. Do not reuse them as footage or copy distinctive compositions shot-for-shot.
- The original WWI V2 is a quality benchmark, not a V2.1 base. Preserve its source and mix; regression-test its patterns if editing them.
- No AI-generated imagery for the WWI project. Use authored vector/2.5D assets or real, sourced archive.
- No factual statement, date, border, casualty number, or money value without source and confidence/qualification.
- An automated metric cannot certify human visual quality. A future agent must produce review evidence and wait for user approval before calling a render final.
