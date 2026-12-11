# Technical Rendering Verification — Three.js / Chromium / WebGL

**التاريخ:** 2026-10-14 · **الحالة: ✅ ناجح — كل فحوص القبول خضراء بمخرجات فعلية**

## البيئة الفعلية (مقاسة، لا مفترضة)
- Chromium **153.0.8010.0** عبر `@sparticuz/chromium` + `puppeteer-core` (Node v22).
- WebGL: **WebGL 2.0 (OpenGL ES 3.0 Chromium)** — معالج **ANGLE / SwiftShader (برمجي، بلا GPU)**.
- ملاحظة بيئة صادقة: ثنائي Chromium كان يفتقد `libnss3 / libnssutil3 / libnspr4` في الـ sandbox؛ جُلبت نسخ x86-64 حقيقية من بناء Firefox-family (foxhound) وشُغّلت عبر `LD_LIBRARY_PATH=/tmp/deblibs` — بعدها `ldd` أظهر **0 مكتبات مفقودة** و`chromium --version` عمل.

## مشهد الاختبار (`test.html` — نسخة محفوظة بجانب هذا التقرير)
| العنصر المطلوب | التنفيذ | التحقق |
|---|---|---|
| Perspective camera | `PerspectiveCamera(42°, 16:9)` + حركة جانبية و`lookAt` | منظور ظاهر على الـ plane والمكعب |
| Textured plane | `PlaneGeometry` بخامة `capitol.jpg` الحقيقية (1.5MB) و`MeshStandardMaterial` | الصورة ظاهرة بمنظور في الفريمات 0–29 |
| Directional light | `DirectionalLight 2.4` + Ambient 0.55 | أوجه المكعب بتظليل متدرج متمايز |
| Rotating 3D cube | `BoxGeometry` ذهبي معدني، دوران على 3 محاور + bob | وضعية مختلفة في كل فريم |
| Transparent SVG overlay | SVG شفاف (قوس أحمر متحرك + مخطط خطي + نص) | ظاهر أعلى اليمين، القوس يُرسم تدريجياً |
| Custom web font | `@font-face` ‏Inter Variable محلي عبر `document.fonts.ready` | `fontLoaded: true` والنص بصرياً بخط Inter |
| Animated text reveal | كلمات «EVERY WORD SYNCED TO THE VOICE» تظهر كلمةً كاملة كل 4 فريمات | فريم 0: لا كلمات · فريم 15: 4 كلمات · فريم 29: الجملة كاملة |

## المخرجات والقياسات
- **30 فريم PNG**‏ (`frames/f000–f029.png`)، كلها **1920×1080**، فُكّت كلها بنجاح بـ pngjs.
- **30/30 فريم فريد** (MD5 مختلف لكل فريم) — الحركة حقيقية، لا فريمات مكررة.
- لا فريم فارغ/تالف: أدنى انحراف معياري للبكسلات **47.8**، وأدنى ألوان معيّنة **5000** لكل فريم.
- **MP4**‏ (`threejs_test.mp4`): ‏H.264 · ‏1920×1080 · ‏30fps · **30 فريم = 1.00 ثانية بالضبط** (تحقق عدّ فريمات FFmpeg: `frame=30`).
- الزمن الكلي (إقلاع + تحميل + 30 فريم): **10.66 ثانية**.
- متوسط زمن الفريم (رندر + انتظار RAF + التقاط): **341.4ms**.
- ذروة الذاكرة (مجموع RSS لشجرة Node+Chromium، عيّنات كل 100ms): **≈ 499.6MB**.

## ملاحظات صادقة
- علم `textureLoaded` ظهر `false` في أول تشغيل بسبب خلل في أداة القياس نفسها (إسناد `tex.onLoad` بعد بدء التحميل)؛ صُحّح بتمرير callback إلى `TextureLoader.load()`، والتشغيل النهائي `textureLoaded: true` — والخامة ظاهرة بصرياً أصلاً في كل الفريمات.
- الرندر برمجي (SwiftShader) بلا GPU: ‏0.34s/فريم عند 1080p. لفيلم 336 ثانية @30fps ‏(10,080 فريم) يعني ≈ 57 دقيقة رندر خام كحدّ أعلى تقديري — مجدٍ عملياً، ويشمل زمن التقاط اللقطات.
- لا حاجة لاختبار fallback‏ Canvas 2D — WebGL عمل.

## الملفات
- `threejs_test.mp4` — فيديو الثانية الواحدة
- `frames/` — الفريمات الثلاثون
- `report.json` — أرقام التشغيل النهائي الخام
- `test.html` / `render.mjs` — مصدر مشهد الاختبار وسكربت الرندر (قابل لإعادة التشغيل)
