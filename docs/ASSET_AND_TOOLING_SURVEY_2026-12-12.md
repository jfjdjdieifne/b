# مسح مصادر الإنتاج ثلاثي الأبعاد وأدواته (قبل كتابة أي كود)

> تاريخ المسح: 2026-12-12  
> الغرض: حصر المصادر/الأدوات القابلة لإعادة الاستخدام لمشروع **AI Universal Animation & Video Production Studio** قبل بناء أي نظام جديد.  
> المنهج: تحقق عملي من الصفحات الرسمية/الوثائق (وليس نسخاً من الادعاءات). تم التمييز بين: **ترخيص الأصل**، **ترخيص الخدمة/الخطة**، و**قابلية الأتمتة**.

## 0) الخلاصة التنفيذية (ما الذي يغيّر قرار البناء؟)

1. **لا نبني مكتبة أصول من الصفر.** توجد مصادر CC0/مجانية تجارياً قابلة للبحث/التنزيل (3D Valley، Poly Haven، ambientCG، Quaternius، Kenney، Gobkit).
2. **أفضل مرشح للتكامل الآلي مع Agent هو 3D Valley** لأنه يجمع مكتبة CC0 + واجهة REST + MCP Server (`search_assets/get_asset/...`) بنفس نموذج الأصول (GLB بالمتر، +Y up، origin بالقاعدة)؛ لكن **التوليد/الـretarget/التحريك عبر خدماته يستهلك Credits**، ومكتبة الـAPI لها حدود استخدام/شروط (لا mirroring).
3. **لحالة الأرنب (الحالة التجريبية الأولى): Meshy يملك بالفعل 10 حركات Rabbit جاهزة** ضمن فئة Quadruped (Idle/Run/Jump/Lie Down/Sniff/Alert...). هذا يقلل جداً خطر "لا توجد حركة أرنب". لكن **حقوق الاستخدام التجاري للمخرجات مرتبطة بالخطة** (Free = personal/evaluation؛ Pro+ = commercial)، و**Text/Video-to-Animation للبشر فقط**، والحيوان يُحرّك من presets.
4. **أفضل مصدر مرجعي لجودة الإنتاج/الـRig السينمائي هو Blender Studio** (شخصيات CC-BY، ملفات إنتاج، دروس، CloudRig). لكنه ليس "خذ أي شيء واشتغل تجارياً بلا شروط": الترخيص CC-BY يتطلب attribution، وبعض المحتوى مرتبط باشتراك/إصدارات Blender محددة.
5. **الحركة البشرية قابلة للتوسعة بسرعة** عبر Quaternius Universal Animation Library (CC0، FBX/GLB/Blend، متوافق UE/Godot/Unity/Mixamo naming) + Mixamo (مجاني، تجاري، بشر فقط) + FreeMoCap/Rokoko (التقاط/تحويل فيديو لحركة بشرية).
6. **الفجوة الحقيقية ليست "عدد الأصول" بل Pipeline قابل للإنتاج**: استيراد/توحيد scale/origin، Rig/retarget، deformation، تفاعل قدم/أرض، face/viseme، كاميرا/إضاءة/رندر، وQC. هذا يتطابق مع حالة المستودع الحالية: `video_engine/` يملك بنية تخطيط/3D procedural raster+mitsuba/sequence/QC metadata، لكنه يصرّح بوضوح أن character animation/facial/lipsync/camera choreography غير متاحة بعد.

**قرار مقترح (قبل الكود):** نجري اختبار "Spike" يدوي/نصف آلي على 3 مسارات: (A) استيراد شخصية/حيوان CC0 + تطبيق حركة جاهزة، (B) مسار Blender Studio Rig، (C) مسار 3D Valley MCP/API للأصول فقط. معيار النجاح = نفس المشهد القصير (أرنب + دب/شخصية + بيئة بسيطة + 3 لقطات + صوت placeholder) يُنتج artifact قابل للمراجعة مع تقرير قيود.

---

## 1) خريطة المصادر حسب الوظيفة (مُلخّص قرار)

