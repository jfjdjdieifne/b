# MANIFEST — فهرس كامل: شو انرفع وشو ضل على درايف

Snapshot date: **2026-12-11** · Source: the user's Google Drive (read-only copy, nothing was moved or edited there).

| | |
|---|---|
| ملفات مرفوعة | **410** |
| الحجم على GitHub | **101 MB** |
| ملفات على درايف بخصوص الفيديو | **~1.5 GB** (بين مجلدات المحركات والمراجع والإنتاج) |
| ملفات ما انرفعت | ~1.4 GB — فيديوهات + zips مصادر (السبب تحت) |

---

## 1) المرفوع — حسب القسم

### `01-engines/gold-explainer/` — GOLD Engine الكامل (211 ملف، 54 MB)
مفكوك من `GOLD_Explainer_Engine_2026-10-23.zip` (41.2 MB على درايف) حتى تقدر تقرأه وتعدّله من GitHub مباشرة:

- `gold/README.md` — نقطة دخول الأيجنت + ترتيب القراءة الإلزامي
- `gold/standards/` — `EXPLAINER_VISUAL_SYSTEM.md`, `DIRECTING_RULEBOOK.md`, `MOTION_LAB.md`, `COCKTAIL_METHOD.md`, `technique_db_legacy.json`
- `gold/timeline.py`, `audio.py`, `patterns.py`, `text_match_cut.py`, `validate_beat_ledger.py`, `scene_beat.schema.json`, `example_beat_ledger.json`
- `gold/tests/` — `test_beat_ledger.py`, `test_text_match_cut.py`
- `gold/reference_study/` — دراسة 16 مرجع (R01–R16): `metrics.json`, `motion_8hz.csv`, `filmstrip_2fps/`, `micro_review/events.csv`, `STUDY_SUMMARY.json`, `COVERAGE_AUDIT.json`, `FRAME_COVERAGE.csv`, `OBSERVATIONS_AR.md`, `TEXT_MATCH_CUT.md`, `manifest.json` (فيه `drive_id` لكل مرجع)
- `gold/projects/ww1_v2_1_full_rebuild/` — مشروع WWI V2.1 كامل مع أصول الخرائط
- `docs/` — وثائق مجلد درايف نفسه (FORENSIC_ANALYSIS_STANDARD, R13_FORENSIC_ANALYSIS, VERIFICATION_REPORT, WWI_V2_1_SHOT_TREATMENT, ...)
- `WWI_V2_1_intro_review_11s56.mp4` — ديمو 11 ثانية (9.7 MB)

### `01-engines/gold-engine/` — NULTRACE WWI pipeline (32 ملف، 9.2 MB)
- `code/render_hook.py` → `render_hook_v2.py` → `render_hook_v5_1.py` (53 KB آخر نسخة)
- `docs/` — DIRECTING_RULEBOOK, EXPLAINER_VISUAL_SYSTEM, GOLD_PATTERNS, SENTENCE_TO_VISUAL, SEMANTIC_MICRO_CUE_STANDARD, NULTRACE_SEMANTIC_EDITING_PROTOCOL, NULTRACE_VOICE_STYLE_GUIDE, خطط اللقطات V4/V5/V5.1، تقارير QC، سكربت WWI الكامل v1 و v2-STYLE-PASS
- `archives/gold_engine_pack_v1.2_WWI_Nultrace_style_pass.zip` (9.1 MB) — الحزمة الأصلية كما نزلت من درايف

### `01-engines/autovideo-v6/` — AutoVideo Studio V6 (21 ملف، 5.7 MB)
- `README_V6_STUDIO.md` — شرح الستايلات الستة والفرق عن محرك اللوح القديم
- `archives/autovideo_studio_v6.zip` (57 KB) — حزمة الكود الأصلية
- `docs/` — `09_GENERAL_ENGINE_AND_RULES`, `10_CHANNEL_SYSTEM_v5/v6/v7`, `11_MOTION_VOCABULARY(_v2)`, `12_PRO_MOTION_ENCYCLOPEDIA`, `TECHNIQUES.md`, `GRAMMAR_PLAN_DEMOS`, `HANDOFF_WORKFLOW_AND_STYLE`, `REFERENCE_ACCESS_REPORT`, `REFERENCE_CLIP_MANIFEST`, `threejs_test_REPORT`, `scene001_v2_SYNC_PLAN`, `engine_v1_scene001_SLATE_REPORT`, `VERDICT_escobar_intro_v2`, `README_demo1_v0.2/0.3/0.4`
- `data/techniques.json` — بنك التقنيات الأولي
- `demos/` — 8 ديموات: investigation board, infographic comparison, stickman explainer, vox explainer, vox big metric, board_motion_proto_v3

