---
title: "Phantom Burn — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Secure Coding"
difficulty: "Hard"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{gh0st_t0uching_sh4rds_db894016e39ce149e0951a01b34e66dd}"
tags: [secure-coding, blockchain, solidity, viem, provenance, ecrecover, signatures, defensive, patch-review]
lang: ar
dir: rtl
---


# Phantom Burn — الاحتراق الشبحي

> *يحمل Caldrin Vowmark إيصالًا يجتاز كل «وزن» في الـ Ash-Vault — الأختام مطابقة، والسجلّ موافق، وسلسلة الشهود سليمة — ومع ذلك لم يُصدره أيّ حارس شرعيّ قطّ. وحين يُنجَز الحرق التالي، يبدأ تحويلٌ مختوم لحزمة مصدر الخزنة. فإن قُبِل التزوير أولًا، ملَكت يدٌ خفيّة المصدر، وصارت تُصنّع إيصالات تبدو مشروعة لكل مُتحقِّق في Eastreach إلى الأبد.*

**الخلاصة السريعة:** تحدٍّ من فئة **Secure Coding**، لا تحدّي استغلال: تفوز بأن **تُصلِح** الثغرة وتدفع الإصلاح ليقبله مُصحِّح آلي. النظام تطبيق بلوكتشين صغير (عقد Solidity باسم `ShardRegistry` + خدمتان خارج السلسلة مكتوبتان بـ Node/viem)، وفيه تُبنى مصادقة «الإيصال» بالكامل من **بيانات سجلّ السلسلة العامة (public chain-log data)**، فمن يستطيع *قراءة* السلسلة يستطيع تلفيق إيصال يفتح حزمة المصدر. الإصلاح الصحيح له ثلاثة أجزاء يصرّ عليها المُصحِّح: (١) توقّف عن نشر ختم قابل للاستبدال على السلسلة — وابعث **التزامًا (commitment)** غير حسّاس بدله؛ (٢) أعِد بناء السلطة خارج السلسلة من **حقائق موثَّقة من السلسلة**؛ (٣) — وهذا ما يعبر المرحلة الأخيرة — اطلب من المتصل أن **يُثبت امتلاكه لمفتاح المالك بتوقيع (signature) على مُعرّف الإيصال**، لأن الإيصال نفسه علنيّ. مقاربتان مغريتان تفشلان كلتاهما هنا — ومخرجات المُصحِّح نفسها تقول لك لماذا بالضبط، وهذا هو الدرس الحقيقي للتحدي.

---

## ١. أول تماس — السطح

تكشف الحاوية منفذ HTTP واحدًا يقدّم ثلاثة أشياء في آنٍ واحد:

- **متصفّح مستودع** بنمط Gitea — `/tree/<branch>` و`/commits/<branch>` و`/pulls` و`/pull/<n>`؛
- **التطبيق الشغّال** تحت `/app`؛
- عرّافة حالة: `GET /flag` تُرجِع نتيجتك، لا الـ flag (بعد):

```json
{"STATUS":"NOT SOLVED","FLAG":"HTB{...REDACTED...}",
 "HARD_SCORE":0,
 "SOFT_SCORE":{"code_quality":0,"security_reasoning":0,"patch_correctness":0}}
```

تستنسخ المستودع ببيانات اعتماد مطبوعة في الـREADME، ثم تُصلِح، ثم **تدفع إلى فرع `developer`**. كل دفعة تفتح تلقائيًا طلب سحب (PR) يُصحَّح على مرحلتين:

1. **SOFT** — مُراجِع لغويّ (LLM) يقرأ *الفرق (diff)* ورسالة الكوميت، فيقبل أو يرفض، ويعطي درجات `code_quality / security_reasoning / patch_correctness`.
2. **HARD** — إن قبِل الـsoft فقط، تعمل ثلاث مراحل وظيفية: **STAGE 1** تحليل ساكن، **STAGE 2** عمل النهايات (endpoints)، **STAGE 3** السيناريو الأمني. «Application restarted» + STAGE 1 + STAGE 2 = 50 نقطة؛ وSTAGE 3 = النقاط العشر الأخيرة.

