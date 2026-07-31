#!/usr/bin/env bash
# Robots Know The Way — قراءة robots.txt ثم زيارة المسار الممنوع
set -euo pipefail
BASE="http://63.177.115.86/w2"
echo "[*] robots.txt:"; curl -s "$BASE/robots.txt"
echo "[*] visiting disallowed path:"; curl -s "$BASE/adm1n_p4n3l/"
