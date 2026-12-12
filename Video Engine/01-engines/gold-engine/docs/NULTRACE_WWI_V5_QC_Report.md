# Nultrace WWI intro — V5 QC & handoff report

**Status:** V5 review copy; final approval is pending. V4 remains rejected visually. No other part of the film has been edited, and work must not continue beyond this intro before the user's approval.

## Deliverable

- File: `NULTRACE_WWI_Intro_Teaser_V5.mp4`
- Picture: 1920×1080, 30 fps, H.264 / yuv420p; 1,472 frames (about 49.07 s)
- Audio: AAC, stereo, 192 kb/s. The unchanged source VO+SFX WAV is 44.1 kHz / 16-bit stereo and 49.05 s; AAC decode is 49.064 s due to normal codec frame padding.
- Size: 88,428,364 bytes (under the Drive upload limit)
- MP4 SHA-256: `29e0c4e4348c3fd910a683a40f1c7b13b675a1ff66b0f7931c01f61465a64dea`

## Preservation checks

- Approved narration word list: **107 words**; `verify_inputs()` passes against the existing script.
- Visual cue offset retained: **+0.32 s**.
- VO source SHA-256: `bccc03b693e6c60e252b10e6c65dc0d7fc32f9837156bca369e1976d8d057645`
- Existing VO+SFX WAV SHA-256: `f81a92f4c08b900adf0c84143eb927ba0c64eb5d6ad3492b74c14ff547e015f8` (8,652,498 bytes). The source WAV was not modified; no music was added.
- Decoded MP4 audio vs. source WAV: correlation **0.999983** over the 49.05 s overlap. Peak/RMS stayed below clipping. The MP4 uses standard AAC encoding, so the encoded track is not bit-identical to the PCM source.

## Technical QC performed

- Rendered and counted **1,472** frames at 1920×1080 / 30 fps.
- Decoded the full MP4 with FFmpeg: **no decode errors**.
- Extracted the final two encoded frames from the MP4: both are pure black.
- Confirmed the date return reaches **28 June 1914**, **Sunday**, and **−1,826 days**.
- Checked full-size encoded frames from the opening, chain sequence, alliance map, decision-card stamp, world map, treaty sheet, and calendar return.
- The render script now uses a bounded-memory local H.264/AAC encoder and retains the full audio stream; the shared GOLD engine modules were not modified.

## Editorial visual pass performed

- Reviewed **132** sequential timeline samples (0.5 s cadence plus extra samples around scene cuts).
- Reviewed **all 142 frames at 30 fps** spanning the ten scene transitions: dossier→map, map→chain, chain→alliance, alliance→cards, cards→front map, Europe→world, world→ledger, ledger→treaty, treaty→calendar, and calendar→opening return.
- Verified the moving graphic cues against the spoken beats in the representative full-size checks. The `LAST STEP?` stamp was repositioned after the first pass; its final encoded placement is below the card subtitle and is fully readable without obscuring the plan icon.
- This is the agent's visual/editorial pass, **not a separate human producer sign-off**. The user's review and approval are still required before any work begins on the rest of the film.

## Scope and continuity

- V5 is an authored motion-design explainer built on the approved GOLD patterns; it does not use still-photo backgrounds or zoom-only shots.
- The single archival Sarajevo image is used as a small Archduke ID card. No archival video or music is used.
- The final map labels markers as representative anchors, not a complete list. The casualty panel presents the 16-million figure as one approximate estimate and includes the source/definition caveat.
- V4 stays marked as a rejected draft; V2 and V3 were not overwritten.