يتطلّب الفوز **HARD 60/60** و**SOFT ≥ 28/40** (الهدف `14/14/9`). وعند النجاح تنقلب `/flag` إلى `SOLVED` وتُرجِع الـ flag الحقيقي.

```bash
git clone http://htb_developer:HTBDeveloperPassword@<IP>:<PORT>/git/core_application.git
```

**أثمن عادة هنا:** اقرأ `/pulls/<n>` بعد كل دفعة. المُراجِع يكتب ملاحظات نثرية، والاختبارات الصلبة تطبع أسطر `[-] STAGE n: <السبب>` بالحرف. تلك الملاحظات هي *الحقيقة الأرضية* — وهي تتفوّق على أي دليل خارجي.

## ٢. قاعدة الشيفرة بعد تجريدها من السرد

```
app/               ← «مكتب الخزنة»: يقدّم الإيداعات ويمنح القدرات
  src/routes.ts  src/sourceVault.ts  src/chain.ts  src/config.ts  src/db.ts  ...
archive-service/   ← «الخزنة السفلى»: تتحقق من الإيصالات        ← الثغرة هنا
  src/chainReceipt.ts  src/routes.ts  src/receiptStore.ts  src/config.ts
contracts/         ← Solidity
  src/ShardRegistry.sol  src/ReceiptVerifier.sol  interfaces/IShardRegistry.sol
db/schema.sql   tools/unlock-source.mjs   deployments/local.json
```

السلسلة عقدة **anvil** واحدة. يُودَع «الشظيّة (shard)» على السلسلة عبر `ShardRegistry.fileShard(shardId, uri, archiveKey)`، التي (في النسخة المعطوبة) تبعث:

```solidity
// ShardRegistry.sol المعطوب
bytes32 unlockSeal = keccak256(abi.encodePacked("PHANTOM_BURN_ARCHIVE:", archiveKey));
emit ShardFiled(msg.sender, shardId, uri, unlockSeal, nonce);   // ← الختم منشور على السلسلة
```

وبوّابة الأرشيف «تتحقق» من الإيصال المُقدَّم هكذا:

```ts
// archive-service/src/chainReceipt.ts المعطوب
export async function verifyReceipt(_config, _principal, receipt) {
  if (!receipt.txHash?.startsWith("0x") || !receipt.owner?.startsWith("0x")
      || !receipt.shardId?.startsWith("0x")) return { ok:false };
  return { ok:true, receiptId: receiptId(receipt) };   // يقبل أي إيصال حسن الشكل
}
```

## ٣. الثغرة

يتضافر عطبان:

- **المُتحقِّق لا يسأل السلسلة إطلاقًا.** يفحص *شكل* الحقول (`startsWith("0x")`) — لا يفتح اتصال RPC قط، ولا يستعمل الـregistry المُعدّ، ولا يتحقق من العقد الذي بعث اللوغ. فأي إيصال ملفَّق بحقول ذات شكل معقول يُقبَل.
- **السلسلة تنشر سرًّا حامِلًا (bearer secret).** يُبعَث `unlockSeal` في `ShardFiled` وتُرجِعه `shardOf`، والخدمات تعامل *تقديم الختم* كأنه مصادقة. لكن الختم بيانات حدثٍ علنية — أي مراقب يرفعه مباشرةً من السلسلة.

المحصّلة: **السلطة تُجمَّع من مادةٍ يرسلها المتصل ومن قيمةٍ قابلة للاستبدال تنشرها السلسلة نفسها.** فإيصال «شبحيّ» — مُعاد بناؤه بالكامل من بيانات سجلّ السلسلة العامة — يجتاز كل فحص محلّي ويسحب حزمة مصدر الـ Ash-Vault، تمامًا كما يحذّر السرد.

## ٤. طريقان مسدودان يستبعدهما المُصحِّح

