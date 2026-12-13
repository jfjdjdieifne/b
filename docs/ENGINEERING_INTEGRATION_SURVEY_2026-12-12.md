# مسح هندسي تكاملي للمشاريع/الأنظمة (قبل الدمج)

> تاريخ: 2026-12-12  
> الهدف: تحديد الأنظمة المفتوحة/القابلة للتشغيل محلياً التي يمكن أن تصبح مكوّنات داخل مستودعنا لسد فجوات المحرك، بدل بناء كل شيء من الصفر.  
> قاعدة القرار: **قابلية تشغيل محلي/في بيئة الرندر > جودة > وضوح الترخيص > سهولة التكامل > قابلية الصيانة**.

## 1) الفجوات المستهدفة (من واقع المستودع)

المستودع يملك حالياً: `video_engine/` مع planner/director/capabilities/QC/adapters (blender/chromium/ffmpeg) و`three_d` procedural raster/Mitsuba و`sequence` anti-repetition.  
الفجوات المصرّح بها/الملاحظة: character animation، facial performance، lip-sync، retargeting، physics/contact، camera choreography ذكية، asset ingestion/import normalization، semantic AV review، صوت/موسيقى إنتاجية.

## 2) مصفوفة المرشحين (Engineering Survey)

> الحالة: `verified` = تم التحقق من صفحة رسمية/مستودع/ترخيص أثناء هذا المسح؛ `candidate` = مرشح قوي يحتاج تحقق أعمق قبل دمج.

| الفجوة | النظام/المشروع | الترخيص (مبدئي) | الوضع | ما الذي يسدّه | نمط التكامل المقترح | قرار أولي |
|---|---|---|---|---|---|---|
| DCC / rendering / rigging / animation authoring | **Blender** (+ `bpy`, headless `--background`) | GPL (Blender)؛ مخرجات المستخدم ملكه؛ سكربتات تستخدم bpy تخضع لقيود GPL عند نشرها | verified | render, rig, animation, camera, simulation, compositing, import/export | Adapter موجود (`blender` render .blend)؛ توسيع لاحق كـ Python subprocess jobs تنتج artifacts | **أساس محلي أساسي** |
| Rig generation (Blender) | **Rigify** (مضمن Blender) | GPL ضمن Blender ecosystem | candidate (معروف، يحتاج تحقق نسخة) | auto-rig للبشر/حيوانات بقوالب | تشغيل داخل Blender scripts (headless) | اعتماد داخل Blender |
| Rig generation (Blender) | **CloudRig** (Blender Studio) | Blender extension/open (تحقق ملف الترخيص عند الدمج) | candidate | rig generation متقدم/production | study + استخدام في Blender pipeline | دراسة/اعتماد |
| Auto-rig (عام) | **UniRig** (VAST-AI) | MIT code; نموذج/أوزان متاحة (تحقق شروط dataset/weights) | verified | skeleton prediction + skinning weights من mesh | أداة offline (GPU) تُنتج rigged FBX/GLB ثم يدخل Blender pipeline | **مرشح قوي للـP0 البحثي** |
| Auto-rig (خفيف/ويب) | **Mesh2Motion** | CC0 project/assets (تحقق repo) | candidate | rig+animations بشر/حيوانات بسيطة | دراسة/استيراد animations; ليس core | مساعد |
| Face/lip-sync (صوت -> visemes) | **Rhubarb Lip Sync** | MIT | verified | phoneme/viseme timing من صوت | CLI محلي ينتج JSON/TSV cues → driver في Blender/engine | **مرشح P0** |
| Timeline/edit interchange | **OpenTimelineIO (OTIO)** | Apache-2.0 | verified | تمثيل timeline/edit decisions بين أدوات | مكتبة Python/C++ داخل طبقة editing/export | **مرشح P1** |
| Video encode/mux | **FFmpeg** | LGPL/GPL حسب build | verified (مستخدم بالمستودع) | render assembly, probe, audio mux | Adapter موجود | **أساس** |
| 3D renderer بديل محلي | **Mitsuba 3** | BSD-3-Clause (تحقق build) | verified جزئياً (مستخدم) | path-traced renders لمشاهد مؤلفة | backend موجود في `three_d` | أساس محدود |
| Character motion retargeting | **Blender Animation Retargeting / Rokoko plugin / custom mapping** | مختلط | candidate | نقل mocap/humanoid clips بين rigs | Blender scripts + mapping tables | P0 عملي |
| Mocap capture (محلي) | **FreeMoCap** | AGPL-3.0 (مذكور) | verified جزئياً | video -> 3D body motion | أداة خارجية محلية؛ نستورد CSV/FBX/Blend | مساعد التوسع |
| Face tracking/landmarks | **MediaPipe / OpenCV** | Apache/BSD | candidate | landmark extraction للفم/وجه (input signals) | offline processing pipeline | P1 |
| TTS/voice local (لاحقاً) | **Piper / Coqui XTTS / other local TTS** | مختلط (تحقق) | candidate | dialogue scratch/preview محلي | adapter اختياري | P2 |
| Music/SFX local | **local generators / curated CC0 libs** | مختلط | candidate | temp score/SFX | asset packs أولاً | P2 |
| Physics sim | **Blender rigid/cloth + Bullet** | GPL/BSD/zlib | candidate | contact/collision experiments | Blender sim bake | P1/P2 |
| Scene description | **glTF 2.0 / USD / OpenUSD** | open standards | candidate | interchange format بين Blender/runtime | exporters/importers | P1 |
| Procedural animation | **IK solvers / second-order motion / custom** | code in-repo or permissive libs | candidate | secondary motion, aim/look-at, foot placement | implement small local modules | P1 |

