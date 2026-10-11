#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Caesar - shift 3
تجربة الإزاحات الـ25 واختيار ما ينتج MOI{...}.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import re

CIPHER = "PRL{f43v4u_vk1iw_wku33}"


def caesar(text, shift):
    out = []
    for c in text:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            out.append(chr((ord(c) - base - shift) % 26 + base))
        else:
            out.append(c)
    return "".join(out)


def main(cipher=CIPHER):
    for shift in range(1, 26):
        plain = caesar(cipher, shift)
        if re.fullmatch(r"MOI\{[^}]*\}", plain):
            print(f"[+] shift = {shift}")
            print(f"[+] FLAG: {plain}")
            return plain
    print("[-] no shift matched")


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else CIPHER)
