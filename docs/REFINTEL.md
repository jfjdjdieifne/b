# Reference Intelligence & Editorial Understanding

A system that reads a reference film and produces **claims about craft** — with
timestamps, numbers and confidence — then turns those claims into an editorial
plan it is only allowed to execute if the engine can actually perform it.

It is deliberately *not* "extract 2,000 frames and call it learning". Frames are
not understanding. The unit of knowledge here is a **shot with measured events**,
and the unit of craft is a **technique card with evidence, conditions and a
measurable pass criterion**.

```
reference.mp4
     │
     ▼  probe + three-pass analysis (8 fps → native → motion)
Shot Event Graph  ──────────────►  mine.py  ──►  candidate techniques (evidence, timestamps)
     │                                              │
     │                                              ▼
     │                                        technique cards  (provenance: craft → observed → validated)
     │                                              │
     ▼                                              ▼
audio / continuity / structure              director.py  +  capabilities.json
                                                    │
                                                    ▼
                                            editorial plan  ──►  studio/explain spec  ──►  film
                                                    │
                                                    ▼
                                            verify.py  (5 tests, scored)
```

---

## 1. The seven layers, and where each one is actually measured

| # | Layer | Measured by | Output field | Honesty note |
|---|-------|-------------|--------------|--------------|
| 01 | Narrative | shot boundaries, shot durations, beat of information change (`light_change`, overlay on/off) | `shots[].events`, `structure.cut_rate_per_min` | the *intent* is inferred by a reader; the code supplies only the evidence |
| 02 | Visual language | palette/luma, colourfulness, edge density, saliency path, overlay proxy | `shots[].luma_key`, `colorfulness`, `framing_energy`, `overlay` | "map vs photo vs diagram" is NOT classified without an object model — flagged as a gap |
| 03 | Cinematography | per-pair 9-block affine field → translation + scale per shot | `shots[].camera.{type,px_per_s,zoom_total,scale_evidence}` | calibrated against a known pan and a known push in `synth.py` |
| 04 | Motion & animation | per-pair displacement, motion bursts, zoom accumulation, light changes | `shots[].events[]` | events are ordered and timed, not described |
| 05 | Editing grammar | spike detector (cuts) + run detector (dissolves/fades), continuity radius, match-cut test | `cuts[]`, `continuity_to_next` | cut vs whip-pan separated by motion-compensated residual |
| 06 | Audio | RMS envelope, onsets (spectral flux), silence runs, beat strength, level across cuts | `audio`, `sound_bridges[]` | speech/music split is a heuristic (flatness + beat); marked `confidence: 0.55` |
| 07 | Audience experience | saliency centroid path, hold times, event density per shot | `saliency_path`, `dur`, `events` | attention is approximated by visual weight, stated as such |

Every number in the graph is reproducible from the file. Nothing is written that
a timestamp cannot defend.

## 2. Three resolutions, not one sampling rate

* **Coarse (8 fps)** — structure. Finds candidate boundaries and camera moves.
  A 10-minute reference costs ~90 s on two cores.
* **Native (24–30 fps)** — the exact cut frame, and the transition type.
  Only the ±0.6 s around each candidate is decoded.
* **Motion** — inside each shot: bursts, zoom accumulation, light changes.

Multi-scale search is not optional: a 1-second dissolve is invisible at native
frame rate per-frame (change/frame ≈ 0.006) and obvious at 8 fps (change ≈ 0.18
across eight consecutive samples). This bit us; the detector now runs the
dissolve test on the coarse series and the spike test on both.

## 3. Shot Event Graph (schema `shot-event-graph/1`)

```json
{
  "shot": 3, "t_in": 3.983, "t_out": 5.983, "dur": 2.0,
  "in_transition": "hard_cut", "out_transition": "dissolve",
  "camera": {"type": "push_in", "px_per_s": [0.8, 0.4], "zoom_total": 0.755,
             "scale_evidence": -0.281, "confidence": 0.81, "method": "pairwise_affine"},
  "framing_energy": 0.0871, "colorfulness": 61.4, "luma_mean": 0.313,
  "saliency_path": [[0.48,0.52],[0.5,0.5]],
  "overlay": {"present": false, "confidence": 0.35},
  "events": [{"t": 4.0, "kind": "motion_burst", "peak_px_s": 88.3}],
  "audio": {"db_in": -14.2, "db_mid": -13.9, "db_out": -14.1, "onsets_in_shot": [4.4]},
  "continuity_to_next": {"photometric_distance": 0.41, "saliency_jump": 0.22,
                         "read": "deliberate_break", "motion_carries": false}
}
```

The graph is the *only* input the mining stage accepts.

## 4. Technique cards: knowledge, not notes

A card must carry what it is for, its mechanism, when to use it, when **not** to,
how to measure success, what the engine needs, and its evidence:

