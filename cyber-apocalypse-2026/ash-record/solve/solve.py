#!/usr/bin/env python3
"""
Cyber Apocalypse 2026 — "Ash Record" (Coding, medium)

Same remote "coding judge" as the other coding challenges: POST /run with
{"code": <src>, "language": "python"} and, on passing the hidden tests, it
returns {"challengeCompleted": true, "flag": "HTB{...}"}.

Judged problem — longest confirmable prefix of an extraction sequence:

    First line:  N P min_gap
        N       = number of recovered residues
        P       = length of the suspected extraction sequence
        min_gap = minimum time difference required between two
                  CONSECUTIVELY matched residues
    Second line: P material-type strings (the sequence, in order)
    Next N lines: "timestamp material"   (residues, NOT sorted by time)

    Print one integer: the maximum number of steps from the BEGINNING of the
    sequence that can be confirmed by an in-order subsequence of residues whose
    consecutive matches differ in time by at least min_gap.

Insight: this is subsequence matching against a fixed target with a gap
constraint. Sort residues by timestamp, then greedily take the EARLIEST residue
that (a) matches the next needed material and (b) is >= last_ts + min_gap.
Earliest-take minimises last_ts, which weakly dominates every alternative, so
greedy is optimal for maximising the matched prefix length.

Usage:
    python solve.py                 # local: reads a test case from stdin
    python solve.py --submit URL    # submit to the live judge
"""
import sys


def solve(data: str) -> str:
    tok = data.split()
    i = 0
    n = int(tok[i]); p = int(tok[i + 1]); g = int(tok[i + 2]); i += 3
    seq = tok[i:i + p]; i += p
    res = []
    for _ in range(n):
        t = int(tok[i]); mat = tok[i + 1]; i += 2
        res.append((t, mat))
    res.sort(key=lambda x: x[0])
    step = 0
    last = None
    for t, mat in res:
        if step < p and mat == seq[step] and (step == 0 or t - last >= g):
            last = t
            step += 1
            if step == p:
                break
    return str(step)


# Exactly the program submitted to the judge (stdin -> stdout).
SUBMISSION = r'''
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
'''


def submit(base_url: str):
    import json, urllib.request
    body = json.dumps({"code": SUBMISSION, "language": "python"}).encode()
    req = urllib.request.Request(base_url.rstrip("/") + "/run", data=body,
                                 headers={"Content-Type": "application/json"})
    print(urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace"))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--submit":
        submit(sys.argv[2])
    else:
        print(solve(sys.stdin.read()))

# Example (from the challenge statement):
#   5 4 3 / ash rope oil ash / 1 ash / 4 rope / 7 oil / 10 ash / 11 rope
#   -> 4
# Flag (do NOT publish before CA2026 ends): HTB{th3_h4ml3t_w4s_k3pt_n0t_burn3d}
