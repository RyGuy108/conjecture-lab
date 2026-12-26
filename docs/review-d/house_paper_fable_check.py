#!/usr/bin/env python3
"""Reviewer's tests of the draft paper papers/house_saturation (account D, model claude-fable-5-2).

The paper rearranges parts of problems/house_saturation/PROOF.md.  This program computes, from the
definitions and on actual graphs, the statements of the paper that differ from PROOF.md, and most of
the others.  It imports nothing from problems/ or from the paper's numbers.py, and it uses integers only.

    python3 docs/review-d/house_paper_fable_check.py [--more] [--self-test] [FILE ...]

FILE holds lines "S n e a-b a-b ...", one house-saturated graph each, as printed by
docs/review-d/house_saturation_fable_gen.c ("gen 13 78" prints every house-saturated graph with at
most 13 vertices; other lines and graphs with n < 5 are skipped).  Every graph read is first tested
against the definition of house-saturated.  Without FILE, part C runs on the graphs of Section 3
only (n <= 15); with FILE it runs on the graphs read.  --more extends part A from n <= 15 to n <= 25.
The numbering is that of the draft of 26 December 2026 (commit e27bed4 of the branch of the paper).

Part A  Section 3 of the paper: the graphs T(i,j,k), K(i), B(i), F, D with pendant triangles, C_5 and
        K_4 with four leaves are house-saturated by the definition, have the stated numbers of
        edges, and every non-edge is settled by the path or the common neighbour that the paper names
        for it (the device (*) included).  F: the automorphisms, the three classes of non-edges.
        The count of Theorem 1.2 for odd n.
Part B  Lemma 6.3 and Claim 2 of Section 7 as statements about abstract components: every component
        description that satisfies what the proofs use (formula (6.1), degree at least 2, Lemma 6.2)
        and has net at most 1/2 is one of S1, S2, N1, ..., N7; with net 1 and a vertex with two
        upper neighbours outside W it is L1 or L2.  The bound on the size is derived in abstract().
Part C  On every graph: Lemmas 2.1 (one direction), 2.3, 2.4; Theorems 1.1 and 1.2.
        Case 1 (a leaf): Lemmas 4.1 to 4.4, formulas (4.1), (4.2), (2.2), Proposition 4.5,
        Lemma 4.6 and the steps of its proof.
        Case 2: Lemmas 5.1 to 5.7, formulas (5.1), (5.2), Propositions 5.8, 5.9 and steps.
        Case 3: Lemmas 6.1 to 6.6, formulas (6.1), (6.2), Propositions 6.7, 7.1 and steps.
        Every vertex that the paper allows as u is used.

A test can refute a statement; it does not check an argument.  --self-test changes one statement
at a time and reports whether the change is noticed on the same graphs.
"""

from __future__ import annotations

import sys
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations

MUT: set[str] = set()          # names of statements changed on purpose (self-test)
tally: dict[str, list[int]] = {}
seen: Counter = Counter()      # how often a hypothesis or a shape occurs
QUIET = False


def check(name: str, ok: bool, g=None) -> None:
    t = tally.setdefault(name, [0, 0])
    t[0] += 1
    if not ok:
        t[1] += 1
        if t[1] <= 2 and not QUIET:
            print("WRONG:", name, "" if g is None else sorted((a, b) for a in range(len(g)) for b in g[a] if a < b))


# ---------------------------------------------------------------- graphs and the definition

def build(n: int, pairs) -> list[set[int]]:
    g = [set() for _ in range(n)]
    for a, b in pairs:
        assert a != b and 0 <= a < n and 0 <= b < n
        g[a].add(b)
        g[b].add(a)
    return g


def has_house(nb: list[int]) -> bool:
    """A house is a triangle a b x and a 4-cycle a b c d on five different vertices."""
    n = len(nb)
    for a in range(n):
        for b in range(a + 1, n):
            if nb[a] >> b & 1:
                t = nb[a] & nb[b]
                if not t:
                    continue
                cs = nb[b] & ~(1 << a)
                while cs:
                    c = (cs & -cs).bit_length() - 1
                    cs &= cs - 1
                    ds = nb[c] & nb[a] & ~(1 << b)
                    while ds:
                        d = (ds & -ds).bit_length() - 1
                        ds &= ds - 1
                        if t & ~(1 << c) & ~(1 << d):
                            return True
    return False


def saturated(g) -> bool:
    n = len(g)
    nb = [sum(1 << x for x in g[v]) for v in range(n)]
    if has_house(nb):
        return False
    for x in range(n):
        for y in range(x + 1, n):
            if y not in g[x]:
                nb[x] |= 1 << y
                nb[y] |= 1 << x
                ok = has_house(nb)
                nb[x] &= ~(1 << y)
                nb[y] &= ~(1 << x)
                if not ok:
                    return False
    return True


def comps(g, inside) -> list[set[int]]:
    rest, out = set(inside), []
    while rest:
        c = {rest.pop()}
        todo = list(c)
        while todo:
            v = todo.pop()
            for x in g[v] & rest:
                rest.discard(x)
                c.add(x)
                todo.append(x)
        out.append(c)
    return out


def ne(g, inside) -> int:
    return sum(len(g[v] & inside) for v in inside) // 2


