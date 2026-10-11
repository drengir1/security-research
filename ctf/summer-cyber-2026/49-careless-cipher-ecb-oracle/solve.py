#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
The Careless Cipher — AES-ECB Encryption Oracle  (Crypto, port 8107, 350pt)
الخدمة تُرجِع AES-ECB( بايتاتك || SECRET ). ECB حتمية لكل كتلة 16 بايت،
فيُكشف SECRET بايتًا بايتًا (byte-at-a-time ECB decryption):
  - نحاذي بحيث يقع بايت مجهول واحد في نهاية كتلة معلومة.
  - نجرّب 256 قيمة ونطابق الكتلة المشفّرة.
حلّ حيّ عبر POST /encrypt.
"""
import sys, json, urllib.request
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass

URL = "http://18.185.109.103:8107/encrypt"
BS = 16

def oracle(data: bytes) -> bytes:
    req = urllib.request.Request(
        URL, data=json.dumps({"data": data.hex()}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return bytes.fromhex(json.loads(r.read())["ciphertext"])

def secret_length():
    base = len(oracle(b""))
    for pad in range(1, BS + 1):
        if len(oracle(b"A" * pad)) > base:
            return base - pad
    raise RuntimeError("length detection failed")

def main():
    slen = secret_length()
    print("[*] SECRET length = %d bytes" % slen)
    known = b""
    for _ in range(slen):
        pad = b"A" * (BS - 1 - (len(known) % BS))
        blk = (len(pad) + len(known)) // BS
        target = oracle(pad)[blk*BS:(blk+1)*BS]
        for c in range(256):
            if oracle(pad + known + bytes([c]))[blk*BS:(blk+1)*BS] == target:
                known += bytes([c]); break
        else:
            break
        print("\r[*] %s" % known.decode("latin1"), end="", flush=True)
    print("\n[+] FLAG: %s" % known.decode("latin1", "replace"))

if __name__ == "__main__":
    main()
