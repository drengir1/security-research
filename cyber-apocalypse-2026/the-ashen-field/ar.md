---
title: "The Ashen Field — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Crypto"
difficulty: "Very Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{e1th3r_gr0bn3r_0r_v4r13ty___1t_st1ll_w0rks!th4nks_f4l4y_f0r_y0ur_4tt4ck_0n_HFE}"
tags: [crypto, gf2, algebra, aes]
lang: ar
dir: rtl
---

# The Ashen Field

> *في أعماق Ash-Vault تستقر طقوس علنية مبنية من معادلات: حقيقة محفوظة دون كشفها، وتحرسها الحسابات التي تركها القائمون عليها خلفهم.*

**TL;DR** — يعطينا التحدي ملف Sage وملف `output.txt` يحتويان على خريطة متعددة حدود عامة، ومتجه مفتاح مشفر، وعلم مشفر باستخدام AES-ECB. للوهلة الأولى يبدو الأمر كنظام متعدد المتغيرات فوق GF(2). الملاحظة الحاسمة هي أن علاقة خارج القسمة `x^2 = x` في GF(2) تجعل كل حد من الشكل `x_i^2` و`x_i^4` ينهار إلى المتغير الخطي نفسه. بعد تحليل المفتاح العام كنظام خطي فوق GF(2)، استخرجت المفتاح ذي 137 بت، ثم أخذت SHA-256 للتمثيل العشري له وفككت تشفير العلم.

---

## ١. Recon / first contact

كانت الملفات المقدمة:

- `source.sage`
- `output.txt`

ينشئ ملف Sage مفتاحًا عشوائيًا بطول 137 بت باسم `KEY`، ثم يقيّم خريطة متعددة حدود عامة `PK`، وبعدها يشتق:

```python
AES_KEY = hashlib.sha256(str(KEY).encode()).digest()
cipher = AES.new(AES_KEY, AES.MODE_ECB)
enc_flag = cipher.encrypt(pad(FLAG, 16))
```

يحتوي الإخراج على ثلاثة أسطر: متجه كثيرات الحدود العام، ومتجه المفتاح المشفر، والنص المشفر للعلم بصيغة hex.

## ٢. The problem, de-lored

الفخ هو التعقيد البصري. يظهر المفتاح العام على شكل حدود كثيرة مثل:

```text
x1^4 + x2^4 + x4^4 + ... + x1^2 + x2^2 + ...
```

لكن كل شيء يعمل فوق GF(2)، مع المثالي:

```python
J = ideal([x^q-x for x in R.gens()])
```

وبما أن `q = 2`، فإن كل متغير يحقق `x_i^2 = x_i`. لذلك:

```text
x_i^2 = x_i
x_i^4 = x_i
```

وهكذا تصبح كل معادلة خرج مجرد معادلة خطية فوق GF(2)، مع احتمال وجود ثابت `1`.

## ٣. Approach & solution

يقوم الحل بتحليل كل كثيرة حدود إلى:

- صف بتات للمعاملات،
- بت ثابت،
- طرف أيمن مأخوذ من متجه المفتاح المشفر.

ثم يحل:

```text
M * key_bits = encrypted_key + constants   over GF(2)
```

كما يتعامل الحل النهائي مع احتمال نقص رتبة المصفوفة عبر تعداد عدد صغير من المتغيرات الحرة، ثم اختبار AES padding وصيغة العلم.

لب استرجاع المفتاح:

```javascript
const rhs = encryptedKey.map((bit, i) => bit ^ consts[i]);
const { candidates, rank, freeCols } = candidateSolutionsGf2(rows, rhs);

for (const bits of candidates) {
  let key = 0n;
  for (let i = 0; i < N; i++) key |= BigInt(bits[i]) << BigInt(i);

  const aesKey = crypto.createHash("sha256").update(key.toString()).digest();
  const decipher = crypto.createDecipheriv("aes-256-ecb", aesKey, null);
  const flag = Buffer.concat([
    decipher.update(Buffer.from(encFlagHex, "hex")),
    decipher.final(),
  ]).toString("utf8");

  if (/^HTB\{.*\}$/.test(flag)) console.log(flag);
}
```

## ٤. Getting the flag

عند تشغيل الحل على `output.txt` المقدم ظهر:

```text
FLAG: HTB{e1th3r_gr0bn3r_0r_v4r13ty___1t_st1ll_w0rks!th4nks_f4l4y_f0r_y0ur_4tt4ck_0n_HFE}
```

## Why it matters / defensive takeaways

قد تفشل التصاميم الجبرية عندما ينهار التركيب الصعب المقصود تحت علاقات الحقل. إذا بُنيت خريطة عامة داخل quotient ring، فيجب دائمًا اختزال المعادلات المطبوعة فعليًا تحت ذلك الخارج، ثم اختبار ما إذا كان النظام أصبح خطيًا أو منخفض الدرجة. دفاعيًا، يجب التحقق من الدرجة الجبرية الفعلية للبناء العام، لا الاكتفاء بالدرجة التي توحي بها التعابير غير المختزلة.

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*جزء من سلسلة write-ups كاملة لفعالية HTB Cyber Apocalypse 2026 «The Salt Crown».*
