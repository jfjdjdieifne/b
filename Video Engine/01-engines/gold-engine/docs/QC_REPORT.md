# Nultrace WWI intro — QC report

**Status:** PASS — ready for user review; remainder of film remains on hold pending approval.

## Deliverable
- File: `NULTRACE_WWI_Intro_Teaser_V1.mp4`
- Length: 31.13 s (quality-gate duration rounded to 31.0 s)
- Video: H.264 High, 1920×1080, progressive, 30 fps, yuv420p
- Audio: AAC-LC, stereo, 44.1 kHz, approximately 146 kb/s
- File size: 32,519,390 bytes (32.52 MB)
- Drive: https://drive.google.com/file/d/1SwYb2JNXoDKrQ11RFCodH7a3hyzbGicn/view?usp=drivesdk

## Visual quality gate
`python3 /home/user/quality_gate.py NULTRACE_WWI_Intro_Teaser_V1.mp4`

| Metric | Result |
|---|---:|
| Colorfulness mean | 69.2 |
| Saturation mean | 0.495 |
| Vivid-pixel ratio mean | 0.321 |
| Hue families | 5 |
| Flat-background ratio mean | 0.302 |
| Longest static interval | 2.5 s |
| Visual events per 10 s | 5.2 |
| Mean motion | 15.24 |
| Verdict | **PASS** |

The gate report is also saved beside the video as `NULTRACE_WWI_Intro_Teaser_V1.mp4.gate.json`.

## Decode and sound checks
- Full FFmpeg decode completed with exit code 0 and no decode errors.
- Measured mean audio level: −22.0 dB; maximum sample level: −4.1 dB.
- Mix contains the corrected v3 English narration and three restrained sound effects only; no music.
- Narration line about the estimate says “an estimated 16 million military and civilian deaths”; the statistic graphic labels deaths and notes that sources/definitions vary.

## Frame-by-frame review performed
- 63 visual samples reviewed from 0.0 through 31.0 seconds at 0.5-second intervals: `/home/user/build/ww1_hook_demo/hook_contact_0.5s.jpg`.
- All 75 rendered frames covering the opening fade and five transitions were reviewed at the full 30-fps render rate: `/home/user/build/ww1_hook_demo/transition_review_30fps.jpg`.
- Map land-mask validation passed for Sarajevo, London, Paris, New York, Cairo, Tokyo, and Cape Town.

## Scope guard
Only the teaser has been rendered. Wait for user approval before producing the rest of the documentary.
