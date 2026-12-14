# Video Engine — المحرك الكامل لتوليد الفيديو

**مجلد واحد بيجمع كل شي بيخص توليد الفيديو:** المحركات، الكود، قواعد الإخراج، بنوك التقنيات،
دراسات المراجع (فريم-فريم)، ملفات الـ QC، والديموات — مسحوبة من Google Drive بتاريخ
**2026-12-11** ومرفوعة هون حتى تصير تحت إيدك على GitHub بدل ما تكون مبعثرة بين مجلدات درايف.

> **بالعربي باختصار:** هاد المجلد هو نسخة GitHub من شغل الفيديو عندك.
> ٩٧ ميجا / ٣٩١ ملف من أصل مئات الملفات (~١.٥ جيجا) على درايف.
> كل الكود والوثائق والمراجع والقياسات **موجودة كاملة**. الفيديوهات الضخمة (رندرات + مصادر
> يوتيوب الأصلية) **ما انرفعت** — لأن GitHub بيرفض أي ملف فوق ١٠٠ ميجا، وكمان لأن فيديوهات
> يوتيوب الأصلية مش من حقّنا نعيد نشرها. كلها مفهرسة بالـ ID تبعها بملف
> [`MANIFEST.md`](MANIFEST.md) وبتنزل بأمر واحد من [`tools/fetch_from_drive.sh`](tools/fetch_from_drive.sh).

---

## Map — شو في وين

| المجلد | شو هو | الحجم |
|---|---|---|
| [`01-engines/gold-explainer/`](01-engines/gold-explainer/) | **GOLD Engine** — المحرك الأساسي الكامل (كود + tests + standards + reference_study لـ16 مرجع + مشروع WWI V2.1). نقطة الدخول: `gold/README.md` | 54 MB / 211 ملف |
| [`01-engines/gold-engine/`](01-engines/gold-engine/) | نسخة GOLD الأولى (NULTRACE WWI): `render_hook.py` → `render_hook_v2.py` → `render_hook_v5_1.py`، قواعد الإخراج، خطط اللقطات، تقارير QC | 9.2 MB / 32 ملف |
| [`01-engines/autovideo-v6/`](01-engines/autovideo-v6/) | **AutoVideo Studio V6** — استوديو متعدد الأساليب (Investigation Board / VOX / Stickman / Infographic) + حزمة الكود `archives/autovideo_studio_v6.zip` + ٧ ديموات | 1 MB / 11 ملف |
| [`01-engines/ai-director-kit/`](01-engines/ai-director-kit/) | **AI Director Kit** — `director.py` (المخرج الآلي، ٤٢ كيلو كود)، `ENGINES.json`، `technique_db` (٦١ كرت)، `sound_bank.json`، نظرية المونتاج | 248 KB / 11 ملف |
| [`01-engines/stickman-engine/`](01-engines/stickman-engine/) | **Hand-drawn Stickman Engine** — محرك الرسم اليدوي (core.py + scene renderer) + مشروع "Did Your Phone Hear That?" كامل بالملاحظات | 15 MB / 18 ملف |
| [`01-engines/video-studio/`](01-engines/video-studio/) | **VIDEO STUDIO — START HERE** — دليل التسليم لأي أيجنت جديد + فهرس الميديا + إيصال النشر بالـ hashes | 60 KB / 4 ملف |
| [`02-references/`](02-references/) | **المراجع بكل أنواعها**: مصادر يوتيوب، تفكيك فريم-فريم (WW2، Vaping، PayPal، Apple، Crypto)، دوسييهات القياس، بنوك التقنيات (٩٤/١٢٥/١٥٢/١٨٠ كرت)، ومختبر القياس (probe/audit/motion tools) | 8.9 MB / 85 ملف |
| [`05-productions/`](05-productions/) | مشاريع إنتاج فعلية كمثال حيّ على مخرجات المحرك: NULTRACE WWI (QC + timeline)، Shes Gone Man Up، 5 Skills | 9.2 MB / 19 ملف |
| [`tools/`](tools/) | أوامر تنزيل الباقي من درايف + فهرس المجلدات بالـ ID | — |

---

## ابدأ من وين؟ (حسب شو بدك)

**١) بدك تفهم المحرك وتشغّله** → `01-engines/gold-explainer/gold/README.md`
ترتيب القراءة الإلزامي مكتوب هناك: `standards/EXPLAINER_VISUAL_SYSTEM.md` →
`STYLE_BIBLE.md` → `DIRECTING_DECISION_TREE.md` → `ENGINE_HANDOFF.md` → `reference_study/README.md`.
الكود: `timeline.py`, `audio.py`, `patterns.py`, `text_match_cut.py` + `tests/` + `validate_beat_ledger.py`.

