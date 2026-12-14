# GOLD Engine — Style Bible for premium explainer film

This guide describes a **design grammar**, not a visual template. The 16 clips in `reference_study/` are evidence; the approved WWI V2 is a quality benchmark; neither is a set of shots to copy. The controlling constitution remains `standards/EXPLAINER_VISUAL_SYSTEM.md`.

## 1. The quality bar

A scene must feel authored as a small cinematic world. It is not “one still + one title + a cut.” A scene can be fully 2D, 2.5D, real archival, or live-action; professionality comes from composition, timing, surface, depth, camera, continuity and fit to the idea—not from expensive 3D alone.

Required at design time:

- **A readable visual thesis:** the chosen object/map/document/action explains the spoken idea without needing a generic icon.
- **A hero layer:** one subject owns the viewer’s attention.
- **Support layers with roles:** world/environment, evidence, type, foreground, particles/light, or a persistent route. Each layer has its own timing and depth; clutter is not richness.
- **A motivated camera path:** begin, reveal, traverse, push/pull, and land. Every move must uncover information, establish scale, or connect ideas.
- **A semantic exit:** name the outgoing element, incoming element, and the physical/graphic reason they join.
- **Enough reading time:** the text and number remain legible after the move settles.

## 2. The 16-clips study: findings that generalize

The clip set includes layered route maps (R01/R04/R07/R11/R12), minimalist symbolic illustration (R05), product/geography storytelling (R06), evidence/page/UI compositions (R08/R09/R10), dated archival montages (R02/R03/R13/R15), and slower human/documentary material (R14/R16). These are not interchangeable.

Generalizable craft rules:

1. **One evolving world can hold a long scene.** R01/R05/R06/R07/R11 build inside a continuous map, diagram, or evidence environment instead of cutting for every clause.
2. **The camera is the narrator inside that world.** Zoom to an exact claim, pan along a route, pull out to reveal scale, tilt between map and evidence, or move through a portal. Avoid random zoom/pan loops.
3. **Keep a persistent anchor.** A line, rail, border, surface, node, document edge, year slot, or object can survive the transition. R11’s fixed date rail and R13’s object-to-document journey demonstrate two different anchors.
4. **Animate parts independently.** Environment drift, hero movement, data/route drawing, typography and camera have distinct speeds. The motion is not a single whole-frame zoom.
5. **Make type part of the scene.** It can be engraved into a map, printed on a source page, projected onto a surface, attached to a moving object, or locked to an anchor across a scene change. It is not automatically a centered overlay.
6. **Use evidence with its native language.** Real pages behave like pages; archival images preserve their authenticity; a screen capture remains a screen; a map uses place-accurate labels. Do not decorate a source until it becomes less credible.
7. **Do not mistake motion for busyness.** The calmer passages in R03/R06/R16 allow the viewer to read; R04/R07/R15 use more abrupt events where the story warrants them. Match cadence to semantic load.
8. **Move between representation modes.** Geography → evidence → diagram → archive/person is a useful rhythm. Never force the same map/card/diagram for every sentence.
9. **Use depth with restraint.** Separate planes, light, occlusion, contact shadow, slight parallax, atmospheric depth and focus help even a 2D illustration feel spatial. A uniform drop shadow on every object does not.
10. **An object choice must be defensible.** The noun/verb should map to a real or intentionally designed prop. The choice must be explainable in one sentence and, where factual, sourced.

## 3. Composition and visual finish

### 2D / 2.5D setup

- Build explicit foreground/midground/background layers with masks and depth order.
- Use original drawings, verified archive, public-domain sources, or licensed material. No AI-generated images for this project unless the user explicitly changes that restriction.
- Apply a contextual material: paper fibers for documents, relief/contour shading for terrain, metal highlights for mechanisms, soft atmospheric scattering for distant scale, restrained film grain for archival worlds.
- Light has direction and source; highlights and shadows agree across all layers.
- Use parallax only when the camera move implies depth; avoid independent drifting that breaks spatial attachment.
- Keep edge treatment consistent within the same scene: outline, bevel, grain, focus, color grade and shadow are decisions, not filters pasted on every layer.

### Color