| الحاجة | المصدر الأول | البديل | الترخيص/التكلفة (مختصر) | لماذا |
|---|---|---|---|---|
| بحث/جلب أصول آلياً للـAgent | 3D Valley MCP/API | Gobkit (حزم GLB CC0) | أصول CC0؛ API/MCP مجاني للحساب لكن tools المولِّدة Credits + rate limits | بحث دلالي/فلترة حجم/خرائط/GLB جاهز + `get_asset` يعطي credit/import notes |
| حركات أرنب رباعي | Meshy quadruped/rabbit | (يدوي) تعديل clips في Blender | 10 presets أرنب مجانية على كل الخطط؛ **تصدير تجاري = خطة مدفوعة** | يقلل مخاطرة أول مشهد حيوان |
| حركات بشرية عامة | Quaternius UAL | Mixamo | Quaternius CC0 (QAL)؛ Mixamo مجاني تجاري (بشر فقط) | UAL يعطي .blend/FBX/GLB + Root Motion variants |
| شخصيات/rigs مرجعية احترافية | Blender Studio characters/films | — | CC-BY غالباً + attribution؛ بعض المحتوى مجاني/باشتراك | معيار جودة + أمثلة production |
| بيئات واقعية/خامات/HDRI | Poly Haven | ambientCG | CC0 | خامات PBR + HDRI + نماذج واقعية |
| بيئات stylized متناسقة | Quaternius kits | Kenney / KayKit | QAL/CC0 حسب الحزمة | تناسق بصري أسهل من خلط مصادر |
| بشر قابل للتخصيص | MakeHuman / MB-Lab | Human generators | كود AGPL؛ أصول bundled CC0؛ output ملك المستخدم | مصدر baseline لشخصيات بشرية |
| Video->Motion (بشر) | FreeMoCap | Rokoko Vision | FreeMoCap AGPL مجاني؛ Rokoko freemium (30s/شهر مجاني) | توسيع مكتبة الحركة من لقطات مرجعية |
| توليد mesh جديد من صورة | Hunyuan3D-2.1 / TripoSR | 3D Valley image-to-3D | مفتوح المصدر/أوزان (GPU) أو خدمة credits | fallback عندما لا يوجد أصل مناسب |
| Animal auto-rig (احتياطي) | Anything World / Meshy / UniRig | Rigify/Auto-Rig Pro (Blender) | مختلط (freemium/paid/open) | فقط عندما نحتاج rig لحيوان جديد |

---

## 2) تقييم المصادر (مُتحقق)

### 2.1 3D Valley — مرشح التكامل الأساسي للأصول (أولوية 1)

- **الموقع:** https://3dvalley.com/  | **المكتبة:** https://3dvalley.com/library  | **MCP:** https://3dvalley.com/mcp-server  | **API:** https://3dvalley.com/docs/api
- **ما الذي يقدمه فعلاً (من الوثائق):**
  - مكتبة: "9,581 3D models, 3,818 textures, 1,057 HDRIs, 79 animations, 2,660 sound effects and 777 music tracks, all CC0" (صفحة المكتبة). المصادر المذكورة تشمل Kenney, Quaternius, KayKit, Gobkit, Poly Haven, ambientCG, cgbookcase, TextureCan, Open HDRI, Smithsonian/Met open access scans.
  - MCP server (streamable HTTP): `https://3dvalley.com/mcp`؛ أدوات MCP المعلنة: `search_assets`, `get_asset`, `generate_model`, `edit_model`, `rig_model`, `animate_model`, `generate_texture`, `generate_speech`, `generate_sound_effect`, `generate_music`, `get_job`, `upload_file`, `account`.
  - REST: `GET /api/v1/assets` يدعم البحث الدلالي + فلاتر (`type, category, style, max_tris, min_size_m, rigged, animated, body, takes_animations, face, loop, maps, min_res, source, pack, sort, similar_to...`) ويعيد `match` (strong/good/weak) و`size_m` و`tris` و`maps`.
  - تفاصيل الأصول: نماذج GLB بالمتر، +Y up، origin عند قاعدة footprint؛ sounds لها `seconds/loop/loudness_lufs/bpm` وwaveform preview؛ كل أصل يحمل سطر attribution جاهز (`credit`/`credit_html`) + import notes لـ Godot/Unity/three.js/Blender.
  - أدوات التوليد/التحرير عبر Jobs API: image-to-3D, text-to-3D, retexture, remesh, auto-rig, animate, texture-generator, text-to-speech, sound-effect, music. (يعيد job status / SSE events / webhook). auto-rig يعيد GLB/FBX + walk_glb/run_glb (حسب docs)؛ animate يأخذ `mesh` و`prompt` لنموذج hunyuan-motion أو `animations`.
