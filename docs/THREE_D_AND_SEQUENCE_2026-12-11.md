# 3D rendering and sequence control — 2026-12-11

Two pieces of the engine that did not exist before: a renderer that produces **real 3D from a scene document**,
and a sequence layer that makes **repetition a test failure** instead of a matter of taste.

Everything here runs through `video_engine/`. Nothing is a standalone film script.

---

## 1. The complaint this answers

> «المحرك ما فيه 3D، ما يقدر يعمل مشاهد ثلاثية الأبعاد… والمونتاج الحلو بس أول دقيقة، وبعدها نفس الحركات بتتكرر.»

Two separate defects were named, so two separate subsystems answer them:

| Defect | Answer | Proof |
|---|---|---|
| No 3D; flat zoom on stills; boxes and rectangles | `video_engine/three_d` — authored geometry, moving camera, lighting, shadows, fog | `out/backbone_shot.mp4` rendered by `python3 -m video_engine.three_d render …` |
| Montage repeats after minute one | `video_engine/sequence` — shot grammar + anti-repetition audit, enforced in code | 20 × 10-minute plans, 0 violations, every minute 5–8 shot kinds, 6–8 camera moves, 18–41 distinct cards |

---

## 2. `video_engine/three_d` — how the pixels are made

```
scene.json
  └─ SceneSpec            validation: unknown shape / material / light / odd size → refuse
      └─ mesh_for()       primitives + procedural geometry, cached per shape+params
          └─ scene_triangles(t)   keyframed position/scale, rotation matrix, per-triangle material
              └─ clip_near()      triangles straddling the camera are clipped, not dropped
                  └─ _rasterize() z-buffer, perspective-correct barycentrics, screen bbox per triangle
                      └─ _shade() directional + point lights, Blinn specular, roughness/metallic,
                                  emission, orthographic shadow map, fog
                          └─ _background_image() sky gradient behind geometry
                              └─ _tonemap() ACES approximation + gamma
                                  └─ ffmpeg (libx264, yuv420p, faststart)
```

Camera moves are keyframed (`position`/`target`), with an optional deterministic shake built from summed
incommensurate sines, so a shot is reproducible frame for frame.

### Geometry is generative, not a box library

| Builder | What it makes | Typical use |
|---|---|---|
| `sweep` | closed 2D profile swept along a 3D path (rotation-minimising frames) | arches, conduits, cables, rails |
| `extrude` | profile extruded along Z with optional bevel | signage, plates, letters |
| `revolve` | lathed `[radius, height]` profile | dishes, drums, vessels |
| `loft` | stack of cross-sections with per-section scale/offset/rotation | towers with setbacks, hulls |
| `icosphere` | subdivided icosahedron with seeded noise displacement | data shards, debris, rock |
| `superellipsoid` | rounded-box family (`e1`,`e2`) | designed hardware, not a cube |
| `helix` | tube wound along a helix | fibre bundles, springs |
| `terrain` | fractal sine field with normals | ground that is not a flat card |

Set pieces in `sets.py` compose these: `arch()` (gothic-ish sweep), `arcade()` (receding run of arches),
`pylon()` (lofted setbacks), `dish()` (lathed paraboloid), `conduit()`, `shard()`, `ribbed_tunnel()`.

`examples/scenes/build_backbone.py` authors the proof shot from those pieces; `examples/scenes/backbone.json`
is the data it writes. The scene uses **no `box` and no `plane`** — `sweep`, `loft`, `revolve`, `icosphere`,
`torus`, `terrain` only.

### Measured cost (2 vCPU, no GPU)

| Output | Triangles | Samples | Seconds / frame |
|---|---|---|---|
| 640×360 | 29,176 after near clipping | 1 | ≈ 8.3 |
| 720×404 | same scene | 2 | ≈ 9.8 |

The proof clip (`out/backbone_shot.mp4`) is 6 s at 640×360/24 fps (144 frames), rendered in 1,191 s on 2 vCPU
(8.27 s/frame). The 8.3 s figure is the *current* one: fixing the light falloff and the winding bug made the
shader do real work on every face instead of skipping half of them.