**٢) بدك تسلّم الشغل لأيجنت جديد** → `01-engines/video-studio/docs/00_start-here.md`
+ `docs/# برومبت تسليم مشروع الفيديو لأي أيجنت جديد` (نص البرومبت الجاهز).

**٣) بدك تولّد ستايل جديد بسرعة** → `01-engines/autovideo-v6/README_V6_STUDIO.md`
(شرح الفرق بين محرك اللوح القديم والستايلات الستة الجديدة).

**٤) بدك تبني من الصفر على طريقة "الكوكتيل"** → `02-references/reference-lab/docs/COCKTAIL_METHOD — الكوكتيل مش قالب.md`
+ `reference-lab/code/cocktail.py` + `02-references/reference-lab/data/technique_db.json`.

**٥) بدك تعرف من وين جت كل قاعدة بصرية** → `02-references/` (تفكيكات + دوسييهات) و
`01-engines/gold-explainer/gold/reference_study/` (قياسات R01–R16).

---

## المنهجية المشتركة بين كل المحركات

1. **مرجع أولاً، بعدين توليد.** كل ستايل مدعوم بدراسة مرجع (فريم-فريم + قياسات حركة 8Hz + خريطة إيقاع).
2. **Beat ledger / shot plan** قبل أي رندر — `scene_beat.schema.json` + `validate_beat_ledger.py`.
3. **QC مرحلي:** `QC_REPORT.md` / `FORENSIC_ANALYSIS` / `WWI_V2_1_PREVIEW_QC.md` — الفحص جزء من التسليم مش زيادة.
4. **حالة الاعتماد بالاسم:** `NOT APPROVED`, `SUPERSEDED_`, `REJECTED` — ما في نسخة "أخيرة" بدون إثبات.
5. **صوت ثابت:** voice-03 معتمد دائمياً؛ ما في تبديل صامت.

---

## اللي **مو** موجود هون (وسببه)

| النوع | الحجم التقريبي | ليش |
|---|---|---|
| رندرات نهائية (MP4) للفيديوهات | ~700 MB+ | فوق حد GitHub (١٠٠ MB/ملف) — وبتموت الريبو |
| فيديوهات يوتيوب الأصلية (WW2 P1/P2، Vaping، Apple) | 678 MB | نفس السبب + حقوق نشر: مش من حقّنا نعيد رفع محتوى الغير على GitHub |
| Zips المصادر/الـ provenance الكبيرة | ~600 MB | مكرّرة مع ملفات مفكوكة أصلاً + حجم |
| كليبـات المراجع الـ16 (مجلد "مراجع تعليمية") | ~150 MB | مفهرسة بالكامل بالـ drive_id داخل `gold/reference_study/manifest.json` |

كل واحد منها مذكور بالاسم والحجم والـ `drive_id` في [`MANIFEST.md`](MANIFEST.md)،
وبتنزّل بسرعة من [`tools/fetch_from_drive.sh`](tools/fetch_from_drive.sh).

---

## Provenance

- **المصدر:** Google Drive — حسابك، مسح كامل بتاريخ 2026-12-11.
- **المجلدات الأصلية على درايف** (ما انحذف ولا انعدّل ولا شي منها — النسخ للقراءة فقط):
  `AutoVideo Engine — V6 Multi-Style Studio` · `GOLD ENGINE — script→video` · `GOLD Explainer Engine` ·
  `VIDEO STUDIO — START HERE` · `Ref Studies — دراسات المراجع` · `YouTube Downloads` ·
  `AI Director Kit` · `Escobar Demos` · `Pablo Escobar V5 — Motion Style` · `5 Skills…`.
- **ما تغيّر بالدرايف ولا حرف.** هاد snapshot، مش نقل.

### English summary

A single, self-contained snapshot of the video-generation stack, gathered from Google Drive on
2026-12-11: the GOLD explainer engine (code, tests, standards, 16-clip reference study, WWI project),
the earlier GOLD/NULTRACE render pipeline, AutoVideo Studio V6, the AI Director Kit, the hand-drawn
Stickman engine, the studio onboarding pack, all frame-by-frame reference studies and technique
databases, and the measurement tooling that produced them. Source video files, large ZIPs and
third-party YouTube rips are **not** committed — GitHub's 100 MB per-file limit makes that
impossible, and re-publishing other creators' videos is a copyright problem. They are fully
catalogued with Drive IDs in `MANIFEST.md` and can be pulled with `tools/fetch_from_drive.sh`.
