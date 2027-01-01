"""Reviewer's own check of problems/strong_orientation_degree_pairs/PROOF.md (account D, model claude-fable-5-2).

Run from the repo root:  uv run python docs/review-d/strong_orientation_degree_pairs_fable_own.py
Nothing is imported from problems/. Whole numbers only.

 1. The graph with 14 vertices: 33 edges, the degrees, n_d < d, which degrees are full, 2-connected (every vertex removed).
 2. The same graph WITHOUT the counting argument: every orientation in which no outdegree or indegree is 0 and all degree
    pairs are different is listed by a search over the edges, and none is strongly connected.
 3. The construction for b = 2, 4, 6: the added edges are new and disjoint, the degrees and n_d, the numbers of vertices
    (28, 104, 228), the sum of the degrees in a blob, and b-connectivity for b = 2 (every vertex removed) and b = 4 (every
    set of three vertices removed). For b = 6 the connectivity is not tested here.
 4. The counting for the construction: by (1) and (2) the outdegree of v_i is c + 1 with 1 <= c <= b - 1.
"""

from __future__ import annotations

import sys
from collections import Counter
from itertools import combinations

checks = 0


def need(cond: bool, what: str) -> None:
    global checks
    checks += 1
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


def connected(adj: list[int], alive: int) -> bool:
    start = alive & -alive
    seen, frontier = start, start
    while frontier:
        nxt = 0
        m = frontier
        while m:
            low = m & -m
            nxt |= adj[low.bit_length() - 1]
            m ^= low
        frontier = nxt & alive & ~seen
        seen |= frontier
    return seen == alive


def to_adj(n: int, edges: list[tuple[int, int]]) -> list[int]:
    adj = [0] * n
    for a, b in edges:
        need(a != b and not (adj[a] >> b) & 1, f"the edge {a}-{b} is new")
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return adj


def strong(n: int, arcs: list[tuple[int, int]]) -> bool:
    out, inn = [0] * n, [0] * n
    for a, b in arcs:
        out[a] |= 1 << b
        inn[b] |= 1 << a
    full = (1 << n) - 1
    for adj in (out, inn):
        seen, frontier = 1, 1
        while frontier:
            nxt = 0
            m = frontier
            while m:
                low = m & -m
                nxt |= adj[low.bit_length() - 1]
                m ^= low
            frontier = nxt & ~seen
            seen |= frontier
        if seen != full:
            return False
    return True


TEXT = "0-1 0-2 0-3 1-2 1-3 4-7 4-11 4-12 4-13 5-6 5-7 5-10 5-13 6-10 6-11 6-12 6-13 7-8 7-9 7-11 8-10 8-11 8-12 8-13 9-10 9-11 9-12 9-13 10-11 10-12 12-13 0-5 2-9"
G14 = [tuple(int(t) for t in e.split("-")) for e in TEXT.split()]


def part1() -> None:
    adj = to_adj(14, G14)
    deg = [bin(a).count("1") for a in adj]
    count = Counter(deg)
    need(len(G14) == 33 and count == {2: 1, 3: 2, 4: 2, 5: 4, 6: 5}, f"degrees {count}")
    need(deg[0] == 4 and deg[4] == 4 and sorted(deg[:4]) == [2, 3, 3, 4], "the degrees of 0, 4 and of B")
    need(all(count[d] < d for d in count) and sorted(d for d in count if count[d] == d - 1) == [2, 3, 5, 6], "n_d < d, and 2, 3, 5, 6 are full")
    full = (1 << 14) - 1
    need(connected(adj, full) and all(connected(adj, full & ~(1 << v)) for v in range(14)), "2-connected")
    inside = sum(1 for a, b in G14 if a < 4 and b < 4)
    across = sum(1 for a, b in G14 if (a < 4) != (b < 4))
    need((inside, across) == (5, 2), "5 edges in B and 2 to the rest")
    print("1. 14 vertices: 33 edges, degrees 2, 3, 3, 4, 4, 5 (4 times), 6 (5 times), 2-connected, e(B) = 5 and r = 2.")


def part2() -> None:
    adj = to_adj(14, G14)
    deg = [bin(a).count("1") for a in adj]
    # order the edges so that vertices are finished early: by the larger end
    edges = sorted(G14, key=lambda e: (max(e), min(e)))
    last = {}
    for i, (a, b) in enumerate(edges):
        last[a] = i
        last[b] = i
    out = [0] * 14
    used: dict[int, set[int]] = {d: set() for d in set(deg)}
    arcs: list[tuple[int, int]] = []
    found = [0, 0]

    def finish(v: int) -> bool:
        return 1 <= out[v] <= deg[v] - 1 and out[v] not in used[deg[v]]

    def go(i: int) -> None:
        if i == len(edges):
            found[0] += 1
            found[1] += strong(14, arcs)
            return
        a, b = edges[i]
        for tail, head in ((a, b), (b, a)):
            out[tail] += 1
            arcs.append((tail, head))
            done = [v for v in (a, b) if last[v] == i]
            if all(finish(v) for v in done) and not (len(done) == 2 and deg[a] == deg[b] and out[a] == out[b]):
                for v in done:
                    used[deg[v]].add(out[v])
                go(i + 1)
                for v in done:
                    used[deg[v]].discard(out[v])
            arcs.pop()
            out[tail] -= 1

    go(0)
    need(found[0] > 0 and found[1] == 0, f"{found[1]} strongly connected orientations with different pairs")
    print(f"2. 14 vertices, by search: {found[0]} orientations with different degree pairs and no outdegree or indegree 0; none is strongly connected.")


