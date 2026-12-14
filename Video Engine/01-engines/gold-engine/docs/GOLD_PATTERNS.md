# GOLD PATTERNS: the units of the approved WWI intro, how to use them, and what each one MEANS

> **Source of truth:** `engine/gold/patterns.py`. These units were extracted from `engine/ww1_intro_v2.py`, the intro the user approved as "خارقة لا تشوبها شائبة" (flawless).
> **Proof:** `projects/ww1/video.py` rebuilds that intro from these units, and `tools/regress_ww1.py` compares it frame by frame with the original. The result must be IDENTICAL.
> **Rule:** never "improve" a unit without re-running the regression.
> **New units** enter `gold/` only after these three conditions are met:
> 1. They are built in the same style (stage, camera drift, hits, finish).
> 2. They pass the gate.
> 3. The user has seen them and approved them.

---

## 1. Why the WWI intro works (the 10 laws, measured on our own approved render)

1. **Every spoken verb gets a visual action on its exact word time.** "declares war" means the arrow lands, the country lifts and WAR is stamped. "accepted nine" means nine ticks land on the counted words. Times come from `tools/words.py`.
2. **One hit per beat on the decisive word.** A hit is a stamp, boom, shake (`shake_at`) and flash (0.18–0.3 s), all together.
3. **Each scene has its own stage colour, which is part of the meaning:**
   - ultimatum and refusal: red;
   - calendar (time): teal;
   - assassination: deep red;
   - chain: blue;
   - choices: amber;
   - map: full colours plus a legend.
   - Stages are always textured (smoke over relief grain) plus dust. Never a flat background.
4. **The camera is never still.**
   - Inside a scene: slow zoom 1.00 → 1.05–1.08 plus a rotation drift of about ±1°.
   - Map shots: keyed camera moves with a tilt of 24–38°.
   - Shake only on hits.
5. **Scenes are joined by motion, not by cuts:**
   - a camera **rush** with zoom blur into the next scene's subject (s1 → card 6 → s2; s2 → Serbia → map);
   - a **whip** of ±0.14 s at a boundary;
   - a **flash** of 0.2 s at a boundary.
6. **Text explains itself.**
   - Headline bars are FULL sentences with a gold date and a colour accent bar.
   - Labels carry flags.
   - Never a lone abstract word.
7. **Maps use real terrain, tilted, with meaning-coded fills and a legend.**
   - The active country lifts (3D).
   - Arrows are arcs.
   - Pins sit on land.
   - One continuous camera journey covers a sequence of events (17 s, with whip blur on fast camera moves).
8. **Countdown and accumulation are always shown as a counter:** n/10, −30 DAYS, 37 DAYS. Ticks are audible.
9. **The finale gathers everything.**
   - The path of all steps, numbered.
   - A circle grows from "regional" to "world".
   - The title slams in over the darkened map.
   - Fade to black.
10. **Sound:**
    - The bed swells into each reveal and sits 17 dB under the VO, with ducking.
    - SFX are 12 dB under the VO (user rule: never loud).
    - An ostinato runs as the clock of an event sequence. A heartbeat plays during a countdown.
    - Whooshes lead the cut by 0.7·d.

## 2. Sentence → unit table (pick the unit, then its HIT WORD)

| Script sentence type | Gold unit | Hit word / action |
|---|---|---|
| A list of demands / conditions / requirements / rules, some accepted | `checklist_cards` | each "accepted" item: tick on its counted word; the refused one gets a red pulse + "?"; counter n/N |
| The exact wording of a clause / law / document / message | `document_reveal` | words appear on their VO times; verdict stamp (REFUSED / BANNED / APPROVED) + red flash + shake; magnifier = "investigation" |
| A declaration / attack / move between two places | `map_shot` + `Arrow` + `HitRings` + `Headline` | the arrow lands on the verb; the target lifts; rings + stamp; headline = full sentence + date |
| A sequence of events across a region | ONE `map_shot` with camera keys | each event: `FillIn` country + `Label` with flag + `Arrow`; a `Headline` per event; `whip_cam=True` |
| Something neutral / safe / protected gets violated | `BreakingBadge` | the badge snaps in two on the violation word |
| Night / secret / late decision | `night_fn` + `NightGlow` | city lights |
| "N days / years between X and Y" | `CounterPanel` (on a map) or `calendar_flip` (alone) | numbers count on the words; ticks |
| A date and "one month earlier / later" | `calendar_flip` | the page drops (thump), then pages tear (ticks), −N DAYS |
| Introducing a person / title + the event that hits them | `title_hit` | crack + stamp + flash + shake on the event word |
| "It wasn't automatic / inevitable — it was X" | `chain_break` | chain links snap on "but"; the real cause slams in (gradient, 280 px) |
| 3–5 decisions / factors / causes / steps | `choice_cards` | each card lands on its word (stamp); the camera follows the active card; reveal all |
| A wave of consequences spreading from one point | `RingWave` | countries rise as the wave passes |
| Recap of the whole chain of events | `PathOfSteps` | numbered nodes appear in order |
| From local to global ("a regional crisis became a world war") | `GrowCircle` + `TitleSlam` | the circle grows, then the title slams in |
| The film's title | `TitleSlam` (over a map) | boom + flash + shake |

