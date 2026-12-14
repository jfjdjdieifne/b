# Text Match Cut — reference, design contract, implementation, QC

## What it is

A **text match cut** carries a particular word, date, numeral, label, or its shape from one visual world to the next. It is not merely two text layers cross-fading, a generic wipe, or replacing one unrelated word with another. The outgoing and incoming cues must share a deliberate screen-space registration and a semantic relation. At the handoff, the viewer sees the same anchor occupy the same place, scale, baseline, orientation, and motion direction while its context/material changes.

Observed reference grammar in this folder:

- **R11, ~12.5–15.5s:** the year on a built timeline changes in the same location/scale, while the timeline structure and water/port motif remain. The date changes; the frame grammar stays.
- **R13, ~8.0–11.0s:** `THE VAULT` is built over the vault model, then a bright directional handoff moves into the calendar/document world. The exact handoff is not a pure glyph-to-glyph cut; its transferable lesson is that the word is physically anchored to the object and the transition is caused by entering/turning that object.
- **R02, ~0.5–2.0s and R12, ~2.5–3.5s:** years/large type form inside an existing visual field before the world changes; text is part of the scene, not a floating title card.

These examples are **not the same effect**: R11 is a registered date replacement, R13 is text-to-object/portal continuity, and R02/R12 are text build-ons. Keep the taxonomy explicit so an agent does not call every wipe a match cut.

## Three modes — choose by meaning

1. **Exact text lock (preferred when the same word/year persists).** Keep the same word in the same normalized box while the background, map, document, archive, or material changes beneath it. The old and new text alpha shapes should overlap strongly (IoU ≥ 0.72). The text surface may change from ink to light, paper to metal, or flat type to map label, without changing the read.
2. **Text-to-object match.** Align a word's silhouette, axis, or negative space to an object/route/portal in the next world. The word can hand its role to the object, but a specific semantic bridge is required. This is geometry/meaning matching, not an exact text lock.
3. **Designed text morph (separate from match cut).** Use only when the source and target words are meaningfully related and individual letters have planned correspondences. Build glyphs/paths deliberately. Do not hide unrelated strings in a crossfade and call it a match cut.

## Timing / staging recipe

- **Before the cut:** introduce the anchor in a fully legible context; settle its position and motion. Establish its word/date meaning before asking the viewer to decode a transformation.
- **Register:** fit both text layers to one normalized anchor box; match baseline, size, tilt, perspective, and travel vector. Preserve the intended word; do not stretch glyphs just to force the boxes to match.
- **At the handoff:** keep the word crisp while the incoming environment reveals directionally behind it. The “match” needs a clear stable instant (usually 2–4 frames at 30fps); the type material can change during this lock window if the alpha silhouette stays aligned.
- **After the cut:** continue the camera/element vector into the new scene, then release the lock and let the incoming surface take over. Hold the new state long enough to read.
- **Sound:** place a restrained transition cue on the verbal/visual handoff only when the sound has a cause (page turn, stamp, metal, pass-through). Do not force a whoosh at every transition.

## Implementation

`text_match_cut.py` provides:

- `MatchSpec` — source/target strings, shared normalized anchor, direction, edge softness, text-lock interval, semantic link, and minimum shape overlap.
- `render_text_match_cut(outgoing_bg, incoming_bg, outgoing_text, incoming_text, progress, spec)` — registers both transparent type layers into the same box, checks alpha-mask IoU, reveals the new scene along a directional mask and blends the type material while the anchor stays fixed.
- `make_match_spec(...)` — helper for the exact same-word/date case.

The renderer deliberately does **not** generate a story or choose a word automatically. The scene author must select a meaningful anchor and separate the text layers from the backgrounds. For text-to-object and designed-morph modes, use a scene-specific handoff function with an explicit semantic link; do not bypass the validation by lowering the overlap threshold casually.

## Hard failure / anti-patterns

- Different words, different baseline and different direction all changing at once: unreadable, not a match cut.
- A flash concealing a bad alignment: fail.
- Reusing one arbitrary word merely because it has a similar shape: fail without a semantic link.
- Stretching a word to fit the destination: fail; adjust camera/layout or design a true morph.
- Crossfading two unmatched glyphs into a ghosted double: fail.
- Cutting while the word is moving one way and restarting the next shot with a reverse vector: fail unless the reversal is the actual story action and is shown clearly.
- Letting the typography stay legible for fewer than ~2 frames at 30fps: fail.

## Review checklist

1. Can a viewer identify the outgoing word before the cut?
2. Is its screen-space anchor stable through the exact handoff? Check 12 frames before and after at native size.
3. Does the target keep the same baseline/scale/orientation and coherent motion vector?
4. Does the text still mean the same thing, or is the transformation explained by the scene?
5. Is the incoming scene readable after the transition, with sufficient hold?
6. Is any text clipped, stretched, doubled, or obscured by the transition edge?
7. Does the transition survive with audio muted? The visual relation must be clear without narration/SFX.
8. Does a 30fps scrub reveal a one-frame jump/flash/alpha seam?

## Reproducible test

Run `python3 -m unittest engine.gold.tests.test_text_match_cut` from `/home/user`. Tests cover identical-string validation, semantic-link validation, shape alignment, valid composition, output dimensions, and refusal of mismatched exact-text inputs. A pass certifies the primitive's invariants, not the artistic quality of any specific cut; human native-resolution review remains mandatory.
