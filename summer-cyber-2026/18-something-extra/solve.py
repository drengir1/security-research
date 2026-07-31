#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Something Extra
اقتطاع أرشيف ZIP مُلحَق بعد نهاية PNG وطباعة محتواه.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import io
import zipfile


def main(path="cover.png"):
    data = open(path, "rb").read()
    iend = data.find(b"IEND")
    zip_off = data.find(b"PK\x03\x04")
    print(f"[*] file size    : {len(data)}")
    print(f"[*] IEND at      : {hex(iend)} (png ends at {hex(iend + 8)})")
    print(f"[*] ZIP sig at   : {hex(zip_off)}")
    if zip_off < 0:
        print("[-] no appended archive")
        return

    carved = data[zip_off:]
    with open("extracted.zip", "wb") as f:
        f.write(carved)
    print(f"[+] carved {len(carved)} bytes -> extracted.zip")

    zf = zipfile.ZipFile(io.BytesIO(carved))
    for name in zf.namelist():
        content = zf.read(name)
        print(f"[*] {name}: {content!r}")
        if b"MOI{" in content:
            print(f"[+] FLAG: {content.decode().strip()}")


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "cover.png")
