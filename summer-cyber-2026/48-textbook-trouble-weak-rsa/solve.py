#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Textbook Trouble — Weak RSA  (crypto, port 8106, 300pt)
العددان الأوّليان p و q وُلّدا "متقاربين جدًّا"، لذا تفكيك فيرما (Fermat)
يكسر n في خطوات قليلة: n = a^2 - b^2 = (a-b)(a+b) مع a ≈ sqrt(n).
حلّ offline من key.txt.
"""
import sys, os, re, math
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass

HERE = os.path.dirname(os.path.abspath(__file__))

def fermat(n):
    a = math.isqrt(n)
    if a * a < n:
        a += 1
    while True:
        b2 = a * a - n
        b = math.isqrt(b2)
        if b * b == b2:
            return a - b, a + b
        a += 1

def main():
    txt = open(os.path.join(HERE, "key.txt")).read()
    n = int(re.search(r"n\s*=\s*(\d+)", txt).group(1))
    e = int(re.search(r"e\s*=\s*(\d+)", txt).group(1))
    c = int(re.search(r"c\s*=\s*(\d+)", txt).group(1))

    p, q = fermat(n)
    assert p * q == n
    print("[*] p =", p)
    print("[*] q =", q)
    print("[*] |q - p| =", q - p)

    d = pow(e, -1, (p - 1) * (q - 1))
    m = pow(c, d, n)
    pt = m.to_bytes((m.bit_length() + 7) // 8, "big")
    print("[*] plaintext:", pt.decode("latin1"))
    mo = re.search(rb"MOI\{[^}]*\}", pt)
    print("[+] FLAG:", mo.group(0).decode() if mo else "NOT FOUND")

if __name__ == "__main__":
    main()
