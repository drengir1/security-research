#!/usr/bin/env python3
"""
Helper used during RE of the ESP32-S3 firmware.

Xtensa linear disassembly desyncs on literal pools, so instead of trusting a
linear sweep we resolve data cross-references by hand-decoding `l32r`
(PC-relative literal load) and `call0/4/8/12` targets. This is the "xref by
literal" technique referenced in the write-up.

- find_l32r_loading(value): every l32r whose loaded literal == `value`
  (i.e. the code sites that reference a given pointer / constant)
- callers_of(addr): every call* instruction targeting `addr`

Requires only the raw firmware.bin and the ESP-IDF segment map below.
Usage: python xref_l32r.py firmware.bin
"""
import struct, sys

# (vaddr, length, file_offset) for the executable + data segments of the image
SEGS_CODE = [
    (0x40374000, 0x8060,  0x37FB8),   # IRAM
    (0x42000020, 0x9A404, 0x40020),   # IROM (main code)
    (0x4037C060, 0xAAE4,  0xDA42C),   # IRAM
]


def l32r_target(pc, imm16):
    off = (0xFFFC0000 | (imm16 << 2)) & 0xFFFFFFFF
    if off & 0x80000000:
        off -= 0x100000000
    return (((pc + 3) & 0xFFFFFFFC) + off) & 0xFFFFFFFF


def call_target(pc, b0, b1, b2):
    off = (b0 >> 6) | (b1 << 2) | (b2 << 10)   # 18-bit
    if off & 0x20000:
        off -= 0x40000
    return ((pc & 0xFFFFFFFC) + (off << 2) + 4) & 0xFFFFFFFF


def literals_holding(d, value):
    """Offsets in code segments where a 4-byte LE word == value (a literal)."""
    needle = struct.pack("<I", value)
    out = []
    for vb, ln, fo in SEGS_CODE:
        i = fo
        while True:
            j = d.find(needle, i, fo + ln)
            if j < 0:
                break
            if (j - fo) % 4 == 0:
                out.append(vb + (j - fo))
            i = j + 1
    return out


def find_l32r_loading(d, value):
    """Every l32r that loads a literal whose *content* == value."""
    lit_addrs = set(literals_holding(d, value))
    hits = []
    for vb, ln, fo in SEGS_CODE:
        for f in range(fo, fo + ln - 3):
            if (d[f] & 0x0F) == 1:                       # l32r opcode nibble
                pc = vb + (f - fo)
                imm = d[f + 1] | (d[f + 2] << 8)
                if l32r_target(pc, imm) in lit_addrs:
                    hits.append(pc)
    return sorted(set(hits))


def callers_of(d, want):
    res = []
    for vb, ln, fo in SEGS_CODE:
        for f in range(fo, fo + ln - 3):
            if (d[f] & 0x0F) == 5:                       # call* opcode nibble
                pc = vb + (f - fo)
                if call_target(pc, d[f], d[f + 1], d[f + 2]) == want:
                    res.append((pc, (d[f] >> 4) & 3))
    return res


if __name__ == "__main__":
    d = open(sys.argv[1], "rb").read()
    BLOB_CT = 0x3C0B103B          # the real ciphertext
    DECRYPTOR = 0x42002CA0        # LCG-XOR routine
    print("[*] l32r sites loading ciphertext ptr:",
          [hex(x) for x in find_l32r_loading(d, BLOB_CT)])
    print("[*] callers of LCG decryptor:",
          [(hex(a), f"call{n*4}") for a, n in callers_of(d, DECRYPTOR)])
