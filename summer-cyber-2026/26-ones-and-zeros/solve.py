#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Binary -> ASCII
تحويل مجموعات 8-بت إلى محارف.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BITS = ("01001101 01001111 01001001 01111011 01100010 00110001 01101110 00110100 "
        "01110010 01111001 01011111 00110010 01011111 00110100 01110011 01100011 "
        "00110001 00110001 01011111 00110011 00110100 01110011 01111001 01111101")


def main(bits=BITS):
    groups = bits.split()
    print(f"[*] {len(groups)} groups of {len(groups[0])} bits")
    flag = "".join(chr(int(g, 2)) for g in groups)
    print(f"[+] FLAG: {flag}")
    return flag


if __name__ == "__main__":
    import os
    path = "cipher.txt"
    main(open(path).read().strip() if os.path.exists(path) else BITS)
