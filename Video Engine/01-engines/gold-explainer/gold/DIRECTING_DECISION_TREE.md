# GOLD Engine — beat-to-scene directing decision tree

Use this file with the constitutional rules in `standards/EXPLAINER_VISUAL_SYSTEM.md`, the reference observations in `reference_study/OBSERVATIONS_AR.md`, and the required beat schema. The purpose is to prevent generic or inappropriate visuals—not to auto-template every line.

## A. From narration to visual evidence

For each VO phrase, write these before drawing:

1. **What exactly is being asserted?** Preserve the qualifier, agent, date, place, scale, and uncertainty. Do not visualize a stronger claim than the words make.
2. **What is the verb?** Spread, cross, count, refuse, collapse, connect, persuade, remember, compare, build, or disappear should each have a visible action.
3. **Who/what acts on what?** Establish source → action → target, direction, and consequence.
4. **What kind of evidence supports it?** Map, original document, archive/photo, primary-source excerpt, chart, eyewitness, object, or explicit explanation. Distinguish sourced material from designed metaphor.
5. **What must the viewer remember?** Pick one main visual fact; secondary supporting information stays subordinate.
6. **What is the scene's exit state?** Name the object/line/time/place that will carry to the next beat.

If any answer is unknown, mark it `needs_source` or `needs_script_alignment`; do not fill the gap with a confident-looking graphic.

## B. Choose a visual world by meaning

### If the sentence is about *where / spread / route / border / distance*
- Use a map/atlas with verified geography and the correct era.
- Put labels, markers, routes and fills in world coordinates; run land/sea and border checks.
- Use camera scale to communicate geography: broad map → region → city/detail.
- Choose a route line, border, contour, coast, or map pin as a persistent anchor.
- Do not place an abstract marker outside the location or use modern borders for a historical state.

### If it is about *a document, law, quote, evidence, or a decision*
- Show the actual source (or an explicitly designed facsimile with provenance) as a physical/virtual page.
- Camera should enter the source and isolate the cited line; use focus/selection/highlight as a reading cursor.
- Reveal only enough text to substantiate the spoken phrase; preserve source context.
- The page may hand off by its edge, crease, line, or selected phrase—not by an arbitrary card-to-card wipe.

### If it is about *a number, money, scale, or time change*
- Attach the number to the object or event it measures: a counter on an object, a date on a time rail, a measure on a map, a tally on a ledger.
- Show how the value changes or how it was counted; then hold the settled result.
- State estimate/range/source uncertainty visibly if present. Do not imply exactness from a rounded estimate.
- Avoid lone floating numbers on a blank field unless the deliberate scene is a title or pause.

### If it is about *an abstract system, concept, or relationship*
- Find a concrete metaphor that preserves the actual relationship (inputs, steps, direction, hierarchy, feedback, break, or trade-off).
- Draw its parts into one coherent world and keep the camera moving among them.
- Do not start with generic gears, lightbulbs, boxes, arrows, or icons unless the concept really is that mechanism.
- A metaphor is not evidence; label or pair it with primary evidence when factual.

### If it is about *a person, home, victim, or emotional cost*
- Prefer a real, sourced photograph/clip or a carefully designed non-photoreal depiction permitted by the project.
- Use a more restrained camera and fewer overlays; let face, gesture, document, or absence carry the moment.
- Avoid decorative masks, unrelated icons, and rapid animation over a vulnerable human image.

### If it is about *comparison or contrast*
- Preserve the shared frame and alter one meaningful variable at a time.
- Use split view only when simultaneous comparison is genuinely clearer than a temporal change.
- Ensure colors/labels are consistent and the difference is immediately identifiable.

### If it is an *archival/source montage*
- Retain provenance and period context; vary framing, crop, and camera movement, not historical truth.
- Use brief hits only when the narration/argument is also accelerating; hold a frame when the viewer must read or feel it.

## C. Design a long scene as a sequence of states

Do not equate “long scene” with “one static image.” Define a scene state machine:

- **S0 — establish:** world, camera pose, hero, persistent anchor.
- **S1 — act begins:** a spoken verb starts a visible physical action.
- **S2 — information builds:** new route/node/line/photo/label enters at its exact beat.
- **S3 — camera reveals:** move to the next point of interest while previous information remains in context.
- **S4 — land/hold:** count, conclusion, or evidence settles; allow reading/emotion.
- **S5 — handoff:** an anchor points into the next world; camera/scale/vector are recorded.

A new state can happen without a cut. If the active idea changes but the world is still meaningful, transform inside the shot. Cut only when the change of topic/time/source/mood needs a real boundary.

## D. Build the motion hierarchy

For each scene, list no fewer than the layers that have a narrative role. Typical roles:

- **World:** animated terrain, clouds, paper texture, particles, room light, or evidence surface.
- **Camera:** push/pull/pan/tilt/orbit/roll; keyframes in world coordinates and eased deliberately.
- **Hero:** person, document, map region, object, number, route, or evidence item.
- **Secondary action:** route draws, border moves, tally counts, photo stack parallax, ticker advances, mechanism turns.
- **Typography:** source label, keyword, date, quote, or caption; placed in scene and timed to VO.
- **Atmosphere/foreground:** subtle depth blur, light, shadows, grains, bokeh only if they support the focal plane.

No layer moves only because “something must move.” Independent motion should not detach an object from its map, paper, or hand. Check occlusion and focal hierarchy at full-size.

## E. Choose the transition

Ask in this order:

1. Can one world continue into the next with a camera move?
2. Can the same object/line/edge carry over in 2D/2.5D space?
3. Can the next scene be revealed through a meaningful object/page/map region?
4. Is there an exact shared word/date/symbol for a text match cut? If yes, use the registration and semantic gates in `reference_study/TEXT_MATCH_CUT.md`.
5. Is there a genuine scene/time/source change that deserves a cut or short pause?
6. Only if the transition is still unclear, consider a wipe/flash—and specify the physical cause, direction, duration, and landing. If there is no cause, reject it.

For every transition record `outgoing_anchor`, `incoming_anchor`, normalized screen position, scale, motion vector, in/out timing, and why the two meanings connect.

## F. Type/cut/reading gates

- Keep each active phrase inside safe margins. Check its exact start/end against word or phrase timing.
- For type changes: specify whether it is `build`, `replacement`, `exact_match`, `text_to_object`, or `morph`; do not use these terms interchangeably.
- For exact match: source and target string identical; alpha-shape overlap/anchor registration passes; visual relation remains clear with audio muted.
- For transitions: inspect at least 12 native frames before and after the boundary, plus normal-speed playback.
- Text is not approved until it is readable at final resolution and on a phone-size view.

## G. Final shot-design sentence

Every beat must be expressible as:

> “As the narrator says **[exact phrase]**, **[specific object/person/place]** performs **[visible action]** in **[world/surface]**; the camera **[motivated path]** reveals **[key relation]**; **[text/evidence]** lands at **[time]**; the outgoing **[anchor]** becomes **[incoming element]** because **[semantic link]**.”

If the sentence reads like a generic animation prompt, the design is not ready.
