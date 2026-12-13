# ريبوهات مجانية قوية تخدم الـ Vision — تقييم مبني على فحص فعلي

> 2026-12-12 · كل رقم (نجوم/ترخيص/آخر تحديث) **مقروء من GitHub API الآن**، مو من الذاكرة.
> المعيار: (1) ترخيص يسمح بالاستخدام التجاري، (2) مشروع حيّ مو مهجور، (3) بيسدّ **فجوة حقيقية** عندك مو بس "حلو".

---

## 0) الخلاصة أولاً

فجواتك الثلاث الحقيقية: **plan→render تلقائي** · **transitions بين المحركات** · **عمق/عوالم**.

**الحد الأدنى اللي بيسدّهم — 5 ريبوهات فقط:**
1. **Remotion** (أو Revideo) — طبقة التركيب البلوكية
2. **FFmpeg `xfade` + gl-transitions** — الانتقالات
3. **Depth Anything V2** — العمق والـ parallax
4. **SAM 2** — الطبقات والـ occlusion
5. **MapLibre + deck.gl** — الخرائط الحقيقية

الباقي (أسفل الملف) تعميق اختياري — **لا تحمّلها كلها**. أكبر خطر عليك الآن هو التشتت، مو نقص الأدوات.

---

## 1) 🥇 الطبقة الأولى — الحل المباشر لفجوة "plan → render"

### **Remotion** — 79,013 ⭐ · TypeScript · ⚠️ ترخيص مخصص
`remotion-dev/remotion` · آخر تحديث 2026-12-11 (حي جداً)

**ليش هو الحل بالضبط:** عندك `plan.json` كامل بالمخرج الآلي، وبعدها حدا لازم يكتب `scene.mjs` 400 سطر Three.js. Remotion بيحوّل هالمشكلة لـ **مكوّنات React قابلة لإعادة الاستخدام**:

```
<Block board={{...}} motion="push_in_reveal" />
<Block geo={{...}}   motion="map_descent" />
<Block webgl={...}   motion="parallax_depth" />
```

- `<Sequence>` / `<Series>` = تايم‌لاين
- `interpolate()` / `spring()` = حركة سلسة بلا كود يتكرر
- بيصير عندك **مكتبة بلوكات** بدل كود لكل فيلم — هاد بالضبط اللي اقترحته بالمرحلة 1
- بيرندر بـ Chromium headless = **نفس بيئة `webgl_stage.mjs`** عندك → الدمج طبيعي، مو إعادة بناء

**⚠️ الترخيص — اقرأه بعينك:**
> "Individuals and small companies are allowed to use Remotion to create videos for free (even commercial), while a company license is required for for-profit organizations of a certain size."
> المجاني: فرد · شركة ≤3 موظفين · منظمة غير ربحية.

إذا أنت فرد → **مجاني بالكامل، حتى تجارياً**. إذا الشركة بتكبر → بتحتاج ترخيص مدفوع.

---

### **Motion Canvas** — 20,901 ⭐ · MIT ✅
`motion-canvas/motion-canvas` · 2026-07-02

مبني على **generator-based animation** — مثالي للتايبوغرافي الحركي والشرح الرياضي. فيه محرر بصري بتحرك فيه المؤشرات بدل الكود.

- **MIT = حر تماماً بلا شروط**
- أقوى من Remotion بالحركة الدقيقة (bezier/nodes/flow)
- أضعف بتعامل الفيديو الحقيقي

**الاستخدام الأمثل:** طبقة الحركيات والتايبوغرافي، تطلع PNG sequences وتركّبها بـ FFmpeg.

---

### **Revideo** — 4,276 ⭐ · MIT ✅
`midrender/revideo` · 2026-07-15

فورك من Remotion بترخيص **MIT**، وبمعالجة صوت/فيديو أحسن و API أقرب لـ Motion Canvas.

**هاد الخيار الآمن لو ما بدك وجع رأس ترخيص Remotion.** ميزاته أقل، بس مفتوح 100%.