- **الترخيص:**
  - **أصول المكتبة:** CC0 (لا attribution مطلوبة). لكن كل أصل يحتوي credit line "for anyone who wants to give one" والـagents يُطلب منهم إضافته لملف credits/README.
  - **استخدام API:** الموقع يطلب شرط خدمة واحد: أي app/موقع يعرض نتائج المكتبة من الـAPI لمستخدمين خارجيين يجب أن يذكر "3D Valley" مع رابط قرب النتائج. لعبة/رندر مبني بالأصول لا يحتاج ذلك.
  - **قيد مهم:** "The library as a collection is not [CC0]" — الوصف/الوسوم/الـpreviews/القياسات/embeddings/search data مملوكة لهم. يسمح بجلب الأصول التي يحتاجها مشروعك، لكن **لا يسمح بمرآة/نسخ/صفحة-بصفحة لبناء مكتبة/خدمة أخرى**.
- **التكلفة/الحدود:**
  - البحث/التنزيل مجاني بحساب مجاني (مع حدود rate). بدون key: فقط endpoints وصفية محدودة.
  - التوليد/التحرير/التحريك/الصوت/الموسيقى = credits (1 credit = $0.01، تُشترى مرة بدون اشتراك؛ صالحة 12 شهراً من آخر شراء؛ فشل يعيد credits). أمثلة موثقة: trellis-2 image-to-3D = 5 credits، trellis-2-pro = 15، hunyuan-3d-3-1-pro = 90، tripo-* أعلى؛ text-to-3D يضيف تكلفة نموذج صورة؛ auto-rig/animate/remesh/retexture لها أسعار في `/tools`.
  - file tools (repair/reduce/compress/convert/normal map) **ليست** في API؛ تعمل في المتصفح أو محلياً بـ gltf-transform/Blender.
- **التكامل مع مشروعنا:**
  - مناسب جداً كـ"catalog/search backend" للـAsset Resolver في `video_engine` (مرحلة اكتشاف أصل، ليس تنفيذ render).
  - يعطي metadata مفيدة مباشرة للتخطيط: `size_m`, `tris`, `rigged`, `animated`, `face_parts`, `takes_animations`, `maps`, `up_axis/origin`.
  - يمكن استعمال MCP كأداة Agent خارجية؛ أو استدعاء REST مباشرة من adapter مستقبلاً (لكن نحتاج قرار سياسة مفاتيح/credits/ToS).
- **مخاطر/قيود:**
  - الاعتماد على خدمة خارجية للـgeneration/animate يخلق lock-in وتشغيلياً credit burn. لذلك نستخدمه أولاً للـ**اكتشاف والتحميل المجاني للأصول CC0**، ونؤجل endpoints المدفوعة إلا عند الحاجة.
  - شرط "no mirroring / no building another library" يعني لا نبني فهرساً كاملاً دائماً من بياناتهم؛ نخزن فقط ما نحتاجه لمشروع/أصل مختار مع attribution metadata.
  - جودة auto-rig/animate المولّدة يجب قياسها فعلياً (خاصة لحيوانات/شخصيات كرتونية).

### 2.2 Meshy — مصدر حركات حيوانات جاهزة (أولوية 1 لحالة الأرنب)

- **الموقع:** https://www.meshy.ai/animation-library  | **Rabbit:** https://www.meshy.ai/animation-library/quadruped/rabbit
- **ما الذي يقدمه فعلاً (مُتحقق):**
  - مكتبة 779 animation presets عبر 6 فئات/40 نوعاً (حسب الصفحة الرئيسية للمكتبة).
  - فئة Quadruped: **127 حركة** لحيوانات (Dog, Cat, Horse, Wolf, Fox, Rabbit, Deer, Fawn, Leopard, Cow, Sea Turtle).
  - **Rabbit = 10 حركات:** Alert Idle, Alert Look Around, Death, Idle, Jump 1, Jump 2, Jump 3, Lie Down, Run, Sniff with Head Down.
  - سير العمل: generate/upload model -> Auto Rig (humanoid/biped/quadruped/stylized) -> pick animation -> export FBX/GLB. يدّعي دعم export لقوالب Mixamo/UE5/Unity Humanoid لغير الـquadruped humanoid؛ وصفحة rabbit تقول: "FBX or GLB, on the quadruped skeleton Meshy rigged the animal with... Mixamo, UE5 and Unity Humanoid skeleton templates are for humanoid characters only".
