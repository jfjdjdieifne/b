# Nultrace WWI intro — V5 motion-design plan

**V4 is rejected visually.** Its still illustration plates and camera zooms are not a valid reference for V5. V5 is a fresh motion-design edit on the approved GOLD engine; preserve the English script, `voice-01`, word timings (+0.32 s), and the exact existing VO+SFX WAV mix (no added music). No other part of the film is to be edited before intro approval.

## Visual rule for this rebuild

- The picture is an explainer, not a documentary montage. No full-frame archival/still-photo backgrounds and no “animate a still by zooming” shots.
- Build scenes from animated, authored objects: paper dossiers, map pieces, pins, treaty threads, stamps, counters, chains, cards, and ink. Give each graphic an authored entrance, action, and exit that responds to the speech; do not rely on camera zoom alone.
- One archival Archduke photo is allowed only as a small ID card in the opening, paired with an animated Sarajevo locator; it is not a background. No archival/video clips used as filler.
- Use the approved GOLD patterns unchanged where they fit: `title_hit`, `map_shot`, `chain_break`, `choice_cards`, `CounterPanel`, and `calendar_flip`. Reuse `gold/patterns.py`; do not modify its tested units.
- Transitions use matched visual intent and continuous motion where the elements actually connect: dossier route → Sarajevo map pin; alliance map → decision cards; final-card beat → separate European fronts; world markers → ledger; treaty ink → rewind calendar. Do not imply a literal physical morph when the cut is a whip or flash. No generic popups or repeated zoom-only transitions.

## V5 sequence (absolute video time)

| Video time | Voice beat | Active animated explanation |
|---|---|---|
| 0.00–1.82 | “One shot in Sarajevo…” | A small 1914 portrait/photo dossier of Franz Ferdinand slides onto a dark-red relief stage beside an animated street-map inset. On “shot,” a single map pin lands and three restrained rings expand; a red route stroke connects the card to the city. Date/location are printed on the dossier. |
| 1.82–4.55 | “…and Europe starts to move.” | The street plan becomes the Sarajevo point on a tilted 1914 map. Borders color in, the camera follows a hand-drawn route, and city pins/curved arrows travel outward as the words “Europe / starts / move” land. |
| 4.55–8.85 | “But one assassination cannot explain a world war.” | A single cause is connected to five metal actor medallions by visible chain links. On “cannot,” the chain snaps; the pieces recoil and a structured “SYSTEM OF RIVALRIES” layout locks together. This is a cause diagram, not a domino animation. |
| 8.85–12.35 | “Alliances pull governments into a crisis.” | Full-color 1914 Europe map shot. Solid lines mark the German–Austro-Hungarian, Franco-Russian and Triple Alliance links; dashed lines mark the Anglo-French and Anglo-Russian ententes. Countries lift on spoken verbs, while the camera travels between capitals. Serbia is not shown as an Austrian ally. |
| 12.35–16.45 | “Leaders gamble that the next step will be the last.” | Three physical decision cards—`ULTIMATUM → MOBILISE → WAR`—land sequentially and settle into a row. On “last,” a `LAST STEP?` stamp hits the final card; a whip/flash then opens onto the multi-front map, showing escalation without claiming it was inevitable. |
| 16.45–20.85 | “But once a war begins, who can control where it goes?” | A continuous map shot: several separate arrows leave their origins at different speeds; cities lift, fronts spread, and a question rail draws itself along the moving map. No single path is presented as inevitable. |
| 20.85–25.45 | “Before it is over, more than 30 nations will declare war.” | Authored political world map with land-anchored markers; representative markers land in regional waves. An integrated mechanical register counts to `30+`; selected anchors are labelled as examples, not a complete list. |
| 25.45–32.60 | “One estimate puts military and civilian deaths at around 16 million. Sources and definitions vary.” | A sober moving ledger/tally object: two separate columns of marks merge under `MILITARY + CIVILIAN`; the mechanical number resolves to `≈16,000,000`. A marginal caveat is written in as ink, not a floating card. No cemetery photo. |
| 32.60–41.10 | “When the guns fall silent, who has really won? What did victory cost—and what did it set in motion?” | A treaty sheet unfolds, signature ink draws itself, and a restrained `VERSAILLES · 1919` date tab lands. A balance arm shifts on “cost”; the signature line becomes an outgoing timeline on “set in motion.” The questions stay unanswered. No hall/photo background. |
| 41.10–49.07 | “To find out, we have to go back to what was already in place before the shot.” | Reverse the ink line, lift the treaty stamp, rewind the decision slips and calendar, then travel back along the map to the Sarajevo pin and opening dossier. Hold the matching first composition and fade fully to black; the last two encoded frames are pure black. |

## QA gates

1. The existing VO+SFX WAV mix remains byte-identical; no changes to narration, wording, or SFX, and no music is added.
2. Reuse GOLD scene units unchanged; test `Geo` labels, country masks, marker-on-land, text safe bounds, duration, decode, and black end.
3. Review V5 as motion, not as stills: sequential 0.5 s samples across the full timeline, every 30-fps frame through each scene transition, plus full-size checks of the moving-object paths and key hand-offs. Reject any shot that reduces to a still plus camera zoom.
4. Upload V5 only after both the technical and editorial passes. V4 stays marked as a rejected draft. Do not continue the rest of the film before the user's approval.