---

### **Editly** — 5,677 ⭐ · MIT · ⚠️ شبه متوقف (2025-05)
`mifi/editly`

تحرير فيديو **JSON إعلاني** + انتقالات GL. شكله بيطابق `plan.json` حرفياً.
بس آخر تحديث قبل سنة و 7 أشهر → **للإلهام والتصميم، مو للإنتاج**.

---

## 2) 🥈 الانتقالات — الفجوة #3 (الـ compositor بين المحركات)

### **FFmpeg `xfade`** — مدمج، بلا أي تثبيت ✅
**مفاجأة:** FFmpeg نفسه فيه فلتر `xfade` بـ **40+ انتقال جاهز**:
`fade · wipeleft/right/up/down · slideup/down/left/right · circleopen/close · dissolve · pixelize · radial · smoothleft/right/up/down · squeezev/h · zoomin · fadeblack · fadewhite · distance · hblur · circlecrop · rectcrop · hlslice · hrslice · vuslice · hdslice`

`xfade` بيدعم `offset` بالملي ثانية + `duration` — يعني **انتقال بلوكات الخطة ينفّذ اليوم بلا أي كود جديد**.

**هاد أهم سطر بهالملف:** قبل ما تبني compositor، جرّب `xfade` — يمكن تسكّر الفجوة بأمر واحد.

### **gl-transitions** — 2,286 ⭐ · ⚠️ NOASSERTION (كل انتقال بترخيص مؤلفه)
`gl-transitions/gl-transitions` · 2026-12-08 (حي)

مكتبة **شيدرز GLSL** لانتقالات مستحيلة بـ FFmpeg: `crosswarp · morph · wind · burn · displacement · swirl · waterdrop · glitch · dreamy`.

كل انتقال ملف `.glsl` صغير — بتنفّذ بـ `glshader`/`libplacebo` أو بترندرها بـ Three.js عندك.

**الحلقة المفقودة عندك:** رندر مشهدين بـ Three.js → تمرير شيدر انتقال بينهم → match cut حقيقي بين محركين.

### **OpenTimelineIO** — 2,152 ⭐ · Apache-2.0 ✅
`AcademySoftwareFoundation/OpenTimelineIO` · 2026-12-09

معيار صناعي لتبادل التايم‌لاين (منظمة Academy Software Foundation — نفس جهة الأوسكار التقني).

**ليش يهمك:** `plan.json` → OTIO → أي محرر (Premiere/Resolve/Blender) للتصحيح اليدوي، ورجوع آلي. بيعطيك **مسار هروب** لما تحتاج تصلّح لقطة بالإيد بدل ما تعيد الرندر كله.

---

## 3) 🥉 العمق والـ parallax — الفجوة اللي بتغيّر الإحساس كله

### **Depth Anything V2** — 9,311 ⭐ · Apache-2.0 ✅
`DepthAnything/Depth-Anything-V2` · 2026-03-24

**أفضل نسبة فايدة/تكلفة بالملف كله.** بيدّي خريطة عمق من صورة واحدة.

**ليش حاسم عندك:** الـ USER_RULES بتاعتك بتحكي "معتمد: escobar archival photos". الصور الأرشيفية مسطحة. Depth Anything بيخليها **طبقات 3D حقيقية** → `parallax_depth` (المذكور بـ CONTINUITY_MODEL كـ ✅ منفّذ) يصير عمق مقنع مو إزاحة بكسل.

- نماذج صغيرة (Small/Base) بتشتغل على CPU
- Apache-2.0 = تجاري بلا شروط

### **DepthFlow** — 1,610 ⭐ · ⚠️ **AGPL-3.0**
`BrokenSource/DepthFlow` · 2026-11-13 · "Images to 3D parallax videos"

بيسوي بالضبط اللي بدك ياه: صورة → فيديو parallax سينمائي، مع كاميرا/دوران/زوم.

