# Apple "Apple Is Now Completely F*cked" (MOON, 17:29, 1080p60): a deep execution breakdown (v1, 2026-10-17)

> Sources:
> - **The eye review** covers the whole video 0:00–17:29: 35 filmstrip pages at 2fps plus 145 micro pages at the full frame rate (60fps, 0.4s per row) for every place with motion or a cut. The sponsor was skipped on purpose. Lessons A1–A87 are in `notes_eye.md`.
> - **deep_probe** ran on the whole video at 10fps (`apple.mp4.probe.csv/json`).
> - **The mode split** is per second, using labels **taken from the eye notes themselves**, not a colour guess (`kb/apple_mode_split.py` → `mode_split.json`).
> - **16 probe windows** (`probe_windows.md`).
> - **sound_probe** ran on the whole video (`sound_probe.json`, `sound.log`).

## 0. The bottom line in one sentence
Apple isn't PayPal (a lot of designed motion) and it isn't Crypto (a presenter plus a concept board). It is a **calm argumentative documentary, built from Apple's own material**: keynotes, promos, the founder's interviews, articles. It is held together by **continuity rather than cutting** (morphs, dissolves, colour matching) and **6–8 motifs repeated with a fixed meaning**. Its single 3D device is a real product in a studio, used rarely (~3% of the time). Its emotional peak is **74 seconds on a single photo plus a waveform**.

## 1. The numbers

| | median shot | cam % | movers | 2+ % | renew/10s | alive % | longest still |
|---|---|---|---|---|---|---|---|
| **Apple full** | **~4.0s*** | 52.3 | 1.72 | 38.6 | 8.4 | 84.7 | 8.5s |
| PayPal full | 2.5 | 75.2 | 2.18 | 54.4 | 7.2 | 89.8 | — |
| Crypto full | 2.2 | 47.0 | 1.52 | 41.1 | 5.8 | 83.2 | 10.1s |
| Escobar v3 (ours) | 0.45 | 72 | 0.78 | 13 | 12.4 | 84.7 | — |

*deep_probe counts every dissolve as several cuts (356 "cuts", a median of 0.2s, which is wrong). After merging cut-seconds less than 1.5s apart we get **152 shot events → a median of 4.0s and a mean of 6.9s**. The micro run (merged at 1.0s) agrees: 143 shots, median 3.8s. **Apple's shots are nearly twice as long as PayPal's and Crypto's**, and yet the video isn't boring (see §3).

### The split by mode (per second, labels from the eye notes)
| mode | share of time | cuts/10s† | cam % | movers | 2+ % |
|---|---|---|---|---|---|
| Clips/archive/keynote with its own audio | **41%** | 3.3 | 50 | 1.82 | 43 |
| Designed 2D/2.5D (UI, timeline, charts, ring) | 21% | 2.5 | **63** | 1.88 | 48 |
| Pages/articles (evidence) | 18% | 4.1 | 51 | 1.47 | 31 |
| A still + waveform (the climax) | 7% | **0.1** | 39‡ | 1.16 | **0** |
| True 3D (a product/symbol) | **2.8%** | 2.8 | **83** | **2.19** | **66** |
| A photo/still | 1% | 0.9 | 36 | 0.91 | 18 |
| Sponsor | 9% | 8.0 | 44 | 1.79 | 36 |

†Inflated by dissolves; use it for relative comparison only. ‡The push in the still segment is ~9% over 67s, which is below the tool's threshold; most of the "cam" reading there is waveform noise. The truth by eye: one very slow push.