def iso(g, h) -> bool:
    n = len(g)
    if n != len(h):
        return False
    kg = [(len(g[v]), tuple(sorted(len(g[x]) for x in g[v]))) for v in range(n)]
    kh = [(len(h[v]), tuple(sorted(len(h[x]) for x in h[v]))) for v in range(n)]
    if sorted(kg) != sorted(kh):
        return False
    order, todo = [], [max(range(n), key=lambda v: len(g[v]))]
    while todo:                                   # an order in which every vertex has an earlier neighbour
        v = todo.pop(0)
        if v not in order:
            order.append(v)
            todo += sorted(g[v])
    if len(order) < n:
        return False                              # only connected graphs are compared
    f: dict[int, int] = {}
    used: set[int] = set()

    def rec(i: int) -> bool:
        if i == n:
            return True
        v = order[i]
        for w in range(n):
            if w not in used and kh[w] == kg[v] and all((x in g[v]) == (f[x] in h[w]) for x in order[:i]):
                f[v] = w
                used.add(w)
                if rec(i + 1):
                    return True
                del f[v]
                used.discard(w)
        return False

    return rec(0)


# ---------------------------------------------------------------- the graphs of the theorems

def pendant(pairs: list, h: int, k: int, n: int) -> tuple[int, list]:
    """k pendant triangles at h, on new vertices n, n+1, ..."""
    pp = []
    for _ in range(k):
        pairs += [(h, n), (h, n + 1), (n, n + 1)]
        pp.append((n, n + 1))
        n += 2
    return n, pp


def type_t(i, j, k):
    pairs, n = [(0, 1), (0, 2), (1, 2)], 3
    for h, c in ((0, i), (1, j), (2, k)):
        n, _ = pendant(pairs, h, c, n)
    return build(n, pairs)


def type_k(i):       # h = 0, z_1..z_3 = 1..3, l_1..l_3 = 4..6
    pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (1, 4), (2, 5), (3, 6)]
    n, pp = pendant(pairs, 0, i, 7)
    return build(n, pairs), pp


def type_b(i):       # w, y, h, c, c', x1, x2 = 0..6
    pairs = [(0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4), (0, 5), (5, 6), (6, 1)]
    n, pp = pendant(pairs, 2, i, 7)
    return build(n, pairs), pp


def graph_f():       # u, a, b, v1, v2, v3, v4 = 0..6
    return build(7, [(0, 1), (0, 2), (1, 3), (1, 6), (2, 4), (2, 5), (3, 4), (4, 5), (5, 6)])


def k4_leaves():     # z_1..z_4 = 0..3, l_i = 4 + i
    return build(8, [(a, b) for a, b in combinations(range(4), 2)] + [(i, 4 + i) for i in range(4)])