**⚠️ AGPL = ترخيص فيروسي.** إذا بتستخدمه كأداة CLI منفصلة (subprocess) → آمن عملياً. إذا بتدمج كوده بمشروعك → لازم تفتح مشروعك.
**الأنظف:** خد الفكرة، نفّذها بـ Depth Anything V2 + Three.js (عندك المحرك جاهز). بتحصل نفس النتيجة بلا قيد ترخيص.

---

## 4) الطبقات والـ occlusion_reveal

### **SAM 2 (Segment Anything 2)** — 20,338 ⭐ · Apache-2.0 ✅
`facebookresearch/sam2` · 2026-05-30

تقسيم **فيديو** كامل لأجسام متتبَّعة.

**ليش يهمك:** `occlusion_reveal` (بالـ CONTINUITY_MODEL) حاليًا نظري. مع SAM 2 بتقدر:
- تفصل شخص عن خلفيته
- تحط طبقة قدامه (يد/دخان/ظل) → **ستارة طبيعية للتبديل بلا قطع**
- تركّب طبقات بعمق مختلف = تدفق بصري مستمر

هاد بالضبط "objects should move, transform, open, break apart, connect".

### **RIFE** — 5,773 ⭐ · MIT ✅
`hzwer/ECCV2022-RIFE` · 2025-09-10

استيفاء فريمات (frame interpolation).

**ليش:** الـ Vision طلبت "speed changes". RIFE بيخليك تعمل **speed ramp** حقيقي (سلو موشن ناعم / تسريع) من لقطة 24fps، بلا اهتزاز. بيرفع كل الـ b-roll الأرشيفي لمستوى سينمائي بسرعة.

### **CoTracker** — 5,227 ⭐ · ⚠️ NOASSERTION (أوزان غالباً CC-BY-NC)
`facebookresearch/co-tracker` · 2026-03-03

تتبع أي نقطة بكسل بفيديو → **camera handoff** حقيقي (كاميرا تتبع جسم من لقطة للقطة).
**⚠️ راجع ترخيص الأوزان قبل الاستخدام التجاري.** البديل المجاني: OpenCV CSRT/KCF.

---

## 5) الخرائط — "truthful geography" (شرط صريح بـ USER_RULES)

عندك `geo_engine.html` سطحي. الـ Vision بتطلب "follow money through markets"، "trade routes"، "empires ending on different dates".

| الريبو | نجوم | ترخيص | ليش |
|---|---|---|---|
| **MapLibre GL JS** `maplibre/maplibre-gl-js` | 12,295 | BSD ✅ | فورك Mapbox مفتوح — بلا فاتورة، بلا مفتاح، 3D terrain، vector tiles |
| **deck.gl** `visgl/deck.gl` | 14,881 | MIT ✅ | طبقات 3D: arcs (مسارات فلوس!) · hexagons · extruded polygons · trips. مبني للـ data storytelling |
| **protomaps/basemaps** | 785 | ⚠️ NOASSERTION | PMTiles = خريطة كاملة **ملف واحد offline**. بلا API، بلا انقطاع، بلا تكلفة |

**الوصفة:** MapLibre للخريطة + deck.gl لطبقة الحركة (فلوس/مسارات) + protomaps للأوفلاين.
هاد بيحل شرط "دقة جغرافية حقيقية" اللي بـ USER_RULES بأقل تكلفة ممكنة.

---

## 6) الشرح المجرد — Manim

### **Manim (Community)** — 43,906 ⭐ · MIT ✅
`ManimCommunity/manim` · 2026-12-07

محرك 3Blue1Brown. رياضيات/منطق/تحولات مجردة بجودة ما في مثيلها مجاناً.

**ليش يهمك تحديداً:** شوف `EXPLAINER_SCENE_BLUEPRINT.md` عندك — المثال "شبكة بنقطة فشل واحدة". هالمثال **حرفياً وظيفة Manim**: عُقد، أسهم، تحول حالة، كاميرا تتحرك. بتنفّذه بأقل من 100 سطر.

**الاستخدام:** انفجارات/تحولات/معادلات/مخططات — تطلع PNG sequence وتركّبها كبلوك.