Create a per-project semantic palette before designing scenes. Each color must carry a stable role (side/coalition, danger, evidence, money, time, or human emphasis). Keep archival source color truthful unless a sourced, deliberate duotone is part of the established visual identity. Avoid random hue changes between shots.

### Typography

- Use a clear hierarchy: information label, focal word/date, and any full quote/source.
- Anchor words to map/document/object coordinates or a stable frame guide; never allow clipping.
- Animate the reveal in step with speech or the physical action (writing, typesetting, highlight, stamping, extrusion).
- Distinguish “text build,” “text replacement,” “text-to-object match,” and exact **text match cut**. Use the last only when its registration and semantic relationship are designed and checked.
- Font choice and weight should fit the era/material and remain legible at final video size.

## 4. Camera and continuous-scene design

A scene model is a world, not merely an image function. It should define:

1. Camera starting pose and lens/projection.
2. Waypoints with `time`, `position`, `scale`, `rotation/tilt`, easing, and reason.
3. A hero object and its coordinates in world space.
4. Persistent anchors that survive camera travel.
5. Layer depth and independent motion curves.
6. Action states and phrase/word cues.
7. The exact endpoint pose that sets up the next shot.

Use a continuous camera journey when locations are causally or spatially related. Use a cut when the time, source, subject, or emotional mode truly changes. A long take needs internal renewals (a new object, line draw, label, action, or focus shift) but not a new cut for its own sake. Let historical documents and faces hold when they need attention.

## 5. Transition grammar

Choose one transition family per handoff and document it:

- **World-space continuation:** route/map line persists into the next representation.
- **Camera portal / push-through:** enter a meaningful opening, map region, page, screen, or object.
- **Text match cut:** hold identical text at a registered screen-space anchor while scene context changes.
- **Object match:** outgoing object’s silhouette/axis becomes the incoming object; semantic relation required.
- **Time rail:** same date/number slot updates as the camera or world changes.
- **Material handoff:** paper edge becomes a border/line; drawn line becomes wire/route; page crease becomes horizon.
- **Purposeful cut/hold:** cut on an idea boundary or a deliberate emotional reset.

A generic wipe/flash is never the default solution. The outgoing and incoming motion vectors, screen anchors, scale and direction should be checked. See `reference_study/TEXT_MATCH_CUT.md` and `text_match_cut.py` for the strict text contract.

## 6. Reading speed and rhythm

- The beat sheet must include **all spoken words/phrases and their visual action**.
- Each visual event has a start, build, land, and hold; the hold is not dead time if the world remains gently alive.
- Design for 30fps final delivery; inspect at 1× playback and frame-scrub around transitions, text, counts, and actions.
- Use more cuts for a real evidence montage or a deliberate acceleration; use a longer camera shot for a connected argument or spatial explanation.
- For every figure/date/place, specify source and calculation. A beautiful but unsupported number is still wrong.

## 7. The anti-patterns we must reject

- Generic cards, icon grids, diagram boxes, checklists, or centered text as a default.
- One image held with only a global zoom for several seconds.
- Repeated identical template scenes that erase topic-specific choices.
- Backgrounds that are flat or inert while the foreground is also inert.
- Text disappearing before it can be read; camera zoom that crops the active phrase.
- A handoff that relies on music/SFX to be understood.
- “Every frame changes” as a substitute for authored motion.
- A 2D/2.5D treatment that lacks light, depth, surface, layering, camera logic, or precise motion.
- Generated imagery, unverified archives, anachronistic map borders, or unsourced facts.

## 8. Required review evidence

Before delivery the project must contain:

- Beat ledger with VO time, exact action, object/provenance, camera, layers, text, transition and audio.
- Per-scene stills/contact sheets and a motion-event index.
- Render metadata (fps, dimensions, codec, audio layout, duration).
- Automated tests for timing/frame integrity, audio mix, clipping, blank/frozen frames and transition boundaries.
- Human visual review of the entire cut at normal speed plus native-resolution strips around critical transitions and every text-match cue.
- Audio listened end-to-end; no automated report substitutes for this.
- Status state: `draft`, `review`, or `approved`; never label a render “final” without user approval.
