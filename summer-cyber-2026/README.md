# Summer Cyber CTF — حلول ومحاضر (Write-ups)

مديرية الأمن السيبراني — نظام التدريب الصيفي 2026
الخادم: `18.185.109.103`

هذا المجلد يحتوي حلّ كل تحدٍّ في مجلد مستقل، ومعه: شرح بالعربية (`writeup.md`)،
سكربت/حمولة الحل، ملف العلم (`flag.txt`)، وأي ملفات أصلية للتحدي.

## جدول التحديات

| # | التحدي | التصنيف | النقاط | المنفذ | العلم |
|---|--------|---------|:------:|:------:|-------|
| 01 | [Hidden Cargo — Carving](01-hidden-cargo-carving/writeup.md) | Forensics | 150 | 8202 | `MOI{b1nw4lk_c4rv3d_th3_h1dd3n_z1p}` |
| 02 | [Broken Snapshot — Header Repair](02-broken-snapshot-header-repair/writeup.md) | Forensics | 125 | 8204 | `MOI{f1x_th3_h34d3r_str1ngs_th3_r3st}` |
| 03 | [DevTalk Forum — Stored XSS](03-devtalk-stored-xss/writeup.md) | Web | 250 | 8004 | `MOI{st0r3d_xss_st34ls_4dm1n_c00k13}` |
| 04 | [SnapShare — File Upload → XXE](04-snapshare-file-upload-xxe/writeup.md) | Web | 300 | 8005 | `MOI{svg_upl04d_xxe_r34ds_th3_fl4g}` |
| 05 | [One Handle to Rule Them All](05-one-handle-to-rule-them-all/writeup.md) | OSINT | 250 | 8307 | `MOI{us3rn4m3_c0rr3l4t10n_unm4sk3d}` |
| 06 | [Zone Transfer — DNS TXT](06-zone-transfer-dns-txt/writeup.md) | OSINT | 175 | 8303 | `MOI{dns_txt_r3c0rd_h1dd3n_fl4g}` |
| 07 | [NimbusCloud Staging — vhost enum](07-nimbuscloud-vhost-enum/writeup.md) | OSINT | 250 | 8304 | `MOI{h1dd3n_vh0st_subd0m41n_f0und}` |
| 08 | [The Time Machine — Wayback](08-time-machine-wayback/writeup.md) | OSINT | 225 | 8305 | `MOI{4rch1v3d_sn4psh0t_st1ll_l34ks}` |
| 09 | [Press Kit — Document Metadata](09-press-kit-document-metadata/writeup.md) | OSINT | 150 | 8306 | `MOI{d0cum3nt_m3t4d4t4_4uth0r_fl4g}` |
| 10 | [Pixel Secrets — LSB Steganography](10-pixel-secrets-lsb-steganography/writeup.md) | Forensics | 250 | 8203 | `MOI{lsb_st3g0_z5t3g_f0und_1t}` |
| 11 | [Dial Tone — DTMF](11-dial-tone-dtmf/writeup.md) | Forensics | 250 | 8212 | `MOI{dtmf_t0n3s_d14l3d_th3_fl4g}` |
| 12 | [Backmask — Reversed Speech](12-backmask-reversed-speech/writeup.md) | Forensics | 150 | 8213 | `MOI{r3v3rs3d_4nd_sl0w3d_sp33ch}` |
| 13 | [Telegraph — Morse Code](13-telegraph-morse-code/writeup.md) | Forensics | 225 | 8214 | `MOI{m0rs3_c0d3_d1t_d4h_d3c0d3d}` |
| 14 | [NimbusTech — Dorking](14-nimbustech-dorking/writeup.md) | OSINT | 125 | 8301 | `MOI{r0b0ts_txt_l3d_t0_th3_l34k}` |
| 15 | [Login Bypass — SQL Injection](15-login-bypass-sqli/writeup.md) | Web | 25 | 80 (`/w5/`) | `MOI{sql1_0r_1_3qu4ls_1_byp4ss}` |
| 16 | [StockPilot Inventory — UNION SQLi](16-stockpilot-union-sqli/writeup.md) | Web | 150 | 8002 | `MOI{un10n_b4s3d_sql1_pwn3d_th3_l0g1n}` |
| 17 | [MediTrust Patient Portal — IDOR](17-meditrust-idor/writeup.md) | Web | 100 | 8001 | `MOI{1d0r_l3ts_y0u_r34d_0th3r_r3c0rds}` |
| 18 | [Something Extra](18-something-extra/writeup.md) | Forensics | 20 | 80 (`/files/`) | `MOI{z1p_h1dd3n_1n_1m4g3}` |
| 19 | [Caught On Wire](19-caught-on-wire/writeup.md) | Forensics | 15 | 80 (`/files/`) | `MOI{pc4p_http_str34m}` |
| 20 | [Just Use Strings](20-just-use-strings/writeup.md) | Reversing | 10 | 80 (`/files/`) | `MOI{str1ngs_c0mm4nd_w1ns}` |
| 21 | [Knock Knock](21-knock-knock/writeup.md) | Reversing | 15 | 80 (`/files/`) | `MOI{h4rdc0d3d_p4ss_f0und}` |
| 22 | [Snake Bytecode](22-snake-bytecode/writeup.md) | Reversing | 20 | 80 (`/files/`) | `MOI{pyth0n_pyc_d3c0d3d}` |
| 23 | [Keyed Out](23-keyed-out/writeup.md) | Reversing | 20 | 80 (`/files/`) | `MOI{x0r_k3y_1s_0x42}` |
| 24 | [Shell Game](24-shell-game/writeup.md) | Reversing | 15 | 80 (`/files/`) | `MOI{sh3ll_0bfusc4t10n_0ff}` |
| 25 | [The Vigenère Note](25-the-vigenere-note/writeup.md) | Crypto | 20 | نصّ | `MOI{v1g3n3r3_k3y_cyb3r}` |
| 26 | [Ones And Zeros](26-ones-and-zeros/writeup.md) | Crypto | 15 | نصّ | `MOI{b1n4ry_2_4sc11_34sy}` |
| 27 | [Hail Caesar](27-hail-caesar/writeup.md) | Crypto | 10 | نصّ | `MOI{c43s4r_sh1ft_thr33}` |
| 28 | [Peel The Layers](28-peel-the-layers/writeup.md) | Crypto | 10 | نصّ | `MOI{l4y3r3d_3nc0d1ng_fun}` |
| 29 | [One Byte Wonder](29-one-byte-wonder/writeup.md) | Crypto | 15 | نصّ | `MOI{s1ngl3_byt3_x0r_k1ll3d}` |
| 30 | [CloudNimbus — Exposed .git](30-cloudnimbus-exposed-git/writeup.md) | OSINT | 250 | 8302 | `MOI{3xp0s3d_g1t_d1r_l34ks_s3cr3ts}` |
| 31 | [Robots Know The Way](31-robots-know-the-way/writeup.md) | Web | 10 | 80 (`/w2/`) | `MOI{r0b0ts_txt_r3v34ls_p4ths}` |
| 32 | [Just An Admin Cookie](32-just-an-admin-cookie/writeup.md) | Web | 15 | 80 (`/w3/`) | `MOI{c00k13_r0l3_2_4dm1n}` |
| 33 | [Broken Access — IDOR](33-broken-access-idor/writeup.md) | Web | 20 | 80 (`/w4/`) | `MOI{1d0r_ch4ng3_th3_1d_w1ns}` |
| 34 | [Ancient Scroll — Caesar](34-ancient-scroll-caesar/writeup.md) | Crypto | 75 | 8101 | `MOI{c43s4r_sh1ft_1s_n0t_s3cur3}` |
| 35 | [The Merchant Ledger — Vigenère](35-merchant-ledger-vigenere/writeup.md) | Crypto | 125 | 8102 | `MOI{v1g3n3r3_f4lls_t0_k4s1sk1}` |
| 36 | [Frequencies — Spectrogram](36-frequencies-spectrogram/writeup.md) | Forensics | 150 | 8211 | `MOI{sp3ctr0gr4m_sp3lls_th3_fl4g}` |
| 37 | [Vacation Photo — EXIF](37-vacation-photo-exif/writeup.md) | Forensics | 100 | 8201 | `MOI{3x1f_gps_r3v34ls_th3_s3cr3t}` |
| 38 | [Pixels Lie](38-pixels-lie/writeup.md) | Forensics | 10 | 80 (`/files/`) | `MOI{str1ngs_h1d3_1n_p1x3ls}` |
| 39 | [Say Cheese](39-say-cheese/writeup.md) | Forensics | 15 | 80 (`/files/`) | `MOI{3x1f_m3t4d4t4_t3lls}` |
| 40 | [Wrong Costume](40-wrong-costume/writeup.md) | Forensics | 15 | 80 (`/files/`) | `MOI{f1l3_typ3_n0t_3xt3ns10n}` |
| 41 | [View From The Source](41-view-from-the-source/writeup.md) | Web | 10 | 80 (`/w1/`) | `MOI{v13w_s0urc3_1s_st3p_0n3}` |
| 42 | [DocuVault — Path Traversal](42-docuvault-path-traversal/writeup.md) | Web | 150 | 8003 | `MOI{d0t_d0t_sl4sh_r34ds_4ny_f1l3}` |
| 43 | [NimbusBank Online — JWT alg=none](43-nimbusbank-jwt-alg-none/writeup.md) | Web | 300 | 8006 | `MOI{jwt_4lg_n0n3_m4k3s_y0u_4dm1n}` |
| 44 | [SupportDesk — Blind XSS](44-supportdesk-blind-xss/writeup.md) | Web | 450 | 8007 | `MOI{bl1nd_xss_3xf1ltr4t3s_1nt3rn4l_p4n3l}` |
| 45 | [Matryoshka — Nested Encoding](45-matryoshka-nested-encoding/writeup.md) | Crypto | 125 | 8103 | `MOI{p33l1ng_th3_3nc0d1ng_0n10n}` |
| 46 | [One Byte Wonder — Single-byte XOR](46-one-byte-wonder-frequency/writeup.md) | Crypto | 150 | 8104 | `MOI{s1ngl3_byt3_x0r_fr3qu3ncy_w1ns}` |
| 47 | [The Repeating Whisper — Repeating XOR](47-repeating-whisper-xor/writeup.md) | Crypto | 250 | 8105 | `MOI{r3p34t1ng_x0r_k3y_l3ngth_l34k}` |
| 48 | [Textbook Trouble — Weak RSA](48-textbook-trouble-weak-rsa/writeup.md) | Crypto | 300 | 8106 | `MOI{w34k_rs4_sm4ll_f4ct0rs_cr4ck3d}` |
| 49 | [The Careless Cipher — AES-ECB Oracle](49-careless-cipher-ecb-oracle/writeup.md) | Crypto | 350 | 8107 | `MOI{3cb_byt3_4t_4_t1m3_0r4cl3_br0k3n}` |

