---
title: "The Helpers With Clean Hands — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Web / OSINT"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{ASH_&_WICK_PROVISIONERS_LTD_FEEDS_HARROWGATE}"
tags: [web, osint, entity-tracing]
lang: ar
dir: rtl
---
# The Helpers With Clean Hands — HTB Cyber Apocalypse 2026: The Salt Crown

## الملخص السريع

الهدف تطبيق صفحة واحدة (SPA) باسم **"Intelligence Desk"** يطلب منك تتبُّع هيكل شركات: جمعية خيرية ← مورّدها التجاري ← الشركة القابضة المالكة للمورّد ← المدير الذي يربط بينهما ← البلدة التالية المقرَّر أن تصلها شحنة «إغاثة» ← الموظفة التي تستلمها. تدعوك الواجهة إلى التنقّل بين ثماني علامات تبويب (Companies Register، Tender Hall، Archive Mirror، Courier Mail…). لكنك لست مضطرًّا لذلك. فالتطبيق **يعمل بالكامل في المتصفح (client-side)**، ما يعني أن مجموعة بيانات التحقيق كلها — كل سجلّ شركة، وكل مناقصة، بل وحتى *ملخّص أدلة يعمل كمفتاح إجابات* — مشحونةٌ داخل حزمة الجافاسكربت. نجلب `/assets/index-*.js`، ونستخرج السجلّات، ونتفادى الكيانات المُضلِّلة (decoys)، ونتحقق من كل إجابة عبر منفذ التطبيق نفسه `POST /api/check`، ثم نركّب العَلَم وفق الصيغة `HTB{SUPPLIER_FEEDS_TOWN}`.

---

## 1. الاستطلاع (Reconnaissance)

كل ما لدينا سلسلة اتصال بتطبيق ويب عنوانه **"Intelligence Desk — Corporate Analysis."** ويحدّد الإحاطة أهداف التحقيق صراحةً:

> 1. حدِّد الشركة التجارية التي تورِّد للجمعية.
> 2. حدِّد الشركة التي تملك 100% من المورّد.
> 3. حدِّد المدير الذي يظهر في المورّد وفي شركته القابضة معًا.
> 4. حدِّد البلدة التالية المقرَّر أن تصلها شحنة إغاثة.
> 5. حدِّد الشخص المكلَّف باستلام تلك الشحنة.

الدليل الابتدائي: إشعار شراء — الجهة المشترية **Mercy Lantern Relief Trust**، وتسجيل المورّد **VR-118204**، ومنطقة التسليم "Northern Crown Road." وتحذّر الإحاطة: *«لا تفترض أن الجمعية والمورّد كيان قانوني واحد.»*

يعرض الشريط الجانبي ثمانية «مكاتب»: *Companies Register، Tender Hall، Archive Mirror، Ledgerglass Browser، Courier Mail، Evidence Satchel، Analyst Threadboard، Submission.* والمسار المقصود هو التنقّل بينها وتركيب السلسلة.

**صيغة العَلَم:** `HTB{SUPPLIER_FEEDS_TOWN}` — مثال `HTB{COMPANY_NAME_FEEDS_DELIVERY_LOCATION}`.

## 2. البصيرة المفتاحية — البيانات موجودة أصلًا في متصفحك

تُبنى الصفحة من سكربت واحد مُحزَّم:

```html
<script type="module" src="/assets/index-jX86iC1I.js"></script>
```

هذا تطبيق Vite/React مُصرَّف. ولا يوجد نداء خلفي (backend) لجلب السجلّات أثناء التنقّل — فالسجل والمناقصات والبريد والأرشيف كلها مخبوزة داخل الحزمة وتُعرض في جهة العميل. لذا بدلًا من التنقّل بين ثماني تبويبات وقراءة البطاقات المعروضة، نجلب الحزمة مرة واحدة ونقرأ مصدر الحقيقة مباشرةً:

```js
const t = await (await fetch('/assets/index-jX86iC1I.js')).text();
// ابحث عن الكيانات المذكورة في الإحاطة
['Ash & Wick','Harrowgate','Nera Sorn','Quiet Mercy','Merrow','VR-118204']
  .forEach(k => console.log(k, t.split(k).length - 1));
// -> كل مصطلح يظهر عدة مرات: مجموعة البيانات كاملة هنا
```

