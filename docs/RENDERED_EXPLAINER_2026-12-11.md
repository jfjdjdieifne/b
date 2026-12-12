# Increment 3 — a rendered 10-second explainer (2026-12-11)

Deliverable: **`out/how-the-internet-moves-a-message.mp4`** — 10.000 s, 1920×1080, 30 fps, H.264 + AAC,
978 KB, rendered on this machine with no browser, no GPU and no paid API.
Drive copy: `how-the-internet-moves-a-message.mp4` (id `1A9ppqkmiY_RTTUV4Zda2XNvD0Mk-No-z`).

## Why this file exists

The earlier increment-3 render (`how-the-internet-moves-a-message.mp4`, ~5.6 MB, referenced together with a
proposed `increment3-10s-explainer-v1` release) **no longer exists anywhere I can reach**. Checked and empty:

| Location | Result |
|---|---|
| agent workspace | reset — no `.mp4` on disk |
| repo `jfjdjdieifne/b`, every branch (tree scan) | only the `Video Engine/` demo files; no such name |
| repo `jfjdjdieifne/g`, every branch | only `escobar_ww2drive_demo_v2.mp4` |
| GitHub Releases (both repos) | none exist |
| GitHub Actions artifacts (both repos) | none exist |
| Google Drive (name search: internet / explainer / increment) | 15 explainer assets, none of them this file |

No release was created (that was left for explicit confirmation and still is). This document describes a **new
render**, not a recovery.

## How it was made

`video_engine/graphics/compositor.py` — a deterministic 2D compositor: Pillow draws each frame at 1.5× and
downsamples for antialiasing, numpy builds gradients/glow/vignette, frames are piped as raw RGB24 into ffmpeg.
No intermediate PNGs, no browser.

`tools/render_internet_explainer.py` — the film itself: a data-driven scene (4 hops, timings, copy) plus a
synthesised ambient bed (sine partials + filtered noise + one soft tick per hop, peak −18 dBFS).

```bash
python3 tools/render_internet_explainer.py out/how-the-internet-moves-a-message.mp4 \
        --poster out/how-the-internet-moves-a-message_poster.png
```

Reproducible: same command → same frames. Render time 65 s for 300 frames on 2 CPUs.

## Structure

| Time | Beat | Content |
|---|---|---|
| 0.0–2.25 | title | kicker, two-line title, rule that draws on |
| 2.35–7.0 | diagram | path draws, four nodes appear in hop order, packet travels with a warm glow, caption changes per segment, persistent header |
| 7.05–10.0 | statement | "100 ms", "One message. Four hops. A tenth of a second.", diagram dims to 22 % |

Every illustration carries an on-screen honesty label: *"Illustration — timings are illustrative, not a measurement"*.

## Verification actually performed

```
video_engine.qc.inspect_delivery(status=pass, findings=[""], duration="10.000")
streams: video h264 1920x1080 30/1 | audio present (banner fallback: ffprobe absent)
ffmpeg -v error -i out/…mp4 -f null -   → decode OK, zero errors
frames extracted from the encoded file at 1.4 s / 5.2 s / 9.2 s and visually inspected
```

The encoded frames were looked at, not just the source frames: title beat, diagram mid-travel, closing statement —
no text collisions, no clipped glyphs, no frozen or black frames within the sampled points.

## What this proves and what it does not

Proves: the engine can render a real, playable, correctly-timed 1080p30 explainer segment on CPU with free tooling,
and that `scene_render_2d` now legitimately reports **runnable** through the `frame_compositor` backend
(recorded as `mode: frame_compositor` with both backends listed in the capability evidence).

Does not prove: 3D, characters, camera choreography, narration, music, archive footage, or the ADAM brief.
The narrator is absent; the film is silent apart from the bed. `speech_generation` remains `unavailable`, so a
compiled explainer plan is still **BLOCKED** on voice — visible in `video-engine explain` output.

## Next

1. Bind a speech backend (local TTS) and drive beat timing from the narration, not from fixed constants.
2. Move the scene out of the script into the compiled `ExplanationPlan` (dossier → beats → this renderer),
   so any subject renders instead of one hardcoded film.
3. Signal-level QC (black/frozen/duplicate-frame detection) before anything is called final.