def graph_d(n):      # h, g, r1, r2, r3, l = 0..5
    pairs = [(0, 1)] + [(0, r) for r in (2, 3, 4)] + [(1, r) for r in (2, 3, 4)] + [(2, 5)]
    m, pp = pendant(pairs, 0, (n - 6) // 2, 6)
    return build(m, pairs), pp


def partitions3(s: int) -> list[tuple[int, int, int]]:
    return [(i, j, k) for i in range(s + 1) for j in range(i + 1) for k in range(j + 1) if i + j + k == s]


@lru_cache(maxsize=None)
def types_t(n: int) -> tuple:
    return tuple(type_t(*p) for p in partitions3((n - 3) // 2)) if n % 2 and n >= 3 else ()


@lru_cache(maxsize=None)
def theorem_b_graphs(n: int) -> tuple:
    out = list(types_t(n)) + [type_k((n - 7) // 2)[0], type_b((n - 7) // 2)[0]]
    if n == 7:
        out.append(graph_f())
    return tuple(out)


def is_t(g) -> bool:
    return any(iso(g, h) for h in types_t(len(g)))


def is_k(g) -> bool:
    n = len(g)
    return n % 2 == 1 and n >= 7 and iso(g, type_k((n - 7) // 2)[0])


def is_b(g, least: int) -> bool:
    n = len(g)
    return n % 2 == 1 and n >= 7 + 2 * least and iso(g, type_b((n - 7) // 2)[0])


# ---------------------------------------------------------------- Lemma 2.1: (P) and (Q)

def path_p(g, path, chord=None) -> bool:
    x, p, q, r, y = path
    if len(set(path)) != 5 or y in g[x] or not (p in g[x] and q in g[p] and r in g[q] and y in g[r]):
        return False
    chords = [(x, q), (x, r), (p, r), (p, y), (q, y)]
    if chord is not None:
        return (chord in chords or chord[::-1] in chords) and chord[1] in g[chord[0]]
    return any(b in g[a] for a, b in chords)


def path_q(g, t, path) -> bool:
    x, p, q, y = path
    return (len({t, *path}) == 5 and y not in g[x] and p in g[x] and q in g[p] and y in g[q]
            and t in g[x] and t in g[y])


def holds_p(g, x, y) -> bool:
    return any(path_p(g, (x, p, q, r, y)) for p in g[x] for r in g[y] for q in g[p] & g[r])


def holds_q(g, x, y) -> bool:
    return any(path_q(g, t, (x, p, q, y)) for t in g[x] & g[y] for p in g[x] for q in g[y] & g[p])


# ---------------------------------------------------------------- Part A: Section 3

def named_witnesses(g, cover: dict, name: str) -> None:
    """cover: pair -> list of ("P", path, chord) or ("Q", t, path).  It must settle exactly the non-edges."""
    n = len(g)
    non = {frozenset((x, y)) for x in range(n) for y in range(x + 1, n) if y not in g[x]}
    check(f"A {name}: the named pairs are exactly the non-edges", set(cover) == non, g)
    for pair, ws in cover.items():
        for w in ws:
            path = w[1] if w[0] == "P" else w[2]
            ok = path_p(g, w[1], w[2]) if w[0] == "P" else path_q(g, w[1], w[2])
            check(f"A {name}: named path and chord", ok and {path[0], path[-1]} == set(pair), g)


def add(cover: dict, x: int, y: int, w: tuple) -> None:
    cover.setdefault(frozenset((x, y)), []).append(w)


def star(cover: dict, h: int, pp: list, two_paths: list) -> None:
    """The device (*): s s' a pendant triangle at h, a path h r y; for s y the path s s' h r y with chord s h."""
    for s, s2 in pp:
        for a, b in ((s, s2), (s2, s)):
            for r, y in two_paths:
                add(cover, a, y, ("P", (a, b, h, r, y), (b, h) if "(*) with the chord s' h" in MUT else (a, h)))
    for (s, s2), (t, t2) in combinations(pp, 2):
        for a, b in ((s, s2), (s2, s)):
            for c, d in ((t, t2), (t2, t)):
                add(cover, a, c, ("P", (a, b, h, d, c), (a, h)))


def part_a(nmax: int) -> None:
    def basics(g, name, edges):
        check(f"A {name}: house-saturated by the definition", saturated(g), g)
        check(f"A {name}: number of edges", ne(g, set(range(len(g)))) == edges, g)

    for n in range(5, nmax + 1, 2):                       # type T, the recipe of the paper with every choice
        for part in partitions3((n - 3) // 2):
            g = type_t(*part)
            basics(g, "type T", 3 * (n - 1) // 2)
            check("A type T: every edge lies in exactly one triangle", all(len(g[a] & g[b]) == 1 for a in range(n) for b in g[a]), g)
            for x in range(n):
                for y in range(n):
                    if x == y or y in g[x]:
                        continue
                    common = g[x] & g[y]
                    for h in common:
                        (x2,), (y2,) = g[x] & g[h], g[y] & g[h]
                        check("A type T: path x x' h y' y with chord x h", path_p(g, (x, x2, h, y2, y), (x, h)), g)
                    if not common:
                        ways = [(p, q) for p in g[x] for q in g[y] & g[p]]
                        check("A type T: a path x p q y exists", bool(ways), g)
                        for p, q in ways:
                            (x2,) = g[x] & g[p]
                            check("A type T: path x x' p q y with chord x p", path_p(g, (x, x2, p, q, y), (x, p)), g)
    for i in range(0, (nmax - 7) // 2 + 1):
        n = 7 + 2 * i
        g, pp = type_k(i)                                # h = 0, z_j = j, l_j = 3 + j
        basics(g, "type K", 9 + 3 * i)
        check("A type K: 9 + 3i = 3(n-1)/2", 2 * (9 + 3 * i) == 3 * (n - 1))
        cover = {}
        for a, b, c in permutations((1, 2, 3)):
            add(cover, 3 + a, 3 + b, ("P", (3 + a, a, 0, b, 3 + b), (a, b)))
            add(cover, 3 + a, b, ("P", (3 + a, a, 0, c, b), (a, b)))
            add(cover, 3 + a, 0, ("P", (3 + a, a, b, c, 0), (a, 0)))
        star(cover, 0, pp, [(a, 3 + a) for a in (1, 2, 3)] + [(b, a) for a, b in permutations((1, 2, 3), 2)])
        named_witnesses(g, cover, "type K")

        g, pp = type_b(i)                                # w, y, h, c, c', x1, x2 = 0..6
        basics(g, "type B", 9 + 3 * i)
        cover = {frozenset((0, 1)): [("Q", 2, (0, 5, 6, 1))],
                 frozenset((0, 6)): [("Q", 5, (0, 2, 1, 6))],
                 frozenset((1, 5)): [("Q", 6, (1, 2, 0, 5))]}
        for a, b, c in permutations((2, 3, 4)):
            add(cover, a, 5, ("Q", 0, (a, 1, 6, 5)))
            add(cover, a, 6, ("Q", 1, (a, 0, 5, 6)))
            add(cover, a, b, ("P", (a, 0, c, 1, b), (0, b)))
        star(cover, 2, pp, [(0, 3), (0, 4), (0, 5), (1, 6)])
        for s, s2 in pp:
            for a in (s, s2):
                add(cover, a, 0, ("P", (a, 2, 1, 3, 0), (2, 0)))
                add(cover, a, 1, ("P", (a, 2, 0, 3, 1), (2, 1)))
        named_witnesses(g, cover, "type B")
        seven = set(range(7))
        check("A type B: the block on seven vertices has no triangle",
              not any(g[a] & g[b] & seven for a in seven for b in g[a] & seven), g)
    for n in range(6, nmax + 2, 2):
        g, pp = graph_d(n)                               # h, g, r1, r2, r3, l = 0..5
        basics(g, "even n", (3 * n - 2) // 2)
        check("A even n: (3n-2)/2 = ceil(3(n-1)/2)", (3 * n - 2) // 2 == -((-3 * (n - 1)) // 2))
        cover = {frozenset((5, 0)): [("P", (5, 2, 1, 3, 0), (2, 0))],
                 frozenset((5, 1)): [("P", (5, 2, 0, 3, 1), (2, 1))]}
        for a, b, c in permutations((2, 3, 4)):
            add(cover, a, b, ("P", (a, 0, c, 1, b), (0, b)))
        for j in (3, 4):
            add(cover, 5, j, ("P", (5, 2, 0, 1, j), (2, 1)))
        star(cover, 0, pp, [(3, 1), (1, 2), (1, 3), (1, 4), (2, 5)])
        named_witnesses(g, cover, "even n")

    g = k4_leaves()
    basics(g, "K4 with four leaves", 10)
    cover = {}
    for a, b, c, d in permutations(range(4)):
        add(cover, 4 + a, 4 + b, ("P", (4 + a, a, c, b, 4 + b), (a, b)))
        add(cover, 4 + a, b, ("P", (4 + a, a, c, d, b), (a, b)))
    named_witnesses(g, cover, "K4 with four leaves")
    basics(build(5, [(i, (i + 1) % 5) for i in range(5)]), "C5", 5)

    g = graph_f()                                         # u, a, b, v1, v2, v3, v4 = 0..6
    basics(g, "F", 9)
    tri = [(a, b, c) for a, b, c in combinations(range(7), 3) if b in g[a] and c in g[a] and c in g[b]]
    check("A F: the only triangle is b v2 v3", tri == [(2, 4, 5)], g)
    auts = [p for p in permutations(range(7)) if all((p[b] in g[p[a]]) == (b in g[a]) for a, b in combinations(range(7), 2))]
    paths3 = [(2, 0), (4, 3), (5, 6)]                     # b-u-a, v2-v1-a, v3-v4-a
    images = {tuple(paths3.index((p[t], p[m])) for t, m in paths3) for p in auts if p[1] == 1}
    check("A F: the three paths to a are permuted in every way", len(images) == 6, g)
    non = {frozenset((x, y)) for x, y in combinations(range(7), 2) if y not in g[x]}
    orbits = {frozenset(frozenset(p[v] for v in e) for p in auts) for e in non}
    reps = [frozenset((0, 3)), frozenset((0, 4)), frozenset((1, 2))]
    check("A F: three classes of non-edges, with u v1, u v2, a b in different ones",
          len(orbits) == 3 and all(sum(r in o for o in orbits) == 1 for r in reps)
          and len({next(o for o in orbits if r in o) for r in reps}) == 3, g)
    check("A F: the three displayed paths", path_q(g, 1, (0, 2, 4, 3)) and path_q(g, 2, (0, 1, 3, 4)) and path_q(g, 0, (1, 3, 4, 2)), g)

    for n in range(7, min(nmax, 15) + 1, 2):              # the count of Theorem 1.2
        fam = theorem_b_graphs(n)
        distinct = all(not iso(a, b) for a, b in combinations(fam, 2))
        check("A Theorem 1.2: p(n) + 2 graphs (5 for n = 7), pairwise not isomorphic",
              distinct and len(fam) == len(partitions3((n - 3) // 2)) + 2 + (n == 7), fam[0])


# ---------------------------------------------------------------- Part B: abstract components

def classify(k, adj, typ, wn) -> str | None:
    """typ[x] = (upo, upw); wn[x] = the set of upper neighbours of x in W; adj[x] = neighbours in K."""
    order = sorted(range(k), key=lambda x: typ[x])
    types = [typ[x] for x in order]
    edges = sum(len(adj[x]) for x in range(k)) // 2
    if k == 1:
        return {(1, 1): "S1", (2, 0): "N1", (1, 2): "N2", (2, 1): "L1"}.get(types[0])
    if k == 2 and edges == 1:
        a, b = order
        if types == [(1, 0), (1, 0)]:
            return "S2"
        if types == [(1, 0), (1, 1)]:
            return "N3"
        if types == [(0, 2), (0, 2)] and len(wn[a] & wn[b]) == 1:
            return "N4"
        if types == [(1, 0), (2, 0)]:
            return "L2"
    if k == 3 and edges == 2:
        if types == [(1, 0)] * 3:
            return "N7"
        if types == [(0, 1), (0, 2), (1, 0)]:
            y, y2, x = order
            if adj[y] == {x, y2} and wn[y] <= wn[y2]:
                return "N5"
    if k == 4 and edges == 3 and types == [(0, 1), (0, 1), (1, 0), (1, 0)]:
        y, y2, x, x2 = order
        if y2 in adj[y] and wn[y] == wn[y2] and len(adj[x]) == len(adj[x2]) == 1 and adj[x] != adj[x2]:
            return "N6"
    return None


def abstract(top: int, kmax: int, want) -> Counter:
    """All component descriptions with twice the net at most `top`, up to isomorphism, by shape.

    A description is a connected graph K on k vertices, a number upo(x) >= 0 for each vertex, and the
    vertices of W above K, each given by its set of children in K.  Required, as in the proofs:
      every vertex has an upper neighbour and degree upo + upw + deg_K at least 2;
      a vertex with upo = 0 lies in a triangle with a w in W and a neighbour in K, and has degree >= 3.
    Twice the net is sum(2 upo + upw - 1) - 2 + 2 cyc + rep, formula (6.1), where rep adds (children - 1)
    over the w with at least two children ("shared" w).  Bound on k: a vertex in no shared w has
    upo >= 1, so 2 upo + upw - 1 >= 1; the shared w cover at most 2 rep vertices.  With c vertices that the
    caller requires to cost at least 3 (Claim 2: one vertex with upo >= 2, else c = 0) this gives
    k <= top + 2 + rep - 2 cyc - 2c and rep <= top + 2 - 3c, so k <= 6 for top = 1 and k <= 3 for Claim 2.
    """
    found: dict = {}
    for k in range(1, kmax + 1):
        pairs = list(combinations(range(k), 2))
        subsets = [frozenset(s) for r in range(2, k + 1) for s in combinations(range(k), r)]
        for m in range(k - 1, min(len(pairs), k - 1 + (top + 2) // 2) + 1):
            for es in combinations(pairs, m):
                adj = [set() for _ in range(k)]
                for a, b in es:
                    adj[a].add(b)
                    adj[b].add(a)
                if len(comps(adj, range(k))) != 1:
                    continue
                budget0 = top + 2 - 2 * (m - k + 1)

                def shared_sets(start: int, left: int, chosen: list):
                    yield list(chosen)
                    for i in range(start, len(subsets)):
                        if len(subsets[i]) - 1 <= left:
                            chosen.append(subsets[i])
                            yield from shared_sets(i, left - len(subsets[i]) + 1, chosen)
                            chosen.pop()

                for sh in shared_sets(0, budget0, []):
                    budget = budget0 - sum(len(s) - 1 for s in sh)
                    covered = set().union(*sh) if sh else set()
                    if k - len(covered) > budget:
                        continue
                    nsh = [sum(x in s for s in sh) for x in range(k)]

                    def fill(x: int, left: int, upo: list, priv: list):
                        if x == k:
                            yield list(upo), list(priv)
                            return
                        for o in range(0, (left + 1) // 2 + 1):
                            for p in range(0, left + 2):
                                upw = nsh[x] + p
                                cost = 2 * o + upw - 1
                                if o + upw < 1 or cost < 0 or cost > left or o + upw + len(adj[x]) < 2:
                                    continue
                                if o == 0 and not (o + upw + len(adj[x]) >= 3
                                                   and any(x in s and adj[x] & s for s in sh)):
                                    continue
                                yield from fill(x + 1, left - cost, upo + [o], priv + [p])

                    for upo, priv in fill(0, budget, [], []):
                        typ = [(upo[x], nsh[x] + priv[x]) for x in range(k)]
                        if not want(typ):
                            continue
                        twice = sum(2 * o + w - 1 for o, w in typ) - 2 + 2 * (m - k + 1) + sum(len(s) - 1 for s in sh)
                        form = min((tuple(sorted(tuple(sorted((q[a], q[b]))) for a, b in es)),
                                    tuple(sorted(tuple(sorted(q[v] for v in s)) for s in sh)),
                                    tuple(v for _, v in sorted((q[x], (upo[x], priv[x])) for x in range(k))))
                                   for q in permutations(range(k)))
                        wn = [{("s", i) for i, s in enumerate(sh) if x in s} | {("p", x, j) for j in range(priv[x])}
                              for x in range(k)]
                        found[(k, form)] = (twice, classify(k, adj, typ, wn))
    return Counter(found.values())


def part_b() -> None:
    got = abstract(1, 6, lambda typ: True)
    seen["B component descriptions with net <= 1/2, up to isomorphism"] = sum(got.values())
    expect = Counter({(0, "S1"): 1, (0, "S2"): 1, **{(1, f"N{i}"): 1 for i in range(1, 8)}})
    if "list of Lemma 6.3 without N5" in MUT:
        del expect[(1, "N5")]
    check("B Lemma 6.3: net <= 1/2 exactly for S1, S2 (net 0) and N1..N7 (net 1/2), one description each", got == expect)
    got = Counter({key: c for key, c in abstract(2, 3, lambda typ: any(o >= 2 for o, _ in typ)).items() if key[0] == 2})
    check("B Claim 2 of Section 7: net 1 with a vertex of upo >= 2 exactly for L1, L2", got == Counter({(2, "L1"): 1, (2, "L2"): 1}))


# ---------------------------------------------------------------- Part C: the lemmas on graphs

def layers(g, u):
    v1 = set(g[u])
    v2 = set().union(*(g[v] for v in v1)) - v1 - {u}
    v3 = (set().union(*(g[v] for v in v2)) if v2 else set()) - v2 - v1 - {u}
    return v1, v2, v3


def general(g, s2: int) -> None:
    n = len(g)
    check("C 2.3: connected", len(comps(g, range(n))) == 1, g)
    for x in range(n):
        for y in range(x + 1, n):
            if y in g[x]:
                continue
            check("C 2.1: (P) or (Q) holds for every non-edge", holds_p(g, x, y) or holds_q(g, x, y), g)
            if not g[x] & g[y]:
                check("C 2.3: a path x p q y with an edge in a triangle",
                      any((g[x] & g[p]) or (g[p] & g[q]) or (g[q] & g[y]) for p in g[x] for q in g[y] & g[p]), g)
    for u in range(n):
        v1, v2, v3 = layers(g, u)
        check("C 2.3: distance at most 3", len(v1) + len(v2) + len(v3) + 1 == n, g)
        twice = sum(2 * len(g[x] & lo) + len(g[x] & own) - 3 for lo, own in (({u}, v1), (v1, v2), (v2, v3)) for x in own)
        check("C (2.1): sigma(G) = e(G) - 3(n-1)/2 for every u", twice == s2, g)
        if any(g[u] & g[v] for v in g[u]):
            continue
        for x in v3:                                      # Lemma 2.4, for every u with no edge in a triangle
            alpha = any(g[z] & g[y] & v1 for z in g[x] & v2 for y in g[z] & v2)
            beta = any(g[x] & g[z] for z in g[x] & v2)
            check("C 2.4: (alpha) or (beta)", alpha or beta, g)


def case1(g, s2: int) -> None:
    n = len(g)
    leaves = [v for v in range(n) if len(g[v]) == 1]
    nb = {x: next(iter(g[x])) for x in leaves}
    check("C 4.1", len(set(nb.values())) == len(leaves) <= 4 and all(nb[b] in g[nb[a]] for a, b in combinations(leaves, 2)), g)
    for x in leaves:                                      # Lemma 4.2, for every leaf
        v = nb[x]
        for c in comps(g, g[v] - {x}):
            shape = (len(c), ne(g, c))
            check("C 4.2: K2 or K3", shape in ((2, 1), (3, 3)), g)
            if shape == (2, 1):
                y, z = c
                check("C 4.2: a common neighbour other than v", bool((g[y] & g[z]) - {v}), g)
    four = n == 8 and len(leaves) == 4 and ne(g, set(range(n))) == 10
    check("C 4.5: sigma >= 0 or K4 with four leaves", s2 >= 0 or four, g)
    if s2 == 0:
        check("C 4.6: sigma = 0 gives type K", is_k(g), g)
    for u in leaves:
        a = nb[u]
        v1, v2, v3 = layers(g, u)
        up = {x: g[x] & v2 for x in v3}
        check("C Case 1: up = 1 on V2", all(g[x] & v1 == {a} for x in v2) and not g[a] & v1, g)
        for w in v2:
            check("C (4.1): a 4-cycle a y z w", any((g[y] & g[w]) - {a} for y in v2 - {w}), g)
        c2 = comps(g, v2)
        m3 = sum(len(c) == 3 for c in c2)
        lv = {x for x in v3 if len(g[x]) == 1}
        kk = comps(g, v3)
        rest = 0
        for k in kk:
            sk = sum(2 * len(up[x]) + len(g[x] & v3) - 3 for x in k)
            check("C (2.2)", sk == sum(2 * len(up[x]) - 1 for x in k) - 2 + 2 * (ne(g, k) - len(k) + 1), g)
            if k <= lv:
                check("C Case 1: a leaf has sigma -1/2", sk == -1, g)
                continue
            rest += sk
            two = any(len(up[x]) >= 2 for x in k)
            if len(k) == 1:
                check("C Case 1: one vertex, not a leaf: sigma = up - 3/2 >= 1/2", sk >= 1, g)
            elif "sigma(K) >= 1 for every K with two vertices" in MUT:
                check("C Case 1: sigma(K) >= |K|/2 - 1, and >= 1 with two upper neighbours", sk >= 2, g)
            else:
                check("C Case 1: sigma(K) >= |K|/2 - 1, and >= 1 with two upper neighbours", sk >= len(k) - 2 and (sk >= 2 or not two), g)
        hold = {nb[x] for x in lv}
        check("C 4.3", len(hold) == len(lv) and (not lv or any(hold <= c and len(c) == 3 for c in c2)), g)
        check("C (4.2)", s2 == -1 + 3 * m3 - len(lv) + rest and len(lv) <= 3 and rest >= 0 and (not lv or m3 >= 1), g)
        if any(len(c) == 2 for c in c2):
            check("C Case 1: a component K2 gives R >= 1/2", rest >= 1, g)
        if len(c2) == 1 and m3 == 1:                      # Lemma 4.4
            for z in hold:
                for x in (g[z] & v3) - lv:
                    k = next(k for k in kk if x in k)
                    check("C 4.4: one upper neighbour, component not K2", up[x] == {z} and len(k) != 2, g)
                    tri = (len(k), ne(g, k)) == (3, 3)
                    if hold == v2:
                        check("C 4.4: K3 when each z has a leaf", tri, g)
                    else:
                        seen["C 4.4, fewer than three leaves: the component is a K3"] += tri
                        seen["C 4.4, fewer than three leaves: the component is not a K3"] += not tri
        if s2 == 0:
            check("C 4.6, steps: no component K2, m3 = 1, lambda = 2, R = 0",
                  all(len(c) == 3 for c in c2) and m3 == 1 and len(lv) == 2 and rest == 0, g)


def case2(g, s2: int) -> None:
    n = len(g)
    roots = [v for v in range(n) if len(g[v]) == 2 and len({a for a in g[v] if g[v] & g[a]}) == 2]
    check("C 5.8: sigma >= 0", s2 >= 0, g)
    if s2 == 0:
        check("C 5.9: sigma = 0 gives type T or B(i) with i >= 1", is_t(g) or is_b(g, 1), g)
    hyp56 = False
    for u in roots:
        a, b = sorted(g[u])
        v1, v2, v3 = layers(g, u)
        par = {x: frozenset(g[x] & v1) for x in v2}
        ma = {x for x in v2 if len(par[x]) == 2}
        sa, sb = {x for x in v2 if par[x] == {a}}, {x for x in v2 if par[x] == {b}}
        up = {x: g[x] & v2 for x in v3}
        check("C 5.1", not any(g[y] & (sa | ma) for y in sb | ma), g)
        check("C 5.2: |M| != 1", len(ma) != 1, g)
        check("C 5.2, first step: a child of a vertex of M has one upper neighbour", all(up[t] == {m} for m in ma for t in g[m] & v3), g)
        w = {x for x in v2 if len(par[x]) == 1 and not g[x] & v2}
        big = {x for x in v3 if len(up[x]) >= 2}
        small = v3 - big
        check("C Case 2: a small vertex has lev >= 1", all(g[x] & v3 for x in small), g)
        beta = {x: len(g[x] & big) for x in w}
        check("C 5.3", all(beta[x] >= 1 for x in w), g)
        if not ma:
            for x in w:
                other = "5.4 with the other side" in MUT
                check("C 5.4", any((par[y] == par[x]) != other for c in g[x] & v3 for y in up[c] - {x}), g)
        eps = {c: 2 * len(up[c] - w) + len(up[c] & w) + len(g[c] & v3) - 3 for c in big}
        links = {c for c in big if up[c] <= w and len(up[c]) == 2 and not g[c] & v3}
        check("C Case 2: epsilon >= 0 except for links, where it is -1", all((eps[c] == -1) if c in links else eps[c] >= 0 for c in big), g)
        m, e = len(links), sum(eps[c] for c in big - links)
        r = len(ma) + sum(len(g[x] & v2) - 1 for x in v2 - w - ma) + sum(len(g[x] & v3) - 1 for x in small)
        check("C (5.1)", s2 == r + e + sum(beta[x] - 1 for x in w) - m and r >= len(ma) and e >= 0, g)
        wp = set().union(*(up[c] for c in links)) if links else set()
        i = sum(len((g[x] & big) - links) for x in wp) + sum(beta[x] - 1 for x in w - wp)
        check("C (5.2)", s2 == r + e + i + m - len(wp) and i >= 0 and len(wp) <= m + 1, g)
        check("C Case 2: two links have a common neighbour", all(up[c] & up[d] for c, d in combinations(links, 2)), g)
        if len(wp) == m + 1:
            check("C Case 2: |W_P| = m + 1 only for a star without repeated edges",
                  m >= 1 and len({frozenset(up[c]) for c in links}) == m and bool(set.intersection(*(up[c] for c in links))), g)
        check("C 5.5: sigma <= 0 gives M empty", s2 > 0 or not ma, g)
        for c, d in combinations(links, 2):
            if up[c] != up[d]:
                hyp56 = True
                for x in up[c] ^ up[d]:
                    check("C 5.6", bool((g[x] & big) - links), g)
        if not ma:
            for c in links:
                check("C 5.7", any((g[x] & big) - {c} for x in up[c]), g)
        if s2 == 0:
            check("C 5.9, steps: |W_P| = m, R = E = I = 0, m is 0 or 2, W = W_P",
                  len(wp) == m and r == e == i == 0 and m in (0, 2) and w == wp, g)
    seen["C graphs with two links with different neighbourhoods (hypothesis of 5.6)"] += hyp56
    if hyp56:
        seen[f"C   of these with n = {n}"] += 1


SHAPE_NET = {"S1": 0, "S2": 0, "L1": 2, "L2": 2, **{f"N{i}": 1 for i in range(1, 8)}}


def case3(g, s2: int) -> None:
    n = len(g)
    cycle5 = n == 5 and all(len(x) == 2 for x in g)
    if s2 == 0:
        check("C 7.1: sigma = 0 gives B(0) or F", n == 7 and (iso(g, type_b(0)[0]) or iso(g, graph_f())), g)
    for u in (v for v in range(n) if len(g[v]) == 2):
        a, b = sorted(g[u])
        v1, v2, v3 = layers(g, u)
        par = {x: frozenset(g[x] & v1) for x in v2}
        ma = {x for x in v2 if len(par[x]) == 2}
        sa, sb = {x for x in v2 if par[x] == {a}}, {x for x in v2 if par[x] == {b}}
        w = {x for x in v2 if len(par[x]) == 1 and not g[x] & v2}
        up = {x: g[x] & v2 for x in v3}
        sup = {x for x in sa | sb if any(par[y] == par[x] for y in g[x] & v2)}
        check("C Case 3: a, b not adjacent", b not in g[a], g)
        check("C 6.1: a vertex of M has no neighbour in V2", not any(g[x] & v2 for x in ma), g)
        check("C 6.1: |M| != 1", len(ma) != 1, g)
        for x in v3:
            alpha = any(g[z] & g[y] & v1 for z in up[x] for y in g[z] & v2)
            check("C (alpha) holds exactly when an upper neighbour is supported", alpha == bool(up[x] & sup), g)
        kk = comps(g, v3)
        net, shape = [], []
        for k in kk:
            held = {x for x in w if g[x] & k}
            direct = sum(2 * len(up[x]) + len(g[x] & v3) - 3 for x in k) - len(held)        # twice net, definition
            rep = sum(len(g[x] & k) - 1 for x in held)
            typ = {x: (len(up[x] - w), len(up[x] & w)) for x in k}
            check("C (6.1)", direct == sum(2 * o + p - 1 for o, p in typ.values()) - 2 + 2 * (ne(g, k) - len(k) + 1) + rep, g)
            for x in k:
                if typ[x][0] == 0:
                    check("C 6.2", any(g[x] & g[z] & k for z in up[x]) and len(g[x]) >= 3 and rep >= 1, g)
            order = sorted(k)
            idx = {x: j for j, x in enumerate(order)}
            sh = classify(len(k), [{idx[y] for y in g[x] & k} for x in order], [typ[x] for x in order], [up[x] & w for x in order])
            ok = direct >= 0 and (direct > 1 or (sh is not None and SHAPE_NET[sh] == direct)) and (sh is None or SHAPE_NET[sh] == direct)
            check("C 6.3: net >= 0; net 0 only S1, S2; net 1/2 only N1..N7", ok, g)
            if direct == 2 and any(o >= 2 for o, _ in typ.values()):
                check("C Claim 2 of Section 7: L1 or L2", sh in ("L1", "L2"), g)
            if direct <= 1:
                seen[f"C components {sh}, M {'empty' if not ma else 'not empty'}"] += 1
            net.append(direct)
            shape.append(sh)
        tau = {x: sum(bool(g[x] & k) for k in kk) for x in w}
        e2 = sum(2 * len(par[x]) + len(g[x] & v2) - 3 for x in v2 - w) + sum(net)                 # twice E
        check("C (6.2)", all(t >= 1 for t in tau.values()) and s2 == -2 + e2 + sum(t - 1 for t in tau.values()), g)
        check("C 6.7: E >= 1 unless G is the 5-cycle", e2 >= (3 if "6.7 with E >= 3/2" in MUT else 2) or cycle5, g)
        if ma:
            if s2 == 0:
                check("C 7.1, M not empty: |M| = 2, E = 1, V2 = M and one cross pair, V3 empty",
                      len(ma) == 2 and e2 == 2 and len(v2) == 4 and not v3 and len(sa) == len(sb) == 1 and bool(g[next(iter(sa))] & sb), g)
            continue
        check("C 6.4", any(g[x] & sb for x in sa), g)
        for x in v3:
            for z, z2 in permutations(up[x], 2):
                if par[z] == par[z2]:
                    (p,) = par[z]
                    check("C 6.5(a)", not any(v in g[x] or v in g[p] for v in g[z] - {z2}), g)
        for x in w:
            check("C 6.5(b)", any(par[y] == par[x] for c in g[x] & v3 for y in up[c] - {x}), g)
        c2 = comps(g, v2)
        pairs1 = [c for c in c2 if len(c) == 2 and len({par[x] for x in c}) == 1]
        for c in pairs1:
            v, y = c
            t = g[v] & g[y] & v3
            check("C 6.5(c)", bool(t) and all(len(g[x]) >= 3 for x in t), g)
        for k, sh, d in zip(kk, shape, net):
            if sh == "S1":
                (x,) = k
                check("C 6.6(a)", len({par[z] for z in up[x]}) == 2, g)
            if sh == "S2":
                x, x2 = k
                (z,), (z2,) = up[x], up[x2]
                check("C 6.6(b)", z != z2 and z in sup and z2 in sup and not (z2 in g[z] and par[z] == par[z2]), g)
            if sh in ("N3", "N4", "N5", "N6"):
                seen["C components N3..N6 with M empty (hypothesis of 6.6(e))"] += 1
                check("C 6.6(e)", any(g[x] & k and g[x] & (v3 - k) for x in w), g)
        for x in w:
            check("C 6.6(c)", any(d >= 1 and g[x] & k for k, d in zip(kk, net)), g)
        if all(d <= 1 for d in net):
            check("C 6.6(d)", not pairs1, g)
        cw = comps(g, v2 - w)
        xs = sum(len(g[x] & v2) - 1 for x in v2 - w)
        check("C Case 3, M empty: E = X/2 + sum of nets, components of G[V2 - W] have two or more vertices",
              e2 == xs + sum(net) and all(len(c) >= 2 for c in cw), g)
        if s2 == 0:
            ok = e2 == 2 and all(t == 1 for t in tau.values()) and xs in (0, 1, 2)
            ok = ok and all(sh in ("N1", "N2", "N7") for sh, d in zip(shape, net) if d == 1)
            check("C 7.1, steps: E = 1, tau = 1, X in {0, 1, 2}, (7.2)", ok, g)
            check("C 7.1: with M empty only X = 2 occurs", xs == 2, g)


def part_c(graphs: list, complete: bool) -> None:
    by_n: dict[int, list] = {}
    for g in graphs:
        by_n.setdefault(len(g), []).append(g)
    for n, gs in sorted(by_n.items()):
        fam = theorem_b_graphs(n) if n >= 7 and n % 2 else ()
        for g in gs:
            deg = [len(x) for x in g]
            s2 = sum(deg) - 3 * (n - 1)
            general(g, s2)
            exception = (n == 5 and all(d == 2 for d in deg)) or (n == 8 and sum(deg) == 20 and deg.count(1) == 4)
            check("C Theorem 1.1: e >= 3(n-1)/2 with the two exceptions", s2 >= 0 or exception, g)
            if s2 == 0 and n >= 7:
                check("C Theorem 1.2: sigma = 0 only for the listed graphs", any(iso(g, h) for h in fam), g)
            if min(deg) == 1:
                case1(g, s2)
            elif min(deg) == 2 and any(deg[v] == 2 and any(g[v] & g[a] for a in g[v]) for v in range(n)):
                case2(g, s2)
            elif min(deg) == 2:
                case3(g, s2)
            else:
                check("C minimum degree 3: sigma > 0", s2 > 0, g)
        if complete:
            low = min(sum(len(x) for x in g) // 2 for g in gs)
            ext = [g for g in gs if sum(len(x) for x in g) // 2 == low]
            seen[f"C n = {n}: graphs {len(gs)}, least number of edges {low}, extremal graphs {len(ext)}"] = 1
            if n >= 7 and n % 2:
                check("C Theorem 1.2: every listed graph occurs", all(any(iso(g, h) for g in ext) for h in fam) and len(ext) == len(fam), gs[0])


# ---------------------------------------------------------------- input and main

def read(path: str) -> list:
    out = []
    for line in open(path):
        f = line.split()
        if f and f[0] == "S" and int(f[1]) >= 5:
            g = build(int(f[1]), [tuple(int(v) for v in p.split("-")) for p in f[3:]])
            assert ne(g, set(range(len(g)))) == int(f[2])
            out.append(g)
    return out


def built_here(nmax: int) -> list:
    out = [build(5, [(i, (i + 1) % 5) for i in range(5)]), k4_leaves(), type_t(1, 0, 0)]
    for n in range(7, nmax + 1, 2):
        out += theorem_b_graphs(n)
    for n in range(6, nmax + 1, 2):
        out.append(graph_d(n)[0])
    return out


def run(files: list[str], more: bool) -> None:
    part_a(25 if more else 15)
    part_b()
    graphs = [g for path in files for g in read(path)]
    if files:
        check("C input: every graph read is house-saturated by the definition", all(saturated(g) for g in graphs))
        check("C input: no two graphs read are equal", len({tuple(tuple(sorted(x)) for x in g) for g in graphs}) == len(graphs))
    part_c(graphs or built_here(15), bool(files))


def main() -> int:
    global QUIET
    args = sys.argv[1:]
    files = [a for a in args if not a.startswith("--")]
    if "--self-test" in args:
        QUIET = True
        missed = 0
        graphs = [g for path in files for g in read(path)] + built_here(15)
        for name in ("(*) with the chord s' h", "list of Lemma 6.3 without N5", "sigma(K) >= 1 for every K with two vertices",
                     "5.4 with the other side", "6.7 with E >= 3/2"):
            MUT.clear()
            MUT.add(name)
            tally.clear()
            seen.clear()
            part_a(9) if name.startswith("(*)") else part_b() if name.startswith("list") else part_c(graphs, False)
            bad = sum(t[1] for t in tally.values())
            missed += bad == 0
            print(f"self-test: {name}: {'noticed' if bad else 'NOT NOTICED'} ({bad} failures)")
        return 1 if missed else 0
    run(files, "--more" in args)
    for name in sorted(tally):
        print(f"{tally[name][0]:9d} tests, {tally[name][1]} wrong: {name}")
    for name in sorted(seen):
        print(f"{seen[name]:9d}  {name}")
    bad = sum(t[1] for t in tally.values())
    print("RESULT:", "no statement failed" if not bad else f"{bad} failures")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
