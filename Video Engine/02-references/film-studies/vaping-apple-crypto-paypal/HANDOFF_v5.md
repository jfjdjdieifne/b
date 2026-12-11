# HANDOFF — Documentary Motion Design Engine (MagnatesMedia-style study → Escobar demos)

> Read this whole file before you touch anything. It covers what the user wants, how they think, what has been done, what failed, and exactly what to do next.
> Last updated: 2026-10-16. Version 4: adds the **EXPLAINER VISUAL SYSTEM** (top-priority law), the map/FX engine, quality_gate, and the WWI v2 remake.

---

## ⛔ TOP LAW (read before anything else): `EXPLAINER_VISUAL_SYSTEM.md`
The user rejected a WWI explainer intro made by another agent (Drive folder "WWI — INTRO V1 — USER REVIEW REQUIRED", `1rnySWty4eTWSgm8QCVmxh2YGlFJ7ROlq`). Their words: very bland, flat background, wrong coloring, unclear and wrong explanation, not even a colored map, PowerPoint-like. **They want this fixed at the root for EVERY explainer video.**
- Root cause: "pure explainer" was read as "be cautious" (no arrows, no icons, translucent dull fills, one flat navy background, one 49s map shot, abstract one-word captions).
- Root fix:
  1. `EXPLAINER_VISUAL_SYSTEM.md` is the law: richness floor, meaning-coded palette with legend, real-terrain maps, the verb → visual action table, full-sentence headlines, shot variety, and camera grammar.
  2. Engine: `engine/mapkit.py` (terrain map, 2.5D tilt camera, lifted 3D countries, vector borders, arrows) and `engine/fxkit.py` (stages, cards, stamps, icons, 1914 flags, cam2d, shake, whip).
  3. Gate: `quality_gate.py` must PASS before anything is sent. It rejected v1 on 5 counts.
- Reference implementation: `engine/ww1_intro_v2.py` + `engine/ww1_v2_audio.py` (same narration as v1, 9 scenes, 51s).
- Assets: `engine/assets/geo/` holds `relief_eu.png` (Natural Earth SR_HR crop, public domain), `world_1914.geojson` (historical-basemaps, GPL-3.0), and the cached `world_tex_lcc.png`.
- If the sandbox resets: `pip install shapely scipy pillow numpy imageio-ffmpeg "av<14" faster-whisper`. The texture rebuilds itself automatically (~10s).

## ⚡ FIRST THING TO DO (new agent)
1. Read this file completely. Then read `DIRECTING_RULEBOOK.md` and skim `analysis/xkfctt5038w/BREAKDOWN_AR.md`, so you know the level of detail expected.
2. Check whether the PayPal analysis process is still alive: `ps aux | grep "[a]nalyze_pipeline"`, `tail analysis/pipeline_paypal.log`, `ls analysis/DwTK_VT54OY/filmstrip2fps | wc -l`.
   - If the sandbox was reset (no `/home/user/build/videos`), reinstall deps (§3) and restart: `ONLY=DwTK_VT54OY FPS_STUDY=2 python3 -u analyze_pipeline.py | tee -a analysis/pipeline_paypal.log` via `start_process`. It resumes: the transcript is already done.
3. Greet the user **in Levantine Arabic**, tell them in 2–3 lines where things stand, and continue. Don't re-ask questions already answered below.

---

## 🧠 THE MINDSET (why we work this way)

1. **Learn like an apprentice editor, not a summarizer.** The user wants an agent that *understands montage*: why a cut happens there, why that color, why smoke and not a fade. Every observation must end in a **generalized rule**: "when the script says X → show Y, move it like Z, transition with W".
2. **Rules, not templates.** We extract principles that transfer to ANY topic. Escobar is only the test subject. Future: the user pastes a script, and the agent outputs a full professional shot plan plus a render, alone.
3. **Prove it by doing.** After each reference, the Escobar demo must visibly use that reference's devices. If a viewer can't tell which reference inspired it, it failed. The user judges by eye.
4. **Honesty over appearance.** Never claim you watched what you didn't. If something is weak (e.g. v3 was built before the full study), say so yourself.
5. **Anti-PowerPoint.** Every beat must have motion, depth, a metaphor and a real transition. Static card + fade + paragraph text = rejected.
6. **Small user corrections are permanent laws.** When the user corrects something once (loud SFX, unreadable zoom, dots in the sea), it applies to every future output.
7. **Sequential and complete.** One reference at a time, 100% coverage, notes written after every batch. That way nothing is lost if the sandbox resets mid-way.
8. **Persist everything.** Notes go to files immediately. Deliverables go to Drive with links sent to the user. Big media stays out of the snapshot.

---

## 📜 CONVERSATION HISTORY (condensed, chronological)

