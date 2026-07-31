#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Just Use Strings
استخراج السلاسل النصية من ملف تنفيذي (بديل مستقل عن أداة strings).
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import re


def strings(data, min_len=4):
    return re.findall(rb"[\x20-\x7e]{%d,}" % min_len, data)


def main(path="challenge"):
    data = open(path, "rb").read()
    print(f"[*] {path}: {len(data)} bytes, ELF={data[:4] == b'\x7fELF'}")
    found = strings(data)
    print(f"[*] {len(found)} printable strings")
    for s in found:
        if b"MOI{" in s:
            m = re.search(rb"MOI\{[^}]*\}", s)
            print(f"[+] FLAG: {m.group(0).decode()}")
            return m.group(0).decode()
    print("[-] no flag string found")


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "challenge")
