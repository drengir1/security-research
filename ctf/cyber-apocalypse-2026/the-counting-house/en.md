---
title: "The Counting House — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Crypto / Quantum"
difficulty: "Hard"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{f0rg3d_r34d_4nd_s3ttl3d_t0_th3_s1lv3r_d52c35f57b74100c9553063ae4d22c47}"
tags: [crypto, quantum, subspace-states, aaronson-christiano, quantum-money, bb84, epr, gf2, linear-algebra]
lang: en
---


# The Counting House

> *Eastreach is where the rich houses go to buy the things that actually matter. The Gilded Knife runs the place and built it so you cannot cheat it. … You cannot afford a seat, so you will fake one. There is a sealed book you are not allowed to read; you will read it anyway. And there is a seal at the end nobody has ever beaten; you are going to beat it, and walk out with the deed.*

**TL;DR** — Three quantum "unforgeable" primitives chained into one auction — and all three are forgeable because their parameters are **public**. **(1) Forge a seat:** the entry "note" is an **Aaronson–Christiano subspace state** `|A_v⟩` with `A_v = ker(H_v)`, where `H_v` is derived from a *public* SHA-256 — so the subspace is known and you can prepare the state yourself (Hadamards + CNOTs). **(2) Read the sealed book:** each rival's 16-bit bid is a qubit in a per-session random **BB84** basis; measure each in Z and X and keep the deterministic one → recover every bid → clearing price = max. **(3) Beat the seal:** the final "seal-check" is the same **EPR/Bell-pair** cheat as *The Coin That Won't Land*, 24 rounds. Then **settle** with a forged note of the clearing price → the deed (flag).

---

## 1. The market (`/api/market`)

- **note:** `|A_v⟩`, `A_v = ker(H_v)`. `H_v` = 4 rows over 8 bits; row `i` = `sha256("eastreach-note-v{v}-{i}")` truncated to 8 bits, skipping rows that don't raise the rank. `entry_value = 4919`. Verify: submit a circuit on 8 qubits; the house checks **every Z-reading ∈ `A_v`** and **every X-reading ∈ `A_vᗮ`**.
- **book:** 6 rivals, 16-bit bids, "each bid is encoded qubit by qubit… you may measure any work-tape qubit." `POST /api/book {token,bidder,position,basis,shots}`.
- **settlement:** deed goes to a bidder who passes every **seal-check** round and pays the **clearing price** (highest sealed bid) exactly. `seal_rounds=24, seal_strands=8, tries=6`.
- **endpoints:** `/api/enter {token,circuit}`, `/api/book`, `/api/seal/{commit,peek,open}`, `/api/settle {token,circuit,value}`.

## 2. Forge the seat — subspace states with a public subspace

Aaronson–Christiano quantum money is unforgeable only because the subspace `A` is **secret**. Here `H_v` is computed from a public string, so `A_v` is fully known — and the uniform subspace state

```
|A⟩ = (1/√|A|) Σ_{x ∈ A} |x⟩
```

is a **stabilizer state** anyone can build. Recipe: compute `H_v` (last byte of each SHA-256, LSB→qubit, keep rank-raising rows), find a basis of `A = ker(H_v)` (dim `8−4 = 4`), put it in RREF to pick 4 pivot qubits, then:

- **Hadamard** each pivot qubit (superpose the 4 free coordinates), and
- **CX** from each pivot into the non-pivot qubits it parity-controls.

That produces exactly `Σ_{x∈A}|x⟩`, whose Z-readings land in `A` and whose Fourier transform (X-readings) lands in `Aᗮ` — passing both checks. `POST /api/enter` → `seated: true`. (Convention that matters: the byte is the **last** byte of the digest, bit `j` → qubit `j`; brute-force the four `{first,last}×{lsb,msb}` conventions against `/api/enter` if unsure.)

## 3. Read the sealed book — BB84 both ways

Each bid qubit is prepared in a **random basis** (Z: `|0⟩/|1⟩`, or X: `|+⟩/|-⟩`) per session. Measuring in the *wrong* basis gives ~50/50; in the *right* basis it's deterministic. So for each `(bidder, position)`: measure Z with ~17 shots and X with ~17 shots; whichever basis is **unanimous** gives the bit. Recover all 6×16 bits, read each bid **big-endian**, and the **clearing price = max bid** (e.g. `64676`).

## 4. Beat the seal — EPR again

`/api/seal/{commit,peek,open}` is byte-for-byte the commitment game from *The Coin That Won't Land*: commit Bell pairs (`H a; CX a b`), read the challenge basis `c`, `peek` your `a`-qubits in basis `c`, `open` with those outcomes. All **24** rounds hold deterministically (`sealed: true`).

## 5. Settle — forge the winning note too

Because the note scheme is public for **any** value, forge a note of the **clearing price** exactly the same way as the seat note, and `POST /api/settle {circuit: |A_price⟩, value: price}`:

```python
enter(note_circuit(4919))                 # forged seat
price = max(read_all_bids())              # read the sealed book (BB84 both bases)
run_seal_24_rounds_epr()                  # sealed: true
settle(note_circuit(price), price)        # forged note of the clearing price -> deed
```

```
FLAG: HTB{f0rg3d_r34d_4nd_s3ttl3d_t0_th3_s1lv3r_d52c35f57b74100c9553063ae4d22c47}
```

(Full client — `H_v`, subspace-state prep, BB84 reader, EPR seal, settle — in [`solve/solve.py`](solve/solve.py).)

## 6. Why it matters

Every "unforgeable" gadget here fails for the **same** reason: its secret was made **public**. Aaronson–Christiano money is secure *iff the subspace is hidden* — publish `H_v` and the state is trivially preparable. BB84 hides a bit *iff the basis is secret* — let the attacker measure both bases and it's readable. And quantum bit commitment is *never* unconditionally binding (Mayers–Lo–Chau). The meta-lesson: **quantum "unforgeability" is a statement about a secret, not about physics.** Expose the subspace, the basis, or allow post-challenge measurement, and the guarantee evaporates.

**Defensive takeaway.** When a scheme's security rests on a hidden parameter, audit *how that parameter is derived and who can see it.* A key/subspace/basis reconstructed from a public hash or shipped to the client is no secret at all — the whole system inherits the weakest of its three "seals."

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