Consequence, stated plainly: a 1080p30 minute of this backend is not affordable on this host. Shots must be
short, resolution chosen deliberately, and triangle budgets designed — that is a production decision, not a bug.

### Honest limits of the 3D backend

* Direct lighting only; **no global illumination, no reflections, no refraction, no soft area-light penumbra.**
* One orthographic shadow map from the first directional light; point lights do not cast shadows.
* No textures, no normal maps, no transparency sorting, no skinned meshes, no character rigs.
* Motion blur and depth of field come from jittered samples, so they cost linearly.
* It renders a **scene document**; it does not invent cinematography, story or staging.


---

## 2b. A second backend: Mitsuba 3.9.1 (path tracing the same scene document)

A scene document is not tied to the rasterizer. `video_engine/three_d/mitsuba_backend.py` translates the same
`SceneSpec` into a Mitsuba scene dictionary and renders it with the `path` integrator in the `scalar_rgb` variant
(CPU, single thread — `llvm_ad_rgb` cannot initialise LLVM on this host).

```
python -m video_engine.three_d render examples/scenes/backbone.json \
    --out out/backbone_mitsuba.mp4 --backend mitsuba --spp 24 --scale 0.375 --exposure 1.9
```

Material mapping: `metallic ≥ 0.35` → `roughconductor` (Al, α = roughness²); `emission > 0` → `diffuse` plus a
spherical `area` emitter at the object centre (only for compact, roughly round emitters — see below); otherwise
`roughplastic`. Sky = `constant` background. Camera = `thinlens` when the scene has an aperture, `perspective`
otherwise. Geometry is baked in world space per frame (0.02 s) instead of using animated scene-graph transforms.

### Measured cost (2 vCPU, no GPU, single-threaded)

| Resolution | spp | Seconds / frame |
|---|---|---|
| 640×360 | 32 | 4.9 |
| 640×360 | 64 | 7.7 (scene 2.6 s) |
| 640×360 | 128 | 18.2 |
| 480×270 | 16 | 1.6 |
| 480×270 | 24 | 2.4 |

A 72-frame 480×270 clip at spp 24 renders in 160 s (2.22 s/frame): `out/backbone_mitsuba.mp4`, 3 s of film. Quality is honest: spp 16 is visibly grainy, spp ≥ 96
is clean enough to judge lighting, and there is no denoiser (`oidn` is not available in this build).

### Four geometry bugs the path tracer exposed (all fixed at the source)

The rasterizer tolerated these; a path tracer does not. They are the reason the same meshes now look different
in *both* backends, and they are covered by `MeshIntegrityTests`:

1. **Inverted winding** — `primitives.mesh_for("torus")` had 0 % of face normals agreeing with its shading
   normals, so every shadow ray started under the surface and the mesh self-shadowed to black.
   Fixed in `_finalise`: flip faces so they agree with the normal field.
2. **Caps referencing a vertex past the ring** — the fan cap pointed at index `len(ring)`, which existed but
   belonged to a different ring, spraying triangles across the object. Fixed in `procedural._cap`, which now
   appends the centroid it references.
3. **Degenerate triangles** — a duplicated profile point left zero-area triangles whose geometric normal is `(0,0,0)`,
   which is a NaN in most shaders (white speckle over every surface). Zero-area faces are now dropped, and
   zero-length vertex normals fall back to the direction away from the centroid.
4. **Ring winding** — `_connect_rings` produced inward-facing quads (measured: 0 % outward on a test tube).
   Fixed, with caps oriented by Newell's polygon normal against the sweep tangent.

Also learned: an emissive *long* object (a conduit, an arch) must not get a spherical stand-in light — the sphere
sits inside neighbouring geometry and every shadow ray flickers. Stand-in lights are now only created for compact
emitters (bbox aspect ≤ 2.5).

### Limits, stated plainly

* CPU-only, single-threaded on this host: no real-time anything.
* No denoiser; noise is linear in samples.
* No volumetric scattering, no mesh emitters, no sky textures (the `sky` plugin is absent from the build).
* The two backends do **not** share a photometric scale yet: a `--exposure` multiplier per render is required
  (raster 0.6, Mitsuba ≈ 1.9 for this scene). That is an open calibration item, not a hidden fudge.
