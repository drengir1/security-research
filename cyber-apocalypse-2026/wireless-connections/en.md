---
title: "Wireless Connections — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Hardware"
difficulty: "Hard"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{solv3d_w1th_xt3ns4_dec00mp}"
tags: [hardware, reversing, esp32, xtensa, firmware]
lang: en
---
# Wireless Connections — HTB Cyber Apocalypse 2026: The Salt Crown

## TL;DR

We are given an 8 MB **ESP32-S3 flash image** (`firmware.bin`). There is no plaintext `HTB{` anywhere. Parsing the ESP-IDF layout shows a single **Arduino** application in `app0` that uses **ESP-NOW**. Reverse-engineering the Xtensa LX7 code (Capstone 6's Xtensa module + a hand-written `l32r`/`call` resolver, because linear sweep desyncs on literal pools) reveals a **keystream-XOR routine** using the classic **Numerical Recipes LCG** (`state = state*1664525 + 1013904223`, keybyte `= (state>>16)&0xff`). It decrypts a **32-byte ciphertext** with a seed derived from three runtime bytes multiplied by the **FNV prime** `0x01000193`. Because the seed lives in a 24-bit space, we brute-force it against the known plaintext `HTB{` — a single hit yields the flag.

---

## 1. Reconnaissance

```bash
$ ls -l firmware.bin        # 8388608 bytes = 8 MB (ESP32-S3 flash)
$ grep -a 'HTB{' firmware.bin      # nothing
```

No plaintext flag → the flag is **derived/encrypted**. We parse the ESP-IDF structures instead of grepping.

### Partition table (@ 0x8000)

```
name=nvs        addr=0x9000   size=0x5000
name=otadata    addr=0xe000   size=0x2000
name=app0       addr=0x10000  size=0x330000
name=app1       addr=0x340000 size=0x330000
name=spiffs     addr=0x670000 size=0x180000
name=coredump   addr=0x7f0000 size=0x10000
```

Fill analysis shows **only `app0` contains data** (nvs/spiffs/coredump/app1 are all `0xFF`), and `otadata` selects `app0` as the active slot. Everything lives in `app0`.

### It's an Arduino ESP-NOW sketch

Strings in `app0` include `arduino-lib-builder`, `esp32-hal-*.c`, IDF `v5.5.1`, and a slew of `ESP_ERR_ESPNOW_*` symbols. So: **Arduino core 3.3.2**, and the sketch uses **ESP-NOW** — matching the flavour ("relay key… pass whispers between rival agents").

## 2. Locating the sketch's own data

The ESP-IDF app image (starting at `0x10000`) has a segment table. Parsing it:

```
seg0 load=0x3c0a0020  DROM  (rodata / const)
seg1 load=0x3fc96c00  DRAM  (.data / initialised globals)
seg2 load=0x40374000  IRAM  (code)
seg3 load=0x42000020  IROM  (flash code, main body)
seg4 load=0x4037c060  IRAM  (code)
```

Mapping virtual↔file offsets lets us resolve pointers. At the very start of DROM (right after the Arduino build strings) sits the sketch's own constants:

```
0x3c0a00b0  3d 07 36 68 0c 92 8a 47 14 96 6e 12 06 37 b1 fe   <-- 32-byte high-entropy blob
0x3c0a00c0  93 8c 45 0f d4 23 2b b6 b5 d1 55 03 8b e0 ae 1c
...
0x3c0a012b  "bugged26"      <-- WiFi password
0x3c0a0134  "SpyHouse"      <-- WiFi SSID
            "blink_task"    <-- a FreeRTOS task (decoy)
```

So `WiFi.begin("SpyHouse","bugged26")`, plus a 32-byte blob. (This 32-byte blob turns out to be a **red herring** — it is merely hexlified into a scratch buffer.)

## 3. Reversing Xtensa without a decompiler

No radare2/rizin/Ghidra Xtensa module was available. **Capstone 6** ships an Xtensa decoder, but linear sweep **desyncs badly on interleaved literal pools** (producing bogus `ee.*` SIMD instructions). The reliable approach:

1. Install the decoder: `pip install --pre "capstone>=6.0.0a1"`.
2. **Hand-decode `l32r`** (PC-relative literal load) to find data cross-references. `l32r` loads a 32-bit literal placed *before* the instruction:

```python
def l32r_target(pc, imm16):
    off = (0xFFFC0000 | (imm16 << 2)) & 0xFFFFFFFF
    if off & 0x80000000: off -= 0x100000000
    return (((pc + 3) & 0xFFFFFFFC) + off) & 0xFFFFFFFF
```

3. Find who references the interesting addresses by locating the literal (the 4-byte LE value in a code segment) and then the `l32r` that loads its address. Do the same for `call0/4/8/12` targets to build a partial call graph.

This "xref by literal" technique sidesteps the need for a clean linear disassembly entirely.

## 4. The two crypto primitives

### (a) The BLOB hexlifier (decoy)

A function at `0x42009064` loops over the 32-byte blob and converts each byte to two hex characters into a DRAM scratch buffer (lazy-initialised). This just produces the hex of a value used as an identifier — **not** the flag path.

### (b) The real decryptor — LCG keystream XOR

A small function at `0x42002ca0`:

```asm
a5 = a5 * 0x0019660d      ; state *= 1664525
a13 = in[i]
a5 = a5 + 0x3c6ef35f      ; state += 1013904223
a9 = (a5 >> 16) & 0xffff  ; keystream byte
a9 = a9 ^ in[i]
out[i] = a9               ; store byte
```

The constants **`1664525` / `1013904223`** are the well-known **Numerical Recipes `ranqd1` LCG**. So:

```
state = seed
for each byte:  state = (state*1664525 + 1013904223) & 0xffffffff
                out[i] = in[i] ^ ((state >> 16) & 0xff)
```

## 5. Finding the ciphertext and the seed

The decryptor is called from the setup function at `0x42002d71`. Reading the call site (Xtensa windowed-ABI args land in `a10..a13`):

- **input** `a10 = 0x3c0b103b` — a **32-byte ciphertext** in DROM (not the earlier decoy blob!)
- **output** `a11 = stack buffer`
- **length** `a12 = 0x20` (32)
- **seed** `a13 = ((b0<<16) | (b1<<8) | b2) * 0x01000193` — three runtime bytes times the **FNV-1 32-bit prime**

The three bytes are read after `WiFi.status() == WL_CONNECTED`, so they are runtime-dependent. But their space is only **24 bits** — trivially brute-forceable.

## 6. Exploitation — brute the seed against known plaintext

We know the plaintext starts with `HTB{`. For every `X ∈ [0, 2^24)` we compute `seed = (X * 0x01000193) & 0xffffffff`, run the LCG-XOR over the 32-byte ciphertext, and test the first four bytes against `HTB{`.

See [`solve/crack.py`](solve/crack.py):

```python
d  = open("firmware.bin","rb").read()
f  = 0x10020 + (0x3c0b103b - 0x3c0a0020)   # vaddr -> file offset
ct = d[f:f+32]
MUL, ADD, MASK, FNV = 0x0019660d, 0x3c6ef35f, 0xFFFFFFFF, 0x01000193

def decrypt(ct, seed):
    st = seed & MASK; out = bytearray()
    for b in ct:
        st = (st*MUL + ADD) & MASK
        out.append(b ^ ((st >> 16) & 0xff))
    return bytes(out)

for X in range(1 << 24):
    seed = (X * FNV) & MASK
    st = (seed*MUL + ADD) & MASK
    if (ct[0] ^ ((st >> 16) & 0xff)) != 0x48:      # 'H'
        continue
    out = decrypt(ct, seed)
    if out.startswith(b"HTB{"):
        print(hex(X), out)
```

```
X=0x7cdfa1  seed=0x65940a73  ->  HTB{solv3d_w1th_xt3ns4_dec00mp}\x00
```

A single hit — the flag content literally confirms the intended path.

## 7. Flag

```
HTB{solv3d_w1th_xt3ns4_dec00mp}
```

## 8. Key techniques & lessons

- **Parse, don't grep.** When `HTB{` is absent, reconstruct the file format (ESP-IDF partition table → segment table → virtual/file mapping) and locate the *application's own* constants.
- **Capstone-Xtensa is usable but fragile.** Linear sweep desyncs on literal pools. Hand-decoding `l32r`/`call` targets to do **xref-by-literal** is far more reliable than trusting a linear disassembly.
- **Recognise crypto by its constants.** `1664525 / 1013904223` = NR LCG; `0x01000193` = FNV prime. Recognising magic numbers collapses hours of RE.
- **Bounded brute force is legitimate.** A 24-bit seed derived from runtime data is not "guessing" — it is an evidence-based key search with a known-plaintext oracle.
- **Beware decoys.** The 32-byte hexlified blob, the WiFi creds `SpyHouse/bugged26`, and the `blink_task` were all flavour; the flag came from a *different* 32-byte DROM blob.

## 9. Defensive takeaways

- **A weak PRNG is not encryption.** An LCG keystream with a 24-bit-derivable seed offers no confidentiality; the secret is recoverable from the firmware alone.
- **Firmware is not a secret store.** Anyone with the flash image (JTAG, SPI dump, OTA capture) has the ciphertext, the algorithm, and the constants. Use real, keyed cryptography with keys provisioned outside the image (secure element / eFuse-protected).

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
