"""Test the statements of PROOF.md on small cases, from the definitions.

    cd problems/house_saturation_even && uv run python check_lemmas.py          # about 40 s

Nothing here uses a formula of PROOF.md to produce the value it is compared with: "house-saturated"
is always tested from the definition (search.saturated), the lists of graphs come from the
enumeration of search.py, and the layers, components and sums of Section 4 are computed from the
graph. The pool is every house-saturated graph with 5 to 10 vertices and x <= 3, and random
house-saturated graphs with a vertex of degree 1 on 8 to 14 vertices (any x).

Prints one line per test with the number of cases it saw. Exit 0 only if no test failed.
"""

from __future__ import annotations

import json
import random
import sys
from collections import Counter
from itertools import combinations, combinations_with_replacement
from pathlib import Path

from search import (
    BASES, N1, N2, Adj, add_edge, add_triangle, base, bits, edges, eligible, excess, families, from_graph6,
    has_house, house_at, isomorphic, name_of, pendant_triangles, remove, saturated, saturated_graphs, strip,
)

HERE = Path(__file__).resolve().parent
tests: Counter = Counter()
failures: Counter = Counter()


def test(ok: bool, name: str) -> None:
    tests[name] += 1
    if not ok:
        failures[name] += 1


def seen(name: str) -> None:
    tests[name] += 1


def adjacent(g: Adj, a: int, b: int) -> bool:
    return bool(g[a] >> b & 1)


def within_two(g: Adj, h: int) -> int:
    ball = g[h] | 1 << h
    for w in bits(g[h]):
        ball |= g[w]
    return ball


def components(g: Adj, inside: int) -> list[int]:
    """The components of the subgraph on the vertex set `inside`, as masks."""
    out = []
    left = inside
    while left:
        comp = left & -left
        while True:
            more = comp
            for v in bits(comp):
                more |= g[v] & inside
            if more == comp:
                break
            comp = more
        out.append(comp)
        left &= ~comp
    return out


def cycle_through(g: Adj, e: tuple[int, int], f: tuple[int, int]) -> bool:
    """Is there a cycle through the edges e and f? Every simple path from one end of e back to the other is tried."""
    a, b = e

    def walk(v: int, used: int, has_f: bool) -> bool:
        for w in bits(g[v]):
            step_f = (min(v, w), max(v, w)) == f
            if w == a:
                if v != b and (has_f or step_f):
                    return True
            elif not used >> w & 1 and walk(w, used | 1 << w, has_f or step_f):
                return True
        return False

    return walk(b, 1 << a | 1 << b, False)


def blocks(g: Adj) -> list[tuple[int, int]]:
    """(vertices, edges) of every block, from the definition by edges: two edges are in one block if they are equal
    or lie on a common cycle. Small graphs only."""
    all_edges = [(a, b) for a in range(len(g)) for b in bits(g[a]) if a < b]
    group = {e: {e} for e in all_edges}
    for e, f in combinations(all_edges, 2):
        if group[e] is not group[f] and cycle_through(g, e, f):
            merged = group[e] | group[f]
            for x in merged:
                group[x] = merged
    found = {frozenset(s) for s in group.values()}
    return sorted((len({v for e in es for v in e}), len(es)) for es in found)


# ---- Lemmas 1 to 4 ----


def lemmas_on(g: Adj) -> None:
    n = len(g)
    triangles = pendant_triangles(g)
    for h, s, t in triangles:
        smaller = remove(g, (s, t))
        test(saturated(smaller) and excess(smaller) == excess(g), "Lemma 1: G - {s, t} is house-saturated with the same x")
        if within_two(g, h) != g[h] | 1 << h:
            test(not eligible(g, s) and not eligible(g, t), "Lemma 4: a vertex of a pendant triangle is not eligible")
    for h in range(n):
        bigger = add_triangle(g, h)
        test(not has_house(bigger), "Lemma 2: adding a pendant triangle makes no house")
        test(saturated(bigger) == eligible(g, h), "Lemma 2: G' is house-saturated iff h is eligible")


