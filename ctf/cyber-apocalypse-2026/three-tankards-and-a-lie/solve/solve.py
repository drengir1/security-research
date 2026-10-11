#!/usr/bin/env python3
"""
Cyber Apocalypse 2026 — "Three Tankards and a Lie" (Coding, very easy)

The remote service is a Flask "coding judge": it serves an HTML page with a
Monaco editor and accepts POST /run  {"code": <src>, "language": "python"}.
It runs the submitted program against hidden test cases and, on success,
returns {"challengeCompleted": true, "flag": "HTB{...}"}.

The judged problem is a swap-simulation (a shell game):

    First line:  N M Q
        N = number of tankards (1..N), tankard i starts holding item i
        M = number of swaps, applied in order
        Q = number of queries
    Next M lines: "a b"  -> exchange the contents of positions a and b
    Next Q lines: "p"    -> report the FINAL position of the item that
                           started at position p, after all M swaps.

Follow each queried item through the swap list: if it currently sits on one
side of a swap, it moves to the other side; otherwise it stays. This is the
straightforward O(Q*M) simulation and is well within limits for this tier.

Usage:
    # solve locally against stdin
    echo "5 4 2 / ..." | python solve.py        # (see example below)

    # submit to the live judge
    python solve.py --submit http://HOST:PORT
"""
import sys


def solve(data: str) -> str:
    tok = data.split()
    i = 0
    n = int(tok[i]); m = int(tok[i + 1]); q = int(tok[i + 2]); i += 3
    swaps = []
    for _ in range(m):
        a = int(tok[i]); b = int(tok[i + 1]); i += 2
        swaps.append((a, b))
    out = []
    for _ in range(q):
        p = int(tok[i]); i += 1
        cur = p
        for a, b in swaps:
            if cur == a:
                cur = b
            elif cur == b:
                cur = a
        out.append(str(cur))
    return "\n".join(out)


# This is exactly the program that was submitted to the judge (stdin -> stdout).
SUBMISSION = r'''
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
        # Local run: read a test case from stdin and print the answer.
        print(solve(sys.stdin.read()))

# Example (from the challenge statement):
#   Input:  5 4 2 / 1 3 / 2 4 / 3 5 / 4 1 / 3 / 5     (slashes = newlines)
#   Output: 4 / 3
# Flag (do NOT publish before CA2026 ends): HTB{n3v3r_pl4ys_4lw4ys_w4tch3s}
