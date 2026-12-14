# Engine Audit & Increment 1 — 2026-12-11

Repository under audit: **`jfjdjdieifne/g`**, branch **`arena/b2ef2032-g`** @ `9d45d22`
Work performed in: **`jfjdjdieifne/b`**, branch **`arena/3dc01639-b`** (this session's branch)
Deliverable: working code, tests, evidence — plus `docs/apply-to-g.patch`, one cumulative git patch that applies to `g` cleanly.

Increment 2 (cinematic explainer / visual explanation intelligence) is documented separately in
`docs/EXPLAINER_SYSTEM_2026-12-11.md`.

> Why the work is here: this session is pinned to one branch of one repository (`b`). Nothing has been merged,
> to `main` or anywhere else. The patch below is the transport back into `g`; see **Applying this to `g`** at the end.

---

## 1. What the engine actually is today (evidence, not opinion)

| Layer | State | Evidence |
|---|---|---|
| `video_engine` runtime core (models, continuity, task runner, adapters, CLI) | Works | 10/10 upstream tests pass on a clean clone (`python3 -m unittest discover -s tests`) |
| Chromium/Three.js scene renderer (`youtube_documentary/tools/build_scene.py`) | Real code, **not runnable in this sandbox** | needs `playwright`, `numpy`, `PIL`, a Chromium binary and `ffmpeg`; none were installed |
| Blender renderer (`blender_xyz.py`, `adapters/blender.py`) | Real code, not runnable here | `blender` not on PATH; renders authored `.blend` only |
| Encoded-output review (`engine/runtime/encoded_review.py`) | Real code | extracts frames + metadata; does **not** claim visual/listening review |
| Character rig / animation / facial / lip-sync | **Absent** | no skeleton, skinning, retargeting or blendshape code anywhere in the tree |
| Camera choreography generation | **Absent** | camera state is stored and validated; nothing solves a path |
| Speech / music generation | **Absent binding** | only a procedural SFX palette (`tools/synth_sfx_cine.py`) |
| Archive acquisition, generative providers, semantic visual review, auto-repair | **Absent** | no provider adapters |

Environment probe (this machine): Python 3.11.2, 2 CPUs, no GPU, no numpy/PIL, no Blender, no Chromium/Playwright,
no ffmpeg initially. `ffmpeg` was later installed from PyPI (`imageio-ffmpeg`) to prove the assembly path end-to-end.

**Conclusion:** the engine can validate plans and assemble/inspect finished media, but it cannot *make* a film.
The gap is not cosmetic — the ADAM brief is blocked on missing subsystems, not on schedule.

---

## 2. Defects found (each with a failing behaviour and a regression test)

### D1 — P0 — multi-segment assembly was impossible
`video_engine/adapters/ffmpeg.py::FFmpegAdapter.assemble` wrote each concat entry with a **literal `\n`**
(two characters) instead of a newline. ffmpeg's concat demuxer therefore saw one malformed path.

Real failure reproduced with ffmpeg 9.0.2:

```
Impossible to open '/tmp/e2e/seg1.mp4nfile'
Error opening input: No such file or directory
```

Fix: new `concat_entries()` helper emitting `file '<abspath>'\n`, single quotes escaped as `'\''`.
Test: `tests/test_ffmpeg_assembly.py` (3 tests) — asserts real newlines, no literal backslash-n, and correct escaping.
Verified live: 2 s + 1 s segments → 3.000 s MP4, `qc.status = pass`.

### D2 — P0 — a renderer reported itself "available" while unable to render
`ChromiumSceneAdapter.probe()` returned `available: True` whenever `tools/build_scene.py` existed and `python3` was on
PATH. On this machine it returned `True` with **no playwright, no numpy, no PIL, no Chromium**. That is exactly the
"code exists, therefore capability exists" failure the mission forbids — and the registry trusted it.

Fix: probe the real dependency chain (`entrypoint`, `python3`, `playwright_module`, `numpy`, `pillow`,
`chromium_browser`, `ffmpeg`) and report the failed checks in a `reason`.
Test: `tests/test_chromium_probe.py` (3 tests), including a direct regression of the false positive.

### D3 — P1 — re-probing erased quality verification
`CapabilityRegistry.probe_all` overwrote each record wholesale, so a later probe (or a broken dependency) silently
deleted `quality_evidence`. Fix: probes update `probe`/`probe_ok` and may demote `runnable`, but never revoke a
recorded artifact verification; `require()` now also fails loudly when the last probe failed.
Test: `tests/test_registry.py::test_reprobe_does_not_erase_a_verified_artifact`.

### D4 — P1 — a usable LLM plan crashed the parser
`ProductionJob.from_dict` passed director output straight into dataclass constructors: any unknown field
(`mood`, `lens`, `notes`, `intent`…) raised an opaque `TypeError`. Fix: unknown fields are collected into
`job.metadata["unrecognised_fields"]`; `strict=True` raises one error listing all of them.
Test: `tests/test_models.py` (3 tests).

### D5 — P1 — stale receipts survived changed inputs
`orchestrator.TaskRunner` fingerprints the task dict + handler id, while `sha256_file()` was defined and **never
used**. Editing an input asset, or deleting a rendered output, reused the old receipt and skipped the render.
Fix: fingerprint includes hashes of declared `inputs`; receipts are reusable only while declared `outputs` still exist;
a missing declared input is a hard error.
Test: three tests appended to `tests/test_orchestrator.py`.

### D6 — P2 — QC crashed or lied on unreadable frame rates
`inspect_delivery` did `float(rate[1])` on `avg_frame_rate`: `"N/A"` raised `ValueError`, `"0/0"` was treated as
0 fps and silently compared. Fix: `_parse_rate()` returns `None` for unknown rates, which becomes an explicit finding.
Unreadable container duration is a finding too.
Test: `tests/test_qc.py` (6 tests).

### D7 — P2 — the CLI probe described one adapter out of four
`video-engine probe` printed only the FFmpeg result, so "the engine is unavailable" and "ffmpeg is unavailable"
were indistinguishable. Fix: `probe` prints the full environment report (legacy `available`/`ffmpeg`/`ffprobe`
keys retained).

---

## 3. New capability: the engine now knows what it cannot do

Three new modules turn "we hope it works" into a gate with a reason.

### `video_engine/capabilities.py`
Evidence-backed capability book. Ladder: `unavailable → discovered → runnable → tested → quality_verified`.

* `runnable` requires a **passing environment probe** (`evidence["probe"]["ok"]`).
* `tested` requires **recorded passing tests** with counts.
* `quality_verified` requires `artifact`, `reviewed_by`, `reviewed_at`, `findings`, and a prior `tested` rung.
* You cannot skip a rung (`set_status` raises `CapabilityError`).
* Downgrades are allowed and are appended to `history`; evidence is never deleted.
* `probe_environment()` verifies the real chain per backend and explains every failure.
* `default_catalog()` declares 20 capabilities honestly — including 13 that are `unavailable` with the precise
  reason (no rig, no physics, no speech binding, no vision model, …).

### `video_engine/planning.py`
Maps a plan onto reality. Every shot `medium`, every action `verb` (and `mechanism`), every audio cue kind, and any
camera movement resolves to a capability. Anything unmapped becomes a blocker named `unmapped_medium:*`,
`unmapped_action:*`, `unmapped_audio:*` — never a silent pass.

```bash
python3 -m video_engine.cli coverage examples/jobs/adam_10s.json --root .
```

Real output on the ADAM 10-second brief (all five shots, verbatim in `docs/evidence/e2e_assembly_2026-12-11.log`):

```
plan adam-observatory-10s (5 shots): BLOCKED
  - camera_choreography: unavailable: ... nothing generates or interpolation-solves a camera path yet
  - character_animation: unavailable: no rigged asset, skeleton, skinning or animation retargeting code exists
  - facial_performance: unavailable: requires a facial rig and blendshape/shape-key system ... no rig exists
  - mechanical_simulation: unavailable: no physics engine integration or mechanism authoring exists
  - sound_design: unavailable: SFX synthesis exists inside build_scene.py but is not exposed as a tested capability
  - three_d_render: discovered but not runnable: blender executable not on PATH
```

### Supporting fixes
* `director.DirectorGateway.normalize_and_assess()` — normalize a plan **and** immediately test it against the book.
* `adapters/ffmpeg.py` — `inspect()` falls back to parsing ffmpeg's stream banner when `ffprobe` is absent, and marks
  the result `"source": "ffmpeg-banner"` so nobody mistakes the approximation for ffprobe.
  This is what made QC runnable in this sandbox.
* `cli.py` — new `capabilities` and `coverage` commands, `validate --strict` (continuity **and** coverage),
  meaningful exit codes (`0` pass, `1` findings/blockers).

---

## 4. Tests and execution evidence

```
$ python3 -m unittest discover -s tests
Ran 62 tests in 0.08s
OK
```

10 upstream tests unchanged and still green; 52 added:

| file | tests | file | tests |
|---|---|---|---|
| test_capabilities.py | 12 | test_ffmpeg_banner.py | 3 |
| test_planning.py | 8 | test_models.py | 3 |
| test_qc.py | 7 | test_orchestrator.py | +3 (total 5) |
| test_registry.py | 6 | test_cli.py | 4 |
| test_ffmpeg_assembly.py | 3 | test_chromium_probe.py | 3 |

End-to-end run on a **copy of the real `g` tree** (`git archive HEAD`), with ffmpeg from `imageio-ffmpeg`:

```
assemble -> /tmp/e2e/joined_av.mp4 156469 bytes
inspect  -> {"source": "ffmpeg-banner", "duration": "3.000", "streams": [["video",1280,720,"24/1",null],["audio",null,null,null,1]]}
qc       -> {"status": "pass", "findings": [], "duration": "3.000"}
```

Capability book with ffmpeg present, ffprobe absent:

```
summary: {"unavailable": 13, "discovered": 2, "runnable": 3, "tested": 2, "quality_verified": 0}
media_encode: runnable      media_inspect: runnable (mode=ffmpeg-banner)
scene_render_2d: discovered  three_d_render: discovered
```

Full transcript: `docs/evidence/e2e_assembly_2026-12-11.log`.

---

## 5. Honest capability matrix (this environment)

| Capability | Status | Why |
|---|---|---|
| plan continuity validation | tested | 5 tests, structural only |
| capability audit | tested | `test_capabilities.py` (12) + `test_cli.py` (4) |
| media encode (assemble) | runnable | ffmpeg present; e2e concat verified |
| media inspect / QC | runnable | ffprobe or banner fallback; metadata only |
| motion graphics (node) | runnable | node 22 present, no test yet |
| 2D/Three.js scene render | discovered | playwright, numpy, PIL, Chromium, ffmpeg missing |
| 3D render (Blender) | discovered | blender not installed |
| character animation | unavailable | no rig pipeline |
| facial performance / lip-sync | unavailable | depends on the rig |
| camera choreography | unavailable | nothing solves a path |
| mechanical simulation | unavailable | no physics integration |
| speech / music / sound design | unavailable | no binding, no tested module |
| archive acquisition | unavailable | no provider, rights unchecked |
| generative image/video providers | unavailable | no adapters |
| semantic visual review | unavailable | no vision model |
| auto repair | unavailable | depends on review + render capability |

**No capability is `quality_verified`.** Nothing has been reviewed as a film, because nothing has been rendered as
a film. That is the correct state.

---

## 6. Remaining limitations (unchanged by this increment)

1. The engine still cannot produce the ADAM brief: no rig, no facial system, no camera solver, no mechanism animation.
2. Nothing in this session rendered a 3D frame; this sandbox has no Blender, no Chromium, no GPU.
3. `scene_render_2d` needs an authored scene config — there is no text-to-scene authoring.
4. QC is metadata + (later) signal analysis; it does not judge performance, emotion or photographic quality.
5. Automated repair does not exist; blockers are reported, not fixed.
6. The soundtrack path (speech/music) is unbound in this environment.
7. `examples/jobs/adam_10s.json` is a **plan transcription of the brief**, not an official deliverable, and records
   that nothing in it has been rendered.

---

## 7. Next increments, in leverage order

1. **Camera choreography (real, GPU-free).** Deterministic interpolation of `camera_start → camera_end` baked into
   Three.js/Blender scene configs, with a test asserting the generated keyframes and an e2e render via
   `build_scene.py` in CI. Turns 5 shots of the ADAM plan from BLOCKED to satisfiable.
2. **Signal-level QC and repair loop on the encoded MP4.** Black/frozen-frame detection via
   `ffmpeg signalstats` / `blackdetect` / `freezedetect`, cut-boundary checks, then a repair pass that re-renders only
   the offending shot. No vision model needed and fully testable here.
3. **Scene authoring from plan → scene config** (primitives, lights, materials, typography, maps). This is the honest
   path to a *rendered* film without a character rig, and it is what `scene_render_2d` needs to leave `discovered`.
4. **Character pipeline as its own subsystem** (asset provenance → rig validation → clip retargeting → render), each
   stage gated by the capability book. Requires a licensed rigged asset; network/asset availability must be proven
   before promising anything.
5. **Provider adapter interface** for generative media with cost/quota accounting and explicit fallbacks.
6. **Archive acquisition with licence checks**, minimum: fetch → hash → rights record → citation.

---

## 8. Applying this to `g`

```bash
cd /path/to/g && git checkout arena/b2ef2032-g
git apply --3way /path/to/docs/apply-to-g.patch
python3 -m unittest discover -s tests -v      # expect 88 tests, OK
python3 -m video_engine.cli capabilities --root .
python3 -m video_engine.cli coverage examples/jobs/adam_10s.json --root .
```

Then append the progress entry below to `studio/ENGINE_PROGRESS_2026-12-11.md` and commit.

### Progress-log entry (ready to append)

```markdown
### 2026-12-11 — Capability truth + assembly repair (increment 1)
Commit: <sha in g after applying>
- Fixed P0: ffmpeg concat listing used a literal `\n`, so every multi-segment assembly failed. New `concat_entries()`;
  3 regression tests; verified end-to-end (2s+1s → 3.000s MP4, QC pass).
- Fixed P0: ChromiumSceneAdapter.probe() reported available with no playwright/numpy/PIL/Chromium. Now probes the real
  dependency chain and returns the failed checks.
- Fixed P1: re-probing erased quality_verified evidence; stale orchestrator receipts survived changed inputs;
  unknown plan fields crashed the parser; QC crashed on `N/A` frame rates; CLI probe covered only ffmpeg.
- Added `capabilities.py` (evidence-backed ladder with 20 declarations, 13 honestly unavailable) and `planning.py`
  (plan → capability gate). New CLI: `capabilities`, `coverage`, `validate --strict`.
- Tests: 10 upstream + 78 new = 88 passing. Evidence: docs/evidence/e2e_assembly_2026-12-11.log,
  docs/evidence/explain_compiler_2026-12-11.log.
- Increment 2: cinematic explainer pipeline (`video_engine/explain/`): dossier epistemic gate, visual-strategy
  compiler with archival-evidence rule, `video-engine explain` CLI, 26 tests. Nothing rendered or researched.
- Still blocked for the ADAM brief: character_animation, facial_performance, camera_choreography,
  mechanical_simulation, sound_design, three_d_render (blender absent). No capability is quality_verified.
```

---

## 9. Files changed in this increment

```
video_engine/capabilities.py        NEW  capability book + environment probe + honest catalog
video_engine/planning.py            NEW  plan → capability requirements/gate
video_engine/cli.py                 REWRITE  probe/capabilities/coverage/validate --strict, exit codes
video_engine/adapters/ffmpeg.py     FIX  concat_entries (newline), inspect banner fallback, probe mode
video_engine/adapters/chromium_scene.py FIX  honest dependency probe
video_engine/registry.py            FIX  ladder, probe_ok, quality_verified durability, back-compat API
video_engine/models.py              FIX  forward-compatible plan parsing (+strict mode)
video_engine/orchestrator.py        FIX  input hashes + output presence in receipts
video_engine/qc.py                  FIX  rate parsing, unknown-duration finding
video_engine/director.py            ADD  normalize_and_assess()
examples/jobs/adam_10s.json         NEW  plan transcription of the ADAM brief (explicitly unrendered)
tests/*.py                          52 new tests (see §4)
docs/ENGINE_AUDIT_2026-12-11.md     NEW  this document
docs/evidence/e2e_assembly_2026-12-11.log NEW  real execution transcript
video_engine/explain/               NEW  dossier, strategy, compiler (increment 2)
examples/dossiers/july_crisis.json  NEW  schema-demonstration dossier (placeholder sources)
docs/EXPLAINER_SYSTEM_2026-12-11.md NEW  increment 2 documentation
docs/evidence/explain_compiler_2026-12-11.log NEW  compiled-plan transcript
tools/install_media_toolchain.sh    NEW  reproducible ffmpeg bootstrap (PyPI, no root, no paid API)
```
