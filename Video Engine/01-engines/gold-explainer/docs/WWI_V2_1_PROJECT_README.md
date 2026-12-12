# WWI V2.1 independent rebuild — project entry point

This is the single project root for the new WWI V2.1 introduction inside `engine/gold/`. It is separate from `engine/projects/ww1/` originals. No edit to the source V2, V3, V5.1, or original V2 audio mix is authorized by this branch.

## Status now

- The rejected earlier cut is **not a template and not an approved review cut**.
- A full new story order and visual shot treatment are in `SHOT_TREATMENT.md`.
- `source/` contains the original VO source, selected voice-04 insert, a self-contained map-toolkit copy (relative asset paths), required fonts/relief/map textures and historical 1914 geographic data, plus one sourced NARA photo for possible use.
- **No new preview render has been made from this treatment yet.** The next build gate is a 10–12 second opening + map-expansion excerpt, then user review before expanding to the full ~74–75 second intro.
- No final-master status is claimed.

## Required reads

1. `../../STYLE_BIBLE.md` and `../../DIRECTING_DECISION_TREE.md`.
2. `../../reference_study/OBSERVATIONS_AR.md` and `../../reference_study/TEXT_MATCH_CUT.md`.
3. `../../standards/EXPLAINER_VISUAL_SYSTEM.md`.
4. `SHOT_TREATMENT.md` and `source/assets/archival/README.md`.
5. Original V2 source may be inspected only for quality principles/timing/VO source context; never re-use its rendered frames or scene functions as V2.1 picture.

## Audio assembly

- Base VO A: original VO `0.00–5.14s`.
- Insert: chosen `voice-04`, local insert `0.00–23.99s`.
- Base VO B: original VO `5.14–48.54s`.
- Preserve the approximately 0.50s VO lead offset and original SFX; music bed is removed in this branch.
- Keep the exact voice phrase sequence and source timestamps in an audio cue ledger before mixing; do not generate or splice any new sentence without explicit user approval.

## Historical/material guardrails

- Historical boundaries and labels must reflect the year on screen; use the 1914 atlas data only for the historical claims it supports and document any additional map source.
- Casualty number remains qualified as an estimate (~16m military and civilian deaths), with source/classification differences stated. No financial-cost claim.
- Empires end at distinct dates: Russia 1917, Germany 1918, Austria-Hungary 1918, Ottoman Empire 1922.
- Never generate photographs/AI images. Every archive has an origin/license/source caption in `source/assets/archival/README.md`.
- V2 remains untouched; the final visual treatment must be authored from scratch even when it uses the same facts.
