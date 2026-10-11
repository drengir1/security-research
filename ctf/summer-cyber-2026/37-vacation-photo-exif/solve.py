#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vacation Photo - EXIF
قراءة حقول EXIF (بما فيها GPS و UserComment) واستخراج العلم منها.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import re
from PIL import Image, ExifTags


def main(path="photo.jpg"):
    img = Image.open(path)
    exif = img.getexif()

    print("[*] main IFD:")
    for tag, val in exif.items():
        print(f"    {ExifTags.TAGS.get(tag, tag)} = {val!r}")

    for name, ifd_tag in (("EXIF", 0x8769), ("GPS", 0x8825)):
        try:
            ifd = exif.get_ifd(ifd_tag)
        except Exception:
            continue
        if not ifd:
            continue
        print(f"[*] {name} IFD:")
        for tag, val in ifd.items():
            label = ExifTags.TAGS.get(tag) or ExifTags.GPSTAGS.get(tag) or tag
            print(f"    {label} = {val!r}")

    blob = open(path, "rb").read()
    found = set(re.findall(rb"MOI\{[^}]*\}", blob))
    for f in found:
        print(f"[+] FLAG: {f.decode()}")
    return found


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "photo.jpg")