- **الترخيص/التكلفة:**
  - صفحة المكتبة: "149 animations are included on every plan, including the free tier. The rest are marked Pro..." لكن صفحة Rabbit تحدد "Yes. All 10 Rabbit animations are free on every plan."
  - **التصدير التجاري:** "Animated exports follow your plan's license. Characters rigged and animated on Meshy Pro and above include commercial-use rights for games, films and client work; free-tier output is for personal and evaluation use." (مكرر في صفحات متعددة).
  - التسعير التفصيلي غير مستخرج بالكامل هنا؛ يجب مراجعته قبل اعتماد إنتاج ربحي.
- **التكامل مع مشروعنا:**
  - قيمة فورية لـ proof-of-concept: نحصل على حركة أرنب مرجعية/قابلة للاختبار بسرعة، ونفحص retarget إلى نموذج أرنب CC0.
  - مفيد كـ"motion donor" وليس كمحرك إنتاج نهائي.
- **مخاطر/قيود:**
  - القيد التجاري للخطة مهم جداً (لا نستخدم free-tier output في فيديو ربحي).
  - Quadruped لا يدعم Text-to-Animation/Video-to-Animation حسب صفحة Rabbit ("humanoid motion only; for a quadruped, start from the closest preset").
  - الاعتماد على منصة SaaS للتوليد/الrig يعني vendor dependency؛ نصدّر الأصل/الحركة ونخزن metadata المصدر.
  - يجب اختبار توافق skeleton بين Meshy-rigged animal و Blender/engine pipeline (bone names, scale, root motion, loop).

### 2.3 Blender Studio — مرجع الجودة وRigs السينمائية (أولوية 1)

- **الموقع:** https://studio.blender.org/  | **شخصيات:** https://studio.blender.org/characters/  | **أفلام:** https://studio.blender.org/films/  | **Remixing/License note:** https://studio.blender.org/remixing/
- **ما الذي يقدمه فعلاً:**
  - شخصيات قابلة للتحميل/الدراسة (Rain, Snow, Dog, Storm, Ellie, etc.)، بعضها مجاني صراحةً.
  - أمثلة موثقة:
    - **Rain v2/v3**: CC-BY، Blender 4.1، free download، rig UI (IK/FK, stretchy IK, face controls...)، "No add-ons required" scripts included. Credit مطلوب: `Rain Rig (CC) Blender Foundation | studio.blender.org`.
    - **Dog (Wing It)**: CC-BY، Blender 3.6، Credit: `Dog Rig (CC-BY) Blender Foundation | studio.blender.org`.
    - **Storm**: Blender 5.0+، مبني على CloudRig + facial shape-key/lattice/ribbon setup + pose library (مصدر خارجي press/blog). مناسب كمرجع تقني حديث.
  - أفلام/مشاريع مفتوحة مع production assets (حسب المشروع/الاشتراك): Spring, Sprite Fright, Wing It, Charge, Cosmos Laundromat, etc.
- **الترخيص:**
  - صفحة Remixing: "Blender Studio content is generally released under Creative Commons Attribution License (CC-BY), with copyright © Blender Foundation. Each asset published on the Blender Studio website is presented with a text snippet specifying the license."
  - **الاستنتاج:** CC-BY = استخدام تجاري ممكن **مع attribution**؛ وليس CC0. يجب فحص صفحة كل أصل بعينها (بعضها free، بعضها عبر subscription/Vault).
- **التكامل مع مشروعنا:**
  - الأفضل استخدامه كـ**مرجع تصميم/Rig/QC** وكمصدر شخصيات اختبار داخل Blender.
  - يمكن استخراج أنماط: naming, deformation, face rig layers, pose library, shot files, lighting setups.
  - مناسب جداً لاختبار adapter `blender` الموجود في `video_engine/adapters/blender.py` (الذي يستدعي Blender على .blend جاهز).
- **مخاطر/قيود:**
  - قيود إصدار Blender (Dog على 3.6، Rain 4.1، Storm 5.0) تعني تكلفة صيانة توافق.
  - CC-BY يفرض attribution (مقبول لكنه يجب تتبعه في metadata/credits).
  - ليست API للأصول؛ الوصول download-based/يدوي غالباً.

### 2.4 Quaternius — أساس عملي للأصول stylized + حركات بشرية (أولوية عالية)