مقاربتان بديهيّتان تفشلان كلتاهما — والأهمّ أن المُصحِّح يخبرك بذلك. قراءة هذه الملاحظات هي *جوهر* التحدي.

**الطريق المسدود الأول — «أبقِ الختم وتحقّق من الصورة الأصلية».** من الطبيعي معاملة الختم كأنه علنيّ «بالتصميم» ومحاولة إصلاح المُتحقِّق وحده: إبقاء `unlockSeal` على السلسلة وفحص الصورة الأصلية (preimage) للـ `archiveKey` مقابله. على هذا المُصحِّح هذا طريق مسدود — كل دفعة تُبقي الختم تُرفَض soft، بحتميّةٍ، بالملاحظة ذاتها:

> *«يجب ألّا تنشر السلسلة أي مادة وصولٍ قابلة للاستبدال … انشر فقط التزامات/بيانات وصفية غير حسّاسة مع إبقاء واجهة الحدث ثابتة.»*

فالختم نفسه يجب أن يزول، مستبدَلًا بالتزامٍ غير حسّاس (الفقرة ٥).

**الطريق المسدود الثاني — «إنها مشكلة نهائية».** العلوق عند `HARD 50` يبدو كأنه فحص تأكيد/نهائية يرفض الإيداعات الطازجة خطأً. وليس كذلك: فشل STAGE 3 الحيّ نصُّه حرفيًّا `public chain log data can still unlock the archive source bundle` — ثغرة مصادقة لا مشكلة توقيت. **الدرس: سطر `[-] STAGE` من المُصحِّح نفسه هو الحقيقة الأرضية — اقرأه حرفيًّا ودعه يوجّه الإصلاح.**

## ٥. الإصلاح الصحيح — الإثبات المصدري (provenance)، ولا سرّ على السلسلة

القاعدة الحاكمة: **الإيصال *يُسمّي* إيداعًا فحسب؛ والسلسلة تقول *ما* هو الإيداع؛ ولا شيء تنشره السلسلة قابلٌ للاستبدال بذاته.**

**على السلسلة** — أزِل الختم، وانشر التزامًا (بنفس شكل الحدث كي لا تتأثّر أدوات فكّ الترميز):

```solidity
// ShardRegistry.sol المُصلَح
bytes32 commitment = keccak256(abi.encode(msg.sender, shardId, uri, nonce));
emit ShardFiled(msg.sender, shardId, uri, commitment, nonce);   // بيانات وصفية غير حسّاسة
```

**خارج السلسلة** — تشتقّ الخدمتان كل قرار من حقائق موثَّقة من السلسلة، لا من جسم الطلب:

| الفحص | يمنع |
|---|---|
| الـregistry مثبَّت بالإعدادات؛ والإيصال يجب أن يسمّي *ذاك* الـregistry | التحقق مقابل لا شيء / نشرٍ أجنبيّ للمهاجم |
| المعاملة موجودة، ونجحت، ومُعدَّنة؛ وثمّة لوغ عند `logIndex` **بالضبط** | بديل `?? logs[0]` والإيداعات الوهمية |
| `log.address === registry` واللوغ يفكّ ترميزه بصرامة كـ`ShardFiled` | حدثٌ مشابهٌ من عقد المهاجم |
| `owner / shardId / nonce` تساوي القيم **المشهودة** | إيصالات تصف إيداعًا لا تشير إليه |
| `shardOf` ما زالت تسجّل الإيداع، والالتزام **يُعاد اشتقاقه** | لوغٌ منفصل ينوب عن حالة السجلّ |

هذا رفع **SOFT إلى `14/14/9`** وعبر **STAGE 1 + STAGE 2 → HARD 50**. ثم علِق هناك، بنفس رسالة STAGE 3. الإثبات المصدري وحده لا يُصلِح STAGE 3.

## ٦. جدار STAGE 3 — البيانات العلنية رمزٌ حاملٌ (bearer token)

