---
title: "Fractured Seal — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Crypto"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{r3c0v3r1ng_RSA_k3ys___l1k3___Me0w___me0o00o0o0w___Me0w}"
tags: [crypto, rsa, coppersmith, pem]
lang: en
---

# Fractured Seal

> *One of the Registry's oldest key-scrolls survived the fall of Crownspire, though time and fire spared only fragments of its writing. A seal does not have to be whole to remember the door it once opened.*

**TL;DR** — This was an RSA private-key recovery problem from a damaged PEM. The visible base64 prefix gave the DER structure and almost all of the modulus, while a later surviving fragment decoded into the tail of one integer and high bytes of `q`. After reconstructing the modulus candidates and the known prefix of `q`, a small-root recovery factored `n`. With `p` and `q`, rebuilding `d` and decrypting `flag.enc` gave the flag.

---

## 1. First look

The archive contained `encrypt.py`, `fractured_seal.pem`, and `flag.enc`. The encryption script generated two 1024-bit primes, exported a PKCS#1 RSA private key, and encrypted the raw flag as `pow(m, e, n)`. The PEM had large `*` redactions, but the line lengths and DER tags were still informative.

## 2. The problem, de-lored

The broken PEM did not need full reconstruction. PKCS#1 encodes integers in a fixed order, so the known base64 prefix identified the modulus field, and the surviving middle fragment began on a base64 block boundary. That fragment contained an ASN.1 `INTEGER` header followed by many high bytes of one 1024-bit prime, enough for a Coppersmith-style small root.

## 3. Approach & solution

I parsed the intact DER prefix, brute-forced the one missing base64 character needed to finish the modulus, decoded the surviving prime fragment, then solved for the missing low bits. My first hand-rolled LLL did not recover the root, so I installed `sympy` plus `python-flint` and used an exact integer-matrix LLL path. The reusable solver is copied to `solve/solve_fractured_seal.py`.

```python
q = small_roots_linear_factor(N, q_known, X, p_low=p_low)
d = invmod(E, (p - 1) * (q - 1))
```

## 4. Result

```
FLAG: HTB{r3c0v3r1ng_RSA_k3ys___l1k3___Me0w___me0o00o0o0w___Me0w}
```

## Why it matters / defensive takeaways

Partial disclosure of RSA private-key material is often catastrophic. Treat damaged PEM/DER files as sensitive if they reveal modulus structure and enough high bits of a prime, and never assume redaction by character replacement is safe.

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

