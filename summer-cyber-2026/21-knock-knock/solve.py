#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Knock Knock
العلم يُبنى على المكدس من ثوابت movabs مموّهة بـXOR (0x13).
Static recovery: find the key, pull the immediates, reassemble by stack offset.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import re
import struct


def find_xor_key(data, marker=b"MOI{"):
    """Single-byte key such that some region decodes to the flag prefix."""
    for key in range(1, 256):
        plain = bytes(b ^ key for b in data)
        idx = plain.find(marker)
        if idx >= 0:
            return key, idx
    return None, -1


def extract_movabs(data, key, start, end):
    """Yield (code_offset, 8 decoded bytes) for movabs rax/rdx immediates."""
    out = []
    i = start
    while i < end - 10:
        # 48 b8 = movabs rax, imm64 ; 48 ba = movabs rdx, imm64
        if data[i] == 0x48 and data[i + 1] in (0xB8, 0xBA):
            imm = data[i + 2:i + 10]
            out.append((i, bytes(b ^ key for b in imm)))
            i += 10
        else:
            i += 1
    return out


def main(path="challenge"):
    data = open(path, "rb").read()

    pw = re.findall(rb"[\x20-\x7e]{6,}", data)
    for s in pw:
        if b"op3n" in s or b"s3sam3" in s:
            print(f"[+] hardcoded password: {s.decode()}")

    key, idx = find_xor_key(data)
    print(f"[*] xor key = {hex(key)} (flag prefix decodes at {hex(idx)})")

    chunks = extract_movabs(data, key, idx - 0x40, idx + 0x80)
    print("[*] movabs immediates in the flag-building routine:")
    for off, dec in chunks:
        printable = all(0x20 <= c < 0x7F for c in dec)
        print(f"    {hex(off)}: {dec!r}{'' if printable else '   (not text)'}")

    # Stack layout recovered from the disassembly: base rbp-0x70.
    # mov [rbp-0x70],rax / [rbp-0x68],rdx / [rbp-0x67],rax / [rbp-0x5f],rdx
    text = [c for _, c in chunks if all(0x20 <= b < 0x7F for b in c)]
    if len(text) < 4:
        print("[-] could not recover all four chunks")
        return
    buf = bytearray(32)
    for offset, chunk in zip((0x00, 0x08, 0x09, 0x11), text[:4]):
        buf[offset:offset + 8] = chunk
    flag = buf.split(b"}")[0].decode() + "}"
    print(f"[+] FLAG: {flag}")
    return flag


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "challenge")
