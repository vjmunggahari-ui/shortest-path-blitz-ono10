import os
import sys
from heapq import heappop, heappush

INF = 1 << 62


def main():
    try:
        name = os.listdir("/input")[0]
        in_path = "/input/" + name
        out_path = "/output/" + (name[:-3] + ".out" if name.endswith(".in") else name + ".out")
    except OSError:
        in_path = sys.argv[1]
        out_path = sys.argv[2]

    with open(in_path, "rb") as f:
        data = f.read()
    it = iter(map(int, data.split()))
    n = next(it)
    m = next(it)
    q = next(it)

    adj = [[] for _ in range(n)]
    max_w = 0
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        if u != v:
            adj[u].append((v, w))
            if w > max_w:
                max_w = w

    ans = [-1] * q
    groups = {}
    for i in range(q):
        s = next(it)
        t = next(it)
        if s == t:
            ans[i] = 0
        elif m:
            g = groups.get(s)
            if g is None:
                groups[s] = {t: [i]}
            else:
                lst = g.get(t)
                if lst is None:
                    g[t] = [i]
                else:
                    lst.append(i)

    if groups:
        # Reuse one dist array (reset via touched list) when many sources
        # would each allocate an O(N) array for a small component.
        reuse = len(groups) * n > 2000000
        dist = [INF] * n if reuse else None
        dial = max_w <= 2
        # Bytearray target marks beat a set lookup on every settled pop.
        mark = bytearray(n)

        for s, g in groups.items():
            if not adj[s]:
                continue
            for t in g:
                mark[t] = 1
            remaining = len(g)
            if not reuse:
                dist = [INF] * n
            touched = [s] if reuse else None
            dist[s] = 0

            if dial:
                width = max_w + 1
                buckets = [[] for _ in range(width)]
                buckets[0].append(s)
                queued = 1
                cur = 0
                while queued:
                    bucket = buckets[cur % width]
                    if not bucket:
                        cur += 1
                        continue
                    u = bucket.pop()
                    queued -= 1
                    if dist[u] != cur:
                        continue
                    if mark[u]:
                        mark[u] = 0
                        remaining -= 1
                        if not remaining:
                            break
                    for v, w in adj[u]:
                        nd = cur + w
                        if nd < dist[v]:
                            if reuse and dist[v] == INF:
                                touched.append(v)
                            dist[v] = nd
                            buckets[nd % width].append(v)
                            queued += 1
            else:
                heap = [(0, s)]
                push = heappush
                pop = heappop
                while heap:
                    d, u = pop(heap)
                    if d != dist[u]:
                        continue
                    if mark[u]:
                        mark[u] = 0
                        remaining -= 1
                        if not remaining:
                            break
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            if reuse and dist[v] == INF:
                                touched.append(v)
                            dist[v] = nd
                            push(heap, (nd, v))

            for t, idxs in g.items():
                mark[t] = 0
                d = dist[t]
                if d != INF:
                    for i in idxs:
                        ans[i] = d
            if reuse:
                for v in touched:
                    dist[v] = INF

    with open(out_path, "wb") as f:
        f.write(("\n".join(map(str, ans)) + "\n").encode())


main()
