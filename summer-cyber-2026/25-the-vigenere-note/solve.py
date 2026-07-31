#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vigenere - key CYBER
المفتاح يتقدّم على الأحرف فقط؛ الأرقام والرموز تمرّ كما هي.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

CIPHER = "OMJ{z1x3p3p3_l3c_taz3s}"
KEY = "CYBER"


def vigenere_decrypt(text, key):
    out, i = [], 0
    for c in text:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            k = ord(key[i % len(key)].upper()) - 65
            out.append(chr((ord(c) - base - k) % 26 + base))
            i += 1                          # key advances on letters only
        else:
            out.append(c)
    return "".join(out)


def main(cipher=CIPHER, key=KEY):
    print(f"[*] cipher: {cipher}")
    print(f"[*] key   : {key}")
    flag = vigenere_decrypt(cipher, key)
    print(f"[+] FLAG: {flag}")
    return flag


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else CIPHER,
         _s.argv[2] if len(_s.argv) > 2 else KEY)
