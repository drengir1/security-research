---
title: "Toll Schedule — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Coding"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{th3_p4ss_pr3f3rs_0n3_b4nn3r}"
tags: [coding, algorithms, dynamic-programming, assignment-problem, greedy]
lang: ar
dir: rtl
---

# Toll Schedule — جدول العبور

> *ممرّ Stonepass لم يعد يُغلق بسبب الطقس، بل يُغلق بذريعة كلمات مستعارة من الطقس — «غارات»، «انهيارات ثلجية»، «حفظ النظام» — بينما الجدول الحقيقي تحته يحابي جهةً على أخرى: قوافل رايةٍ ما تعبر بسلاسة، وأخرى تتكدّس في الثلج حتى يغيب النهار.*

**الخلاصة السريعة:** تحدٍّ من فئة **Coding** متنكّر في هيئة قصة عن نقطة تفتيش جبلية متلاعَب بها. خلف السرد تكمن مسألة **تحسين (optimization)** نظيفة: خصّص لكل قافلة خانة تصريح (clearance) مميّزة لا تُفتَح قبل وصول القافلة، بحيث يكون **مجموع زمن الانتظار الكلّي أدنى ما يمكن**. المفتاح هو إدراك أن الانتظار الكلّي يعتمد فقط على *أيّ* أوقات فتحٍ نختارها — فتنهار المسألة إلى «اختر أرخص مجموعة صالحة من أوقات الفتح»، وتُحَل عبر برمجة ديناميكية (dynamic programming) صغيرة بتعقيد `O(G·N)`.

---

## ١. أول تماس

يمنحك التحدي عنوان IP:port مع ملاحظة «Play through the browser». الاتصال عبر TCP الخام لا يُرجِع شيئًا، لكن طلب HTTP يكشف الحقيقة:

```bash
printf 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n' | ...
# HTTP/1.1 200 OK  Server: Werkzeug/3.1.3
# <title>Coding</title> ... monaco-editor ... /static/js/prompts.js
```

إنه تصنيف **Coding** المعروف في HTB: محرّر أكواد ويب مبني على Monaco. تكتب برنامجًا يقرأ من `stdin`، وترسله عبر `POST /run` بحمولة `{code, language}`، فيشغّله الخادم على حالات اختبار مخفية. اجتزها كلها فتنقلب الاستجابة إلى `challengeCompleted: true` وتُسلّمك الـ flag.

اللغة الافتراضية هي Python، والقالب المبدئي يكتفي بطباعة مدخلاته — إذًا كل العمل في الخوارزمية.

## ٢. المسألة بعد تجريدها من السرد

```
السطر الأول:  N G          (N قافلة، G تصريحًا، بشرط G >= N)
السطر الثاني: N أعداد       زمن وصول كل قافلة
السطر الثالث: G أعداد       زمن فتح كل تصريح

القواعد:
- لا يجوز للقافلة إلا تصريح يُفتَح في زمن ≥ زمن وصولها.
- كل قافلة → تصريح واحد بالضبط؛ كل تصريح → قافلة واحدة على الأكثر.
- يُضمَن وجود تخصيص صالح.

اطبع: أدنى مجموع لزمن الانتظار، حيث
      wait(قافلة) = (زمن فتح التصريح المخصَّص) − (زمن وصول القافلة)

الحدود: 1 <= N <= 1200, N <= G <= 1500,
        أزمنة الوصول في [1,200]، أزمنة الفتح في [1,220].
```

مثال: أزمنة الوصول `2 4 6 9`، أزمنة الفتح `3 5 8 11` ← الجواب `6`.

## ٣. الفكرة المحورية

مجموع الانتظار لأي تخصيص هو:

```
Σ (opening_i − arrival_i)  =  Σ (أوقات الفتح المختارة)  −  Σ (كل أوقات الوصول)
```

بما أن كل قافلة تُخصَّص دائمًا، فإن **`Σ arrivals` ثابت**. لذا فإن تقليل الانتظار الكلّي يكافئ تمامًا **تقليل مجموع أوقات الفتح التي نختارها** — والاقتران (pairing) نفسه لا يؤثّر في التكلفة، ما دام يوجد اقتران صالح.

