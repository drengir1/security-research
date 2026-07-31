#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pixel Secrets - LSB Steganography
استخراج رسالة مخبأة في البِت الأدنى (LSB) لكل بكسل داخل صورة PNG.
يفكّ ضغط مقاطع IDAT ويعكس مرشّحات صفوف PNG يدويًا، ثم يجرّب ترتيبات البتات.
يعمل بلا اتصال بالإنترنت انطلاقًا من الملف المحفوظ stego.png
"""
import re
import struct
import sys
import zlib

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def load_pixels(path):
    data = open(path, "rb").read()
    off, idat, w, h = 8, b"", 0, 0
    while off < len(data):
        ln = struct.unpack(">I", data[off:off + 4])[0]
        typ = data[off + 4:off + 8]
        if typ == b"IHDR":
            w, h, depth, color = struct.unpack(">IIBB", data[off + 8:off + 8 + 10])
            print(f"[+] IHDR {w}x{h} depth={depth} colortype={color}")
        elif typ == b"IDAT":
            idat += data[off + 8:off + 8 + ln]
        off += 12 + ln

    raw = zlib.decompress(idat)
    bpp, stride = 3, w * 3
    rows, prev, pos = [], bytearray(stride), 0
    for _ in range(h):
        f = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if f == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif f == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                c = prev[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + paeth(a, prev[i], c)) & 0xFF
        rows.append(line)
        prev = line
    return w, h, rows


def bits_to_bytes(bits, msb_first):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        chunk = bits[i:i + 8]
        if not msb_first:
            chunk = chunk[::-1]
        v = 0
        for b in chunk:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)


def main(path="stego.png"):
    w, h, rows = load_pixels(path)
    orders = {"RGB": (0, 1, 2), "R": (0,), "G": (1,), "B": (2,), "BGR": (2, 1, 0)}

    for name, chans in orders.items():
        for scan in ("row", "col"):
            bits = []
            if scan == "row":
                for y in range(h):
                    for x in range(w):
                        for c in chans:
                            bits.append(rows[y][x * 3 + c] & 1)
            else:
                for x in range(w):
                    for y in range(h):
                        for c in chans:
                            bits.append(rows[y][x * 3 + c] & 1)
            for msb in (True, False):
                data = bits_to_bytes(bits[:8 * 4000], msb)
                for hit in re.findall(rb"MOI\{[ -~]{0,80}\}", data):
                    order = "msb-first" if msb else "lsb-first"
                    print(f"[+] channels={name} scan={scan} bitorder={order}")
                    print("[FLAG] " + hit.decode("latin1"))
                    return 0
    print("[-] no flag found")
    return 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
