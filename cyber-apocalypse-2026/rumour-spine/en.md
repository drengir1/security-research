---
title: "Rumour Spine — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Coding"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{0n3_c00rd1n4t3d_m0m3nt}"
tags: [coding, graph, max-flow, min-cut, mengers-theorem, dinic, vertex-connectivity]
lang: en
---


# Rumour Spine

> *Suncourt doesn't march first — it primes first. Miren Vale has traced the Quiet March's invitation chain: a coordinator who never touches ash, only schedules, feeding a priming signal through a network of quiet hands — candle-buyers, shrine-attendants, penitent-scribes — until a target district falls still the night before the March arrives. Every hand who passes the signal on is a link Miren can expose.*

**TL;DR** — Another **Coding** auto-grader challenge. Behind the lore: given a directed graph, a source `S` (the coordinator) and a sink `T` (the target district) that **cannot** be removed, find the **minimum number of intermediate nodes to delete so that no path from `S` to `T` survives.** That is the **minimum `S`–`T` vertex cut**, which by **Menger's theorem** equals the maximum number of internally vertex-disjoint `S`→`T` paths — computed with a max-flow after **splitting every node into an in/out pair**.

---

## 1. First contact

Identical surface to the other Coding challenges: raw TCP is silent, `GET /` returns the Monaco web IDE (`<title>Coding</title>`, `/static/js/prompts.js`), and you submit a stdin→stdout Python program via `POST /run` — pass every hidden test and the JSON flips `challengeCompleted: true` with the flag. (See the *Toll Schedule* write-up for the reusable recon + submit harness.)

## 2. The problem, de-lored

```
First line:  N E S T   (N nodes 0..N-1, E directed edges, source S, target T)
Next E lines: u v       a directed link  u -> v

Print: the minimum number of nodes (other than S and T) that must be removed
       to disconnect every path from S to T.
```

Worked example: 7 nodes, edges forming four `0→…→6` paths through `{1,3}`, `{1,4}`, `{2,3}`, `{2,4}`. No single node lies on all four paths, but removing `1` and `2` kills them all → answer **2**.

## 3. The insight — vertex cut = vertex-disjoint paths

This is a **node-deletion** connectivity problem, not an edge problem. The relevant classical result:

> **Menger's theorem (vertex form):** the minimum number of internal vertices whose removal separates `S` from `T` equals the maximum number of pairwise **internally vertex-disjoint** `S`→`T` paths.

Max-flow computes the right-hand side directly — *if* we make "using a node" cost one unit of capacity. The standard trick is **node splitting**.

## 4. Node splitting → max-flow

Split every node `v` into two: `v_in` and `v_out`, joined by an internal edge whose capacity is the "cost of passing through `v`":

- `cap(v_in → v_out) = 1` for every removable node,
- `cap(v_in → v_out) = ∞` for `S` and `T` (they can't be cut),
- every original edge `u → v` becomes `u_out → v_in` with capacity `∞` (edges are free; only nodes are cut).

Run max-flow from **`S_out`** to **`T_in`**. Because each internal edge carries at most 1 unit, a unit of flow = one vertex-disjoint path, and the min cut can only slice the capacity-1 internal edges → **max-flow = minimum internal vertex cut**. Dinic's algorithm is overkill-fast here (flow value is bounded by `N`).

```python
import sys
from collections import deque

def main():
    d = sys.stdin.buffer.read().split()
    N, E, S, T = (int(d[i]) for i in range(4)); idx = 4
    INF = 10**9
    V = 2 * N
    g = [[] for _ in range(V)]
    def add(u, v, c):
        g[u].append([v, c, len(g[v])])
        g[v].append([u, 0, len(g[u]) - 1])
    for i in range(N):                       # v_in = 2i, v_out = 2i+1
        add(2*i, 2*i+1, INF if i in (S, T) else 1)
    for _ in range(E):
        u = int(d[idx]); v = int(d[idx+1]); idx += 2
        add(2*u+1, 2*v, INF)                 # u_out -> v_in
    src, snk = 2*S+1, 2*T

    def bfs():
        lv = [-1]*V; lv[src] = 0; q = deque([src])
        while q:
            u = q.popleft()
            for e in g[u]:
                if e[1] > 0 and lv[e[0]] < 0:
                    lv[e[0]] = lv[u]+1; q.append(e[0])
        return lv
    def dfs(u, f, lv, it):
        if u == snk: return f
        while it[u] < len(g[u]):
            e = g[u][it[u]]
            if e[1] > 0 and lv[e[0]] == lv[u]+1:
                r = dfs(e[0], min(f, e[1]), lv, it)
                if r: e[1] -= r; g[e[0]][e[2]][1] += r; return r
            it[u] += 1
        return 0

    flow = 0
    sys.setrecursionlimit(1_000_000)
    while True:
        lv = bfs()
        if lv[snk] < 0: break
        it = [0]*V
        while (f := dfs(src, INF, lv, it)): flow += f
    print(flow)

main()
```

On the example this returns **2** (two disjoint paths `0→1→3→6` and `0→2→4→6`; no third exists). Submit to `/run` → all hidden tests pass.

```
FLAG: HTB{0n3_c00rd1n4t3d_m0m3nt}
```

## 5. Why it matters

The whole challenge is a *recognition* problem: "fewest actors to remove to break every path between two fixed actors" is textbook **vertex connectivity**, and the split-node max-flow reduction is the one move that turns it from "sounds NP-ish" into a 30-line Dinic. The same model is exactly how a defender reasons about **choke points**: the minimum set of hosts/identities to isolate to cut an attacker's every route from foothold to crown-jewel — Menger's theorem is the math under "attack-path minimisation" in graph-based security tooling (BloodHound-style analysis, network segmentation).

**Defensive takeaway:** when someone asks "what's the smallest thing I must break/protect to sever *all* routes between A and B," reach for a **min-cut**, and remember to split nodes when the thing being removed is a *node*, not an edge.

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