def lemma3_on(g: Adj, most: int) -> None:
    n = len(g)
    for count in range(1, most + 1):
        for hubs in combinations_with_replacement(range(n), count):
            bigger = g
            for h in hubs:
                bigger = add_triangle(bigger, h)
            support = sorted(set(hubs))
            rule = all(eligible(g, h) for h in support) and all(adjacent(g, a, b) for a, b in combinations(support, 2))
            test(saturated(bigger) == rule, "Lemma 3: saturated iff the hubs are eligible and pairwise adjacent")


# ---- Section 3 ----

ELIGIBLE = {"D": {0, 1}, "Q": {2, 3}, "R": {0, 1}, "B'": {2, 3, 4, 5}}


def section3() -> None:
    for name in BASES:
        g = base(name)
        test(saturated(g) and excess(g) == 1, "3.1: the base graphs are house-saturated with x = 1")
        test({h for h in range(len(g)) if eligible(g, h)} == ELIGIBLE[name], "3.2: the eligible vertices of the base graphs")
        test(not pendant_triangles(g), "the base graphs are primitive")
        lemma3_on(g, 3)
    for name in ("D", "Q", "R"):
        a, b = sorted(ELIGIBLE[name])
        test(adjacent(base(name), a, b), "3.2: the two eligible vertices of D, Q, R are adjacent")
    test(not any(adjacent(base("B'"), a, b) for a, b in combinations(sorted(ELIGIBLE["B'"]), 2)),
         "3.2: the eligible vertices of B' are pairwise non-adjacent")
    for n in range(6, 23, 2):
        members = families(n)
        for name, g in members:
            test(len(g) == n and 2 * edges(g) == 3 * n - 2 and saturated(g), "Theorem 1: the members are house-saturated with (3n - 2)/2 edges")
        test(not any(isomorphic(g, h) for (_, g), (_, h) in combinations(members, 2)), "Theorem 1: the members on n vertices are pairwise non-isomorphic")
        ones = sum(1 for i in range(n) for j in range(i + 1) if i + j == (n - 6) // 2)
        test(len(members) == 3 * ones + (1 if n >= 8 else 0), "Theorem 1: the number of members, counted from the pairs i >= j")
        if n >= 10:
            test(3 * ones + 1 == 3 * ((n - 6) // 4 + 1) + 1, "Theorem 1: the count 3(floor((n - 6)/4) + 1) + 1")
    shape = {"D": [(2, 1), (5, 7)], "Q": [(2, 1), (2, 1), (4, 6)], "R": [(6, 8)], "B'": [(8, 11)]}
    for n in range(6, 13, 2):
        for name, g in families(n):
            base_n = BASES[name.split("(")[0]][0]
            test(blocks(g) == sorted(shape[name.split("(")[0]] + [(3, 3)] * ((n - base_n) // 2)), "Corollary: the blocks of the family members")
    for n in range(6, 15, 2):
        for name, g in families(n):
            for v in range(n):
                bigger = add_triangle(g, v)
                if saturated(bigger):
                    test(name_of(bigger)[:1] == name[:1], "3.4: a family member plus a triangle, if saturated, is in the same family")


# ---- Section 4: a vertex u of degree 1 ----


def section4(g: Adj, u: int) -> None:
    n = len(g)
    x = excess(g)
    a = bits(g[u])[0]
    v2 = g[a] & ~(1 << u)
    v3 = (1 << n) - 1 & ~(1 << u | 1 << a | v2)
    reach = 0
    for z in bits(v2):
        reach |= g[z]
    test(v3 & ~reach == 0, "2.2: every vertex is at distance at most 3 from u")
    k = {y: (g[y] & v2).bit_count() for y in bits(v3)}
    twice_s = {a: 2 * (g[a] >> u & 1) - 3}  # a has the upper neighbour u and no neighbour in its layer
    for z in bits(v2):
        twice_s[z] = 2 * (g[z] >> a & 1) + (g[z] & v2).bit_count() - 3
    for y in bits(v3):
        twice_s[y] = 2 * k[y] + (g[y] & v3).bit_count() - 3
    test(sum(twice_s.values()) == x, "2.4: the sum of S is x/2")

    upper = components(g, v2)
    m2 = sum(1 for c in upper if c.bit_count() == 2)
    m3 = sum(1 for c in upper if c.bit_count() == 3)
    test(all(c.bit_count() in (2, 3) and all(g[z] & c == c & ~(1 << z) for z in bits(c)) for c in upper),
         "(3.3, 3.4): the components of G[V_2] are K_2 and K_3")
    part = {z: c for c in upper for z in bits(c)}
    common_child = {}
    for c in upper:
        if c.bit_count() == 2:
            z, y = bits(c)
            common_child[c] = bits(g[z] & g[y] & v3)
            test(bool(common_child[c]), "(3.3): the two vertices of a component K_2 have a common child")

    lower = components(g, v3)
    leaves = [c for c in lower if c.bit_count() == 1 and k[bits(c)[0]] == 1]
    proper = [c for c in lower if c not in leaves]
    hang = [bits(g[bits(c)[0]])[0] for c in leaves]
    test(len(leaves) <= 3 and len(set(hang)) == len(hang) and len({part[z] for z in hang}) <= 1
         and all(part[z].bit_count() == 3 for z in hang), "(3.1, 3.6): at most 3 leaves in V_3, on different vertices of one K_3")
    twice_sum = 0
    s2 = {}
    for c in proper:
        vs = bits(c)
        inner = sum((g[y] & c).bit_count() for y in vs) // 2
        s2[c] = sum(twice_s[y] for y in vs)
        twice_sum += s2[c]
        test(s2[c] == sum(2 * k[y] - 1 for y in vs) - 2 + 2 * (inner - len(vs) + 1), "(3.5): the formula for s(K)")
        big = sum(1 for y in vs if k[y] >= 2)
        if len(vs) == 1:
            test(s2[c] == 2 * k[vs[0]] - 3 and s2[c] >= 1, "4.1: one vertex")
        elif len(vs) == 2:
            test(s2[c] == 2 * (k[vs[0]] + k[vs[1]]) - 4 and (s2[c] == 0) == (k[vs[0]] == k[vs[1]] == 1), "4.1: two vertices")
        else:
            path = len(vs) == 3 and inner == 2 and all(k[y] == 1 for y in vs)
            test(s2[c] >= len(vs) - 2 and (s2[c] == 1) == path, "4.1: three or more vertices")
        if big >= 1:
            test(s2[c] >= len(vs), "4.1: a vertex with k >= 2 gives s(K) >= |K|/2")
        if big >= 2:
            test(s2[c] >= 4, "4.1: two vertices with k >= 2 give s(K) >= 2")
    test(3 * m3 - len(leaves) + twice_sum == x + 1, "equation (1): (3/2) m_3 - l/2 + Sigma = (x + 1)/2")

    primitive = not pendant_triangles(g)
    zs = [c for c in proper if c.bit_count() == 2 and s2[c] == 0]
    where = {y: c for c in proper for y in bits(c)}
    for c in zs:
        p, q = bits(c)
        zp, zq = bits(g[p] & v2)[0], bits(g[q] & v2)[0]
        if zp == zq:
            test((zp, p, q) in pendant_triangles(g), "4.2: equal upper neighbours give a pendant triangle")
            continue
        test(part[zp] != part[zq], "4.2: the upper neighbours of a Z-component are in different components of G[V_2]")
        for xx, z in ((p, zp), (q, zq)):
            if part[z].bit_count() != 2:
                continue
            y = bits(part[z] & ~(1 << z))[0]
            pairs = [(cc, t) for cc in bits(g[z] & v3 & ~(1 << xx)) for t in bits(g[y] & v3) if adjacent(g, cc, t)]
            test(bool(pairs), "4.3: a child c != x of z and a child t of y are adjacent")
            if pairs:
                named = {where[pairs[0][0]]} | {where[c0] for c0 in common_child[part[z]][:1]}
                test(sum(s2[cmp] for cmp in named) >= 2, "4.3: the components of c_0 and of c, t have s adding up to at least 1")
    if primitive and x == 1:
        seen("graphs: primitive, x = 1, with a vertex of degree 1")
        test(not zs, "4.4: no Z-component")
        test(m3 <= 1 and twice_sum <= 2 and m2 <= twice_sum, "4.1: m_3 <= 1, Sigma <= 1 and (2): m_2 <= 2 Sigma")
        test(n <= 8, "Lemma 5: n <= 8")
    if len(leaves) == 3 and m2 == 0:
        test(all(k[y] == 1 for y in bits(v3)), "4.6, l = 3: every vertex of V_3 has k = 1")


def random_with_leaf(rng: random.Random) -> Adj | None:
    """A random house-saturated graph, made greedily from a random tree; None if it has no vertex of degree 1."""
    n = rng.randint(8, 14)
    g = [0] * n
    for v in range(1, n):
        w = rng.randrange(v) if rng.random() < 0.7 else rng.randrange(max(1, v // 2))
        g[v] |= 1 << w
        g[w] |= 1 << v
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    changed = True
    while changed:
        changed = False
        rng.shuffle(pairs)
        for a, b in pairs:
            if not g[a] >> b & 1:
                h = add_edge(tuple(g), a, b)
                if not house_at(h, a):
                    g = h
                    changed = True
    out = tuple(g)
    return out if min(m.bit_count() for m in out) == 1 else None


# ---- Section 5 and the lists ----


def lists(pool: dict[int, list[Adj]]) -> None:
    for n in (6, 8, 10):
        ones = [g for g in pool[n] if excess(g) == 1]
        names = sorted(name_of(g) for g in ones)
        expected = sorted([name for name, _ in families(n)] + (["N1", "N2"] if n == 8 else []))
        test(names == expected, f"5.1 and Theorems 2, 3 for n = {n}: the graphs with x = 1 are the family members" + (", N1 and N2" if n == 8 else ""))
        for g in ones:
            leaf = min(m.bit_count() for m in g) == 1
            test(leaf == (name_of(g)[:1] in ("D", "Q")), "Theorem 2: a vertex of degree 1 exactly in D(i,j) and Q(i,j)")
            small = strip(g)
            test(any(isomorphic(small, h) for h in [base(b) for b in BASES] + [N1, N2]), "Theorem 3: stripping ends in D, Q, R, B', N1 or N2")
        test(n == 8 or all(pendant_triangles(g) or len(g) == 6 for g in ones), f"n = {n}: no primitive graph with x = 1" if n == 10 else "n = 6: the three graphs are primitive")
    for g in (N1, N2):
        test(saturated(g) and excess(g) == 1 and not pendant_triangles(g) and min(m.bit_count() for m in g) == 2
             and not any(eligible(g, h) for h in range(8)), "Section 6: N1, N2 are primitive, of minimum degree 2, with no eligible vertex")
    record = json.loads((HERE / "result.json").read_text())
    for row in record["listed"]:
        graphs = [from_graph6(code) for code in row["graph6"]]
        members = [g for _, g in families(row["n"])]
        test(len(graphs) == len(members) and all(any(isomorphic(g, h) for h in members) for g in graphs),
             f"n = {row['n']}: every recorded graph is a family member")
        for g in graphs:
            test(any(isomorphic(strip(g), base(b)) for b in BASES), "recorded graphs: stripping ends in D, Q, R or B'")


def main() -> int:
    pool = {n: saturated_graphs(n, 3) for n in range(5, 11)}
    print("house-saturated graphs with x <= 3:", {n: len(graphs) for n, graphs in pool.items()})
    primitive = Counter()
    for n, graphs in pool.items():
        for g in graphs:
            if not pendant_triangles(g):
                primitive[(n, excess(g))] += 1
            lemmas_on(g)
            if n <= 8:
                lemma3_on(g, 2)
            for u in range(n):
                if g[u].bit_count() == 1:
                    section4(g, u)
    print("primitive ones by (n, x):", dict(sorted(primitive.items())))
    rng = random.Random(20261227)
    kept = 0
    for _ in range(4000):
        g = random_with_leaf(rng)
        if g is None:
            continue
        assert saturated(g)
        kept += 1
        for u in range(len(g)):
            if g[u].bit_count() == 1:
                section4(g, u)
    print(f"random house-saturated graphs with a vertex of degree 1: {kept}")
    section3()
    lists(pool)
    for name, count in sorted(tests.items()):
        print(f"{count:8d} {name}" + (f"   FAILED {failures[name]}" if failures[name] else ""))
    print(f"{sum(tests.values())} cases, {sum(failures.values())} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
