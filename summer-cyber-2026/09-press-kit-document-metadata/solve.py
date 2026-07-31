#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Press Kit - Document Metadata
استخراج العلم من ميتاداتا ملف PDF (قاموس معلومات المستند /Author و /Keywords).
يعمل بلا اتصال بالإنترنت انطلاقًا من الملف المحفوظ press-release.pdf
"""
import re
import sys
import zlib

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

KEYS = (b"Author", b"Producer", b"Creator", b"Title",
        b"Subject", b"Keywords", b"CreationDate", b"ModDate")


def main(path="press-release.pdf"):
    data = open(path, "rb").read()
    print(f"[+] file: {path} ({len(data)} bytes)")

    # The Document Information Dictionary is plain text in the trailer,
    # so a direct regex over the raw bytes is enough - no decompression needed.
    print("[+] document information dictionary:")
    pattern = rb"/(" + b"|".join(KEYS) + rb")\s*(\([^)]*\)|<[0-9A-Fa-f\s]*>)"
    for m in re.finditer(pattern, data):
        print("    " + m.group(0).decode("latin1")[:200])

    # Some PDFs hide metadata inside compressed object streams; check those too.
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", data, re.S):
        try:
            dec = zlib.decompress(m.group(1).strip(b"\r\n"))
        except Exception:
            continue
        for hit in re.findall(rb"MOI\{[ -~]{0,80}\}", dec):
            print("    [compressed stream] " + hit.decode("latin1"))

    flags = sorted(set(re.findall(rb"MOI\{[ -~]{0,80}\}", data)))
    print(f"[+] distinct flags found: {len(flags)}")
    for f in flags:
        print("[FLAG] " + f.decode("latin1"))
    return 0 if flags else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
