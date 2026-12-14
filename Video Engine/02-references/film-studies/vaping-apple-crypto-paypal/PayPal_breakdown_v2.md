# PayPal "The Dark Truth About PayPal": a deep execution breakdown (v2)
> Source: the 116 filmstrip pages (6908 frames at 2fps, 0:00–57:34) viewed by eye page by page, plus deep_probe (10fps) on the full video and 6 segments, plus scope xray/burst on 17 representative shots.
> Detailed notes: `notes_eye.md` (lessons #1–314). Numbers: `probe_compare.md`. Images: `anatomy/` and `gap/`.

---

## 0. The bottom line in one sentence
**PayPal doesn't win by having more ideas. It wins because every shot has 3–5 layers moving independently at the same time, over textured, lit backgrounds, with a camera that never stops. It doesn't cut fast; it builds inside the shot.**
Our previous version (escobar_paypal_v3) had the right ideas, but executed as **"one picture + one text + a fast cut"**. The numbers below prove it.

---

## 1. The numbers: the reference against our version (same tool, same settings)

| segment | median shot | camera moving % | rotation % | **independent movers** | **frames with 2+ movers %** | renewals/10s | longest still | alive % |
|---|---|---|---|---|---|---|---|---|
| PayPal intro 0–75s | 1.0s | 81.5 | 48 | **2.07** | **50.8** | 12.3 | 1.3s | 92.4 |
| PayPal Ch1 | 2.35s | 71.6 | 44 | 1.91 | 47.0 | 7.3 | 2.5s | 89.2 |
| PayPal merger | 3.7s | 84.2 | 62 | **2.75** | **66.3** | 7.4 | 3.5s | 92.8 |
| PayPal coup (climax) | 2.1s | 79.2 | 65 | 2.33 | 56.6 | 11.7 | 4.1s | 92.8 |
| PayPal flat-navy chapter | 3.05s | 78.0 | 46 | 1.64 | 44.9 | 4.1 | 1.8s | 89.9 |
| PayPal "Don't Trust" | (12.5)* | 65.5 | 43 | 1.80 | 46.2 | 3.0 | 1.9s | 84.7 |
| **PayPal full** | 2.5s | 75.2 | 53 | 2.18 | 54.4 | 7.2 | 6.7s** | 89.8 |
| **our escobar_paypal_v3** | **0.45s** | 72.0 | **26** | **0.78** | **13.0** | 12.4 | 1.0s | 84.7 |
| our ww1_v2 | 2.1s | 60.0 | 42 | 1.66 | 45.9 | 13.6 | 1.2s | 82.5 |

\* The cut detector misses cuts between scenes sharing the same blue background (a tool limitation, not a real 12s shot).
\*\* The longest still comes from the deliberate black pauses and the end screen.

### What the numbers say (the diagnosis)
1. **Our median shot is 0.45s against 1.0–3.7s**: we compensate for poor content inside the shot with fast cuts. **This is the "simpler/uglier" part**: the reference lets a shot live 2–4s because there is a lot happening inside it.
2. **Independent movers: 0.78 against ~2.1–2.75**, and only 13% of our frames have 2+ movers, against 51–66% for them. **This is the biggest gap.** In our version one thing moves (usually the camera). In theirs, the camera + the background + the subject + the text + the particles each move on their own.
3. **Rotation 26% against 48–65%**: they use a slight dutch roll/orbit in almost every shot; our camera is mostly straight push/pan.
4. Renewals per 10s are similar (12.4 against 12.3): **so the problem isn't how often things renew; it's how deep each moment is.**
5. ww1_v2 was closer (1.66 movers, 46% 2+) because it applied the "living layers" logic, but its camera rotation and finish are still lower.

**Numeric targets for the next Escobar demo** (taken from the PayPal intro):
median shot ≥1.0s · movers ≥2.0 · 2+ movers ≥50% · rotation ≥40% · alive ≥90% · longest still ≤1.5s (outside the deliberate black pauses).

---

## 2. The finish stack: on EVERY shot, and the reason it looks "expensive"
From close inspection of the bursts (b_A1, b_C1, b_H1, b_B1):

| layer | what they do exactly | what we had |
|---|---|---|
| **Rack-focus in** | Almost every shot opens defocused for 0.15–0.3s, then snaps sharp (b_A1 #0, b_C1 #0, b_H1 #10). A soft "breath" at the start of each shot instead of a hard cut. | A hard cut |
| **Background** | Never a flat colour: blurred bokeh drifting slowly, smoke clouds, a soft blue spotlight in the centre, a faint grid, radar ripples, scrolling $$$ rows, giant faded icons. **The background moves on its own** (a mover in its own right). | Flat black/red, or a still image |
| **Grade** | Duotone to the brand colour (teal/blue for PayPal, red for X.com, B&W + one accent for tension) + a strong vignette + lifted blacks. | A dark grade, mostly black |
| **Grain/texture** | Fine grain + paper/fabric textures even in the "flat" style. | Grain only |
| **Bloom/glow** | White elements glow softly (cards, lines, text); neon lines with halos. | None, or weak |
| **Depth of field** | Foreground blurred (bokeh, blurred silhouettes, particles) + the background blurred, with the subject sharp in between. | Rare |
| **Shadow/thickness** | Cut-outs and countries have extrusion shadows (a thickness under the silhouette = a 3D object). | Flat |
| **Lighting** | A directional key light + rim light on silhouettes (teal), light rays behind the "salvation", glints on glass. | None |

**The rule: no element enters the frame "bare"; it has to pass through the finish stack.** This belongs in fxkit as one function `finish(frame, preset)` applied to everything.

---

## 3. The 12 recurring shot types (each card follows the constitution's 12 fields)

### A. The hero cut-out sandwich (a character introduction)
**Example:** 2:38.5–2:45.5 (Thiel), 6:24–6:27 (Musk). Images: `anatomy/b_A1.jpg`, `x_A1.jpg`.
1. **Layers:** (1) teal bokeh background drifting → (2) a huge name in white condensed type, partly **behind** the head → (3) the person as a **video** cut-out (rotoscope: the mouth and expression move) → (4) a subtitle in front of the chest → (5) a duotone grade + vignette.
2. **Camera:** a slow push (~3%/s) + a slight orbit.
3. **Simultaneous motions:** 4 (the background drifts / the name scales on its own (parallax) / the person moves / the subtitle changes).
4. **Entrances/exits:** rack-focus in; the subtitle enters **word by word** with a fade from grey to white; it swaps 3 times (STARTUP FOUNDER → A HEDGE FUND MANAGER → AN INVESTOR IN TECH STARTUPS) every ~1.7s.
5. **Surface:** blurred bokeh, never plain.
6. **Colour:** a teal/cyan monochrome + a white name = the "PayPal side".
7. **Typography:** heavy condensed caps (Bebas/Oswald family), name ≈ 18% of the frame height, subtitle ≈ 8%.
8. **Renewal:** a subtitle every 1.5–2s inside the same shot.
9. **Sound:** follows the narration (the subtitle = the words of the VO).
10. **Source:** a press photo/video, rotoscoped.
11. **Why it isn't boring:** 7s with no cut, but 4 motions + 3 subtitle swaps.
12. **Rebuild:** We have still photos only → (a) cut out the person (rembg) and give them a micro-motion (breathing scale 0.5% + a slight sway + a parallax against the name) → (b) a bokeh background generated from blurred brand-coloured circles drifting → (c) the name behind the head (the depth sandwich via the alpha matte) → (d) the subtitle swapping word by word. **The gap:** a real moving face is not available from a photo → compensate with the parallax and 2.5D (a slight head tilt via depth).

### B. The self-building diagram + pull-back + becoming a card
**Example:** 3:30–3:41 (FieldLink → PalmPilot), 15:23.5–15:29.5 (the network). Images: `x_B1.jpg`, `b_B1.jpg`.
1. Layers: a dark blue background with a central spotlight → portrait cards (white, glowing) → connector lines → a label → an icon (shield) → **finally the whole diagram gets framed inside a maroon glass plate with a white border, tilted in 3D**.
2. Camera: starts tight on the cards, then a continuous pull-back over 11s, then a slight 3D rotation once the diagram becomes a card.
3. Simultaneous: the camera + elements entering + lines drawing + a glow pulse.
4. Entrances: each element pops with overshoot, lines **draw themselves** from the source to the target; the triangle pointer slides.
5–6. A blue gradient + a vignette; white cards with bloom; a green icon as the accent.
7. Labels in white boxes with dark text (a "tag").
8. Renewal: a new element every ~1–1.5s.
11. Why: the viewer is waiting for the next piece (anticipation) + the camera reveals.
12. **Rebuild:** a `diagram_build(nodes, edges, schedule)` function with a camera that frames the bounding box of the visible elements (auto-framing pull-back), and a final "card-ify" step. **Gap:** we had diagrams that appear all at once, flat → must build progressively with auto-framing.

### C. The isolated textured map country + a 3D arrow + a whip along the dashed line
**Example:** 1:43.5–1:51.5 (USSR → USA). Images: `x_C1.jpg`, `b_C1.jpg`.
1. Layers: a **world map as blurred grey-teal smoke** (texture, not borders) → the isolated country as an object: **relief (hillshade) mapped through a two-tone gradient** (red→white for the USSR, blue→white for the USA) + an extruded shadow beneath it → a 3D red arrow descending diagonally through it with its own shadow → small, widely-tracked text ("RUSSIAN ECONOMY / STARTED TO DECLINE").
2. Camera: a slow drift + zoom; the transition = **a whip pan along the white dashed line** to the next country.
3. Simultaneous: the camera + the background (parallax) + the arrow drawing + the typing.
5. The surface = real relief inside the country.
7. Typography: **small, elegant, letterspaced**, not huge text; the map is the star.
11. Why: the country looks like a physical object you could touch.
12. **Rebuild:** we have SR_HR (Natural Earth relief) → `country_object(iso, ramp=(dark,light), extrude=8px, shadow)` = clip SR_HR with the country polygon → a gradient map → an extrusion → over a blurred, desaturated world background. **Gap:** our mapkit draws flat fills of the full map. **A different mode is needed**: an "isolated hero country". The user's rule still applies (markers inside the land).

### D. Duotone archive + a slat wipe + caption
**Example:** 11:50.5–11:58. The footage is coloured by side (blue = PayPal, red = X.com), revealed through horizontal strips, with a white swoosh and a description that types.
**Rebuild:** `duotone(clip, side_color)` + `slat_wipe(n=8, stagger)` + `typed_caption`. **Gap:** we showed archive as plain B&W with no colour coding.

### E. The split screen with a glowing divider
**Example:** 14:44–14:54.5; a vertical split at 15:46. Each half in its side's colour, the divider a glowing line, elements moving between the halves, a camera tilt/pan between the halves without a cut.
**Rebuild:** `split(sideA, sideB, divider_glow)`. Escobar: the cartel (red) against the state (blue/green).

### F. A counter on a physical object
**Example:** 3:24.5–3:27.5 (a hand + cash + a counter $100 → $100,000 + the year), 5:16.5 (Nokia $4.5M). The counter is always attached to an object/person, never alone on a black background.
**Gap:** our "$10M → $414M" chart was a dark Excel-style line graph with nothing around it. **The fix:** the chart on a perspective grid floor (#120) or a counter above stacks of money that grow.

### G. A silhouette crowd + icons above the heads
**Example:** 10:17.5–10:26 (red ✕ above the team), 51:47–51:59 (⊘ on each face + arrows pressing down), 54:15 (red glowing eyes).
**Rebuild:** `crowd(n, rows, depth_blur)` + `head_badges(icon, stagger)`. Excellent for Escobar (the sicarios, the victims, the police).

### H. The evidence montage (macro + gold highlighter)
**Example:** 51:18–51:24.5, 53:03–53:22, 54:00. Images: `b_H1.jpg`.
- Every quote: a **macro on the real text** with a **shallow depth of field** (the lines above and below blurred), **a gold rectangle behind the key phrase**, a slow slide, **a rack-focus in at the start of each quote**, ~1.3s per quote, all in blue duotone.
- The long version (53:03–53:22): an article on a tilted plane, a slow scroll down, **the highlight moving sentence by sentence (karaoke) in sync with the narration**.
**Rebuild:** `evidence_card(text_lines, hl_span, macro=2.2, dof=True)`. Escobar: newspaper headlines from 1989–1993 rebuilt in old print fonts (not copied).

### I. The camera tour inside one big diagram
**Example:** 56:00–56:28 (the PayPal Mafia ring). Images: `x_I1.jpg`.
- 28s without a cut: push → pan from member to member (portrait + name tag + the logo of their next company popping up) → pull-back revealing the ring + investor silhouettes.
- **"The diagram is the world, and the camera is the storyteller."**
**Rebuild:** `world_diagram` + a camera path through keyframes (a waypoint per item, dwell 1.5–2.5s, ease-in-out). Escobar: the Medellín Cartel ring (Escobar, Gacha, the Ochoas, Lehder).

### J. A slow push on a 3D/cinematic scene
**Example:** 0:00–4.5 (a 3D city disc at night with the logo), 2:28–2:37.5 (a lecture hall), 6:13.5–6:23 (a man by a window). A long shot of 7–10s **but never static**: a continuous push + light/particles + a small renewal (a name appears on a screen).
**Gap:** our AI images had a push only, without additional layers (particles, light flicker, foreground blur).

### K. The chapter template
**Example:** 50:49–50:55 (and every chapter). Black (scaled to the size of the turn: ~2s / ~4s / ~6s) → white 3D ribbons swirling → a glass plate "Chapter N · title" on a blue checker with a glint → black.
**Rule:** a fixed identity repeated exactly = a professional brand. Escobar: our own template (e.g. smoke + a gold plate).

### L. The flat-navy vocabulary (a few elements + constant camera motion)
**Example:** 47:39–50:42, 52:17–53:30. White bubbles/icons, connector lines, a dashed ring rotating, blue tags, a soft radar-ripple background. The camera tilts along the connector lines (ownership hierarchy), positions swap (the shift of power), lines break with a red ✕ (rejection).
**Why it isn't boring despite the simplicity:** a renewal every 0.5–1.5s + camera motion along the lines + **the background never fully still (ripples)**. Probe: movers 1.64, alive 89.9%.

---

## 4. Structure and rhythm (above the shot level)
1. **Cold open 0–1:13** at the fastest rhythm (median shot 1.0s, renewals 12.3/10s) → then the rhythm calms in the chapters (2–3.7s).
2. **The black hierarchy:** ~1.5–2s between scenes, ~3–4s before a chapter, **~5–6s before the biggest turns** (the dark part at 50:42, the climax).
3. **A visual style per chapter** (photo cut-outs → flat illustration → painterly → navy flat → evidence/duotone), with a constant colour code (blue = PayPal).
4. **Callbacks:** the PayPal Mafia photo appears 3 times (B&W mid-story → colour in the epilogue → icons above the heads at the end) = a motif that develops.
5. **Open loops:** "BUT WE'LL GET TO THAT", "WHAT THEY DID NEXT ?".
6. **The emotional peak breaks the pattern:** long black → near-stillness → a real interview.
7. **Desaturating the brand** before the dark turn (50:28) = a visual omen.
8. **Every ad gets its own identity** (moomoo orange) so it doesn't contaminate the story.

---

## 5. Why ours came out "simpler/uglier": the precise list
1. One element per shot (a photo + text in the centre) → **the depth sandwich, cut-outs and diagrams are missing.**
2. Black/flat backgrounds → **moving textured backgrounds are missing** (bokeh/smoke/ripples/grids).
3. Fast cuts in place of in-shot building (median 0.45s).
4. No rack-focus-in, bloom, DOF or extrusion shadows → the "cheap" feel.
5. A chart on a black background = Excel → must be a world (a grid floor/an object).
6. A camera without rotation → must have a slight dutch roll/orbit.
7. A one-colour palette (black/red) → **a constant two-sided colour code is needed** + a bright saturated colour (the PayPal blue is very saturated).
8. Text centred on top of the picture → text must be **part of the scene** (behind the subject, on a floor in perspective, inside a tag/box).

---

## 6. What must be added to the engine (fxkit v2): the to-do list
| tool | for which type |
|---|---|
| `finish(frame, preset)`: grade/duotone + vignette + grain + bloom + lifted blacks | all |
| `rack_in(t, dur=0.25)`: a defocus at the start of each shot | all |
| `bg_live(kind)`: bokeh / smoke / grid / ripples / ticker rows / giant faded icons, moving on their own | all |
| `cutout(img)` (rembg) + `breath()` + `parallax_layers()` + `sandwich(text, subject_alpha)` | A, G |
| `diagram_build()` + `auto_frame_camera()` + `cardify()` | B, I, L |
| `country_object(iso, ramp, extrude)` over SR_HR + `whip_along(path)` | C |
| `duotone()` + `slat_wipe()` + `typed_caption()` | D |
| `split(divider_glow)` | E |
| `counter_on(object)` + `grid_floor_chart()` | F |
| `crowd()` + `head_badges()` | G |
| `evidence_card(macro, dof, highlight_span, karaoke)` | H |
| `camera_path(waypoints, dwell)` with rotation | I, J |
| `chapter_card(template)` + `black(scale)` | K |

## 6b. Sound against picture (measured by `sound_probe.py` + seen through the band images `anatomy/sound_*.jpg`)
| measure | cold open | Ch1 | merger | coup | flat | dark | full |
|---|---|---|---|---|---|---|---|
| low-band jump at the cut (dB) / random | 7.4 / 3.8 | 13.1 / 5.0 | 4.7 / 4.5 | 7.6 / 4.4 | 9.0 / 4.3 | 7.2 / 5.0 | 6.2 / 4.6 |
| cut within ±0.35s of a sentence boundary % / random | 35 / 15 | 33 / 18 | 36 / 23 | 25 / 23 | 5 / 15 | 26 / 19 | 24 / 19 |
| bed under the narration (dB) | −18.9 | −21.6 | −18.5 | −20.4 | −23.1 | −22.2 | −20.9 |

What we learn:
1. **A cut is accompanied by a soft low-band hit** (a thump/whoosh), strongest in the cold open and Ch1; in the cold open 56–70% of cuts sit on a hit against ~30% at random.
2. **The cuts follow the ideas** (sentence boundaries) by ×1.5–2.4 in the narrated chapters; in the "flat" chapter the renewal is driven by visual events, not by cuts.
3. **The bed is ~20dB below the voice**, so the narration is fully clear.
4. **The black pauses** (32 pauses ≥0.8s):
   - Before each chapter there are 3–7s of **total digital silence (−120dB)**.
   - Then the chapter plate with **the same sting every time** (an identical level of −40.8dB before the black at the end of the card), then a hit when the chapter starts.
   - A tension black (39:03, the coup) **keeps the voice running over it**.
5. Cold open 0–60s: in the band image, the low band becomes continuous from 0:40 = the music thickens in the second half of the cold open (escalation before the title).

## 7. What is still incomplete in this analysis (honestly)
- Sound: we cannot separate music from SFX from the voice precisely (no stem separation); the numbers above are statistical.
- The fidelity-gap loop: rebuild types A, B, C, H in the engine and compare them side by side with the probe, before the demo.
