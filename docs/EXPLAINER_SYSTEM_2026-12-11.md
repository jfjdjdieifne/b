# Cinematic Explainer Engine — Increment 2 (2026-12-11)

Mission extension: the engine's primary output is **education and explanation** — WWI, civilisations, geopolitics,
how the internet works, physics, biology, economics — rendered as cinematic explanation rather than slides.

This increment builds the two things such a system needs before it can render a single frame honestly:

1. **An epistemic gate** — what the film is allowed to claim, and how it must label it.
2. **A visual-strategy compiler** — which representation best explains each idea, whether the engine can render it,
   and what it degrades to when it cannot.

Both are pure Python, dependency-free, and covered by tests. Neither claims to research, render or review anything.

---

## 1. The pipeline

```
research (external: LLM + web provider, or a human)
        │  produces a dossier — sources, claims, concepts, causal edges
        ▼
validate_dossier()        epistemic gate   → errors block, warnings travel with the plan
        ▼
topological_order()       reading order    → what the viewer must understand first
        ▼
choose_representation()   visual strategy  → best honest visual per idea + availability + fallback
        ▼
planning.assess()         production gate  → can this engine render it, here, now?
        ▼
ExplanationPlan           ordered beats, evidence status per claim, labels, blockers
```

Code: `video_engine/explain/dossier.py`, `strategy.py`, `compiler.py`. CLI: `video-engine explain`.

---

## 2. The epistemic gate (`dossier.py`)

A dossier is data only — it never invents a source. Validation is split into **errors** (block production) and
**warnings** (travel with the plan and are shown to the reviewer).

| Rule | Severity | Why it exists |
|---|---|---|
| every claim cites ≥1 known source (`editorial` exempt) | error | an unsourced claim becomes a confident voice-over |
| sources need http(s) URL, publisher, retrieval date | error | a citation you cannot check is not a citation |
| `disputed` / `uncertain` claims need explicit `framing` | error | "historians disagree" must be in the film, not only in the notes |
| `reconstructed` claims need `reconstruction_note` | error | a reconstruction must say so on screen |
| a reconstruction may not set `visual_evidence` | error | never present recreation as archive |
| unknown prerequisite / claim / source references | error | dangling references break the argument silently |
| prerequisite cycles | error, names the cycle | an explanation that depends on itself explains nothing |
| runtime budget: Σ concept seconds ≤ 1.35 × target | error | 30 concepts in 90 seconds is not a film |
| source rights `unknown`/`unverified` | warning | blocks image use, not fact use |
| placeholder domains (`example.org` …) | warning | demo dossiers must announce themselves |
| concept with no takeaway, or no claims | warning | ungrounded explanation |
| causal edge scheduled after its effect | warning | incoherent argument |
| runtime far below target | warning | expect air, or the target is wrong |

Claim statuses: `established`, `disputed`, `uncertain`, `reconstructed`, `editorial`.
Anything but `established` is non-factual and must carry framing that surfaces in the compiled beat as
`label_required: true`.

Concept kinds drive visual strategy: `process`, `structure`, `causal_chain`, `comparison`, `magnitude`,
`geography`, `chronology`, `network`, `actor`, `abstract`.

`Concept.seconds_needed() = 6 + 4 × difficulty` (difficulty 1–5) is the runtime model used by the budget check.

---

## 3. The visual-strategy compiler (`strategy.py`)

Eleven representations, each tied to a capability that must be *runnable*:

| Representation | Medium | Capability | Best for | Must be labelled |
|---|---|---|---|---|
| `three_d_cutaway` | three_d | three_d_render | process, structure | yes — illustration |
| `three_d_assembly` | three_d | three_d_render | mechanism, structure | yes — illustration |
| `character_scene` | three_d | character_animation | actor, decisions | yes — reconstruction |
| `animated_diagram` | diagram | scene_render_2d | causal chain, process, network, abstract | no |
| `geo_map` | map | scene_render_2d | geography | no |
| `timeline` | timeline | scene_render_2d | chronology | no |
| `comparison_chart` | typography | scene_render_2d | comparison, magnitude | no |
| `typographic_statement` | typography | scene_render_2d | punctuation between ideas | no |
| `archive_footage` | archive | archive_acquisition | events that happened | **requires archival evidence** |
| `portrait_photograph` | photo | archive_acquisition | a real person | **requires archival evidence** |
| `generated_illustration` | generated_image | generative_image_provider | structure with no real image | yes — generated |

