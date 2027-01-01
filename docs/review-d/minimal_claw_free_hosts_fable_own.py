"""Reviewer's own check of problems/minimal_claw_free_hosts/PROOF.md (account D, model claude-fable-5-2).

Run from the repo root:  uv run python docs/review-d/minimal_claw_free_hosts_fable_own.py
Nothing is imported from problems/; result.json of the folder is read as data in part 5. Whole numbers only.
"m.c.f." is tested from the literal definition: claw-free, no isolated vertex, and G - e has a claw for every edge e.

 1. F is claw-free, the exchange of 4 with 5 and 6 with 7 is an automorphism, and the facts on F that the proof uses.
 2. Theorem A without the proof: a claw-free graph G that contains F as an induced subgraph and has w and x as in (1) for the
    edge 08 would contain a claw-free induced subgraph on F and w and x. All neighbourhoods of w and x in F are tried, with w
    or x inside or outside F: none is claw-free.
 3. (1): for all graphs with at most 5 vertices, claw-free and not, the claws of G - ab for an edge ab of a claw-free G.
 4. Theorem B for every triangle-free graph H with at most 4 vertices (all labelled graphs), and Theorem C for every root
    graph with at most 4 vertices: the host is m.c.f. by the literal definition, and the given graph is an induced subgraph.
    In Theorem B the vertices x and w that the proof names are tested in each of its four cases.
 5. The record: the 7 hosts are m.c.f.; each of the 60 graphs is connected and claw-free, has three independent vertices and
    no two adjacent vertices with the same closed neighbourhood, and its map is an induced embedding into its host.
    That the 60 are ALL graphs left with at most 8 vertices is not tested here.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

checks = 0


def need(cond: bool, what: str) -> None:
    global checks
    checks += 1
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


def graph(n: int, edges) -> list[int]:
    adj = [0] * n
    for a, b in edges:
        need(a != b and 0 <= a < n and 0 <= b < n, "an edge")
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return adj


def bits(m: int):
    while m:
        low = m & -m
        yield low.bit_length() - 1
        m ^= low


def has_claw(adj: list[int]) -> bool:
    for c, nb in enumerate(adj):
        for a in bits(nb):
            rest = nb & ~adj[a] & ~((1 << (a + 1)) - 1)  # later neighbours of c not adjacent to a
            for b in bits(rest):
                if rest & ~adj[b] & ~((1 << (b + 1)) - 1):
                    return True
    return False


def three_independent(adj: list[int]) -> bool:
    n = len(adj)
    full = (1 << n) - 1
    for a in range(n):
        rest = full & ~adj[a] & ~((1 << (a + 1)) - 1)
        for b in bits(rest):
            if rest & ~adj[b] & ~((1 << (b + 1)) - 1):
                return True
    return False


def is_mcf(adj: list[int]) -> bool:
    if has_claw(adj) or any(nb == 0 for nb in adj):
        return False
    for a in range(len(adj)):
        for b in bits(adj[a] >> (a + 1) << (a + 1)):
            adj[a] ^= 1 << b
            adj[b] ^= 1 << a
            found = has_claw(adj)
            adj[a] ^= 1 << b
            adj[b] ^= 1 << a
            if not found:
                return False
    return True


F_EDGES = [(0, 3), (0, 6), (0, 7), (0, 8), (1, 4), (1, 5), (1, 6), (1, 7), (1, 8), (2, 4), (2, 5), (3, 6), (3, 7), (4, 5), (4, 6), (4, 8),
           (5, 7), (5, 8), (6, 8), (7, 8)]


def part1() -> list[int]:
    F = graph(9, F_EDGES)
    listed = {0: "3678", 1: "45678", 2: "45", 3: "067", 4: "12568", 5: "12478", 6: "01348", 7: "01358", 8: "014567"}
    need(all(sorted(bits(F[v])) == [int(ch) for ch in s] for v, s in listed.items()), "the neighbourhoods of F")
    need(not has_claw(F), "F is claw-free")
    perm = [0, 1, 2, 3, 5, 4, 7, 6, 8]
    need(all(((F[a] >> b) & 1) == ((F[perm[a]] >> perm[b]) & 1) for a in range(9) for b in range(9)), "the automorphism")
    need(F[0] & F[8] == (1 << 6) | (1 << 7), "common neighbours of 0 and 8")
    need([v for v in range(9) if v not in (0, 8) and not (F[0] >> v) & 1 and not (F[8] >> v) & 1] == [2], "only 2 is adjacent to neither")
    need(not any((F[a] >> b) & 1 for a, b in ((1, 2), (1, 3), (2, 3))), "1, 2, 3 are independent")
    print("1. F: neighbourhoods, claw-free, the automorphism, the facts used.")
    return F


def part2(F: list[int]) -> None:
    tried = 0
    ok = 0  # number of claw-free extensions with (1): must stay 0
    # w and x both in F
    for w in range(9):
        for x in range(9):
            if len({w, x, 0, 8}) == 4 and (F[w] >> 0) & 1 and (F[w] >> 8) & 1 and (F[w] >> x) & 1 and not (F[x] >> 0) & 1 and not (F[x] >> 8) & 1:
                ok += 1
            tried += 1
    # w in F, x new: x is adjacent to w, not to 0 or 8
    for w in (6, 7):
        for s in range(1 << 9):
            if (s >> w) & 1 and not (s >> 0) & 1 and not (s >> 8) & 1:
                tried += 1
                g = [F[v] | (((s >> v) & 1) << 9) for v in range(9)] + [s]
                ok += not has_claw(g)
    # w new, x in F: x = 2
    for s in range(1 << 9):
        if (s >> 0) & 1 and (s >> 8) & 1 and (s >> 2) & 1:
            tried += 1
            g = [F[v] | (((s >> v) & 1) << 9) for v in range(9)] + [s]
            ok += not has_claw(g)
    # both new: w = 9, x = 10, adjacent
    for s in range(1 << 9):
        if not ((s >> 0) & 1 and (s >> 8) & 1):
            continue
        gw = [F[v] | (((s >> v) & 1) << 9) for v in range(9)] + [s]
        if has_claw(gw):
            continue
        for t in range(1 << 9):
            if (t >> 0) & 1 or (t >> 8) & 1:
                continue
            tried += 1
            g = [gw[v] | (((t >> v) & 1) << 10) for v in range(9)] + [s | (1 << 10), t | (1 << 9)]
            ok += not has_claw(g)
    need(ok == 0, f"{ok} claw-free extensions of F with w and x for the edge 08")
    print(f"2. Theorem A: {tried} choices of w and x and their neighbourhoods in F; none gives a claw-free graph with (1) for the edge 08.")


def part3() -> None:
    count = 0
    for n in range(2, 6):
        pairs = list(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            adj = graph(n, [p for i, p in enumerate(pairs) if (mask >> i) & 1])
            if has_claw(adj):
                continue
            for a, b in pairs:
                if not (adj[a] >> b) & 1:
                    continue
                by_one = any((adj[w] >> a) & 1 and (adj[w] >> b) & 1 and (adj[w] >> x) & 1 and x not in (a, b) and not (adj[x] >> a) & 1
                             and not (adj[x] >> b) & 1 for w in range(n) for x in range(n) if w not in (a, b))
                adj[a] ^= 1 << b
                adj[b] ^= 1 << a
                need(has_claw(adj) == by_one, "(1)")
                adj[a] ^= 1 << b
                adj[b] ^= 1 << a
                count += 1
    print(f"3. (1) at {count} edges of claw-free graphs with at most 5 vertices.")


def theorem_b(n: int, edges: list[tuple[int, int]]) -> None:
    """H on 0..n-1, triangle-free. z = n; if H has no edge, a new edge on n+1, n+2."""
    h_edges = list(edges)
    size = n + 1
    z = n
    if not h_edges:
        h_edges.append((n + 1, n + 2))
        size = n + 3
    H = graph(size, h_edges)
    ind = [s for s in range(1 << size) if all(not (H[v] & s) for v in bits(s))]
    index = {}
    total = size
    for s in ind:
        for e in (0, 1):
            index[(s, e)] = total
            total += 1
    adj = H + [0] * (total - size)

    def join(a: int, b: int) -> None:
        adj[a] |= 1 << b
        adj[b] |= 1 << a

    for s in ind:
        for e in (0, 1):
            for v in bits(s):
                join(index[(s, e)], v)
        for t in ind:
            if not s & t:
                join(index[(s, 0)], index[(t, 1)])
    full = (1 << total) - 1
    comp = [full & ~adj[v] & ~(1 << v) for v in range(total)]
    need(not three_independent(comp), "Theorem B: no three independent vertices")
    need(is_mcf(comp), "Theorem B: the host is m.c.f.")
    # the named x and w: x is joined to p and q in H', w to none of p, q, x
    def good(p: int, q: int, x: int, w: int) -> bool:
        return len({p, q, x, w}) == 4 and (adj[x] >> p) & 1 and (adj[x] >> q) & 1 and not adj[w] & ((1 << p) | (1 << q) | (1 << x))

    y = lambda s, e: index[(s, e)]
    one = lambda v: 1 << v
    for u, v in combinations(range(size), 2):
        if not (H[u] >> v) & 1:
            need(good(u, v, y(one(u) | one(v), 0), y(0, 0)), "Theorem B, first case")
    for u in range(size):
        for s in ind:
            if (s >> u) & 1:
                continue
            for e in (0, 1):
                if s:
                    w = y(one(next(bits(s))), 1 - e)
                else:
                    w = z if u != z else (0 if z != 0 else 1)
                need(good(u, y(s, e), y(one(u), 1 - e), w), "Theorem B, second case")
    everything = (1 << size) - 1
    for s, t in combinations(ind, 2):
        for e in (0, 1):
            if (s | t) != everything:
                w = next(bits(everything & ~(s | t)))
            else:
                a, b = (s, t) if (s >> z) & 1 else (t, s)
                w = y(one(z) | one(next(bits(b))), 1 - e)
            need(good(y(s, e), y(t, e), y(0, 1 - e), w), "Theorem B, third case")
    for s in ind:
        for t in ind:
            for v in bits(s & t):
                if t & ~one(v):
                    w = y(one(next(bits(t & ~one(v)))), 0)
                elif s & ~one(v):
                    w = y(one(next(bits(s & ~one(v)))), 1)
                else:
                    w = z if v != z else (0 if z != 0 else 1)
                need(good(y(s, 0), y(t, 1), v, w), "Theorem B, fourth case")


def theorem_c(n: int, edges: list[tuple[int, int]]) -> None:
    r_edges = list(edges)
    total = n
    for v in range(n):
        k5 = list(range(total, total + 5))
        total += 5
        r_edges += list(combinations(k5, 2)) + [(v, k) for k in k5[:4]]
    m = len(r_edges)
    line = [0] * m
    for i, j in combinations(range(m), 2):
        if set(r_edges[i]) & set(r_edges[j]):
            line[i] |= 1 << j
            line[j] |= 1 << i
    need(is_mcf(line), "Theorem C: L(R') is m.c.f.")


def part4() -> None:
    hs = rs = 0
    for n in range(0, 5):
        pairs = list(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            edges = [p for i, p in enumerate(pairs) if (mask >> i) & 1]
            adj = graph(n, edges) if n else []
            triangle = any((adj[a] >> b) & (adj[b] >> c) & (adj[a] >> c) & 1 for a, b, c in combinations(range(n), 3))
            if not triangle:
                theorem_b(n, edges)
                hs += 1
            if 1 <= n <= 4 and (n <= 3 or mask % 3 == 0):
                theorem_c(n, edges)
                rs += 1
    print(f"4. Theorem B for {hs} triangle-free graphs H with at most 4 vertices, with the named x and w; Theorem C for {rs} root graphs.")


def part5() -> None:
    record = json.loads(Path("problems/minimal_claw_free_hosts/result.json").read_text())
    hosts = [graph(h["vertices"], h["edges"]) for h in record["hosts"]]
    for h in hosts:
        need(is_mcf(h), "a host is m.c.f.")
    need(graph(record["without"][0]["vertices"], record["without"][0]["edges"]) == graph(9, F_EDGES), "the recorded graph is F")
    orders = []
    for entry in record["inside"]:
        n = entry["vertices"]
        g = graph(n, entry["edges"])
        orders.append(n)
        seen, todo = 1, [0]
        while todo:
            v = todo.pop()
            for u in bits(g[v] & ~seen):
                seen |= 1 << u
                todo.append(u)
        need(seen == (1 << n) - 1, "connected")
        need(not has_claw(g) and three_independent(g), "claw-free with three independent vertices")
        need(not any((g[a] >> b) & 1 and g[a] | (1 << a) == g[b] | (1 << b) for a, b in combinations(range(n), 2)), "no twins")
        host, where = hosts[entry["host"]], entry["map"]
        need(len(set(where)) == n and all(0 <= t < len(host) for t in where), "the map")
        need(all(((g[a] >> b) & 1) == ((host[where[a]] >> where[b]) & 1) for a, b in combinations(range(n), 2)), "induced embedding")
    need(sorted(orders) == [7] * 6 + [8] * 54, "6 graphs with 7 and 54 with 8 vertices")
    print(f"5. the record: {len(hosts)} hosts with {sorted(len(h) for h in hosts)} vertices are m.c.f.; 60 graphs with induced embeddings.")


def main() -> int:
    F = part1()
    part2(F)
    part3()
    part4()
    part5()
    print(f"{checks} checks")
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
