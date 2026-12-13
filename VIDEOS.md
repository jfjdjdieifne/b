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