### `01-engines/ai-director-kit/` — AI Director Kit (11 ملف، 248 KB)
`code/director.py` (المخرج الآلي، 41.7 KB) · `data/ENGINES.json`, `sound_bank.json`, `technique_db.json (61 كرت)`, `plan.json`, `engine_tasks.json`, `escobar_intro_demo.json` · `docs/AGENT_BRIEF`, `CONTINUITY_MODEL`, `MONTAGE_THEORY`, `PLAN إسكوبار (11 نبضة)`

### `01-engines/stickman-engine/` — Hand-drawn Stickman Engine (18 ملف، 15 MB)
`code/Hand-drawn Stickman Engine — core.py` · `code/Phone Ad Mystery Intro — stickman scene renderer.py` · `docs/` سكربت + self-review + narration + render report + delivery note + Studio Creative Baseline · `demos/` 3 فيديوهات + voiceover

### `01-engines/video-studio/` — VIDEO STUDIO onboarding (4 ملفات، 60 KB)
`docs/00_start-here.md` (نص Google Doc كما هو) · `docs/PROMPT_handoff-to-new-agent.md` (برومبت التسليم الكامل) · `data/STUDIO_MEDIA_INDEX.json` · `data/PUBLICATION_RECEIPT.json` (hashes + main integration)

### `02-references/` — المراجع (85 ملف، 8.9 MB)
- `youtube-sources.md` — المصادر الأصلية من يوتيوب (IDs + URLs + الأحجام + drive_ids)
- `film-studies/reference-studies/` — تفكيك WW2 P1/P2 (58 KB + 45 KB)، BREAKDOWN_AR (228 صف)، MOTION_LAB (نسختين)، TRANSITION_ATLAS، DIRECTING_RULEBOOK v1.2 و v1.3، 00_PROJECT_UNDERSTANDING، 00_HOW_IT_WORKS، COCKTAIL_METHOD، كل ملفات HANDOFF (13 ملف) وتقارير Escobar/Titan/Black Hole
- `film-studies/vaping-apple-crypto-paypal/` — تفكيك Vaping 2fps (53 KB + 66 KB تغطية 100%)، PayPal v1/v2 + notes_eye (139 KB)، Apple notes_eye (64 KB)، Crypto notes_eye (130 KB) + C1–C223، 3D_PRINCIPLES، SENTENCE_TO_VISUAL، DIRECTING_RULEBOOK v1.2→v1.5 + mapping sheets
- `reference-lab/code/` — `reference_motion.py` (44 KB)، `study_audit.py` (27 KB)، `part_study.py`، `cocktail.py`، `deep_probe.py`، `scope.py`، `sound_probe.py`، `micro_events.py` + `_v2`، `crypto_cards.py`
- `reference-lab/data/` — `dossier_WW2P1.json` (545 KB)، `dossier_WW2P2.json` (602 KB)، بنوك التقنيات: **29 / 94 / 125 / 152 / 180 كرت**، `PRODUCTION_POLICY.json`
- `reference-lab/apple_learning_pack.zip` (47 KB)
- `source-bundles/youtube_documentary_source_bundle.zip` (4.9 MB)

### `05-productions/` — مشاريع كأمثلة حيّة (19 ملف، 9.2 MB)
- `nultrace-wwi/` — Audio timeline, duration check, word alignment, final QC, asset credits, production plan/status + Source QC bundle
- `shes-gone-man-up/` — Script v2, clean narration, report, delivery note
- `five-skills/` — Script draft, self-review, delivery notes, stock-footage sources + ديمو "Bold Engine-Only Direction 15s" و "Footage + Motion Engine Method Demo"