### Windows (`probe_windows.md`): the mode determines the numbers again
| window | cuts/10s | cam% | movers | 2+% |
|---|---|---|---|---|
| Opening (3D + morph) 0–35 | 2.6 | **86** | 2.36 | **74** |
| Ternus as a UI tile 30–65 | **0.6** | **92** | 1.95 | 46 |
| Proof chain (screens) 1:43–2:28 | 5.1 | 89 | **2.87** | **78** |
| Montage of reactions 5:17–5:41 | **7.9** | 69 | 2.07 | 58 |
| Jobs 2007 raw 6:00–6:27 | 3.6 | 52 | 1.54 | 25 |
| Reading mode (an article) 6:53–7:17 | **0** | 57 | **0.80** | 4 |
| List + carousel + flat-lay 7:40–8:01 | 2.9 | 67 | 1.82 | 52 |
| Anatomy + bio timeline 8:07–8:40 | 2.7 | 58 | 2.16 | 61 |
| Year timeline 10:05–10:21 | 0.6 | 70 | 2.23 | 50 |
| **Still + waveform 12:07–13:20** | **0** | 39‡ | 1.16 | **0** |
| Buffett interview 13:29–13:58 | 1.0 | 33 | 1.65 | 38 |
| Death (date + 3D + ink) 14:32–14:46 | 1.4 | 56 | 2.01 | 43 |
| Ring + services 15:31–15:45 | 5.0 | 58 | 2.22 | 57 |
| Pile of headlines 15:53–16:06 | 6.2† | 8 | 0.87 | 8 |
| Ending 17:14–17:29 | 8.0† | 39 | 1.15 | 13 |

### What the numbers say
1. **The designed scenes are the richest moments** (the opening: 86% camera with 74% of the time at 2+ movers; the proof chain: 2.87 movers). Apple's scenes are as rich as PayPal's, but **fewer** (21% + 3%).
2. **The true 3D is short and dense**: 2.8% of the time, but always moving (83% camera, 66% at 2+ movers). 3D never sits still.
3. **The quotation (41%) carries the length**: raw clips with their own audio, a ~3.3s rhythm, and the person's real motion as the mover.
4. **The extreme ends of the mode law were confirmed**: reading mode with 0.8 movers (the highlight alone), and the emotional peak at 0 cuts for 74s.

## 2. Sound (sound_probe, whole video)
| measure | Apple | PayPal | Crypto (opening) |
|---|---|---|---|
| cut on a hit | **36.6%** (random 39.9) | 56.0% (random 40.8) | 39.7 (random 41.8) |
| low-band jump at a cut | 4.6 dB (random 4.8) | **6.2** (random 4.6) | 4.6 (random 3.6) |
| cut inside a VO breath | **16.9%** (random 7.0 → **2.4×**) | 12.5 (9.8) | 2.9 (3.0) |
| cut on a sentence boundary | 21.1 (random 15.7) | 24.1 (19.4) | 25.0 (24.0) |
| bed under the VO | **−22.1 dB** | −20.9 | −16.2 |

**The meaning:** Apple **doesn't cut on hits** (below random), and there's no whoosh on its dissolves. **It cuts in the narrator's breaths**, 2.4× more than chance. The music sits ~22 dB under the VO. The only hits come at the end of the black pauses (2/2: the sponsor's boundaries). → the card `ap_sound_breath_cut`. A rule for us: **dissolve continuity + cutting on the breath + a quiet bed** = the sound of "a thoughtful analysis"; **cutting on hits** = the sound of "an energetic explainer" (PayPal). The two are different choices for different tones.

## 3. How it holds attention with long shots (the 5 secrets)
1. **The morph replaces the cut**: 35s with one cut in the opening (0.6 cuts/10s at 30–65s), but camera motion at 92%. The eye never stops, and it never gets an "end of slide" moment.
2. **The source of the voice changes**: narrator ↔ keynote ↔ Jobs ↔ Buffett ↔ reporter. A new voice = a new rhythm without any visual change.
3. **Contrast by placing things side by side**: Meta today ↔ Jobs 2007; Jobs' prices ↔ Cook's prices (matched framing); Apple's hype ↔ Siri's failure. The editing makes the argument.
4. **Stillness is kept for the peak only** (7% of the time, all in one place).
5. **The motifs are learned**: number reel ×5, warm leak ×10+, multi-flash ×4, colour drain ×4, iris/spotlight ×3, year timeline ×3, archival frame strip ×2, ecosystem ring ×2 (opening and end). The viewer understands the meaning without explanation.

