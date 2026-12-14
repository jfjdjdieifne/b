# Scene 001 v2 — Synchronization Design & Validation Plan

**Sentence:** In 1993, one of the richest criminals in the world was hiding inside a house in Colombia.
**Method:** masked rise reveals (overflow mask, translateY 112%→0, smoothstep easing, opacity).
Each word's entrance duration is scheduled so it reaches its **fully readable state at or before its spoken onset** —
emphasized words land 60ms early; standard words land exactly at onset. No universal lead constant.

| # | Word | Audio onset (s) | Anim start (s) | Fully readable (s) | Readable − onset (ms) | Emphasis |
|---|---|---|---|---|---|---|
| 1 | In | 0.00 | -0.34 | 0.00 | +0 | — |
| 2 | 1993, | 0.23 | -0.09 | 0.17 | -60 | yes |
| 3 | one | 1.05 | 0.71 | 1.05 | +0 | — |
| 4 | of | 1.23 | 0.89 | 1.23 | +0 | — |
| 5 | the | 1.48 | 1.14 | 1.48 | +0 | — |
| 6 | richest | 2.02 | 1.70 | 1.96 | -60 | yes |
| 7 | criminals | 2.35 | 2.03 | 2.29 | -60 | yes |
| 8 | in | 2.62 | 2.28 | 2.62 | +0 | — |
| 9 | the | 2.98 | 2.64 | 2.98 | +0 | — |
| 10 | world | 3.20 | 2.86 | 3.20 | +0 | — |
| 11 | was | 3.62 | 3.28 | 3.62 | +0 | — |
| 12 | hiding | 3.92 | 3.58 | 3.92 | +0 | — |
| 13 | inside | 4.33 | 3.99 | 4.33 | +0 | — |
| 14 | a | 4.58 | 4.24 | 4.58 | +0 | — |
| 15 | house | 5.57 | 5.23 | 5.57 | +0 | — |
| 16 | in | 5.83 | 5.49 | 5.83 | +0 | — |
| 17 | Colombia. | 6.28 | 5.96 | 6.22 | -60 | yes |

## Post-encode validation protocol (mandatory before approval)
1. Extract the frame at each word's fully-readable timestamp from the encoded MP4 (not the PNG sequence).
2. Visually confirm the word is complete and settled in that frame; check one frame earlier is mid-rise.
3. Cross-check audio onsets in the muxed MP4 against `timeline.json` (mux must not shift audio; `-shortest` stream copy of the VO slice only).
4. Report any word whose readable frame lands after its onset frame — zero tolerance.

## Assets (provenance & limits)
- **Mugshot 1976** (`DEMO1_ESCOBAR/assets/escobar_mug_1976_pd.jpg`, 1280×1331): authenticated Colombian police photograph, public domain. Feathered-edge treatment in-engine; full image, no crop.
- **Escobar at La Catedral bars** (`assets_scenes/escobar_bars.jpg`, 980×551): authenticated period photograph of Escobar in custody. Used for the 'hiding/confined' beat.
- **Medellín hillside (Manrique/Comuna)** (`image-search/medellin-colombia-hillside-houses-citysc-2.jpg`, 612×400): real Medellín residential hillside. **Storyboard-grade resolution only** — upscaled ~3.1×; a full-resolution licensed original must replace it before production.
- **Los Olivos house imagery: rejected.** Available photos either show the present-day Spanish-school banner (unusable text in image) or the banned death photograph. No fabricated house imagery was created; the bars photograph + Medellín hillside carry the 'hiding inside a house in Colombia' beat spatially instead.

## Visual journey (one continuous spatial move, no cuts)
Medellín hillside environment throughout → date typography (In / 1993,) → mugshot plane enters in 3D space beside editorial phrase stack (one of the / richest / criminals) → phrase stack exits as the La Catedral bars layer crossfades beneath during 'was hiding' → closing lines settle (in the world was hiding / inside a house in Colombia.) with the bars image dominant. Camera: single slow push-in + lateral drift across the whole 7s; dust particles share the space.