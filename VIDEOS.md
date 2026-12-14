# الفيديوهات — Watch the films

كل مقطع هنا أُنتج على هذا الفرع بمحرّكات هذا المستودع، وكل رقم فيه مقيس على الجهاز (2 vCPU، بلا GPU).
اضغط على اسم الملف داخل GitHub فيُشغَّل المشغّل مباشرة — أو نزّل الملف من رابط `raw`.

> ملاحظة: رفع أصول الإصدارات (release assets) محجوب من بيئة التشغيل هذه
> (`uploads.github.com` غير متاح)، لذلك الأفلام موضوعة داخل المستودع نفسه.

## 1. مقدمة بابلو إسكوبار — ثلاث لغات بصرية، بصوت عربي (30.2 ثانية)

| الفيلم | المدة | الحجم | ما يثبته |
|---|---|---|---|
| [`escobar_vo_vox.mp4`](out/escobar_vo_vox.mp4) | 30.2 s | 2.7 MB | لوح أدلة ورقي: دبوس ولاصق وختم، ومسار ينمو من رأس قلم |
| [`escobar_vo_talkcraft.mp4`](out/escobar_vo_talkcraft.mp4) | 30.2 s | 1.2 MB | كروت حركة: نقطة → خط 45° → لافتة، بترتيب صارم ودون تداخل |
| [`escobar_vo_studio.mp4`](out/escobar_vo_studio.mp4) | 30.2 s | 2.2 MB | نمط استوديو هادئ: فكرة واحدة لكل ضربة، أسهم صغيرة |
| [`escobar_combined.mp4`](out/escobar_combined.mp4) | 24.3 s | 1.4 MB | دمج الثلاثة بانتقالات مُقاسة: `zoom` ثم `cut` لتفادي تكرار الحيلة |

التعليق العربي قاد الساعة: الضربات الخمس 6.24 / 6.56 / 7.28 / 6.00 / 4.12 ث = 30.2 ث،
والشبكة البصرية شُدَّت على حدودها (`examples/scenes/vo_escobar.py`).
سجلّ الوصلات المدمجة: [`escobar_combined.json`](out/escobar_combined.json).

نسخ صامتة من نفس المقدمات (بلا صوت): [`vox`](out/escobar_intro_vox.mp4) ·
[`talkcraft`](out/escobar_intro_talkcraft.mp4) · [`studio`](out/escobar_intro_studio.mp4).

## 2. المحرّك ثلاثي الأبعاد

| الفيلم | المدة | الحجم | ما يثبته |
|---|---|---|---|
| [`backbone_shot.mp4`](out/backbone_shot.mp4) | 6.0 s | 0.8 MB | مُرسِّم نقطي أصلي: ظلال، ضباب، عمق ميدان، هندسة مؤلَّفة لا مكعبات |
| [`backbone_mitsuba.mp4`](out/backbone_mitsuba.mp4) | 3.0 s | 0.8 MB | **نفس ملف المشهد** يُرسم بمحرّك تتبّع مسار (Mitsuba 3.9.1، `scalar_rgb`) |

## 3. محرّك الوصلات (المونتاج)

| الفيلم | المدة | الحجم | ما يثبته |
|---|---|---|---|
| [`edit_demo.mp4`](out/edit_demo.mp4) | 5.8 s | 0.5 MB | قرارا وصل مُشتقّان بالقياس: `cut` لأن الإطارين متّصلان، و`match_shape` لأن الموضوع واحد |

السجلّ: [`edit_demo.json`](out/edit_demo.json).

---

## Raw download links

Replace `/blob/` with `/raw/` in any link above, for example:

```
https://github.com/jfjdjdieifne/b/raw/arena/3dc01639-b/out/escobar_vo_vox.mp4
```

## What is honestly missing

لا موسيقى ولا مؤثرات صوتية، ولا ترجمة، ولا أرشيف حقيقي (صورة واحدة بأسلوب أرشيفي وكل ما عداها مرسوم)،
ولا خرائط جغرافية دقيقة. الدقة 640×360 للمراجعة لا للتسليم.

## تمريرة ثالثة — `escobar_third.mp4` (أحدث نسخة، 30.208 ثانية)

بعد الملاحظة إن النسخة الأولى «سلايد شو»، أعدتُ تركيب اللوحة كليًا:

- الكادر يتكوّن بحساب **إحداثيات الشاشة** لا العين: كل لقطة تعلن كاميرتها، ويُحوَّل
  `place(fx, fy)` إلى إحداثيات العالم، فما في عنصر يطلع بره القصّة (كان هذا سبب النص المقطوع).
- خلفية فوتوغرافية مموّهة (blur 12، gain 0.30) + ورق كرتون منقّش، بدل لون مسطّح.
- خمس لقطات، كل وحدة إلها عنصر مهيمن 40–80% من الكادر، والكاميرا تتحرّك
  (zoom 1.20 → 1.24 مع بارالاكس) بدل ما تقف.
- خيوط حمراء بين الدبابيس، أشرطة رقابة سوداء على الأرقام، وختم `FORBES LIST`.
- ٣ أوراق نقد مروَّحة (duotone دافئ) + غلاف `Press & Sun-Bulletin` حقيقي من الأرشيف.
- طبعة نهائية على كل فريم: حبيبات (σ=4)، فينييت 0.30، وانزياح قناة أحمر/سماوي 1px
  حتى ما يبانش الفيديو كأنه رسم متجهي.

الملف: [`out/escobar_third.mp4`](out/escobar_third.mp4) — 640×360، 24fps، 21.1MB،
H.264 + AAC، صوت التعليق من `out/vo/escobar_vo.m4a`.
السكربت: [`examples/scenes/build_escobar_third.py`](examples/scenes/build_escobar_third.py)
(`--preview` يطلّع شبكة 20 فريم في ١١ ثانية، `--render` يعمل الفيلم في ٣:٢٦).

