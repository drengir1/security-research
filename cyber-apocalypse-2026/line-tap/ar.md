---
title: "Line Tap — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "ICS / Telnet"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{r7u_l1n3_74p_5n4p5h07_f3f541be05852ee86481688af6584566}"
tags: [ics, telnet, inetutils-telnetd, new-environ, argument-injection, auth-bypass, rtu]
lang: ar
dir: rtl
---

<!-- مسودة — لا يُنشر حتى انتهاء فعالية HTB Cyber Apocalypse 2026 «The Salt Crown»؛ نشر الحلول أثناء مسابقة قائمة يخالف قواعد HTB. -->

# Line Tap — تنصّت الخطّ

> *عثر كشّافة «Stormbound» على PLC مهجور من طراز RiverGate تحت أملاح Crownspire، ما زال يضخّ ماءً معالَجًا نحو أنفاق خدمة Ash-Vault. قطع حرّاس Vaultrune متحكّمه عن الإشراف المعتاد بعد تحطّم «Signet»، لكن «عادات الصيانة القديمة تترك آثارًا». جِد ما لا يزال يُجيب، واسترجِع «رمز نقطة التفتيش (checkpoint token)» الأحدث قبل أن تُطيع بوّابةٌ مختومة أخرى أمرًا مزوّرًا.*

**الخلاصة السريعة:** منفذ TCP واحد يبدو **صامتًا** — لأنه **Telnet** (`inetutils-telnetd`) يتلكّأ ~١٠ ثوانٍ في بحث reverse-DNS قبل أن يتفاوض أصلًا. يطلب `DO NEW-ENVIRON`، ويُمرِّر متغيّر البيئة `USER` الآتي من العميل مباشرةً إلى سطر أوامر `login` **دون تعقيم**. أكمِل تفاوض خيارات telnet وأرسِل `USER=-f root`، فيعمل `login` كـ`login … -f root`، الذي **يُصادِق root قسرًا دون كلمة مرور**. ثم `cat /flag.txt` ← رمز نقطة التفتيش. هذه هي ثغرة **حقن معاملات `-f`/البيئة** الكلاسيكية في telnetd.

---

## ١. المنفذ «الصامت»

يقبل المنفذ TCP لكنه لا يُجيب شيئًا للاتصالات الخام، ولا HTTP، ولا Modbus، ولا S7، ولا EtherNet/IP — كل فحصٍ قصير المهلة ينتهي بمهلة. الدليل هو *زمن الاستجابة*: أبقِ الاتصال **~١٠ ثوانٍ** فيُصدر أخيرًا:

```
ff fd 18  ff fd 20  ff fd 23  ff fd 27  ff fd 24     ...  <host> login:
```

`ff` هو **IAC** في Telnet؛ و`fd` هو **DO**. فالخادم يتفاوض على خيارات (`24 TERMINAL-TYPE, 32 TSPEED, 35 XDISPLOC, 39 NEW-ENVIRON, 36 OLD-ENVIRON`) ثم يعرض محثّ `login:` لينكس. التلكّؤ عشر ثوانٍ هو `telnetd` يجري بحث PTR على العميل — وهذا بالضبط سبب رؤية كل فحصٍ سريعٍ «لا شيء» وفشل Modbus وغيره. (أزالت Python 3.13 وحدة `telnetlib`، فعالِج IAC يدويًا.)

## ٢. الخُطّاف — `DO NEW-ENVIRON`

رفض كل الخيارات يعطي محثّ `login:` عاديًا (وكل الاعتماديّات الافتراضية تفشل — طريقٌ مسدود). لكن الخادم *يطلب* `NEW-ENVIRON`، و«عادات الصيانة القديمة تترك آثارًا» تشير إليه مباشرة. اقبل `WILL NEW-ENVIRON`، وحين يرسل الخادم `SB NEW-ENVIRON SEND`، أجِب بمتغيّر `USER`:

- `USER=root` ← يقفز المحثّ **مباشرةً إلى `Password:`** (متخطّيًا `login:`). فالـ telnetd يُغذّي قيمة `USER` إلى `login` كاسم الدخول.

كون «USER يدخل في استدعاء `login`» هو الثغرة كلها. يبني `telnetd` مصفوفة وسائط `login` ويُلحِق `USER` الذي يتحكّم به العميل **دون حارس `--`**، فقيمةٌ *تبدو كخيار* تُفسَّر كخيار.

## ٣. `USER=-f root` ← root دون كلمة مرور

`login -f <user>` يعني «سجِّل الدخول قسرًا، مُصادَقٌ عليه مسبقًا — تخطَّ كلمة المرور». إرسال قيمة متغيّر البيئة `-f root` (أو `root -f`) يجعل telnetd يستدعي `login … -f root`:

```
USER = "-f root"   →   Welcome to Ubuntu ...   root@<host>:~#     (بلا كلمة مرور)
```

صَدَفة root. ثم:

```bash
id                       # uid=0(root)
cat /flag.txt            # HTB{r7u_l1n3_74p_5n4p5h07_...}
```

(عميل IAC/NEW-ENVIRON كامل يسجّل الدخول ويقرأ الـ flag: [`solve/line_tap.py`](solve/line_tap.py).)

```
FLAG: HTB{r7u_l1n3_74p_5n4p5h07_f3f541be05852ee86481688af6584566}
```

## ٤. لماذا يهمّ هذا

درسان في صندوقٍ صغير. أولًا، **بصِم الخدمة بالسلوك لا بالمخرج الفوري فقط** — منفذٌ «ميّت» يُجيب بعد عشر ثوانٍ بـ `ff fd …` هو Telnet في منتصف التفاوض؛ وتلكّؤ reverse-DNS بصمةٌ كلاسيكية لـ`telnetd`، والاستسلام مبكرًا يُخفي الخدمة كلها. ثانيًا، هذه فئةٌ حقيقية استُغلّت تاريخيًا: **`telnetd` يُمرِّر بيئة العميل (`USER`) إلى مصفوفة وسائط `login` دون تعقيم**، فيحقن `-f<user>` علَم «مُصادَقٌ مسبقًا». وقد أصابت أجهزةً مضمَّنة وعتادَ IoT/ICS كثيرًا.

**دروس دفاعية:** لا تكشِف Telnet على عتاد OT/ICS مطلقًا؛ وإن اضطررت، رقّع/استبدِل مسار تمرير البيئة بين `telnetd` و`login`، ولا تدع سلسلةً من العميل تصل مصفوفة وسائط دون `--` وتحقّق. عامِل أي جهازٍ يعطي فيه `USER=-f root` صَدَفةً على أنه مخترَق كليًا. وفي اتجاه الـ SOC: التنبيه على مستمعي Telnet الجدد وعلى استدعاءات `login -f` يمسك هذا بالضبط.

---

*جزء من سلسلة write-ups كاملة لفعالية HTB Cyber Apocalypse 2026 «The Salt Crown».*

---

> **بقلم شاكر محمود** — HTB و Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
