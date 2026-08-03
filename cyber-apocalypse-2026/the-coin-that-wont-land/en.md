---
title: "The Coin That Won't Land — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Crypto / Quantum"
difficulty: "Medium"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{epr_0ath_0p3ns_b0th_w4ys_162281d560f248584153b87a32e502e0}"
tags: [crypto, quantum, bit-commitment, epr, bell-pair, entanglement, mayers-lo-chau, coin-flipping]
lang: en
---


# The Coin That Won't Land

> *The Registry built the Oathbinding to settle disputes for good. You swear a vow before the court, the Warden seals it in a box nobody can open, and later they call you back and ask what you swore. Lie about it and the box catches you. … Get through every round without a slip and the confession you drag out is your flag.*

**TL;DR** — A **quantum bit-commitment** ("coin flip you can't fake") served over HTTP. Each round you submit a 2-qubit circuit; you keep qubit `a`, the Warden seals `b`; then a challenge bit `c` says the Warden will measure `b` in the **Z** basis (`c=0`) or **X** basis (`c=1`), and every value you "open" must match. Honest commitment can be certain in only **one** basis, so blind guessing passes with probability `2⁻⁸` per round. The break is the textbook **EPR cheating strategy** (why unconditionally secure quantum bit commitment is impossible — Mayers–Lo–Chau): commit a **Bell pair** (`H a; CX a b`) so `a` and `b` are perfectly correlated in *both* bases; after learning `c`, **peek** your `a` in basis `c` and open with those exact outcomes. Deterministic pass, all 32 rounds.

---

## 1. The protocol (`/api/oath`)

- `POST /api/new` → `{token}` (ritual = 8 strands, 32 rounds).
- `POST /api/commit {token, slots:[circuit ×8]}` — each strand is a 2-qubit circuit over `a,b` applied to `|00⟩` (gates `I X Y Z H S SDG` on `a`/`b`, `CX`). **You keep `a`; the Warden seals `b`.** Returns the round's **challenge bit `c`**.
- `POST /api/peek {token, basis}` — measure **your** kept `a`-qubits in `Z` or `X`; returns the outcomes.
- `POST /api/open {token, values}` — the Warden measures each `b` in basis `c` (`c=0 → Z`, `c=1 → X`); the round holds only if **every** value matches.

Rule: **every round must hold** (all 8 strands), for **32 rounds**, or the court walks.

## 2. Why honest play can't win

A single committed qubit `b` can be a definite eigenstate of `Z` **or** `X`, never both (they don't commute). So if you commit a real product state, you can predict the Warden's measurement only in the basis you prepared — and `c` is revealed *after* you commit. With 8 strands per round, guessing right is `2⁻⁸`; across 32 rounds, `2⁻²⁵⁶`. That's the point: no classical/honest strategy passes. You must **cheat with entanglement.**

## 3. The EPR cheat

Commit each strand as a **Bell state** `Φ⁺ = (|00⟩+|11⟩)/√2` with the two-gate circuit:

```
[["H","a"], ["CX","a","b"]]      # applied to |00> -> (|00>+|11>)/√2
```

The magic of `Φ⁺`: `a` and `b` are **maximally correlated in every basis**. In `Z`, both collapse to the same bit; and since `Φ⁺ = (|++⟩+|--⟩)/√2`, in `X` they're equal too. So:

1. `commit` the 8 Bell pairs → server returns `c`.
2. `peek` your `a`-qubits in basis `Z` if `c=0`, else `X` — you get 8 outcomes.
3. Because `a` and `b` are perfectly correlated in that basis, **the Warden's `b` measurement will equal your `a` outcome**. `open` with exactly those values.

Every round holds, deterministically. (You never actually committed to anything — you held one half of an EPR pair and *steered* it after seeing the challenge. That's the whole no-go theorem in miniature.)

```python
bell = [["H","a"], ["CX","a","b"]]
new = post("/api/new"); tok = new["token"]
for _ in range(new["rounds"]):
    c = post("/api/commit", {"token": tok, "slots": [bell]*new["strands"]})["challenge"]
    outs = post("/api/peek", {"token": tok, "basis": "Z" if c == 0 else "X"})["a_outcomes"]
    res = post("/api/open", {"token": tok, "values": outs})
    if "flag" in res: print(res["flag"])
```

All 32 rounds hold → the "confession" is the flag. (Full client: [`solve/solve.py`](solve/solve.py).)

```
FLAG: HTB{epr_0ath_0p3ns_b0th_w4ys_162281d560f248584153b87a32e502e0}
```

## 4. Why it matters

This is a hands-on demonstration of **Mayers–Lo–Chau**: *unconditionally secure quantum bit commitment is impossible.* Any "sealed box" protocol where the committer keeps a purifying system can be defeated by committing an entangled state and deciding the value *after* the challenge — the coin literally never lands until you look. The tell in any such challenge: *you get to choose the committed state's circuit **and** you're allowed to measure your own half after seeing the reveal.* That combination is always an EPR-steering win.

**Defensive takeaway.** Secure commitment needs a **computational** binding assumption (a hash/DLog-hard function) or a **relativistic**/trusted-setup constraint — not "physics seals the box." If your protocol lets a party retain entanglement with the committed register and act on it post-challenge, it isn't binding.

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