- **الموقع:** https://quaternius.com/  | **License:** https://quaternius.com/license  | **UAL:** https://quaternius.com/packs/universalanimationlibrary.html
- **ما الذي يقدمه فعلاً:**
  - حزم شخصيات/حيوانات/مباني/طبيعة/props (Ultimate packs + modular). مناسب لعوالم متناسقة.
  - Universal Animation Library: **120+ animations**، humanoid rig متوافق UE/Godot/Unity، locomotion 8 اتجاهات، root motion/in-place variants، FBX/GLB/Blend source في النسخ المناسبة.
  - حزم مثل Animated Animal Pack وCute/Farm Animals توفر حيوانات (تحتاج تحقق لكل pack من حيث rig/animations المطلوبة).
- **الترخيص (مُتحقق):**
  - QAL v1.0 (Last updated 8/28/2026): "You can use these assets... in personal, educational, and commercial games and other projects, with no credit required. You just can't resell or redistribute the assets themselves as assets."
  - يسمح بالتعديل/الدمج في Product/البيع التجاري للمنتج؛ يمنع إعادة بيع/إعادة توزيع الأصول نفسها كـasset pack/standalone حتى لو معدلة. لا claim ملكية كاذب.
  - ترخيص دائم للأصول التي تم الحصول عليها تحت النسخة السارية وقت الحصول.
- **التكامل:**
  - مرشح ممتاز لمكتبة "baseline stylized" (حيوانات/بيئات/props) + مكتبة حركات بشرية أولية.
  - سهل الاستيراد إلى Blender/three.js/game engines عبر GLB/FBX.
- **مخاطر/قيود:**
  - بعض الملفات/الـsource قد تكون خلف Patreon/Source tier (مثلاً UAL source على itch paid tier). الخطة المجانية كافية لكثير من الاستخدام.
  - جودة حركات الحيوانات ليست بمستوى cinematic mocap؛ تحتاج polish.

### 2.5 Mixamo — حركة بشرية سريعة (مكمل، ليس أساس حيواني)

- **الموقع/FAQ:** https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html
- **مُتحقق:**
  - مجاني بحساب Adobe ID، بدون اشتراك CC. غير متاح لـ Enterprise/Federated IDs وبعض مناطق (China web services note).
  - "use both characters and animations royalty free for personal, commercial, and non-profit projects" بما يشمل films/games/3D print/graphic art.
  - **قيود مهمة:** auto-rigger وanimation libraries للبشر bipedal humanoids فقط. لا حيوانات/مركبات/أشياء. يخزن آخر character فقط.
- **دورنا:** مصدر ضخم للحركة البشرية/retarget seed، لكنه لا يحل الأرنب/الدب/الحيوانات.

### 2.6 Poly Haven + ambientCG — أساس المواد/الإضاءة/الأصول الواقعية (CC0)

- **Poly Haven:** https://polyhaven.com/license
  - جميع HDRIs/textures/models CC0 (Public Domain equivalent). استخدام تجاري، لا attribution مطلوب، يسمح بإعادة التوزيع.
  - لا زحف/scrape للـAPI بدون إذن (ToS/API terms). يجب احترام API terms عند الأتمتة.
- **ambientCG:** https://docs.ambientcg.com/license/
  - CC0 1.0 لكل الأصول. استخدام تجاري مسموح. attribution اختياري.
- **دورنا:** المصدر الافتراضي للـPBR textures + HDRIs + بعض models الواقعية. مناسب جداً لمحركنا الحالي (الذي يدعم PBR-like materials في raster path).

### 2.7 MakeHuman / MB-Lab — بشر قابل للتخصيص

- **MakeHuman:** https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md
  - الكود AGPL. الأصول المجمّعة CC0. المخرجات (exports/renders/screenshots/MHX2/FBX/OBJ/DAE...) يعتبرها المشروع ملك المستخدم (لا claim).
  - مهم: أصول طرف ثالث محملة من مجتمع/مستودعات خارجية قد تحمل تراخيص مختلفة.
- **MB-Lab:** add-on Blender لتوليد بشر (يحتاج تحقق نسخة/ترخيص ملف محدد عند الاختيار). بديل عملي داخل Blender.
- **دورنا:** إنشاء بشر baseline قابلين للتعديل ثم Rig/retarget في Blender.

### 2.8 FreeMoCap + Rokoko — توسيع مكتبة الحركة (خصوصاً بشر)

- **FreeMoCap:** https://freemocap.org / docs
  - مجاني ومفتوح المصدر (AGPL مذكور في نتائج/مستودع). يعمل بكاميرات ويب/هواتف/GoPros؛ calibration بـ ChArUco؛ يعالج محلياً.
  - مخرجات: CSV/NumPy/Blender scene وذكر FBX/BVH في وثائق/موقع (بحسب الصفحة). مناسب للبحث/النمذجة الأولية والحركة البشرية.
  - قيود: ليس real-time production mocap، يحتاج إعداد كاميرات، occlusion، دقة أقل من marker-based.
