---
title: "Ancient Artifacts — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Crypto"
difficulty: "Hard"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{zl1b_func710n5_r34lly_5houldn7_b3_us3d_1n_cryp70!}"
tags: [crypto, checksums, adler32, crc32, linear-algebra]
lang: en
---

# Ancient Artifacts

> *Years of decrees, ledgers, and witness rolls have been packed into an aging archive beneath Crownspire. The records remain unreadable at first glance, yet every archive leaves traces of its own construction. Recover the hidden truth before it is buried forever.*

**TL;DR** — The service used `zlib.adler32` and `zlib.crc32` as if they were cryptographic constraints. The salt leak lets us recover the hidden Adler-32 target `h` without knowing the original random number. Then we generate many distinct decimal strings with the same Adler-32 and solve the two CRC-32 equations by linear algebra over paired choices. The final payload is a list of valid numbers that all pass the Adler check and collectively satisfy the CRC checks.

---

## 1. Recon / first contact

The archive contained a single `server.py`. The whole challenge is in the checksum logic:

```python
h = apply_rune(zlib.adler32, num)
salted = apply_rune(zlib.adler32, my_salt, num, your_salt)

assert apply_rune(zlib.adler32, your_num) == h
assert apply_rune(zlib.crc32, *nums) == h
assert functools.reduce(lambda a, b: a ^ b, [apply_rune(zlib.crc32, num) for num in nums]) == h
```

`apply_rune` hashes the decimal string form of its numbers. That matters because Adler-32 over decimal digits is just two modular sums: a byte sum and a weighted byte sum.

## 2. Recovering the hidden Adler target

I sent a 128-bit `your_salt`, then used the printed `my_salt` and `salted` value. Adler-32 is composable: if we know the final state and one side of the concatenation, we can subtract the known prefix/suffix contribution.

The unknown middle is `str(num)`. A 128-bit integer has at most 39 decimal digits, so I tried each possible length and kept the only candidate whose byte sum and weighted byte sum were feasible for decimal digits. That recovered `h = adler32(str(num))` exactly.

## 3. Making Adler-32 collisions on purpose

For a fixed decimal length, Adler-32 is determined by:

- the sum of the digits,
- the weighted sum of the digits by position.

The solver first constructs one decimal string matching those two sums. Then it random-walks through other strings using a local move that preserves both sums:

```js
if (d[i] <= 8 && d[i + 1] >= 2 && d[i + 2] <= 8) {
  d[i] += 1;
  d[i + 1] -= 2;
  d[i + 2] += 1;
}
```

Every generated number is distinct and still has `adler32(str(number)) == h`.

## 4. Solving the CRC-32 constraints

The service asks for two separate CRC conditions:

- `crc32(concat(nums)) == h`
- `xor(crc32(num) for num in nums) == h`

CRC-32 is linear over GF(2) once message lengths are fixed. I generated pairs of Adler-colliding strings. Choosing the left or right string in each pair creates a 64-bit delta: 32 bits for the concatenated CRC and 32 bits for the XOR of individual CRCs. Gaussian elimination over those deltas selects one side of each pair.

```js
const target = vector64((baseXor ^ h) >>> 0, (baseConcat ^ h) >>> 0);
const mask = solveLinear(vectors, target);
```

Local randomized self-tests verified the construction before touching the remote service.

## 5. Getting the flag

The final script performs the leak, constructs the collision set, submits every number, then stops the menu:

```bash
node solve_ancient_artifacts.js 154.57.164.62 30931
```

```
FLAG: HTB{zl1b_func710n5_r34lly_5houldn7_b3_us3d_1n_cryp70!}
```

## Why it matters / defensive takeaways

Checksums are not authentication. Adler-32 and CRC-32 are designed for accidental error detection, not adversarial tamper resistance, and their algebraic structure makes targeted collisions practical. A defender should use a keyed MAC such as HMAC-SHA-256 or an AEAD mode, and should never treat unauthenticated checksum equality as proof of integrity.

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*