## 3) المرشحون الأعلى قيمة (حسب فجواتنا الفعلية)

### A. Blender (Headless) — العمود الفقري للإنتاج الواقعي/الشخصيات
- **لماذا:** يغطي rigging, animation, physics, camera, rendering, compositing, scripting. موجود فعلاً كـadapter في المستودع.
- **الترخيص:** GPL؛ استخدام/تشغيل لا يفرض نشر المخرجات. سكربتات/إضافات تستخدم `bpy` وتُنشر تصبح GPL-compliant (قيد مهم عند الدمج/التوزيع). يمكن أيضاً تشغيل كـPython module `bpy` (PyPI) بنفس واقع الترخيص.
- **تكامل:** لا نعيد بناء DCC. نبني فوقه طبقة job specs + scripts + asset imports + render receipts.

### B. UniRig — سد فجوة rigging العامة (حيوانات/أشياء غير Mixamo)
- **مؤكد:** https://github.com/VAST-AI-Research/UniRig (MIT). يخرج skeleton + skin weights؛ يدعم mesh عام.
- **ملاءمة:** مهم للأرنب/الدب/مخلوقات غير بشرية عندما لا يوجد rig جاهز مناسب.
- **قيد:** يحتاج GPU؛ وجود rig لا يعني quality deformation أو face rig أو animation controls. الناتج يدخل مرحلة cleanup في Blender.

### C. Rhubarb Lip Sync — سد فجوة lipsync محلياً
- **مؤكد:** https://github.com/DanielSWolf/rhubarb-lip-sync (MIT). CLI، يعطي cues/facial shapes timing من صوت.
- **ملاءمة:** مناسب كإشارة viseme offline لأي شخصية لديها mouth shapes/blendshapes.
- **قيد:** ليس أداء وجهي كامل؛ يحتاج mapping إلى rig الوجه (ARKit/Preston Blair/custom).

### D. OpenTimelineIO — تمثيل المونتاج/التسليم التحريري
- **مؤكد:** https://github.com/AcademySoftwareFoundation/OpenTimelineIO (Apache-2.0). API/format لـ editorial timeline interchange.
- **ملاءمة:** مفيد عندما نريد إخراج sequence/timeline قابلة للفحص/التبادل، وفصل منطق edit عن FFmpeg-only concat.
- **قيد:** ليس renderer؛ لا يحمل media. adapters بعضهم خارج core.

### E. 3D Valley (catalog/API/MCP) — Asset Intelligence قابل للأتمتة
- **مؤكد:** CC0 assets + API/MCP. مناسب للبحث/الجلب.
- **قيد تكامل:** ليس محرك عرض/تحريك؛ شروط API تمنع mirroring/بناء مكتبة منافسة من بياناتهم؛ generation endpoints مدفوعة credits.

## 4) ما الذي لا ندمجه كنواة اعتماد إلزامي

