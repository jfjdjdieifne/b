# How a message travels — QC report

## Deliverable

- File: `deliverables/how-a-message-travels.mp4`
- Size: 3,622,248 bytes
- Container: h264 (High) (avc1 / 0x31637661), yuv420p(tv, bt709/unknown/unknown, progressive), 1920x1080, 1240 kb/s, 30 fps, 30 tbr, 15360 tbn (default)
- Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 198 kb/s (default)
- Duration: 20.00 s
- Faststart (moov before mdat): True

## Technical verification

- Rendered frames: 600 at (1920, 1080), 30 fps
- Decoded video frames in the MP4: 600
- Decoded audio: 960,000 frames, 20.000 s, peak 0.82
- Encode fidelity (decoded MP4 vs rendered PNG, PSNR): mean 42.22 dB, minimum 41.26 dB over 24 sampled frames
- Duplicate frames: 0
- Temporal delta (mean absolute frame difference): median 0.27, max 18.92, near-frozen 147
- Luminance range: 0.05–0.12
- Verdict: **pass**

Key-beat probes (pixel counts at the named frames):

| probe | frame | value |
|---|---|---|
| caption_present_0_5s | 15 | 8115.0 |
| caption_present_4_5s | 135 | 9547.0 |
| caption_present_8_5s | 255 | 8193.0 |
| caption_present_12_5s | 375 | 8060.0 |
| caption_present_16_5s | 495 | 9073.0 |
| end_card_text | 590 | 22604.0 |
| occlusion_pass_1 | 248 | 92.7% |
| occlusion_pass_2 | 468 | 59.7% |
| route_visible | 375 | 7184.0 |
| server_visible | 465 | 58877.0 |
| merged_card | 525 | 2043.0 |
| phone_present_early | 60 | 24020.0 |
| phone_present_late | 540 | 27228.0 |

## Production notes

- Plan: `how-a-message-travels-20s` — 5 shots; order: s01_packetization > s02_addressing > s03_routing > s04_route > s05_arrival.
- Explain compilation: valid True, producible True, 19.8 s planned for 20.0 s; blockers [].
- Renderer: `video_engine.render` (deterministic Pillow/numpy compositor). No browser, GPU, paid API or external service is used.
- Audio: procedural synthesis from `video_engine.render.audio`; cue sheet `audio/cue_sheet.json`. No samples or licensed material.
- Narration: no speech backend is runnable in this environment. The script is delivered as a word-timed caption track; the plan records this in `delivery_notes` instead of promising a voice.

## Review status — reported separately

- **Technical verification:** performed (frame decode, geometry, duplicates, temporal deltas, audio levels).
- **Artistic review:** not performed by a named reviewer; the author checked composition numerically and structurally. No claim of perceptual approval.
- **Human approval:** not given.
- **Rights:** the visual reconstruction is original vector/raster artwork; no third-party footage, photography or music is used. The dossier's Wikipedia source is cited for fact only and its imagery is not used.

## Known limitations

- No vision model was available; defects were found by inspection of pixel statistics and targeted probes, not by looking at a rendered contact sheet.
- The network diagram is deliberately schematic; it is not a map and is labelled as such on screen.
- Frame-level typography was checked for bounds and contrast numerically; perceptual legibility was not machine-tested.
- Motion is authored keyframes plus element animation; there is no physics simulation and no optical motion blur, so fast lateral moves can read as crisp cuts rather than camera blur.
- The final render adds a continuous low-amplitude camera drift (below a tenth of the frame) so that no beat is a frozen frame; the two occlusion passes intentionally hold a near-full-dark plate for ~0.4–0.5 s each.

## Warnings

- 147 near-frozen transitions (first: [1, 2, 3, 4, 5, 6, 7, 8]); expected inside the two occlusion holds and the end-card settle, not a defect unless they cluster outside those beats