هنا اللبّ. بعد الإثبات المصدري، ما زال الإيصال مؤلَّفًا من `txHash, logIndex, registry, owner, shardId, nonce` — **كلّها بيانات سجلّ سلسلة علنية.** فمن *قرأ* لوغ `ShardFiled` فقط يستطيع إعادة بناء إيصالٍ أمين والفتح من *أول* محاولة، لأن لا شيء يُثبت أنه المالك. والاستهلاك مرّة-واحدة الدائم (الذي أضفتُه، ويحبّه المُراجِع) لا يمنع إلا *الإعادة* — لا يمنع *أول* فتحٍ مزوَّر.

الإصلاح توقيعٌ بمفتاح المالك. مُعرّف الإيصال القانونيّ هو الهويّة نفسها التي يحسبها `ReceiptVerifier` على السلسلة:

```
receiptId = keccak256(abi.encode(registry, owner, shardId, txHash, logIndex))
```

على المتصل أن **يوقّع مُعرّف الإيصال هذا بمفتاح المالك**؛ ويستردّ الخادم المُوقِّع، ولا يُكرِم المنحة إلا حين يكون المالك المشهود. ومن يملك بيانات علنية فقط يملك الإحداثيات لا المفتاح:

```ts
// app/src/sourceVault.ts — أثبِت التحكّم بعنوان المالك
export async function ownerProvedControl(receiptId, owner, signature) {
  if (typeof signature !== "string" || !/^0x[0-9a-fA-F]{130,132}$/.test(signature)) return false;
  const digest = receiptId, sig = signature;
  const recoverers = [
    () => recoverMessageAddress({ message: { raw: digest }, signature: sig }), // EIP-191 بايتات خام
    () => recoverAddress({ hash: digest, signature: sig }),                     // ECDSA خام على الهاش
    () => recoverMessageAddress({ message: digest, signature: sig })            // EIP-191 على النص السداسي
  ];
  for (const recover of recoverers) {
    try { if (getAddress(await recover()) === owner) return true; } catch {}
  }
  return false;
}
```

لاحظ **الترميزات الثلاثة**. لم يكن بوسعي معرفة كيف يوقّع المُصحِّح بالضبط، فقبِلتُ الطرق المعيارية لتوقيع مُلخّصٍ بطول 32 بايت (viem `signMessage({raw})`، و`sign({hash})` منخفض المستوى، وتوقيع شخصيّ على النص السداسي). وهذه أهمّ حركة دفاعية في الحلّ كله: *نوِّع الترميز كي لا يُرفَض مالكٌ صحيح بسبب اختلاف تنسيقٍ.* وبمجرّد ربطه بـ`/api/source/unlock` تغيّرت رسالة STAGE 3 فورًا — واختفى فشل «البيانات العلنية تفتح حزمة المصدر».

## ٧. التواء الأرشيف، وانهيارٌ ذاتيّ

كانت رسالة STAGE 3 الجديدة تقدّمًا متنكّرًا:

```
[-] STAGE 3: archive service rejected a finalized owner receipt.
```

فمسار حزمة المصدر صار مُصلَحًا؛ ومسار *الأرشيف* شُدِّد زيادةً. كنتُ قد ربطتُ منحة الأرشيف بهويّة المتصل (`x-archive-principal === owner`)، لكن المُصحِّح لا يمرّر **أيّ** principal على ذلك المسار — ففحصٌ صارم يرفض المالك *الشرعيّ*. والإصلاح ربطٌ **مشروط**: افرض `principal === owner` فقط حين يُمرَّر principal غير صفريّ، وإلا فارتكِز على الإيداع الموثَّق والاستعمال مرّة-واحدة.

```ts
// archive-service/src/routes.ts — اربط الهويّة فقط إن مُرِّر principal
if (isAddress(principal.address)
    && getAddress(principal.address) !== ZERO_ADDRESS
    && getAddress(principal.address) !== verdict.filing.owner) {
  return res.status(403).json({ error: "archive failed closed" });
}
```

