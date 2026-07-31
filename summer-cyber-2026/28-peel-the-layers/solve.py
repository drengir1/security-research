#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Layered encoding: Base32 -> Base64
تقشير الطبقات مع التعرّف على نوع كل طبقة من أبجديتها.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import base64
import re

BLOB = "KRKTSSTFGJ3TAZKUJZ4U2MSSMZGTENLKJVDVC6DCNVSGMWTOKZ2WMUJ5HU======"


def guess(text):
    body = text.rstrip("=")
    if re.fullmatch(r"[A-Z2-7]+", body):
        return "base32"
    if re.fullmatch(r"[A-Za-z0-9+/]+", body):
        return "base64"
    return None


def peel(text, max_layers=6):
    for layer in range(1, max_layers + 1):
        kind = guess(text)
        if kind is None:
            print(f"[*] layer {layer}: not an encoding, stopping")
            return text
        decoded = (base64.b32decode if kind == "base32" else base64.b64decode)(text)
        try:
            text = decoded.decode()
        except UnicodeDecodeError:
            print(f"[*] layer {layer}: {kind} -> binary, stopping")
            return decoded
        print(f"[*] layer {layer}: {kind} -> {text}")
        if text.startswith("MOI{"):
            return text
    return text


def main(blob=BLOB):
    print(f"[*] input: {blob}")
    flag = peel(blob)
    print(f"[+] FLAG: {flag}")
    return flag


if __name__ == "__main__":
    import os
    path = "cipher.txt"
    main(open(path).read().strip() if os.path.exists(path) else BLOB)
