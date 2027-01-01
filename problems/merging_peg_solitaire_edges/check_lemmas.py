"""Test the steps of PROOF.md on small and random cases, from the definitions, and go through its finite lists of inequalities.

    uv run python problems/merging_peg_solitaire_edges/check_lemmas.py               # some seconds
    uv run python problems/merging_peg_solitaire_edges/check_lemmas.py --self-test   # wrong variants must be noticed

Graphs are lists of bit masks. The proof of Lemma 3 is by contradiction, so no graph satisfies all its assumptions. The steps that build a pair are
tested on random graphs that satisfy what the step uses, and Lemma 3 itself on random graphs made to have few legal pairs.
"""

from __future__ import annotations

import random
import sys
from itertools import combinations, combinations_with_replacement, product
from math import comb

Graph = list[int]


class Wrong(Exception):
    """A statement of PROOF.md fails on a case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


def bits(mask: int) -> list[int]:
    return [v for v in range(mask.bit_length()) if mask >> v & 1]


def f(n: int) -> int:
    return comb(n - 6, 2) + 7


def flip(g: Graph, i: int, j: int) -> None:
    g[i] ^= 1 << j
    g[j] ^= 1 << i


def graph(n: int, edges: list[tuple[int, int]]) -> Graph:
    g = [0] * n
    for i, j in edges:
        flip(g, i, j)
    return g


def size(g: Graph) -> int:
    return sum(row.bit_count() for row in g) // 2


def reach(g: Graph, start: int, allowed: int) -> int:
    seen, last = 1 << start, 1 << start
    while last:
        new = 0
        for v in bits(last):
            new |= g[v]
        last = new & allowed & ~seen
        seen |= last
    return seen


def pieces(g: Graph, allowed: int) -> list[int]:
    out = []
    while allowed:
        piece = reach(g, (allowed & -allowed).bit_length() - 1, allowed)
        out.append(piece)
        allowed &= ~piece
    return out


def everything(g: Graph) -> int:
    return (1 << len(g)) - 1


def joined(g: Graph, out: int = 0) -> bool:
    """Is G without the vertices in `out` connected?"""
    return len(pieces(g, everything(g) & ~out)) <= 1


def cuts(g: Graph) -> list[int]:
    return [v for v in range(len(g)) if not joined(g, 1 << v)]


def without(g: Graph, out: int) -> tuple[Graph, list[int]]:
    keep = [v for v in range(len(g)) if not out >> v & 1]
    return [sum(1 << i for i, w in enumerate(keep) if g[v] >> w & 1) for v in keep], keep


def colouring(g: Graph, y: int) -> tuple[int, int] | None:
    """The classes (that of y first) if the connected graph g is bipartite."""
    a, b = 1 << y, 0
    while True:
        new_a, new_b = a, b
        for v in bits(a):
            new_b |= g[v]
        for v in bits(b):
            new_a |= g[v]
        if new_a & new_b:
            return None
        if (new_a, new_b) == (a, b):
            return a, b
        a, b = new_a, new_b


def excluded(g: Graph, y: int, modulus: int = 3) -> bool:
    classes = colouring(g, y)
    return classes is not None and (classes[0].bit_count() - 1 - classes[1].bit_count()) % modulus == 0


def good_start(g: Graph, y: int) -> bool:
    full = everything(g)
    seen, todo = {full ^ (1 << y)}, [full ^ (1 << y)]
    while todo:
        pegs = todo.pop()
        if pegs.bit_count() == 1:
            return True
        for hole in bits(full & ~pegs):
            for x, z in combinations(bits(g[hole] & pegs), 2):
                new = pegs ^ (1 << x) ^ (1 << z) ^ (1 << hole)
                if new not in seen:
                    seen.add(new)
                    todo.append(new)
    return False


def random_tree(rng: random.Random, n: int, star: int = 0) -> Graph:
    """A random tree; the vertices 1, ..., star are neighbours of 0."""
    return graph(n, [(0 if v <= star else rng.randrange(v), v) for v in range(1, n)])


def random_graph(rng: random.Random, n: int, m: int, star: int = 0) -> Graph:
    g = random_tree(rng, n, star)
    rest = [(i, j) for i, j in combinations(range(n), 2) if not g[i] >> j & 1]
    for i, j in rng.sample(rest, m - n + 1):
        flip(g, i, j)
    return g


def missed(g: Graph, v: int) -> int:
    return len(g) - 1 - g[v].bit_count()


def total(g: Graph, x: int, p: int) -> int:
    return missed(g, x) + missed(g, p) + (g[x] >> p & 1)


def first_rule(g: Graph, y: int, x: int, p: int) -> bool:
    """(L1)"""
    near = g[y]
    return bool(g[p] & near & ~(1 << x)) or bool(near >> p & 1 and g[x] & near & ~(1 << p))


class Parts:
    """The sets of section 4 for a graph and a vertex y."""

    def __init__(self, g: Graph, y: int) -> None:
        self.near = g[y]
        self.far = everything(g) & ~g[y] & ~(1 << y)
        self.second = sum(1 << v for v in bits(self.far) if g[v] & self.near)
        self.last = self.far & ~self.second
        self.components = pieces(g, self.far)
        self.thin = [j for j in self.components if self.neighbours(g, j).bit_count() <= 2]

    def neighbours(self, g: Graph, j: int) -> int:
        out = 0
        for v in bits(j):
            out |= g[v]
        return out & self.near


def missing(g: Graph, one: int, two: int) -> int:
    """The number of pairs between two sets (or inside one set) that are not joined."""
    if one == two:
        return sum(not g[i] >> j & 1 for i, j in combinations(bits(one), 2))
    return sum(not g[i] >> j & 1 for i in bits(one) for j in bits(two))


# --- section 1 ---


def check_play(rng: random.Random, wrong: str) -> None:
    modulus = 3 if wrong != "modulo 2" else 2
    used = barred = 0
    for _ in range(600):
        n = rng.randrange(5, 9)
        g = random_graph(rng, n, rng.randrange(n - 1, min(2 * n, comb(n, 2)) + 1))
        if rng.random() < 0.5:  # a bipartite graph
            side = [rng.randrange(2) for _ in range(n)]
            h = [sum(1 << w for w in bits(g[v]) if side[v] != side[w]) for v in range(n)]
            g = h if joined(h) else g
        good = [good_start(g, y) for y in range(n)]
        for y in range(n):
            if excluded(g, y, modulus):
                barred += 1
                need(not good[y], f"{g}: the excluded start {y} is good")
            for x, u in [(x, u) for x in bits(g[y]) for u in bits(g[y]) if x != u]:
                for p in range(n) if wrong == "p anywhere" else bits(g[u]):
                    if p in (x, u, y) or good[y]:
                        continue
                    h, keep = without(g, 1 << x | 1 << p)
                    used += 1
                    need(not good_start(h, keep.index(y)), f"{g}: Return rule with y = {y}, x = {x}, u = {u}, p = {p}")
    need(used > 100 and barred > 50, "too few cases")


def check_cuts(rng: random.Random, wrong: str) -> None:
    less = wrong == "one edge less"
    for n in range(2, 6):
        for mask in range(1 << comb(n, 2)):
            g = graph(n, [e for i, e in enumerate(combinations(range(n), 2)) if mask >> i & 1])
            if joined(g):
                need(all(size(g) <= comb(n - k, 2) + k - less for k in range(len(cuts(g)) + 1)), f"{g}: too many edges for its cut vertices")
    for n in range(14, 60):
        need(max(comb(n - k, 2) + k for k in range(6, n - 1)) < f(n), f"n = {n}: six cut vertices are possible")


# --- section 2 ---


def check_tail(wrong: str) -> None:
    """The search of section 2. The vertices of T are w1, w2, w3, w4, a, b = 0, ..., 5; K is full (2), active (1) or empty (0)."""
    near = graph(6, [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5)] if wrong != "leaf at w3" else [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5)])
    starts = [(63, 1)] + [(63 ^ (1 << c), 2) for c in range(6)]
    most = 0
    for start in starts:
        seen, todo = {start}, [start]
        while todo:
            pegs, k = todo.pop()
            new = []
            for y in bits(63 & ~pegs):
                new += [(pegs ^ 1 << y ^ 1 << x ^ 1 << z, k) for x, z in combinations(bits(near[y] & pegs), 2)]
            if k and pegs >> 1 & 1 and not pegs & 1:
                new += [(pegs ^ 3, 1), (pegs ^ 3, 0)]
            if k == 1 and pegs & 1:
                new.append((pegs ^ 1, 1))
            for record in new:
                if record not in seen:
                    seen.add(record)
                    todo.append(record)
        need(not any((pegs == 0 and k == 1) or (pegs.bit_count() == 1 and k == 0) for pegs, k in seen), f"the start {start} can end with one peg")
        need(all(pegs or k != 2 for pegs, k in seen), "T is empty while K is full")
        most = max(most, len(seen))
    need(most == 18, f"the largest search has {most} records")


# --- section 3 ---


def name(g: Graph, fixed: int) -> tuple[int, ...]:
    """The least form of a small graph under all orders of its vertices that keep vertex 0 if fixed = 1."""

    def orders(done: list[int], rest: list[int]) -> list[list[int]]:
        return [done] if not rest else [o for i, v in enumerate(rest) for o in orders([*done, v], rest[:i] + rest[i + 1 :])]

    n = len(g)
    return min(tuple(sum(1 << i for i in range(n) if g[o[j]] >> o[i] & 1) for j in range(n)) for o in orders([0] * fixed, list(range(fixed, n))))


def check_growth(wrong: str) -> None:
    """Lemma 1 for all connected graphs with 4 and 5 vertices: the grown lists are the lists that a search through all graphs gives."""
    for n in (4, 5):
        pairs = list(combinations(range(n), 2))
        graphs = [graph(n, [e for i, e in enumerate(pairs) if mask >> i & 1]) for mask in range(1 << len(pairs))]
        graphs = [g for g in graphs if joined(g)]
        for mode in (0, 1, 2):  # as in growth.cpp

            def wanted(g: Graph, mode: int = mode) -> bool:
                if mode == 2:
                    return not any(good_start(g, y) for y in range(len(g)))
                return (colouring(g, 0) is None) == (mode == 0) and not excluded(g, 0) and not good_start(g, 0)

            all_of_them = {name(g, mode != 2) for g in graphs if wanted(g)}
            trees = [g for g in graphs if size(g) == n - 1]
            if mode == 0:
                level = []
                for g in trees:
                    side, _ = colouring(g, 0) or (0, 0)
                    for i, j in pairs:
                        if not g[i] >> j & 1 and (side >> i & 1) == (side >> j & 1) and i:
                            level.append(graph(n, [*[(a, b) for a, b in pairs if g[a] >> b & 1], (i, j)]))
            else:
                level = trees
            grown: set[tuple[int, ...]] = set()
            level = [g for g in level if wanted(g)]
            while level:
                names = {name(g, mode != 2) for g in level}
                grown |= names
                level = []
                for h in names:
                    for i, j in pairs:
                        if not h[i] >> j & 1 and (mode == 2 or i) and wrong != "trees only":
                            g = list(h)
                            flip(g, i, j)
                            if wanted(g):
                                level.append(g)
            need(grown == all_of_them, f"n = {n}, mode {mode}: {len(grown)} grown, {len(all_of_them)} in all")


# --- section 4 ---


def shaped(rng: random.Random, n: int, mu: int) -> Graph:
    """A connected graph with f(n) edges in which y = 0 misses mu vertices, often with thin components and vertices far from y."""
    near, far = list(range(1, n - mu)), list(range(n - mu, n))
    while True:
        g = graph(n, [(0, x) for x in near])
        todo = far[:]
        rng.shuffle(todo)
        while todo:
            k = min(len(todo), rng.choice([1, 2, 2, 3, 3, 4, 7]))
            part, todo = todo[:k], todo[k:]
            for i in range(1, k):
                flip(g, part[i], part[rng.randrange(i)])
            for x in rng.sample(near, rng.choice([1, 1, 2, 2, 3, len(near)])):
                flip(g, part[0], x)
        style = rng.randrange(3)
        choices = [(i, j) for i, j in combinations(range(1, n), 2) if not g[i] >> j & 1]
        if style:  # first pairs inside N, or first pairs between the far vertices that are no cut vertices and everything else
            now = cuts(g)
            choices = [e for e in choices if not set(e) & set(now)] if style == 2 else [e for e in choices if e[1] < n - mu]
        rng.shuffle(choices)
        need(size(g) <= f(n), "too many edges to begin with")
        for i, j in choices:
            if size(g) == f(n):
                break
            flip(g, i, j)
        rest = [(i, j) for i, j in combinations(range(1, n), 2) if not g[i] >> j & 1]
        rng.shuffle(rest)
        while size(g) < f(n):
            flip(g, *rest.pop())
        return g


def g_of(mu: int) -> int:
    return comb(6 - mu, 2) if mu <= 6 else comb(mu - 5, 2)


def check_counting(g: Graph, wrong: str) -> None:
    n = len(g)
    s = Parts(g, 0)
    r, mu, tau = s.near.bit_count(), s.far.bit_count(), s.last.bit_count()
    alpha, beta = missing(g, s.near, s.near), missing(g, s.near, s.second)
    inside = size(without(g, everything(g) & ~s.far)[0])
    right = r * (6 - tau) - 7 - g_of(mu) + inside + (wrong == "one more in (1)")
    need(alpha + beta == right, f"{g}: (1) says {right}, found {alpha + beta}")
    for x in bits(s.near):
        d = sum(not g[x] >> v & 1 for v in bits((s.near | s.second) & ~(1 << x)))
        need(missed(g, x) == tau + d, f"{g}: miss({x})")
        for p in range(1, n):
            if p != x:
                h = size(without(g, 1 << x | 1 << p)[0])
                need(h == f(n - 2) + total(g, x, p) - 13, f"{g}: edges without {x} and {p}")


def check_sets(g: Graph) -> tuple[int, int]:
    """Step (B): the pair that is built if a thin component has a vertex of D2 that is no cut vertex, the sets K_c, and the sets U and N*."""
    n, s, cut = len(g), Parts(g, 0), cuts(g)
    need(len(cut) <= 5, f"{g}: more than 5 cut vertices")
    built = kept = 0
    for j in s.thin:
        free = [x for x in bits(s.near & ~s.neighbours(g, j)) if x not in cut]
        need(bool(free), f"{g}: no x for the thin component {j}")
        for p in bits(j & s.second):
            if p not in cut:
                for x in free:
                    built += 1
                    need(first_rule(g, 0, x, p) and joined(g, 1 << x | 1 << p) and total(g, x, p) >= n - 2, f"{g}: ({x}, {p}) in step (B)")
    behind = {c: everything(g) & ~(1 << c) & ~reach(g, 0, everything(g) & ~(1 << c)) for c in bits(s.second) if c in cut}
    for c, k in behind.items():
        need(k != 0 and k & ~s.last == 0, f"{g}: K_c is not a part of T")
        need(all(g[v] & ~k & ~(1 << c) == 0 for v in bits(k)), f"{g}: K_c has other neighbours")
        need(all(k & l == 0 for d, l in behind.items() if d != c), f"{g}: two sets K_c meet")
    first = 0
    for j in s.thin:
        first |= s.neighbours(g, j) & -s.neighbours(g, j)
    for x, w in combinations(bits(s.near & ~first), 2):
        kept += 1
        need(joined(g, 1 << x | 1 << w), f"{g}: a pair in N* that cuts the graph")
    return built, kept


def check_blocked(g: Graph, w_set: int, wrong: str) -> int:
    """The sets J_w of step (C2b) for a vertex p of D2 that is no cut vertex and for which every w in w_set fails (L1) or (L2)."""
    s, cut, seen = Parts(g, 0), cuts(g), 0
    for p in bits(s.second):
        if p in cut and wrong != "p a cut vertex":
            continue
        sets = []
        for w in bits(w_set):
            if first_rule(g, 0, w, p) and joined(g, 1 << w | 1 << p):
                continue
            if g[p] & s.near == 1 << w:
                sets.append(1 << p)
            else:
                sets.append(next(c for c in pieces(g, everything(g) & ~(1 << w | 1 << p)) if not c & 1))
                need(bool(g[w] & sets[-1]), f"{g}: J_w has no neighbour w = {w}")
            need(sets[-1] & ~s.far == 0, f"{g}: J_w is not in W")
        seen += len(sets) > 1
        need(all(a & b == 0 for a, b in combinations(sets, 2)), f"{g}: two sets J_w meet, p = {p}")
    return seen


def legal_pairs(g: Graph, wrong: str = "") -> int:
    least = 13 if wrong != "S >= 17" else 17
    n = len(g)
    return sum(
        total(g, x, p) >= least and first_rule(g, 0, x, p) and joined(g, 1 << x | 1 << p)
        for x in bits(g[0])
        for p in range(1, n)
        if p != x and not (g[0] >> p & 1 and p < x)
    )


def check_lemma2(wrong: str) -> None:
    """Lemma 2 for all graphs on up to 4 vertices, all h <= 4 and all lists of numbers."""
    for s in (2, 3, 4):
        pairs = list(combinations(range(s), 2))
        for mask, h in product(range(1 << len(pairs)), range(5)):
            tie = {e: mask >> i & 1 for i, e in enumerate(pairs)}
            for d in product(range(2 * h + 1), repeat=s):
                if all(d[i] + d[j] <= 2 * h - (tie[i, j] if wrong != "without [x ~ x']" else 0) for i, j in pairs):
                    q = len(pairs) - sum(tie.values())
                    need(sum(d) - q <= s * (h - 1) + 1, f"Lemma 2: d = {d}, h = {h}, joined {tie}")


def check_inequalities(wrong: str) -> None:
    """The lists of (C1), (C2a) and (C2b), and the table of step (E)."""
    low = 15 if wrong != "n = 15 too" else 14
    first = blocked = other = 0
    for mu in range(8):
        for r in range(max(8 if low == 15 else 7, low - mu), 16):
            for tau in range(mu + 1):
                d2 = mu - tau
                if mu and not d2:
                    continue
                base = r * (6 - tau) - 7 - g_of(mu)
                for u in range(min(3, tau, d2, mu // 2) + 1):
                    for w in range(d2 + 1):
                        t = 14 - r - 2 * tau - w
                        for z in range(2, min(t, r - u - 1) + 1):
                            size_r = r - u - z
                            most = size_r * t if size_r == 1 else min(size_r * t, size_r * (5 - tau) + 1)
                            first += 1
                            need(base + u >= most + comb(z, 2) + z * u + comb(u, 2) + z * w + u * (d2 - 1) + 4, f"(C1): {(mu, r, tau, u, w, z)}")
                    if 1 <= d2 <= tau and r == max(8, 15 - mu):
                        q = d2 * (d2 - 1) + comb(d2, 2) + (tau - d2) * min(d2, 2 * d2 - 2)
                        blocked += 1
                        need(q + u * (r - 2) > base + comb(mu, 2) - comb(r, 2) + comb(u, 2), f"(C2a): {(mu, r, tau, u)}")
                for c in range(min(d2 - 1, tau, 11 - r - tau) + 1):
                    right = (d2 - c) * (11 - r - tau) + c * (r - 1) + comb(c, 2) + c * tau - c + comb(tau, 2)
                    other += 1
                    need(base + comb(mu, 2) - comb(r, 2) >= right + 4, f"(C2b): {(mu, r, tau, c)}")
    need((first, other) == (103, 24) and blocked > 20, f"other numbers of cases: {first}, {blocked}, {other}")
    for mu in range(7):
        best = min(8 + g_of(mu) + j * (mu - 5) + comb(j, 2) for j in range(4))
        need(best < 15 - mu, f"(4): mu = {mu}")
        for u in range(1, mu // 2 + 1):
            need(8 + g_of(mu) - u + u * (mu - 6) + comb(u, 2) < 15 - mu, f"(3): mu = {mu}, u = {u}")
    need(8 * 6 - 22 != comb(8, 2) and all(comb(r, 2) != 6 * r - 22 for r in range(100)), "W is empty")
    for u in range(4):
        need(8 + u + comb(u, 2) <= 14, "(E1)")


def check_bound3(g: Graph) -> None:
    """The bound before (3) with the sums from the graph, for the set U of step (B): alpha + beta counted in the way of step (E)."""
    s = Parts(g, 0)
    chosen = 0
    for j in s.thin:
        chosen |= s.neighbours(g, j) & -s.neighbours(g, j)
    star = s.near & ~chosen
    d = {x: sum(not g[x] >> v & 1 for v in bits((s.near | s.second) & ~(1 << x))) for x in bits(star)}
    u = chosen.bit_count()
    left = missing(g, s.near, s.near) + missing(g, s.near, s.second)
    right = sum(d.values()) - missing(g, star, star) + comb(u, 2) + u * (s.second.bit_count() - 1) * (u > 0)
    need(left <= right, f"{g}: the count of step (E)")


def tight(rng: random.Random, m: int, shape: int) -> Graph:
    """The graphs of case |J1| = |J2| = 2, |J3| = 3 in step (E2): n = 16, r = 8, as few pairs missing as the number of edges allows."""
    c1, t1, c2, t2, p, q, t = range(9, 16)
    middle = {0: q, 1: t, 2: q}[shape]
    ends = [v for v in (p, q, t) if v != middle]
    edges = [(0, x) for x in range(1, 9)] + [(c1, t1), (c2, t2), (min(ends[0], middle), max(ends[0], middle)), (min(ends[1], middle), max(ends[1], middle))]
    edges += [(1 + i, c1 if i % 2 == 0 else c2) for i in range(m)]
    g = graph(16, edges)
    top = [p, q] if shape < 2 else [p, q, t]
    rest = [(i, v) for i in range(1, 9) for v in top] + list(combinations(range(1, 9), 2))
    rng.shuffle(rest)
    if rng.random() < 0.7:  # leave out pairs inside M first
        rest.sort(key=lambda e: e[0] <= m and (e[1] <= m or e[1] in top))
    for i, j in rest:
        if size(g) < f(16):
            flip(g, i, j)
    return g


def check_section4(rng: random.Random, wrong: str) -> None:
    built = kept = seen = 0
    for k in range(2000):
        n = rng.choice([16, 16, 16, 17, 18, 20])
        g = shaped(rng, n, rng.randrange(1, 8)) if k % 4 else tight(rng, rng.randrange(2, 5), rng.randrange(3))
        if size(g) != f(len(g)) or not joined(g):
            continue
        need(missed(g, 0) <= 7, "y misses too many")
        if k % 6 == 0:
            check_counting(g, wrong)
        check_bound3(g)
        more = check_sets(g)
        built, kept = built + more[0], kept + more[1]
        seen += check_blocked(g, g[0], wrong)
        need(legal_pairs(g, wrong) > 0, f"{g}: no legal pair")
    need(built > 50 and kept > 1000 and seen > 5, f"too few cases: {built}, {kept}, {seen}")


# --- section 5 ---


def check_lemma4(rng: random.Random, wrong: str) -> None:
    """Lemma 4 for G itself: H is a random bipartite graph with f(m) edges, x0 and p0 are joined to it at random."""
    shapes = [(6, 8, 6), (5, 10, 7), (8, 7, 7), (7, 9, 8), (6, 11, 8), (8, 10, 9), (9, 8, 8), (9, 11, 11)]
    done = 0
    for a_size, b_size, least in shapes:
        m = a_size + b_size
        for _ in range(80):
            edges = f(m)
            pairs = [(i, a_size + j) for i in range(a_size) for j in range(b_size)]
            h = graph(m, pairs)
            top = [a_size + j for j in rng.sample(range(b_size), least)]
            order = [e for e in pairs if not (e[0] == 0 and e[1] in top)]
            rng.shuffle(order)
            if rng.random() < 0.5:
                order.sort(key=lambda e: e[0] != 1)  # take the edges at one vertex away first
            for e in order:
                if size(h) > edges:
                    flip(h, *e)
                    if not joined(h):
                        flip(h, *e)
            if size(h) != edges:
                continue
            need(excluded(h, 0), "y is not excluded")
            g = [*h, 0, 0]
            x0, p0 = m, m + 1
            flip(g, 0, x0)
            chance = rng.choice([0.03, 0.1, 0.5])
            for v in range(1, m + 2):
                for w in (x0, p0):
                    if v < w and rng.random() < chance:
                        flip(g, v, w)
            if not joined(g) or colouring(g, 0) is not None:
                continue
            done += 1
            found = False
            for a in range(1, a_size):
                for b in bits(h[0]):
                    if g[a] & g[0] & ~(1 << b) and joined(g, 1 << a | 1 << b):
                        rest, keep = without(g, 1 << a | 1 << b)
                        odd = colouring(rest, keep.index(0)) is None
                        need(odd or wrong != "any pair (a, b)", f"{g}: without {a}, {b} it is bipartite")
                        if odd:
                            found = True
                            need(total(g, b, a) >= m - 1 and first_rule(g, 0, b, a), f"{g}: S(b, a) for {b}, {a}")
            need(found, f"{g}: no pair (a, b)")
    need(done > 5, "too few cases")
    left = set()
    for m in range(14, 60):
        for a_size in range(1, m):
            b_size = m - a_size
            if (a_size - 1 - b_size) % 3 == 0 and a_size * b_size >= f(m) and b_size >= (m - 9 if m >= 17 else m - 8):
                left.add((a_size, b_size))
    need(left == {s[:2] for s in shapes}, f"class sizes {left}")


# --- section 6 ---


def check_theorem_arithmetic(rng: random.Random, wrong: str) -> None:
    for n in range(16, 200):
        for mu0 in range(8, 12):
            r0 = n - 1 - mu0
            if mu0 * n > 12 * n - 56:
                continue
            need(r0 >= {8: 7, 9: 9, 10: 17, 11: 44}[mu0], "the least r0")
            e = {8: 4 * r0 - 20, 9: 3 * r0 - 26, 10: 2 * r0 - 34, 11: r0 - 44}[mu0]
            need(e == n * r0 - 2 * f(n), "E")
            for j in range(1, mu0 - 6):
                need(sum(2 * mu0 - 4 * i for i in range(j)) >= 13 * j, "the number of edges")
            for i in range(mu0 - 7):
                mu = mu0 - i
                for d2 in range(1, mu // 2 + 1):  # first case
                    each = r0 - mu0 + 1 - i
                    ok = (mu - d2) * max(each, 0) > e
                    if mu0 == 9 and i == 1 and d2 >= 2:
                        ok = ok or r0 - 5 > e
                    if mu0 == 8:
                        least = min(
                            sum(k * (r0 - k) for k in ks) + (mu - d2 - sum(ks)) * (r0 - (mu - d2 - sum(ks)) - d2 + 1)
                            for ks in combinations_with_replacement(range(1, mu + 1), d2)
                            if sum(ks) <= mu - d2
                        )
                        ok = least > e
                    open_case = (mu0 == 8 and d2 == 1 and r0 in (7, 8, 9)) or (mu0 == 9 and i == 1 and d2 == 1 and r0 == 9)
                    if wrong == "no case (b)" and mu0 == 9:
                        open_case = False
                    need(ok != open_case, f"first case: n = {n}, mu0 = {mu0}, i = {i}, D = {d2}")
                if r0 <= mu0:  # second case: r - 1 disjoint sets in mu - 1 vertices
                    single = max(0, 2 * (r0 - i - 1) - (mu - 1))
                    need(single * (r0 - 2 - 2 * i) > e, f"second case: n = {n}, mu0 = {mu0}, i = {i}")
    seen = 0
    for _ in range(60):  # the sets J_x with all of N, in graphs where y misses 8 vertices
        g = random_graph(rng, 16, rng.randrange(18, 40), 7)
        for v in bits(g[0]):
            if v > 7:
                flip(g, 0, v)
        if joined(g):
            seen += check_blocked(g, g[0], "")
    need(seen > 20, "too few cases with sets J_x")


def run(wrong: str = "") -> None:
    rng = random.Random(20261228)
    parts = {
        "play": lambda: check_play(rng, wrong),
        "cuts": lambda: check_cuts(rng, wrong),
        "tail": lambda: check_tail(wrong),
        "growth": lambda: check_growth(wrong),
        "lemma2": lambda: check_lemma2(wrong),
        "inequalities": lambda: check_inequalities(wrong),
        "section4": lambda: check_section4(rng, wrong),
        "lemma4": lambda: check_lemma4(rng, wrong),
        "section6": lambda: check_theorem_arithmetic(rng, wrong),
    }
    for part, job in parts.items():
        if not wrong or VARIANTS[wrong] == part:
            job()
            if not wrong:
                print(f"ok: {part}")


VARIANTS = {
    "modulo 2": "play",
    "p anywhere": "play",
    "one edge less": "cuts",
    "leaf at w3": "tail",
    "trees only": "growth",
    "without [x ~ x']": "lemma2",
    "n = 15 too": "inequalities",
    "one more in (1)": "section4",
    "S >= 17": "section4",
    "p a cut vertex": "section4",
    "any pair (a, b)": "lemma4",
    "no case (b)": "section6",
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--self-test"]:
        for wrong in VARIANTS:
            try:
                run(wrong)
            except Wrong as error:
                print(f"noticed: {wrong}: {str(error)[-90:]}")
            else:
                print(f"NOT NOTICED: {wrong}")
                return 1
        return 0
    try:
        run()
    except Wrong as error:
        print(f"WRONG: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
