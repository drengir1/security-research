#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
The Merchant Ledger - Vigenere
فكّ Vigenere بالمفتاح MERCHANT (اسم العائلة المذكور في صفحة التحدي).
المفتاح يتقدّم على الأحرف فقط؛ الترويسة غير المشفّرة تُتجاوَز.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import re


def vigenere_decrypt(text, key):
    out, i = [], 0
    for c in text:
        if c.isalpha():
            base = 65 if c.isupper() else 97
            k = ord(key[i % len(key)].upper()) - 65
            out.append(chr((ord(c) - base - k) % 26 + base))
            i += 1
        else:
            out.append(c)
    return "".join(out)


def main(path="cipher.txt", key="MERCHANT"):
    data = open(path, encoding="utf-8").read()
    # the file opens with a cleartext header; ciphertext starts after the rule
    cut = data.index("----")
    plain = vigenere_decrypt(data[cut:], key)
    print(plain.strip()[:400])
    m = re.search(r"MOI\{[^}]*\}", plain)
    if m:
        print(f"[+] key = {key}")
        print(f"[+] FLAG: {m.group(0)}")
        return m.group(0)
    print("[-] wrong key")


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "cipher.txt",
         _s.argv[2] if len(_s.argv) > 2 else "MERCHANT")