## 4. Apple's shot types (for the engine)
| type | when | ingredients | reference times |
|---|---|---|---|
| A product studio (true 3D) | a physical product or symbol | a PBR model, a rim light, smoke or a floor, a slow turn, entering from outside the frame | 0:00, 0:10.5, 14:33 |
| A morph chain (2D UI) | a narrative explanation | a reel → panel → card → tile → photo → footage, matched background colour | 0:30–1:05 |
| A proof chain | a calculation or comparison | real screenshots + a yellow highlighter + a slow push + a white flash between them | 1:48–2:03 |
| A label → chart | from an example to a pattern | a flag pill grows into a bar, the rest come in, pull back, colour gradient | 2:28.6–2:37 |
| A raw quotation | the clip itself persuades | the clip with its own audio, no graphics, a date stamp, exit through a light leak | 4:31, 6:00, 13:29 |
| Reading mode | an article longer than one sentence | the page rises → double exposure → dark mode + one lit paragraph moving with the VO | 6:46–7:17, 14:03 |
| Anatomy | why an object succeeded or failed | a cut-out on a textured dark background + thin leader-line labels synced with the VO | 8:07.5 |
| Year timeline | history year by year | a glowing line + rolling year + product + price over a blurred archive | 9:58–10:51 |
| Still + waveform | the founder's audio quote | a b/w portrait + a reactive white waveform + a 6–10% push, no cuts | 12:07–13:21 |
| Matched portraits | comparing two leaders | the same framing + a soft wipe + a price arrow that changes | 15:04–15:12 |
| Ecosystem ring | dependency or a closed system | a ring rotating around a person or icon with the products on it | 0:22.9, 15:33.9 |
| Pile of headlines | consensus | 3–4 headlines from different outlets, ~4s each, dissolve + red/yellow highlight | 15:53–16:16 |
| Colour verdict / ending | a moral turn or the end | the symbol changes colour (white→red, colour→b/w, red ink) + slow black | 2:39, 14:42, 17:25 |

## 5. Dimension (the 3D question) — evidence for 3D_PRINCIPLES
- **True 3D ≈ 2.8% of the time, and only for**: the product (the foldable iPhone, the dark iPhone in smoke, the iPhone 4S on the date of death), the symbol (the Apple logo holding a gold Macintosh, the globe with the logo), and a symbolic set (the debate podiums).
- **Always with**: a rim light, glossy reflections, smoke or a dark floor, slow rotation, an entrance from outside the frame, and cinematic DOF. Never an object sitting still in a void.
- **The exception**: the debate podiums (5:10) sit on pure black. That works because the scene is a comedy gag lasting 2.6s, and the wood material and lighting are realistic. Rule: pure black is acceptable **only** for a short gag scene with a realistic material, and never for an explanatory scene.
- **2.5D** (pages, the frame strip, the ring, the anatomy, the year timeline) ≈ the bulk of the designed material. **2D** for UI, numbers and reels.
- Consistent with the decision rule: relation/number → 2D; document/photo → 2.5D; product/material → 3D.

## 6. What we take (the summary in the rulebook v1.5 §31–§36)
- 6–8 motifs with fixed meanings, decided before design starts (a "motif sheet" for every video).
- Borrow the subject's own design language when it has one.
- Sample the colour of the next clip and use it as the background of the graphic before it.
- Morph instead of cut in designed narrative scenes.
- A long quotation in the source's own voice; a waveform when it's audio only; a cutaway when a third person is named.
- Reading mode up to 17s if the highlight changes every 2–4s.
- True 3D for a product or symbol only (≈3–5%), always in a lit environment.
- Cut on the narrator's breath with a −22 dB bed for an analytical tone; hit-cuts only for an energetic tone.
- The ending = the strongest motif on the central symbol, then black.

## 7. The tools' limits (Apple-specific)
- deep_probe inflates cuts on long dissolves (356 vs ~150 real). Always merge cut-seconds within 1–1.5s before computing shot length.
- An ultra-slow push (<0.01/s) doesn't register as camera motion; a waveform registers as a "mover".
- The micro_events short_shots during dissolves (smoke, ink, a fade to white) are mostly false. The eye decides.
