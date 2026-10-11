---
title: "Three Tankards and a Lie — HTB Cyber Apocalypse 2026 (The Salt Crown)"
author: "Shakir Mahmood"
category: "Coding"
difficulty: "Very Easy"
event: "HTB Cyber Apocalypse 2026 — The Salt Crown"
flag: "HTB{n3v3r_pl4ys_4lw4ys_w4tch3s}"
tags: [coding, simulation]
lang: en
---
# Three Tankards and a Lie — HTB Cyber Apocalypse 2026: The Salt Crown

## TL;DR

A "Coding" challenge wrapped in a tavern shell-game. Under the lore it is a **swap
simulation**: given `N` tankards, `M` positional swaps applied in order, and `Q` queries,
report for each starting position `p` where the item that began there ends up. Submit a
stdin→stdout program to the browser IDE's `/run` endpoint; it runs your code against hidden
tests and returns the flag on a pass.

---

## 1. Reconnaissance

The instance spawns as a raw `IP:PORT` with the note "Play through the browser." A raw TCP
read returns nothing and a newline probe hangs — so it is **not** an `nc`-style service. A bare
HTTP request reveals its true nature:

```bash
printf 'GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n' | ncat HOST PORT
# HTTP/1.1 200 OK
# Server: Werkzeug/3.1.3 Python/3.14.0
# <title>Coding</title> ... monaco-editor@0.47.0 ... /static/js/prompts.js
```

It is HTB's classic **Coding** category: a Flask app hosting a Monaco web IDE. The frontend
POSTs the editor contents to `/run` and reveals the flag on success:

```js
fetch("/run", { method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ code, language }) })
.then(r => r.json())
.then(data => { if (data.challengeCompleted) document.getElementById('flag').innerHTML = data.flag; });
```

So the whole task reduces to: **write a correct program, POST it to `/run`, read `data.flag`.**
No web exploitation. The starter templates in `/static/js/prompts.js` (`python`, `c`, `cpp`,
`rust`) confirm a **stdin → stdout** contract.

## 2. The problem, de-lored

```
Line 1:  N M Q          (tankards 1..N; tankard i starts holding item i)
Next M:  a b            exchange the contents of positions a and b (in order)
Next Q:  p              report the FINAL position of the item that started at p
Output:  Q lines        one final position per query
```

Example:

```
Input:            Output:
5 4 2             4
1 3               3
2 4
3 5
4 1
3
5
```

Item starting at 3: `(1,3)`→1, untouched by `(2,4)`/`(3,5)`, then `(4,1)`→4. Item starting at
5: only `(3,5)` touches it → 3, nothing after touches 3.

## 3. Solution

Track each queried item independently. Walk the swap list with a cursor `cur = p`; on each
swap `(a,b)`: if `cur == a` it becomes `b`, else if `cur == b` it becomes `a`, else unchanged.

```python
import sys
data = sys.stdin.read().split()
i = 0
n = int(data[i]); m = int(data[i+1]); q = int(data[i+2]); i += 3
swaps = []
for _ in range(m):
    a = int(data[i]); b = int(data[i+1]); i += 2
    swaps.append((a, b))
out = []
for _ in range(q):
    p = int(data[i]); i += 1
    cur = p
    for a, b in swaps:
        if cur == a: cur = b
        elif cur == b: cur = a
    out.append(str(cur))
print("\n".join(out))
```

`O(Q·M)` — trivially fast for this tier. (For large inputs, compose the swaps once into a
permutation array and answer each query in `O(1)`; unnecessary here.)

## 4. Getting the flag

Submit via the same `/run` endpoint the IDE uses:

```python
import json, urllib.request
body = json.dumps({"code": open("solve.py").read(), "language": "python"}).encode()
req = urllib.request.Request("http://HOST:PORT/run", data=body,
                             headers={"Content-Type": "application/json"})
print(urllib.request.urlopen(req, timeout=60).read().decode())
# -> {"challengeCompleted": true, "flag": "HTB{n3v3r_pl4ys_4lw4ys_w4tch3s}", "result": {}}
```

`solve/solve.py` wraps both the local solver and the `--submit URL` path.

```
FLAG: HTB{n3v3r_pl4ys_4lw4ys_w4tch3s}
```

## 5. Why it matters / defensive takeaways

- **Identify the service before attacking it.** A silent TCP port that answers HTTP is an online
  judge, not a pwn target — one `GET /` disambiguates instantly and saves a lot of guessing.
- The flavour text is a **plain-English spec**: "swap-and-shuffle … which tankard the message is
  under" maps 1:1 onto permutation tracking. Translate nouns→variables, verbs→operations.
- Reusability: every "Coding" challenge in this event shares the same Flask `/run` judge — keep a
  scripted submitter and reuse it.

---

*Part of a full HTB Cyber Apocalypse 2026 "The Salt Crown" write-up series.*

---

> **By Shakir Mahmood** — HTB & Instagram: [@sudoshaker](https://app.hackthebox.com/users/sudoshaker) · GitHub: [drengir1](https://github.com/drengir1) · LinkedIn: [Shakir Mahmoud](https://www.linkedin.com/in/shaker-mahmoud-0726ba305/)
