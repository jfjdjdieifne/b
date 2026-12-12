# THE ENGINE — explainer factory

A reusable motion-graphics engine for Vox-style explainer films. One spec file
(JSON) + one command = a finished 1080p video with sound.

Nothing in the render path is specific to a single film: the look lives in
`theme.py`, the parts bin in `kit.py`, the shot library in `scenes.py`, and the
content lives in `specs/*.json`.

```
studio/explain/
├── theme.py      colour, type, motion curves, board geometry
├── kit.py        text · cards · bars · rings · arrows · photos · wipes
├── scenes.py     title · flow · bars · counter · photo · outro
├── audio.py      synthesised score (bed + ticks + impacts, no samples)
├── render.py     spec -> frames -> mp4
└── specs/
    └── how_banks_work.json     the proof episode (20 s)
```

## Make a new film in three steps

1. Copy a spec and rewrite the scenes:
   ```
   cp studio/explain/specs/how_banks_work.json studio/explain/specs/my_episode.json
   ```
2. Check the look fast:
   ```
   LD_LIBRARY_PATH=/home/user/build/blender_libs \
   .venv/bin/python -m studio.explain.render \
       --spec studio/explain/specs/my_episode.json --out /home/user/build/mine --still 4.0
   ```
3. Render and encode:
   ```
   EXPL_NODENOISE=1 LD_LIBRARY_PATH=/home/user/build/blender_libs \
   .venv/bin/python -m studio.explain.render \
       --spec .../my_episode.json --out /home/user/build/mine \
       --res 1.0 --samples 8 --encode --audio \
       --mp4 outputs/explain/my_episode_1080p.mp4
   ```

## Spec format

```json
{
  "series": "THE ENGINE · EP 02",
  "palette": "ink",            // or "paper"
  "fps": 24, "width": 1920, "height": 1080,
  "sfx": [{"type": "impact", "t": 6.9, "gain": 0.3}],
  "scenes": [ ... ]
}
```

Every scene has `type`, `t0`, `t1` (seconds) and an optional `transition`
(`"wipe"` default, or `"cut"`). Content keys per type:

| type      | keys |
|-----------|------|
| `title`   | `kicker`, `headline` (`\n` allowed), `sub`, `size` |
| `flow`    | `nodes:[{label,value}]`, `edges:[{label}]`, `note:{text,sub,at}` |
| `bars`    | `items:[{label,value,value_label,color}]`, `gap:{label,x,at}`, `note` |
| `counter` | `steps:[{value,at,label}]`, `caption`, `blocks:[{label,at,color}]` |
| `photo`   | `image`, `headline`, `sub`, `tint`, `drift`, `at` |
| `outro`   | `headline`, `chips:[{a,b}]` |

`color` values are palette keys: `accent`, `accent2`, `accent3`, `accent4`,
`ink`, `dim`, `panel`, `panel2`.

### Photos

Drop any image into `studio/assets/img/` and name it in the spec. It is
full-bleed, slowly pushed (Ken Burns), and graded toward the background colour.
Real stills, generated stills, screenshots — the engine does not care.

## Adding a new scene type

1. Write `def my_scene(b, sc, pal, fps)` in `scenes.py` — it receives the board
   factory `b`, the scene dict, the palette and the frame rate.
2. Register it in `scenes.BUILDERS`.
3. Use it from any spec: `{"type": "my_scene", "t0": ..., "t1": ...}`.

The renderer hides every object outside its own scene window automatically, so
scenes never leak into each other.

## Look & feel rules

- Dark board (`ink`) with one amber accent and one cyan accent. Never three
  competing accents in one frame.
- Type: bold for numbers and headlines, regular for support lines. Micro-copy in
  tracked caps with `dim`.
- Every scene must move: cards scale in, arrows draw, bars grow, numbers count.
  Nothing is allowed to simply appear.
- Cuts are covered by a graphic wipe unless the two scenes share a subject.
- Sound: a low bed, a tick per beat, a low impact per scene change.

## Cost

1080p, 8 samples, no denoiser (flat emission scenes do not need one):
**~5 s per frame on 2 CPU cores** — a 20 s film is ~40 minutes of render.
A 720p draft is ~7 s/frame at 6 samples with denoise and is good enough for
approval.
