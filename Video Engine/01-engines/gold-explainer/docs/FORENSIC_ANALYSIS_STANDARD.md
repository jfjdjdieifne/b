# Forensic reference analysis — evidence standard

This file upgrades the reference notes from style advice to an auditable production evidence base. **A recommendation is not evidence.** Do not turn a vague visual impression into a generator prompt or a copied effect.

## Unit of analysis

The smallest record is an **element track** within a shot: one identifiable item (background world, hero object, text, map route, foreground occluder, light/grain, camera movement, or audio cue) followed across a continuous time interval. A single shot can have many records. A record may describe a held item only if its continued presence is visible in the cited evidence.

## Required provenance on each claim

Every factual observation or proposed reusable technique must point to:

1. `ref` (`R01`–`R16`) and exact Drive file ID from `manifest.json`.
2. Start/end timecode, not just a video-level label.
3. Evidence artifact and locator: overview frame time, event-strip page/row/frame timestamp, or a freshly extracted source frame. Prefer raw-source frames for critical details.
4. The literal visible fact, described without inferred intent.
5. A separate interpretation/inference, with confidence (`high`, `medium`, `low`) and the reason for that confidence.
6. Whether reviewed from the source video, a 2fps overview, or a 15fps event strip. Never call a downsampled image a full-resolution source-frame inspection.

No source/timecode means no production rule. When an element cannot be read, log `unresolved`; do not guess the wording, material, or action.

## Element/layer record — required fields

For every element track, capture:

- **Identity/function:** stable ID; what kind of element it is; the spoken concept/action it supports (if known).
- **Geometry:** normalized bounding box `[x,y,w,h]` with origin top-left; center; aspect ratio; screen-space vs world-space; perspective/vanishing relation; crop/bleed and safe-area behavior.
- **Appearance:** exact visible color samples or an explicit approximate label; edge/line weight; fill/texture; material; contrast against immediate background; shadow/highlight; opacity/transparency; typography family only if identifiable (otherwise visual description), case, weight, tracking, alignment, baseline, and line breaks.
- **Depth/compositing:** z-order, occlusion relationships, attachment target, mask/edge treatment, parallax group, and whether the element is a real source asset, graphic, or uncertain.
- **Motion:** first visible time, last visible time, key observed positions/scale/rotation/opacity, direction and speed as measured or estimated, easing only when supported by enough samples, and whether it is object motion, camera motion, a cut, or unresolved.
- **State/action:** entry state → action → settled state, including ordering relative to other elements. Record overlaps and holds; do not compress a sequential action into one sentence.
- **Audio relation:** exact VO word/event and time only when audio timing is available; otherwise say `audio not verified`.
- **Transition relation:** outgoing anchor, incoming anchor, what actually matches (text, geometry, direction, object, texture, sound, or none), boundary time range, and whether it is a cut, dissolve, wipe, morph, or uncertain.
- **Reuse boundary:** abstract principle that can transfer, details that are reference-specific, and original/sourced assets that must not be copied.

## Camera record

Separate camera motion from object movement. For each camera move, record shot interval, framing size, focal/scale change, screen-space direction, camera center and scale at observed sample points, horizon/vanishing behavior, parallax evidence, settle/hold duration, and what remains screen-locked. If footage alone cannot distinguish a 2D layer transform from a camera move, mark it `ambiguous: 2D pan vs camera`.

## Confidence and conflict rules

- `observed`: directly visible in a cited frame/strip.
- `measured`: numerical value computed from source frames (include tool/method and sample rate).
- `inferred`: interpretation supported by multiple observations but not directly provable.
- `unknown`: not enough evidence.

If automated cuts, motion metrics, and visual evidence disagree, visual evidence wins for interpretation; preserve the disagreement in the record. Never silently replace an inferred claim with a fact.

## Review thresholds

- **Overview-only** is for composition/layout discovery, not keyframe/easing/transition claims.
- **15fps strip** can support approximate motion ordering and boundary windows, not exact per-frame timing or full-resolution text/font/material judgments.
- **Source video at native playback + extracted native-resolution frames** is required before claiming exact transition type, letterform match, fine layer masks, or frame-accurate action timing.
- Any reusable technique needs at least one evidence-backed case; any general rule claimed across references needs examples from at least two distinct references and an explicit exception/limit.
- A frame sample rate must be stated beside every claim. No claim may imply a review level higher than the evidence artifact.

## Deliverable shape

One forensic report per reference plus an index of all element tracks. Each shot section contains: source/timecode, evidence, element tracks, camera track, action order, transition mechanics, audio relation, uncertainty, transferable rule, and anti-copy note. Keep a separate `coverage_status` per segment: `overview`, `event_strip`, `source_reviewed`, or `unresolved`.
