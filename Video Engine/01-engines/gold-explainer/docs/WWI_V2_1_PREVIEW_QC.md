# WWI V2.1 opening review excerpt — QC and provenance

**Asset:** `WWI_V2_1_intro_review.mp4`  
**Status:** review excerpt only; not the full V2.1 intro, not approved, not final.  
**Picture:** approx. 11.56s, 1920×1080, 30fps, H.264 (ends at the end of the world-scale beat, before the casualty-count section).  
**Audio:** source VO excerpt + selected `voice-04`; AAC 44.1 kHz mono; no music bed. See `AUDIO_CUE_LEDGER_PREVIEW.md`.

## Picture path / action order

- **0.00–5.64:** begin inside the 1914 Balkans relief atlas. Austria-Hungary and Serbia are separated by the 1914 boundary data. The camera makes a modest push toward Serbia. A custom, explicitly schematic (not archival) treaty ribbon carries the “most terms accepted” marks; the refusal summary is withheld until the refusal phrase. A copper relationship line is drawn toward the Serbian border and stops there; it has no arrowhead and is not presented as an invasion path.
- **5.64–7.1:** the paper edge recedes and the same route anchor travels into the world view. The regional atlas darkens as an authored orthographic globe grows in place; no V2 image, old scene, stock photograph, or AI-generated image is used.
- **7.1–11.56:** selected illustrative arcs spread outward from Serbia on the 1914 globe. The time rail settles from 1914 to 1918; “30+ NATIONS” appears on the globe as narration reaches the scale statement. The route arcs are expressly an illustrative subset, not a country-by-country roster.

## Layer inventory in this excerpt

1. Historical land/sea geometry and borders (`world_1914.geojson`), with Austria-Hungary and Serbia meaning-coded in muted rust/red.
2. Natural Earth shaded relief (`relief_eu.png`) within its Europe coverage, projected through the local map toolkit.
3. Screen-stable chapter slug (`BALKANS / 1914 / RELIEF ATLAS`) and map-attached labels.
4. Treaty schematic: ragged paper mask, surface fibers, edge shadow, ruled marks, animated acceptance ticks, late-revealed refusal summary, and a progressive red ink underline. It is labeled `NOT A FACSIMILE` to avoid implying a sourced archival document.
5. Relationship route: copper line with dark under-stroke; staged draw-on, border stop mark on “refused one,” then transition anchor.
6. Globe surface: 1914 vector map sampled onto an orthographic sphere, warm directional light, cool atmospheric limb, subtle grain.
7. Selected geodesic routes and endpoint glints, time rail, and 30+ text. The route set is not a complete roster of belligerents.
8. Camera movement, slight background drift/zoom, parallax separation between map, paper and line, and restrained finish grain.

## Evidence / assets / constraints

- Regional boundaries: copied 1914 geographic data in `source/assets/geo/world_1914.geojson`.
- Relief: `source/assets/geo/relief_eu.png`; scope limited to its documented lon/lat coverage.
- Typography: project-local font files under `source/assets/fonts/`.
- Visuals are original vector/cartographic motion graphics built in `render_intro_preview.py`; no AI-generated imagery.
- This excerpt uses a new scene implementation, not V2 frames, V2 scene functions, V2 edit timing, V3, or V5.1.
- Music is removed. The project source pack has no separate SFX assets; no substitute SFX were invented.

## Checks and review limits

- Expected approximately 347 picture frames at 30fps; H.264 decoded end-to-end without FFmpeg errors in the checked render.
- Frame-size/rate/duration checked from the encoded MP4.
- Contact-sheet review included opening, refusal timing, transition, globe scale-up, time rail, and final held state. Native playback/audio listening is still required before any sync or readability approval.
- At this point, exact internal timing of the voice-04 insert has no word-time sidecar; the clip is aligned to the approved treatment boundary, not certified word-by-word.
- The whole 74–75s intro remains unrendered. This excerpt is the requested review gate only.
