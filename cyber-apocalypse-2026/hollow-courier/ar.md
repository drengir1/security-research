---
title: "Hollow Courier — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Secure Coding"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{thr33_kn0ck5_0n_s34led_g4t3s_ee9bcfae4d6dafb999fd2ce51d3c0327}"
tags: [secure-coding, flask, proxyfix, headers]
lang: ar
dir: rtl
---

# Hollow Courier

> *وصل مهندسو Stormbound إلى brineworks السفلى في Crownspire بعد أن ترددت الإنذارات في أنفاق Ash Vault. ما زال الختم القديم محروساً بواسطة HMI منسي وPLC interlock، وعلى اللاعب استعادة ما يكفي من سياق العملية لتفعيل إنذار الختم النهائي.*

**TL;DR** — كان هذا تحدي Secure Coding متنكرًا في قصة HMI/PLC. استضافت الخدمة مستودع Git وكانت تقيم التصحيحات المدفوعة إلى فرع `developer`. كان تطبيق Flask الضعيف يثق بقفزتين من `X-Forwarded-For` عبر `ProxyFix(x_for=2)`، رغم أن Caddy يوفر قفزة perimeter واحدة منظفة فقط. تغيير ذلك إلى `x_for=1` مع الحفاظ على الشبكات الداخلية المشروعة وإضافة اختبارات regression اجتاز hard scoring وفتح العلم.

---

## ١. النظرة الأولى

كشفت الصفحة الجذرية مستودع SecureCoding مع بيانات الدخول `htb_developer:HTBDeveloperPassword`. شرح README مسار التصحيح: clone للمستودع، العمل على فرع `developer`، push، ثم تترك المنصة تنشئ PR، وبعد الدرجة الكاملة تستدعي `/flag`. كانت الاختبارات المحلية موجودة تحت `checkpoint/tests`.

## ٢. المشكلة بعد إزالة الغلاف القصصي

كان المسار الخطر هو `/app/gate/decree`، ومحمي فقط عبر `gate.require_internal()`. استخدم التطبيق `ProxyFix(app.wsgi_app, x_for=2, x_proto=1, x_host=1)`، لذلك يستطيع المهاجم إضافة عنوان داخلي مزيف في بداية `X-Forwarded-For`؛ وبعد قفزة proxy الحقيقية سيعيد Flask بناء مصدر الطلب كأنه داخلي. حاول التصحيح الأول رفض الشبكات الخاصة كلها، لكن المراجعة أشارت بحق إلى أن ذلك يكسر النشر الداخلي المشروع.

## ٣. المنهج والحل

استنسخت المستودع، وانتقلت إلى فرع `developer`، وعدلت عدد القفزات الموثوقة إلى واحدة، وأعدت الشبكات الداخلية الخاصة، وأضفت اختبارات لسلسلة multi-hop مزورة ولمصدر داخلي مشروع بقفزة واحدة. كما جعل تعديل صغير في DB helper قيمة `GATE_DB` تُقرأ عند الاتصال حتى تستخدم الاختبارات ملفات SQLite مؤقتة نظيفة. قبلت المنصة PR #2، وأعلنت نجاح hard scoring، ثم أعاد `/flag` العلم.

```python
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
```

## ٤. النتيجة

```
FLAG: HTB{thr33_kn0ck5_0n_s34led_g4t3s_ee9bcfae4d6dafb999fd2ce51d3c0327}
```

## لماذا يهم ذلك / الدروس الدفاعية

عندما يكون التطبيق خلف reverse proxy، يجب أن يطابق التحكم بالوصول المعتمد على عنوان المصدر حدود الثقة الفعلية بدقة. اضبط `ProxyFix` أو middleware المكافئ لعدد القفزات الموثوقة بالضبط، واجعل edge proxy يستبدل بيانات forwarding غير الموثوقة بدلاً من إلحاقها كما هي.

---

> **بقلم شاكر محمود** — HTB وإنستغرام: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*جزء من سلسلة write-ups كاملة لفعالية HTB Cyber Apocalypse 2026 «The Salt Crown».*

