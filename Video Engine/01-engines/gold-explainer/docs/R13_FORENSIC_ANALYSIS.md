# R13 forensic analysis — evidence-backed case file

**Status:** partial, event-strip review only. This is deliberately more specific than the overview notes, but it is **not yet a native-resolution/full-playback audit**. Do not use estimated geometry, exact easing, font identity, or audio sync as confirmed facts.

## Source and evidence identity

- Reference: `R13`
- Drive file ID: `1cSSXgFBoAVxwV1I24iM1rczyVRIiE8n6`
- Duration: `30.4054s`; source raster `1276×720`; `23.976fps`; 729 decoded source frames.
- Evidence reviewed for this file: `R13/micro_review/events_01.jpg`, rows centered near `4.3794`, `5.8809`, `7.9663`, `10.8025`, `10.9693`, `12.7628`; and `events_02.jpg`, rows centered near `14.306`, `19.14`, `22.1054`, `27.1522` (event strips sample about 15fps). The strip labels and frame timecodes remain the authoritative locators.
- At this stage the cited images are contact strips, not full-size source frames. Geometry, exact transition type, exact letterform, subtle masks, and audio must be checked in the MP4 before final use.

## Sequence A — date → building → underground depth → vault title

### A1. Date plate (visible at 00:04.11–00:04.31)

**Observed:** Centered uppercase white date `JULY 16TH, 1976`; narrow condensed-looking letterforms with visibly distressed/grainy edges. Dark, high-texture field behind it, with pale irregular web/grid-like lines and scratches. The date remains in the same general screen region for the four visible samples `04.11`, `04.18`, `04.25`, `04.31`.

**Layer tracks (only what the strip supports):**

| ID | Layer | Visible specification | Motion/state evidence | Confidence |
|---|---|---|---|---|
| A1-L1 | Dark graphic field | Near-black/brown textured background; pale branching/web-like linework and grain. Exact source/material unknown. | Persistent through the date samples; disappears by the building sample at `04.38`. Whether background itself animates is unresolved at this sample rate. | Medium for visible look; low for material/animation |
| A1-L2 | Date type | `JULY 16TH, 1976`, uppercase, centered; condensed distressed white type. Exact font, size, tracking, and normalized box not measured. | Stable across visible samples `04.11–04.31`; then absent at `04.38`. | High for content/persistence; low for typography identity |
| A1-L3 | Fine texture | Grain/scratches appear over the image; cannot distinguish baked texture from animated overlay in a strip. | Temporal motion not resolved. | Low |

**Boundary:** Major visual change occurs between sampled `04.31` (date plate) and `04.38` (building scene). It is an abrupt replacement in the strip. Exact cut frame and whether there is a 1–2 frame blend require source-frame review. No text-match claim: the date does not visibly persist into the next scene.

### A2. Building / elapsed-time statement (00:04.38–00:05.81)

**Observed:** A dark, frontal architectural façade occupies the frame; repeated window bays form a strong horizontal/vertical grid. The red uppercase phrase `TWO MONTHS` is placed over the façade, approximately upper-middle/right of center in the strip. The façade remains visible through samples `04.38–05.81`; the text is visible from `04.45` onward in the cited row.

| ID | Layer | Visible specification | State/motion | Confidence |
|---|---|---|---|---|
| A2-L1 | Façade/world | Desaturated gray/olive building front, many repeated window openings, symmetrical/grid-like elevation. No verified location or architectural period. | Held across samples `04.38–05.81`. Camera movement cannot be distinguished from static background plus overlay at this scale. | High for visible grid, low for identity/camera |
| A2-L2 | `TWO MONTHS` text | Red, uppercase, bold/condensed-looking, positioned on upper façade region. Exact font/box not measured. | Appears by `04.45`; remains through later façade samples. Whether it is a tracking title or scene-attached sign is unresolved. | High for wording/color/approximate placement; low for attachment |
| A2-L3 | Lower cross-section reveal | By `05.61`, a darker horizontal under-city/soil-like zone occupies the lower part while façade remains above. Exact material and causal meaning are not explicit in the strip. | Lower region is visible at `05.61`; persists and becomes the base for the next factual line. | Medium for split composition; low for literal underground interpretation |

**Action order:** retain façade → reveal a lower dark band/section → begin the next line in that band. Do not claim a camera dive unless native frames show actual parallax/scale change; current evidence supports a composited split/reveal as at least one plausible implementation.

### A3. Depth claim (00:05.88–00:07.90)

**Observed:** White uppercase text types/reveals left-to-right in the lower zone, building through partial states visible in sequence: `8 M…` (`06.01`), `8 MET…` (`06.08`), `8 METERS…` (`06.15`), longer phrase through `06.28`; by `07.70–07.90`, the line reads `8 METERS BENEATH THE CITY`. Building remains above; dark section remains below.

