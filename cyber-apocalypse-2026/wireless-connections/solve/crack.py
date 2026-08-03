#!/usr/bin/env python3
"""
Wireless Connections - HTB Cyber Apocalypse 2026: The Salt Crown
Category: Hardware / RE (ESP32-S3) | Difficulty: Hard

Final step: decrypt the 32-byte ciphertext at DROM vaddr 0x3c0b103b using the
Numerical-Recipes LCG keystream XOR found in the firmware:

    state = seed
    state = state*1664525 + 1013904223 (mod 2^32)      # per byte, before use
    out[i] = in[i] ^ ((state >> 16) & 0xff)

The seed = (3 runtime bytes) * FNV_prime(0x01000193). The 3 bytes give a 24-bit
space, so we brute-force X in [0, 2^24) against known plaintext "HTB{".

Usage: python crack.py firmware.bin
"""
import sys

MUL, ADD, MASK, FNV = 0x0019660D, 0x3C6EF35F, 0xFFFFFFFF, 0x01000193

# DROM segment maps vaddr 0x3c0a0020 -> file offset 0x10020
CT_VADDR = 0x3C0B103B
DROM_VADDR, DROM_FOFF = 0x3C0A0020, 0x10020
CT_LEN = 32


def decrypt(ct, seed):
    st = seed & MASK
    out = bytearray()
    for b in ct:
        st = (st * MUL + ADD) & MASK
        out.append(b ^ ((st >> 16) & 0xFF))
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        print("usage: python crack.py firmware.bin")
        sys.exit(1)
    d = open(sys.argv[1], "rb").read()
    f = DROM_FOFF + (CT_VADDR - DROM_VADDR)
    ct = d[f:f + CT_LEN]
    print("[*] ciphertext:", ct.hex())

    for X in range(1 << 24):
        seed = (X * FNV) & MASK
        st = (seed * MUL + ADD) & MASK
        if (ct[0] ^ ((st >> 16) & 0xFF)) != 0x48:      # 'H'
            continue
        out = decrypt(ct, seed)
        if out.startswith(b"HTB{"):
            flag = out.split(b"\x00")[0].decode(errors="replace")
            print(f"[+] X={hex(X)} seed={hex(seed)}")
            print("[+] FLAG:", flag)
            return
    print("[-] no match")


if __name__ == "__main__":
    main()
