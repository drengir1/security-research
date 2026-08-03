---
title: "Vow Engine — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Coding"
difficulty: "Insane"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{th3_b3ll_r1ngs_wr0ng_0n_purp0s3}"
tags: [coding, graph, xor, linear-algebra, gf2, cycle-space, linear-basis]
lang: en
---


# Vow Engine

> *The true weight of an oath passed hand to hand isn't the words spoken — it's the XOR of every cadence key along the path from speaker to witness. Garran rebuilt the witness-chain with redundant links on purpose: no single failure point, no single throat to cut. That means a pair of witnesses can be connected by more than one oath-path, and different paths can combine to different cadence values.*

**TL;DR** — Rated *Insane* but it's a clean piece of **linear algebra over GF(2)**. In an undirected weighted graph, define `xor[v]` = XOR of edge weights along any spanning-tree path from a root to `v`. The set of XOR values achievable on **any** path between `u` and `v` is `xor[u] ⊕ xor[v]` **plus the linear span of the graph's cycles** (the *cycle space*). So a query "can value `T` occur on some `u`→`v` path?" is **YES** iff `u,v` are in the same component **and** `xor[u] ⊕ xor[v] ⊕ T` reduces to 0 under that component's **XOR linear basis**.

---

## 1. First contact

Same Coding auto-grader surface (Monaco IDE, `POST /run`, Python stdin→stdout — see *Toll Schedule*).

## 2. The problem, de-lored

```
First line:  N M Q     (N witnesses 0..N-1, M undirected edges, Q queries)
Next M lines: u v w     undirected edge u—v carrying cadence key w
Next Q lines: u v T     "is cadence T achievable on some path between u and v?"

Print: Q lines, YES or NO.
```

Worked example (5 nodes, one cycle `0-1-2`): `0↔3, T=2` → **YES** (path `0→1→2→3` = `3⊕5⊕4 = 2`); `0↔3, T=5` → **NO**; `0↔1, T=15` → **YES** (`0→2→1 = 10⊕5 = 15`); `0↔4, T=4` → **NO**.

## 3. The insight — path XOR lives in a coset of the cycle space

Two facts about XOR on graphs:

1. **Tree distance.** Root each component; let `xor[v]` be the XOR of weights on the tree path root→`v`. For a *tree* path `u`→`v`, the XOR is simply `xor[u] ⊕ xor[v]` (the shared prefix to the root cancels).

2. **Cycles add freedom.** Every non-tree (back) edge `(u,v,w)` closes a cycle whose total XOR is `cyc = xor[u] ⊕ w ⊕ xor[v]`. Walking around any cycle before continuing toggles the running XOR by that cycle's value — and cycle values compose by XOR. So the set of achievable values on a `u`→`v` path is:

```
{ xor[u] ⊕ xor[v] ⊕ c :  c ∈ span_GF(2)(all cycle values of the component) }
```

That span is exactly the graph's **cycle space**, and we represent it compactly with a **linear basis** (Gaussian elimination over GF(2)).

A target `T` is reachable iff `T` lies in that coset, i.e. iff `xor[u] ⊕ xor[v] ⊕ T` is representable by the basis — i.e. **reduces to 0**.

## 4. The algorithm

Per connected component (iterative DFS/BFS to avoid recursion limits):

- assign `comp[v]`, compute `xor[v]` from a spanning tree;
- for every edge that revisits a seen node, insert `xor[u] ⊕ w ⊕ xor[v]` into **that component's** basis (a per-bit dictionary; inserting 0 is a no-op, so tree edges and their reverses are harmless).

Per query `(u,v,T)`: if `comp[u] ≠ comp[v]` → `NO` (no path). Else reduce `x = xor[u] ⊕ xor[v] ⊕ T` by the basis; `YES` iff it reduces to 0.

> **Gotcha that bites people:** the basis must be **per component**. A global basis would let a cycle from *another* component "help" a query it can't actually reach, producing false `YES`. Weights can be large, so use arbitrary-precision ints (`bit_length`), not fixed 32/64-bit words.

```python
import sys

def main():
    d = sys.stdin.buffer.read().split()
    N, M, Q = int(d[0]), int(d[1]), int(d[2]); idx = 3
    adj = [[] for _ in range(N)]
    for _ in range(M):
        u, v, w = int(d[idx]), int(d[idx+1]), int(d[idx+2]); idx += 3
        adj[u].append((v, w)); adj[v].append((u, w))

    comp = [-1]*N; xr = [0]*N; bases = []           # bases[cid] = {highbit: vector}
    for s in range(N):
        if comp[s] != -1: continue
        cid = len(bases); basis = {}
        comp[s] = cid; xr[s] = 0; stack = [s]
        while stack:
            u = stack.pop()
            for v, w in adj[u]:
                if comp[v] == -1:
                    comp[v] = cid; xr[v] = xr[u] ^ w; stack.append(v)
                else:
                    x = xr[u] ^ w ^ xr[v]           # cycle value
                    while x:                          # insert into linear basis
                        h = x.bit_length() - 1
                        if h not in basis: basis[h] = x; break
                        x ^= basis[h]
        bases.append(basis)

    out = []
    for _ in range(Q):
        u, v, T = int(d[idx]), int(d[idx+1]), int(d[idx+2]); idx += 3
        if comp[u] != comp[v]:
            out.append("NO"); continue
        x = xr[u] ^ xr[v] ^ T; basis = bases[comp[u]]
        while x:                                      # reduce
            h = x.bit_length() - 1
            if h not in basis: break
            x ^= basis[h]
        out.append("YES" if x == 0 else "NO")
    sys.stdout.write("\n".join(out) + "\n")

main()
```

All four example queries match (`YES, NO, YES, NO`). Submit to `/run` → all hidden tests pass.

```
FLAG: HTB{th3_b3ll_r1ngs_wr0ng_0n_purp0s3}
```

## 5. Why it matters

The "Insane" label is a bluff: the moment you recognise "XOR along redundant paths," the whole thing is the **cycle space of a graph** and a GF(2) **linear basis** — the same toolkit behind maximum-XOR-path/subarray problems and linear cryptanalysis. The reusable move: *path invariants that compose by XOR live in a coset of the cycle space; store the cycle space as a linear basis and answer membership by reduction.*

**Defensive takeaway (for the flag's pun — "the bell rings wrong on purpose"):** redundant links were added deliberately to create *multiple* valid cadences, which is exactly what lets a forger hit a chosen value. When a "signature/cadence" is just a linear (XOR) function of a path, extra structure is a vulnerability, not resilience — authenticity needs a *non-linear, keyed* function, not a path XOR anyone can re-route.

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