| ID | Layer | Visible specification | Motion/state evidence | Confidence |
|---|---|---|---|---|
| A3-L1 | Upper façade | Same repeated-window façade; held as spatial reference. | Remains present while text is revealed below. | High |
| A3-L2 | Lower dark zone | Low-luminance horizontal section with a thin warm/amber highlight along the upper edge in the strip. Exact geometry/material unresolved. | Persists; no verified independent motion. | Medium |
| A3-L3 | Depth text | `8 METERS BENEATH THE CITY`, small white uppercase sans/condensed-looking line in lower band; progressive left-to-right reveal. | Visible progressive text states across `06.01–06.28`; full line held at `07.70–07.90`. | High for wording/reveal order; medium for font/style; low for exact timing/ease |

**Timing note:** This is evidence for a staged text reveal, not for a particular letter-by-letter animation curve. The maximum safe claim is that partial text states appear sequentially and the full line later holds. Native frame sampling is needed to find the true reveal start/end and the full-read hold.

### A4. “THE VAULT” title / schematic object (00:07.97–00:10.74)

**Boundary evidence:** Around `07.97`, the building/underground composition is replaced by a dark, fine-line schematic/blueprint-like field. This coincides with an automated candidate edit at `07.9663`. Since the image change is plainly visible in adjacent strip samples, a cut/change is supported; the exact editorial transition type remains `unresolved` until source frames are inspected.

**Observed element tracks:**

| ID | Layer | Visible specification | Motion/state evidence | Confidence |
|---|---|---|---|---|
| A4-L1 | Dark schematic field | Dark charcoal/near-black surface with dense thin gray linework/diagram marks. Exact underlying object is not legible at strip resolution. | Replaces prior scene near `07.97`; persists during title reveal. | High for tonal field/linework; low for subject identity |
| A4-L2 | Vault-like drawing | A flattened outlined rectangular/door-like schematic sits below the title, with a bright red band/accent and pale gray-white lines. Do not infer physical vault construction from this image alone. | Visible before/under the title and held after it completes. | Medium |
| A4-L3 | `THE VAULT` type | White, distressed/rough-edged uppercase display type, very large relative to frame, centered in upper-middle. Reveal progresses: `THE` around `08.10`, partial `THE V…` around `08.17`, `THE VAU…` around `08.30`, full `THE VAULT` by `08.37`. | Text adds letters/extends rightward across adjacent samples. Holds through `10.74`. | High for sequence/hold; medium for appearance; low for exact font and per-frame reveal |
| A4-L4 | Red title underline/accent | Red horizontal element below/behind title, aligned to the vault drawing; exact layer order is unclear. | Present through title hold. | Medium |

**Composition/reading:** title gets the dominant contrast and scale; schematic remains a subordinate anchor. The title is not demonstrably matched to an identical word in the preceding shot. Treat this as a semantic scene change, **not** a text-match cut.

### A5. Title → calendar page (00:10.74–00:11.37)

**Observed:** `THE VAULT` remains in the dark scene through `10.74/10.77`. A very bright cyan/white exposure-like frame appears around `10.80–10.84`; a high-key white planner/calendar grid is visible by `10.87`, with numbers including `13`, `14`, `20` and `21` legible at strip scale, plus colored diagonal/vertical markings. Calendar image then persists through `11.37`.

**Transition classification:** strong bright flash/overexposure bridge is visible. The strip alone cannot determine whether this is an actual flash frame, a luma dissolve, a hard cut masked by a flash, or a camera move through white. Record as `flash-like transition; mechanism unresolved`, not as a confirmed wipe/dissolve.

| ID | Layer | Visible specification | Motion/state evidence | Confidence |
|---|---|---|---|---|
| A5-L1 | Flash/brightness bridge | Cyan-white high-luminance image between dark title and pale calendar. | Concentrated around `10.80–10.84`. | High for appearance/time window, low for effect mechanism |
| A5-L2 | Calendar/document | White grid page, small dark numerals, colored handwritten/printed marks; perspective appears slightly oblique but angle not measured. | Replaces title scene by `10.87`; stable across later samples. | High |
| A5-L3 | Calendar marks | Several red/blue marks across grid; exact dates/action are unresolved. | Static at sampled rate. | Low/medium |

## Sequence B — marked paper → keypad → money chamber

### B1. Annotated paper / magnifier-like object (00:12.50–00:14.24)

**Observed:** Calendar/document imagery transitions into a layered paper surface with a dark round metal/glass-like object near the upper-right of the visible crop and broad red handwritten/painted marks across a pale page. Some red letters are partly visible but not confidently readable from the contact strip; log the text as `unresolved`, not as a word. The white surface contains fine ruled/printed lines.

| ID | Layer | Visible specification | Motion/state evidence | Confidence |
|---|---|---|---|---|
| B1-L1 | Pale paper/document | Off-white sheet with thin dark ruling/printed marks, tilted within frame. | Builds/replaces calendar near `12.50–12.56`; holds through `14.24`. Exact page-to-page relation unknown. | Medium |
| B1-L2 | Red annotation | Handwritten-looking red letters/marks on the page. Partial string is not safe to transcribe from this strip. | Becomes more prominent by `12.56`; remains through `14.24`. | High for color/hand-marked appearance, low for content |
| B1-L3 | Round object | Dark-rimmed round object near upper-right, with reflective interior; could be a magnifier/clock/other object. | Held in similar screen region. Object identity `unresolved`. | Low |

