# DIRECTING RULEBOOK v1.5 — من السكربت للمشهد (قواعد عامة، مو قوالب)

> ## ⛔ قانون أعلى من هالملف: `EXPLAINER_VISUAL_SYSTEM.md`
> أي فيديو شرحي أو وثائقي، حتى لو "pure explainer" بلا أرشيف، لازم يلتزم بأرضية الغنى البصري، والألوان اللي إلها معنى، ومواصفات الخريطة، وقاعدة "كل فعل منطوق إله فعل بصري"، والعناوين اللي بتشرح حالها، وقواعد الكاميرا. قبل التسليم لازم يمرق من `quality_gate.py`.
> **v1.2 (2026-10-16):** انضاف بعد ما المستخدم رفض WWI intro v1 (وكيل تاني) لأنه ممل وباهت و"باوربوينت". المثال المرجعي الصح: `engine/ww1_intro_v2.py`.
> **قاعدة مهمة:** "بدون أرشيف" معناه نرسم أكتر، مش نتحفّظ أكتر. ممنوع نمنع الأسهم والأيقونات "احتياطاً".
> الهدف: تعطيني **سكربت بس** ← أنا بقسّمو لـ beats، بصنّف كل جملة، وبطلّع المشهد والانتقال والنص والصوت بدون ما تشرحلي.
> كل قاعدة إلها **مصدر** (فيديو + توقيت شفتو بعيني). القواعد بتتحدّث بعد كل فيديو بندرسو.
> نسخة: v1 — مبنية على: Vaping (MagnatesMedia). الجاي: PayPal، Crypto، Apple، AI، Saudi، WW2 ×2، Dubai.

---

## 0. خوارزمية الإخراج (كل مرة بتعطيني سكربت)
1. **قسّم السكربت لـ beats**: beat = جملة أو نص جملة إلها فكرة وحدة. (Vaping بالمتوسط beat = 2–6 ث.)
2. **صنّف كل beat** حسب نوعو (الجدول 1) ← هيك بيطلع **نوع المشهد**.
3. **حدّد طاقة الـ beat** (0–3): 0 = سياق هادي، 1 = سرد، 2 = كشف أو رقم، 3 = صدمة أو ذروة.
4. **اختار الانتقال** حسب الفرق بالطاقة والفرق بالمزاج اللوني (الجدول 3).
5. **قرّر النص يلي على الشاشة**: بس الكلمات يلي لازم «تنحفر» بالراس (رقم، سنة، اسم، اقتباس، مفارقة). باقي التعليق بيضل صوت بس.
6. **وزّع الألوان**: كل فصل إلو حرارة لونية بتتغيّر مع القصة (الجدول 4).
7. **ركّب الإيقاع**: الافتتاحية والذروات بيتسارعوا، والسرد بيتنفّس، وقبل كل فصل أسود وصمت.
8. **الصوت تحت الصورة**: ضربة (hit) مع القطع الحاد، صوت هوا (whoosh) مع مسحة الدخان، riser قبل الكشف، **صمت حقيقي** بالفواصل. المؤثرات أوطى من الموسيقى بـ 6–8 dB، والصوت بيضل يقود.

---

