# Final QC — Nultrace: The First World War

**Master:** `/home/user/NULTRACE_WWI_Full_Film_V5.1_Final.mp4`  
**Date:** 19 October 2026  
**Result:** **PASS** for the checks listed below. This is the final continuous master; V5.1 remains the untouched opening source.

## Media verification

- Container: MP4
- Video: H.264 High, 1920×1080, 30 fps, yuv420p
- Total frames: **50,940**
- Runtime: **28:18.00** (1,698.00 s)
- Audio: AAC-LC, 44.1 kHz, stereo, approximately 191 kb/s
- Master size: **1,760,049,302 bytes**
- SHA-256: `b89d20551c832909a408014f0f615edd77d965072e7f875d221dc5c46f1b845f`
- Full A/V decode using the bundled FFmpeg decoder with `-xerror`: **passed; no decode errors** (218.8 s wall time).

## Audio / timing integrity

- The 22 supplied narration MP3s were assembled in their original order. The continuation PCM timeline is **1,648.9326 s**; the 49.07-second V5.1 opening brings the combined program to about 28:18.
- The V5.1 master’s opening video was packet-copied, not re-encoded. Its audio was decoded for continuous timeline assembly and encoded once into the final AAC delivery stream; no edits, gain changes, SFX, or music were added. The assembled PCM opening matches the source master’s decoded PCM sample-for-sample over the checked first 48 seconds.
- No additional silence was inserted after “disease”; the short natural pause remains as recorded. The separate 2-second lead-in before narration_10 is preserved.
- Silence windows measured as exact zero in the assembled PCM:
  - Continuation 670.3007–672.3007 s: 2 seconds
  - Continuation 1335.7472–1341.7472 s: 6 seconds
  - Continuation 1645.9326–1648.9326 s: 3-second silent end-card tail
- The final end-card is visible from approximately 1695.0 s through the final frame. `LAST STEP?` was checked after encoding: fully legible, inside safe margins, and not overlapping the separate Nultrace emblem.

## Visual / historical checks

- All 13 continuation act sources compiled. Preview sheets were generated and reviewed after cue retiming; the last two aftermath acts use an unpoliticized global coast silhouette rather than treating 1914 national borders as a 1918–19 map.
- The final MP4 includes the approved V5.1 intro, all acts in sequence, and the final silent end card.
- The Sarajevo insert is captioned as a 1915 printed illustration—not a photograph of the assassination. Other archival images are captioned and used as evidence cards, not backgrounds.
- The Armistice clock distinguishes the 05:00 signature from the 11:00 effective time. The six-second silent hold is preserved. The aftermath distinguishes the Western Front ceasefire from later fighting elsewhere.
- The Somme graphic distinguishes 57,470 casualties from 19,240 killed. Italy’s 1914 neutrality, the distinct wartime promises, and the uncertainty around influenza origins remain explicitly labelled.
- No music was added; no replacement narration was written.

## Project records

- `FULL_FILM_PRODUCTION_STATUS_2026-10-19.md` — current production/delivery status
- `FULL_FILM_FINAL_ASSET_CREDITS.md` — archive, map and audio credits / provenance
- `FULL_FILM_PRODUCTION_PLAN.md` — current editorial and release plan
- `vo_chunks/AUDIO_TIMELINE.tsv` — measured continuation timeline
- `vo_chunks/DURATION_CHECK.tsv` — decoded clip durations and file sizes
- `vo_chunks/WORD_ALIGNMENT_QC.tsv` — 22 refreshed ASR comparison rows; ASR timings are baselines, not forced alignment
