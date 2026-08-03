---
title: "False Witness — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Crypto"
difficulty: "Very Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{___l34k1ng_b1ts_0n3_by_0n3___}"
tags: [crypto, oracle, aes, subgroup]
lang: ar
dir: rtl
---

# False Witness

> *تعرف Caldrin Vowmark أن ليس كل ختم يستحق التصديق. بعض العلامات ما زالت تحمل ثقل عهد حي، وأخرى تقلده بما يكفي لخداع النظرة الأولى.*

**TL;DR** — كان هذا تحدي Crypto قصيراً مبنياً على oracle. كانت الخدمة تشفر العلم بمفتاح AES-256 عشوائي، ثم تسمح لي باختيار generator المستخدم لبناء جدول public key. اختيار `G = P - 1` جعل كل قيمة public-key حقيقية تنهار إلى `1` أو `P-1`، بينما القيم العشوائية المزيفة لا تطابقهما عملياً. باستعلام 256 موضعاً استعدت المفتاح بتاً بتاً وفككت تشفير العلم.

---

## ١. النظرة الأولى

أظهر الملف `server.py` الآلية كاملة: كانت `KEY_BITS` مشتقة من مفتاح AES عشوائي بطول 256 بت، وكانت `H(msg)` تساوي `pow(G, msg, P)`، وكل نتيجة من oracle كانت إما عدداً عشوائياً بطول 256 بت عندما يكون البت `0`، أو إحدى قيمتي public-key عندما يكون البت `1`. كانت الخدمة تطلب `G` قبل توليد المفاتيح، لذلك كان هذا المعامل تحت سيطرتي.

## ٢. المشكلة بعد إزالة الغلاف القصصي

كان الكود يفترض أن مخرجات public-key لا يمكن تمييزها عن الأعداد العشوائية. هذا صحيح فقط مع generator جيد. عند اختيار `G = P - 1` يصبح الأس مجرد فحص زوجية: `(-1)^s mod P`، لذلك تكون كل قيمة public-key حقيقية واحدة من علامتين صغيرتين. بهذا يتحول oracle إلى تسريب مباشر للبتات.

## ٣. المنهج والحل

اتصلت مرة واحدة، وأرسلت `P-1` كـ generator، ثم استعلمت المواضع `0..255` وأعدت بناء المفتاح بالترتيب نفسه MSB-first المستخدم في `f"{int.from_bytes(KEY):0256b}"`. بعد ذلك استخدمت AES-256-ECB لفك تشفير ciphertext الظاهر في البداية، وتحققت من النتيجة بصيغة `HTB{...}`. تم نسخ أداة الحل القابلة للإعادة إلى `solve/solve_false_witness.js`.

```python
const G = P - 1n;
const bit = value === 1n || value === G ? "1" : "0";
```

## ٤. النتيجة

```
FLAG: HTB{___l34k1ng_b1ts_0n3_by_0n3___}
```

## لماذا يهم ذلك / الدروس الدفاعية

لا تسمح للمهاجم باختيار معاملات المجموعة cryptographic group parameters من دون تحقق. إذا كان البروتوكول يعتمد على صعوبة generator، فيجب فرض subgroup membership ورفض العناصر ذات الرتبة الصغيرة مثل `1` و`-1`.

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*جزء من سلسلة write-ups كاملة لفعالية HTB Cyber Apocalypse 2026 «The Salt Crown».*

