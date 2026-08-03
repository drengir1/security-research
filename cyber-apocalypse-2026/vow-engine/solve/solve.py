#!/usr/bin/env python3
# Vow Engine — HTB Cyber Apocalypse 2026 (The Salt Crown)
# XOR-path reachability via the graph cycle space + a GF(2) linear basis.
#
# stdin:  "N M Q", then M lines "u v w" (undirected, weight w),
#         then Q lines "u v T".
# stdout: Q lines YES/NO — whether XOR value T is achievable on some u..v path.
#
# Idea: xor[v] = XOR along a spanning-tree path root->v. Achievable set on a
# u..v path = xor[u]^xor[v] + span(cycle values). Per component, keep a linear
# basis of cycle values; answer YES iff reduce(xor[u]^xor[v]^T)==0 and same comp.
import sys


def main():
    d = sys.stdin.buffer.read().split()
    N, M, Q = int(d[0]), int(d[1]), int(d[2])
    idx = 3
    adj = [[] for _ in range(N)]
    for _ in range(M):
        u, v, w = int(d[idx]), int(d[idx + 1]), int(d[idx + 2]); idx += 3
        adj[u].append((v, w)); adj[v].append((u, w))

    comp = [-1] * N
    xr = [0] * N
    bases = []  # bases[cid] = {highest_bit: vector}
    for s in range(N):
        if comp[s] != -1:
            continue
        cid = len(bases)
        basis = {}
        comp[s] = cid
        xr[s] = 0
        stack = [s]
        while stack:
            u = stack.pop()
            xu = xr[u]
            for v, w in adj[u]:
                if comp[v] == -1:
                    comp[v] = cid
                    xr[v] = xu ^ w
                    stack.append(v)
                else:
                    x = xu ^ w ^ xr[v]      # cycle value
                    while x:                # insert into linear basis
                        h = x.bit_length() - 1
                        b = basis.get(h)
                        if b is None:
                            basis[h] = x
                            break
                        x ^= b
        bases.append(basis)

    out = []
    for _ in range(Q):
        u, v, T = int(d[idx]), int(d[idx + 1]), int(d[idx + 2]); idx += 3
        if comp[u] != comp[v]:
            out.append("NO")
            continue
        x = xr[u] ^ xr[v] ^ T
        basis = bases[comp[u]]
        while x:                            # reduce by basis
            h = x.bit_length() - 1
            b = basis.get(h)
            if b is None:
                break
            x ^= b
        out.append("YES" if x == 0 else "NO")
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()

# Local check (expected YES NO YES NO):
#   printf '5 5 4\n0 1 3\n1 2 5\n2 3 4\n3 4 7\n0 2 10\n0 3 2\n0 3 5\n0 1 15\n0 4 4\n' | python3 solve.py
