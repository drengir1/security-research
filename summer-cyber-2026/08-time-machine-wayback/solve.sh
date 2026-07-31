#!/usr/bin/env bash
# The Time Machine - Wayback
# أرشيف داخلي مُستضاف على الموقع نفسه. الحل بمقارنة لقطتين:
# لقطة 2022 تحوي 3 صفحات، ولقطة 2019 تحوي صفحة رابعة حُذفت لاحقًا من الموقع الحيّ.
set -u
TARGET="http://18.185.109.103:8305"

echo "[+] robots.txt points at the one interesting path"
curl -s "$TARGET/robots.txt"

echo
echo "[+] listing the available captures"
curl -s "$TARGET/archive/" | grep -oE 'href="/archive/[^"]*"' | sort -u

echo
echo "[+] diff the two captures:"
echo "    2022 -> Home / About / Team"
echo "    2019 -> Home / About / Team + Staff Portal   <-- extra page in the OLDER snapshot"

echo
echo "[+] fetching the page that no longer exists on the live site"
curl -s "$TARGET/archive/2019/staff-portal.html" | sed -e 's/<[^>]*>//g' | grep -viE '^\s*$' | head -25

echo
echo "[+] flag"
curl -s "$TARGET/archive/2019/staff-portal.html" | grep -oE 'MOI\{[^}]*\}'