- **Rokoko Vision (Rokoko Create):** https://www.rokoko.com/products/vision
  - Free: 30s video processing/month. Basic: $10/mo سنوي (أو $12 شهري) = 600s/month. Export FBX/BVH عبر Rokoko Studio.
  - يدعم upload video -> mocap -> edit in Studio -> export. لا finger tracking عند الإطلاق؛ webcam/dual-cam أزيلتا.
  - مفيد لالتقاط حركة بشرية سريعة من فيديو مرجعي.
- **دورنا:** pipeline لالتقاط "تمثيل بشري" وتحويله لحركة قابلة للتنظيف/retarget. ليس حلاً جاهزاً لحركة أرنب رباعي.

### 2.9 Gobkit — حزم CC0 صغيرة قابلة للتجربة السريعة

- **الموقع:** https://gobkit.com/freebies
- **مُتحقق:** صفحة freebies تعرض 453 نموذجاً/حزم CC0 (حسب title/وصف الصفحة) بصيغة GLB، تشمل حيوانات/شخصيات/طبيعة. تنزيل مباشر ZIP.
- **قيمة:** مفيدة للنماذج الأولية واختبار importer/retarget بسبب بساطة الـlow-poly.
- **قيد:** أسلوب بصري بسيط؛ قد لا يصلح للـcinematic final look.

### 2.10 مصادر توليد/إنشاء أصول (fallback)

- **Hunyuan3D-2.1 (Tencent):** https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1
  - مشروع مهم image-to-3D / texture generation. مفتوح المصدر/أوزان (راجع ترخيص المستودع بدقة قبل دمج تجاري). يحتاج GPU وإعداد.
  - مناسب كمسار بحث/توريد عندما الأصل غير موجود، لكن المخرج يحتاج cleanup/retopo/rigging.
- **TripoSR:** https://github.com/VAST-AI-Research/TripoSR
  - image-to-3D سريع مفتوح المصدر (تحقق الرخصة: تاريخياً MIT في releases المبكرة، لكن تحقق الملف الحالي عند الاستخدام). جيد للنماذج الأولية/props.
- **3D Valley generation:** image-to-3D/text-to-3D/retexture/remesh عبر credits؛ عملي كخدمة fallback وليس كخيار مجاني دائم.

### 2.11 مصادر/أسواق كبيرة (تحتاج فلترة ترخيص لكل أصل)

- **Sketchfab:** تنزيل عبر Download API حسب ترخيص كل موديل (CC0/CC-BY/CC-BY-NC...). مناسب للاكتشاف، خطر ترخيصي إذا لم يُفرض فلتر.
- **Fab (Epic):** سوق ضخم (مجاني/مدفوع). مفيد للأصول عالية الجودة، لكن الترخيص/السعر/التوافق يختلف لكل أصل.
- **CGTrader/TurboSquid:** مدفوع غالباً؛ خيار شراء عند عدم وجود بديل.
- **OpenGameArt / itch.io:** مفيد لكن جودة/تراخيص متفاوتة جداً.

---

## 3) مطابقة المصادر مع متطلبات مشروعنا (الفجوات)

### ما الذي نغطيه الآن بسهولة
- أصول CC0 للبيئة/الخامات/HDRI: Poly Haven, ambientCG, 3D Valley.
- أصول stylized متناسقة: Quaternius, KayKit, Kenney, Gobkit.
- حركات بشرية: Mixamo + Quaternius UAL.
- حركات أرنب preset: Meshy (10).
- مرجع Rigs سينمائية: Blender Studio.

### الفجوات الحرجة (لا يغطيها "تنزيل موديل")
1. **Retarget حيوان رباعي بين هياكل مختلفة** (Meshy rig ↔ Blender Rigify/custom rig ↔ engine). 
2. **Face rig / lip-sync / تعابير** للشخصيات الكرتونية (خاصة الأرنب/الدب). Blender Studio يوفر أمثلة، لكن ليس pipeline تلقائي.
3. **تفاعل فيزياء/تلامس** (قدم-أرض، حمل، فتح باب) — غير موجود حالياً في `video_engine` (والقدرات مسجلة unavailable).
4. **توحيد الشكل الفني** (stylization/material/lighting) عبر مصادر متعددة.
5. **ترخيص/ provenance tracking** لكل أصل/حركة/صوت (مصدر، ترخيص، تاريخ، قيود تجارية، ملف المصدر).
6. **تكلفة/اعتماد خدمات** (Meshy commercial export, 3D Valley credits, Rokoko quotas).

