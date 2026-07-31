#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Say Cheese
العلم مخبّأ في مقطع تعليق JPEG (COM / FFFE) لا في وسوم EXIF.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import re
from PIL import Image, ExifTags


def com_segments(data):
    """Walk JPEG markers and yield (offset, payload) for every COM segment."""
    i = 2                                   # skip SOI (FFD8)
    while i < len(data) - 1:
        if data[i] != 0xFF:
            break
        marker = data[i + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        if marker == 0xFE:                  # COM
            yield i + 4, data[i + 4:i + 2 + seg_len]
        if marker == 0xDA:                  # SOS -> entropy data follows
            break
        i += 2 + seg_len


def main(path="vacation.jpg"):
    exif = Image.open(path).getexif()
    print("[*] EXIF tags (decoys):")
    for tag, val in exif.items():
        print(f"    {ExifTags.TAGS.get(tag, tag)} = {val!r}")

    data = open(path, "rb").read()
    for off, payload in com_segments(data):
        print(f"[*] COM segment @ {hex(off)}: {payload!r}")

    m = re.search(rb"MOI\{[^}]*\}", data)
    if m:
        print(f"[+] FLAG: {m.group(0).decode()}")
        return m.group(0).decode()


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "vacation.jpg")
