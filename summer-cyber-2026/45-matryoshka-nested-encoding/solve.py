#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Matryoshka — Nested Encoding  (crypto03, port 8103)
يفكّ خمس طبقات ترميز متداخلة من secret.txt:
  1) Base64   ->  2) Hex   ->  3) Base32   ->  4) Base85   ->  5) ROT13
حلّ offline من الملف المحفوظ. شغّله مرّة لإعادة إنتاج العلم.
"""
import sys, os, base64, codecs, re
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    data = open(os.path.join(HERE, "secret.txt"), "rb").read().strip()
    data = base64.b64decode(data)                       # 1 outermost shell
    data = bytes.fromhex(data.decode().strip())         # 2 pairs of hex tiles
    data = base64.b32decode(data.decode().strip())      # 3 an alphabet of 32
    data = base64.b85decode(data.decode().strip())      # 4 a denser 85
    text = codecs.encode(data.decode(), "rot13")        # 5 the rotten core, 13 turns
    print(text.strip())
    m = re.search(r"MOI\{[^}]*\}", text)
    print("[+] FLAG:", m.group(0) if m else "NOT FOUND")

if __name__ == "__main__":
    main()