---

## 2) اللي ضل على درايف — بالاسم والحجم والـ Drive ID

> السبب مو تقني بحت: **GitHub بيرفض أي ملف > 100 MB**، والريبو بتصير غير قابلة للاستخدام مع جيجا بايتات من MP4.
> كمان فيديوهات يوتيوب الأصلية **مش من حقّنا نعيد نشرها** — بتنزل للدراسة عندك، مش للرفع العلني.
> كلها لسا موجودة بمكانها على درايف، وبتنزل بأمر واحد من `tools/fetch_from_drive.sh`.

### أ) فيديوهات يوتيوب الأصلية — مجلد `YouTube Downloads` (`1E0hB3aF-_oJ3l45NC_NmPmAZAwmPcf4V`)
| الملف | الحجم | Drive ID |
|---|---|---|
| `_uk_6vfqwTA - WW2 - OverSimplified (Part 1).mp4` | 83.8 MB | `10ZD7FJwSS9J5JSkbB2SQeDs_LwJ-FyCs` |
| `fo2Rb9h788s - WW2 - OverSimplified (Part 2).mp4` | 101.4 MB ⚠️ | `1NPzS-IOkUlEFHrWd392WY7KLQtvSFylj` |
| `jnQBhiipsQM - Apple Is Now Completely F_cked.mp4` | 338.3 MB ⚠️ | `1CUqnN4cpDb-ZSEGNPFlPiKscNI264un3` |
| `xkfctt5038w - The Disturbing TRUTH About Vaping.mp4` | 154.0 MB ⚠️ | `117J6M88EstNWF6NOcHRm1fmfLmu5C0vh` |
| كليبـات المراجع الـ16 (مجلد `مراجع تعليمية`) | ~150 MB | `1b4wtrSarcin4XFfANLDtK63Yvxp_Q4jr` — كل `drive_id` موجود في `01-engines/gold-explainer/gold/reference_study/manifest.json` |

### ب) رندرات المحرك (MP4) — `GOLD ENGINE` (`17ic1VjyRhaBh_dAE6XpIu_MbF2euvali`)
| الملف | الحجم | Drive ID |
|---|---|---|
| `NULTRACE_WWI_Intro_Teaser_V1.mp4` | 32.5 MB | `1SwYb2JNXoDKrQ11RFCodH7a3hyzbGicn` |
| `..._V2.mp4` | 39.2 MB | `1G0QF75D-JEGSRTuF28AdAW5WmMPyQxOj` |
| `..._V2_FINAL.mp4` | 50.7 MB | `1NitFr6kYbgLGCu0zDbqs0cgZ90iuIlvB` |
| `..._V3.mp4` | 50.7 MB | `1urKi949pomQW4QCNmDfkYfHEV4mPT1wf` |
| `..._V4.mp4` | 50.7 MB | `1thQpsxB6tGeM1CDRxVZQJdqOnOFqrrsB` |
| `..._V5.mp4` | 88.4 MB | `1JwQIzM49fsIZuKgP7agIQ0Hs0cC6Zje-` |
| `..._V5_1.mp4` | 88.3 MB | `19mcsae0zxnSOeg81OpwBNqJt2i9A8aOs` |
| `NULTRACE_WWI_Act02_Sarajevo_video_only_v2_84s.mp4` | 169.7 MB ⚠️ | `1Iq2_d-o661vcOeNmQlA_OAloIho7LJ0j` |
| `NULTRACE_WWI_Act03_July_Crisis_video_only_working.mp4` | 272.5 MB ⚠️ | `1K3tDTjdJLUk9aY_J5XKW1v_dsuK7Ly9b` |
| `NULTRACE_WWI_V2/V3_SOURCE_HANDOFF_*.zip` (3 نسخ) | 35.1 MB ×3 | `1O6umIifu4Nma9Py2RubmUHbjTieoxvF0` · `10vO2ydDG7LHNa3BAXfyuxUKEGBsvJ4Rq` · `1HDkcD6YfV1HcHaO7cX-wAVQXr0Qg1Ln7` |
| `WWI_VO_CHECKPOINT_2026-10-18.zip` / `..._COMPLETE_22_CLIPS.zip` | 11.6 / 13.0 MB | `1FubtS-U6vqFV1yrOs4SYf2P_pBq0i0L0` · `1KQ5dgYhT2j2VKS_8nM8YWSf0q4RRC-IB` |
| `hook_mix_v2.wav` · `voice_hook_v5_en.mp3` · `Nultrace_WWI_Hook_VO_v2.mp3` | 6.6 MB · 167 KB · 233 KB | `1PjmmpLVwVwt092GJmc5LPFWuBfvOeSCz` · `1vGYwsmggdbcFupk5eeJgwlmkstINjgtC` · `18oCZ6Ve9T8BfcAoQD5xfth32O3SFW_DK` |