## 1. نوع الـ beat ← نوع المشهد
| نوع الجملة بالسكربت | المشهد | مثال من الفيديو (المصدر) |
|---|---|---|
| **ادعاء إعلامي أو حدث عام** («the FDA calls it an epidemic») | لقطة دليل: عنوان مقال مقصوص، مذيع أخبار، شريط أخبار، تغريدة | Vaping 0:00–0:07، 0:26 |
| **اقتباس من شخص** | لقطة ماكرو أو B-roll ورا **كلام الاقتباس كبير ومكثّف بالنص، كتلة كتلة** | Vaping 0:11–0:13 «IT'S NOT / FORMER SMOKERS» |
| **رقم أو تغيّر قيمة** («plummeted 95%») | رسم بياني بينرسم + عدّاد ضخم بيمشي مع الخط | Vaping 1:01–1:05 |
| **مبلغ مصاري** | الرقم ضخم ثلاثي الأبعاد جوّا المشهد (فوق رزم مصاري) | Vaping 19:10 «$12.8 BILLION» |
| **تاريخ أو بداية حقبة** | ختم سنة ضخم بتدرّج (برتقالي لأحمر) فوق صورة المكان | Vaping 1:51 «2004»، 18:56 «DECEMBER 2018» |
| **انتشار أو عدوى أو توسّع جغرافي** | خريطة + نقاط حمرا بتتكاثر من مركز / خطوط مسار | Vaping 0:20 (أمريكا)، 12:42 |
| **تعريف بشخص** | الشخص مقصوص قدام خلفية بترمز لعالمو + دفشة بطيئة لجوّا، وبعدها اسمو ضخم بالأبيض | Vaping 1:21–1:31، 9:04 «RICHARD MUMBY» |
| **حكم أو تقييم سلبي ع شخص** | الاسم بالأبيض ← بينقلب لعبارة بالأحمر بنفس المكان | Vaping 9:10 «HORRIBLY WRONG» |
| **سخرية من تصريح رسمي** | نص التصريح سطر سطر + **كلمة بين قوسين** بلون مضاد | Vaping 1:07 «OF [THEIR] PRODUCTS» |
| **منع أو فشل أو رفض** | رمز بيضرب ع الشاشة: علامة منع، X حمرا بتتكاثر | Vaping 1:57، 24:14–24:28 |
| **نجاح أو موافقة** | علامة صح، checklist بتتعبّى | Vaping 11:26–11:36 «FDA CHECK» |
| **منتج أو غرض محوري** | الغرض بطل اللقطة: طافي بفراغ ملوّن + جزيئات أو دخان | Vaping 0:55–0:59، 4:26، 7:46 |
| **سرية أو مؤامرة أو وثائق** | ظلال قدام شاشات بتضوي، ظرف مختوم، تلفزيون CRT فيه وثيقة | Vaping 2:24–2:48، 17:32 |
| **ضحايا أو مجتمع متضرر** | ظلال جماعية، وجوه بإضاءة حمرا، أرقام ضحايا | Vaping 23:02 «68 TEENAGERS» |
| **صفقة أو استحواذ** | يدين بتسلّم على بعض، مصاري، نص التاريخ والمبلغ | Vaping 18:56–19:14 |
| **لحظة سقوط أو محاسبة** | مطرقة القاضي، أصابع بتأشّر، أحمر مشبّع | Vaping 23:38–23:50 |

## 2. أنواع اللقطات (بنحطها بالمحرّك)
- **Tableau**: صورة سينمائية وحدة + دفشة أو انزلاق بطيء (2–6 ث) + ضباب متحرك. هيدي اللقطة الأساسية لأغلب السرد.
- **Cutout parallax**: أشخاص مقصوصين قدام وخلفية ورا، والطبقات بتتحرّك بسرعات مختلفة.
- **Hero object**: غرض بالنص بفراغ ملوّن، بيلف أو بيطوف، وحواليه جزيئات.
- **Data**: رسم بياني أو خريطة أو عدّاد أو checklist، دايماً على خلفية غامقة فيها شبكة أو ملمس.
- **Evidence card**: لقطة شاشة لمقال أو تغريدة أو وثيقة، بتطوف أو مقصوصة من قريب.
- **Type-only**: بطاقة فصل، أو توقيع القناة، أو العنوان على دخان.

## 3. قواعد الانتقال
| الحالة | الانتقال |
|---|---|
| نفس الفكرة، نفس اللون | حركة كاميرا متواصلة أو تبديل جوّا اللقطة، **بدون قطع** |
| تغيّر الموضوع، نفس الطاقة | مسحة دخان بلون الوجهة (أبيض أو أحمر أو سماوي) |
| طاقة بتطلع (كشف) | الشاشة بتبيضّ أو flash، أو دخان أبيض بيعبّي الشاشة |
| طاقة بتنزل لخطر | دخان أحمر بيجي من طرف الشاشة |
| تسارع الذروة | قطعات حادة كل 0.5–0.9 ث |
| نهاية فصل | ← أسود (1.5–2.5 ث) **+ صمت** ← بطاقة فصل ← أسود ← ختم سنة |
| قبل العنوان الرئيسي | ضربة ← أسود |

> قياس: Vaping فيه 109 قطع حاد بس بـ27 دقيقة، والباقي كلو انتقالات ناعمة وحركة متواصلة.

## 4. الألوان وشو بتعني
- **سماوي (teal/cyan)**: طموح، تكنولوجيا، مصاري، بداية الحلم.
- **أحمر مشبّع**: خطر، إدمان، عنف، سقوط، اتهام.
- **برتقالي أو ذهبي**: نجاح شركات، سلطة، صفقات.
- **أبيض أو ضو قوي**: إعلانات، «جنة» المنتج، كشف.
- القصة بتنتقل من السماوي للأحمر كل ما تقرب من السقوط. **الألوان بتحكي القصة حتى لو بلا صوت.**

