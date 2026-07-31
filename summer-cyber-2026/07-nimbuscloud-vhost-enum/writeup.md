# NimbusCloud Staging — vhost enum

| المعلومة | القيمة |
|---|---|
| **التصنيف** | OSINT |
| **الصعوبة** | متوسط |
| **النقاط** | 250 |
| **الهدف** | http://18.185.109.103:8304/ |
| **العلم** | `MOI{h1dd3n_vh0st_subd0m41n_f0und}` |

## وصف التحدي
خادم واحد يستضيف عدة مواقع خفية (virtual hosts). المطلوب إيجاد الـ vhost الصحيح
وقراءة العلم من الصفحة الداخلية. التلميح يقترح ضبط ترويسة `Host` بأسماء
نطاقات فرعية محتملة عبر `curl -H "Host: X"`.

## الفكرة
الخادم العكسي (reverse proxy) يوجّه الطلبات بناءً على ترويسة `Host`، وليس على عنوان IP.
أي أن الوصول إلى موقع «داخلي» لا يحتاج أكثر من إرسال الاسم الصحيح في الترويسة —
وهذا ليس تحكّمًا في الوصول (access control) بل مجرّد توجيه.

المفتاح العملي هنا: **الخادم يردّ على كل Host مجهول بنفس الصفحة الافتراضية وبنفس الحجم
بالضبط (3781 بايت)**. لذلك لا فائدة من مراقبة رمز الحالة (كلها `200 OK`)؛
الـ vhost الحقيقي هو الوحيد الذي **يختلف حجم استجابته**.

## خطوات الحل

1. الصفحة الافتراضية تسرّب خريطة المواقع في تعليق HTML داخلي:
   ```bash
   curl -s http://18.185.109.103:8304/ | grep -A6 "infra note"
   ```
   ```
   prod   -> nimbuscloud.ctf / www.nimbuscloud.ctf
   cdn    -> cdn.nimbuscloud.ctf
   dev    -> dev.nimbuscloud.ctf   (staging box, Host-restricted, do NOT index)
   ```

2. تأكيد إضافي من ملف الإعدادات `/assets/site.js`:
   ```js
   // TODO(devops): remove before GA - points at the internal box
   // devApiBase: 'https://dev.nimbuscloud.ctf/api/v1',
   buildHost: 'dev.nimbuscloud.ctf'
   ```
   و`robots.txt` يمنع `/internal/` و`/staging/` ويشير إلى نفس الملف.
   أما المسار `deploy/vhosts.txt` المذكور في التعليق فيعيد **404** (خدعة).

3. مسح ترويسة `Host` — انظر إلى الحجم لا إلى رمز الحالة
   ([`solve.sh`](solve.sh)):
   ```bash
   bash solve.sh
   ```
   ```
   nimbuscloud.ctf            HTTP 200  3781 bytes   NimbusCloud - Cloud infrastructure…
   www.nimbuscloud.ctf        HTTP 200  3781 bytes   NimbusCloud - Cloud infrastructure…
   cdn.nimbuscloud.ctf        HTTP 200  3781 bytes   NimbusCloud - Cloud infrastructure…
   dev.nimbuscloud.ctf        HTTP 200  1308 bytes   NimbusCloud STAGING - Internal   ←
   staging.nimbuscloud.ctf    HTTP 200  3781 bytes   NimbusCloud - Cloud infrastructure…
   admin.nimbuscloud.ctf      HTTP 200  3781 bytes   NimbusCloud - Cloud infrastructure…
   internal.nimbuscloud.ctf   HTTP 200  3781 bytes   NimbusCloud - Cloud infrastructure…
   ```
   الأسماء `staging.` و`admin.` و`internal.` كلها خدع رغم ورودها في التلميح.

4. جلب الـ vhost الحقيقي:
   ```bash
   curl -s -H "Host: dev.nimbuscloud.ctf" http://18.185.109.103:8304/
   ```
   الصفحة الداخلية تعرض: `host: dev.nimbuscloud.ctf`، `build: 2026.07.14-rc3`،
   `deployer: ci-bot@nimbuscloud.ctf`، ثم `secret_marker (staging only)` وفيه العلم.

## العلم
```
MOI{h1dd3n_vh0st_subd0m41n_f0und}
```

## ملاحظة دفاعية
- لا تعتمد على ترويسة `Host` كوسيلة حماية؛ فهي بيانات يتحكّم بها العميل بالكامل.
  بيئات التطوير يجب أن تُقيَّد على مستوى الشبكة (قائمة سماح للعناوين، VPN، أو مصادقة).
- امنع الوصول من الإنترنت إلى بيئات staging بدل الاعتماد على «عدم معرفة الاسم».
- نظّف تعليقات HTML وملفات الإعدادات من أسماء المضيفات الداخلية قبل النشر —
  الصفحة نفسها هي التي سرّبت اسم الـ vhost هنا.
- اجعل استجابة الـ vhost الافتراضي `404` أو `421 Misdirected Request` بدل صفحة موحّدة،
  حتى لا يصبح فرق الحجم مؤشّرًا يكشف الأسماء الصحيحة.