### ج) حزم المحرك الكبيرة + استوديو
| الملف | الحجم | Drive ID |
|---|---|---|
| `GOLD_Explainer_Engine_2026-10-23.zip` (مفكوك بالريبو) | 41.2 MB | `1bgKcvFn-6IitNETjMWMfNv1Q2DdggsTM` |
| `GOLD_Explainer_Engine_FORENSIC_PROGRESS_2026-10-23.zip` | 41.2 MB | `1WTA9fSn5ddMFQEnUNmKqzfxv2GLHsQBP` |
| `GOLD_Explainer_Engine_WWI_PREVIEW_2026-10-23.zip` | 51.0 MB | `10sLX12VraDOQlj81L01YYviWLDUCW2A3` |
| `00_STUDIO_SOURCE_AND_ONBOARDING — 2026-10-16 v1 — NOT ALL MEDIA.zip` | 41.0 MB | `1LrPU-rfCg0ZcQodID0BnAwb8b2c0Q7Ao` |
| مجلدات `01_FILMS` / `02_VOICE AND RECOVERY` / `90_HISTORY` داخل VIDEO STUDIO | — | `1ffdAu5V2mUAswbvULghVZXoKy0DydsNa` · `1UgyHLZ1LVKEfqsSU-gtWWdunxj8NPmXh` · `1whG6Gwwqcshlf0OUlOQLyaVFRq2cFfFk` |

### د) Ref Studies — zips المصادر والـ provenance
| الملف | الحجم | Drive ID |
|---|---|---|
| `Escobar_Review_Provenance.zip` | 86.5 MB | `1s3igyX80z99SyoBGns2FTkveOsWj6oon` |
| `Titan V2 — WORK IN PROGRESS … .zip` | 83.3 MB | `1fNAUQnUYLFJIo5-hpgJI4z5hy5ZOLMkl` |
| `Titan Warning — Complete Source … .zip` | 75.8 MB | `1u8L2WyeVdM7OMxtYOwU6zPZf6bxl6Bh-` |
| `Escobar_Final_Encoded_Review_Evidence.zip` | 59.2 MB | `1FwiyXZgRFJJ36Jii7B3K1UetXiO2Eb4s` |
| `Escobar_Full_Original_Sources_Part1/2/3.zip` | 42.1 / 47.5 / 52.5 MB | `1SteQgpBbQy0kQDttnLsPEWazwGE2Xd_Z` · `1ptQVHBqzYPcbqXOvWpiZZOg-elwSszrQ` · `1A8ovaYxAMrZGv1OaDL_DlCHlAMa6hfUL` |
| `Escobar_Intro4_Source_and_QC.zip` | 41.5 MB | `1QWcbTWW0Vgjp78f-Icr3HxlHghWF6l_W` |
| `Escobar_Intro5_Sources_and_Review.zip` | 38.8 MB | `1KUQ89tSqxS99-LlrCHNKYX01RInfFlF0` |
| `Full_Film_Rejected_Slow_Raw_Takes.zip` | 33.2 MB | `1NxeTyKABBS35oTOBq__oOyfCjy4wWL5J` |
| `WW2P2_filmstrip_32p_2fps.zip` · `فيمستريب WW2 P1 — 28 صفحة @2fps.zip` | 12.1 / 11.9 MB | `1UVPNR0fA54c_zwkPlwzttIFPoWW-CJzc` · `1S5xae1ZNn-MBvDEAUNHRmOBhvb1DCxSS` |
| رندرات مراجعة: `Escobar_Full_Film_Review.mp4` (96.1 MB)، `Titan — The Warning…1080p.mp4` (36.6 MB)، `Escobar — Expanded Intro Revision3` (22.2 MB)، `Black Hole — 1080p` (21.8 MB)، `The Jam With No Blockage` (19.6 MB)، ونسخ Escobar Intro/Revision 2–5 (21–22 MB لكل واحدة) | — | داخل مجلد `Ref Studies — دراسات المراجع` (`1hYHn40_IawAQkBO1u0zoFPU1h4-6KXYC`) |