## 5. قواعد النص على الشاشة
- خط عريض ومكثّف (Bebas أو Oswald)، أبيض، بالنص، ظل ناعم. وكلمة وحدة ملوّنة للتشديد.
- **حد أقصى 4–6 كلمات** بالشاشة الوحدة، والجملة الطويلة بتنقسم كتل.
- الأرقام والسنين: أكبر عنصر بالشاشة، بتدرّج أو بأبعاد ثلاثية، وبيمشي العدّاد.
- العنوان الرئيسي **هادي ومش ضخم** (رمادي، serif أو sans خفيف) على دخان غامق.
- **وقت كافي للقراية**: ~0.25 ث لكل كلمة + 0.5 ث. *(ملاحظتك بالامتحان الأول: الزوم كان قوي وما قدرت تقرا. القاعدة صارت: نص فيه أكتر من 4 كلمات = دفشة ≤10%، والعنوان كامل جوّا الكادر.)*

## 6. الإيقاع
- **الافتتاحية (0–35 ث)**: دليل إعلامي، بعدين جرعة سينمائية، بعدين اقتباس، بعدين رقم أو خريطة، والقطعات بتسرع، وبعدها ضربة وأسود.
- **بعدها**: توقيع القناة من الدخان، بعدين العنوان، بعدين أسود وصمت، وبعدين القصة بتبلش بمشهد واسع وحركة متواصلة.
- **السرد**: beat كل 2–6 ث، وكل 30–60 ث في «حدث بصري» (رمز، رقم، كشف) لحتى ما يملّ المشاهد.
- **الفصول** كل 2–4 دقايق (Vaping: 1:42، 3:50، 6:02، 9:16، 17:10، 21:46…).
- **فاصل الإعلان**: لغة بصرية مختلفة كلياً، وبيرجع ببطاقة فصل.

## 7. الصوت
- الموسيقى بتتغيّر مع كل فصل، ومستوى الصوت العام حوالي -18 LUFS.
- المؤثرات **تحت** الموسيقى بـ 6–8 dB *(ملاحظتك: المؤثرات كانت عالية، وهلأ نزلت)*.
- صمت **حقيقي** مع كل أسود.

## 8. Checklist قبل التسليم (ضد «PowerPoint»)
- [ ] ما في لقطة ثابتة 100% (دايماً في حركة، ولو 3%).
- [ ] كل نص بينقرا بالوقت يلي إلو، وما في نص طالع برا الكادر.
- [ ] العناصر الجغرافية بمكانها الصح (النقاط ع اليابسة، الخطوط من المدينة الصح).
- [ ] تغيّر لوني مع تغيّر المعنى.
- [ ] مؤثرات أوطى من الموسيقى، وصمت مع الأسود.
- [ ] ما في انتقالين ورا بعض من نفس النوع إلا إذا مقصود (تسارع).

---
# v1.1 — إضافات من دراسة Vaping كاملة بـ2fps (3295 فريم، 0:00–27:27)

## 9. قاموس الاستعارات البصرية (المعنى ← الصورة)
القاعدة الأم: **أي فكرة مجرّدة لازم تصير غرض ملموس أو حدث جوّا الصورة.** ما في جملة بتنعرض كنص لحالو إذا فينا نصوّرها.