**Not yet in gold (learned, but not yet built to this standard).** These must be added one at a time, regression-guarded, and approved by the user:

| Pattern | Rulebook section | Learned from |
|---|---|---|
| Evidence page with a moving highlight | §34 | Crypto / Apple |
| Founder voice quote with a waveform | §33 | Apple |
| Number reel on an object | — | PayPal / Apple |
| Archive photo push with a spotlight | — | — |
| Headline pile | — | — |
| Product studio (3–5 %) | §35 | — |
| Morph-continuity designed scenes | §32 | — |

Unproven drafts of these ideas live in `engine/_archive/v3_draft_unproven/`. They are ideas only; they have NOT passed the gate.

## 3. Parameters (short; the full docstrings are in `gold/patterns.py`)

All times are ABSOLUTE video seconds. Use `V(word_time)` = narration time + VO offset.

- **`checklist_cards`**
  - Signature: `(t0, t1, title, subtitle, items[≤10], ticks=[(idx, t)], flagged=(idx, t), counter_label, counter_t, note, stage=dict(inner, outer, smoke_col, smoke_amt, seed), rush_to=idx)`.
  - 2 rows when there are more than 5 items. The camera rushes into `rush_to` during the last 0.65 s.
- **`document_reveal`**
  - Signature: `(t0, t1, heading, words=[(w, t)], lines=[[idx…]], caption, stamp_text, stamp_t, sil_geom, sil_color, sil_label=(txt, t), magnifier=(ta, tb), rush_t)`.
- **`map_shot`**
  - Signature: `(t0, t1, geo, camkeys=[(t, cam_at(lon, lat, zoom, tilt, rot), ease)], layers=[…], base_fills={key: color}, night_fn, whip_cam, post=dict(z, hits, shake_amp, flash, fade_black))`.
  - Layers: `FillIn`, `FillFlash`, `LiftFn`, `Label`, `City`, `Arrow`, `HitRings`, `Headline`, `BreakingBadge`, `NightGlow`, `RingWave` (+`.drawer()`), `CounterPanel`, `Legend`, `QuestionBar`, `PathOfSteps`, `GrowCircle`, `TitleSlam`, `Custom`.
  - The list order is the drawing order. Fills and lifts are applied before the map renders.
- **`calendar_flip`**: `(t0, t1, date, flip_days, flip_a, flip_b, before_texts, flip_header, direction=-1)`.
- **`title_hit`**: `(t0, t1, icon_kind, name, name_t, role, role_t, line2, line2_t, hit_t, stamp_text)`.
- **`chain_break`**: `(t0, t1, words=[(W, t, col)], nodes=[(flag_code, NAME)], break_t, sub=(txt, t), slam, slam_t)`.
- **`choice_cards`**: `(t0, t1, title, cards=[(icon_kind, TITLE, sub, color, t)], reveal_a, reveal_b)`.
- **`Video`**: `(scenes, dur, whips={t: ±1}, flashes={t: amount}, build=name, audio=mix.wav)`.
  - CLI: `preview T…` | `sheet NAME.jpg T…` | `render` | `encode`.
- **`Score`** (gold/audio.py): `bed(swell_t, swell_v)`, `ostinato(t_start, t_end, env_t, env_v, mute)`, `heartbeat`, `tick`, `boom`, `stamp`, `crack`, `clank`, `whoosh`, `thump`, `mix(vo, out, vo_offset)`.

## 4. Current limits (honest)

- **`mapkit` is Europe only.**
  - It uses a Lambert projection over lon −20..75 and lat 25..75, with 1914 borders (`world_1914.geojson`).
  - Other regions or modern borders need an extension of mapkit: a projection plus geojson parameter, with the WWI regression kept identical.
- **Flags and medallions:** `fxkit.flag` has DE, RU, RS, FR, BE, AH, UK only. Add new codes in fxkit; this is additive and safe.
- **Icons:** `fxkit.icon` has scroll, soldiers, plan, border, crown and magnifier. Add more the same way.
- **No photos or archive footage units in gold yet.** See the "not yet in gold" table in §2.