```json
{
  "id": "spatial_scale_transition",
  "functions": ["establish", "scale", "mechanism"],
  "mechanism": ["establish the wide context", "...", "land on a space that can carry the next beat"],
  "use_when": ["..."], "avoid_when": ["..."],
  "measure": {"continuity": "saliency jump < 0.12", "duration": "0.8-3.0 s of travel"},
  "requires": ["camera.push_in"],
  "ideal": ["scene.spatial_depth"],
  "fallback": "kinetic_typography",
  "evidence": [],
  "provenance": "craft",
  "status": "unverified"
}
```

Three rules are enforced in code (`techbank.validate`):

1. `provenance: "craft"` cards may **not** carry evidence. Evidence is attached
   only by `attach_evidence(ref, t_in, t_out, shot, what, confidence)` — i.e. from
   a measured shot in a real file.
2. `status: "validated"` is impossible without evidence.
3. `requires` is the **minimum** the engine needs to attempt the technique;
   `ideal` is what makes it land. Running the minimum while `ideal` is missing is
   an **approximation**, and every plan beat that does this says
   `approximation: true` plus the missing capability.

## 5. Creative synthesis, with the engine's limits wired in

`director.plan(brief, cards, caps)` scores every card for every beat:

```
score = 0.45·function_match + 0.25·runnable − 0.06·(approximation)
      + 0.18·duration_fit + 0.10·evidence
      − 0.45·times_already_used − 0.10·family_already_used
```

If the best card cannot run, the director substitutes the declared fallback, then
the best *runnable* card, and records `asked_for` + `missing`. It never claims a
move the engine cannot make. The current engine can run 14/14 cards **at minimum
strength** and almost none at full strength — that gap is the honest state of the
project, and `capabilities.json → build_priority` turns it into a work order.

## 6. The five tests (`python -m studio.refintel.cli verify`)

| Test | What is compared | Current result |
|------|------------------|----------------|
| Reconstruction | cut times, camera labels, transition types vs an answer key | **F1 1.00**, cut error **17 ms**, camera **100%**, transitions **100%** |
| Explanation | every shot carries a checkable, timed claim | **100%** answerable (6/6) |
| Transfer | a topic never seen, planned by the same rules | **7/7** feasible, 7 families, 0 silent promises |
| Innovation | similarity of the plan's technique sequence to a reference | max ratio **0.33** (must stay < 0.60) |
| Result | a rendered film measured with the same instruments | requires a delivered mp4 |

The answer key is `studio/refintel/synth.py`: a 12-second clip rendered with a
known edit — cut at 2/4/6, dissolve at 8, a push-in, a pan, a lower third, a beep
exactly on a cut, silence from 10 s. If the analyser ever drifts, the scorecard
falls first. That is the point: **the instruments are calibrated before they are
pointed at the work.**

## 7. What I could not do here, and what it costs

This sandbox has network access to package registries only — no Drive, no
YouTube. So the user's references could not be pulled, and no claim in this
document is derived from them. The library ships **empty of observations**, on
purpose: a card that says `provenance: craft` is telling the truth.

Everything needed to fill it is in place:

```bash
# 1. put the reference files in a folder (any mp4/mov/mkv/webm)
# 2. one command analyses all of them
.venv/bin/python -m studio.refintel.cli batch refs/

# → refs/_refintel/library.json    candidates with timestamps + evidence
# → refs/_refintel/*_graph.json    the Shot Event Graph for each film
```

Then, per candidate, `techbank.attach_evidence(...)` promotes it into a card, and
`verify.py` decides whether the technique transfers to a new subject before the
card earns `status: validated`.

## 8. Build order that unlocks the most techniques

From `data/capabilities.json`:

1. `parallax.multi_layer` — turns any still into a moving shot (3 techniques)
2. `camera.pull_out` — mirror of a move we already have (`object_to_environment`)
3. `edit.motion_match` — a transition the director asks for constantly
4. `audio.cue_timing` — sound bridges; cheapest large gain in perceived quality
5. `scene.spatial_depth` — fly-throughs and map-to-terrain; biggest lift, biggest cost

---

### بالعربي — الخلاصة

* ما قدرت أشاهد فيديوهاتك: الساندبوكس ما عندو وصول لـDrive ولا YouTube. ما بدي ألفّق تحليل مش مبني على قياس.
* بنيت النظام كامل: تحليل سبع طبقات، Shot Event Graph بأرقام وتوقيتات، بنك تقنيات بقواعد صارمة (ما في تقنية بتاخد "دليل" إلا من لقطة مقاسة)، مخرج آلي بيعرف حدود المحرك وبيرفض يوعد بشي ما بيقدر ينفذو، وخمسة اختبارات.
* المحرك معايَر: على فيديو إجابه معروفة، لقى القطعات الأربعة بخطأ ١٧ مللي ثانية، ووصف الكاميرا ١٠٠٪ صح، وميّز الـdissolve.
* الخطوة الجاية: نزّل ٣–٥ فيديوهات مرجعية بالشات (أو بأي مجلد بالمشروع)، وأنا أشغّل `batch` وأطلعلك مكتبة تقنيات موثقة بتوقيتاتها — وبعدها نربطها بالمحرك.
