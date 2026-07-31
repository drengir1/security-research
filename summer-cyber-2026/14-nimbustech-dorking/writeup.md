# NimbusTech — Dorking

| المعلومة | القيمة |
|---|---|
| **التصنيف** | OSINT |
| **الصعوبة** | سهل |
| **النقاط** | 125 |
| **الهدف** | http://18.185.109.103:8301/ |
| **العلم** | `MOI{r0b0ts_txt_l3d_t0_th3_l34k}` |

## وصف التحدي
موقع شركة NimbusTech. الميتاداتا العامة (`robots.txt` و`sitemap.xml`) تكشف عن
صفحة تسريب. التلميح يقول إن «القائمة الممنوعة تكشف المسار».

## الفكرة
`robots.txt` **ليس وسيلة تحكّم في الوصول**؛ إنه طلب مهذّب موجّه لعناكب البحث،
وقراءته متاحة للجميع. حين تُدرَج فيه مسارات حسّاسة فإنك عمليًا تنشر
**خريطة للأماكن التي تريد إخفاءها**.

والمفارقة هنا أن الملفين يتناقضان:

- `robots.txt` يمنع الفهرسة داخل `/backup/`،
- بينما `sitemap.xml` يُعلن **اسم ملف بعينه داخل `/backup/`** ويطلب فهرسته.

فاجتماع الملفين يسلّم المسار الكامل مباشرة دون أي تخمين أو تخريب (brute-force).

## خطوات الحل

1. قراءة `robots.txt`:
   ```bash
   curl -s http://18.185.109.103:8301/robots.txt
   ```
   ```
   User-agent: *
   Disallow: /internal/
   Disallow: /backup/
   Disallow: /cgi-bin/
   Sitemap: /sitemap.xml
   ```

2. قراءة `sitemap.xml` — وفيه المسار المسرَّب:
   ```bash
   curl -s http://18.185.109.103:8301/sitemap.xml | grep -oE '<loc>[^<]*</loc>'
   ```
   ```
   /  /about  /careers  /contact
   /backup/db-notes.txt        ← داخل مجلد ممنوع في robots
   ```

3. جلب الملف (السكربت المرفق [`solve.sh`](solve.sh) ينفّذ الخطوات كلها):
   ```bash
   bash solve.sh
   ```

4. الملف مذكّرة ترحيل قاعدة بيانات داخلية:
   ```
   NimbusTech Corp — Database migration notes (INTERNAL)
   Author : j.okafor (DBA)    Ticket : NT-8842

   TODO before go-live:
     - rotate the service account credentials below
     - purge this file from the web root (do NOT ship to prod!)
     - confirm /backup/ is blocked at the load balancer

   Recovery token (delete me):
     MOI{r0b0ts_txt_l3d_t0_th3_l34k}
   ```
   لافت أن قائمة المهام داخل الملف نفسه تطلب حذفه وحجب `/backup/` — ولم يُنفَّذ أيٌّ منهما.

## العلم
```
MOI{r0b0ts_txt_l3d_t0_th3_l34k}
```

## ملاحظة دفاعية
- لا تضع مسارات حسّاسة في `robots.txt`؛ فهو أول ملف يقرأه المهاجم. احجب الوصول
  فعليًا (مصادقة، قواعد على الخادم/موازن الحمل) بدل الاكتفاء بطلب عدم الفهرسة.
- لا تُبقِ نسخًا احتياطية أو مذكّرات داخلية داخل جذر الويب (`web root`) إطلاقًا.
- راجع `sitemap.xml` المولَّد آليًا؛ فقد يُدرج ملفات لم يُقصد نشرها ويناقض قيود `robots`.
- عند تسرّب بيانات اعتماد، التدوير (rotation) أولًا ثم الحذف — لا الحذف وحده.
