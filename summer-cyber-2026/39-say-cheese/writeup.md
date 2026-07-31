# Say Cheese

| التصنيف | الصعوبة | النقاط | الهدف | العلم |
|---|---|:---:|---|---|
| Forensics | سهل | 15 | http://63.177.115.86/files/forensics/17-say-cheese/ (`vacation.jpg`) | `MOI{3x1f_m3t4d4t4_t3lls}` |

## وصف التحدي
صورة من رحلة… لكن الأهم ليس ما تراه، بل ما هو مكتوب في بياناتها الوصفية (metadata).

## الفكرة
على عكس ما يوحي عنوان التحدي، العلم **ليس** في وسم EXIF، بل في مقطع **التعليق**
`COM` الخاص بصيغة JPEG (العلامة `FFFE`). حقول EXIF هنا خدعة تحوي قيمًا عامة فقط
(`Software = camera`, `Artist = CTF`). أي أداة تقرأ الميتاداتا تُظهر المقطع باسم `Comment`.

## خطوات الحل

1. تنزيل الصورة:
   ```bash
   curl -O http://63.177.115.86/files/forensics/17-say-cheese/vacation.jpg
   ```

2. الفحص السريع:
   ```bash
   grep -aoE 'MOI\{[^}]*\}' vacation.jpg
   ```

3. تحديد المقطع بدقّة (يطبع وسوم EXIF ومقاطع COM معًا):
   ```bash
   python solve.py vacation.jpg
   ```
   ```
   [*] EXIF: Software='camera'  Artist='CTF'      ← خدعة، لا علم فيها
   [*] COM segment @ 0x90 (len 0x1A):  MOI{3x1f_m3t4d4t4_t3lls}
   ```

## العلم
```
MOI{3x1f_m3t4d4t4_t3lls}
```

## ملاحظة دفاعية
لا تقتصر تنقية الميتاداتا على وسوم EXIF؛ صيغة JPEG تحوي مقاطع أخرى (`COM`, `APPn`, XMP، IPTC)
قد تحمل بيانات. الأمر `exiftool -all=` يزيلها جميعًا، بينما تنقية EXIF وحدها تُبقي التعليق.
