#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
The Repeating Whisper — Repeating-key XOR  (crypto, port 8105, 250pt)
Vigenère على مستوى البايتات: نخمّن طول المفتاح بمسافة هامينغ المعيارية،
ثم نكسر كل موضع مفتاح كشيفرة XOR ببايت واحد باستخدام تردّد الإنجليزية.
حلّ offline من cipher.b64.
"""
import sys, os, base64, re
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass

HERE = os.path.dirname(os.path.abspath(__file__))
COMMON = " etaoinshrdlu"

def eng_score(bs):
    s = 0.0
    for b in bs:
        c = chr(b).lower()
        if c in COMMON: s += 2.0
        elif 32 <= b < 127: s += 0.3
        else: s -= 5.0
    return s

def hamming(a, b):
    return sum(bin(x ^ y).count("1") for x, y in zip(a, b))

def main():
    ct = base64.b64decode(open(os.path.join(HERE, "cipher.b64"), "rb").read())

    # 1) خمّن طول المفتاح: أصغر مسافة هامينغ معيارية عبر أربع كتل
    ranked = []
    for ks in range(2, 41):
        blocks = [ct[i*ks:(i+1)*ks] for i in range(4)]
        dist = sum(hamming(blocks[i], blocks[j])
                   for i in range(4) for j in range(i+1, 4)) / 6 / ks
        ranked.append((dist, ks))
    ranked.sort()
    keysize = ranked[0][1]

    # 2) اكسر كل عمود كـXOR ببايت واحد
    key = bytearray()
    for i in range(keysize):
        col = ct[i::keysize]
        key.append(max(range(256), key=lambda k: eng_score(bytes(b ^ k for b in col))))

    pt = bytes(ct[i] ^ key[i % keysize] for i in range(len(ct))).decode("latin1")
    print("[*] keysize = %d, key = %r" % (keysize, bytes(key)))
    print(pt)
    m = re.search(r"MOI\{[^}]*\}", pt)
    print("[+] FLAG:", m.group(0) if m else "NOT FOUND")

if __name__ == "__main__":
    main()
