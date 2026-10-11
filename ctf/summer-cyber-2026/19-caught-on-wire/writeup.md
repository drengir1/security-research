# Caught On Wire

| التصنيف | الصعوبة | النقاط | الهدف | العلم |
|---|---|:---:|---|---|
| Forensics | سهل | 15 | http://63.177.115.86/files/forensics/20-caught-on-wire/ (`capture.pcap`) | `MOI{pc4p_http_str34m}` |

## وصف التحدي
التقطنا حركة شبكة تحتوي على تنزيل ملف. العلم داخل الاتصال.
التلميح: افتحه بـ Wireshark ← Follow ← HTTP Stream (أو `tshark`).

## الفكرة
الالتقاط جلسة TCP قصيرة تحمل طلب HTTP **غير مشفّر**. بما أن لا TLS، فإن الطلب والاستجابة
يظهران نصًّا صريحًا داخل حمولات الحزم. «تتبّع التدفّق» (follow stream) ما هو إلا إعادة تجميع
حمولات TCP بترتيبها لاستعادة المحادثة كاملة.

## خطوات الحل

1. تنزيل الالتقاط (640 بايت، 4 حزم):
   ```bash
   curl -O http://63.177.115.86/files/forensics/20-caught-on-wire/capture.pcap
   ```

2. إعادة تجميع التدفّق (بديل مستقل عن Wireshark — يفكّ ترويسات pcap يدويًّا):
   ```bash
   python solve.py capture.pcap
   ```

3. المحادثة المستعادة:
   ```http
   GET /download HTTP/1.1
   Host: files.ctf.local
   User-Agent: curl/8.0

   HTTP/1.1 200 OK
   Content-Type: text/plain
   Content-Length: 60

   Here is the file you requested.
   FLAG: MOI{pc4p_http_str34m}
   ```

## العلم
```
MOI{pc4p_http_str34m}
```

## ملاحظة دفاعية
أي بيانات على HTTP عادي مقروءة لكل من يمرّ عليها الترافيك. افرض HTTPS بترويسة HSTS،
ولا تنقل أسرارًا عبر قنوات غير مشفّرة — ملف التقاط واحد يكفي لكشف كل شيء.
