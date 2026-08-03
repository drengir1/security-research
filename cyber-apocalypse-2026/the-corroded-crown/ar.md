---
title: "The Corroded Crown — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Pwn"
difficulty: "Medium"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{th3_cr0wn_h45_b33n_p01s0n3d_f0582b76c017a91b641884bc59639e66}"
tags: [pwn, heap, uaf, tcache, glibc]
lang: ar
dir: rtl
---

# The Corroded Crown

> *عندما تحطم Signet، لم تمت عهود Crownspire. لقد قُلّدت. كان The Corroded Crown هو المسبك القديم الذي شُكّلت فيه شظايا Signet أول مرة، آلية سلطة مقدسة صارت الآن صدئة وفاسدة. ما زالت الأقفال هنا تُسمى "sanctified"، لكن Rin تعرف العلامة الآن: وجه كامل، وعمود خاطئ.*

**TL;DR** — هذا تحدي heap بقائمة تضم `Forge` و`Inscribe` و`Inspect` و`Destroy`. تستدعي `Destroy` الدالة `free` على chunk لكنها تترك pointer وsize في slot، بينما لا تشترط `Inspect` و`Inscribe` أن يكون slot حيًا. ينتج عن ذلك UAF read/write: نسرّب libc من unsorted-bin chunk، ونتعلم tcache forward-pointer encoding من chunk صغير محرر، ونسمم tcache للوصول إلى `__free_hook`، ثم نكتب `system` ونحرر chunk يحتوي `cat flag.txt`.

---

## ١. Recon / first contact

احتوى الأرشيف على binary الهدف مع glibc وloader. كشفت strings القائمة كاملة:

```text
1. Forge
2. Inscribe
3. Inspect
4. Destroy
```

وجود libc المرفق حدد بيئة الاستغلال، كما احتفظ البرنامج برموز مثل `forge_relic` و`inscribe_relic` و`inspect_relic` و`destroy_relic`.

## ٢. الثغرة بلا lore

يخزن slot table لكل relic قيمة pointer وsize وlive marker. ترفض `forge_relic` التخصيص في slot حي، وتفحص `destroy_relic` live marker قبل استدعاء `free`. لكن بعد التحرير تمسح live marker فقط، ولا تمسح pointer أو size.

الأهم أن `inspect_relic` و`inscribe_relic` تتحققان من index فقط. ما زالتا تستخدمان pointer وsize القديمين من slot مدمّر. لذلك يمكن قراءة وكتابة slot بعد تحريره.

## ٣. تسريب libc وheap

خصصت chunk كبيرًا بحجم `0x500`، ثم خصصت guard chunk حتى لا يندمج مع top chunk، ثم حررت chunk الكبير وفحصت slot القديم. كشف unsorted-bin chunk المحرر مؤشرًا إلى libc arena:

```js
const arena = u64(unsorted, 0);
const libc = arena - OFF_UNSORTED;
const freeHook = libc + OFF_FREE_HOOK;
const system = libc + OFF_SYSTEM;
```

بعد ذلك استخدمت stale-inspect نفسها على tcache chunk صغير محرر لاسترجاع قيمة forward-pointer المستخدمة في تلك instance.

## ٤. Tcache poisoning إلى `__free_hook`

بعد معرفة libc، يحرر exploit قطعتين صغيرتين إلى tcache، ثم يعدّل `fd` للقطعة القديمة في رأس القائمة بحيث يعيد التخصيص التالي عنوان `__free_hook`.

```js
await inscribe(t, 22, p64(freeHook ^ key), 8);
await forge(t, 22, 8);
await forge(t, 24, 8);
await inscribe(t, 24, p64(system), 8);
```

أخيرًا، يتم تحرير chunk يحتوي `cat flag.txt`. بما أن `__free_hook` أصبح يشير إلى `system`، يتحول `free` إلى تنفيذ أمر.

## ٥. الحصول على العلم

```bash
node solve_corroded_crown.js 154.57.164.72 32018
```

```
FLAG: HTB{th3_cr0wn_h45_b33n_p01s0n3d_f0582b76c017a91b641884bc59639e66}
```

## لماذا يهم ذلك / دروس دفاعية

أخطاء lifetime في heap غالبًا أخطر من مجرد crashes. عند تحرير slot، امسح pointer وsize فورًا، واجعل كل مسار read/write يتحقق من live state قبل استخدام metadata المخزنة. تساعد hardened allocators، لكن الانضباط في إدارة object lifetime داخل التطبيق هو الإصلاح الحقيقي.

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*جزء من سلسلة write-ups كاملة لفعالية HTB Cyber Apocalypse 2026 «The Salt Crown».*
