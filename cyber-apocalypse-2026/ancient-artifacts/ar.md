---
title: "Ancient Artifacts — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Crypto"
difficulty: "Hard"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{zl1b_func710n5_r34lly_5houldn7_b3_us3d_1n_cryp70!}"
tags: [crypto, checksums, adler32, crc32, linear-algebra]
lang: ar
dir: rtl
---

# Ancient Artifacts

> *حُزمت سنوات من المراسيم والدفاتر وسجلات الشهود في أرشيف عتيق تحت Crownspire. تبدو السجلات غير مقروءة لأول وهلة، لكن كل أرشيف يترك آثار بنائه. استعد الحقيقة المخفية قبل أن تُدفن إلى الأبد.*

**TL;DR** — استخدمت الخدمة `zlib.adler32` و`zlib.crc32` كأنهما قيود cryptographic، مع أنهما checksums. يتيح تسريب salt استرجاع هدف Adler-32 المخفي `h` من دون معرفة الرقم العشوائي الأصلي. بعد ذلك نولّد سلاسل عشرية كثيرة ومختلفة لها Adler-32 نفسه، ثم نحل معادلتي CRC-32 باستخدام linear algebra على اختيارات مزدوجة. في النهاية نرسل قائمة أرقام تمر جميعها من فحص Adler وتحقق فحوص CRC مجتمعة.

---

## ١. Recon / first contact

احتوى الأرشيف على ملف واحد هو `server.py`. جوهر التحدي كله في منطق checksums:

```python
h = apply_rune(zlib.adler32, num)
salted = apply_rune(zlib.adler32, my_salt, num, your_salt)

assert apply_rune(zlib.adler32, your_num) == h
assert apply_rune(zlib.crc32, *nums) == h
assert functools.reduce(lambda a, b: a ^ b, [apply_rune(zlib.crc32, num) for num in nums]) == h
```

الدالة `apply_rune` تحسب hash للتمثيل العشري النصي للأرقام. هذا مهم لأن Adler-32 على digits عشرية ليس إلا مجموع bytes ومجموعًا موزونًا لها.

## ٢. استرجاع هدف Adler المخفي

أرسلت قيمة `your_salt` بطول 128-bit، ثم استخدمت القيمتين المطبوعة `my_salt` و`salted`. Adler-32 قابل للتركيب: إذا عرفنا الحالة النهائية وأحد طرفي concatenation، يمكننا طرح مساهمة prefix أو suffix المعروفة.

الجزء المجهول هو `str(num)`. أي عدد 128-bit لا يتجاوز 39 رقمًا عشريًا، لذلك جرّبت كل طول ممكن واحتفظت بالمرشح الوحيد الذي كانت مجموعاته byte sum وweighted byte sum ممكنة لسلسلة digits عشرية. بهذه الطريقة استُرجع `h = adler32(str(num))` بدقة.

## ٣. صنع تصادمات Adler-32 عمدًا

لطول عشري ثابت، يتحدد Adler-32 بواسطة:

- مجموع digits،
- المجموع الموزون للـ digits بحسب الموقع.

يبني solver أولًا سلسلة عشرية واحدة تطابق هذين المجموعين. ثم ينتقل عشوائيًا إلى سلاسل أخرى بحركة محلية تحفظ المجموعين معًا:

```js
if (d[i] <= 8 && d[i + 1] >= 2 && d[i + 2] <= 8) {
  d[i] += 1;
  d[i + 1] -= 2;
  d[i + 2] += 1;
}
```

كل رقم مولّد مختلف، وما زال يحقق `adler32(str(number)) == h`.

## ٤. حل قيود CRC-32

تطلب الخدمة شرطين منفصلين لـ CRC:

- `crc32(concat(nums)) == h`
- `xor(crc32(num) for num in nums) == h`

CRC-32 خطي فوق GF(2) عندما تكون أطوال الرسائل ثابتة. ولّدت أزواجًا من سلاسل تتصادم في Adler. اختيار الطرف الأيسر أو الأيمن من كل زوج يعطي delta بطول 64-bit: 32-bit لـ CRC على concatenation و32-bit لـ XOR الخاص بـ CRCs الفردية. يستخدم Gaussian elimination على هذه الفروقات لاختيار طرف واحد من كل زوج.

```js
const target = vector64((baseXor ^ h) >>> 0, (baseConcat ^ h) >>> 0);
const mask = solveLinear(vectors, target);
```

أكدت self-tests محلية وعشوائية صحة البناء قبل الاتصال بالخدمة البعيدة.

## ٥. الحصول على العلم

ينفذ السكربت النهائي التسريب، ويبني مجموعة التصادمات، ويرسل كل رقم، ثم يوقف القائمة:

```bash
node solve_ancient_artifacts.js 154.57.164.62 30931
```

```
FLAG: HTB{zl1b_func710n5_r34lly_5houldn7_b3_us3d_1n_cryp70!}
```

## لماذا يهم ذلك / دروس دفاعية

checksums ليست آلية authentication. صُممت Adler-32 وCRC-32 لاكتشاف الأخطاء العرضية، لا لمقاومة مهاجم، وبنيتهما الجبرية تجعل التصادمات الموجهة عملية. دفاعيًا، استخدم keyed MAC مثل HMAC-SHA-256 أو AEAD mode، ولا تعامل مساواة checksum غير موثقة كدليل integrity.

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*جزء من سلسلة write-ups كاملة لفعالية HTB Cyber Apocalypse 2026 «The Salt Crown».*