1. **Original brief ("DOCUMENTARY MOTION DESIGN ENGINE"):**
   - The user's renderer output looks like PowerPoint.
   - Asked: extract reusable motion-design principles from 9 reference documentaries.
   - Deliverables:
     - accessed-list + exact time ranges
     - contact sheets / filmstrips
     - technique DB (`technique_db.json` + `.md`)
     - visual grammar
     - implementation plan
     - three 6–10s demo proposals
   - Quality bar: reject anything slideshow-like.
2. **Acquisition phase:**
   - YouTube links → user approved online downloaders and GitHub tools, and declined the cookies route.
   - savenow.to worked for 8/9; Dubai failed.
   - All 8 were uploaded to Drive "references".
   - The user then said: use the downloaded videos as references, not YouTube links.
3. **User changed the method:**
   - Don't batch all 9. Go one by one.
   - For each: watch the whole video's editing with your own eyes, understand the montage, then **replicate it on Pablo Escobar content as a 15–30s intro**. «بدي اختبرك ازا تعلمت مونتاج».
   - The user chose **no voiceover**.
   - Don't start the full Escobar documentary.
4. **Escobar v1:** an investigation-table / red-string look. Too PowerPoint-like, archived.
5. **Studied Vaping at 1fps** → wrote the first breakdown → **Escobar v2** rendered and uploaded with breakdown and contact sheet. Sent to the user.
6. **User feedback on v2:**
   - SFX too loud.
   - Headline zoom made the text unreadable.
   - Map dots were in the sea.
   - Also: «بدي فريم فريم»: study every 0.5s (2fps), thousands of frames is fine, aim for 100% understanding, not memorization. Generalize into rules so future videos are fast and the user only gives a script.
7. **Sandbox reset** → deps reinstalled, fonts re-downloaded, 7 Escobar images regenerated.
   - Fixed all 3 issues → **Escobar v3** rendered and uploaded.
   - Rewrote the pipeline to v3 (2fps).
   - Wrote `DIRECTING_RULEBOOK.md` v1.
8. **Full 2fps study of Vaping** (all 55 pages, 3295 frames) → full `BREAKDOWN_AR.md` → **Rulebook v1.1** (metaphor dictionary, 20 transitions, text/number rules, archive rules, long-form structure). Uploaded to Drive and sent to the user with the v3 link.
   - Proposed to the user: make a **v4** with the full rulebook, or go straight to PayPal. **No answer yet. Default if silent: continue with PayPal.**
