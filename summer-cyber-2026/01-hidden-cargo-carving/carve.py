#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hidden Cargo - Carving
استخراج أرشيف ZIP مُلحَق بعد نهاية صورة PNG (appended data بعد مقطع IEND).
"""
import io, zipfile, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def main(path="image.png"):
    data = open(path, "rb").read()
    print(f"[+] file size: {len(data)} bytes")

    # PNG ends at the IEND chunk (4-byte type + 4-byte CRC)
    iend = data.find(b"IEND")
    png_end = iend + 8
    print(f"[+] IEND at {iend}, PNG ends at {png_end}")

    # Appended ZIP archive signature
    zip_off = data.find(b"PK\x03\x04", png_end)
    print(f"[+] appended ZIP starts at {zip_off}")

    z = zipfile.ZipFile(io.BytesIO(data[zip_off:]))
    print(f"[+] archive contents: {z.namelist()}")
    for name in z.namelist():
        print(f"\n----- {name} -----")
        print(z.read(name).decode("utf-8", "replace"))


if __name__ == "__main__":
    main(*sys.argv[1:])