---

## 7) العوالم الحقيقية — من فيديو حقيقي لعالم 3D

### **gsplat** — 6,047 ⭐ · Apache-2.0 ✅ / **nerfstudio** — 12,322 ⭐ · Apache-2.0
`nerfstudio-project/gsplat` (2026-12-03) · `nerfstudio-project/nerfstudio`

Gaussian Splatting: بتصوّر مكان حقيقي (بيت، مصنع، شارع) → عالم 3D بتدخله بالكاميرا.

**ليش هاد "premium":** الـ Vision بتقول "follow an object through a building, move between connected environments". هاد مستحيل بالمونتاج التقليدي وممكن بـ splat. بيعطيك **continuous camera travel** حقيقي مو وهمي.

**⚠️ الواقع:** محتاج GPU + تصوير. اعتبره مرحلة 4 مو الأولى.

---

## 8) الصوت — أسرع مكسب جودة

### **AudioCraft (MusicGen / AudioGen)** — 24,021 ⭐ · MIT ✅
`facebookresearch/audiocraft` · 2026-03-03

موسيقى و SFX مولّدة نصياً. **MIT = تجاري بلا شروط.**

### **stable-audio-tools** — 3,927 ⭐ · MIT ✅
`Stability-AI/stable-audio-tools` · 2026-11-01

**ليش يهمك:** `sound_bank.json` عندك بارامترات مزاج (bpm/مقام/آلات/شدة) بس المولّد `synth_sfx_v3.py` بدائي. MusicGen بيدي **موسيقى سينمائية حقيقية** بنفس الـ bpm والمقام المطلوب.

الـ USER_RULES بتاعتك: "SFX تحت الجو −7dB". هاد بيمشي زي ما هو — بس الجو نفسه بيصير موسيقى حقيقية مو نغمة مولّدة.

---

## 9) توليد الفيديو المجاني — بس بحكمة

| الريبو | نجوم | ترخيص | ملاحظة |
|---|---|---|---|
| **Wan2.1** `Wan-Video/Wan2.1` | 17,618 | Apache ✅ | اللي بتستخدمه أصلاً — كمّل عليه |
| **LTX-Video** `Lightricks/LTX-Video` | 11,673 | Apache ✅ | **أسرع بكتير** — مثالي لـ b-roll تنويع سريع |
| **HunyuanVideo** | 12,890 | ⚠️ NOASSERTION | جودة عالية، راجع الترخيص |
| **ComfyUI** `Comfy-Org/ComfyUI` | 150,939 | ⚠️ GPL-3.0 | استخدامه كأداة (subprocess) عادةً آمن؛ دمجه بالكود لأ |

### **ReCamMaster** — 1,915 ⭐ · MIT ✅
`KlingAIResearch/ReCamMaster` · ICCV'25 Best Paper Finalist

**أكثر ريبو مثير بالملف.** بياخد فيديو حقيقي ويعيد رندره **بمسار كاميرا مختلف** (دوران، دفع، ارتفاع).

**ليش يهمك:** الـ Vision: "camera handoffs, tracking transitions, continuous camera travel". هاد بيدي حركة كاميرا حقيقية **من أرشيف حقيقي** — يعني لقطة Escobar معتمدة تقدر تعيد تصويرها من زاوية تانية بنفس المادة. مستحيل بغير هيك.
**⚠️:** ورقة 2025، محتاج GPU قوي. جربه كتجربة مو كأساس.

---

## 10) أدوات دقيقة تخدم الـ review عندك