### B2. Keypad action (00:14.31–00:19.14)

**Observed:** Abrupt scene replacement near `14.31` to a desaturated gray keypad panel. A black-gloved or dark-gloved hand enters from lower-left/center and moves toward buttons. Rectangular buttons form a compact keypad, approximately three columns in the visible crop; some key labels are too small to transcribe. The finger/button interactions are sequential across samples `14.31–14.71`, rather than one instantaneous completed action. By `18.88–19.14`, keypad remains visible and a small lower-center counter/label is present; digits are not confidently readable.

| ID | Layer | Visible specification | Motion/state evidence | Confidence |
|---|---|---|---|---|
| B2-L1 | Keypad panel | Gray metal/plastic panel; repeated rectangular buttons in a compact grid; high-contrast black/white keys. Exact panel model unknown. | Stable backing across `14.31–19.14`. | High for visible panel/grid; low for device identity |
| B2-L2 | Hand | Dark glove/hand, entering from lower-left. | Approaches and presses/indicates a series of buttons from `14.31–14.71`; exact buttons/order need native frames. | High for approach/action, medium for number of presses |
| B2-L3 | Lower counter/label | Small dark/gold rectangular element near bottom center, partial digits resemble `154` in the strip. Not reliable enough to assert content. | Present/changes around `18.88–19.14`. | Low; text unresolved |

**Causal order:** visible hand movement → keypad interaction → subsequent chamber/amount reveal. Do not replace with one generic “finger presses keypad” prompt; the key presses need an ordered, individually timed action record from native frames.

### B3. Chamber reveal and amount (00:19.21–00:22.04)

**Observed:** The composition opens/reframes to a warm gold-edged rectangular chamber, with bundles/objects arranged inside. Large yellow-gold text builds from `50` (`19.34`) → `50M` (`19.48`) → partial `50M FR…` (`19.54`) → `50M FRANCS` visible by `21.84`. Smaller word below appears but is too small to read confidently. Chamber sides and warm illumination contrast with the gray keypad scene.

| ID | Layer | Visible specification | Motion/state evidence | Confidence |
|---|---|---|---|---|
| B3-L1 | Chamber/frame | Rectangular inset with warm gold/yellow illuminated side rails and dark interior; angled edge/perspective. | Reveals after keypad interval near `19.21`; holds through `22.04`. Exact camera-vs-object reveal unresolved. | High for appearance, medium for reveal order |
| B3-L2 | Interior bundles | Pale/pinkish rectangular bundles or stacks along lower interior. Exact object/currency authenticity not determinable from strip. | Remain inside chamber. | Medium for stacked bundle forms, low for material/identity |
| B3-L3 | Amount text | `50M FRANCS`, gold/yellow uppercase display text; grows by successive partial strings, dominant in upper-middle. Smaller subline is unreadable. | Text builds between `19.34` and `21.84`, then holds to `22.04`. | High for main string/progression; low for exact font/scale/easing and subline |
| B3-L4 | Glow/edge light | Warm gold luminance around chamber sides; may be separate light treatment or baked into render. | Persists while text completes. | Medium |

## Confirmed reusable observations vs unresolved hypotheses

### Supported by these strips

- The sequence uses materially different environments: date plate, building facade, lower cross-section, dark schematic/title, bright calendar, annotated paper, keypad, warm chamber.
- Information is staged in order: elapsed-time label; depth phrase; vault title; calendar; marked paper; keypad hand action; amount reveal.
- Text reveal is used at multiple sizes: small informational line and large title/amount. The title/amount remain long enough in the sampled strip to reach a stable complete state.
- The switch from dark `THE VAULT` to high-key calendar is accompanied by a short, very bright bridge.

### Not confirmed yet — must not be used as facts

- Exact font names, color values, bounding boxes, keyframes, easing curves, masks, 3D camera values, and per-frame holds.
- Whether the façade/soil scene is a 2.5D model, layered illustration, or a single flattened image.
- Whether the round object on the paper is a magnifying glass.
- Exact handwritten phrase, keypad digits, amount subline, or the real-world location/identity of the depicted building/device.
- Exact VO/SFX synchronization. No waveform/word-timing comparison is cited in this case file.
- Exact transition mechanics at `04.31–04.38`, `07.90–08.03`, `10.77–10.90`, `12.50–12.63`, `14.24–14.31`, and `19.14–19.34`; use source frames to resolve.

## Next inspection required for this case

1. Fetch the original R13 MP4 by the manifest Drive ID; inspect native playback with audio.
2. Extract native-resolution frames at each boundary above, plus dense samples through the hand/keypad action and text builds.
3. Record normalized boxes, element centroids, scale, and visibility per sampled frame; estimate motion only from those tracks.
4. Listen/align VO and SFX to the action using the source audio/word timings; mark unverifiable sections explicitly.
5. Replace each unresolved label only when the source makes it legible; preserve the current uncertainty log.