- **Meshy / Rokoko / 3D Valley generation endpoints**: مفيدة، لكن SaaS/credits/quotas. تُستخدم كـoptional accelerators مع export artifacts.
- **Mixamo**: ممتاز للبشر، لكن humanoid-only ولا يصلح للحيوانات؛ لا يبنى عليه المحرك.
- **Adobe/closed ecosystems** التي لا تعمل offline أو تربط المخرجات بحساب/خدمة.

## 5) نمط الدمج المعتمد (Integration Pattern)

لكل نظام خارجي نختار أحد الأنماط:

1. **Adapter** (مفضل): نستدعيه كعملية محلية/CLI عبر subprocess آمن، بملف input/output واضح وreceipt.
2. **Library dependency**: مكتبة Python/C++ مرخصة بوضوح (MIT/Apache/BSD) تُستخدم داخل الكود.
3. **Vendored source**: نسخ مصدر مضبوط النسخة داخل repo فقط إذا الرخصة تسمح ونحتاج تعديل/تجميد.
4. **Reference/study**: ندرس التصميم ولا ننسخ الكود/الأصول المخالفة.
5. **External optional service**: فقط خلف adapter + feature flag + cache/export محلي + بديل.

**ممنوع:** استدعاء خدمات من داخل مخرجات المتصفح للمستخدم بطريقة تكسر بيئة sandbox؛ تمرير أسرار داخل job JSON؛ ادعاء قدرة غير مختبرة.

## 6) قائمة التحقق قبل دمج أي مشروع

- [ ] الرابط/الإصدار/commit محدد.
- [ ] الترخيص مقروء (كود/نماذج/أصول/بيانات تدريب إن وجدت).
- [ ] الاستخدام التجاري مسموح أو مقيّد بوضوح.
- [ ] يمكن تشغيله محلياً/في بيئة الرندر؟ ما المتطلبات (GPU/Blender/Python)؟
- [ ] واجهة الإدخال/الإخراج واضحة (CLI/API/file formats).
- [ ] يمكن عزله خلف adapter مع receipt وworkspace محدود؟
- [ ] حجم الاعتماد مقبول؟ (لا يضخم repo بلا حاجة)
- [ ] يوجد بديل fallback؟
- [ ] تم اختبار artifact حقيقي (وليس مجرد import ناجح).

## 7) الترتيب الهندسي المقترح (السدّ حسب الفجوة)

### P0 — إثبات خط أنيميشن قابل للإنتاج (أرنب/دب)
- Blender headless pipeline (scripts/jobs) حول ملفات `.blend`/GLB.
- Asset provenance + import/normalize manifest.
- Motion source: Meshy rabbit preset / Quaternius animal/humanoid clips / Mixamo humanoid.
- Retargeting داخل Blender (mapping skeleton).
- Rhubarb lipsync للصوت -> visemes (للشخصيات التي تملك face rig).

### P1 — جعل النظام قابلاً للتكرار
- OpenTimelineIO لتمثيل edit.
- مكتبة motion graph بسيطة (idle/walk/run/jump/gesture) مع blending rules.
- Camera grammar منفصلة عن المحتوى.
- QC بصري آلي أولي (frame extraction/contact sheets موجودة كفكرة) + مراجعة بشرية/وكيل.

### P2 — توسيع الواقعية
- UniRig/offline rigging للموديلات الجديدة.
- FreeMoCap/Rokoko import path.
- physics/contact constraints.
- semantic review/audio scoring.

## 8) الخطوة العملية التالية (بدون كود إنتاجي)

إعداد "Integration Spike Board" لكل مرشح P0 بملف اختبار واحد:

| المرشح | اختبار | Input | Output متوقع | معيار pass/fail |
|---|---|---|---|---|
| Blender headless | render scripted shot | .blend + script | mp4/png + log | render reproducible |
| Rhubarb | audio -> viseme cues | wav + transcript | json/tsv cues | cues align to phonemes |
| UniRig | mesh -> rig | glb rabbit/bear | rigged fbx/glb | skeleton sensible, skin deforms |
| 3D Valley MCP | search/get asset | query | GLB + metadata + credit | license/provenance captured |
| Meshy rabbit | preset on quadruped | rabbit model | animated fbx/glb | commercial/license noted, import ok |

النتيجة المطلوبة من هذه المرحلة ليست "ميزة للمستخدم"، بل **قرار دمج/رفض/تأجيل** لكل مكوّن مع دليل.