Selection returns **three facts at once**, so nothing is hidden:

* `intended` — the best visual for the idea (e.g. 3D cutaway for a process);
* `chosen` — the best visual the engine can actually render at the required status;
* `degraded` / `blocked_reason` — whether it fell back, and why, naming every capability tried.

`archive_footage` and `portrait_photograph` are **rejected outright** unless a claim behind the concept carries
archival visual evidence. This is the "never present generated or recreated material as authentic evidence" rule,
enforced in code rather than in a style guide.

---

## 4. The compiled plan (`compiler.py`)

Each beat carries: concept, kind, difficulty, seconds, prerequisites, the representation decision with its
rejection list, the claims behind it *with status and framing*, required on-screen labels, and whether it can be
produced. The plan ends with the capability blockers, naming the concepts they affect.

Real output, `examples/dossiers/july_crisis.json` (a **schema demonstration** with placeholder sources):

```
Explanatory film: The July Crisis and the outbreak of the First World War (general, en)
reading order: k1 > k6 > k2 > k3 > k4 > k5  | 6 beats, ~92s of 120s target
b01 [chronology, difficulty 1, 10s] Sarajevo, 28 June 1914 -> timeline [BLOCKED]
    takeaway: A single afternoon in Sarajevo started a five-week countdown.
b04 [chronology, difficulty 2, 14s] The ultimatum and mobilisation -> timeline [BLOCKED]
    claim (disputed, labeled): Russian mobilisation was read in Berlin as a decision for war.
producibility blockers:
  - scene_render_2d: discovered but not runnable: missing: entrypoint, playwright_module, numpy, pillow, chromium_browser, ffmpeg [concepts: k1, k6, k2, k3, k4, k5]
  - speech_generation: unavailable: ... [concepts: k1, k6, k2, k3, k4, k5]
=> BLOCKED: this plan cannot be produced on this machine as specified.
```

Full transcript: `docs/evidence/explain_compiler_2026-12-11.log`.

---

## 5. Tests

26 new tests in `tests/test_explain.py`; suite total **88 passing**.

| Area | Tests | Examples |
|---|---|---|
| epistemic gate | 11 | unsourced claim, disputed claim without framing, reconstruction claiming archival evidence, prerequisite cycle named in the error, runtime budget rejection, placeholder-source warning, strict-vs-tolerant parsing |
| reading order | 2 | prerequisites before dependents, determinism across input order |
| visual strategy | 6 | process prefers 3D cutaway, degraded fallback when unavailable, archive rejected without evidence, archive allowed with it, blocked reason names capabilities |
| compiler | 7 | invalid dossier yields no beats, beats carry claim status/labels, producibility follows capability state, blockers name concepts, deterministic output, "no frame has been rendered" |

---

## 6. Limitations (explicit)

1. **No research provider.** Nothing here searches the web, resolves citations or verifies a claim against a source.
   A dossier is authored outside and this module only refuses to build films from bad ones. Requirement "research a
   subject" is **not** implemented.
2. **Nothing is rendered.** `producible` means capability state only.
3. **The preference table is a heuristic**, not an aesthetic model. It encodes defensible defaults (a process is
   clearer in cross-section than in prose) and is expected to be tuned against real editorial review.
4. **No viewer-model, no attention prediction, no comprehension testing.** "Clear" is currently asserted by rule,
   not measured.
5. **No script/narration writing.** Beats carry takeaways, not prose; `speech_generation` is unbound.
6. **No archival rights workflow.** The gate only refuses footage without archival evidence; it cannot clear rights.
7. **Difficulty → seconds is a crude budget model** used to catch absurd plans, not to pace a real edit.

---

## 7. Next steps for the explainer system

1. **Research provider adapter** (search + fetch + extraction) writing dossiers, with deduplication, claim
   extraction and source-quality scoring. Every claim must survive a citation check before it reaches a dossier.
2. **Turn beats into a real script** (narration timing, sentence-level emphasis) and bind speech generation.
3. **Render the cheapest honest representation**: `animated_diagram` + `typography` through the existing
   Chromium/`build_scene.py` path. This is the shortest route from a compiled plan to a playable explainer.
4. **Comprehension check** — a beat-level "does this explain the idea without the viewer needing X?" rubric,
   applied before render and again on the encoded output.
5. **Archive acquisition with licence tracking**, feeding the `requires_evidence` rule with real material.
