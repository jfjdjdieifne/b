# vox-styled-reels, ported to this sandbox — what is real and what is not

Date: 2026-12-13 · branch `arena/3dc01639-b`

## Why a port at all

Four engines were proposed: `ali-abassi/remotion-templates` (352 MB, no license file),
`htlin222/vox-styled-reels` (4 MB), `21prnv/mapcast` (12 MB, MIT), plus the earlier
`yzsp-studio/vox-style-video-generator`. All of them render through **Remotion or
Playwright**, and both need a Chromium. In this sandbox every browser source returns
`000`:

| source | status |
| --- | --- |
| `storage.googleapis.com/chrome-for-testing-public` | `000` |
| `dl.google.com` | `000` |
| `playwright.azureedge.net`, `cdn.playwright.dev` | `000` |
| `objects.githubusercontent.com` (release assets) | `000` |
| `registry.npmjs.org`, `pypi.org`, `github.com`, `codeload.github.com` | OK |

So `npx remotion browser ensure`, `playwright install chromium`, and downloading an
AppImage from a GitHub release are all impossible here. `@sparticuz/chromium` installs
but its binary needs `libnspr4/libnss3/libnssutil3`, which the image does not ship.

**Consequence:** no repository in that list can execute as shipped in this environment.
What can be executed is the *design system* of `vox-styled-reels`, which is fully
readable, small, and numeric.

## What was taken from the repository (not invented)

`video_engine/voxreels/theme.py` quotes `remotion/theme.defaults.ts`:

- colours `#F5F2E8 / #111111 / #C8302A / #E8C018 / #1E3878`
- fonts 72 / 56 / 48 / 24, header margin 56, content left 170, detail indent 52
- anchors title 120, answer 400, detail band 660
- grain 0.06 overlay, boil 10 fps, baseFrequency 0.9, 2 octaves
- paper 0.06 multiply, baseFrequency 0.012/0.02, 4 octaves, seed 7
- vignette 0.18 from 48 %, grid 40 px @ 45 % chance, dots 1–3.2 px
- marker stroke 7, segments 9, wobble 2.4, sag 3, overshoot 3 %, draw 280 ms
- camera push-in 1.015, detail gap 300 ms, scramble 14 frames
- SFX `Tink.m4a` / `Pop.m4a`, music bed `bg_music.mp3` (copied to `assets/voxreels_sfx/`)

`video_engine/voxreels/overlay.py` reproduces `PaperTexture / GrainOverlay / Vignette /
GridBackground / MarkerText / Outro`; `card.py` reproduces the `LongForm` layout
(title band, pinned yellow answer box with the two misregistration shadows, detail
band, progress dots). The deck is written in the repository's own `cards/*.json`
shape: `examples/cards/escobar_ar.json`.

## What is *not* the repository

1. **The renderer.** Frames are drawn with Pillow + numpy, not React/Remotion. The
   numbers are theirs; the drawing code is ours.
2. **Karaoke timing.** The repository gets word boundaries from TTS. Here the words
   are spread across each measured clip by character weight, so a word can sit a few
   tenths of a second off the voice. `Card.time_words()` says so in its docstring.
3. **Arabic shaping.** Pillow in this image has no raqm, so `arabic_reshaper` +
   `python-bidi` shape and order the text manually, in Noto Kufi Arabic (weight 800).
4. **Resolution.** 1280×720 instead of the composition's 1920×1080; every anchor is
   scaled by 0.6667 (`theme.Scale`).

## The film

`out/escobar_reels.mp4` — 31.233 s, 937 frames, 30 fps, 1280×720, H.264 460 kb/s +
AAC, 5 cards:

| card | seconds |
| --- | --- |
| forbes-1989 | 5.96 |
| the-route | 6.56 |
| state-within | 4.88 |
| the-war | 4.84 |
| dec-1993 | 8.08 |

Audio = measured voice per card + `Tink`/`Pop` on the reveals + `bg_music.mp3` at 0.10
swelling to the end. Render cost 148 s (0.16 s/frame).

Rebuild:

    python3 examples/scenes/build_escobar_reels.py --preview   # 5 stills, ~5 s
    python3 examples/scenes/build_escobar_reels.py --render

## Honest read

This is a *flashcard explainer*, which is what vox-styled-reels is: a title, a yellow
answer box, a supporting line, five progress dots. It is not a documentary and it is
not the paper-collage engine — those are `out/escobar_third.mp4` (our compositor) and
the unrenderable vox skill. What is proven here: the repository's design system can be
reproduced faithfully, its card schema can carry an Arabic deck, and its SFX/music mix
works. What is not proven: that the React components themselves run.
