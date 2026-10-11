---
title: "Rumour Spine — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Coding"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{0n3_c00rd1n4t3d_m0m3nt}"
tags: [coding, graph, max-flow, min-cut, mengers-theorem, dinic, vertex-connectivity]
lang: ar
dir: rtl
---

<!-- مسودة — لا يُنشر حتى انتهاء فعالية HTB Cyber Apocalypse 2026 «The Salt Crown»؛ نشر الحلول أثناء مسابقة قائمة يخالف قواعد HTB. -->

# Rumour Spine — عمود الإشاعة

> *«Suncourt» لا تزحف أولًا، بل تُمهِّد أولًا. تتبّعت Miren Vale سلسلة دعوات «الزحف الصامت»: منسِّقٌ لا يمسّ الرماد، بل يجدوِل فحسب، يُمرِّر إشارة تمهيدٍ عبر شبكة من الأيدي الصامتة — بائعو الشموع، خدَم الأضرحة، الكَتبة التائبون — حتى تخمد المنطقة المستهدفة ليلة وصول الزحف. كل يدٍ تُمرِّر الإشارة هي حلقةٌ تستطيع Miren كشفها.*

**الخلاصة السريعة:** تحدٍّ آخر من نوع **Coding** ذي المصحِّح الآلي. خلف السرد: لدينا **رسم بياني موجَّه (directed graph)**، ومصدر `S` (المنسِّق) وهدف `T` (المنطقة المستهدفة) **لا يمكن حذفهما**؛ والمطلوب **أقلّ عدد من العُقَد الوسيطة يجب حذفها بحيث لا يبقى أي مسار من `S` إلى `T`**. هذا هو **أدنى قطعٍ عُقَدي (minimum vertex cut)** بين `S` و`T`، وهو — بحسب **نظرية Menger** — يساوي أقصى عدد من المسارات المنفصلة عُقَديًّا (vertex-disjoint) من `S` إلى `T`، ويُحسَب عبر **max-flow** بعد **تقسيم كل عقدة إلى زوج داخلي/خارجي (node splitting)**.

---

## ١. أول تماس

نفس السطح المعروف لتحديات Coding: TCP الخام صامت، و`GET /` يُعيد محرّر Monaco (`<title>Coding</title>`, `/static/js/prompts.js`)، وترسل برنامج Python يقرأ `stdin` عبر `POST /run` — اجتز كل الاختبارات المخفية فتنقلب الاستجابة إلى `challengeCompleted: true` مع الـ flag. (راجع write-up تحدي *Toll Schedule* لأداة الـ recon والإرسال القابلة لإعادة الاستعمال.)

## ٢. المسألة بعد تجريدها من السرد

```
السطر الأول:  N E S T   (N عقدة 0..N-1، E حافة موجَّهة، المصدر S، الهدف T)
E سطرًا تالية: u v       رابط موجَّه  u -> v

اطبع: أقلّ عدد من العُقَد (عدا S و T) يجب حذفها
      لفصل كل المسارات من S إلى T.
```

مثال محلول: ٧ عُقَد، بحواف تشكّل أربعة مسارات `0→…→6` عبر `{1,3}` و`{1,4}` و`{2,3}` و`{2,4}`. لا توجد عقدة واحدة على المسارات الأربعة كلها، لكن حذف `1` و`2` يقتلها جميعًا ← الجواب **٢**.

## ٣. الفكرة — القطع العُقَدي = المسارات المنفصلة عُقَديًّا

هذه مسألة اتّصال بحذف **العُقَد** لا الحواف. النتيجة الكلاسيكية المناسبة:

> **نظرية Menger (الصيغة العُقَدية):** أدنى عدد من العُقَد الداخلية التي يفصل حذفها `S` عن `T` يساوي أقصى عدد من المسارات المنفصلة عُقَديًّا (internally vertex-disjoint) من `S` إلى `T`.

يحسب max-flow الطرف الأيمن مباشرةً — بشرط أن نجعل «المرور عبر عقدة» يكلّف وحدة سعة واحدة. الحيلة المعيارية هي **node splitting**.

## ٤. تقسيم العُقَد ← max-flow

نقسّم كل عقدة `v` إلى `v_in` و`v_out`، تربطهما حافة داخلية سعتها «تكلفة المرور عبر `v`»:

