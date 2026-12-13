# The word-locked engine — every spoken word owns a moment

Date: 2026-12-13 · branch `arena/3dc01639-b` · film: `out/escobar_words.mp4`

## What the user rejected, and what this answers

The earlier cuts were called a slideshow, then "not aligned with the words and the
script". Both were true for the same reason: the picture was timed by hand against
sentence boundaries, so nothing on screen belonged to a *word*. This engine removes
the hand: it reads the script, loads the measured voice, places every word in the
audio, and gives each word a visible consequence.

## The chain

1. **Script in.** A list of beats, each with its text and its audio clip
   (`--script script.json`, schema `{"beats":[{"text":…,"audio":…}]}`). Nothing in the
   engine names Escobar, Colombia or 1993.
2. **Word alignment** — `video_engine/semantic/align.py`. No ASR is reachable in this
   sandbox (Whisper, Vosk and pyannote weight hosts all return `000`), so boundaries
   come from the audio itself: a syllable-weighted prior (Arabic long vowels as
   nuclei) snapped to the nearest energy dip within ±160 ms. It reports a confidence
   so a bad alignment can be refused instead of silently shipped.

   Measured on this film: beat 1 `0.439`, beat 2 `0.486`, beat 3 `0.189`,
   beat 4 `0.366`, beat 5 `0.433` (mean `0.383`). Beat 3 is the weakest and is the
   one place where a word can land visibly late.
3. **Sentence type** — `render.classify`. Precedence, not a vote: a named place wins;
   two date stems make a chronology; a quantity makes a number; otherwise the shot is
   about a person. Beat types on this film: number, place, number, chronology, place.
4. **Layout once, draw per frame** — `render.layout` wraps the Arabic sentence
   right-to-left, measures every word box, and marks the words that will get a marker
   stroke (quantities with a unit).
5. **Compose** — `frame.draw_scene`: a dark slate holding the sentence's object
   (counting numeral, dotted grid + pins + arc, timeline rail, portrait), the sentence
   typed in word by word on its beat, a marker stroke drawn under marked words at
   `start + 50 ms` over 280 ms, and a dialogue ribbon across the top that lights each
   word exactly when it is spoken.
6. **Finish** — grain 3.2, vignette 0.34, 0.4 px channel misregistration
   (`collage.board.print_finish`).

## Numbers

| | |
| --- | --- |
| film | `out/escobar_words.mp4` |
| duration | 31.433 s (943 frames @ 30 fps) |
| size | 23 MB (crf 21, faststart) |
| resolution | 1280×720 |
| render | 127.3 s wall (0.135 s/frame) |
| assets | 5 voice clips, 1 portrait, 0 stock footage |

## What is honest about it

- **Word times are estimated, not transcribed.** Mean dip confidence 0.38. The film
  is word-locked, but not frame-accurate to the voice.
- **Four shot families only** (number, place, chronology, person). Money has no shot
  of its own: "رشاوي لميّة" renders as a numeral because `classify` has no reliable
  money signal yet.
- **No archive footage.** The portrait is a press photograph downloaded through image
  search, not a licensed archival plate.
- **720p.** The layout is authored in pixels at this size, unlike the vox-styled port
  which scales a 1920 design.

## Generalisation, concretely

    python3 examples/scenes/build_escobar_words.py \
        --script my_script.json --out out/my_film.mp4 --render

The only Escobar-specific things in that command are the JSON and the file name. The
remaining work to make it "invent ideas" for any subject is in `classify`: more
sentence families (money, conflict, comparison, collapse) and more objects per family.
