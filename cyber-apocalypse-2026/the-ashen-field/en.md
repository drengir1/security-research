---
title: "The Ashen Field — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Crypto"
difficulty: "Very Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{e1th3r_gr0bn3r_0r_v4r13ty___1t_st1ll_w0rks!th4nks_f4l4y_f0r_y0ur_4tt4ck_0n_HFE}"
tags: [crypto, gf2, algebra, aes]
lang: en
---

# The Ashen Field

> *Deep beneath the Ash-Vault rests a public rite built from equations: truth preserved without being revealed, guarded only by the calculations its keepers left behind.*

**TL;DR** — The challenge hands us Sage source and an `output.txt` containing a public polynomial map, an encrypted key vector, and an AES-ECB encrypted flag. At first glance it looks like a multivariate polynomial system over GF(2). The winning observation is that in GF(2), the quotient relation `x^2 = x` collapses every `x_i^2` and `x_i^4` term into the same linear variable. After parsing the public key as a GF(2) linear system, I solved for the 137-bit key, hashed its decimal string with SHA-256, and decrypted the flag.

---

## 1. Recon / first contact

The provided files were:

- `source.sage`
- `output.txt`

The Sage source generates a 137-bit random `KEY`, evaluates a public polynomial map `PK`, then derives:

```python
AES_KEY = hashlib.sha256(str(KEY).encode()).digest()
cipher = AES.new(AES_KEY, AES.MODE_ECB)
enc_flag = cipher.encrypt(pad(FLAG, 16))
```

The output contains three lines: the public polynomial vector, the encrypted key vector, and the encrypted flag hex.

## 2. The problem, de-lored

The trap is visual complexity. The public key is printed as many terms such as:

```text
x1^4 + x2^4 + x4^4 + ... + x1^2 + x2^2 + ...
```

But everything lives over GF(2), with the quotient ideal:

```python
J = ideal([x^q-x for x in R.gens()])
```

Since `q = 2`, every variable satisfies `x_i^2 = x_i`. Therefore:

```text
x_i^2 = x_i
x_i^4 = x_i
```

So each output polynomial is just a linear equation over GF(2), plus an optional constant `1`.

## 3. Approach & solution

The solver parses every polynomial into:

- a bit-row of coefficients,
- a constant bit,
- a right-hand side from the encrypted key vector.

Then it solves:

```text
M * key_bits = encrypted_key + constants   over GF(2)
```

The final solver also handles the case where the matrix is rank-deficient by enumerating the small number of free variables and testing AES padding / flag format.

Key recovery core:

```javascript
const rhs = encryptedKey.map((bit, i) => bit ^ consts[i]);
const { candidates, rank, freeCols } = candidateSolutionsGf2(rows, rhs);

for (const bits of candidates) {
  let key = 0n;
  for (let i = 0; i < N; i++) key |= BigInt(bits[i]) << BigInt(i);

  const aesKey = crypto.createHash("sha256").update(key.toString()).digest();
  const decipher = crypto.createDecipheriv("aes-256-ecb", aesKey, null);
  const flag = Buffer.concat([
    decipher.update(Buffer.from(encFlagHex, "hex")),
    decipher.final(),
  ]).toString("utf8");

  if (/^HTB\{.*\}$/.test(flag)) console.log(flag);
}
```

## 4. Getting the flag

Running the solver against the provided `output.txt` printed:

```text
FLAG: HTB{e1th3r_gr0bn3r_0r_v4r13ty___1t_st1ll_w0rks!th4nks_f4l4y_f0r_y0ur_4tt4ck_0n_HFE}
```

## Why it matters / defensive takeaways

Algebraic crypto can fail when the intended hard structure collapses under the field relations. If a public map is built in a quotient ring, always reduce the actual printed equations under that quotient and test whether the system becomes linear or low-degree. Defenders should verify the effective algebraic degree of the public construction, not just the degree suggested by unreduced expressions.

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*