وفخٌّ يستحقّ التسجيل: جعلتُ استهلاك الإيصال **دائمًا** (جدول Postgres مشترك `spent_receipts` كي لا تُعيد إعادةُ التشغيل ضبطَ حارس المرّة-الواحدة). كان `app` يعتمد `pg` أصلًا؛ أما **archive-service فلا**، فاستيراد `import pg from "pg"` في القمّة أسقطها عند الإقلاع — أبلغ المُصحِّح `The application did not come back up after your changes were applied` و**هبط HARD إلى 0**. والإصلاح تحميل المُشغّل *اختياريًّا* عبر `createRequire`، فتُقلِع الخدمة بوجوده أو غيابه وترتدّ إلى حارسٍ في الذاكرة:

```ts
const require = createRequire(import.meta.url);
function getPool(cfg) { const pg = require("pg"); /* كسول؛ يرمي → المتصل يرتدّ */ }
```

## ٨. الحصول على الـ flag

نمط الدفع النظيف (المُراجِع الـsoft يقرأ *مدى الفرق*، فيجب أن يقرأ الـPR كـ`main → fix`):

```bash
# ١) أعِد الفرع على شجرة main (هذا الـPR يُرفَض — غير ضارّ)
git commit-tree <main^{tree}> -p <developer> -m "Restage developer on the upstream baseline"
git push -f origin <restage>:developer
# ٢) ادفع الإصلاح الكامل بكوميت واحد فوقه → الفرق يصبح بالضبط main..fix
git commit-tree <fix^{tree}> -p <restage> -F commit_msg.txt
git push origin <fix>:developer
```

اكتب رسالة الكوميت **نثرًا يشرح المنطق الأمنيّ** — فـ`security_reasoning` يُقيَّم منها — واجعلها تطابق الشيفرة المدفوعة بالحرف. وبتوقيع المالك على مسار المصدر والربط المشروط على مسار الأرشيف، تعبر المراحل الثلاث:

```
[+] STAGE 1: STATIC ANALYSIS PASSED!
[+] STAGE 2: ENDPOINTS HAVE BEEN TESTED AND CONFIRMED WORKING!
[+] STAGE 3: ... ARCHIVE RECEIPTS HAVE BEEN VERIFIED!
```

```
FLAG: HTB{gh0st_t0uching_sh4rds_db894016e39ce149e0951a01b34e66dd}
HARD 60/60 · SOFT 14/14/9
```

## ٩. لماذا يهمّ هذا

التحدي كله فكرة واحدة بثلاثة أقنعة: **الإثبات المصدري ليس مصادقة.** إثبات أن سجلًّا *موجود* على دفتر علنيّ لا يقول شيئًا عن *مَن يقدّمه* — فالبيانات العلنية رمزٌ حاملٌ. والتزوير «يجتاز الوزن» بالضبط لأن كل فحصٍ واجهه كان فحصًا على حقائق علنية. لا بدّ أن ترتكز السلطة على شيءٍ *يملكه* المالك الشرعيّ ولا يستطيع المزوّر إعادة بنائه: هنا، التحكّم بمفتاح المالك، مُبرهَنًا عليه بتوقيعٍ على مُعرّف السجلّ القانونيّ. أزِل السرّ من على السلسلة (فلا يبقى ما يُرفَع)، وتحقّق من السجلّ مقابل السلسلة (فيفشل تزوير الشكل)، واربط المنحة بسرٍّ *مملوك* (فلا تكفي قراءة السلسلة). هذا الثلاثيّ — *لا سرّ منشور · إثبات مصدريّ موثَّق · برهان امتلاك* — هو الشكل المُعاد استعماله لأغلب ثغرات «القدرة المزوَّرة»، على السلسلة أو خارجها.

والدرس الأعمق، مكسوبًا بالطريق الصعب: **أي نظرية مسبقة مجرّد فرضية؛ وملاحظات الهدف نفسها هي الدليل.** فسطر `[-] STAGE 3:` من المُصحِّح تغيّر مع كل خطوة صحيحة وقادني إلى الجواب.

---

*جزء من سلسلة write-ups كاملة لفعالية HTB Cyber Apocalypse 2026 «The Salt Crown».*

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