- `cap(v_in → v_out) = 1` لكل عقدة قابلة للحذف،
- `cap(v_in → v_out) = ∞` لـ `S` و`T` (لا يمكن قطعهما)،
- كل حافة أصلية `u → v` تصير `u_out → v_in` بسعة `∞` (الحواف مجانية؛ العُقَد وحدها تُقطَع).

نشغّل max-flow من **`S_out`** إلى **`T_in`**. بما أن كل حافة داخلية تحمل وحدة واحدة على الأكثر، فإن وحدة تدفق = مسار منفصل عُقَديًّا، ولا يمكن للقطع الأدنى إلا شطر الحواف الداخلية ذات السعة ١ ← **max-flow = أدنى قطع عُقَدي داخلي**. خوارزمية Dinic أسرع من الحاجة هنا (قيمة التدفق محدودة بـ `N`).

```python
import sys
from collections import deque

def main():
    d = sys.stdin.buffer.read().split()
    N, E, S, T = (int(d[i]) for i in range(4)); idx = 4
    INF = 10**9
    V = 2 * N
    g = [[] for _ in range(V)]
    def add(u, v, c):
        g[u].append([v, c, len(g[v])])
        g[v].append([u, 0, len(g[u]) - 1])
    for i in range(N):                       # v_in = 2i, v_out = 2i+1
        add(2*i, 2*i+1, INF if i in (S, T) else 1)
    for _ in range(E):
        u = int(d[idx]); v = int(d[idx+1]); idx += 2
        add(2*u+1, 2*v, INF)                 # u_out -> v_in
    src, snk = 2*S+1, 2*T

    def bfs():
        lv = [-1]*V; lv[src] = 0; q = deque([src])
        while q:
            u = q.popleft()
            for e in g[u]:
                if e[1] > 0 and lv[e[0]] < 0:
                    lv[e[0]] = lv[u]+1; q.append(e[0])
        return lv
    def dfs(u, f, lv, it):
        if u == snk: return f
        while it[u] < len(g[u]):
            e = g[u][it[u]]
            if e[1] > 0 and lv[e[0]] == lv[u]+1:
                r = dfs(e[0], min(f, e[1]), lv, it)
                if r: e[1] -= r; g[e[0]][e[2]][1] += r; return r
            it[u] += 1
        return 0

    flow = 0
    sys.setrecursionlimit(1_000_000)
    while True:
        lv = bfs()
        if lv[snk] < 0: break
        it = [0]*V
        while (f := dfs(src, INF, lv, it)): flow += f
    print(flow)

main()
```

على المثال يُعيد الكود **٢** (مساران منفصلان `0→1→3→6` و`0→2→4→6`، ولا يوجد ثالث). أرسِله إلى `/run` ← تنجح كل الاختبارات المخفية.

```
FLAG: HTB{0n3_c00rd1n4t3d_m0m3nt}
```

## ٥. لماذا يهمّ هذا

التحدي كله مسألة *تمييز*: «أقلّ عدد من الفاعلين يجب حذفهم لكسر كل مسار بين فاعلَين مثبَّتَين» هو **اتّصال العُقَد (vertex connectivity)** من الكتاب المدرسي، واختزال max-flow بتقسيم العُقَد هو الخطوة التي تحوّله من «يبدو NP» إلى Dinic في ثلاثين سطرًا. النموذج نفسه هو تمامًا كيف يفكّر المدافِع في **نقاط الاختناق (choke points)**: أصغر مجموعة من المضيفين/الهويّات يجب عزلها لقطع كل طريق للمهاجم من موطئ القدم إلى «جوهرة التاج» — ونظرية Menger هي الرياضيّات تحت «تقليل مسارات الهجوم» في أدوات الأمن القائمة على الرسوم البيانية (تحليل بأسلوب BloodHound، وتجزئة الشبكات).

**الدرس الدفاعي:** حين يُسأَل «ما أصغر شيء يجب كسره/حمايته لفصل *كل* الطرق بين A و B»، فكِّر في **min-cut**، وتذكّر تقسيم العُقَد حين يكون المحذوف *عقدة* لا *حافة*.

---

*جزء من سلسلة write-ups كاملة لفعالية HTB Cyber Apocalypse 2026 «The Salt Crown».*

---

> **بقلم شاكر محمود** — HTB و Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
