# Nultrace WWI intro — V5.1 micro-cue and transition redesign

**Purpose:** preserve V5's approved visual language and unchanged English VO+SFX mix; repair the weak semantic links and detail polish reported in review. V5 is not approved. V5.1 remains intro-only; no later section may be edited before approval.

## Rule applied

Every meaningful small word receives an action, not merely a caption. Each transition has a named outgoing element, a transformation, and an incoming element. The outgoing movement continues into the next scene; no arbitrary reset wipe.

## Voice-beat map

| Time (video) | Spoken beat | Visible cue / state change | Handoff |
|---|---|---|---|
| 0.00–4.55 | “One shot in Sarajevo… and Europe starts to move.” | One dossier/photo and one Sarajevo pin. “In” locates the pin inside the street plan. On “and,” one route connects dossier to map; on “starts / move,” that route extends and the European nodes begin moving. | The Sarajevo route draws out into the first chain link. |
| 4.55–8.85 | “But one assassination cannot explain a world war.” | “But” divides the single event from the wider system. “One” stays one; “cannot” visibly snaps the chain and blocks the single-cause route. “Explain” reveals several pre-existing factors around the still-visible actors. | Chain fragments reshape into alliance lines over Europe. |
| 8.85–12.35 | “Alliances pull governments into a crisis.” | Solid treaties and dashed ententes remain distinct. “Pull” draws government markers along the lines; “into” shows them cross the crisis boundary; “crisis” closes the ring around the cluster. | The crisis ring opens into the decision-card row. |
| 12.35–16.45 | “Leaders gamble that the next step will be the last.” | Leaders place a wager token. “Next” selects the next card in the queue; “step” advances it one slot. On “last,” the `LAST STEP?` stamp lands within the WAR card's safe area and stays readable. | The stamp's impact ring expands into the fronts map. |
| 16.45–20.85 | “But once a war begins, who can control where it goes?” | “But” overturns the last-step assumption. “Once” is a gate; the war marker crosses it at “begins” and multiple fronts start. At “who / control,” a lever tries to steer the routes but disconnects; “where it goes” branches into separate directions. | A route continues beyond Europe as the camera/map pulls back to the world. |
| 20.85–25.45 | “Before it is over, more than 30 nations will declare war.” | A 1914–18 rail has a visible unfinished end. “Before” holds the playhead short of the end; “more than” visibly passes 30 and resolves as 30+; representative country markers land in waves. | Land markers rise and become ledger tally marks. |
| 25.45–32.60 | “One estimate puts military and civilian deaths at around 16 million. Sources and definitions vary.” | One estimate slip appears; military and civilian columns stay separate until joined. “Around” keeps the number approximate. On “sources / definitions vary,” non-numeric definition tabs separate; no fabricated source totals are shown. | The ledger rule folds into the treaty sheet's signature line. |
| 32.60–41.10 | “When the guns fall silent, who has really won? What did victory cost—and what did it set in motion?” | “When” stops the moving front lines. The scale stays unresolved at “really won?” The cost ledger opens on “cost.” On “set in motion,” the signature ink continues beyond the treaty page as a moving future path. | That same ink becomes the rewind track; the transition begins by reversing, not by cutting to an old image. |
| 41.10–49.07 | “To find out, we have to go back to what was already in place before the shot.” | A search lens follows the ink to its source. “Have to” locks a route. “Go back” reverses the same line, dates, cards, and map layers. “Already in place” reveals the alliance/decision system beneath the later event. “Before the shot” stops at the pre-event state and returns to the opening dossier/map composition. Fade to black; final two encoded frames pure black. | Bookend returns to the opening image; nothing after the intro is touched. |

## Transition grammar

1. Sarajevo route → chain link.
2. Chain → alliance lines on the Europe map.
3. Crisis ring → decision-card rail.
4. WAR stamp → expanding front arrows.
5. European route → world map as one continuous pullback.
6. World markers → ledger tally marks.
7. Ledger line → treaty signature line.
8. Treaty ink → reverse-running date/decision track → opening dossier.

## Build and QA status — 2026-10-18

- Implementation: `/home/user/engine/projects/ww1_hook_demo/render_hook_v5_1.py`; preview and contact sheet completed, followed by a full render and MP4 encode.
- Review file: `/home/user/NULTRACE_WWI_Intro_Teaser_V5_1.mp4` — 49.0667 s, 1920×1080, 30 fps, 1,472 frames; H.264/yuv420p video with AAC audio.
- MP4 SHA-256: `9765d7f939e5223d6586c45ee72bad03a45d4c0ff0d0e2635c1b8d9748179d85`.
- Source VO+SFX WAV was passed directly to the encoder without editing: 8,652,498 bytes, SHA-256 `f81a92f4c08b900adf0c84143eb927ba0c64eb5d6ad3492b74c14ff547e015f8`. No music added. The MP4 audio stream is AAC-encoded.
- Automated checks: Python compile and input/hash check pass; exactly 1,472 rendered JPEG frames, all 1920×1080 and readable; MP4 decodes to 1,472 frames at 30 fps with 49.07 s reported duration; final two encoded frames are black.
- Visual sampling: 40 timed preview frames, a 99-frame half-second contact sheet, and 24 transition-edge frames (−0.16 s / cut / +0.16 s across all eight handoffs) were inspected. Full-resolution spot checks included the `ONE ASSASSINATION` contrast cue, `LAST STEP?`, the world map labels, and the carried treaty sheet. The observed issues in the first preview (headline overflow, map crossfade and blank treaty prop) were corrected before the final render.
- `LAST STEP?` is fully readable inside the WAR card's safe area and does not cover the plan icon. The final rewind shows the reverse-moving date rail, the earlier alliance layer and the pre-shot Sarajevo state.
- This is still **not user-approved**. No independent human review is claimed; hold work on the rest of the film until the user reviews and approves this intro.
- No script, VO or SFX content was changed; no later-film material was edited.