9. **Another sandbox reset** (videos and process lost).
   - The user asked: what happened; clean the workspace if space is an issue (it wasn't: 37MB used, 21GB free); continue; write a detailed handoff.
   - Done:
     - deleted the local v3 mp4 (it's on Drive)
     - reinstalled deps
     - added an `ONLY=` filter to the pipeline
     - re-downloaded PayPal and restarted its analysis
     - wrote this handoff and uploaded it to Drive
     - patched the pipeline so the silence and loudness passes use `-vn` (much faster for future videos)
10. **User asked "شو صار" (what happened)** → status given. Then asked for this **complete handoff** summarizing everything.

---

## 📍 LATEST STATUS (exactly where we are)

- **2026-10-16 — WWI v2 delivered.** See the TOP LAW section. Drive: folder https://drive.google.com/drive/folders/1dktrcxf8M2utu4dxUqpYjgC-s4k0d1wg · video `1N0pFH70qYiBP1pgPL93jBe81POMlryD7` · compare jpg `1855eLyKDzgKOt5GSgBah5D9cujVB7dvz` · system md `1NccH8bgU07y9r6MlB0t5G1mt7nCJQdvS` · engine zip `1YPqZkMEAVmBM5YNi-wnKbxnfUGeQ1f5X` · gate `14vxN3imYNX4VitWMDY3Y45nYjfek5t7v` · rulebook v1.2 `1a-5DnQgkC4Sjn1y8SwG05MHor03XJZRF` (demos folder)
- **PayPal analysis: PAUSED.** A third sandbox reset killed it at the loudness step. The video file was lost; `transcript.json/txt` survived. Restart with `ONLY=DwTK_VT54OY FPS_STUDY=2 python3 -u analyze_pipeline.py` via `start_process`, and run only ONE heavy job at a time.
- Everything below this line is the older (2026-10-14) snapshot.


- **PayPal (DwTK_VT54OY) pipeline: RUNNING.** Live snapshot at **14:10 (sandbox UTC clock)**:
  - Process name "PayPal 2fps analysis" (process_id at that moment: `paypal-2fps-analysis-767246cb`; it won't survive a reset). Log: `analysis/pipeline_paypal.log`.

    | Step | Time | State |
    |---|---|---|
    | download (savenow 1080) | 13:50:33 → 13:51:27 | ✅ |
    | probe | 13:51:27 | ✅ 57.6 min |
    | transcript | (from before the reset) | ✅ 906 lines, `transcript.txt` |
    | cut detection | 13:51 → 13:55 | ✅ (in memory; written to metrics.json after loudness/blacks) |
    | silences | 13:55 → 14:00 | ✅ |
    | loudness (ebur128) | 14:00 → still running at 14:10 | ⏳ slow because this run still decodes video (the `-vn` patch only applies to future runs) |
    | black frames | — | waiting |
    | 2fps tile extraction (~6900 frames → `build/scratch/tiles`) | — | waiting |
    | filmstrip sheets → `analysis/DwTK_VT54OY/filmstrip2fps/pNN_of_MM.jpg` (~116 pages, 30s each) | — | waiting |
    | shot atlas, transition pairs, `done_v3` | — | waiting |

  - **Not one PayPal sheet has been viewed yet.** `analysis/DwTK_VT54OY/BREAKDOWN_AR.md` doesn't exist yet. Studying PayPal starts at page 1 when the sheets exist.
  - Estimate: sheets ready about 20–30 min after 14:10.
- **From the PayPal transcript (for planning the study):**
  - Cold open 0:00–1:11 ("Paypal is no ordinary company…", "Welcome to the insane true story of PayPal") → story starts 1:31 (Max Levchin, Chernobyl).
  - Self-promo at ~6:33.
  - Sponsor (InVideo) at ~27:43–27:52.
  - Sponsor (MooMoo) at ~46:33.
  - Find the exact chapter-card times in the sheets.
- **Nothing is pending in the Vaping work.** Rulebook v1.1 is final for reference #1.
- **Open question to the user:** v4 Vaping-style demo first, or PayPal first? Default: PayPal.

---

## 0. TL;DR

- The user is building their own **documentary video renderer** (React/Three.js/WebGL/SVG/FFmpeg). Their current output "looks like PowerPoint". They want it to look like top YouTube documentary channels (MagnatesMedia-style).
- Our job is to **learn professional montage from 9 reference documentaries** by actually watching every frame. From that, write **generalized directing rules**. The goal: later the user gives only a *script*, and the agent decides every scene, visual, transition, text and sound at a professional level.
- **Method (non-negotiable):** one reference at a time, end to end:
  1. Extract frames at **2 fps** (one every 0.5s) for the WHOLE video.
  2. **Look at every sheet yourself** and write a timestamped breakdown (what happens → general rule).
  3. Update the generalized `DIRECTING_RULEBOOK.md`.
  4. Build a **15–30s Escobar intro demo** that imitates that reference's montage. This is a test of whether you learned the montage. **No voiceover**, score + SFX only.
  5. Upload to Drive and report to the user in Arabic.
  6. Move to the next reference.
- **Status:** Reference #1 (Vaping) is fully studied at 2fps, and Rulebook v1.1 is written. Escobar demo v3 exists, but it was built *before* the full 2fps study. Reference #2 (PayPal) is downloading and being analyzed right now.

---

## 1. The user: language, style, how they judge work

- Speaks **Levantine Arabic** (Syrian). **Always reply in Levantine Arabic.** Technical terms in English are fine. Uses an iPhone. Messages are short and often typed fast with repeated phrases.
- Wants **real understanding, not memorization**. Key quotes:
  - «بدي فريم فريم» — frame by frame, miss nothing.
  - Study every 0.5s (2fps). Thousands of frames is fine.
  - «بدي اختبرك ازا تعلمت مونتاج» — the demo is a test of whether you learned montage.
  - Learnings must become **reusable rules**, so future videos are fast: «رح اعطيك سكربت بس وانت بتقرر كل شي».
- **Hates:** anything slideshow or PowerPoint-like, fabricated analysis, and an agent claiming it watched something it didn't.
- **Quality corrections already given (apply to EVERY demo):**
  1. **SFX must not be loud.** They sit under the music bed. v3 lowered SFX by about 7 dB vs v2.
  2. **On-screen text must stay fully readable.** No aggressive zoom into headlines. Push ≤10% on text longer than 4 words. v2 used 1.55→1.85 zoom, the user complained, and it's fixed in v3.
  3. **Map markers must stay on land, inside the country.** Use a land mask; v3 has `on_land()`.
- Approved acquisition via online downloader services and GitHub tools. **Declined** the browser-cookies route.
- Explicitly said: do **NOT** start the full Escobar documentary. Only the per-reference 15–30s intro demos.
- Process references **ONE AT A TIME** (analysis → demo), not as a batch.
- The user wants this handoff so a new agent understands everything and **does not repeat mistakes**.

---

## 2. The 9 references (user's playlist order) and where they are

Drive folder **"references"**: `1E0hB3aF-_oJ3l45NC_NmPmAZAwmPcf4V`

| # | YouTube id | Title | Drive file id | Size | Status |
|---|---|---|---|---|---|
| 1 | xkfctt5038w | The Disturbing TRUTH About Vaping (MagnatesMedia, 27:27) | 117J6M88EstNWF6NOcHRm1fmfLmu5C0vh | 154MB | ✅ Fully studied at 2fps, rulebook v1.1. Demo v3 done (pre-full-study) |
| 2 | DwTK_VT54OY | The Dark Truth About PayPal (57.6 min) | 1y_stCNW5l9cvN-gUzNmfZW9zzkyt7Emt | 722MB | ⏳ Re-downloaded via savenow (~1 min). Transcript + cuts + silences done. Loudness, then 2fps tiles running |
| 3 | rWgWd-4L9uY | The Incredibly Satisfying Collapse of Dubai | — | — | ❌ Never downloaded (savenow "unable to prepare"). Ask the user for the file, or try another downloader |
| 4 | ORdWE_ffirg | Crypto: The World's Greatest Scam. | 1FaZA9R1tidEdlzpGeL3Worn2BybKETki | 764MB | not started |
| 5 | jnQBhiipsQM | Apple Is Now Completely F*cked | 1CUqnN4cpDb-ZSEGNPFlPiKscNI264un3 | 338MB | not started |
| 6 | ujkD4SxPKOI | AI Just Crossed the Terrifying Line - Now What? | 1wEqa1NR2gGZR5RDMvENQ0tzJl-CVboeP | 371MB | not started |
| 7 | U_UoAZrOTNU | Why Everything is Going Wrong for Saudi Arabia | 1AQ9kIWAroNJF1HO3Zl4lYBvaCcvh1XRI | 439MB | not started |
| 8 | _uk_6vfqwTA | WW2 - OverSimplified (Part 1) | 10ZD7FJwSS9J5JSkbB2SQeDs_LwJ-FyCs | 84MB | not started (different style: cartoon) |
| 9 | fo2Rb9h788s | WW2 - OverSimplified (Part 2) | 1NPzS-IOkUlEFHrWd392WY7KLQtvSFylj | 101MB | not started |

Drive folder **"Escobar Demos — 01 Vaping style"**: `1eKXnqrO9dzA8liNAbnTFcYxQgQheOAG7` (it sits inside the references folder)

| File | Drive id |
|---|---|
| escobar_intro_v2.mp4 (old, user criticized it) | 1rEut2lV7K_17zbV7zzQc-pCKBwa-C2Vk |
| escobar_intro_v3.mp4 (current, fixes applied) | 1u-sPWhhq15UfJHH3zbBw8FumlMUbyDAA |
| breakdown md (old, 1fps) | 1npAUue7tKgJVNC3lHlymQ9qhqOAj8AvM |
| contact jpg | 1U8FnTyleDYQf0dW6hGx16KcLAamaP057 |
| DIRECTING_RULEBOOK_v1.1.md | 1O-52g6G9s2TC98slShXp5q0399rdt-ym |
| Vaping_BREAKDOWN_2fps_full.md | 1OhtmNJ1gB5XViY4W4Bl3Pkj7VXh2n7Ea |
| HANDOFF_v3.md (this file; upload a new version each update, trash the old one) | see Drive demos folder |

For each new reference, create a new demos folder, e.g. "Escobar Demos — 02 PayPal style".

---

## 3. Sandbox facts (they cause most failures)

- **2 GB RAM, no swap.** OOM kills are the #1 failure. **Only ONE heavy job at a time.** Never render while the analysis pipeline runs.
- `/tmp` is **tmpfs (RAM)**, about 992MB. **Never** write frames, tiles, big wavs or videos there. Use `/home/user/build/scratch`.
- Disk is 25GB, so disk is not a problem.
- **The sandbox resets periodically.** Then pip packages and `/home/user/build/` (videos) are gone, and background processes die. Only files under `/home/user` that aren't in excluded dirs survive. The workspace snapshot cap is ~128MB, so keep big media OUT of the snapshot (`build/` is excluded by name). Currently ~37MB.
- After a reset, reinstall:
  `pip install -q imageio-ffmpeg pillow numpy "av<14" faster-whisper scipy requests`
  ffmpeg comes from `imageio_ffmpeg.get_ffmpeg_exe()`. There is no system ffmpeg.
- There is **no git repo and no GitHub connector** in this workspace. Only Google Drive is connected. Drive is the backup for videos and deliverables.
- Fonts in `engine/assets/fonts/`: BebasNeue, IBMPlexMono ×2, Oswald-Variable, PlayfairDisplay-Variable. PIL can't open filenames containing `[wght]`, so rename variable fonts.

---

## 4. Workspace map

```
/home/user/
├── HANDOFF.md                  ← this file
├── DIRECTING_RULEBOOK.md       ← THE core deliverable. Generalized script→scene rules (Arabic). v1.1
├── analyze_pipeline.py         ← analysis pipeline v3 (download → transcript → cuts → 2fps filmstrips)
├── analysis/
│   ├── xkfctt5038w/            ← Vaping
│   │   ├── BREAKDOWN_AR.md     ← full timestamped breakdown, 0:00–27:27 at 2fps (Arabic tables: time | what happens | general rule)
│   │   ├── filmstrip2fps/p01..p55_of_55.jpg  ← 60 tiles per page = 30s per page, timecoded
│   │   ├── transcript.txt/json, metrics.json (cuts, silences, loudness, blacks)
│   │   ├── shots/, transitions/, hook_0_30s.jpg, older 1fps dense_/overview_ sheets
│   ├── DwTK_VT54OY/            ← PayPal: transcript.txt/json, status.json; filmstrips arriving
│   └── pipeline_paypal.log
├── engine/
│   ├── render_core.py          ← compositor: W,H,FPS=1920,1080,30; frames→/home/user/build/_frames_tmp (JPEG on disk) → libx264 crf21 maxrate 12M threads 2
│   ├── escobar_intro_v2.py     ← the demo script (produces escobar_intro_v3.mp4). `python3 escobar_intro_v2.py preview 1,5,9 out.jpg` = preview grid
│   ├── assets/escobar/         ← 7 AI-generated images (brick_red, cash_stack, figure_backlit, gunmen_red, map_colombia, medellin_aerial, plane_teal)
│   ├── assets/fonts/
│   ├── renders/score_v3.wav    ← the mp4 was deleted locally (it's on Drive)
│   └── _archive/escobar_intro_v1.py  ← v1, rejected ("PowerPoint")
├── gdrive_uploader.py          ← resumable-upload helper (session URI from the Drive connector initiate_resumable_upload)
├── savenow_batch.py, retry_dubai.sh  ← downloader helpers (savenow.to, see §6)
└── yt_*.py / yt_token.json     ← old YouTube-OAuth attempt. Not used. Do not print the token.
```

### Pipeline usage
```bash
# one reference at a time (ONLY filter added); downloads via savenow if the mp4 isn't in build/videos
ONLY=DwTK_VT54OY FPS_STUDY=2 python3 -u analyze_pipeline.py | tee -a analysis/pipeline_<name>.log
```
- Run it with `start_process`, not bash, because it takes a long time.
- It is resumable through `analysis/<vid>/status.json`: `transcript`, then metrics, then `done_v3`. If `transcript:true`, whisper is skipped.
- Local video path: `/home/user/build/videos/<vid> <title>.mp4`, size >5MB. If savenow fails, download the mp4 from Drive into that path, using the exact name prefix `<vid> `.
- Outputs `analysis/<vid>/filmstrip2fps/pNN_of_MM.jpg`: 2604×1000, 10 columns × 6 rows, 30s per page.
- Whisper settings that work: `base.en`, int8, threads=2, 60s chunks. `small.en` or threads=4 → OOM.

---

## 5. How to study a reference (the method the user demands)

1. Run the pipeline for that one video. Wait with `get_process_output(wait_for="log", wait_pattern="DONE v3")`.
2. View the sheets with `read_file`, **4 pages per batch** (2 minutes of video).
3. **After EVERY batch**, append a table to `analysis/<vid>/BREAKDOWN_AR.md`. Format (Arabic):
   `| الوقت | شو بيصير | القاعدة العامة |`
   Record exact half-second timestamps, every transition, every text animation, every color shift, and every metaphor. The third column is the **generalized rule** (meaning → visual), not a description.
4. Cover 100% of pages. Keep a checklist, because it's easy to skip a page (I almost skipped p34). Mark the coverage line at the end.
5. Never describe footage you didn't view. If something is unclear, extract single frames:
   `ffmpeg -ss T -i video -frames:v 1 -vf scale=1280:-1 build/scratch/x.jpg`
6. Use the transcript (`[mm:ss] text`) to link what is SAID to what is SHOWN. That is where the rules come from: "when the script says X → they show Y".
7. Merge the new rules into `DIRECTING_RULEBOOK.md`: bump the version, add the sections, cite `video@timestamp`. Note where a new reference **agrees or disagrees** with Vaping; a rule seen in 2+ references is stronger.

---

## 6. Acquisition: HOW we finally got the YouTube videos and moved them to Drive (step by step)

### 6.1 What did NOT work (don't waste time on these)
| Route | Result |
|---|---|
| Direct YouTube from the sandbox (yt-dlp style) | Not usable from this sandbox. That's why the proxy and OAuth routes below were attempted |
| Free rotating proxies + PO-token generator (bgutil on :4416). Scripts: `yt_orchestrator.py`, `yt_pipe.py`, `yt_download.sh` | Abandoned: unreliable, did not produce the final files |
| YouTube OAuth device flow (`yt_oauth_poll.sh` → `yt_token.json`) | Abandoned: not the route that produced the files. Never print or commit the token |
| Browser cookies export | **The user declined.** Don't propose it again |
| cobalt (public instances) | Dead |
| Drive connector `download_file` for big refs | Capped at 100MB inline. Can't pull 300–760MB refs back through it |

### 6.2 What WORKED: savenow.to API (got 8 of 9 videos, and re-downloaded PayPal in ~1 min after a reset)
The user approved online downloader services. Flow:
1. `GET https://p.savenow.to/api/pow/challenge` → `{salt, difficulty, expires_at, signature}`.
2. Solve proof-of-work: find `nonce` so that `sha256(f"{salt}:{nonce}")` hex starts with `difficulty` zeros.
3. `POST /api/pow/verify` with `{salt, difficulty, expires_at, signature, nonce}` → `{token}`. Send `Authorization: Bearer <token>` from then on. Refresh about every 10 min.
4. `GET /api/v2/download?format=1080&url=https://www.youtube.com/watch?v=<ID>&apikey=dfcb6d76f2f6a9894gjkege8a4ab232222` → `{success, progress_url, title}`.
5. Poll `progress_url` every 4s until it returns `url` (or `download_url`). If the text contains "Unable", that format failed: try 720, then 480.
6. Stream-download the mp4 to `/home/user/build/videos/<ID> - <title>.mp4` (1MB chunks, NOT /tmp). Validate: size >5MB, and ffmpeg can decode the first frames (no "moov atom not found").
- Working code: `analyze_pipeline.py: mint_token()` + `savenow_download()`. Batch version: `savenow_batch.py`. Retry loop: `retry_dubai.sh`. Use a desktop Chrome User-Agent.
- **Dubai (rWgWd-4L9uY)** always returns "Unable to prepare" on savenow (1080/720/480). Still unresolved. Options:
  - ask the user to upload the mp4 to Drive themselves
  - try another downloader service the user approves
  - retry later

### 6.3 Moving videos INTO Google Drive (files >100MB)
The connector's `upload_file` is fine for small files (md, jpg) using `file_path`. For big mp4s:
1. Call the Drive connector tool **`initiate_resumable_upload`** with name, parent folder id (`1E0hB3aF-_oJ3l45NC_NmPmAZAwmPcf4V` for refs, or the demos folder), mime `video/mp4` and total size. It returns a one-time **session URI**, valid 7 days.
2. Run `python3 /home/user/gdrive_uploader.py "<session_uri>" "/home/user/build/videos/<file>.mp4"`.
   - It PUTs 16MiB chunks with `X-Goog-Upload-Command: upload` (the last one `upload, finalize`), `X-Goog-Upload-Offset` and `X-Goog-Upload-Total-Size`.
   - It retries on network errors and resumes from the server's received offset (`X-Goog-Upload-Command: query`).
   - Prints `UPLOAD COMPLETE` with the file JSON.
3. Run long uploads with `start_process`, not bash, and do NOT run them during a render (RAM).
4. Verify with `list_files` in the folder (name + size), then record the file id in this handoff.

### 6.4 Pulling a reference back after a sandbox reset
- Easiest is to re-run savenow: `ONLY=<ID> python3 -u analyze_pipeline.py` downloads automatically if `build/videos/<ID> *.mp4` is missing.
- The Drive copies are the permanent backup, but are too big for the connector's inline download.

## 7. What we learned from Reference #1 (Vaping / MagnatesMedia)

The full detail is in `DIRECTING_RULEBOOK.md` (v1.1) and `analysis/xkfctt5038w/BREAKDOWN_AR.md`. Essentials:

- **The master rule:** any abstract idea in the script becomes a physical object or an event inside the image. Text alone is a last resort.
  Examples:
  - failure = fire from below
  - deal = handshake, or a hand passing cash plus a %
  - condemnation = a red ban sign drawn over the face
  - abstract number = an object equation (20 cigarettes = 1 pod pack)
  - spread = red dots multiplying inside a map's borders
  - "law doesn't apply to them" = the same graphic with inverted colors
- **Color code (constant across the whole video):**
  - teal/cyan = ambition, founders, tech
  - red = danger, addiction, the fall
  - green = money in
  - gold = corporate success or the channel brand
  - B&W = past or reflection
- **Measured rhythm:** 109 hard cuts in 27:27. Most "cuts" are in-shot animations and smoke wipes, not hard cuts.
  - Cold-open cuts (s): 0.9, 3.5, 5.0, 6.6, 14.4, 18.2, 19.6, 24.4, 25.2, 26.1, 26.8, 27.6, 28.2, 34.5. They accelerate.
  - No hard cuts from 34.5s to 246.9s; it is all continuous motion design.
- **Structure:**
  1. Cold open, 0–34s: real headlines → news anchors → threat → word-by-word quote → spreading map → real victims → glowing organ → hearing.
  2. Title: black → "Presents" formed from smoke → small gray title → 3s black **silence**.
  3. Story recap.
  4. Chapters: always identical. 2–2.5s black → "CHAPTER N: X" sliding in with motion blur over color-shifting smoke → 2–2.5s black.
  5. Sponsor and self-promo are isolated by black and use a completely different visual identity.
  6. Ending: red timeline recap → literal metaphor (puppet strings) → rhetorical question in big red text → full red flash → "THANK YOU FOR WATCHING".
- **Signature transitions:**
  - white smoke white-out (the main one)
  - foreground-element wipe
  - wipe with the hero object
  - flying-object wipe (cash, paper)
  - iris/circular portal
  - organic blob mask
  - paper tear
  - red vertical slit
  - zoom through an icon
  - frame-to-fullscreen (screen, board)
  - content → platform UI zoom-out
  - focus pull
  - tilt down
  - 0.5s black blink
- **Text:**
  - Max 4–6 words on screen.
  - Word-by-word subtitles for key lines; the key word isolates and grows at the end.
  - [brackets] in red for irony.
  - Counters sit on top of an object, colored by meaning.
  - The new value replaces the old one in place.
- **Archive:** real news, hearings and testimonials are shown RAW, full frame, with only a gentle push. Social posts appear inside their platform UI. A hand-drawn red circle marks evidence.

---

## 8. Escobar demo: current state

- `engine/escobar_intro_v2.py` → `escobar_intro_v3.mp4` (30s, no VO).
- Shot list:
  - 0–1.4s: white serif headline
  - 1.4–3s: dark headline
  - 3–4.6s: press flashes
  - 4.6–7.4s: macro + quote super
  - 7.4–10.2s: map + red dots on land + smoke white-out
  - 10.2–12.6s: teal plane tableau
  - 12.6–15.4s: chart + counter
  - 15.4–17.6s: red + [bracket] caption
  - 17.6–19.1s: two rapid cuts
  - 19.1–19.65s: black + silence
  - 19.6–22.6s: "presents" from smoke
  - 22.6–27.2s: title on red smoke
  - 27.2–28.2s: black + silence
  - 28.2–30s: gradient year stamp
- Audio: procedural score in `score()`. SFX are about 7 dB under the old levels. Target master ≈ -18.6 LUFS, peak -3 dBFS.
- **Weakness (be honest about it):** v3 was built from a partial 1fps study. The full 2fps study found many devices v3 doesn't use: object metaphors, iris portals, blob reveals, word-by-word key-line subtitles with key-word isolation, object equations, glowing-organ shots, color inversion. A **v4** applying Rulebook v1.1 was proposed to the user; they hadn't answered yet.
- Render rules:
  - Render only when the pipeline is NOT running.
  - Frames are written as JPEG to `build/_frames_tmp`.
  - Always use maxrate. Per-frame grain without maxrate makes huge files.
  - Preview grids before the full render.
  - Check text readability, marker placement and SFX levels before uploading.

---

## 8b. Reply style with the user (copy this tone)
- Levantine Arabic, short and direct. Bold for headings, bullets, ✅⏳❌ for status. End with ONE clear question or next step.
- Always include Drive links for anything delivered.
- Be honest about weaknesses and about what's still running. Give an ETA.
- Don't over-explain the technical internals unless asked. The user cares about: did you watch it, what did you learn, show me the demo.
- The breakdown files are in Arabic tables: `| الوقت | شو بيصير | القاعدة العامة |`. The rulebook is in Arabic.

## 9. Errors and dead ends (do NOT repeat)

| Mistake | Fix |
|---|---|
| Rendering while the pipeline runs → OOM | One heavy job at a time |
| Writing frames or tiles to /tmp (tmpfs) → RAM exhaustion, silently truncated tiles (the 1fps sheets stopped at 24:54) | Use `/home/user/build/scratch` |
| Piping raw frames into ffmpeg stdin → OOM | JPEG frames on disk |
| whisper small.en / threads=4 → OOM | base.en int8 threads=2, 60s chunks |
| PyAV ≥14 breaks faster-whisper | `pip install "av<14"` |
| Bulk `str.replace` patching mangled code | Patch with an assert that the old string exists, then verify syntax |
| `pkill -f analyze_pipeline.py` killed itself | `pkill -f "[a]nalyze_pipeline.py"` |
| Big media in the workspace → snapshot over the 128MB cap → assets lost | Big media in `build/`, backup on Drive |
| Headline zoom 1.55→1.85 made it unreadable (user complaint) | ≤10% push on text |
| Map dots sampled without a land mask fell in the sea (user complaint) | `on_land()` mask |
| SFX too loud (user complaint) | SFX under the bed, −7 dB |
| v1 looked like PowerPoint: static cards, fades, text-heavy | Every beat needs motion, a metaphor, depth layers, smoke or a real transition |
| Describing unwatched footage | Never. View the frames |
| Batching all 9 videos at once | User wants sequential, one reference at a time end to end |
| Not sending the user the deliverable link | Always include Drive links in the reply |
| silencedetect/ebur128 without `-vn` decoded the whole 1080p video (5+ min each) | Patched: `-vn` added |
| Skipping a sheet page by accident (p34 nearly missed) | Keep a page checklist; write a coverage line at the end |
| Long silent waits leave the user asking «شو صار» | Give short status updates with % and an ETA |

---

## 9b. Lessons from the WWI v2 build (2026-10-16)

### Bugs and environment issues
- **ImageDraw on an RGBA image OVERWRITES pixels; it does not blend.** A line drawn with alpha 0 left a visible dark line. Always draw on a separate layer and then `alpha_composite`. Helpers for this: `mapkit.ring`, `mapkit.line_blend`, `mapkit.blend`.
- `read_file` sometimes says "File not found" right after a file is written. Wait 2–3s and retry.
- `render()` in `ww1_intro_v2.py` can resume. To re-render a segment, delete those frame files and run it again.

### Measurements
- Map frames take about 2–3s each; the title/finale frames up to ~6s. Non-map frames are fast. A full 51s render takes ~45 min.

### Design checks
- **The gate caught my own work:** the first v2 had dark, smooth non-map stages (vivid 3%). The fix was textured, saturated stages (`fxkit.stage` with a relief duotone). Never loosen the thresholds to pass; fix the design.
- Run a point-in-polygon check for every city. The data was correct; a label sub-line placed over Serbia made it *look* wrong, so it was moved to the other side.
- A headline must stay readable for ≥1.5s. Start it on the first narrated word of the event, not on the last one.

## 10. NEXT STEPS (in order)
0. (2026-10-16) Wait for the user's feedback on WWI v2. Any new explainer must be built with `mapkit`/`fxkit` and must PASS `quality_gate.py`. Then resume PayPal (see LATEST STATUS).

1. **Watch the PayPal pipeline** (process name "PayPal 2fps analysis", log `analysis/pipeline_paypal.log`).
   - If savenow fails, there is a Drive copy (id above), but at 722MB it's too big for connector inline download. Retry savenow, or ask the user.
   - 57.6 min at 2fps ≈ 6900 tiles ≈ 116 pages.
2. **Study PayPal fully** with the §5 method. Write `analysis/DwTK_VT54OY/BREAKDOWN_AR.md` batch by batch. Note what differs from Vaping: same channel, so look for evolution or new devices.
3. **Update the rulebook** to v1.2 with PayPal-confirmed and new rules.
4. **Escobar demo #2 (PayPal style)**, 15–30s, no VO. Follow the user's 3 quality corrections. Upload to a new Drive folder "Escobar Demos — 02 PayPal style". If the user approved v4 (Vaping style with the full rulebook), do v4 first.
5. Reply in Arabic with links. Then continue to #3 (Dubai: still needs acquisition), then #4 Crypto, and onward.
6. The final brief deliverables are still owed (from the original brief, after all references):
   - `/home/user/technique_db.json` + `.md` (technique database)
   - visual grammar
   - implementation plan for the user's renderer (React/Three.js/WebGL/SVG/FFmpeg)
   - three 6–10s demo proposals
   - **Quality bar:** reject anything slideshow-like.

---
## 🆕 v5 update (2026-10-16): the analysis constitution + the PayPal breakdown
- **Mandatory reading order:** `HANDOFF.md` → `ANALYSIS_CONSTITUTION.md` (v1.1, local in the workspace) → `EXPLAINER_VISUAL_SYSTEM.md` → `DIRECTING_RULEBOOK.md`.
- New tools: `deep_probe.py` (measures camera/movers/renewal; **run it on our output too and compare**) and `scope.py` (burst/xray/hires). On Drive: deep_probe `1hdRsHnl1bYo1RacF2ucjeryPlDMHxZEN`, scope `1-6MauOeI_DfGGjuOnvo5NWMxpTZu2le2`.
- PayPal: eye review 116/116 is done (notes on Drive `1mxoC7e9K74xzFb-9oX2CEHLe9TxpsLzY`), plus the execution breakdown `1NNCaK9fKGU9acvuYbxgU3IV7Eu-UEwFi`, the comparison numbers `1JdBldp37Ly8E2gm_YEfIWjErdXXSiFjt`, and the anatomy sheet `1Py1duWEHU7BnXUGFTYj3TmIBZbNIFTzi`.
- **The key diagnosis:** our escobar_paypal_v3 = median shot 0.45s and movers 0.78, against the PayPal intro at 1.0s and 2.07. We were cutting fast instead of building inside the shot. Targets for the next demo: movers ≥2.0, 2+ movers ≥50%, rotation ≥40%, alive ≥90%.
- Next: sound mapping → fxkit v2 (finish/rack_in/bg_live/cutout+sandwich/diagram_build/country_object/evidence_card/camera_path) → the gap loop → the Escobar demo.
- Note: uploading the constitution to Drive was blocked by the connector provider's security filter (the file includes the acquisition recipe details). It is available locally only.
