# Summer Cyber — Target Inventory & Gap Tracker

مرجع مشترك لتتبّع التحديات. الخادم: `18.185.109.103` (كل تحدٍّ على منفذ مستقل).
تم بناؤه بمسح المنافذ 8000–8400. التصنيفات في عمود «تصنيف» أُكِّدت بعد مطابقة لوحة النتائج.

> عمود **الحالة** = رقم المجلد المُودَع (✅ NN). الترقيم الآن متّصل **01–49** (49/49 مكتملة).

## الجرد (الخدمات الحيّة)

| المنفذ | الخدمة (عنوان الصفحة) | التصنيف | الحالة |
|:---:|---|---|:---:|
| 8001 | MediTrust Patient Portal — Secure Health Records | Web (IDOR) | ✅ 17 |
| 8002 | StockPilot — Product Catalog | Web (UNION SQLi) | ✅ 16 |
| 8003 | DocuVault — Document Manager | Web (Path Traversal) | ✅ 42 |
| 8004 | Threads — DevTalk Forum | Web (Stored XSS) | ✅ 03 |
| 8005 | SnapShare — Vector-Aware Photo Community | Web (XXE) | ✅ 04 |
| 8006 | NimbusBank Online — Sign in | Web (JWT alg=none) | ✅ 43 |
| 8007 | SupportDesk | Web (Blind XSS) | ✅ 44 |
| 8101 | INCC Archives — The Ancient Scroll | Crypto (Caesar) | ✅ 34 |
| 8102 | The Merchant Ledger — House of Merchant | Crypto (Vigenère) | ✅ 35 |
| 8103 | The Matryoshka Museum — Special Exhibit | Crypto (nested encoding) | ✅ 45 |
| 8104 | One Byte Wonder // INCC Crypto | Crypto (single-byte XOR) | ✅ 46 |
| 8105 | The Repeating Whisper — INCC Signals | Crypto (repeating XOR) | ✅ 47 |
| 8106 | INCC Crypto Lab — Textbook Trouble | Crypto (weak RSA / Fermat) | ✅ 48 |
| 8107 | Careless Cipher — Encryption Oracle | Crypto (AES-ECB oracle) | ✅ 49 |
| 8201 | Aperture — lena.hartmann — "last evening of the trip" | Forensics (image/EXIF) | ✅ 37 |
| 8202 | INCC Logistics — Port Manifest Archive | Forensics (carving) | ✅ 01 |
| 8204 | FieldEye Recovery Portal — Damaged Evidence Frame | Forensics (header repair) | ✅ 02 |
| 8211 | Frequencies — INCC Forensics Lab | Forensics (audio/spectrogram) | ✅ 36 |
| 8212 | INCC VoiceBox — Voicemail Portal | Forensics (audio/DTMF) | ✅ 11 |
| 8213 | (عاد يستجيب الآن) — Backmask/Voicemail | Forensics (backmask) | ✅ 12 |
| 8214 | The Vane Cross Telegraph Museum | Forensics/Crypto (Morse) | ✅ 13 |
| 8301 | NimbusTech Corp — Home | OSINT/Web (dorking) | ✅ 14 |
| 8302 | CloudNimbus — Exposed .git | OSINT (git leak) | ✅ 30 |
| 8303 | Nimbus Corp — Cloud Infrastructure | OSINT (DNS/vhost) | ✅ 06/07 |
| 8304 | NimbusCloud Staging | OSINT (vhost enum) | ✅ 07 |
| 8305 | Aurora Labs — Applied Sensing & Edge Intelligence | OSINT (Wayback) | ✅ 08 |
| 8306 | Aurora Dynamics — Grid-Scale Energy Storage | OSINT (metadata) | ✅ 09 |
| 8307 | Nexus — Find people across the web | OSINT (username correlation) | ✅ 05 |

> ملاحظات مطابقة: مواقع Nimbus/Aurora قد تخدم أكثر من تحدٍّ OSINT (05–09، 30)، فالربط منفذ↔تحدٍّ
> ليس 1:1 دائمًا. التحديات النصّية/الملفّية (crypto سهل 25–29، reversing 20–24، forensics ملفّية
> 18/19/38/39/40، وويب `w1`–`w5` على `63.177.115.86`) لا تقابل منافذ في هذا الجرد.

## حالة التغطية — **مكتملة 49/49** (الترقيم 01–49)
مطابقة منفذ↔مجلد (تأكّدت بعد سحب قائمة اللوحة الرسمية ومطابقتها بالمنافذ الحيّة):

- **الويب (w1–w5 على `63.177.115.86`):** w1→41، w2→31، w3→32، w4→33، w5→15.
- **التحديات النصّية/الملفّية:** crypto سهل → 25–29؛ reversing → 20–24؛ forensics ملفّية → 18/19/38/39/40.
- **مبنيّة على منافذ:** انظر عمود الحالة أعلاه (كل المنافذ مُغطّاة).

### إعادة حلّ النقص (كانت 9 تحديات مفقودة من جلسة محذوفة) — المجلدات 41–49
- `w1` (63.177.115.86) View From The Source → **41**
- `8003` DocuVault (Path Traversal) → **42**
- `8006` NimbusBank (JWT alg=none) → **43**
- `8007` SupportDesk (Blind XSS، 450) → **44** — منفصل عن DevTalk/8004 (المجلد 03)
- `8103` Matryoshka (ترميز متداخل) → **45**
- `8104` One Byte Wonder 150 (تحليل تردّد) → **46** — علمٌ مختلف عن التحدي 29 السهل
- `8105` Repeating Whisper (XOR متكرّر) → **47**
- `8106` Textbook Trouble (RSA ضعيف/Fermat) → **48**
- `8107` Careless Cipher (AES-ECB oracle) → **49**

## ملاحظات
- **تحديّات مُنجَزة الآن: 49/49** — Web 12، Reversing 5، Crypto 12، Forensics 13، OSINT 7. مجموع 6205 نقطة.
- المنفذ 8213 عاد يستجيب، وهو تحدي Backmask المُغطّى بالمجلد 12.
- القائمة المرجعية النهائية = صفحة «كل التحديات» في لوحة summercyber (خلف تسجيل الدخول).
