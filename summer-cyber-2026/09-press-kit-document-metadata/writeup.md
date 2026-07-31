# Press Kit — Document Metadata

| المعلومة | القيمة |
|---|---|
| **التصنيف** | OSINT |
| **الصعوبة** | سهل |
| **النقاط** | 150 |
| **الهدف** | http://18.185.109.103:8306/ (`press-release.pdf`) |
| **العلم** | `MOI{d0cum3nt_m3t4d4t4_4uth0r_fl4g}` |

## وصف التحدي
ملف press kit فيه PDF عام. المؤلّف نسي إزالة معلوماته من ميتاداتا الملف.
التلميح يوجّه إلى `exiftool` أو `pdfinfo` لقراءة حقلَي `Author` و`Producer`.

## الفكرة
ملفات PDF تحمل **قاموس معلومات المستند** (Document Information Dictionary)
في مقطع الـ trailer، وفيه حقول مثل `/Author` و`/Title` و`/Producer` و`/Keywords`.
هذه الحقول تُملأ تلقائيًا من إعدادات البرنامج واسم المستخدم، وتبقى في الملف بعد النشر
لأن أحدًا لا يراها عند فتح المستند بشكل طبيعي.

هنا الحقول **نص صريح** داخل الملف (ليست في مجرى مضغوط)، فيكفي البحث المباشر في البايتات.

## خطوات الحل

1. الوصول إلى الملف من صفحة `/press-kit`:
   ```bash
   curl -s http://18.185.109.103:8306/press-kit | grep -oE 'href="[^"]*\.pdf"'
   # /downloads/press-release.pdf
   curl -O http://18.185.109.103:8306/downloads/press-release.pdf
   ```

2. قراءة الميتاداتا. على نظام فيه الأدوات:
   ```bash
   exiftool -Author -Keywords press-release.pdf
   pdfinfo press-release.pdf
   ```

   وبدونها، السكربت المرفق [`solve.py`](solve.py) يستخرجها مباشرة من البايتات
   (ويفحص أيضًا المجاري المضغوطة احتياطًا):
   ```bash
   python solve.py
   ```

3. النتيجة:
   ```
   /Author   (MOI{d0cum3nt_m3t4d4t4_4uth0r_fl4g})
   /Keywords (Aurora Dynamics, press kit, Helios Cell, grid storage, MOI{…})
   /Creator  (Aurora Dynamics Press Publisher 3.1)
   /Producer (Aurora Dynamics Communications Suite)
   /Subject  (Official press release. Media enquiries: press@auroradynamics.example)
   /Title    (Aurora Dynamics Press Release: Helios Cell Launch)
   ```

العلم في حقل `/Author`، ومكرَّر داخل `/Keywords` (يظهر 5 مرات في الملف إجمالًا).

## العلم
```
MOI{d0cum3nt_m3t4d4t4_4uth0r_fl4g}
```

## ملاحظة دفاعية
- نظّف ميتاداتا أي مستند قبل نشره علنًا:
  ```bash
  exiftool -all:all= press-release.pdf
  ```
- الميتاداتا تسرّب عادةً أسماء الموظفين، ومسارات داخلية، وإصدارات البرامج المستخدمة —
  وكلها مادة استطلاع مفيدة للمهاجم (تحديد الأهداف وبناء رسائل تصيّد مقنعة).
- اجعل التنظيف خطوة آلية ضمن مسار النشر، لا إجراءً يدويًا يعتمد على تذكّر الموظف.
