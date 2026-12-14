# Nultrace — WWI full-film continuation plan

**State:** In production; user instructed on 2026-10-18 to continue through the full film. This is treated as approval to proceed from the V5.1 intro. The remaining acts have not been rendered yet.

## Locked source and scope

- Use `WWI_NULTRACE_FULL_SCRIPT_v2_STYLE_PASS.md` as the narrative source for acts 01–13.
- Keep the approved V5.1 intro as the first 49.07 seconds. Drive master: `https://drive.google.com/file/d/19mcsae0zxnSOeg81OpwBNqJt2i9A8aOs/view?usp=drivesdk`. Its local render copy is not present in the current workspace snapshot; retrieve the master for final assembly rather than rebuilding or replacing it. Do **not** replay the v2 script's separate 00 cold-open; its function is already served by V5.1. Continue with act 01 (“Before Sarajevo, let's zoom out…”) so the ending of the hook leads directly into the pre-war context.
- Do not change the V5.1 script, hook VO, or hook VO+SFX mix. No music anywhere in the full film. Use restrained, story-specific SFX and the silences specified in the script.
- Build new project code under `engine/projects/ww1/`; reuse GOLD patterns/primitives as tested. Do not rewrite or modify frozen GOLD units without a demonstrated need and regression test.
- Full narration must retain the approved English wording in v2 unless factual QA requires correction. Preserve v1 and all prior cuts.

## Narration status

The workspace has the V5.1 hook mix (about 49 seconds) and a 48.98-second `voice_take_v1.mp3`, but no full-length VO file. The v2 script contains 4,368 spoken words in total; after removing its duplicate 89-word cold open, the remainder is about 4,279 words. Do not stretch or loop the hook audio to fill the film.

The user rejected the first two voice candidates as insufficiently human, requested a more natural sound, then selected **`voice-03`** after a second English-UK audition. Use that one ID consistently for the complete continuation. The first ten of 22 speech clips have now been generated into `engine/projects/ww1/vo_chunks/narration_01.mp3` through `narration_10.mp3`; they cover acts 01 through the Armenian Genocide / Ottoman passage and total 12:37 of audio. The script is split into 24 manifest entries: 22 VO clips plus a short pause before the Armenian Genocide passage and the required six-second Armistice silence. These are separate MP3 clips only; there is no assembled, word-aligned full VO yet. No music is to be synthesized or added.

The speech tool permits at most ten clips per assistant turn, so the remaining twelve clips must be generated in the next two turns (10, then 2). After that, stitch the VO in narrative order, insert the two scripted silence intervals, align word timings against the actual audio, and mix only the sparse SFX specified by the script. If the user supplies a full VO recording instead, switch to it rather than replacing the selected narrator.

## Narrative / visual sequence

The timings below are the current script map, shifted to follow the 49.07-second approved hook; actual timings will be recalculated from the final spoken audio and pauses.

| Sequence | Approx. content | Visual argument / transition |
|---|---|---|
| V5.1 00:00–00:49 | Approved intro; Sarajevo trace ending before the shot | Preserve as-is; reveal the already-existing European system. |
| 01 | Pre-war Europe, empires, alliances, Balkans, railways | Dated 1914 relief map, actor/system layers, actual rail/telegraph network; show pressure, not inevitability. |
| 02 | Sarajevo and the assassination | Captioned archival evidence, route diagram, failed first attempt, then the shooting without reenactment-as-archive or gore; Sophie is named and pictured. |
| 03 | July Crisis | Readable ultimatum document, 48-hour calendar, Serbia’s qualified reply, date-stamped decisions; each event is an actor choice. |
| 04 | 1914 fronts and trench stalemate | Separate Western/Eastern/Balkan maps; Marne halt, Tannenberg, retreat, trench cross-section, restrained Christmas 1914 encounter. |
| 05 | Global and imperial war | Globe resolves into distinct Europe/Africa/Middle East/Pacific panels; identify colonial status and give Indian troops, African carriers and labourers narrative space. |
| 06 | Ottoman fronts and Armenian Genocide | Dardanelles/Gallipoli/Caucasus/Mesopotamia routes, then human-scale document/place-name memorial with a deliberate no-SFX silence; use careful sourcing and no graphic imagery. Continue with Arab Revolt and the distinct wartime promises/agreements. |
| 07 | Industrial war, 1915–16 | Grounded trench/weapon explanations; U-boats/blockade, Lusitania, Jutland, Italy/East, Verdun and Somme; make “casualties” visibly distinct from “killed”; no spectacle. |
| 08 | Home front | Move from front line to household/factory/rationing/air raids; women shown as workers with agency; label British examples as British. |
| 09 | 1917 crises | Separate Russian revolution timeline from Atlantic telegram/U.S. entry; show French army remaining in defensive position after mutinies; display primary-document wording accurately. |
| 10 | 1918 last gamble | Supply-aware operational map, coordinated Allied advances, Central Powers exits, Kiel mutiny, abdication and railway-carriage armistice. |
| 11 | 11:00 armistice | Clock changes from 10:59 to 11:00; exact 5–7 seconds of silence, then clearly distinguish Western Front armistice from East Africa and later peace. |
| 12 | Versailles and aftermath | Treaty desk, estimates with uncertainty, Article 231’s legal purpose vs political reception, League, four empires, mandates, competing promises, influenza; do not imply a direct inevitable line to WWII. |
| 13 | Conclusion | Return to the opening trace; trace branches into several borders/choices, not one deterministic arrow. Readable Nultrace end card with the specified 3-second hold and silence. |

## Asset and research rules

- Build accurate, dated 1914, wartime, and post-war maps as separate states; the existing GOLD historical base map is Europe/1914 only.
- Use archive only as evidence: caption date/place/source, confirm license/rights and use an appropriate source/credit sheet. Do not use archive as a filler background. Do not fabricate archival speech, footage, or eyewitness testimony.
- Reuse existing verified project assets when appropriate. Any new image or reconstruction must be labelled and sourced; no AI-generated suffering or fake documentary evidence.
- Keep all small words and relationships visible as actions: before/after, but, because, although, across, into, cannot, must, while, and back. Every handoff must inherit an element from the prior shot.

## Production / QA gates

1. Select or receive full VO; calculate word timings from the actual audio, not estimated script time.
2. Create the complete shot map and scene modules; preview each sequence before full rendering.
3. Inspect 0.5-second sheets plus frames around semantic word cues and all transitions; repeat after corrections.
4. Render sequences in separate resumable batches with limited workers, then concatenate without dropping frames or adding a music bed.
5. Verify 1920×1080, 30 fps, exact frame counts, audio mapping, full decode, final black/end-card hold, source credits and no clip/crop/overlap defects.
6. Rejoin the preserved V5.1 intro with the remaining film; upload the full deliverable and updated plan, QC, and source/credit notes. Do not claim independent human review unless it actually occurs.

## Immediate next step

Continue generating the remaining narration clips with the selected `voice-03` ID, respecting the ten-clip per-turn limit. Then assemble and timestamp the full continuation audio before locking scene timings. The user has instructed us to continue the full film; the V5.1 intro is treated as approved for this scope.