| الريبو | نجوم | ترخيص | ليش |
|---|---|---|---|
| **WhisperX** `m-bain/whisperX` | 26,695 | BSD-2 ✅ | محاذاة كلمة-بكلمة → تايبوغرافي متزامن بدقة. عندك ASR بس محاذاة أدق = `typography.mjs` أدق |
| **PySceneDetect** `Breakthrough/PySceneDetect` | 5,815 | BSD-3 ✅ | تحقق مستقل من `reference_motion.py` عندك — **حكم ثاني** على نفس المرجع |
| **MoviePy** `Zulko/moviepy` | 15,303 | MIT ✅ | بديل أعلى مستوى من FFmpeg string-building (للكود اللي بتحتاج فيه منطق) |
| **D3** `d3/d3` | 114,118 | ISC ✅ | مخططات بيانات **صادقة** — "money moves through economy" لازمه بيانات حقيقية مو أشكال |
| **PixiJS** `pixijs/pixijs` | 49,079 | MIT ✅ | 2D WebGL سريع للتايبوغرافي الحركي الكثيف |

---

## 11) ⛔ شو نرفض — ولماذا

| الشي | السبب |
|---|---|
| **Remotion لو الشركة >3 موظفين** | ترخيص تجاري مدفوع — اقرأ قبل |
| **DepthFlow مدمج بالكود** | AGPL فيروسي — استخدمه كـ CLI بس أو أعد التنفيذ |
| **ComfyUI مدمج** | GPL-3.0 — كأداة عادي، كدمج لأ |
| **CoTracker تجارياً** | الأوزان غالباً غير تجارية |
| **HunyuanVideo بلا قراءة ترخيص** | NOASSERTION = مو واضح |
| **أي ريبو متوقف >12 شهر** | بيكسر عليك مع تحديث Python/Node |

---

## 12) خطة الدمج — 30 يوم (واقعية)

### أسبوع 1 — أثبت الفكرة بأقل كود
1. **جرب `ffmpeg xfade` اليوم.** أمر واحد. إذا نفع، انت كسبت 40 انتقال ببلاش بلا سطر كود.
2. ركّب **Depth Anything V2 (Small)** على صورة أرشيفية وحدة من Escobar → خريطة عمق → طبقات بسيطة → شوف الفرق بعينك.

### أسبوع 2 — بلوك واحد كامل
3. خد **Revideo (MIT)** أو **Remotion** — اعمل `<BoardBlock>` واحد ياخد بارامترات من `plan.json` ويطلع مشهد بالـ motion المطلوب.
4. قارنه مع `scene.mjs` المكتوب بالإيد — كم وقت وفّرت؟

### أسبوع 3 — الطبقات
5. **SAM 2** على لقطة أرشيفية → فصل الجسم → `occlusion_reveal` حقيقي.
6. **RIFE** → speed ramp على نفس اللقطة.

### أسبوع 4 — الخريطة
7. **MapLibre + deck.gl** → خريطة حقيقية بمسار متحرك (بدل `geo_engine.html`).
8. **MusicGen** → بد واحد بمزاج من `sound_bank.json`.

**المقياس الحقيقي بعد 30 يوم:** هل قدرت تعمل **60 ثانية** بـ `documentary_explainer` فيها 3 انتقالات ذكية و 2 طبقات عمق وخريطة واحدة — **بكود أقل من المرة الماضية**؟

---

## 13) الحكم النهائي

أقوى 3 ريبوهات بالنسبة **لفجواتك تحديداً** (مو بالنجوم):

1. **FFmpeg `xfade`** — بيحل فجوة الانتقالات اليوم، ببلاش، بلا تثبيت. **ابدأ من هون.**
2. **Depth Anything V2 (Apache)** — بيحوّل الأرشيف المسطح لعالم سينمائي. أكبر قفزة إحساس لكل ساعة شغل.
3. **Remotion/Revideo** — بيحوّل الإنجن من "كود لكل فيلم" لـ "مكتبة بلوكات". هاد اللي بيسكّر فجوة الـ plan→render.

والباقي — **ترسانة، مو واجب**. لا تحمّل 15 ريبو وتبلّش 15 تجربة. الفجوة الأولى عندك مو أدوات — هي **فيلم واحد معتمد**. كل أداة بهالملف لازم تخدم هالهدف، وإلا بتزيد التشتت اللي هو مشكلتك الأساسية اليوم.
