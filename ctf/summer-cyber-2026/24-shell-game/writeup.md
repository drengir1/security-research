# Shell Game

| التصنيف | الصعوبة | النقاط | الهدف | العلم |
|---|---|:---:|---|---|
| Reversing | سهل | 15 | http://63.177.115.86/files/reversing/15-shell-game/ (`challenge.sh`) | `MOI{sh3ll_0bfusc4t10n_0ff}` |

## وصف التحدي
سكربت شِل يُخفي العلم. شغّله أو اقرأه لتكتشف كيف يفكّه.
التلميح: المتغيّر `s` هو base64 — فكّه.

## الفكرة
السكربت يخزّن العلم مرمّزًا بـBase64 في المتغيّر `s`، ويطبعه فقط إذا مُرِّر الوسيط `--unlock`.
لكن الشرط مجرّد **بوابة في الواجهة**: البيانات موجودة في الملف بغضّ النظر عن تحقّق الشرط،
ويمكن فكّها دون تشغيل السكربت إطلاقًا. الترميز ليس تشفيرًا — لا مفتاح فيه.

## خطوات الحل

1. تنزيل السكربت وقراءته:
   ```bash
   curl -O http://63.177.115.86/files/reversing/15-shell-game/challenge.sh
   cat challenge.sh
   ```
   ```bash
   s="TU9Je3NoM2xsXzBiZnVzYzR0MTBuXzBmZn0="
   if [ "$1" == "--unlock" ]; then
       echo "$s" | base64 -d; echo
   else
       echo "Access denied. (ما الذي يخزّنه المتغيّر s؟)"
   fi
   ```

2. تجاوز البوابة بفكّ الترميز مباشرةً:
   ```bash
   echo 'TU9Je3NoM2xsXzBiZnVzYzR0MTBuXzBmZn0=' | base64 -d
   ```
   أو `bash challenge.sh --unlock`، أو عبر السكربت المرفق:
   ```bash
   python solve.py challenge.sh
   ```

## العلم
```
MOI{sh3ll_0bfusc4t10n_0ff}
```

## ملاحظة دفاعية
Base64 ترميز لا تشفير، وأي شرط داخل سكربت بيد المستخدم قابل للتخطّي (تعديل السطر، تمرير
الوسيط، أو قراءة المتغيّر). لا تعتمد على منطق العميل لحجب بيانات — احجبها من المصدر.
