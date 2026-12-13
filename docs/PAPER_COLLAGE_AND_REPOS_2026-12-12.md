# Paper collage, four candidate repos, and what actually ran — 2026-12-12

## 1. The four repos the brief named, checked rather than trusted

| Repo | Size / licence | What it actually is | Verdict on this host |
|---|---|---|---|
| `yzsp-studio/vox-style-video-generator` | 191 KB, MIT, 2★ | a **text-only skill**: `SKILL.md` (111 lines) + three reference docs. No renderer, no dependencies | **Executed** — its production rules are implemented in `video_engine/collage` |
| `Vincentwei1021/video-talkcraft` | 66 MB, licence `NOASSERTION`, 2.8k★ | 108 motion recipe cards (markdown with exact timings and easings) + a Remotion/Playwright runtime | **Cards executed, runtime blocked** — Playwright needs Chromium |
| `vincentsch/explainroo` | 13 MB, MIT, 1.6k★ | a real engine: Kokoro voice, Whisper word timings, a canvas renderer driven through `playwright-core` | **Blocked** — renderer is a browser page; no Chromium can be installed |
| `nexu-io/openmotion` | **1 GB**, Apache-2.0, 19.7k★ | a full-stack agentic video studio (TypeScript app, 300+ Motion.md guides) | **Not attempted** — a 1 GB application stack, not a component that fits this host |

The exact blocker, measured rather than assumed:

```
$ npx --yes playwright-core@1.63.0 install chromium
Error: Failed to download Chrome for Testing 153.0.8010.12 (playwright chromium v1243)
Error: Download failure, code=1
```

The browser binary comes from a CDN that this sandbox cannot reach (outbound access is limited to
GitHub, npm and PyPI). Every repo whose renderer is a web page — talkcraft, explainroo, and by
extension openmotion — therefore cannot produce a frame here. Saying otherwise would be a false
capability claim.

## 2. What was executed instead

`video_engine/collage/` is a paper-collage compositor written against the vox skill's rulebook and
three talkcraft cards. The rules that are enforced in code, not just followed by eye:

| Rule (source) | Implementation |
|---|---|
| layers: background → carrying paper → subject → fixers/labels | `Element.depth`, drawn in depth order with unequal parallax |
| a parent must settle before its child enters | per-element `enter` times; the builders stage them in causal order |
| pins, tape and stamps come **last** | they are authored after the item they fix, and only then |
| routes grow from a moving nib, never fade in | `_route` draws a dash-offset path with a live nib and an arrowhead |
| text is masked, never distorted | `draw_tracked` reveals letter by letter with tracking |
| 10–20 % punch-ins, no floating zooms | `Camera.lerp` between keyed positions inside the board |
| callout = dot → 45°/horizontal line → label, strictly serial (talkcraft `callout-line-label`) | `_callout`, three non-overlapping beats |
| charts unfold from paper (talkcraft `bar-chart-growth`) | `_bars`, staggered growth with labels following |

Files: `video_engine/collage/board.py` (materials, elements, camera, encoder),
`examples/scenes/build_escobar_intros.py` (the three art directions and the combined reel).

## 3. Output: three 30-second openings of one script, plus a combined reel

Same five-beat sheet (hook → route → machine → war → fall), three visual languages:
`vox` (paper evidence board), `talkcraft` (flat studio, type + callouts), `studio` (quiet
editorial: one idea per beat, small arrows, word-sync captions).

| File | Length | Size | Frames | S/frame |
|---|---|---|---|---|
| `out/escobar_intro_vox.mp4` | 30.0 s | 2.46 MB | 720 | 0.107 |
| `out/escobar_intro_talkcraft.mp4` | 30.0 s | 0.96 MB | 720 | 0.110 |
| `out/escobar_intro_studio.mp4` | 30.0 s | 1.87 MB | 720 | 0.105 |
| `out/escobar_combined.mp4` | 24.3 s | 1.45 MB | 584 | — |

The combined reel is assembled by `video_engine/sequence/edit.py`, i.e. the junctions are compiled
from measurements of the boundary frames, and the audit is in `out/escobar_combined.json`:

| Junction | Kind | Rule | Evidence |
|---|---|---|---|
| vox_hook → talkcraft_route | `zoom` | scale progression | radius ratio 0.091 (out) |
| talkcraft_route → studio_fall | `cut` | chosen to avoid a second zoom | subject distance 0.75, colour shift 0.72 |

## 4. Honest limits

* No narration yet: the three openings are silent and carry type only. The script exists; the voice
  is a separate step (Arabic TTS, then word-level timing to drive the reveals).
* No audio bed, therefore no cut-on-beat: the beats sit on a 6-second grid, not on a waveform.
* The portrait is a single archival-style still found through image search; every other element is
  drawn, and nothing pretends to be archival footage.
* 640×360 at 24 fps is a review resolution, not a delivery one.
* The collage board is 2D with parallax; it is not a 3D set, so a camera cannot travel *through* it.
