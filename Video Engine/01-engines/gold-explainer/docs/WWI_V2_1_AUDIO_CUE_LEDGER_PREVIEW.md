# Audio cue ledger — WWI V2.1 opening review excerpt

**Mix policy:** keep only the selected source VO segments; no music bed; do not synthesize replacement SFX. The project `source/` pack contains no separate SFX or music files, so this excerpt cannot preserve individual sound effects that are not present in the supplied VO assets.

| Picture time | Source | Source range | Cue/content | Verification status |
|---|---|---:|---|---|
| 0.00–0.50 | silence / picture lead | — | Atlas opens before VO. | Intentional lead-in |
| 0.50–5.64 | `source/voice_take_v1.mp3` | 0.00–5.14 | Original VO: “Serbia accepted almost every demand in Austria-Hungary’s ultimatum; it refused one.” | Source word timings in `voice_take_v1.words.json`; 0.50 s picture/audio offset retained |
| 5.64–11.56 | `source/voice_insert_voice04.mp3` | 0.00–5.92 | Selected voice-04 insert, as already approved in the source treatment; no new sentence authored. | Voice asset retained; no word-level timing sidecar in this project pack, so exact internal phrase-to-frame sync needs human listening review |
| 11.56 onward | not in excerpt | — | The preview ends at the end of the world-scale beat, before the casualty-count section. The full rebuild later resumes original VO at source 5.14 s after the complete insert. | Not part of this short render |

## Technical assembly

- Original segment placed at picture `+0.50s` and trimmed at source `5.14s`.
- Insert placed at picture `5.64s`; this preview uses only its first `5.92s` to end at approximately 11.56s.
- The two source sections do not overlap; no music is mixed in.
- Final output audio: AAC, 44.1 kHz, mono. No exact-voice-match claim is made for voice-04.