فتصير المسألة: *اختر `N` من أصل `G` أوقات فتح بأقلّ مجموع، بحيث يبقى اقتران صالح ممكنًا.*

**شرط الصلاحية:** إذا رتّبنا أوقات الوصول تصاعديًا `a[0] ≤ … ≤ a[N-1]` ورتّبنا أوقات الفتح المختارة تصاعديًا `o[0] ≤ … ≤ o[N-1]`، فإن التخصيص الصالح (واحد-لواحد) موجود **إذا وفقط إذا كان `o[i] ≥ a[i]` لكل `i`** (نُزاوِج الوصول الـ i-صغرًا مع الفتح الـ i-صغرًا). هذه هي حجّة التبادل/Hall المعيارية لحالة «كل عنصر يقبل أي خانة قيمتها ≥ قيمته».

## ٤. البرمجة الديناميكية

نريد أقل مجموع لمتتالية جزئية متزايدة من أوقات الفتح المرتّبة «تغطّي» أوقات الوصول المرتّبة. نرتّب الطرفين تصاعديًا ثم نطبّق DP على غرار knapsack:

- `dp[k]` = أدنى مجموع لأوقات الفتح يكفي لمُزاوَجة أصغر `k` من أوقات الوصول.
- لكل زمن فتح `o` (تصاعديًا)، ولكل `k` من الأعلى للأدنى: إن كان `dp[k-1]` قابلًا للوصول و`o ≥ a[k-1]` فإن `dp[k] = min(dp[k], dp[k-1] + o)`.

المرور على `k` تنازليًا يضمن استخدام كل زمن فتح مرة واحدة على الأكثر. الجواب هو `dp[N] − Σ arrivals`. التعقيد `O(G·N) ≈ 1.8M`، وهو تافه.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    g = int(data[idx]); idx += 1
    arr   = [int(data[idx + i]) for i in range(n)]; idx += n
    opens = [int(data[idx + i]) for i in range(g)]; idx += g
    arr.sort()
    opens.sort()

    INF = float('inf')
    dp = [INF] * (n + 1)
    dp[0] = 0
    filled = 0
    for o in opens:
        top = min(filled + 1, n)
        for k in range(top, 0, -1):
            prev = dp[k - 1]
            if prev != INF and o >= arr[k - 1]:
                v = prev + o
                if v < dp[k]:
                    dp[k] = v
        if filled < n and dp[filled + 1] != INF:
            filled += 1
    print(dp[n] - sum(arr))

main()
```

تتبّع المثال: أوقات الفتح المختارة `{3,5,8,11}` مجموعها `27`، ومجموع أوقات الوصول `21`، فالجواب `27 − 21 = 6`. ✓

## ٥. الحصول على الـ flag

نرسل الحل إلى نفس نقطة `/run` التي يستعملها الـ IDE في المتصفح:

```python
import socket, json
code = open("sol.py").read()
body = json.dumps({"code": code, "language": "python"}).encode()
s = socket.socket(); s.connect(("<host>", <port>))
s.sendall(b"POST /run HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\n"
          b"Content-Length: " + str(len(body)).encode() + b"\r\nConnection: close\r\n\r\n" + body)
# -> {"challengeCompleted": true, "flag": "HTB{...}", ...}
```

تنجح جميع الاختبارات المخفية من أول محاولة.

```
FLAG: HTB{th3_p4ss_pr3f3rs_0n3_b4nn3r}
```

## ٦. لماذا يهمّ هذا

الصعوبة كلها في *رؤية الانهيار*: مسألة تخصيص/مزاوَجة تبدو وكأنها تحتاج خوارزمية Hungarian أو min-cost-flow، وهي في الحقيقة إعادة صياغة من سطر واحد (`cost = Σopenings − const`) زائد DP من الكتاب المدرسي. متى كانت التكلفة جمعيّة (additive) فوق تقابُل (bijection)، اسأل دائمًا: «هل يهمّ الاقتران أصلًا، أم فقط المجموعة التي أختارها؟». هنا لا يهمّ — وهذا يحوّل حدس `O(N³)` إلى `O(N·G)`.

---

*جزء من سلسلة write-ups كاملة لفعالية HTB Cyber Apocalypse 2026 «The Salt Crown».*

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
