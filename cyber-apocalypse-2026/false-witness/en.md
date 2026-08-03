---
title: "False Witness — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Crypto"
difficulty: "Very Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{___l34k1ng_b1ts_0n3_by_0n3___}"
tags: [crypto, oracle, aes, subgroup]
lang: en
---

# False Witness

> *Caldrin Vowmark knows that not every seal deserves belief. Some marks still carry the weight of a living vow; others only imitate one well enough to pass a glance.*

**TL;DR** — This was a compact crypto oracle challenge. The service encrypted the flag with a random AES-256 key, then let me choose the generator used to build a public key table. Choosing `G = P - 1` collapsed every real public-key value to either `1` or `P-1`, while fake random values almost never matched those two. Querying all 256 offsets recovered the AES key bit by bit and decrypted the flag.

---

## 1. First look

The provided `server.py` showed the whole mechanism: `KEY_BITS` came from a 256-bit random AES key, `H(msg)` was `pow(G, msg, P)`, and each oracle result was either a random 256-bit integer for key bit `0` or one of two public-key entries for key bit `1`. The service asked for `G` before key generation, so that parameter was attacker-controlled.

## 2. The problem, de-lored

The code intended the public-key outputs to be indistinguishable from random numbers. That only holds for a good generator. With `G = P - 1`, exponentiation is just parity: `(-1)^s mod P`, so every genuine public-key value is one of two tiny markers. That turns the oracle into a direct bit leak.

## 3. Approach & solution

I connected once, sent `P-1` as the generator, queried offsets `0..255`, and rebuilt the key in the same MSB-first order used by `f"{int.from_bytes(KEY):0256b}"`. Then I used AES-256-ECB to decrypt the banner ciphertext and validated the result with the `HTB{...}` format. The reusable solver is copied to `solve/solve_false_witness.js`.

```python
const G = P - 1n;
const bit = value === 1n || value === G ? "1" : "0";
```

## 4. Result

```
FLAG: HTB{___l34k1ng_b1ts_0n3_by_0n3___}
```

## Why it matters / defensive takeaways

Never let an attacker choose cryptographic group parameters without validation. If a protocol depends on generator hardness, enforce subgroup membership and reject low-order elements such as `1` and `-1`.

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