def build(b: int) -> tuple[list[tuple[int, int]], list[list[int]], list[int], int]:
    d = b + 2
    edges: list[tuple[int, int]] = []
    blobs, centres, ports = [], [], []
    total = 0
    for i in range(1, b + 1):
        p = 2 * b + 2 * i
        m = 2 * p - 1
        base = total
        for a in range(m):
            for s in range(1, p // 2 + 1):
                edges.append((base + a, base + (a + s) % m))
        touched = set()
        for a in range(i - 1):
            need(p - 1 > p // 2 and m - (p - 1) > p // 2, "the added edge is not in the circulant")
            edges.append((base + a, base + a + p - 1))
            need(a not in touched and a + p - 1 not in touched and a + p - 1 < m, "the added edges are disjoint")
            touched |= {a, a + p - 1}
        need(len(touched) == p - d - b, "p - d - b vertices with an added edge")
        free = [a for a in range(m) if a not in touched]
        need(len(free) == p - 1 + d + b, "vertices without an added edge")
        v = base + m
        for a in free[:d]:
            edges.append((v, base + a))
        ports.append([base + a for a in free[d:d + b]])
        blobs.append(list(range(base, base + m + 1)))
        centres.append(v)
        total = base + m + 1
    if b == 2:
        edges += [(ports[0][0], ports[1][0]), (ports[0][1], ports[1][1])]
    else:
        for i in range(b):
            j = (i + 1) % b
            for k in range(b // 2):
                edges.append((ports[i][b // 2 + k], ports[j][k]))
    return edges, blobs, centres, total


def part3() -> None:
    sizes = {}
    for b in (2, 4, 6):
        d = b + 2
        edges, blobs, centres, n = build(b)
        sizes[b] = n
        adj = to_adj(n, edges)
        deg = [bin(a).count("1") for a in adj]
        count = Counter(deg)
        expect = {d: b}
        for i in range(1, b + 1):
            p = 2 * b + 2 * i
            expect[p] = p - 1
            expect[p + 1] = p
        need(count == expect and all(count[k] < k for k in count), f"b = {b}: the numbers n_d")
        need(all(deg[v] == d for v in centres), "the degree of v_i")
        for i, blob in enumerate(blobs, 1):
            p = 2 * b + 2 * i
            inside = set(blob)
            e_in = sum(1 for a, c in edges if a in inside and c in inside)
            r = sum(1 for a, c in edges if (a in inside) != (c in inside))
            need(r == b and sum(deg[v] for v in blob) == 2 * e_in + b, "b edges leave a blob")
            need({deg[v] for v in blob} == {p, p + 1, d} and all(deg[v] not in (p, p + 1) for v in range(n) if v not in inside), "the degrees p, p + 1 are in B_i only")
            # (1) for the degrees p and p + 1, then (2): the outdegree of v_i is e_in + c - (p(p-1)/2 + (p+1)p/2)
            half = (p - 1) * p // 2 + p * (p + 1) // 2
            need(2 * half == sum(deg[v] for v in blob) - d, "(1): half of the sum of the degrees")
            values = {e_in + c - half for c in range(1, b)}
            need(values == {c + 1 for c in range(1, b)} and len(values) == b - 1 < b, "the outdegree of v_i takes b - 1 values")
        full = (1 << n) - 1
        if b == 2:
            need(all(connected(adj, full & ~(1 << v)) for v in range(n)), "2-connected")
        if b == 4:
            for a, c, e in combinations(range(n), 3):
                need(connected(adj, full & ~((1 << a) | (1 << c) | (1 << e))), "4-connected")
    need(sizes == {2: 28, 4: 104, 6: 228}, f"the numbers of vertices {sizes}")
    print("3. and 4. the construction for b = 2, 4, 6: added edges, degrees, n_d, 28, 104 and 228 vertices, b edges leave each blob, "
          "the outdegree of v_i is c + 1; 2-connected (b = 2) and 4-connected (b = 4, all 182,104 triples removed).")


def main() -> int:
    part1()
    part2()
    part3()
    print(f"{checks} checks")
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
