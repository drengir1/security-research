#!/usr/bin/env python3
# Rumour Spine — HTB Cyber Apocalypse 2026 (The Salt Crown)
# Minimum S-T internal vertex cut = max vertex-disjoint paths (Menger),
# via Dinic max-flow on the split-node graph.
#
# stdin:  "N E S T" then E lines "u v" (directed u->v)
# stdout: min number of nodes (!= S,T) to delete to disconnect S from T.
#
# Node splitting: v_in=2v, v_out=2v+1; cap(v_in->v_out)=1 (INF for S,T);
# each edge u->v becomes u_out->v_in with cap INF. Flow S_out -> T_in.
import sys
from collections import deque


def main():
    d = sys.stdin.buffer.read().split()
    N, E, S, T = (int(d[i]) for i in range(4))
    idx = 4
    INF = 10 ** 9
    V = 2 * N
    g = [[] for _ in range(V)]

    def add(u, v, c):
        g[u].append([v, c, len(g[v])])
        g[v].append([u, 0, len(g[u]) - 1])

    for i in range(N):
        add(2 * i, 2 * i + 1, INF if i in (S, T) else 1)
    for _ in range(E):
        u = int(d[idx]); v = int(d[idx + 1]); idx += 2
        add(2 * u + 1, 2 * v, INF)

    src, snk = 2 * S + 1, 2 * T

    def bfs():
        lv = [-1] * V
        lv[src] = 0
        q = deque([src])
        while q:
            u = q.popleft()
            for e in g[u]:
                if e[1] > 0 and lv[e[0]] < 0:
                    lv[e[0]] = lv[u] + 1
                    q.append(e[0])
        return lv

    def dfs(u, f, lv, it):
        if u == snk:
            return f
        while it[u] < len(g[u]):
            e = g[u][it[u]]
            if e[1] > 0 and lv[e[0]] == lv[u] + 1:
                r = dfs(e[0], min(f, e[1]), lv, it)
                if r:
                    e[1] -= r
                    g[e[0]][e[2]][1] += r
                    return r
            it[u] += 1
        return 0

    sys.setrecursionlimit(1_000_000)
    flow = 0
    while True:
        lv = bfs()
        if lv[snk] < 0:
            break
        it = [0] * V
        while True:
            f = dfs(src, INF, lv, it)
            if not f:
                break
            flow += f
    print(flow)


if __name__ == "__main__":
    main()

# Local check (expected 2):
#   printf '7 8 0 6\n0 1\n0 2\n1 3\n2 4\n3 6\n4 6\n2 3\n1 4\n' | python3 solve.py