* The rasterizer uses inverse-square falloff for point lights as of this round, so one rig now produces
  comparable images in both backends.

---

## 3. `video_engine/sequence` — variety as a constraint

`plan(seconds, bank, profile=…)` walks the film beat by beat; each beat draws a **technique card** from the
project's own bank (`technique_db_94cards.json`: 94 cards, 7 engine-ready, 87 still `concept`). A shot cannot be
invented — it must be justified by a card, and cards that have no engine yet are flagged `needs_engine` so the
film's real producibility is visible instead of implied.

Rules (see `Rules`): no camera move returns within 3 shots; no transition within 2; a shot kind never repeats
back to back; no more than 2 consecutive shots through one lens; no more than 3 consecutive shots from one
backend; a card may not exceed 30 % of any minute; a source may not exceed 60 % of any minute
(the handoff's "this is becoming a template, not a cocktail"); every minute keeps ≥ 5 shot kinds, ≥ 1 shot
≤ 1.2 s, and a duration spread ≥ 30 % of the mean.

### Grounded in the project's measured references

Numbers below are read from `MOTION_LAB`, `TRANSITION_ATLAS` and `DIRECTING_RULEBOOK v1.3` — they are
measurements of the reference videos, not estimates:

| Reference | Cuts/min | Mean shot | Soft transitions | Cut context (in / into / mixed / out of motion) |
|---|---|---|---|---|
| Vaping (27:27) | 4.0 | 3–8 s | many, smoke wipes | — |
| WW2 P1 (13:45) | 15.0 | 3.1–5.3 s by act | 17.3 % | 43.2 / 27.2 / 16.5 / 13.1 % |
| WW2 P2 (15:32) | 9.7 (7.1 in the last act) | up to 39.8 s | 14.7 % | — |

These are encoded as `PROFILES` (`magnates`, `oversimplified`, `oversimplified_slow`) and as the masking
distribution used when a cut is hidden (`in_motion`, `into_motion`, `mixed`, `out_of_motion`). The planner reports
the achieved cut rate and soft share in `audit.stats`, so a profile is a target that is **measured back**, not a
claim.

### Repetition is a failing test

`audit()` returns named violations (`REPEAT_MOVE`, `REPEAT_KIND`, `REPEAT_TRANSITION`, `CARD_DOMINANCE`,
`SOURCE_DOMINANCE`, `FEW_KINDS`, `NO_SHORT_SHOT`, `MONOTONE_RHYTHM`, `LENS_RUN`, `BACKEND_RUN`, `PROFILE_DRIFT`).
`plan()` never silently ships a violating sequence: if an attempt leaves violations, `plan_robust()` retries with a
derived seed and returns the best attempt with `ok: false` and `attempts` recorded.

Measured result on this machine after the final tuning: **10 seeds × 600 s → 0 violations**, zero relaxations, and
per-minute variety of 5–7 shot kinds (the audit floor is 5), 6–8 camera moves and 18–41 distinct cards.


---

## 3b. The junction compiler (`video_engine/sequence/edit.py`)

A film is not shots; it is the joins between shots. That layer now exists, and it is a *measurement* layer rather
than an effects menu.

```
ShotRender(a) ─┐
               ├─ boundary_features()  → what the two frames actually share
ShotRender(b) ─┘        │
                        ├─ choose_transition() → kind + the number that justified it
                        └─ render_transition() → the frames that sit between the shots
                                                  └─ assemble() → Film (frames + junction audit)
```

### What is measured at a junction

| Feature | How | Why it matters editorially |
|---|---|---|
| subject centre / radius / confidence | centroid of the brightest *localised* mass (not a percentile — that misses small hot objects) | the eye is already parked there; a transition can carry it |
| screen motion per shot | displacement of that subject across the shot's last two (or first two) frames | two shots moving the same way can be joined with momentum |
| luminance and colour shift | whole-frame means | a new world with a new exposure cannot be hard-cut without a jolt |
| `world` tag | declared by the caller | a transition that crosses worlds must say so |

### The decision order (a cut is the default)

0. **`cut`** — if the two boundary frames are already continuous (mean absolute difference < 2 %), there is
   nothing to bridge and blending them would be work the eye cannot see. This fires on a camera handoff inside a
   single continuous move, and it is the correct answer there.
1. **`match_shape`** — subject within 12 % of frame centre *and* radius ratio 0.6–1.7, with confidence > 0.3 in
   both frames → radial iris centred on the subject.
2. **`whip`** — both shots have displacement > 0.004 of frame and direction cosine > 0.5 → directional slide with
   motion smear; the direction is the measured one, not a constant.
3. **`zoom`** — radius ratio ≥ 1.8 or ≤ 0.55 → scale + cross-dissolve, i.e. the camera push continues across
   the cut.
4. **`dip`** — declared world change *and* luminance delta > 0.06 → dip through black/white.
5. **`cut`** — nothing measurable in common. This is the majority case and that is correct.

Two further guards keep the edit from becoming a template:

* **one subject, not a pool** — the subject is the largest *connected* bright blob, so two unrelated bright objects
  cannot average into a false "continuity" (pooling every bright pixel was the first version, and it was wrong);
* **no repeat** — if the top choice repeats the previous junction and a second relationship also holds, the second
  is used and `repeat_avoidance: true` / `instead_of` is recorded. If nothing else holds, the cut stays and says so.

Every junction is written to JSON with its features and its `rule`, so "why is there a whip here" has an answer
that is not "looked nice".

### Measured demo

`examples/scenes/build_edit_demo.py` renders one continuous camera move, splits it into two shots (a camera
handoff), then cuts to a different framing of the same subject. Output: `out/edit_demo.mp4` (5.83 s, 384×216,
24 fps, 140 frames, 474 KB) plus `out/edit_demo.json`.

Compiled junctions, verbatim from the audit:

| Junction | Kind | Rule | Evidence |
|---|---|---|---|
| arcade_wide → arcade_push | `cut` | frames already continuous | frame distance 0.004 |
| arcade_push → core_close | `match_shape` | subject continuity | subject distance 0.035, radius ratio 1.40, centre [0.253, 0.368] |

Rendered frames are cached in `out/edit_cache/` (git-ignored), so re-cutting after a change to the *edit* costs
0.7 s instead of 15 minutes of re-render. The 144-frame source took 898 s to render the first time.

### What this layer does *not* do yet

* The transitions are 2D bridges between rendered frames. A true camera handoff that keeps travelling through
  geometry (a portal / match-move through a wall) needs the two shots to share a 3D camera path — the scene
  document can express that, the compiler does not exploit it yet.
* No archival footage, photographs, documents, maps or typography are ingested: `video_engine/explain` chooses
  those representations and gates them on capability, but only `three_d_render` has a renderer today.
* Nothing is driven by audio yet: cuts land on a planned beat grid, not on a measured waveform.

---

## 4. Tests

`python3 -m unittest discover -s tests` → **140 tests, OK**.

* `tests/test_three_d.py` (20): geometry validity and normals, procedural builders, loft arity, camera basis,
  degenerate camera, frame shape/range, motion between frames, supersampling, **shadow map darkens ground under
  an occluder**, near-plane clipping keeps large surfaces, odd dimensions refused by the encoder, capability probe.
* `tests/test_sequence.py` (14): each audit rule is provoked deliberately (repetition, card dominance, monotone
  rhythm, no short shot, few kinds), clean sequences pass, planner determinism, seed variety, hook length,
  measured profiles respected, masking follows the atlas, `needs_engine` honesty.

## 5. What is still missing (stated, not hidden)

1. **A card → shot compiler**: the sequence chooses a card and a backend for each shot; it does not yet translate
   each card's `params` into a concrete scene document. That is the next module, and it is where a card like
   `smoke_wipe` becomes real footage instead of a label.
2. **87 of 94 cards are `concept`** — the planner flags them, so a 3-minute film currently reports most of its
   shots as not-yet-producible. That number is the honest readiness of the bank.
3. **No text, narration, music or sound design** in the 3D backend.
4. **No QC pass on the rendered 3D clip** (no frame-by-frame review yet); it is a render, not a `quality_verified`
   artifact.
