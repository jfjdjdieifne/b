# WWI full-film production status — 18 October 2026

**State:** In progress. The user explicitly authorized continuing the full film from the approved V5.1 intro. The full continuation has not yet been rendered.

## Locked decisions

- Preserve the approved V5.1 intro exactly as the first 49.07 seconds; continue with act 01 and do not repeat the v2 cold open.
- Use the v2 script wording and selected English-UK conversational voice `voice-03`. Do not alter narration or the existing hook mix.
- No music. Use only purposeful silence and restrained, story-specific SFX.
- Keep the approved V5 visual direction; refine semantic clarity and continuity. V4 is not an approved reference.

## VO status

- 20 of 22 continuation clips are generated: `narration_01.mp3`–`narration_20.mp3`; combined duration 24:29.6. The clips are separate MP3s, not an assembled full VO.
- File map: `narration_01`–`narration_09` cover manifest chunks 01–09; `narration_10` covers chunk 11 because chunk 10 is a silence slot; `narration_11`–`narration_18` cover chunks 12–19; `narration_19`–`narration_20` cover chunks 21–22.
- Remaining speech clips: chunks 23–24 (2 clips), to be generated in the next turn because the per-turn synthesis cap has been reached.
- Faster-Whisper `base.en` produced raw word-timestamp baselines for the 20 existing clips. Transcript similarity to the script ranges from 94.2% to 99.6%. This is ASR-derived timing, **not forced alignment**; it must be checked against the exact source before driving word-cued shots.

## Silence and edit inserts

- Chunk 10: 2.0-second complete silence before the Armenian Genocide passage.
- After the sentence naming the genocide, `narration_10.mp3` / chunk 11 already contains a near-silent natural gap of about 1.3 seconds after “disease.” and before “The victims were Armenian men, women, and children.” Timing and energy inspection confirm it; preserve the gap and do not add another 2.0 seconds or modify/regenerate the VO.
- Chunk 20: exact 6.0-second Armistice silence, no SFX and no music.
- No final audio assembly or SFX mix exists yet.

## Visual / rights work

- Full 13-act semantic shot plan and a working asset/provenance register are prepared.
- A reusable semantic editing protocol now applies to all Nultrace videos, not only WWI.
- V5.1 intro master is in Drive; its local render copy is absent from the current workspace snapshot. Retrieve the master for final assembly; do not rebuild or replace it.
- No act 01–13 final scene modules or full-film render are complete yet.

## Next production steps

1. Generate the final two clips (chunks 23–24) with `voice-03` on the next synthesis turn.
2. Check clip durations and speech against the exact script; assemble in manifest order with the silence slots and preserve the natural genocide gap.
3. Review and refine word timestamps; then lock cue times and build scene modules with clear semantic transitions.
4. Source and verify rights for new archival material; build dated historical map states separately.
5. Preview each act, render resumable batches, run technical/content/rights QC, join to the untouched V5.1 intro, and upload the final video plus updated credits/QC.