| المعنى بالسكربت | الصورة | مرجع |
|---|---|---|
| فشل، رفض، احتراق مشروع | نار بتاكل الكادر من تحت / الغرض البطل بينفجر بفراغ أحمر | 4:22، 4:25، 5:17 |
| تكنولوجيا، تسخين، خطر تقني | فريم صدمة: برق سماوي (2–3 فريمات) | 5:08 |
| النموذج صار حقيقي | الغرض بيطلع من الشاشة/المخطط لإيد حقيقية | 4:58، 6:33 |
| ولادة البراند | لوغو بيتشكّل من دخان/نيون وبعدين بيتفتت | 4:01 |
| طموح عالمي | قفزة بالحجم: من التفصيل للأرض بالفضا | 4:04، 0:54 |
| تمويل، مصاري جاية | عدّاد **أخضر** فوق الغرض (شنطة مصاري) | 4:15 |
| ثروة ضخمة | إعصار مصاري / مطر مصاري / اللوغو ع البرج | 12:18، 12:27 |
| نجاح ملعون | اللوغو بيحترق من تحت | 12:31 |
| صفقة، شراكة، بيع | مصافحة بظلال / إيد بتفوت برزمة مصاري + نسبة % | 18:55، 19:05، 24:09 |
| سلطة خفية / Big Tobacco | ظل ورا مكتب بضو أحمر، أو إضاءة من تحت | 5:35، 6:48، 18:49 |
| إدمان، تأثير ع الدماغ | الراس صار غيمة دخان / pictogram راسو بيصير أحمر / دماغ شفاف بيلمع | 5:23، 6:40، 15:14 |
| ضرر عضوي | العضو لحالو بيلمع بالعتمة (رئتين) | 0:28 |
| انتشار جغرافي | خريطة بنقاط حمرا بتتكاثر جوّا الحدود / خطوط من مركز لكل الولايات | 0:19، 12:41 |
| قاعدة مستخدمين، كثرة | أيقونات أشخاص بتتكاثر ← بتتحوّل لأعمدة نمو | 12:54، 13:00، 22:50 |
| استهداف | crosshair أخضر فوق الغرض | 7:55 |
| قيود، قوانين | الغرض بالنص + أيقونات ممنوع مربوطة فيه بخطوط حمرا | 10:02 |
| «القانون ما بيشملن» | **نفس الرسم بنقيض اللون** (X حمرا ← ✓ خضرا سماوي) | 10:08 |
| قاصرين مستهدفين | رقم العمر «18» عليه إشارة ممنوع، وبعدين الإشارة بتتكسّر | 10:48 |
| متطلبات، فحص | ورقة بتطير وبتنفرد بالمشهد ← checklist عم تتعبّى | 11:22 |
| تحذير، خطر | مثلث ! أحمر نيون بينرسم حوالين الغرض | 11:48 |
| دحض ادعاء | ختم أحمر «NO EVIDENCE» فوق المادة الدعائية | 22:03 |
| ادعاء مقابل واقع | نفس الإطار (لوح) بيتبدّل لمحتوى مناقض | 17:45 |
| نفاق | الشعار الرسمي بإيد الشخصية المشبوهة + نار من تحت | 15:50 |
| إدانة شخص | إشارة ممنوع بتنرسم مباشرة فوق وجهو | 15:42 |
| لوم جماعي | أصابع كتير بتأشّر من كل الجهات | 23:35 |
| محاكمة، جهة رسمية بتحكم | لوغو الجهة + مطرقة قاضي بتضرب | 23:41 |
| موت | جماجم طالعة من الغرض / مقبرة + رقم | 23:01، 23:29 |
| سقوط، استقالة | كلمة ضخمة وراهن («RESIGNED») + حشد بيغطّيهن | 23:51 |
| حظر، سحب من السوق | X حمرا بالفرشاة بتتكاثر لحتى تغطّي | 24:21 |
| خيانة، انقلاب | شق أحمر عمودي بيفتح واللون بيموت (B&W) | 19:35 |
| رقم مجرّد | **معادلة أغراض**: 20 سيجارة = علبة pods | 14:00 |
| مقارنة | شاشة مقسومة، كل نص بلون (أحمر قديم / أبيض جديد) / الغرضين جنب بعض بفراغ | 7:45، 8:21 |
| مرّ وقت، الماضي صار الحاضر | **قافية بصرية**: نفس التكوين، غرض جديد ولون جديد | 14:34→14:39 |
| الحالة عم تسوء | تدرّج اللون من سماوي لأحمر **بنفس اللقطة** | 15:23 |
| تهديد بالعتمة | عيون حمرا بتلمع | 0:09 |
| حدث تاريخي سينمائي | تلميح: الغرض بينزل مثل المونوليث | 0:55 |

## 10. مكتبة الانتقالات (موسّعة)
| الانتقال | امتى | مرجع |
|---|---|---|
| دخان أبيض white-out | الانتقال الأساسي بين مشاهد نفس الفصل | كل الفيديو |
| مسحة بعنصر بالمقدمة (ظل، نبات، شخص) | لقطتين بنفس المزاج | 1:21، 4:00، 5:44 |
| مسحة بالغرض البطل نفسو | لما الغرض موضوع المشهد الجاي | 4:52، 23:27 |
| مسحة بغرض بيطير (مصاري، ورق) | الانتقال لنتيجة مادية | 4:43، 22:15 |
| بوابة دائرية (iris) بتكبر/بتصغر | دخول لعالم/فكرة جديدة، «شو جوّا» | 7:13، 7:27، 8:21 |
| بوابة بلون الخطر (دائرة نار) | التهديد جاي | 11:12 |
| blob/قناع عضوي | تعريف شخص، تحوّل ناعم | 8:44، 9:02 |
| تمزيق ورق أفقي | من الدعاية للحقيقة | 22:10 |
| شق أحمر عمودي (slit) | قطع حاد / خيانة | 17:26، 19:35 |
| خطوط عمودية | ختم الافتتاحية | 1:32 |
| زوم عبر رمز | الرمز بيصير بوابة للّقطة الجاية | 8:01 |
| من إطار لكادر كامل (شاشة، لوح، إطار) | الدخول لدليل/محتوى | 9:29، 12:47، 19:52 |
| من المحتوى للمنصة (zoom out للـUI) | «هالشي انتشر أونلاين» | 9:39 |
| focus pull / blur متبادل | ظهور نص، أو تبديل صور أرشيف | 4:12، 8:03 |
| tilt down (كاميرا بتنزل) | من السنة بالسما للمكان، أو للفصل الجاي | 1:50، 17:50 |
| رمشة أسود 0.5 ث | فصل بين أفكار بنفس المشهد | 5:23، 8:16 |
| flash أبيض/زهري قصير | قبل الأرشيف الحقيقي / قبل الشهادات | 13:28، 15:14 |
| تموّج سائل (distortion) | الدخول لحالة غير مستقرة | 11:07 |
| مسحة بالرمز (إشارة ممنوع) | الفكرة الجاية هي الرمز | 1:59 |
| نار بتعبّي الشاشة | فشل ← المشهد الجاي | 5:17 |

