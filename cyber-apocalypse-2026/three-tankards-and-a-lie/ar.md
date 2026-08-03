---
title: "Three Tankards and a Lie — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Coding"
difficulty: "Very Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{n3v3r_pl4ys_4lw4ys_w4tch3s}"
tags: [coding, simulation]
lang: ar
dir: rtl
---
# Three Tankards and a Lie — HTB Cyber Apocalypse 2026: The Salt Crown

## الملخص السريع

تحدٍّ من فئة Coding في ثوب «لعبة الأقداح» في حانة. وراء القصّة تكمن **محاكاة عمليات تبديل (swap simulation)**: لدينا `N` قدحًا، و`M` عملية تبديل للمواضع تُطبَّق بالترتيب، و`Q` استعلامًا؛ والمطلوب لكلّ موضع بداية `p` تحديد الموضع النهائي للعنصر الذي انطلق منه. نرسل برنامجًا بنمط stdin→stdout إلى المسار `/run` في محرّر المتصفّح، فيُشغِّله على اختبارات مخفيّة ويُعيد الـ flag عند النجاح.

---

## 1. الاستطلاع (Recon)

تُشغَّل النسخة على صورة `IP:PORT` مع ملاحظة «Play through the browser». القراءة المباشرة عبر TCP لا تُرجع شيئًا، والتحقيق بسطرٍ فارغ يتوقّف — أي أنّها ليست خدمة بنمط `nc`. طلب HTTP بسيط يكشف حقيقتها:

```bash
printf 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n' | ncat HOST PORT
# HTTP/1.1 200 OK — Server: Werkzeug — <title>Coding</title> — monaco-editor — /static/js/prompts.js
```

إنّها فئة **Coding** الكلاسيكية في HTB: تطبيق Flask يستضيف محرّر أكواد Monaco. ترسل الواجهة محتوى المحرّر إلى `/run`، وتكشف الـ flag عند النجاح:

```js
fetch("/run", { method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ code, language }) })
.then(r => r.json())
.then(data => { if (data.challengeCompleted) document.getElementById('flag').innerHTML = data.flag; });
```

فيتلخّص كلّ شيء في: **اكتب برنامجًا صحيحًا، أرسله إلى `/run`، اقرأ `data.flag`.** لا استغلال ويب. والقوالب الأوّلية في `/static/js/prompts.js` تؤكّد تعاقد **stdin ← stdout**.

## 2. المسألة مجرَّدةً من القصّة

```
السطر 1:  N M Q          (الأقداح 1..N؛ القدح i يحمل ابتداءً العنصر i)
الـ M:    a b            تبادُل محتوى الموضعين a و b (بالترتيب)
الـ Q:    p              الموضع النهائي للعنصر الذي بدأ عند p
الخرج:    Q سطرًا        موضعٌ نهائي لكلّ استعلام
```

مثال:

```
الدخل:            الخرج:
5 4 2             4
1 3               3
2 4
3 5
4 1
3
5
```

العنصر الذي بدأ عند 3: `(1,3)`→1، لا يمسّه `(2,4)`/`(3,5)`، ثمّ `(4,1)`→4. والعنصر الذي بدأ عند 5: لا يمسّه إلّا `(3,5)`→3، ولا شيء بعده يمسّ 3.

## 3. الحل

نتتبّع كلّ عنصرٍ مُستعلَم عنه على حدة: نسير عبر قائمة التبديلات بمؤشّر `cur = p`؛ عند كلّ تبديل `(a,b)`: إن كان `cur == a` صار `b`، وإلّا إن كان `cur == b` صار `a`، وإلّا بقي كما هو.

```python
import sys
data = sys.stdin.read().split()
i = 0
n = int(data[i]); m = int(data[i+1]); q = int(data[i+2]); i += 3
swaps = []
for _ in range(m):
    a = int(data[i]); b = int(data[i+1]); i += 2
    swaps.append((a, b))
out = []
for _ in range(q):
    p = int(data[i]); i += 1
    cur = p
    for a, b in swaps:
        if cur == a: cur = b
        elif cur == b: cur = a
    out.append(str(cur))
print("\n".join(out))
```

التعقيد `O(Q·M)` — سريعٌ جدًّا لهذا المستوى. (للمدخلات الكبيرة: ركّب التبديلات مرّة واحدة في مصفوفة تبديل وأجب عن كلّ استعلام بزمن `O(1)`؛ غير ضروري هنا.)

## 4. الحصول على الـ Flag

نرسل عبر المسار `/run` ذاته:

```python
import json, urllib.request
body = json.dumps({"code": open("solve.py").read(), "language": "python"}).encode()
req = urllib.request.Request("http://HOST:PORT/run", data=body,
                             headers={"Content-Type": "application/json"})
print(urllib.request.urlopen(req, timeout=60).read().decode())
# -> {"challengeCompleted": true, "flag": "HTB{n3v3r_pl4ys_4lw4ys_w4tch3s}", "result": {}}
```

```
FLAG: HTB{n3v3r_pl4ys_4lw4ys_w4tch3s}
```

## 5. لماذا يهمّ ذلك / خلاصات دفاعية

- **حدِّد طبيعة الخدمة قبل مهاجمتها.** منفذ TCP صامتٌ يردّ على HTTP هو مُصحِّح برمجي لا هدف pwn — تحقيقٌ واحد (`GET /`) يحسم الأمر ويوفّر كثيرًا من التخمين.
- النصّ الروائي **مواصفاتٌ صريحة**: «الخلط والتبديل… تحت أيّ قدح تستقرّ الرسالة» يتطابق مع تتبّع التبديلات (permutation tracking).
- قابلية إعادة الاستخدام: كلّ تحدّيات Coding في هذه المسابقة تشترك في مُصحِّح Flask نفسه على `/run` — احتفظ بأداة إرسال مكتوبة وأعِد استخدامها.

---

*جزء من سلسلة شروح HTB Cyber Apocalypse 2026 «The Salt Crown».*

</div>

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