**مجموع النقاط: 6205 / 6205**  ·  **49 / 49 تحديًا**
التصنيفات: Web 12 · Reversing 5 · Crypto 12 · Forensics 13 · OSINT 7.

## بنية المجلد
```
summercyber(moi)/
├── README.md                          ← هذا الملف (فهرس)
├── 01-hidden-cargo-carving/
│   ├── writeup.md                     ← الشرح بالعربية
│   ├── carve.py                       ← سكربت الاستخراج
│   ├── image.png                      ← الصورة الأصلية
│   └── flag.txt
├── 02-broken-snapshot-header-repair/
│   ├── writeup.md
│   ├── solve.py                       ← إصلاح الرأس / استخراج العلم
│   ├── broken.png
│   └── flag.txt
├── 03-devtalk-stored-xss/
│   ├── writeup.md
│   ├── payload.js                     ← حمولة XSS
│   ├── exploit.py                     ← يزرع الحمولة ويقرأ التسريب
│   └── flag.txt
└── ... (بقية التحديات بالنمط نفسه)
```

## ملخّص سريع لكل حل
- **01 Hidden Cargo:** أرشيف ZIP مُلحَق بعد مقطع `IEND` في PNG → اقتطاع/`binwalk`.
- **02 Broken Snapshot:** توقيع PNG مُصفَّر، لكن العلم نص داخل مقطع `tEXt` → `strings`.
- **03 DevTalk Stored XSS:** حقول الموضوع مُنقّاة لكن **جسم التعليق يُعرَض خامًا** → حقن `<script>` يسرّب `document.cookie`؛ كوكي بوت الأدمن ليس `HttpOnly` وقيمته = العلم. (المنفذ 8004 — لا يُخلط مع SupportDesk/8007، المجلد 44.)
- **04 XXE:** فلتر رفع على الامتداد فقط → تسمية SVG بـ`.png`، وكيان خارجي `file:///flag.txt` داخل `<title>`.
- **05 One Handle:** نفس المُعرِّف `j.harper` عبر ثلاث منصّات؛ المنشور المثبّت يقود إلى gist اسمه `note.txt` — والعلم في **وصفه** (Base64) لا في محتواه.
- **06 Zone Transfer:** منفذ TCP مغلق فيتعذّر `AXFR` التقليدي، لكن الخادم يستجيب لـ`AXFR` **عبر UDP** ويسكب المنطقة كاملة في رسالة واحدة → العلم في `TXT` للمضيف `secret.` (استعلام `ANY` لا يكشفه).
- **07 vhost enum:** كل Host مجهول يُرجع الصفحة الافتراضية بنفس الحجم (3781 بايت)؛ الـvhost الحقيقي `dev.` هو الوحيد المختلف (1308 بايت) — و`staging.`/`admin.`/`internal.` خدع رغم ورودها في التلميح.
- **08 Wayback:** الحل بمقارنة لقطتَي الأرشيف — لقطة 2019 تحوي صفحة `staff-portal.html` حُذفت من الموقع الحيّ ولا تزال في الأرشيف، وفيها كلمة مرور مؤقتة.
- **09 Press Kit:** العلم نصّ صريح في حقل `/Author` (ومكرّر في `/Keywords`) داخل قاموس معلومات مستند PDF → `exiftool`.
- **10 Pixel Secrets:** لا مقاطع `tEXt`، فالحمولة في البكسلات فعلًا؛ المفتاح أن ترتيب البتات **lsb-first** لا msb-first (وهو الفخّ).
- **11 Dial Tone DTMF:** خوارزمية Goertzel على الترددات الثمانية → 124 ضغطة، و`#` فاصل بين مجموعات من **ثلاث خانات ASCII عشرية**.
- **12 Backmask:** كلمة «slowed» مضلِّلة — القياس يثبت أن الملف **مُخفَّض الطبقة لا مُبطّأ** (الطيف طبيعي و`F0`=63 هرتز فقط)، فالتصحيح عكس + رفع طبقة 1.55× مع حفظ المدة. (تصحيح: النهاية `sp33ch` وليست `sh33ch`.)
- **13 Telegraph Morse:** استنتاج وحدة التوقيت من البيانات (نقطة 86 ملّي ثانية بنسبة 1:3)؛ اكتمال الفكّ مُثبَت بتطابق 108 رمز مع 108 نغمة مكتشفة، و`..--.-` = `_`.
- **14 Dorking:** `robots.txt` يمنع `/backup/` بينما `sitemap.xml` يُعلن ملفًا داخله بالاسم → مذكّرة DBA فيها «Recovery token» لم يُحذف رغم أن قائمة مهام الملف نفسه تطلب ذلك.
- **15 Login Bypass:** نموذج GET يدمج المدخلات في الاستعلام؛ `' OR 1=1 -- -` يلغي فحص كلمة المرور، و`UNION SELECT` سرّب مخطّط الجدول وبيانات الاعتماد (SQLite 3.46.1). مستضاف على `63.177.115.86/w5/` لا على الخادم أعلاه.
- **16 StockPilot SQLi:** حقل البحث `/search?q=` قابل للحقن وجدول النتائج بخمسة أعمدة → `UNION SELECT` من `sqlite_master` ثم تفريغ جدول `secrets` حيث العلم تحت المفتاح `FLAG` (بلا حاجة لتسجيل الدخول).
- **17 MediTrust IDOR:** `/record?id=` لا يتحقّق من ملكية السجلّ؛ بعد الدخول كـ`alice` (سجلّها 1002) تُقرأ كل السجلّات — وسجلّ الـVIP خارج التسلسل عند **1337** والعلم في «ملاحظات الطبيب».
- **18 Something Extra:** أرشيف ZIP كامل مُلحَق بعد `IEND` (ملف polyglot) → اقتطاع من `PK\x03\x04` عند `0x1B94`.
- **19 Caught On Wire:** جلسة HTTP بلا تشفير داخل pcap؛ إعادة تجميع التدفّق تُظهر الردّ ونصّ العلم مباشرةً.
- **20 Just Use Strings:** ELF يرفض الطباعة لكن العلم سلسلة في `.rodata` → تحليل ساكن بلا تشغيل.
- **21 Knock Knock:** كلمة المرور `op3n_s3sam3` نصّ صريح، أمّا العلم فيُبنى على المكدس من ثوابت `movabs` مموّهة بـXOR `0x13` (كتابات متداخلة).
- **22 Snake Bytecode:** `marshal.loads` على ما بعد ترويسة الـ16 بايت؛ العلم مخزّن كـtuple من أرقام ordinals داخل `co_consts`.
- **23 Keyed Out:** المفتاح يُستخرج بالنص المعلوم `MOI{` بلا تجربة تشغيل — والنتيجة `0x42` وهو ما يقوله العلم نفسه.
- **24 Shell Game:** شرط `--unlock` بوابة واجهة فقط؛ المتغيّر `s` يحمل العلم بـBase64 ويُفكّ دون تشغيل السكربت.
- **25 The Vigenère Note:** Vigenère بمفتاح `CYBER` — النص المعلوم `MOI{` يثبّت المفتاح فورًا.
- **26 Ones And Zeros:** سلسلة ثنائية (8 بت لكل حرف) → تحويل مباشر إلى ASCII.
- **27 Hail Caesar:** قيصر بإزاحة 3 — أبسط إزاحة أبجدية.
- **28 Peel The Layers:** ترميزان متتاليان `Base32 ← Base64` يُفكّان بالترتيب.
- **29 One Byte Wonder:** XOR ببايت واحد على نصّ قصير — `key = ct[0] ^ 'M'` = `0x5A` بلا قوة عمياء.
- **30 Exposed .git:** فهرسة الدليل مفعّلة و`logs/HEAD` يكشف التاريخ نصًّا؛ السرّ في commit سابق لـ«تدوير المفتاح» → سحب الكائن وفكّه بـ`git cat-file`.
- **31 Robots:** `Disallow: /w2/adm1n_p4n3l/` يتحوّل إلى خريطة لما يُراد إخفاؤه.
- **32 Admin Cookie:** الخادم يثق بكوكي `role` بلا توقيع → `-b 'role=admin'`.
- **33 IDOR:** تعداد `?id=` يكشف أربعة سجلّات، والسجل **3** للمشرف والعلم في «ملاحظته الخاصة».
- **34 Ancient Scroll:** النص المعلوم `TVP{`↔`MOI{` يعطي الإزاحة **7** فورًا بدل تجربة الـ25.
- **35 Merchant Ledger:** صفحة التحدي تفشي المفتاح («اسم العائلة» = `MERCHANT`)؛ الترويسة غير مشفّرة فيجب فكّ ما بعد سطر الفواصل فقط.
- **36 Spectrogram:** النص مرسوم في المستوى الترددي — حُسب STFT بـ`numpy` وحُفظ الطيف صورةً بلا Audacity.
- **37 Vacation Photo:** العلم في `ImageDescription` و`UserComment`، ومعه تسريب GPS يحدّد بحيرة برينز بسويسرا واسم المُلتقِط.
- **38 Pixels Lie:** 29 بايتًا نصًّا بعد `IEND` (الإزاحة `0x1DBC`).
- **39 Say Cheese:** العلم في مقطع تعليق JPEG (`COM`/`FFFE`) لا في وسوم EXIF — وسوم EXIF خدعة.
- **40 Wrong Costume:** التوقيع `89 50 4E 47` يكشف أن `evidence.jpg` صورة **PNG**؛ العلم مرسوم في البكسلات فلا يفيد `grep`.