## 11. نص وأرقام (إضافات)
- **عدّاد بلون المعنى:** أخضر = مصاري جاية، أحمر = خسارة (-34% ← -95%). العدّاد دايماً فوق غرض أو رسم، مش لحالو.
- **قفزة القيمة:** الرقم الجديد بيطلع فوق القديم بنفس المكان ($12.8B ← $38B).
- **السنة:** أرقام بتطير وتتجمّع / بتطلع من blur لوضوح / بالسما وبعدين tilt للمكان / ورا الغرض (النص بين الطبقات).
- **جملة الحسم:** ترجمة صفرا كلمة كلمة فوق ظلال حشد، و**الكلمة المفتاح بآخرها بتنعزل وبتكبر** (HAPPENED).
- **السخرية:** الكلمة المفتاح بين [قوسين] وبلون أحمر.
- **cliffhanger:** حروف حمرا ضخمة بتعبر بسرعة مع motion blur وبتنضغط لسطر، وبعدها أسود.
- **صفة الشخص:** كلمات بتتراكم جنبو. **اسم الشخص:** ضخم وأبيض، بيتكشف بقناع عضوي، وبعدين بيتبدّل لحكم («HORRIBLY WRONG») بنفس المكان.
- **أسماء مكوّنات/أعراض:** خطوط إشارة (callouts) مع أسماء صغيرة حوالين الغرض/الجسم.
- **الإحصاء:** أيقونات بتطلع بالعدد، والنسبة بلون مختلف (1 من 5 أحمر).

## 12. الأرشيف والدليل
- الأرشيف الحقيقي (أخبار، جلسات، صحف، فيديوهات شهادات) **بيضل نيّ**: كادر كامل، بدون تعديل، بس push صغير. القوة بإنو حقيقي.
- السوشال بيتعرض **جوّا UI المنصة** (Instagram، TikTok، تغريدة)، والفيديو العمودي جوّا إطار أسود.
- تعليم الدليل: دائرة حمرا مرسومة بالإيد حوالين التفصيل.
- الوثيقة الرسمية: شاشة CRT قديمة بالمشهد، أو ورقة مضوّية بين ظلّين.
- مقال صحفي: push لجوّاه + هايلايتر أحمر ع الجملة المفتاح؛ أو سطر واحد واضح والباقي blur.

## 13. البنية الكاملة للفيديو الطويل
1. **الافتتاحية (0–34 ث):** عناوين حقيقية ← أخبار ← تهديد ← اقتباس كلمة كلمة ← خريطة انتشار ← ضحايا حقيقيين ← العضو المتضرّر ← السلطة بتسأل. تقطيع متسارع.
2. **العنوان:** أسود ← «Presents» بالدخان ← عنوان رمادي صغير ← أسود 3 ث (صمت).
3. **ملخّص القصة (0:47–1:38):** الصعود (ظلال منتصرة، مونوليث) ← الانهيار (رسم -95%) ← السخرية ← المفارقة (لوغو بالسما) ← المؤسسين ← اللوغو كختم.
4. **الفصول:** أسود 2–2.5 ث ← «CHAPTER N: X» بينزلق مع motion blur فوق دخان بيتغيّر لونو ← أسود 2–2.5 ث. **نفس الشكل كل مرة** (ثبات = هوية).
5. **الإعلانات (راعي وترويج ذاتي):** معزولة بالأسود، وبلغة بصرية تانية كلياً (هوية الراعي) لحتى ما تخرب غريد القصة.
6. **الخاتمة:** خط زمني أحمر للتلخيص ← استعارة حرفية (خيوط دمى = سيطرة) ← سؤال بلاغي بخط أحمر كبير فوق الاستعارة ← flash أحمر كامل ← «THANK YOU FOR WATCHING» ← fade.

