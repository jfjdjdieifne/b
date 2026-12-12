# Universal Video Engine — runtime core

This package is the deterministic execution boundary between Arena's AI director and the rendering toolchain. It is intentionally not an AI model: Arena supplies structured story/shot plans; this package validates continuity, invokes adapters safely and records machine-checkable delivery properties.

## First commands

```bash
python3 -m video_engine.cli probe                      # real dependency probe, per backend
python3 -m video_engine.cli capabilities               # evidence-backed capability table
python3 -m video_engine.cli capabilities --json --save .engine/capabilities.json
python3 -m video_engine.cli validate path/to/job.json
python3 -m video_engine.cli validate path/to/job.json --strict   # continuity + capability coverage
python3 -m video_engine.cli coverage path/to/job.json  # can this plan actually be produced?
python3 -m video_engine.cli explain path/to/dossier.json      # research dossier -> ordered explanation plan
python3 -m video_engine.cli explain path/to/dossier.json --json --save plan.json
python3 -m video_engine.cli qc path/to/final.mp4
python3 -m unittest discover -s tests -v
```

`bash tools/install_media_toolchain.sh` installs ffmpeg from PyPI (no root, no paid API) if the machine has none;
without ffprobe the adapter falls back to parsing ffmpeg's stream banner and labels the result `"source": "ffmpeg-banner"`.

## Capability truth

`video_engine/capabilities.py` is the single source of truth for what the engine can do. The ladder is
`unavailable -> discovered -> runnable -> tested -> quality_verified` and it is enforced, not decorative:

* `runnable` needs a passing environment probe of the **real** dependency chain (a file on disk is not enough);
* `tested` needs recorded passing tests with counts;
* `quality_verified` needs a delivered artifact, a named reviewer, a timestamp and findings, after `tested`.

`python3 -m video_engine.cli coverage job.json` maps every shot medium, action verb, mechanism, audio cue and camera
move onto that book. Anything the engine cannot do comes back as a blocker with a reason and the shots affected —
never as a silent pass, never as a storyboard.

State at 2026-12-11 (see `docs/ENGINE_AUDIT_2026-12-11.md`): plan validation and media encode/inspect are real and
tested; 2D/3D renderers are `discovered` (dependencies absent); character animation, facial performance, camera
choreography, mechanical simulation, speech/music, archive and generative providers, semantic review and auto-repair
are `unavailable` with recorded reasons. No capability is `quality_verified`.

## 3D and sequence (added 2026-12-11)

Two new engine subsystems, both renderer-agnostic:

* `video_engine/three_d/` renders **authored 3D** on CPU with no GPU, no browser and no Blender:
  scene JSON -> world transforms -> near-plane clipping -> z-buffer triangle raster -> per-pixel normals ->
  directional/point lighting with Blinn specular -> orthographic shadow map -> fog and sky gradient ->
  ACES tone map -> ffmpeg. Geometry is generative (`sweep`, `extrude`, `revolve`, `loft`, `icosphere`,
  `superellipsoid`, `helix`, `terrain`) plus authored set pieces (arch arcades, lofted pylons, lathed dishes,
  conduits, shards). Run `python3 -m video_engine.three_d render scene.json --out out/shot.mp4`.
* `video_engine/sequence/` turns beats into a shot list under **hard anti-repetition rules**: no camera move or
  transition returns inside a window, no card exceeds a share of any minute, no source exceeds the handoff's 60 %,
  every minute keeps five or more shot kinds and at least one short cut, and the rhythm spread stays alive.
  Run `python3 -m video_engine.sequence plan --seconds 180 --bank <technique_db.json> --out out/sequence.json`.

Honest limits: the 3D backend has direct lighting, one shadow map, no global illumination, no skinned meshes and
no textures; it renders what a scene document describes and does not invent cinematography. The sequence layer
enforces variety and pacing, not taste. See `docs/THREE_D_AND_SEQUENCE_2026-12-11.md`.

## Explainer pipeline

`video_engine/explain/` compiles a research dossier (sources, claims, concepts, causal edges) into an ordered
explanation plan. It enforces two gates: an **epistemic** one (unsourced claims, unlabelled disputes, reconstructions
posing as archive all fail) and a **productional** one (does a runnable representation exist for each idea?). Every
beat carries the claims behind it with their status, the representation chosen, whether it degraded, and the labels
the film must show. See `docs/EXPLAINER_SYSTEM_2026-12-11.md`.

Not implemented there: web research, citation verification, narration writing, and rendering. The compiler refuses
bad dossiers; it does not produce good ones.

## Directing principle

The unit of planning is the story beat, not the sentence and not the shot. The director interprets every line, identifies the viewer takeaway and causal relationships, then selects the medium that best communicates the idea. Several sentences may form one beat; a single complex sentence may need multiple shots. Shot transitions explicitly carry continuity state so visual evidence can flow from one scene into another.

## Current implementation boundary

Implemented here: typed job/shot models, structured plan normalization, shot graph and continuity validation, safe subprocess invocation, FFmpeg assembly/metadata inspection, CLI and unit tests.

Also implemented: evidence-backed capability book with enforced status gates and environment probing, plan-to-capability
coverage gating, input-hash-aware resumable receipts, metadata QC with an ffmpeg-banner fallback, and honest adapter
probes.

Not yet implemented or verified: LLM reasoning itself, web research provider, Blender scene generator, character rig/animation, facial performance, lip-sync, mechanical simulation, automatic camera choreography, archive search/download, speech generation, music generation, semantic visual review and automatic repair. Those must be added as tested adapters; do not advertise them as available until a cloud smoke test renders and reviews real output.

## Render safety

Subprocesses are argv-based and never use shell=True. Adapters must validate all paths and options, avoid executing model-generated shell text, and write artifacts into an isolated per-job workspace. Keep secrets in the cloud secret manager, never in job JSON or Git.