### تحديات 41–49 (المُعاد حلّها من الجلسة المحذوفة)
- **41 View From The Source:** أبسط تحدي ويب — العلم في تعليق HTML (`<!-- ... => MOI{...} -->`) يظهر في شفرة المصدر لا على الصفحة. مستضاف على `63.177.115.86/w1/`.
- **42 DocuVault:** رابط التنزيل `/download?file=` بلا تطبيع مسار → **اجتياز مسار**؛ `../../flag.txt` يقرأ العلم، و`../../../../etc/passwd` يثبت اتّساع القراءة. (يرفض `..%2f` لكن `../` الحرفية تمرّ.)
- **43 NimbusBank JWT:** كوكي الجلسة JWT، والخادم يقبل `alg:"none"` (بلا توقيع) → تزوير حمولة `role=admin` يفتح `/admin` حيث «Vault release token» = العلم. الحساب التجريبي `bob/Passw0rd!` للدخول أولًا.
- **44 SupportDesk (Blind XSS):** تحدٍّ **منفصل** عن DevTalk (المنفذ 8007 مقابل 8004، المجلد 03). وصف التذكرة يُعرَض فقط في لوحة الوكلاء التي يزورها بوت؛ كوكيه `HttpOnly` (فارغ لـJS)، فالحمولة تجلب `/admin/vault` الداخلية وتُخرِج العلم كعنوان تذكرة جديدة (ظاهر في `/status`).
- **45 Matryoshka:** خمس طبقات ترميز عكوسة: `Base64→Hex→Base32→Base85→ROT13`، لا تشفير ولا مفتاح.
- **46 One Byte Wonder (150):** نظير الـ150 نقطة للتحدي 29 (السهل) — فقرة طويلة تتطلّب **تحليل تردّد** (لا يكفي «قابل للطباعة»)، المفتاح `0x5A`، وعلمُه مختلف: `..._fr3qu3ncy_w1ns`.
- **47 Repeating Whisper:** XOR بمفتاح متكرّر — تخمين الطول بمسافة هامينغ المعيارية ثم كسر كل عمود كـXOR أحادي البايت؛ المفتاح `wh1sp`.
- **48 Textbook Trouble (RSA):** الأوّليان متقاربان (`q−p=182`) → **تفكيك فيرما** يكسر `n` فورًا ثم فكّ قياسي لـ`c`.
- **49 Careless Cipher (AES-ECB):** أوراكل `AES-ECB(input||SECRET)`؛ حتميّة ECB تسمح بـ**byte-at-a-time** لاسترداد السرّ (37 بايتًا) كتلةً كتلة.

> **تنبيه: تحدّيا XSS منفصلان (لا تخلط بينهما):**
> - **DevTalk Forum — Stored XSS** (المنفذ **8004**، 250 نقطة، المجلد **03**): العلم هو **كوكي** بوت
>   الأدمن = `MOI{st0r3d_xss_st34ls_4dm1n_c00k13}` (الكوكي ليس `HttpOnly`).
> - **SupportDesk — Blind XSS** (المنفذ **8007**، 450 نقطة، المجلد **44**): كوكي البوت `HttpOnly`،
>   والعلم في صفحة `/admin/vault` الداخلية = `MOI{bl1nd_xss_3xf1ltr4t3s_1nt3rn4l_p4n3l}`.

> ملاحظة إعادة الحلّ: التحديات **41–49** (9 تحديات: 4 ويب + 5 تشفير) كانت مفقودة من جلسة محذوفة،
> فأُعيد حلّها مباشرةً من الأهداف الحيّة وأُودعت هنا لإكمال 49/49.
