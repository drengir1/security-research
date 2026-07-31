#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Single-byte XOR
كسر XOR أحادي البايت بالقوة العمياء مع تصفية بالنص المعلوم MOI{.
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

CIPHER_HEX = "17151321296b343d36690538232e6905226a2805316b3636693e27"


def main(hexstr=CIPHER_HEX):
    data = bytes.fromhex(hexstr)
    print(f"[*] ciphertext: {len(data)} bytes")

    # shortcut: the first plaintext byte is always 'M'
    print(f"[*] derived directly: key = {hex(data[0] ^ ord('M'))}")

    for key in range(256):
        plain = bytes(b ^ key for b in data)
        if plain.startswith(b"MOI{") and plain.endswith(b"}"):
            printable = chr(key) if 32 <= key < 127 else "?"
            print(f"[*] key = {hex(key)} ({printable!r})")
            print(f"[+] FLAG: {plain.decode()}")
            return plain.decode()
    print("[-] no key produced a valid flag")


if __name__ == "__main__":
    import os, sys as _s
    if len(_s.argv) > 1:
        main(_s.argv[1])
    elif os.path.exists("cipher.hex"):
        main(open("cipher.hex").read().strip())
    else:
        main()