---

## 4) ملاءمة الحالة الحالية للمستودع (مهم)

قراءة سريعة للمستودع (`/home/user/b`) تظهر:

- `video_engine/` موجود كـ runtime حتمي: `ARCHITECTURE.md` يوضح أن الـAI director يخرج خطة JSON ويتم التحقق منها ثم تنفيذ adapters؛ لا shell من الموديل.
- القدرات المصرح بها حالياً (حسب `README.md`/`capabilities.py`): plan validation وmedia encode/inspect حقيقيان؛ Blender/Chromium renderers مكتشفان لكن قد لا يكونان runnable في كل بيئة؛ character animation/facial/lipsync/camera choreography/mechanical simulation/speech/music/semantic review غير متاحة.
- `video_engine/three_d/` يعطي raster CPU + Mitsuba backend لمشاهد 3D مؤلفة (procedural geometry)، لكنه **لا يدعم skinned meshes/rigs/textures/character animation**.
- `video_engine/adapters/blender.py` موجود لكن دوره render لملف `.blend` مؤلف (ليس مولد مشهد من نص).

**الاستنتاج:** المصادر الخارجية مفيدة جداً كـasset/motion library، لكن إدماجها يتطلب طبقة جديدة واضحة لاحقاً: `asset catalog + provenance + import/normalize + rig/retarget + render adapter`، بدون الادعاء بأن وجود الأصل = مشهد سينمائي جاهز.

---

## 5) قرار الاستخدام المبدئي (Policy مقترحة)

### يُعتمد الآن (بدون مخاطرة ترخيص عالية)
- Poly Haven (CC0) — HDRI/textures/models.
- ambientCG (CC0) — PBR materials.
- Quaternius assets/animations التي نملكها تحت QAL (وتوثيق النسخة/التاريخ).
- MakeHuman bundled assets/outputs (مع فصل أي أصول طرف ثالث).
- Gobkit freebies CC0 (للنماذج الأولية).

### يُعتمد مع شروط تتبع
- Blender Studio assets (CC-BY): لازم attribution في credits/metadata.
- Mixamo: بشر فقط؛ حفظ الأصل محلياً فور التوليد (لا history)؛ تتبع Adobe ID/account constraints.
- 3D Valley library: CC0 assets OK؛ لا mirroring؛ عند عرض نتائج عبر API لمستخدمين يجب نسب "3D Valley" حسب شروطهم.

### يُستخدم كخدمة مدفوعة/مقيدة (قرار مشروع/ميزانية)
- Meshy: استخدام تجاري للمخرجات يتطلب Pro+ (تحقق السعر الحالي). مناسب للاختبار/حركة أرنب.
- Rokoko Basic: quota 600s/month.
- 3D Valley generation/rig/animate: credits.
- Fab/marketplaces: per-asset license.

### لا يُعتمد كبنية وحيدة
- أي مصدر SaaS وحده لا يكون نقطة فشل وحيدة. يجب قابلية الاستبدال: تصدير FBX/GLB/Blend + حفظ source/provenance.

---

## 6) خطة اختبار عملية (بدون كتابة كود)

### Spike A — الأرنب (أهم اختبار)
1. اختيار نموذج أرنب CC0/QAL (Quaternius/Gobkit/3D Valley catalog) + نموذج بيئة بسيطة (Poly Haven/Quaternius).
2. اختبار 3 حركات من Meshy rabbit على نموذج Meshy-rigged: Idle, Jump/Run, Sniff.
3. استيراد FBX/GLB إلى Blender؛ قياس: scale, orientation, root motion, foot contact, loop, bone naming.
4. محاولة نقل نفس الحركة إلى نموذج أرنب مختلف (retarget) — تسجيل النجاح/الفشل.
5. Render لقطة 5-8 ثوانٍ في Blender وإجراء QC بصري يدوي.

**مخرجات مطلوبة:** جدول توافق + ملف `.blend`/لقطة مرجعية + قائمة عيوب deformation.

