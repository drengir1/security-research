#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wrong Costume
التعرّف على النوع الحقيقي من بايتات التوقيع وتصحيح الامتداد.
The flag is drawn inside the pixels - open the fixed file to read it.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import os

MAGIC = {
    b"\x89PNG\r\n\x1a\n": ("png", "PNG image"),
    b"\xff\xd8\xff":        ("jpg", "JPEG image"),
    b"GIF87a":               ("gif", "GIF image"),
    b"GIF89a":               ("gif", "GIF image"),
    b"PK\x03\x04":           ("zip", "ZIP archive"),
    b"%PDF":                 ("pdf", "PDF document"),
    b"\x7fELF":              ("elf", "ELF executable"),
}


def identify(data):
    for sig, (ext, desc) in MAGIC.items():
        if data.startswith(sig):
            return ext, desc
    return None, "unknown"


def main(path="evidence.jpg"):
    data = open(path, "rb").read()
    print(f"[*] {path}: first bytes = {data[:8].hex(' ')}")
    ext, desc = identify(data)
    print(f"[*] real type: {desc}  (claimed: .{path.rsplit('.', 1)[-1]})")
    if ext is None:
        return
    fixed = os.path.splitext(path)[0] + "_fixed." + ext
    with open(fixed, "wb") as f:
        f.write(data)
    print(f"[+] wrote {fixed} - open it, the flag is rendered in the pixels")

    try:
        from PIL import Image
        img = Image.open(fixed)
        print(f"[*] image opens fine: {img.size} {img.mode}")
    except Exception as e:
        print(f"[-] PIL could not open it: {e}")


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "evidence.jpg")
