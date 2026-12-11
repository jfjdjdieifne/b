# Nultrace WWI intro — V4 review cut QC

**Status:** internal technical + editorial review passed; this is a new review cut and is **not yet user-approved or final**. Only the intro has been edited/rendered. The rest of the film remains untouched.

**Deliverable:** `/home/user/NULTRACE_WWI_Intro_Teaser_V4.mp4` · 50,733,196 bytes · SHA-256 `98132814593a4a64d9beea2a006b96f26176caac93170d5f6f579741a14e19ac`.

## Preservation

- Script, English voice (`voice-01` source), word timing (+0.32 s), and the existing SFX-only mix were not edited or re-recorded.
- V4 uses a copied WAV mix, verified byte-for-byte against V3's current mix. SHA-256: `f81a92f4c08b900adf0c84143eb927ba0c64eb5d6ad3492b74c14ff547e015f8`.
- The MP4 contains one AAC-LC stereo track encoded from that WAV. Decoded AAC vs. source WAV correlation: `0.99991` per channel; the MP4 is a delivery encode, not a new mix.
- No music was added. V2 and V3 source/output files were not overwritten.

## Technical pass

- H.264 High, 1920×1080, progressive 16:9, 30 fps; 1,471 decoded video frames; container duration 49.05 s.
- AAC-LC, 44.1 kHz, stereo; one audio stream.
- FFmpeg full-file decode completed with exit code 0.
- Final fade verified: the final decoded frames are black; audio remains the existing mix.
- All 1,471 encoded frames decoded and scanned for dimensions, luma, black frames, and adjacent-frame changes. The only large single-frame changes are the two authored match cuts (street→map and map→clock macro); other bridges are gradual.
- 12 map anchors were checked against the project's 1914 land geometry; all passed.

## Editorial pass

- Reviewed the full chronological sequence at 0.5-second intervals, plus every 30-fps frame in the authored transition windows. Also inspected full-size representative frames across every major beat.
- Checked whether each action lands on its spoken word, whether map/route movement stays geographically anchored, whether the shot medium suits the line, and whether transitions are motivated by the shared street/route/paper/horizon/reflection rather than generic popups.
- The main visual path is Sarajevo street → 1914 Europe map → crisis table → alliance map → clock-to-route macro → widening war map → world map → memorial estimate → Versailles hall → reverse route back to Sarajevo.
- The four generated plates are marked **ILLUSTRATIVE RECONSTRUCTION**; they are not presented as archival images. Political-map shots use local 1914 geography. The estimate is qualified on screen as approximate, military + civilian, with a source/definition caveat.
- QC artifacts: `v4_mp4_contact_0.5s.jpg`, `v4_mp4_transition_frames_30fps.jpg`, `v4_mp4_decode_summary.json`, `v4_audio_qc.json` in the V4 build folder.

## Review gates still open

This pass does not equal the user's approval. Share V4 for their review and wait for that approval before touching the rest of the film.
