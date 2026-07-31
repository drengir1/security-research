#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pixels Lie
كشف بيانات مُلحَقة بعد مقطع IEND في صورة PNG.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import re


def main(path="photo.png"):
    data = open(path, "rb").read()
    iend = data.find(b"IEND")
    png_end = iend + 8                      # 4-byte type + 4-byte CRC
    print(f"[*] file size : {len(data)}")
    print(f"[*] IEND at   : {hex(iend)}  -> png ends at {hex(png_end)}")
    trailer = data[png_end:]
    print(f"[*] trailing  : {len(trailer)} bytes after IEND")
    print(f"[*] content   : {trailer!r}")
    m = re.search(rb"MOI\{[^}]*\}", data)
    if m:
        print(f"[+] FLAG: {m.group(0).decode()}")
        return m.group(0).decode()


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "photo.png")
