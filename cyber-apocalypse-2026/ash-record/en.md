---
title: "Ash Record — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Coding"
difficulty: "Medium"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{th3_h4ml3t_w4s_k3pt_n0t_burn3d}"
tags: [coding, algorithms, greedy]
lang: en
---
# Ash Record — HTB Cyber Apocalypse 2026: The Salt Crown

## TL;DR

Same browser **Coding judge** as the other Coding challenges (POST source to `/run`, get the
flag on passing hidden tests). The task is **subsequence matching with a time-gap constraint**:
find the longest prefix of an extraction sequence that can be matched, in order, by residues
sorted by timestamp, where consecutive matched residues are at least `min_gap` apart in time. A
single greedy pass solves it optimally.

---

## 1. Reconnaissance

Identical infrastructure to the other Coding challenges: a Flask page with a Monaco editor that
POSTs `{code, language}` to `/run` and reveals `data.flag` on success. Contract is **stdin →
stdout**; no web exploitation. The whole challenge is the algorithm.

## 2. The problem, de-lored

```
Line 1:  N P min_gap    N residues, sequence length P, minimum time gap
Line 2:  P strings      the extraction sequence (material types, in order)
Next N:  t material     one residue each (timestamp + type); NOT sorted by time
Output:  one integer    max #steps from the START of the sequence confirmable by an
                        in-order subsequence of residues with consecutive gaps >= min_gap
```

Example:

```
Input:                 Output:
5 4 3                  4
ash rope oil ash
1 ash
4 rope
7 oil
10 ash
11 rope
```

Sequence `ash, rope, oil, ash`, `min_gap = 3`: t=1 ash → t=4 rope (gap 3) → t=7 oil (gap 3) →
t=10 ash (gap 3). All four steps confirmed → `4`. (t=11 rope unused.)

## 3. Solution

Longest-prefix subsequence match against a fixed target, with consecutive picks ≥ `min_gap`
apart in time.

1. **Sort residues by timestamp** (they arrive unordered; "in order" is temporal).
2. **Single greedy pass:** keep `step` (pointer into the target) and `last` (timestamp of the
   previous match). For each residue in time order, if it matches the material needed at `step`
   **and** (`step == 0` or `t − last ≥ min_gap`), take it: advance `step`, set `last = t`. Stop
   at `step == P`.
3. Answer = `step`.

**Why greedy is optimal.** Taking the *earliest* valid residue at each step minimises `last`,
which only relaxes the `t − last ≥ min_gap` constraint for every later step — a standard
exchange argument. The earliest choice weakly dominates any later one; the gap constraint only
reinforces it.

```python
import sys
data = sys.stdin.read().split()
i = 0
n = int(data[i]); p = int(data[i+1]); g = int(data[i+2]); i += 3
seq = data[i:i+p]; i += p
res = []
for _ in range(n):
    t = int(data[i]); m = data[i+1]; i += 2
    res.append((t, m))
res.sort(key=lambda x: x[0])
step = 0; last = None
for t, m in res:
    if step < p and m == seq[step] and (step == 0 or t - last >= g):
        last = t; step += 1
        if step == p: break
print(step)
```

`O(N log N)` sort + `O(N)` pass. Edge cases: unsorted input (the sort fixes it), first match has
no gap constraint (`step == 0`), and equal timestamps are handled in time order.

## 4. Getting the flag

POST to `/run`:

```json
{"challengeCompleted": true, "flag": "HTB{th3_h4ml3t_w4s_k3pt_n0t_burn3d}", "result": {}}
```

```
FLAG: HTB{th3_h4ml3t_w4s_k3pt_n0t_burn3d}
```

## 5. Why it matters / defensive takeaways

- **Reduce the lore to invariants.** "No stage happens faster than that" is literally
  `t − last ≥ min_gap`; "matching it in order" is subsequence matching; "longest prefix she can
  confirm" is the objective.
- **Name the canonical problem.** Recognising gap-constrained subsequence matching hands you the
  greedy earliest-match algorithm *and* its optimality proof — no DP needed.
- Always sort when the statement says "in order" but the input "is not necessarily given in order."

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
