#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ancient Scroll - Caesar
فكّ شفرة قيصر: تجربة الإزاحات الـ25 واختيار ما ينتج العلم MOI{...}.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import re


def caesar(text, shift):
    out = []
    for c in text:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            out.append(chr((ord(c) - base - shift) % 26 + base))
        else:
            out.append(c)
    return "".join(out)


def main(path="cipher.txt"):
    data = open(path, encoding="utf-8").read()
    for shift in range(1, 26):
        plain = caesar(data, shift)
        m = re.search(r"MOI\{[^}]*\}", plain)
        if m:
            print(f"[+] shift = {shift}")
            print(plain.strip())
            print(f"[+] FLAG: {m.group(0)}")
            return m.group(0)
    print("[-] no shift produced a flag")


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "cipher.txt")
