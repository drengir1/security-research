---
title: "Toll Schedule — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Coding"
difficulty: "Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{th3_p4ss_pr3f3rs_0n3_b4nn3r}"
tags: [coding, algorithms, dynamic-programming, assignment-problem, greedy]
lang: en
---

# Toll Schedule

> *Stonepass doesn't close for weather anymore. It closes on words borrowed from weather — "raiders," "avalanches," "public order" — while the schedule underneath keeps quietly playing favourites: one banner's convoys glide through, another's stack up in the snow until daylight dies.*

**TL;DR** — A "Coding" challenge disguised as a story about a rigged mountain checkpoint. Underneath the lore it's a clean optimization problem: assign each convoy to a distinct clearance slot (that opens no earlier than the convoy arrives) so the **total waiting time is minimised**. The trick is realising that the total wait only depends on *which* clearance opening times you pick — so the problem collapses to "pick the cheapest feasible set of openings," solvable with a small `O(G·N)` dynamic program.

---

## 1. First contact

The challenge hands you an IP:port and the note "Play through the browser." Connecting with a raw TCP client returns nothing, but an HTTP request reveals the truth:

```bash
printf 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n' | ...
# HTTP/1.1 200 OK  Server: Werkzeug/3.1.3
# <title>Coding</title> ... monaco-editor ... /static/js/prompts.js
```

It's HTB's classic **Coding** category: a Monaco-based web IDE. You write a program that reads from `stdin`, submit it via `POST /run` with `{code, language}`, and the server runs it against hidden test cases. Pass them all and the JSON response flips `challengeCompleted: true` and hands you the flag.

The default language is Python and the starter template simply echoes its input — so all the work is in the algorithm.

## 2. The problem, de-lored

```
First line:  N G          (N convoys, G clearances, G >= N)
Second line: N integers    arrival time of each convoy
Third line:  G integers    opening time of each clearance

Rules:
- A convoy may only take a clearance that opens at or after its arrival.
- Each convoy → exactly one clearance; each clearance → at most one convoy.
- A valid assignment is guaranteed to exist.

Print: the minimum total waiting time, where
       wait(convoy) = (assigned clearance opening) - (convoy arrival)

Bounds: 1 <= N <= 1200, N <= G <= 1500,
        arrivals in [1,200], openings in [1,220].
```

Example: arrivals `2 4 6 9`, openings `3 5 8 11` → answer `6`.

## 3. The insight

Total wait over a chosen assignment is:

```
Σ (opening_i − arrival_i)  =  Σ (chosen openings)  −  Σ (all arrivals)
```

Every convoy is always assigned, so **`Σ arrivals` is a constant**. Minimising total wait is therefore *exactly* the same as **minimising the sum of the clearance opening times you choose** — the pairing itself is irrelevant to the cost, as long as a valid pairing exists.

So the question becomes: *pick `N` of the `G` openings with the smallest sum, such that a feasible matching exists.*

**Feasibility condition.** If you sort arrivals ascending `a[0] ≤ … ≤ a[N-1]` and sort your chosen openings ascending `o[0] ≤ … ≤ o[N-1]`, a valid one-to-one assignment exists **iff `o[i] ≥ a[i]` for every `i`** (pair the i-th smallest arrival with the i-th smallest chosen opening). This is the standard exchange/Hall argument for "each item can take any slot ≥ its own value."

## 4. The dynamic program

We want the minimum-sum increasing subsequence of the sorted openings that "covers" the sorted arrivals. Sort both ascending, then run a knapsack-style DP over the openings:

- `dp[k]` = minimum total opening-sum that has matched the `k` smallest arrivals.
- For each opening `o` (ascending), for `k` from high to low: if `dp[k-1]` is reachable and `o ≥ a[k-1]`, then `dp[k] = min(dp[k], dp[k-1] + o)`.

Iterating `k` downward ensures each opening is used at most once. The answer is `dp[N] − Σ arrivals`. Complexity `O(G·N) ≈ 1.8M` — trivial.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx += 1
    g = int(data[idx]); idx += 1
    arr   = [int(data[idx + i]) for i in range(n)]; idx += n
    opens = [int(data[idx + i]) for i in range(g)]; idx += g
    arr.sort()
    opens.sort()

    INF = float('inf')
    dp = [INF] * (n + 1)
    dp[0] = 0
    filled = 0
    for o in opens:
        top = min(filled + 1, n)
        for k in range(top, 0, -1):
            prev = dp[k - 1]
            if prev != INF and o >= arr[k - 1]:
                v = prev + o
                if v < dp[k]:
                    dp[k] = v
        if filled < n and dp[filled + 1] != INF:
            filled += 1
    print(dp[n] - sum(arr))

main()
```

Trace on the example: chosen openings `{3,5,8,11}` sum `27`, arrivals sum `21`, answer `27 − 21 = 6`. ✓

## 5. Getting the flag

Submit via the same `/run` endpoint the browser IDE uses:

```python
import socket, json
code = open("sol.py").read()
body = json.dumps({"code": code, "language": "python"}).encode()
s = socket.socket(); s.connect(("<host>", <port>))
s.sendall(b"POST /run HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\n"
          b"Content-Length: " + str(len(body)).encode() + b"\r\nConnection: close\r\n\r\n" + body)
# -> {"challengeCompleted": true, "flag": "HTB{...}", ...}
```

All hidden tests pass on the first submit.

```
FLAG: HTB{th3_p4ss_pr3f3rs_0n3_b4nn3r}
```

## 6. Why it matters

The whole difficulty is *seeing the collapse*: a matching/assignment problem that looks like it needs the Hungarian algorithm or min-cost-flow is really a one-line rewrite (`cost = Σopenings − const`) plus a textbook DP. When cost is additive over a bijection, always ask "does the pairing even matter, or only the multiset I select?" Here it doesn't matter — and that turns an `O(N³)` instinct into `O(N·G)`.

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
