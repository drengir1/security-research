#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Broken Snapshot - Header Repair
رأس صورة PNG تالف (أول 8 بايت مُصفَّرة)، لكن العلم مخزّن نصًّا داخل مقطع tEXt.
حلّان: (1) قراءة العلم مباشرةً عبر strings، (2) إصلاح التوقيع لفتح الصورة.
"""
import re, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

PNG_MAGIC = bytes.fromhex("89504E470D0A1A0A")  # correct PNG signature


def main(path="broken.png"):
    data = bytearray(open(path, "rb").read())
    print(f"[+] first 8 bytes (corrupted): {bytes(data[:8]).hex()}")

    # --- Solution 1: flag is plaintext inside a tEXt chunk ---
    m = re.search(rb"MOI\{[^}]*\}", data)
    print(f"[+] flag via strings: {m.group().decode()}")

    # --- Solution 2 (optional): repair the PNG signature to view the image ---
    data[:8] = PNG_MAGIC
    out = path.replace(".png", "_fixed.png")
    open(out, "wb").write(data)
    print(f"[+] header repaired, saved: {out}")


if __name__ == "__main__":
    main(*sys.argv[1:])