## 3. سجل الشركات (السلسلة الحقيقية)

السجل مجرّد مصفوفة نصية داخل الحزمة (`li=[{id:"VR-118204",…}]`). بعد استخراجها وتنظيمها:

| رقم التسجيل | الاسم | المدراء | المالك / صلة التوريد |
|---|---|---|---|
| **VR-118204** | **Ash & Wick Provisioners Ltd** | **Nera Sorn** | مملوكة 100% لـ **Quiet Mercy Holdings Ltd**؛ المورّد التجاري للجمعية |
| **VR-091144** | **Quiet Mercy Holdings Ltd** | **Nera Sorn**، Ilyra Venn | مملوكة 100% لـ Crown Road Fiduciary Foundation |
| CH-44019 | Mercy Lantern Relief Trust | الأمناء: **Sister Merrow**، Caldus Vey، Orren Hald | `commercialSupplier: Ash & Wick Provisioners Ltd` |

هذا يحسم أربعة من الأهداف الخمسة فورًا:

- **المورّد** ← Ash & Wick Provisioners Ltd (VR-118204)
- **المالك بنسبة 100%** ← Quiet Mercy Holdings Ltd (VR-091144)
- **المدير الرابط** ← **Nera Sorn** (يظهر في مجلسَي المورّد *و* الشركة القابضة معًا)
- **مستلِم اللوت الثالث** ← Sister Merrow (الأمينة المستلِمة في الجمعية)

### لا تنخدع بالكيانات المُضلِّلة (decoys)

مجموعة البيانات مُلغَّمة عمدًا بأسماء شديدة التشابه لمعاقبة مطابقة الأنماط بدل القراءة المتأنّية:

- **Ashwick Candle Company Ltd** (VR-112033) — اسم مشابه، لكن ملّاكه مختلفون تمامًا (Pell Drost / Tamsin Orveth).
- **Ash & Cord Municipal Ltd** (VR-109877) — مسجَّلة في *Harrowgate*، وتنصّ صراحةً على *«لا مدير باسم Nera Sorn في هذا السجل.»*
- **Mercy Lantern Foundation** (CH-44022) — جمعية مختلفة عن Mercy Lantern *Relief Trust*.
- **Harrowgate Community Support Trust** (CH-44051) — جمعية بلدة حقيقية استُخدمت كطُعم في مناقصة موازية.

وتحذير الإحاطة — *«لا تفترض أن الجمعية والمورّد كيان قانوني واحد»* — هو جوهر التحدي.

## 4. المناقصة — أي بلدة هي التالية

يسجّل Tender Hall المناقصة **ML-22-771** بثلاثة لوتات (lots):

```
lot 1  Riverwake   2026-07-xx  Completed
lot 2  Stoneford   2026-07-16  Completed  receiver: Caldus Vey
lot 3  Harrowgate  2026-07-21  Scheduled  receiver: Sister Merrow   ref: AWP-HG-4408
```

اللوت الثالث — **Harrowgate** — هو الوحيد الذي ما يزال `Scheduled`، ومستلِمه **Sister Merrow**. ويؤكّد ذلك البريد المُعترَض:

> `from: dispatch@ashwick.val → to: smerrow@mercylantern.val`، الموضوع *"AWP-HG-4408 — Harrowgate acceptance"*: *«يبقى اللوت الثالث من المناقصة ML-22-771 مجدوَلًا للتسليم إلى Harrowgate في 21 يوليو 2026… وتظل Harrowgate الموقع التالي غير المكتمل، وقد أُبلغت Sister Merrow بصفتها الجهة المستلِمة.»*

بل تتضمّن الحزمة **ملخّص الأدلة (مفتاح الإجابات) الخاص بالتحدي نفسه**، ونستخدمه فقط للتأكد من صحّة قراءتنا للسلسلة:

```
["Commercial supplier","Ash & Wick Provisioners Ltd (VR-118204)"]
["Holding company","Quiet Mercy Holdings Ltd (VR-091144)"]
["Connecting director","Nera Sorn"]
["Next delivery town","Harrowgate — Lot 3, tender ML-22-771"]
["Lot 3 receiver","Sister Merrow"]
```

## 5. التحقق من كل إجابة على الخادم

يطرح نموذج **Submission** («القَسَم») الأسئلة الخمسة، ويتحقق من كلٍّ منها على حدة عبر منفذ الخادم:

```
POST /api/check   {"question": <n>, "answer": <string>}  ->  {"correct": true|false}
```

ولأن التقييم **لكل سؤال على حدة**، نستطيع تأكيد الإجابات الخمس *قبل* تركيب العَلَم — فينتفي أي تخمين في الأسماء الدقيقة. انظر [`solve/verify.py`](solve/verify.py). تُرجع الإجابات الخمس جميعها `{"correct": true}`:

```
Q1 "Ash & Wick Provisioners Ltd"  -> correct
Q2 "Quiet Mercy Holdings Ltd"     -> correct
Q3 "Nera Sorn"                    -> correct
Q4 "Harrowgate"                   -> correct
Q5 "Sister Merrow"                -> correct
```

## 6. تركيب العَلَم

الصيغة `HTB{SUPPLIER_FEEDS_TOWN}` / مثال `HTB{COMPANY_NAME_FEEDS_DELIVERY_LOCATION}` — أي **اسم المورّد**، ثم الكلمة الحرفية `FEEDS`، ثم **بلدة التسليم**، بحروف كبيرة مع تحويل المسافات إلى شُرَط سفلية:

- SUPPLIER = `Ash & Wick Provisioners Ltd` ← `ASH_&_WICK_PROVISIONERS_LTD`
- TOWN = `Harrowgate` ← `HARROWGATE`

```
HTB{ASH_&_WICK_PROVISIONERS_LTD_FEEDS_HARROWGATE}
```

## 7. العَلَم

```
HTB{ASH_&_WICK_PROVISIONERS_LTD_FEEDS_HARROWGATE}
```

## 8. الدروس الدفاعية

- **تطبيقات جهة العميل كتابٌ مفتوح.** تطبيق «تحقيق» يُبنى من مجموعة بيانات مُحزَّمة يسلّم المهاجم *كامل* المجموعة — بما فيها المُضلِّلات ومفاتيح الإجابات. فإن كان يُقصد اكتشاف البيانات تدريجيًّا (أو كانت حسّاسة)، فمكانها خلف نداءات API مُصادَق عليها ومُجزَّأة، لا مُصرَّفةً داخل الواجهة الأمامية.
- **التحقق الحقلي على الخادم لا يمنع تسريب المخطّط.** حتى مع التقييم على الخادم (`/api/check`)، فإن شحن كل سجلّ مرشَّح إلى جهة العميل يتيح للمحلّل تعدادَ الإجابات وتأكيدها دون اتصال. تحقّق *وابنِ بوّابة* على البيانات معًا.
- **غموض هيكل الشركات هو الموضوع لا مجرّد النكهة.** يحاكي السيناريو تتبُّع الملكية المستفيدة الحقيقي: مورّد بفواتير نظيفة، وشركة قابضة غير عاملة، ومدير واحد يوقّع على الجانبين. والمهارة المقصودة — الفصل بين الكيانات القانونية وتجاهل الأسماء المتشابهة — هي عين ما يتطلّبه عمل العناية الواجبة (due diligence) الحقيقي.

## 9. لماذا صُنِّف «سهلًا»

بمجرد جلب الحزمة تصبح السلسلة صريحة بل ذاتية التأكيد. والطريق الوحيد للخسارة هو الوثوق بالواجهة المعروضة ومطابقة الأسماء المتشابهة (Ash & Wick مقابل *Ashwick* مقابل *Ash & Cord*؛ و*Relief Trust* مقابل *Foundation*). اقرأ المصدر، واحترم تحذير «كيان قانوني مختلف»، وستتساقط الإجابات الخمس في مسحة واحدة.

</div>

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
