# REFERENCE ACCESS REPORT — what was actually accessed, and what was not
Date: 2026-10-14 · Environment: Arena sandbox (outbound network restricted)

## 0. The honest headline
**Frame-level access to the reference videos is NOT available from YouTube directly in this sandbox**
(tested: i.ytimg.com, googlevideo.com and all video CDNs fail to connect — curl exit 000 on all 9 IDs).
**BUT the Drive → sandbox → analysis pipeline is VALIDATED end-to-end (see §4): upload the videos
to the Drive folder and frame-level analysis runs automatically.**
What WAS accessed directly: official watch-page metadata, chapter lists, and the full narration
transcripts of all nine videos. Official key art retrieved and visually verified for exactly one video
(Kurzgesagt). Nothing in this report is fabricated; every claim is labeled with its evidence.

## 1. Successfully accessed reference videos (deliverable 1)
| # | Video (ID) | Channel | Length | Metadata | Transcript | Chapters | Official key art |
|---|---|---|---|---|---|---|---|
| 1 | The Disturbing TRUTH About Vaping (xkfctt5038w) | MagnatesMedia | 27:27 | ✅ | ✅ full | ✅ 8 ch. | ❌ URL only |
| 2 | The Dark Truth About PayPal (DwTK_VT54OY) | MagnatesMedia | 57:34 | ✅ | ✅ full | ✅ 13 ch. | ❌ URL only |
| 3 | The Incredibly Satisfying Collapse of Dubai (rWgWd-4L9uY) | Moon | 3:01:42 | ✅ | ✅ full | ❌ none | ❌ URL only |
| 4 | Crypto: The World's Greatest Scam. (ORdWE_ffirg) | James Jani | 54:18 | ✅ | ✅ full | ❌ none | ❌ URL only |
| 5 | Apple Is Now Completely F*cked (jnQBhiipsQM) | Moon | 17:29 | ✅ | ✅ full | ❌ none | ❌ URL only |
| 6 | AI Just Crossed the Terrifying Line (ujkD4SxPKOI) | Kurzgesagt | 21:44 | ✅ | ✅ full | ❌ none | ✅ retrieved & verified |
| 7 | Why Everything is Going Wrong for Saudi Arabia (U_UoAZrOTNU) | RealLifeLore | 25:20 | ✅ | ✅ full | ❌ none | ❌ URL only |
| 8 | WW2 — OverSimplified Part 1 (_uk_6vfqwTA) | OverSimplified | 13:45 | ✅ | ✅ full | ❌ none | ❌ URL only |
| 9 | WW2 — OverSimplified Part 2 (fo2Rb9h788s) | OverSimplified | 15:34 | ✅ | ✅ full | ❌ none | ❌ URL only |

Also documented from the same pages: each channel's declared production pipeline
(OverSimplified: "Adobe After Effects and Photoshop" — video description; Kurzgesagt: Illustrator +
After Effects flat design — channel's own statements; RealLifeLore: "GEOlayers 3, MapTiler/OpenStreetMap,
Getty Images, AP Archive" — video description; MagnatesMedia: After Effects-based workflow;
James Jani: Epidemic Sound/Artlist/MotionArray + sells his editing templates). Primary self-declarations, not guesses.

## 2. Exact time ranges analyzed (deliverable 2)
- Narration layer: 100% of all nine transcripts (multi-chunk fetches): pacing, segment construction,
  chapter architecture, narrator/quote/archive interleaving.
- Visual layer: stills only, no motion yet. Retrieval attempts returned blocked connections or
  unverifiable rehosted images (rejected). One verified still: engine/reference_lab/stills/.
  Frame-level analysis activates the moment reference files arrive on Drive (§4).

## 3. Representative frames (deliverable 3)
- Verified: stills/kurzgesagt_ai_line_official_thumb.jpg — official thumbnail of video #6
  (flat-vector identity, oversized display type, radial burst composition).
- Official thumbnail URLs for manual opening: i.ytimg.com/vi/<ID>/maxresdefault.jpg (9 IDs above).

## 4. VALIDATED PATH (tested end-to-end): Drive → sandbox → analysis
- reference_ingest_selftest.mp4 (uploaded to the delivery folder, downloaded back, md5-identical)
  → both planted cuts detected exactly at 2.0s and 4.0s.
- escobar_full_v1.mp4 (22 MB, from Drive) → downloaded and fully ingested in 27s:
  34 thumbnails, contact sheets, shot-length CSV.
- Outputs land in engine/reference_lab/<video>/ and are committed to the repo.
- Limits (measured + documented): transfers verified at 22 MB; platform indicates ~100 MB per upload.
  Upload each reference in ≤100 MB pieces (720p is plenty for composition analysis) or trim to key
  30–120s sequences. Everything downstream is automatic.

## 5. Self-diagnosis datapoint (measured today)
Our own rejected film (escobar_full_v1.mp4, 336s) measured a median shot length of 25.7s (5 cuts total).
The reference channels' grammar operates in roughly 2–6s idea-beats. That number is the quantitative
definition of the "slideshow" rejection — and the baseline the rebuilt engine must beat by an order of magnitude.