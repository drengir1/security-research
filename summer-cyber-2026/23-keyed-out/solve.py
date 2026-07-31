#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Keyed Out
إيجاد مفتاح XOR أحادي البايت بالنص المعلوم MOI{ ثم تجميع العلم من ثوابت المكدس.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

def find_key(data, marker=b"MOI{"):
    for key in range(1, 256):
        plain = bytes(b ^ key for b in data)
        idx = plain.find(marker)
        if idx >= 0:
            return key, idx
    return None, -1


def main(path="challenge"):
    data = open(path, "rb").read()
    key, idx = find_key(data)
    print(f"[*] xor key = {hex(key)}  (flag prefix at {hex(idx)})")

    region_start = idx - 0x20
    i, chunks = region_start, []
    end = idx + 0x60
    while i < end:
        if data[i] == 0x48 and data[i + 1] in (0xB8, 0xBA):     # movabs rax/rdx
            chunks.append(bytes(b ^ key for b in data[i + 2:i + 10]))
            i += 10
        elif data[i] == 0xC7 and data[i + 1] == 0x45:           # mov dword [rbp+d8]
            chunks.append(bytes(b ^ key for b in data[i + 3:i + 7]))
            i += 7
        else:
            i += 1

    print("[*] decoded immediates:")
    for c in chunks:
        print(f"    {c!r}")

    flag = b"".join(chunks)
    flag = flag[:flag.index(b"}") + 1].decode()
    print(f"[+] FLAG: {flag}")
    return flag


if __name__ == "__main__":
    import sys as _s
    main(_s.argv[1] if len(_s.argv) > 1 else "challenge")
