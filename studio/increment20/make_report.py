#!/usr/bin/env python3
"""Render the human-readable QC report from the numeric artefacts."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/b")
sys.path.insert(0, str(Path(__file__).parent))


def load(name: str) -> dict:
    return json.loads((Path(__file__).parent / name).read_text(encoding="utf-8"))


def explain() -> dict:
    path = Path(__file__).parent / "explain_output.txt"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    qc = load("qc_report.json")
    mp4 = load("deliverables/qc_mp4.json")
    plan = load("plan.json")
    lines = [
        "# How a message travels — QC report",
        "",
        "## Deliverable",
        "",
        f"- File: `deliverables/how-a-message-travels.mp4`",
        f"- Size: {mp4['size_bytes']:,} bytes",
        f"- Container: {mp4['container']['video_stream']}",
        f"- Audio: {mp4['container']['audio_stream']}",
        f"- Duration: {mp4['container']['duration_s']:.2f} s",
        f"- Faststart (moov before mdat): {mp4['faststart']}",
        "",
        "## Technical verification",
        "",
        f"- Rendered frames: {qc['frames']} at {qc['geometry'][0]}, {qc['fps']} fps",
        f"- Decoded video frames in the MP4: {mp4['decoded_video_frames']}",
        f"- Decoded audio: {mp4['decoded_audio']['frames']:,} frames, "
        f"{mp4['decoded_audio']['duration_s']:.3f} s, peak {mp4['decoded_audio']['peak']:.2f}",
        f"- Encode fidelity (decoded MP4 vs rendered PNG, PSNR): "
        f"mean {mp4.get('encode_vs_source', {}).get('mean_psnr_db', float('nan')):.2f} dB, "
        f"minimum {mp4.get('encode_vs_source', {}).get('min_psnr_db', float('nan')):.2f} dB over "
        f"{mp4.get('encode_vs_source', {}).get('compared', 0)} sampled frames",
        f"- Duplicate frames: {qc['duplicates']}",
        f"- Temporal delta (mean absolute frame difference): median {qc['temporal_delta']['median']:.2f}, "
        f"max {qc['temporal_delta']['max']:.2f}, near-frozen {qc['temporal_delta']['near_frozen_count']}",
        f"- Luminance range: {qc['luminance']['min']:.2f}–{qc['luminance']['max']:.2f}",
        f"- Verdict: **{qc['verdict']}**",
        "",
        "Key-beat probes (pixel counts at the named frames):",
        "",
        "| probe | frame | value |",
        "|---|---|---|",
    ]
    for name, (frame, minimum) in qc["probes"].items():
        key = ("caption_ink" if "caption" in name else
               "panel_fraction" if "occlusion" in name else
               "amber_px" if name == "route_visible" else
               "cyan_px" if name.startswith("phone") else "teal_px")
        value = qc.get("probe_values", {}).get(name, "n/a")
        if name.startswith("occlusion") and isinstance(value, (int, float)):
            value = f"{value}%"
        lines.append(f"| {name} | {frame} | {value} |")
    lines += [
        "",
        "## Production notes",
        "",
        f"- Plan: `{plan['job_id']}` — {len(plan['shots'])} shots; "
        f"order: {' > '.join(shot['id'] for shot in plan['shots'])}.",
        f"- Explain compilation: valid {explain().get('valid')}, "
        f"producible {explain().get('producible')}, "
        f"{explain().get('total_seconds')} s planned for {explain().get('target_seconds')} s; "
        f"blockers {explain().get('blockers')}.",
        "- Renderer: `video_engine.render` (deterministic Pillow/numpy compositor). "
        "No browser, GPU, paid API or external service is used.",
        "- Audio: procedural synthesis from `video_engine.render.audio`; cue sheet "
        "`audio/cue_sheet.json`. No samples or licensed material.",
        "- Narration: no speech backend is runnable in this environment. The script is "
        "delivered as a word-timed caption track; the plan records this in "
        "`delivery_notes` instead of promising a voice.",
        "",
        "## Review status — reported separately",
        "",
        "- **Technical verification:** performed (frame decode, geometry, duplicates, "
        "temporal deltas, audio levels).",
        "- **Artistic review:** not performed by a named reviewer; the author checked "
        "composition numerically and structurally. No claim of perceptual approval.",
        "- **Human approval:** not given.",
        "- **Rights:** the visual reconstruction is original vector/raster artwork; "
        "no third-party footage, photography or music is used. The dossier's "
        "Wikipedia source is cited for fact only and its imagery is not used.",
        "",
        "## Known limitations",
        "",
        "- No vision model was available; defects were found by inspection of pixel "
        "statistics and targeted probes, not by looking at a rendered contact sheet.",
        "- The network diagram is deliberately schematic; it is not a map and is "
        "labelled as such on screen.",
        "- Frame-level typography was checked for bounds and contrast numerically; "
        "perceptual legibility was not machine-tested.",
        "- Motion is authored keyframes plus element animation; there is no physics "
        "simulation and no optical motion blur, so fast lateral moves can read as "
        "crisp cuts rather than camera blur.",
        "- The final render adds a continuous low-amplitude camera drift (below a "
        "tenth of the frame) so that no beat is a frozen frame; the two occlusion "
        "passes intentionally hold a near-full-dark plate for ~0.4–0.5 s each.",
    ]
    if qc.get("warnings"):
        lines += ["", "## Warnings", ""] + [f"- {warning}" for warning in qc["warnings"]]
    if qc.get("failures"):
        lines += ["", "## Failures", ""] + [f"- {failure}" for failure in qc["failures"]]
    Path(__file__).parent.joinpath("deliverables/QC_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote deliverables/QC_REPORT.md")


if __name__ == "__main__":
    main()
