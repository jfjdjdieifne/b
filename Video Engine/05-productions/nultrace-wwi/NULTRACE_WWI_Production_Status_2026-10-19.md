# Nultrace — WWI full-film production status

**State: COMPLETE.** The continuous final MP4 has been rendered, assembled, fully decoded, checked, and uploaded to Google Drive.

## Final master

- File: `NULTRACE_WWI_Full_Film_V5.1_Final.mp4`
- Drive: https://drive.google.com/file/d/1ZZMiPBeHwl8xvPAIe92nEipFosWFDFAe/view?usp=drivesdk
- Duration: **28:18.00**
- Video: H.264 High, 1920×1080, 30 fps, **50,940 frames**
- Audio: AAC-LC, 44.1 kHz, stereo
- Size: **1,760,049,302 bytes**
- SHA-256: `b89d20551c832909a408014f0f615edd77d965072e7f875d221dc5c46f1b845f`
- Full audio/video decode: **passed**, no errors.
- Approved V5.1 intro is retained as the opening; all 13 continuation acts follow in order.

## Locked editorial decisions

- Script v2 wording and supplied VO clips are preserved; selected voice is `voice-03`.
- V4 remains rejected. The film follows the approved V5/Nultrace direction, with word-level cues and intentional handoffs.
- No music was added. No continuation SFX were added. The intro’s existing mix was kept as the source waveform; final AAC encoding is a delivery/container step, not an edit to the mix.
- The natural pause after “disease” is preserved as recorded. The separate 2-second lead-in, six-second Armistice silence, and final three-second silent end-card hold are present.
- `LAST STEP?` was reviewed in the encoded MP4: complete, readable, within safe margins, and not overlapping the separate Nultrace emblem.

## Audio and timeline

- All **22 narration clips** are present and marked READY in `vo_chunks/VOICE_FILE_MAP.tsv`.
- `AUDIO_TIMELINE.tsv` ends at **1648.9326 s** for the continuation. With the 49.07-second intro, expected runtime is about **1698 seconds**; the delivered frame-rounded program is 1698.00 seconds.
- The full PCM A/V source decode was used to check the inserted silence windows; each designated silence is all-zero PCM, including the six-second Armistice hold and the three-second end-card tail.
- `WORD_ALIGNMENT_QC.tsv` contains refreshed checks for 22 clips. ASR word times are approximate baselines, not forced alignments; review flags remain in the file for low-confidence words, but the spoken wording was not altered.

## Picture / rights

- All 13 acts have source modules, preview checks, and video-only encoded checkpoints. Final master full-decode passed.
- 1918–19 maps use a subdued global coast silhouette with borders omitted; 1914 political geometry is used only as dated 1914 context.
- The Sarajevo insert is explicitly captioned as a 1915 printed illustration, not a photograph of the assassination. The railcar, Abbeville memorial, and Versailles signing assets are captioned and credited in `FULL_FILM_FINAL_ASSET_CREDITS.md`.
- The film distinguishes the 05:00 Armistice signature from the 11:00 effective time, and the Western Front ceasefire from fighting elsewhere.

## Uploaded companion records

- `FULL_FILM_FINAL_QC.md`
- `FULL_FILM_FINAL_ASSET_CREDITS.md`
- `FULL_FILM_PRODUCTION_PLAN.md`
- `vo_chunks/AUDIO_TIMELINE.tsv`
- `vo_chunks/DURATION_CHECK.tsv`
- `vo_chunks/WORD_ALIGNMENT_QC.tsv`