### Spike B — Blender Studio production reference
1. تنزيل Rain (free CC-BY, Blender 4.1) وتشغيل pose/face controls.
2. فحص Dog (Blender 3.6) كمرجع quadruped/stylized body acting.
3. تسجيل ما الذي يمكن نسخه كنمط: rig layers, facial controls, camera staging, render settings.

### Spike C — 3D Valley Agent integration feasibility
1. اختبار MCP من عميل MCP (بحث `rabbit`, `bear`, `forest`, rigged, max_tris).
2. اختبار `get_asset` لمعرفات مختارة وفحص import notes/credit line.
3. تقييم حدود ToS: هل يكفي caching per-project asset metadata؟ (نعم على الأرجح، بدون mirroring كامل).
4. تقييم credits فقط كخيار fallback (image-to-3d/retexture/auto-rig).

### Spike D — Human motion extension
1. أخذ motion clip من Mixamo أو Quaternius UAL.
2. التقاط 10-20 ثانية بحركة بشرية عبر FreeMoCap أو Rokoko (حساب free).
3. Retarget إلى شخصية MakeHuman/Blender Studio.
4. قياس cleanup effort.

### معايير القبول للـSpike
- أصل واحد على الأقل لكل فئة (حيوان، شخصية، بيئة، خامة، حركة) تم استيراده بنجاح.
- لقطة واحدة قابلة للرندر بمشهد مؤلف (ليس screenshot لموقع).
- لكل أصل سجل provenance: source URL، license، commercial allowed? attribution required? export format, date checked.
- لا اعتماد على أصل/خدمة بلا بديل مُوثق.

---

## 7) قائمة تحقق provenance (يجب إرفاقها لكل أصل يدخل المكتبة)

```yaml
asset_id: ""
name: ""
source: ""           # 3D Valley / Quaternius / Blender Studio / Meshy / ...
source_url: ""
license: ""          # CC0 / CC-BY / QAL / Meshy-plan / ...
commercial_use: ""   # yes / yes-with-plan / no
attribution_required: "" # yes/no
attribution_text: ""
redistribution_allowed: "" # asset-only? product-only?
format: []           # glb/fbx/blend/...
rigged: null
animated: null
face_rig: null
scale_m: null
up_axis: ""
origin: ""
triangles: null
textures_maps: []
date_checked: "2026-12-12"
notes: ""
```

---

## 8) التوصية النهائية (قبل أي بناء)

- **ابدأ بمكتبة أصول/حركة مرجعية، لا بمولد شخصيات من الصفر.**
- **أول stack عملي للاختبار:** Blender Studio (مرجع جودة) + Quaternius/Poly Haven/ambientCG (أصول CC0/QAL) + Meshy Rabbit presets (حركة أولية) + 3D Valley MCP (بحث/جلب أصول آلي).
- **لا تبرمج محرك شخصية/حركة الآن.** أولاً أثبت أن مسار "أصل -> Rig -> حركة -> لقطة -> QC" يعمل فعلياً على الأرنب/الدب.
- **أي أصل يدخل الإنتاج يجب أن يحمل provenance واضحاً** (ترخيص + مصدر + تاريخ + قيود تجارية).
- **اعتبر الخدمات المدفوعة (Meshy/3D Valley generation/Rokoko) مسرّعات قابلة للاستبدال**، وليس البنية الأساسية.

## مصادر التحقق (روابط مباشرة)

- 3D Valley: https://3dvalley.com/ | https://3dvalley.com/library | https://3dvalley.com/mcp-server | https://3dvalley.com/docs/api
- Meshy Rabbit: https://www.meshy.ai/animation-library/quadruped/rabbit | https://www.meshy.ai/animation-library/quadruped | https://www.meshy.ai/animation-library
- Blender Studio: https://studio.blender.org/characters/ | https://studio.blender.org/characters/rain/v2/ | https://studio.blender.org/characters/dog/v1/ | https://studio.blender.org/remixing/
- Quaternius: https://quaternius.com/license | https://quaternius.com/packs/universalanimationlibrary.html
- Mixamo FAQ: https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html
- Poly Haven license: https://polyhaven.com/license
- ambientCG license: https://docs.ambientcg.com/license/
- MakeHuman license: https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md
- FreeMoCap: https://freemocap.org/ | https://docs.freemocap.org/documentation/
- Rokoko Vision: https://www.rokoko.com/products/vision
- Gobkit freebies: https://gobkit.com/freebies
- Hunyuan3D-2.1: https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1
- TripoSR: https://github.com/VAST-AI-Research/TripoSR
