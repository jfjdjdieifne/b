# Nultrace — WWI Opening Hook Demo (v1)

## Current status
**Ready for user review; awaiting approval.** This is a standalone 31-second opening teaser, not the older 51-second WWI cut and not the full documentary. Do not produce the remaining film until the user approves this intro.

## Deliverables
- `NULTRACE_WWI_Intro_Teaser_V1.mp4` — final QC-passed render, 1920×1080, 30 fps, H.264/AAC, 31.13 s, 32.52 MB.
- Drive copy: [NULTRACE_WWI_Intro_Teaser_V1.mp4](https://drive.google.com/file/d/1SwYb2JNXoDKrQ11RFCodH7a3hyzbGicn/view?usp=drivesdk)
- `render_hook.py` — reproducible entry point built on GOLD’s timeline, FX kit, and Europe map patterns.
- `assets/voice_hook_v3_en.mp3` — corrected narration in the user-selected English voice.
- `ASSET_CREDITS.md` — photo, map, voice, SFX, and factual-basis notes.
- `QC_REPORT.md` — technical and visual QC results.

The older pre-redesign encode is retained as `NULTRACE_WWI_Intro_Teaser_V0_REJECTED.mp4`; do not publish or use it as the final.

## Narration
“How did one assassination in Sarajevo lead to more than 30 nations declaring war—and an estimated 16 million military and civilian deaths? Were countries dragged in by alliances? Were leaders misled by what they thought their rivals would do? Or did governments keep escalating, convinced they could still control the next move? And when it was over, who had actually won? What did victory cost—and what did it buy? To find out, we have to go back to what was already in place before the shot.”

The earlier awkward wording about “16 million people, soldiers and civilians, dead” was corrected to “an estimated 16 million military and civilian deaths.” On screen, the count is explicitly identified as **deaths**, not total casualties, with a note that sources and definitions vary.

## Sound
- No music, music bed, or musical sting.
- Narration with three short, restrained effects only: a mechanism click, a soft stamp/transient, and brief paper movement.
- The effects sit below the voice. The mix is created by `python3 render_hook.py mix`.

## Visual design and map logic
1. Archival Sarajevo departure photograph and date.
2. Global 1914 political-boundary map, “30+ nations” count, and connection arcs. The endpoint locations are checked against the land polygons before render.
3. Estimated-death typography over a textured world map.
4. GOLD’s existing 1914 Europe relief map for the alliance, miscalculation, and escalation questions.
5. A contemporary editorial parchment question card—not a historic document.
6. Return to the 1914 Europe map, ending at Sarajevo; the hook does not reveal the film’s answer.

The global plate uses `/home/user/engine/assets/geo/world_1914.geojson` with an equirectangular projection. Europe close-ups use GOLD’s existing Lambert-conic relief renderer and 1914 borders. No assets from reference videos were reused.

## Rebuild and QC
From this folder, in separate steps (the low-memory custom encoder is intentional):
```bash
python3 render_hook.py preview
python3 render_hook.py sheet
python3 render_hook.py mix
python3 render_hook.py render
python3 render_hook.py encode
python3 /home/user/quality_gate.py NULTRACE_WWI_Intro_Teaser_V1.mp4
```
The script verifies the map markers for Sarajevo, London, Paris, New York, Cairo, Tokyo, and Cape Town. Frames and intermediate audio are written under `/home/user/build/ww1_hook_demo/`.

## Review boundary
The final design was reviewed from a 0.5-second contact sheet (63 samples) and all 75 rendered frames across the opening fade and five scene transitions at 30 fps. The encoded MP4 then passed the visual quality gate and a complete FFmpeg decode. See `QC_REPORT.md` for the measured results.

## Next step
Present the MP4 and wait for the user’s approval or notes. Do not proceed with the remaining documentary sections yet.
