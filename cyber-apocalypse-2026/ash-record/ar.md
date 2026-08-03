---
title: "Ash Record — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Coding"
difficulty: "Medium"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{th3_h4ml3t_w4s_k3pt_n0t_burn3d}"
tags: [coding, algorithms, greedy]
lang: ar
dir: rtl
---
# Ash Record — HTB Cyber Apocalypse 2026: The Salt Crown

## الملخص السريع

نفس الـ **coding judge** في المتصفّح المُستخدَم في بقيّة تحدّيات Coding (نرسل الكود إلى `/run` فنحصل على الـ flag عند اجتياز الاختبارات المخفيّة). المطلوب **مطابقة مُتتالية جزئية (subsequence) مع قيد فجوة زمنية**: إيجاد أطول بادئة (prefix) من تسلسل الإخلاء يمكن مطابقتها — بالترتيب — عبر بقايا مرتّبة حسب الطابع الزمني (timestamp)، بحيث تتباعد العناصر المتتالية المُطابَقة زمنيًّا بمقدار `min_gap` على الأقل. يحلّها مرورٌ جشِعٌ (greedy) واحد على النحو الأمثل.

---

## 1. الاستطلاع (Recon)

البنية مطابقة لبقيّة تحدّيات Coding: صفحة Flask بمحرّر Monaco تُرسل `{code, language}` إلى `/run` وتكشف `data.flag` عند النجاح. التعاقد **stdin ← stdout**، ولا حاجة لأيّ استغلال ويب؛ التحدّي كلّه خوارزمية.

## 2. المسألة مجرَّدةً من القصّة

```
السطر 1:  N P min_gap    عدد البقايا N، طول التسلسل P، أدنى فجوة زمنية
السطر 2:  P سلاسل        تسلسل الإخلاء (أنواع المواد، بالترتيب)
الـ N:    t material     بقيّة لكلٍّ (طابع زمني + نوع)؛ غير مرتّبة زمنيًّا
الخرج:    عددٌ صحيح       أقصى عددٍ من الخطوات من بداية التسلسل يمكن تأكيده عبر
                        مُتتالية جزئية من البقايا بفجوات متتالية ≥ min_gap
```

مثال:

```
الدخل:                 الخرج:
5 4 3                  4
ash rope oil ash
1 ash
4 rope
7 oil
10 ash
11 rope
```

التسلسل `ash, rope, oil, ash` و`min_gap = 3`: ‏t=1 ash ← t=4 rope (فجوة 3) ← t=7 oil (فجوة 3) ← t=10 ash (فجوة 3). تأكّدت الخطوات الأربع → `4`. (البقيّة عند t=11 غير مستخدَمة.)

## 3. الحل

مطابقةُ أطولِ بادئةٍ لمُتتالية جزئية إزاء هدفٍ ثابت، مع كون كلّ اختيارين متتاليين متباعدين زمنيًّا بمقدار `min_gap` على الأقل.

1. **رتّب البقايا حسب الطابع الزمني** (تصل غير مرتّبة، وشرط «بالترتيب» زمنيّ).
2. **مرورٌ جشِعٌ واحد:** احتفظ بمؤشّر `step` (داخل الهدف) و`last` (زمن آخر مُطابَقة). لكلّ بقيّة بترتيبها الزمني: إن طابقت المادّة المطلوبة عند `step` **و** (‏`step == 0` أو `t − last ≥ min_gap`) فخُذها: زِد `step`، واجعل `last = t`. توقّف عند `step == P`.
3. الجواب هو `step`.

**لماذا الجشِع أمثل؟** أخذُ أبكر بقيّةٍ صالحة عند كلّ خطوة يُصغّر `last`، وهذا لا يفعل إلّا أن يُرخي القيد `t − last ≥ min_gap` لكلّ خطوةٍ لاحقة — حُجّة تبديل كلاسيكية. الاختيار الأبكر يَغلِب أيّ اختيارٍ لاحق بمعنى الهيمنة الضعيفة، وقيد الفجوة يعزّز ذلك.

```python
import sys
data = sys.stdin.read().split()
i = 0
n = int(data[i]); p = int(data[i+1]); g = int(data[i+2]); i += 3
seq = data[i:i+p]; i += p
res = []
for _ in range(n):
    t = int(data[i]); m = data[i+1]; i += 2
    res.append((t, m))
res.sort(key=lambda x: x[0])
step = 0; last = None
for t, m in res:
    if step < p and m == seq[step] and (step == 0 or t - last >= g):
        last = t; step += 1
        if step == p: break
print(step)
```

التعقيد: `O(N log N)` للترتيب و`O(N)` للمرور. الحالات الحدّية: دخلٌ غير مرتّب (الترتيب يعالجه)، والمُطابَقة الأولى بلا قيد فجوة (‏`step == 0`)، وتساوي الطوابع الزمنية يُعالَج بترتيبها الزمني.

## 4. الحصول على الـ Flag

نرسل إلى `/run`، فيُعيد:

```json
{"challengeCompleted": true, "flag": "HTB{th3_h4ml3t_w4s_k3pt_n0t_burn3d}", "result": {}}
```

```
FLAG: HTB{th3_h4ml3t_w4s_k3pt_n0t_burn3d}
```

## 5. لماذا يهمّ ذلك / خلاصات دفاعية

- **اختزل القصّة إلى ثوابت رياضية.** «لا تحدث أيّ مرحلة أسرع من ذلك» هي حرفيًّا `t − last ≥ min_gap`؛ و«مطابقته بالترتيب» مطابقةُ مُتتالية جزئية؛ و«أطول بادئة يمكن تأكيدها» دالّة الهدف.
- **سَمِّ المسألة الكلاسيكية.** إدراك أنّها مطابقةُ مُتتالية جزئية مقيَّدة بفجوة يُعطي فورًا خوارزمية الجشِع وبرهان أمثليّتها دون حاجةٍ إلى البرمجة الديناميكية (DP).
- رتِّب دائمًا حين يقول النصّ «بالترتيب» بينما الدخل «ليس بالضرورة مُرتَّبًا».

---

*جزء من سلسلة شروح HTB Cyber Apocalypse 2026 «The Salt Crown».*

</div>

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
