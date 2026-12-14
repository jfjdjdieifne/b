# Reference Study — index, evidence, and reproducible method

## User-provided Drive folder

`manifest.json` records all 16 child MP4s in Drive folder **مراجع تعليمية** (folder ID `1b4wtrSarcin4XFfANLDtK63Yvxp_Q4jr`) with the exact Drive IDs, opaque original filenames, duration, raster size, and local `R01–R16` ID. Source videos remain in Drive; this repository stores analysis outputs, not copied source footage.

## Study coverage

- **16 clips**, total decoded duration ≈ **523.0 seconds**.
- **14,599 source frames decoded** at their native rates (15/24/23.976/29.97/30fps as recorded).
- **1,047 visual samples** at approximately 2fps / one sample every 0.5s, with timecodes; coverage ledger: `FRAME_COVERAGE.csv`.
- **51 contact-sheet pages** (24 half-second samples per page maximum) plus one full overview contact sheet per clip.
- **108 event strips** with 12 consecutive frames at approximately 15fps around cut/motion candidates; files are under each `Rxx/micro_review/` with event time/type CSV.
- Motion triage: `motion_8hz.csv` per clip; one row per approximately 0.125s. It records dense optical-flow magnitude, active-pixel fraction, and image difference. These numbers do not identify semantic movers or prove a camera pan; use the timecoded strips for the actual visual read.
- Automated half-second ledger audit: `COVERAGE_AUDIT.json` (**PASS**, 0 missing samples/pages).

### What “frame-by-frame” means here

The decoder processed the complete source frame stream. The visual content pass covers each half-second time slot, and the event strips sample much closer around the fastest detected motion/edit points. This is a defensible coverage method for learning the scene grammar; it is **not** a claim that every original 24/30fps frame was separately examined by human eyes. The 15fps event strips and full-speed playback remain the human-review artifacts for fast cues. Metrics may miss dissolves or classify animation as a “cut”; every candidate needs visual confirmation.

## Files

- `manifest.json` — authoritative source mapping.
- `STUDY_SUMMARY.json` — decoded frame/sample totals per clip.
- `FRAME_COVERAGE.csv` — every half-second sample and the exact page/cell where it appears.
- `COVERAGE_AUDIT.json` — expected/actual sample and contact-sheet checks.
- `OBSERVATIONS_AR.md` — human visual notes and reusable design lessons for all 16 clips; filename/ID is used instead of an unverified title.
- `TEXT_MATCH_CUT.md` — technical taxonomy and design/QC guide for the requested effect.
- `Rxx/overview_2fps.jpg` — all half-second samples from one clip in a single timecoded overview.
- `Rxx/filmstrip_2fps/pNNN.jpg` — page-based readable contact sheets.
- `Rxx/motion_8hz.csv` + `Rxx/metrics.json` — motion/candidate-cut data with limits.
- `Rxx/micro_review/events_*.jpg` + `events.csv` — close 15fps visual strips around selected events.
- `study_clips.py`, `micro_review.py`, `coverage_audit.py` — reproducible tools; raw clips must be fetched from Drive into `/home/user/build/reference_inputs/Rxx.mp4` before rerunning.
- `previous_full_analyses/` — previously completed full analyses for PayPal, Vaping, WW2 Parts 1–2, Crypto, and Apple. These are supplementary and should not be confused with the 16 folder clips.

## Re-run in a fresh environment

1. Use the Google Drive folder and `manifest.json` IDs to download each MP4 into `/home/user/build/reference_inputs/R01.mp4` … `R16.mp4` (do not rename the Drive originals; the local short names are only for tools).
2. Install dependencies from `../requirements.txt` / run `../setup.sh`.
3. Run `python3 engine/gold/reference_study/study_clips.py`.
4. Run `python3 engine/gold/reference_study/micro_review.py`.
5. Run `python3 engine/gold/reference_study/coverage_audit.py`; investigate and fix any missing page/sample before marking PASS.
6. Review all overview sheets, then event strips at full resolution. Update `OBSERVATIONS_AR.md` only with visible evidence; keep `INFERRED` separate from measured observations.