\* للملفات المتشابهة بالاسم استخدم `tools/fetch_from_drive.sh --list` لطبع القائمة الحيّة مع الـ IDs قبل التنزيل.
> ملاحظة: مجلد `Ref Studies` فيه كمان نسخ عمل متعددة (`HANDOFF` ×13، نسخ Escobar Intro3/4/5، Revision2/5). المرفوع هون هو **الوثائق والقياسات** فقط؛ نسخ الرندر نفسها على درايف.

### هـ) مجلدات إنتاج كاملة ما انلمست (رندرات + وسائط فقط)
| المجلد | Drive ID |
|---|---|
| `Pablo Escobar V5 — Motion Style` (51 ملف: board protos، bank_heist، previews v1→v7، صور PNG) | `1TdMTFMsIvv8cCqpp2HAfA30quRykJzPo` |
| `Pablo Escobar Documentary v3 — Final` | `1C3jz0kMXz9cMl2E2yCA2MPkd8Lz0NeAx` |
| `Pablo Escobar YouTube Revised 2026-10-12` | `1c_tLNH9P9Ok5Y6VfqvUTgjW2L2IedeC_` |
| `V10 Final Video` | `169nojZdMOtmiAX1Hc7ZlmWqLM86Dl6Ot` |
| `Five Rules for Success — Script Approval` | `1dSky1YcoB1K4rzN7ldt9tdhSDR5LihUH` |
| `Motivation Reset — Script Approval` | `1V6NE6TWkTQR9mHPxEXffFoCopHNaXxYq` |
| `Motivation Is a Bad Boss — The Science of Starting` | `1eFovAUL8Kr2V_t7mIofYt_Wrr_Dl3dU9` |
| `You Are Not Allowed to Stop — Script Approval` | `1yCd-HR3LFRzJrT3BwSvKp1CWzoRCP7b9` |
| `5 Skills That Make You More Valuable — Video Project` (رندر نهائي 83.4 MB + scripts — الوثائق مرفوعة) | `1FkRpnmoncc6f8iX2toGfP3xfObN7aGBq` |
| `GOLD Explainer / WWI V2.1 Independent Intro Review` (`1r1VAKd-SHIfemJwIzgeS4vH_oEEmZO_Z`) | 48.3 + 39.9 MB zips · 28.2 + 23.5 MB mp4 | مشروع كامل + مراجعة بصرية — على درايف |

---

## 3) ملاحظات تدقيق

- كل ملف مرفوع هون انسحب من درايف عبر الـ API وطابق حجمه المُعلن وقت السحب.
- ملف واحد (`technique_db_94cards.json`) رجّع 404 أول مرة بسبب خطأ نسخ حرف بالـ ID، ونجح بالسحب الثاني من نتيجة بحث طازجة.
- ملفان من نوع Google Docs (`00_ابدأ من هون…`, `# برومبت تسليم…`) انصدروا `text/plain` وحفظوا كـ `.md` — محتواهم كامل، الفورمات فقط نصّي.
- ملفات `HANDOFF.md` الثلاثة المتشابهة بالاسم انحفظوا كـ `HANDOFF_17066.md`, `HANDOFF_7845.md`, `HANDOFF_7455.md` (الرقم = حجم البايت الأصلي) حتى ما يغطي أحدهم التاني.