## 14. قواعد صغيرة متفرّقة (من 2fps)
- لقطة من فوق (top-down) لطاولة = تخطيط/تصميم.
- Shot/reverse: الشاشة ← الوجوه المضوّية منها.
- الشخص قدام شباك والمنظر ورا عم يتغيّر = حرية/سفر/وقت.
- fisheye + أشعة ضو = فرحة/نجاح مجنون.
- أبيض وأسود = ماضي، تأمّل، أو «من جهة».
- حشد ظلال مع انفجار نيون = «ملايين».
- جدار صور 3D = كثرة.
- الشعار بيتشطّب بضربات فرشاة بيضا.
- التناظر + دفشة لـblur = انتقال ناعم.
- العنصر الوسطي محاط بكروت المنتج يمين وشمال.
- الخطوات = كروت 3D + خط منقّط بيوصلن.
- الخيارات/الحيرة = أيقونات طايفة حوالين الراس.

---
# v1.3: execution laws from studying PayPal in full (6908 frames at 2fps + scope + deep_probe + sound_probe)
> Before v1.3 we grasped the **idea** but executed it more simply. These laws are about **execution**, and each one is measured with a number.

## 15. The law of simultaneous motion (the most important)
- Every shot has **2–3 independent movers at least**: (camera) + (a living background) + (the subject/element) + (text/particles). Target: `mean_independent_movers ≥ 2.0` and `frames_with_2plus ≥ 50%` in deep_probe.
- **Don't compensate for poor content with fast cuts.** The reference's median shot is 1.0s in the cold open and 2–3.7s in the body. Ours was 0.45s = chopping. Build inside the shot: an element every 1–1.5s.
- Rotation: a slight dutch roll/orbit (0.3–1.5°/s) in ~45% of shots. A straight push-only is not enough.

## 16. The finish stack (mandatory on every shot)
rack-focus in (0.15–0.3s) → a grade/duotone in the side's colour → vignette → fine grain → bloom on the whites → DOF (foreground and background) → extrusion/drop shadows on cut-outs and countries. **No element enters bare.**

## 17. Text as part of the world
- Behind the subject (depth sandwich), lying on a floor in perspective, or inside a tag/box. Not stuck on top of the picture in the middle.
- Hierarchy: a huge name in heavy condensed type, a small letterspaced caption, the key word inside an inverted box, outline text for the secondary.
- It enters word by word in step with the voice and swaps in place (a list without a cut).

## 18. The constant colour code
Each side has a colour applied to everything: the archive (duotone), the clothes, the lines, the counters, the halves of a split. B&W + one accent = tension. Draining the brand to grey = an omen of a dark turn.

## 19. The camera is the storyteller inside one world
A big diagram/map/ring and the camera touring it (push → pan from item to item, dwell 1.5–2.5s → pull-back) is better than cutting between separate pictures. Tilts along the connector lines = hierarchy.

## 20. Sound (measured)
- With voice: the bed is ~20dB below the narration. Without voice (our demos): the music leads and the SFX sit ~7dB under it.
- A soft low-band hit at accented cuts (the low band rises ~7–13dB at the cut), especially in the cold open. Not on every cut in the body.
- Cuts follow idea/sentence boundaries (×1.5–2.4 against random).
- Black before a chapter = complete silence; a tension black keeps a drone or the voice; the chapter has a fixed audio sting.

## 21. The PayPal shot types (details: `analysis/DwTK_VT54OY/breakdown.md` §3)
A. The hero sandwich · B. A self-building diagram + a pull-back + becoming a card · C. The isolated textured country + a whip along the dashed line · D. Duotone archive in the side's colour + a slat wipe · E. A split with a glowing divider · F. A counter attached to an object / a chart on a grid floor · G. A silhouette crowd + icons above the heads · H. An evidence card (macro + gold highlighter + karaoke) · I. A camera tour inside a diagram · J. A slow push on a 3D scene + particles + a small renewal · K. The chapter template + sonic logo · L. The flat vocabulary + ripples (a renewal every 0.5–1.5s).

## 22. The QC gate (addition)
Before delivering any demo: run `deep_probe.py` on it and compare with the reference table (`probe_compare.md`). If movers <2.0, or 2+ movers <50%, or median shot <0.8s, or alive <90%: **reject**, even if the gate passes.


---
# v1.4 (2026-10-16): learned from Crypto (James Jani, 54:18). A full eye review C1–C223 + probes + scope. Details: `analysis/ORdWE_ffirg/breakdown.md`

