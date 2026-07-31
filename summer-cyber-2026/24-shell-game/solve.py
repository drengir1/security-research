#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shell Game
استخراج متغيّر base64 من سكربت شِل وفكّه دون تشغيل السكربت.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import base64
import re


def main(path="challenge.sh"):
    src = open(path, encoding="utf-8").read()
    print("[*] script source:")
    print(src)

    for var, val in re.findall(r'(\w+)="([A-Za-z0-9+/=]{16,})"', src):
        print(f"[*] base64-looking variable ${var} = {val}")
        try:
            decoded = base64.b64decode(val).decode()
        except Exception:
            continue
        print(f"[+] decoded: {decoded}")
        if "MOI{" in decoded:
            print(f"[+] FLAG: {decoded.strip()}")
            return decoded.strip()


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "challenge.sh")
