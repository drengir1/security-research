#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
One Byte Wonder — Single-byte XOR  (crypto, port 8104, 150pt)
فقرة إنجليزية طويلة مشفّرة بـXOR ببايت واحد ثابت. فضاء المفاتيح 256 فقط،
والاختيار بتحليل تردّد الحروف الإنجليزية (لا يكفي فحص "قابل للطباعة" لأن عدّة
مفاتيح تُنتج نصًّا مطبوعًا). حلّ offline من xor.txt.
"""
import sys, os, re
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass

HERE = os.path.dirname(os.path.abspath(__file__))
COMMON = " etaoinshrdlu"   # الأحرف الأكثر شيوعًا في الإنجليزية

def score(bs: bytes) -> float:
    s = 0.0
    for b in bs:
        c = chr(b).lower()
        if c in COMMON: s += 2.0
        elif 32 <= b < 127: s += 0.3
        else: s -= 10.0
    return s

def main():
    ct = bytes.fromhex(open(os.path.join(HERE, "xor.txt")).read().strip())
    key = max(range(256), key=lambda k: score(bytes(b ^ k for b in ct)))
    pt = bytes(b ^ key for b in ct).decode("latin1")
    print("[*] key = 0x%02x (%r)" % (key, chr(key)))
    print(pt)
    m = re.search(r"MOI\{[^}]*\}", pt)
    print("[+] FLAG:", m.group(0) if m else "NOT FOUND")

if __name__ == "__main__":
    main()