## 23. The mode law (more important than the average cutting speed)
Every sentence in the script belongs to one of five modes, and each mode has its own numbers (measured in Crypto, consistent with PayPal):
| mode | what it carries | cuts/10s | camera | movers |
|---|---|---|---|---|
| **Explanation** (a mechanism, an economy, a structure) | one shot that builds 15–40s | 1–2.5 | 60–90% (a continuous pull-back/pan) | 2–3.5 |
| **Evidence** (a number, a claim, a quote) | a page/headline + a selection/macro | 2–4 | **~95%, never stops** | 1 is enough (the page + a growing highlight) |
| **Emotion** (victims, a human cost) | the human voice + captions | <1 | **0%, deliberate stillness** | <0.5 |
| **Relief** (a meme, irony) | a burst of 0.5–1s shots | 6–10 | free | free |
| **Opening/trailer** | words between clips | 10–12 | — | — |
- Rotate between the modes every 3–15s. Changing the mode refreshes attention more than speeding up the cutting.
- QC: judge the numbers **per mode**, not for the whole video (in Crypto the average camera is 47%, but in evidence it's 96% and in explanation 92%).

## 24. A single visual metaphor that grows (concept board)
- In any long video with many concepts/people: build a "map" that adds a sign for each concept at its first appearance (a heading + a light stick + an icon + 3–6 words of description).
- Return to it at every chapter; update the verdict text under the sign; a mid-video recap = a hard cut every 0.5s from sign to sign.
- **Never show it whole before the conclusion.** At the end: the big reveal → a verdict tour → a pull-back that makes it small → collapse into a point of light → black.
- (PayPal did it with the curtain, Crypto with "THE CRYPTO MACHINE": two references, so this is a rule, not a style.)

## 25. Fixed, recognisable templates per function
Character intro (a gallery of floating frames + a tag) · audio quote (waveform + typing + sentence replacement) · evidence page (tilt + DOF + a cursor selecting letter by letter) · investigation (a red timeline as a camera rail) · conversion into money (a fixed symbol).
- The same template every time = the viewer learns the "language" and understands faster. Vary the content, not the form.

## 26. Explaining an economy/mechanism with transforming icons (no charts)
- The same elements change state: colour (white → red = excluded), size (the investor grows with the years until it fills the frame), position (a dotted arc = a relationship), number (a crowd adding up = demand).
- Something always moves along the arrows (money signs $ creeping) = a second mover that never stops.
- Time = **a giant faint number in the background** (N YEARS) that changes at every stage, not a separate timeline.
- Elements enter from outside the frame, large and blurred, and settle in 0.3–0.5s (a 3D feel inside 2D).
- A chart, if you must use one: it draws itself, green on the rise and red after the peak + a red glow on the edges.

## 27. Text never appears; it's born
Decode (random letters → the word in 0.5–0.8s) · typewriter with a cursor · a selection that grows letter by letter · a slot-machine word reel that lands with an overshoot · letters dropping from above/rising from below with a 0.1s stagger.
- The final verdict = **a highlight inside someone else's evidence**, not a slogan on black.

## 28. Narrative closure (the last 10%)
- Every cold-open shot comes back in its context (callback).
- The end repeats the first image (a bookend).
- An 8–12s montage of every character/guilty party at 0.5–1.5s per shot before the last word.
- The narrator's longest take comes at the start of the conclusion, with a darker grade = the tone changes through the lighting.

## 29. Sound (an update after two references)
- A bed ~20dB under the voice: **confirmed in PayPal and Crypto.**
- Hits are concentrated: the opening, the designed diagram sequences, and the ends of black pauses (12/15 in Crypto). The rest of the cuts are carried by the narration. Don't put a whoosh on every cut.
- Victims' voices/the emotional peak: no sting over them.

## 30. The Crypto shot types (details in `analysis/ORdWE_ffirg/breakdown.md` §3)
A. The growing concept board · B. Character intro gallery · C. Audio quote card · D. Evidence page + cursor · E. Transforming icon diagram (pyramid/economy/VC cycle/money path) · F. Red timeline as a rail · G. Slot-machine word reel · H. Glowing word trailer · I. Victims' voices in stillness · J. Self-drawing chart that changes colour · K. A fixed conversion symbol.


# v1.5 (2026-10-17): learned from Apple (MOON, 17:29). A full eye review A1–A87 (2fps + 145 micro pages at 60fps) + deep_probe + sound_probe. Details: `analysis/jnQBhiipsQM/breakdown.md`

## 31. The motif sheet (before any design)
- Before you design a single scene: pick **6–8 visual motifs** for the video and give each one **a single fixed meaning**. An example from Apple: number reel = a number/date changes · warm leak = entering/leaving the archive · multi-flash = a new era · colour drain = decay · symbol colour = a verdict · frame strip = going back in time · spotlight = pointing · highlighter = evidence · ring = a closed system.
- **A tool outside its meaning is forbidden** (no glitch except on a malfunction; no drain except on decay).
- Write the sheet into the storyboard JSON (`motifs: {name: meaning}`), and the QC checks that every motif appears ≥2 times and that no tool appears outside the sheet.

## 32. Continuity instead of cutting (for designed narrative scenes)
- A designed explanatory scene = **a morph chain**: each element is born from the one before it (a date → a panel → a card → a tile → a photo → footage). Target: ≤1 cut/10s, with camera ≥85%.
- **Background colour = the colour of the coming clip** (sample the median of its first frame). When no shape matches, **match the brightness** (light → white → grey).
- Live footage → **a UI tile** (rounded corners) when a person becomes "an element in a system".

## 33. Quotation and the source's voice
- When the source is persuasive (a keynote, an interview, the founder), **let it speak with its own voice without graphics** (10–30s). A date stamp in the corner is enough.
- **The founder's audio quote at the climax** = a b/w portrait + a reactive white waveform + a 6–10% push across the whole quote, with no cuts (Apple: 74s). It is the only exception to "always moving", and it lands **once** in the video.
- A long interview → **a 2–3s cutaway** to the person being mentioned.
- Irony = **the source's hype right next to the reality**, without commentary; a caption only on the punchline.

## 34. Evidence (additions)
- **The proof chain**: real screenshots that let the viewer do the calculation (local price → converter → American price), each step with a highlighter + a push.
- **Reading mode**: the page rises → double exposure → dark mode with one lit paragraph moving with the VO. Up to 17s if the highlight changes every 2–4s.
- **The pile of headlines** (3–4 sources × ~4s) = consensus.
- **Label → chart**: the place pill grows into the first bar = from an example to a pattern without a cut.

## 35. Dimension (confirmed from Apple)
- True 3D ≈ **3–5% of the time**, only for a **physical product/symbol**, always: rim light + reflections + smoke/floor + slow rotation + entering from outside the frame. Measured: the 3D seconds = 83% camera, 66% at 2+ movers (3D never sits still).
- Pure black behind a 3D object is allowed **only** in a short comedy gag (<3s) with a realistic material.

## 36. Sound: two schools, chosen by tone
| tone | cutting | hits | bed | reference |
|---|---|---|---|---|
| Energetic explainer | on the hits (56% vs 41% random) | a low thump at the cut 6–13 dB | −21 dB | PayPal |
| Thoughtful analysis | **in the narrator's breaths (2.4× random)** | only at the ends of black pauses | **−22 dB** | Apple |
- With dissolves: no whoosh on every dissolve.

## 37. The ending (update)
- The ending = **the strongest motif applied to the central symbol** (Apple: draining Jobs' colour) after a quick recap of the main evidence (3–5s each), then a slow black. No summary graphic.
- Open with a visual metaphor and close with it in a developed shape (the ecosystem ring 0:23 → a ring of products 15:34).

## 38. The Apple shot types: the table in `analysis/jnQBhiipsQM/breakdown.md` §4 (cards `ap_*` in technique_db, 28 cards).

## 39. Semantic micro-cues: verbs, connectors, and transition words (global rule)
- A storyboard that only visualizes the nouns is incomplete. For every sentence, mark the **action verb, relation/connector, time/aspect, direction, constraint/negation, and qualifier/uncertainty** that changes its meaning.
- For each such beat record: `state_before → spoken cue → visible action → state_after → outgoing object/next scene`. The subject itself must act; camera motion alone does not satisfy the cue.
- Translate meaning, not typography: `back` = the same path/object visibly reverses; `before/already` = reveal a prior layer/state; `into/through` = show the object cross a boundary; `but` = visibly contrast the same motif; `must/have to` = a constraint closes alternatives; `cannot` = a visible stop/failure; `around/estimate` = visible approximation. A word card saying BACK is not a rewind.
- Every scene transition needs an intentional handoff: name the outgoing element and incoming element, match direction/position/scale/tempo, and show a causal morph or an unmistakable match-cut. A generic wipe/flash is not a semantic bridge.
- **Micro-cue QA:** pause the exported video at each meaningful connector/verb timestamp. If the visual could be mistaken for a different relation, or the viewer needs narration/text alone to infer the action, revise it. Review the final 12 frames before and after each cut for object continuity and detail errors.
- Example: `To find out, we have to go back to what was already in place before the shot.` = search traces an actual clue → route becomes mandatory → the same line/date/cards rewind → the pre-existing system is uncovered → stop in a clear pre-shot state. This example is a reusable grammar, not a one-video exception.
- Apply this rule to **every video project**, regardless of subject, medium, or animation style; don't wait for the user to point it out again.
