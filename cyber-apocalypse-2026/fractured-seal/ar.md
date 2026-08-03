---
title: "Fractured Seal — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Crypto"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{r3c0v3r1ng_RSA_k3ys___l1k3___Me0w___me0o00o0o0w___Me0w}"
tags: [crypto, rsa, coppersmith, pem]
lang: ar
dir: rtl
---

# Fractured Seal

> *نجت واحدة من أقدم لفائف المفاتيح في Registry بعد سقوط Crownspire، لكن الزمن والنار لم يتركا إلا شذرات من كتابتها. لا يحتاج الختم أن يكون كاملاً كي يتذكر الباب الذي فتحه يوماً.*

**TL;DR** — كان هذا تحدي استعادة مفتاح RSA من ملف PEM تالف. أعطى بادئ base64 الظاهر بنية DER ومعظم modulus، بينما فك ترميز جزء لاحق إلى نهاية أحد الأعداد وبايتات عليا من `q`. بعد إعادة بناء احتمالات modulus والجزء المعروف من بداية `q`، استُخدم small-root recovery لتفكيك `n`. وبوجود `p` و`q` أعدت بناء `d` وفككت `flag.enc` للحصول على العلم.

---

## ١. النظرة الأولى

احتوى الأرشيف على `encrypt.py` و`fractured_seal.pem` و`flag.enc`. كان سكربت التشفير يولد عددين أوليين بطول 1024 بت، ويصدر مفتاح RSA private key بصيغة PKCS#1، ثم يشفر العلم مباشرة عبر `pow(m, e, n)`. كان ملف PEM محجوباً بكثير من `*`، لكن أطوال الأسطر ووسوم DER بقيت مفيدة.

## ٢. المشكلة بعد إزالة الغلاف القصصي

لم يكن من الضروري إعادة بناء PEM كاملاً. ترمز PKCS#1 الأعداد بترتيب ثابت، لذلك حدد بادئ base64 المعروف حقل modulus، وبدأ الجزء الأوسط الناجي عند حد كتلة base64. احتوى ذلك الجزء على ترويسة ASN.1 `INTEGER` تليها بايتات عليا كثيرة من عدد أولي بطول 1024 بت، وهذا كافٍ لهجوم small root بأسلوب Coppersmith.

## ٣. المنهج والحل

حللت بادئ DER السليم، وجربت حرف base64 واحداً مفقوداً لإكمال modulus، وفككت ترميز جزء العدد الأولي الناجي، ثم حللت البتات الدنيا المفقودة. لم يستعد LLL اليدوي الأول الجذر، لذلك ثبت `sympy` مع `python-flint` واستخدمت مسار LLL دقيقاً على مصفوفات صحيحة. تم نسخ أداة الحل القابلة للإعادة إلى `solve/solve_fractured_seal.py`.

```python
q = small_roots_linear_factor(N, q_known, X, p_low=p_low)
d = invmod(E, (p - 1) * (q - 1))
```

## ٤. النتيجة

```
FLAG: HTB{r3c0v3r1ng_RSA_k3ys___l1k3___Me0w___me0o00o0o0w___Me0w}
```

## لماذا يهم ذلك / الدروس الدفاعية

إن التسريب الجزئي لمادة مفتاح RSA private key قد يكون كارثياً. يجب التعامل مع ملفات PEM/DER التالفة كأسرار إذا كشفت بنية modulus وقدراً كافياً من البتات العليا لأحد الأعداد الأولية، ولا ينبغي افتراض أن الاستبدال النصي بالأحرف يحمي السر.

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*جزء من سلسلة write-ups كاملة لفعالية HTB Cyber Apocalypse 2026 «The Salt Crown».*