**الصدق:** هذا لا يزال motion design بستايل لوحة الأدلة، مش منتج «ريبو» جاهز —
براوزر headless مش متاح في البيئة، فـ talkcraft/explainroo مش قادرين يشتغلوا متل ما انكتبوا.

## `escobar_reels.mp4` — محرك `vox-styled-reels` نفسه (31.2 ثانية)

الريبو `htlin222/vox-styled-reels` هو مشروع Remotion، وRemotion بدها Chromium ما في
سبيل لتحميله هنا (كل مصادر المتصفحات ترجع `000`). فبدل ما أخترع شكل، نقلت **نظام
التصميم الحقيقي** من `remotion/theme.defaults.ts` والشاشات `PaperTexture`,
`GrainOverlay`, `Vignette`, `GridBackground`, `MarkerText`, `Outro`:

- ألوان `#F5F2E8 / #111 / #C8302A / #E8C018 / #1E3878`، ومقاسات 72/56/48.
- موقع العنوان 120، صندوق الجواب الأصفر مثبّت على 400 مع ظلّي «سوء التسجيل»
  (أحمر +8، أزرق −8)، شريط التفاصيل 660.
- ورق 0.06 multiply (fractal noise 0.012/0.02، 4 octaves)، حبيبات 0.06 overlay
  تغلي كل 1/10 ثانية، فينييت 0.18 من 48%، شبكة نقاط 40px باحتمال 45%.
- خط الماركر: 9 قطع، تذبذب 2.4px، تقوّس 3، تجاوز 3%، سماكة 7.
- دفع كاميرا 1.015 على كل الفيلم، ونقاط تقدّم + عدّاد `01 / 05`.
- مؤثرات الريبو نفسها: `Tink.m4a`, `Pop.m4a`, و`bg_music.mp3` (نسخة في `assets/voxreels_sfx/`).

الديك مكتوب بصيغة `cards/*.json` تبعهم: [`examples/cards/escobar_ar.json`](examples/cards/escobar_ar.json).

الملف: [`out/escobar_reels.mp4`](out/escobar_reels.mp4) — 31.233 ثانية، 937 فريم، 30fps،
1280×720، H.264 + AAC. السكربت: [`examples/scenes/build_escobar_reels.py`](examples/scenes/build_escobar_reels.py).

**اللي مش من الريبو:** الرسم بـ Pillow مش React، وتوقيت الكاراوكه موزّع على طول
المقطع بحساب الحروف (مش من ASR)، والدقة 720p. تفاصيل كاملة في
[`docs/VOXSTYLED_REELS_PORT_2026-12-13.md`](docs/VOXSTYLED_REELS_PORT_2026-12-13.md).

## `escobar_words.mp4` — محرك «الكلمة المقفولة» (31.4 ثانية) — على درايف برضه

كل كلمة منطوقة إلها لحظة على الشاشة: الجملة تُكتب كلمة كلمة على وقتها، خط الماركر
يتسحّب تحت كلمات الأرقام، والكائن (رقم بيعدّ، شبكة خرائط بدبابيس، سكة زمن بنقط،
بورتريه) بيتحرك على نفس الساعة. شريط الحوار فوق بيولّع كل كلمة وقت نطقها.

- التوقيت مش من ASR (كل مستضيفات الموديلات مسدودة): مُستنتج من طاقة الصوت —
  أولوية مقاطع لفظية + سناب لأقرب هبوط طاقة خلال ±160ms، بثقة معلنة
  (0.439 / 0.486 / 0.189 / 0.366 / 0.433).
- 943 فريم، 30fps، 1280×720، رندر 127.3 ثانية، 23MB.
- `python3 examples/scenes/build_escobar_words.py --script my.json --render`
  بيشتغل مع أي نص تاني (المحرك ما بيعرف إسكوبار).

الفيلم: [`out/escobar_words.mp4`](out/escobar_words.mp4) ·
درايف: https://drive.google.com/file/d/1xv7RT2NtbkSQE64iE5_FE3ZG0AxzdPGj/view
التفاصيل: [`docs/WORD_LOCK_ENGINE_2026-12-13.md`](docs/WORD_LOCK_ENGINE_2026-12-13.md)

## `escobar_pptx.mp4` + `escobar_deck.pptx` — نسخة بوربوينت (31.5 ثانية)

الملف الأصلي هو **ديك بوربوينت حقيقي** (11 سلايد، 16:9، إنشات بوربوينت، ملاحظات
المتحدث، ووقت تقدّم تلقائي لكل سلايد)، والفيلم هو نفس الديك مرسوم 96 بكسل/إنش
(1280×720 بالضبط) مع دخول العنوان حرفًا حرفًا وانتقال Push.

- سلايدات: عنوان · 01 المال (7) · 01 المال · 02 الطريق (15) · 02 الطريق · 03 السلطة
  (100) · 03 السلطة · 04 الحرب (25,000) · 04 الحرب · 05 النهاية · 05 النهاية.
- خطوط: Noto Kufi Arabic للعربي، Oswald للأرقام؛ كحلي/كريمي/ذهبي.
- درايف (عام):
  فيلم: https://drive.google.com/file/d/1mvl55la4hZICvgLGrMCfro3sRa9QoM6G/view
  ديك: https://docs.google.com/presentation/d/1aTq14DiVP2aJea20LZ45veHPKRR1jLE2/edit

**بصراحة:** ما في LibreOffice ولا PowerPoint هون، فالفيديو مرسوم من هندسة الديك نفسها
مش تصدير بوربوينت. لو بدك انتقالات بوربوينت الأصلية: افتح الـ pptx واعمل
Export → Create a Video.

