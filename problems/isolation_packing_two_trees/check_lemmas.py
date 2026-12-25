"""Check of the lemmas and displayed formulas of PROOF.md on small cases, from the definitions.

    uv run python problems/isolation_packing_two_trees/check_lemmas.py              # about a minute
    uv run python problems/isolation_packing_two_trees/check_lemmas.py --self-test  # wrong statements must be noticed

Written by the reviewer (account D), not by the author of the proof. Standard library only; it loads no other
program of this folder. The only file it reads is PROOF.md, for the tables printed in its section 8.

Everything on the "definition" side is found by going through all subsets of the vertices of a small graph:
iota, gamma, rho, and the tables f_H, g_H, r_H of a rooted graph (section 2). The "formula" side is the text of the
lemma. A statement is listed with the number of cases tried and the number of failures.

What is covered: Lemma 0; the two tables by hand (O and E); Lemmas 1, 2, 3 for all pairs of rooted graphs with at
most 4 vertices each and at most 6 in the result, and a sample of larger ones; the mirror image; Lemmas 4 and 5 on
random profiles; Lemma 6 for every connected K4-free chordal graph with at most 6 vertices and every edge of it;
Theorem A for all K4-free chordal graphs with at most 6 vertices and all 2-trees with at most 7; the statements of
section 5 and Theorem B for all maximal outerplanar graphs with at most 10 vertices; the statements of section 6 for
all parts with at most 6 vertices and Theorem C for all connected outerplanar graphs with at most 7; the three
families of section 7 for k = 1, 2, 3; and every entry of the tables of section 8, with (A0) and (A1).

What is not covered: the lemmas as general statements; the conditions (B) and (C), whose lists are not printed in
PROOF.md (verify.py and second_checker.py check them); section 7 for k >= 4.

An outerplanar graph is taken here in the form: the vertices can be put on a circle so that the edges, drawn as
chords, do not cross. A maximal outerplanar graph with its polygon order is a triangulated polygon.
"""

from __future__ import annotations

import itertools
import random
import re
import sys
from pathlib import Path

BIG = 10**6  # stands for infinity; -BIG for minus infinity
MUT: set[str] = set()  # names of wrong statements that are switched on (self-test)
S_STATES, G_STATES, Q_STATES = "IDPU", "IDP", "MAZ"


class Tally:
    def __init__(self) -> None:
        self.rows: dict[str, list[int]] = {}

    def add(self, statement: str, ok: bool) -> None:
        row = self.rows.setdefault(statement, [0, 0])
        row[0] += 1
        row[1] += 0 if ok else 1

    def failures(self) -> int:
        return sum(row[1] for row in self.rows.values())


TALLY = Tally()


def norm(v: int) -> int:
    return BIG if v > BIG // 2 else (-BIG if v < -BIG // 2 else v)


# Graphs: a list nb of bit masks, nb[v] = the neighbours of v ---------------------------------------------


def make(n: int, edges) -> list[int]:
    nb = [0] * n
    for u, v in edges:
        assert u != v
        nb[u] |= 1 << v
        nb[v] |= 1 << u
    return nb


def edges_of(nb: list[int]) -> list[tuple[int, int]]:
    return [(u, v) for u in range(len(nb)) for v in range(u + 1, len(nb)) if nb[u] >> v & 1]


def bits(m: int) -> list[int]:
    out = []
    while m:
        low = m & -m
        out.append(low.bit_length() - 1)
        m ^= low
    return out


def closed_sets(nb: list[int]) -> list[int]:
    """N[S] for every set S of vertices."""
    out = [0] * (1 << len(nb))
    for s in range(1, 1 << len(nb)):
        low = s & -s
        out[s] = out[s ^ low] | nb[low.bit_length() - 1] | low
    return out


def components(nb: list[int], allowed: int) -> list[int]:
    out = []
    left = allowed
    while left:
        comp = left & -left
        while True:
            more = comp
            for v in bits(comp):
                more |= nb[v] & allowed
            if more == comp:
                break
            comp = more
        out.append(comp)
        left &= ~comp
    return out


def induced(nb: list[int], mask: int) -> list[int]:
    keep = bits(mask)
    pos = {v: i for i, v in enumerate(keep)}
    return make(len(keep), [(pos[u], pos[v]) for u, v in edges_of(nb) if mask >> u & 1 and mask >> v & 1])


# The three numbers, from their definitions ---------------------------------------------------------------


def isolates(nb: list[int], closed_of_s: int) -> bool:
    """Every edge has an end in N[S]."""
    out = ((1 << len(nb)) - 1) & ~closed_of_s
    return all(not (nb[v] & out) for v in bits(out))


def iota(nb: list[int]) -> int:
    n = len(nb)
    for k in range(n + 1):
        for s in itertools.combinations(range(n), k):
            c = 0
            for v in s:
                c |= nb[v] | 1 << v
            if isolates(nb, c):
                return k
    raise AssertionError


def gamma(nb: list[int]) -> int:
    n = len(nb)
    full = (1 << n) - 1
    for k in range(n + 1):
        for s in itertools.combinations(range(n), k):
            c = 0
            for v in s:
                c |= nb[v] | 1 << v
            if c == full:
                return k
    raise AssertionError


def is_packing(nb: list[int], q) -> bool:
    """The sets N[v], v in Q, are pairwise disjoint."""
    seen = 0
    for v in q:
        c = nb[v] | 1 << v
        if c & seen:
            return False
        seen |= c
    return True


def rho(nb: list[int]) -> int:
    n = len(nb)
    best = 0
    for k in range(1, n + 1):  # a subset of a packing is a packing, so the sizes that occur form an interval
        if not any(is_packing(nb, q) for q in itertools.combinations(range(n), k)):
            break
        best = k
    return best


def tables(nb: list[int], a: int, b: int):
    """f_H, g_H and r_H of section 2, by going through all sets S and Q."""
    n = len(nb)
    closed = closed_sets(nb)
    abit, bbit = 1 << a, 1 << b
    nonroot = ((1 << n) - 1) & ~abit & ~bbit
    f = {(x, y): BIG for x in S_STATES for y in S_STATES}
    g = {(x, y): BIG for x in G_STATES for y in G_STATES}
    r = {(x, y): -BIG for x in Q_STATES for y in Q_STATES}
    for s in range(1 << n):
        size = s.bit_count()
        # the states a root may be given
        xs = "I" if s & abit else ("DPU" if nb[a] & s else "PU")
        ys = "I" if s & bbit else ("DPU" if nb[b] & s else "PU")
        out0 = nonroot & ~closed[s]  # the non-roots that are not covered
        for x in xs:
            for y in ys:
                if x != "U" and y != "U" and out0 == 0 and size < g[x, y]:
                    g[x, y] = size
                if size < f[x, y]:
                    out = out0 | (abit if x == "U" else 0) | (bbit if y == "U" else 0)
                    if all(not (nb[v] & out) for v in bits(out)):  # every edge has a covered end
                        f[x, y] = size
        if all(((nb[v] | 1 << v) & s).bit_count() <= 1 for v in range(n)):
            xs = "M" if s & abit else ("AZ" if not ((nb[a] | abit) & s) else "A")
            ys = "M" if s & bbit else ("AZ" if not ((nb[b] | bbit) & s) else "A")
            for x in xs:
                for y in ys:
                    if size > r[x, y]:
                        r[x, y] = size
    return f, g, r


# The formulas of Lemmas 1 to 3 ----------------------------------------------------------------------------


def splits_s(x: str):
    if x == "D":
        return [("D", "P")] if "split_D_one_side" in MUT else [("D", "P"), ("P", "D")]
    return [(x, x)]


def splits_q(x: str):
    if x == "A":
        return [("A", "Z"), ("Z", "A")] + ([("A", "A")] if "split_A_into_AA" in MUT else [])
    return [(x, x)]


def union_cost(f1, f2, states=S_STATES):
    out = {}
    for x in states:
        for y in states:
            best = BIG
            for x1, x2 in splits_s(x):
                for y1, y2 in splits_s(y):
                    v = f1[x1, y1] + f2[x2, y2] - (x == "I") - (y == "I" and "union_one_root_counted_twice" not in MUT)
                    best = min(best, v)
            out[x, y] = norm(best)
    return out


def union_pack(r1, r2):
    out = {}
    for x in Q_STATES:
        for y in Q_STATES:
            best = -BIG
            for x1, x2 in splits_q(x):
                for y1, y2 in splits_q(y):
                    best = max(best, r1[x1, y1] + r2[x2, y2] - (x == "M") - (y == "M"))
            out[x, y] = norm(best)
    return out


def series_cost(f1, f2, states=S_STATES):
    out = {}
    for x in states:
        for y in states:
            terms = [
                f1[x, "I"] + f2["I", y] - (0 if "series_c_counted_twice" in MUT else 1),
                f1[x, "D"] + f2["P", y],
                f1[x, "P"] + f2["D", y],
            ]
            if "U" in states and "series_without_U" not in MUT:
                terms.append(f1[x, "U"] + f2["U", y])
            out[x, y] = norm(min(terms))
    return out


def series_pack(r1, r2):
    out = {}
    second = "A" if "series_packing_A_A" in MUT else "Z"
    for x in Q_STATES:
        for y in Q_STATES:
            terms = [r1[x, "M"] + r2["M", y] - 1, r1[x, "A"] + r2[second, y], r1[x, "Z"] + r2["A", y]]
            out[x, y] = norm(max(terms))
    return out


def hang_cost(f1, f2):
    out = {}
    free = "ID" if "hang_z_never_uncovered" in MUT else "IDU"
    for x in S_STATES:
        for y in S_STATES:
            best = BIG
            for x1, x2 in splits_s(x):
                for w in free:
                    best = min(best, f1[x1, y] + f2[x2, w] - (x == "I" and "hang_a_counted_twice" not in MUT))
            out[x, y] = norm(best)
    return out


def hang_pack(r1, r2):
    out = {}
    for x in Q_STATES:
        for y in Q_STATES:
            best = -BIG
            for x1, x2 in splits_q(x):
                for w in Q_STATES:
                    best = max(best, r1[x1, y] + r2[x2, w] - (x == "M"))
            out[x, y] = norm(best)
    return out


def mirror(t):
    if "mirror_is_the_same_table" in MUT:
        return dict(t)
    return {(x, y): t[y, x] for (x, y) in t}


# Gluing graphs ---------------------------------------------------------------------------------------------


def glue(parts) -> list[int] | None:
    """The union of graphs after renaming their vertices; None if an edge would occur twice."""
    n = 1 + max(max(m) for _, m in parts)
    seen = set()
    for nb, m in parts:
        for u, v in edges_of(nb):
            e = (min(m[u], m[v]), max(m[u], m[v]))
            if e in seen:
                return None
            seen.add(e)
    return make(n, seen)


def union_graph(h1, h2):  # both with roots 0, 1; the result has roots 0, 1
    return glue([(h1, list(range(len(h1)))), (h2, [0, 1] + list(range(len(h1), len(h1) + len(h2) - 2)))])


def series_graph(h1, h2):  # h1 with roots (a, c) = (0, 1), h2 with roots (c, b) = (0, 1); result: a = 0, b = 1, c = 2
    m1 = [0, 2] + list(range(3, len(h1) + 1))
    m2 = [2, 1] + list(range(len(h1) + 1, len(h1) + len(h2) - 1))
    return glue([(h1, m1), (h2, m2)])


def hang_graph(h1, h2):  # h1 with roots (a, b) = (0, 1), h2 with roots (a, z) = (0, 1)
    return glue([(h1, list(range(len(h1)))), (h2, [0] + list(range(len(h1), len(h1) + len(h2) - 1)))])


def all_rooted(n: int) -> list[list[int]]:
    """All graphs on the vertices 0, ..., n - 1; the roots are 0 and 1. Every rooted graph on n vertices is among them."""
    pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
    return [make(n, [e for i, e in enumerate(pairs) if mask >> i & 1]) for mask in range(1 << len(pairs))]


_CACHE: dict = {}


def tab(nb):
    key = tuple(nb)
    if key not in _CACHE:
        _CACHE[key] = tables(nb, 0, 1)
    return _CACHE[key]


E_GRAPH = make(2, [(0, 1)])
O_GRAPH = make(2, [])


# Part 0: Lemma 0 and the tables by hand --------------------------------------------------------------------


def part_lemma0(quick: bool) -> None:
    for n in (2, 3, 4, 5):
        graphs = all_rooted(n)
        if quick and n == 5:
            graphs = graphs[:: 7]
        for nb in graphs:
            f, g, r = tables(nb, 0, 1)
            cost_states = S_STATES if "iota_with_promises" in MUT else "IDU"
            dom_states = G_STATES if "gamma_with_promises" in MUT else "ID"
            TALLY.add("Lemma 0: iota is the minimum of f over I, D, U", iota(nb) == min(f[x, y] for x in cost_states for y in cost_states))
            TALLY.add("Lemma 0: gamma is the minimum of g over I, D", gamma(nb) == min(g[x, y] for x in dom_states for y in dom_states))
            TALLY.add("Lemma 0: rho is the maximum of r", rho(nb) == max(r.values()))
            TALLY.add("section 2: a root in state Z may also be given A", all(r[x, "A"] >= r[x, "Z"] and r["A", x] >= r["Z", x] for x in Q_STATES))
            TALLY.add("section 2: a root in state D may also be given P, and one outside S either P or U", all(f["P", y] <= f["D", y] and f["P", y] <= BIG for y in S_STATES))
            swapped = tables(nb, 1, 0)
            TALLY.add("section 3: exchanging the roots transposes the tables", all(swapped[i] == mirror(t) for i, t in enumerate((f, g, r))))
    # the two tables by hand
    f, g, r = tables(O_GRAPH, 0, 1)
    TALLY.add("table of O: f and g are the number of I's, infinite if a D occurs", all(f[x, y] == (BIG if "D" in (x, y) else (x, y).count("I")) for x in S_STATES for y in S_STATES) and all(g[x, y] == (BIG if "D" in (x, y) else (x, y).count("I")) for x in G_STATES for y in G_STATES))
    TALLY.add("table of O: r is the number of M's", all(r[x, y] == (x, y).count("M") for x in Q_STATES for y in Q_STATES))
    f, g, r = tables(E_GRAPH, 0, 1)

    def e_cost(x: str, y: str) -> int:
        if (x == "D" and y != "I") or (y == "D" and x != "I"):
            return BIG
        if (x, y) == ("U", "U") and "edge_with_two_uncovered_ends" not in MUT:
            return BIG
        return (x, y).count("I")

    def e_pack(x: str, y: str) -> int:
        if (x, y) in (("M", "M"), ("M", "Z"), ("Z", "M")) and "edge_with_two_packed_ends" not in MUT:
            return -BIG
        return (x, y).count("M")

    TALLY.add("table of E: as for O, but D is allowed beside I, and f(U, U) is infinite", all(f[x, y] == e_cost(x, y) for x in S_STATES for y in S_STATES) and all(g[x, y] == e_cost(x, y) for x in G_STATES for y in G_STATES))
    TALLY.add("table of E: r is minus infinity for (M, M), (M, Z), (Z, M)", all(r[x, y] == e_pack(x, y) for x in Q_STATES for y in Q_STATES))


# Parts 1 to 3: the gluing lemmas ---------------------------------------------------------------------------


def pairs_for_gluing(quick: bool, extra: int, limit: int):
    small = {n: all_rooted(n) for n in (2, 3, 4)}
    rng = random.Random(20261225)
    out = []
    for n1 in (2, 3, 4):
        for n2 in (2, 3, 4):
            for h1 in small[n1]:
                for h2 in small[n2]:
                    out.append((h1, h2))
    if quick:
        out = rng.sample(out, 500)
    five = all_rooted(5)
    out += [(rng.choice(five), rng.choice(small[3] + small[4])) for _ in range(0 if quick else extra)]
    out += [(rng.choice(small[3] + small[4]), rng.choice(five)) for _ in range(0 if quick else extra)]
    return out, limit


def part_union(quick: bool) -> None:
    pairs, _ = pairs_for_gluing(quick, 150, 0)
    for h1, h2 in pairs:
        if len(h1) + len(h2) - 2 > 6 and len(h1) < 5 and len(h2) < 5:
            pass
        h = union_graph(h1, h2)
        if h is None:  # the edge ab in both: not a union in the sense of Lemma 1
            continue
        (f1, g1, r1), (f2, g2, r2) = tab(h1), tab(h2)
        f, g, r = tables(h, 0, 1)
        TALLY.add("Lemma 1 (union): the formula for f", f == union_cost(f1, f2))
        TALLY.add("Lemma 1 (union): the formula for g", g == union_cost(g1, g2, G_STATES))
        TALLY.add("Lemma 1 (union): the formula for r", r == union_pack(r1, r2))


def part_series(quick: bool) -> None:
    pairs, _ = pairs_for_gluing(quick, 100, 0)
    rng = random.Random(1)
    for h1, h2 in pairs:
        if len(h1) + len(h2) - 1 > 6 and rng.random() > 0.08:  # results with 7 or 8 vertices: a sample
            continue
        h = series_graph(h1, h2)
        (f1, g1, r1), (f2, g2, r2) = tab(h1), tab(h2)
        f, g, r = tables(h, 0, 1)
        TALLY.add("Lemma 2 (series): the formula for f", f == series_cost(f1, f2))
        TALLY.add("Lemma 2 (series): the formula for g, without the last term", g == series_cost(g1, g2, G_STATES))
        TALLY.add("Lemma 2 (series): the formula for r", r == series_pack(r1, r2))


def part_hang(quick: bool) -> None:
    pairs, _ = pairs_for_gluing(quick, 100, 0)
    rng = random.Random(2)
    for h1, h2 in pairs:
        if len(h1) + len(h2) - 1 > 6 and rng.random() > 0.08:
            continue
        h = hang_graph(h1, h2)
        (f1, _, r1), (f2, _, r2) = tab(h1), tab(h2)
        f, _, r = tables(h, 0, 1)
        TALLY.add("Lemma 3 (hanging on a): the formula for f", f == hang_cost(f1, f2))
        TALLY.add("Lemma 3 (hanging on a): the formula for r", r == hang_pack(r1, r2))
        # on b: with the mirror image
        hb = glue([(h1, list(range(len(h1)))), (h2, [1] + list(range(len(h1), len(h1) + len(h2) - 1)))])
        fb, _, rb = tables(hb, 0, 1)
        TALLY.add("Lemma 3 with the mirror image hangs a part on b", fb == mirror(hang_cost(mirror(f1), f2)) and rb == mirror(hang_pack(mirror(r1), r2)))


# Part 4: Lemmas 4 and 5 ------------------------------------------------------------------------------------


def covered(cost, pack, big_f, big_r, s: int):
    """An integer t with cost <= F + s t and pack >= R + t for all states, or None. Infinite entries of F and R claim nothing."""
    low, high = -BIG, BIG
    for key, value in big_f.items():
        if value >= BIG:
            continue
        if cost[key] >= BIG:
            return None
        low = max(low, -((value - cost[key]) // s))  # the least t with cost <= value + s t
    for key, value in big_r.items():
        if value <= -BIG:
            continue
        if pack[key] <= -BIG:
            return None
        high = min(high, pack[key] - value)
    if low > high:
        return None
    return low if low > -BIG else (high if high < BIG else 0)


def weaken(rng, f, r, s: int, t: int, kind_states: str):
    """A profile that s-covers the tables (f, r) with the integer t."""
    big_f = {}
    for key in f:
        if f[key] >= BIG or rng.random() < 0.25:
            big_f[key] = BIG
        else:
            big_f[key] = f[key] - s * t + rng.choice((0, 0, 0, 1, 2))
    big_r = {}
    for key in r:
        if r[key] <= -BIG or rng.random() < 0.25:
            big_r[key] = -BIG
        else:
            big_r[key] = r[key] - t - rng.choice((0, 0, 0, 1, 2))
    return big_f, big_r


def part_lemma45(quick: bool) -> None:
    rng = random.Random(45)
    pool = all_rooted(2) + all_rooted(3) + all_rooted(4)
    for _ in range(300 if quick else 2500):
        h1, h2 = rng.choice(pool), rng.choice(pool)
        s = rng.choice((1, 2))
        t1, t2 = rng.randint(-2, 2), rng.randint(-2, 2)
        kind = rng.choice(("f", "g"))
        states = S_STATES if kind == "f" else G_STATES
        ta, tb = tab(h1), tab(h2)
        c1, c2 = (ta[0], tb[0]) if kind == "f" else (ta[1], tb[1])
        p1, p2 = weaken(rng, c1, ta[2], s, t1, states), weaken(rng, c2, tb[2], s, t2, states)
        shift = t1 if "lemma4_only_one_shift" in MUT else t1 + t2
        for name, graph, cost, pack in (
            ("union", union_graph(h1, h2), lambda a, b: union_cost(a, b, states), union_pack),
            ("series", series_graph(h1, h2), lambda a, b: series_cost(a, b, states), series_pack),
            ("hanging", hang_graph(h1, h2) if kind == "f" else None, hang_cost, hang_pack),
        ):
            if graph is None:
                continue
            full = tables(graph, 0, 1)
            real_cost = full[0] if kind == "f" else full[1]
            big_f, big_r = cost(p1[0], p2[0]), pack(p1[1], p2[1])
            ok = all(big_f[k] >= BIG or real_cost[k] <= big_f[k] + s * shift for k in big_f) and all(big_r[k] <= -BIG or full[2][k] >= big_r[k] + shift for k in big_r)
            TALLY.add(f"Lemma 4 ({name}): covered parts give a covered result, with t1 + t2", ok)
    # Lemma 5
    used = 0
    pool5 = pool + all_rooted(5)[:: 5]
    for _ in range(400 if quick else 4000):
        h = rng.choice(pool5)
        s, d = rng.choice((1, 2)), rng.choice((0, 1))
        kind = rng.choice(("f", "g"))
        f, g, r = tab(h)
        cost = f if kind == "f" else g
        states = S_STATES if kind == "f" else G_STATES
        p = weaken(rng, cost, r, s, rng.randint(-2, 2), states)
        has_ab = bool(h[0] >> 1 & 1)
        plus_edge = (not has_ab) and rng.random() < 0.6
        if plus_edge:
            fe, ge, re_ = tab(E_GRAPH)
            p_plus = (union_cost(p[0], fe if kind == "f" else ge, states), union_pack(p[1], re_))
            graph = make(len(h), edges_of(h) + [(0, 1)])
        else:
            p_plus, graph = p, h
        free = "IDU" if kind == "f" else "ID"
        j = min(p_plus[0][x, y] for x in free for y in free)
        k = max(p_plus[1].values())
        if j >= BIG or k <= -BIG or j > s * k - d:
            continue
        used += 1
        number = iota(graph) if kind == "f" else gamma(graph)
        TALLY.add("Lemma 5: j(p) <= s k(p) - d gives iota (or gamma) <= s rho - d", number <= s * rho(graph) - d)
    TALLY.add("Lemma 5: the hypothesis held in at least 50 of the random cases", used >= 50)


# Part 5: Lemma 6, Theorem A ---------------------------------------------------------------------------------


def k4_free(nb: list[int]) -> bool:
    n = len(nb)
    return not any(all(nb[u] >> v & 1 for u, v in itertools.combinations(q, 2)) for q in itertools.combinations(range(n), 4))


def chordal(nb: list[int]) -> bool:
    """No cycle of length at least 4 without a chord: no vertex set of size >= 4 that induces a cycle."""
    n = len(nb)
    for size in range(4, n + 1):
        for q in itertools.combinations(range(n), size):
            mask = sum(1 << v for v in q)
            if all((nb[v] & mask).bit_count() == 2 for v in q) and len(components(nb, mask)) == 1:
                return False
    return True


def connected(nb: list[int]) -> bool:
    return len(components(nb, (1 << len(nb)) - 1)) == 1


def good_class(nb: list[int]) -> bool:
    return connected(nb) and k4_free(nb) and chordal(nb)


def lemma6(nb: list[int], a: int, b: int, with_tables: bool) -> bool:
    """Follows the proof of Lemma 6 for the edge ab and tests every assertion made there."""
    n = len(nb)
    full = (1 << n) - 1
    abit, bbit = 1 << a, 1 << b
    comps = components(nb, full & ~abit & ~bbit)
    if not comps:
        return False
    touches = [(bool(any(nb[v] & abit for v in bits(c))), bool(any(nb[v] & bbit for v in bits(c)))) for c in comps]
    if not all(x or y for x, y in touches):
        return False
    minus_ab = make(n, [e for e in edges_of(nb) if e != (min(a, b), max(a, b))])
    target = tables(minus_ab, a, b) if with_tables else None

    def sub(mask: int, drop_ab: bool):
        """The induced subgraph on mask, as a graph on its own vertices, with the positions of the old vertices."""
        keep = bits(mask)
        pos = {v: i for i, v in enumerate(keep)}
        es = [(pos[u], pos[v]) for u, v in edges_of(nb) if mask >> u & 1 and mask >> v & 1 and not (drop_ab and {u, v} == {a, b})]
        return make(len(keep), es), pos

    one_sided = [i for i, (x, y) in enumerate(touches) if x != y]
    as_series = "lemma6_several_components_as_series" in MUT
    if one_sided:  # case 3
        i = one_sided[0]
        root, other = (a, b) if touches[i][0] else (b, a)
        c = comps[i]
        v2, v1 = c | 1 << root, full & ~c
        g1, g2 = induced(nb, v1), induced(nb, v2)
        z = next((v for v in bits(c) if nb[v] >> root & 1), None)
        ok = z is not None and good_class(g1) and good_class(g2) and len(g1) < n and len(g2) < n and v1 & v2 == 1 << root
        ok = ok and not any((nb[v] & full & ~v2) for v in bits(c))  # no edge joins C to the rest except at the root
        ok = ok and bool(v1 >> a & 1 and v1 >> b & 1) and not v2 >> other & 1
        if ok and with_tables:
            h1, p1 = sub(v1, True)
            h2, p2 = sub(v2, False)
            t1 = tables(h1, p1[a], p1[b])
            t2 = tables(h2, p2[root], p2[z])
            if root == a:
                ok = target[0] == hang_cost(t1[0], t2[0]) and target[2] == hang_pack(t1[2], t2[2])
            else:
                ok = target[0] == mirror(hang_cost(mirror(t1[0]), t2[0])) and target[2] == mirror(hang_pack(mirror(t1[2]), t2[2]))
        return ok
    if len(comps) >= 2 and not as_series:  # case 1
        v1, v2 = comps[0] | abit | bbit, full & ~comps[0]
        g1, g2 = induced(nb, v1), induced(nb, v2)
        ok = good_class(g1) and good_class(g2) and len(g1) < n and len(g2) < n and v1 & v2 == abit | bbit
        ok = ok and not any(nb[v] & (full & ~v1) for v in bits(comps[0]))
        if ok and with_tables:
            h1, p1 = sub(v1, True)
            h2, p2 = sub(v2, True)
            t1, t2 = tables(h1, p1[a], p1[b]), tables(h2, p2[a], p2[b])
            ok = target[0] == union_cost(t1[0], t2[0]) and target[2] == union_pack(t1[2], t2[2])
        return ok
    # case 2: one component (in the wrong statement: also several), joined to both a and b
    cset = full & ~abit & ~bbit
    common = [v for v in bits(cset) if nb[v] & abit and nb[v] & bbit]
    if len(common) != 1:  # (i) and (ii)
        return False
    c = common[0]
    rest = make(n, [e for e in edges_of(minus_ab) if c not in e])
    parts = components(rest, full & ~(1 << c))
    comp_b = next(p for p in parts if p & bbit)
    if comp_b & abit:  # (iii)
        return False
    v2, v1 = comp_b | 1 << c, full & ~comp_b
    crossing = [(u, v) for u, v in edges_of(nb) if (v1 & ~(1 << c)) >> u & 1 != (v1 & ~(1 << c)) >> v & 1 and c not in (u, v)]
    g1, g2 = induced(nb, v1), induced(nb, v2)
    ok = v1 & v2 == 1 << c and crossing == [(min(a, b), max(a, b))] and good_class(g1) and good_class(g2)
    ok = ok and len(g1) < n and len(g2) < n and bool(nb[a] >> c & 1) and bool(nb[c] >> b & 1) and not v1 & bbit and not v2 & abit
    if ok and with_tables:
        h1, p1 = sub(v1, False)
        h2, p2 = sub(v2, False)
        t1, t2 = tables(h1, p1[a], p1[c]), tables(h2, p2[c], p2[b])
        ok = target[0] == series_cost(t1[0], t2[0]) and target[2] == series_pack(t1[2], t2[2])
    return ok


def two_trees(n_max: int):
    """All 2-trees with at most n_max vertices, each new vertex with the next number."""
    level = [make(2, [(0, 1)])]
    out = list(level)
    for n in range(3, n_max + 1):
        nxt = {}
        for nb in level:
            for u, v in edges_of(nb):
                new = make(n, edges_of(nb) + [(u, n - 1), (v, n - 1)])
                nxt[tuple(new)] = new
        level = list(nxt.values())
        out += level
    return out


def part_theorem_a(quick: bool) -> None:
    strict = "theorem_A_strict" in MUT
    for n in range(1, (5 if quick else 6) + 1):
        pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
        for mask in range(1 << len(pairs)):
            nb = make(n, [e for i, e in enumerate(pairs) if mask >> i & 1])
            if not (k4_free(nb) and chordal(nb)):
                continue
            i, r = iota(nb), rho(nb)
            TALLY.add("Theorem A: iota <= rho for K4-free chordal graphs (all with at most 6 vertices)", i < r if strict else i <= r)
            if n >= 3 and connected(nb):
                for a, b in edges_of(nb):
                    for x, y in ((a, b), (b, a)):
                        TALLY.add("Lemma 6: G - ab arises by union, series or hanging, as in its proof", lemma6(nb, x, y, n <= 5))
    for nb in two_trees(6 if quick else 7):
        TALLY.add("section 1: every 2-tree is chordal and K4-free", k4_free(nb) and chordal(nb))
        TALLY.add("Theorem A: iota <= rho for 2-trees (all with at most 7 vertices)", iota(nb) <= rho(nb))
    # iota, gamma and rho add up over components
    rng = random.Random(6)
    pool = all_rooted(2) + all_rooted(3) + all_rooted(4)
    for _ in range(100 if quick else 400):
        g1, g2 = rng.choice(pool), rng.choice(pool)
        both = glue([(g1, list(range(len(g1)))), (g2, list(range(len(g1), len(g1) + len(g2))))])
        TALLY.add("iota, gamma and rho add up over disjoint unions", (iota(both), gamma(both), rho(both)) == (iota(g1) + iota(g2), gamma(g1) + gamma(g2), rho(g1) + rho(g2)))
    single = make(1, [])
    TALLY.add("a single vertex has iota = 0 and rho = 1", iota(single) == 0 and rho(single) == 1)


# Part 6: maximal outerplanar graphs, Theorem B -------------------------------------------------------------


def triangulations(lo: int, hi: int):
    """All sets of diagonals and sides that triangulate the polygon lo, lo + 1, ..., hi; the side (lo, hi) is included."""
    if hi - lo == 1:
        return [[(lo, hi)]]
    out = []
    for apex in range(lo + 1, hi):
        for left in triangulations(lo, apex):
            for right in triangulations(apex, hi):
                out.append(left + right + [(lo, hi)])
    return out


def is_sun(nb: list[int]) -> bool:
    """A triangle and one further vertex joined to both ends of each of its edges, and nothing else."""
    if len(nb) != 6 or len(edges_of(nb)) != 9:
        return False
    for tri in itertools.combinations(range(6), 3):
        if not all(nb[u] >> v & 1 for u, v in itertools.combinations(tri, 2)):
            continue
        others = [v for v in range(6) if v not in tri]
        ends = sorted(tuple(sorted(bits(nb[v]))) for v in others)
        if ends == sorted(tuple(sorted(p)) for p in itertools.combinations(tri, 2)):
            return True
    return False


def with_edge(nb: list[int], a: int = 0, b: int = 1) -> list[int]:
    return make(len(nb), edges_of(nb) + [(a, b)])


def s_op(x: list[int], y: list[int]) -> list[int]:
    """S(X, Y): the series of X + E and Y + E."""
    return series_graph(with_edge(x), with_edge(y))


def part_theorem_b(quick: bool) -> None:
    no_exception = "theorem_B_also_for_the_sun" in MUT
    for n in range(3, (8 if quick else 10) + 1):
        for tri in triangulations(0, n - 1):
            nb = make(n, tri)
            tips = [v for v in range(n) if nb[v].bit_count() == 2]
            if n >= 4:
                rest = induced(nb, ((1 << n) - 1) & ~(1 << tips[0]))
                TALLY.add("section 1: a triangulated polygon with at least 4 vertices has two tips, and without a tip it is one again", len(tips) >= 2 and len(edges_of(rest)) == 2 * (n - 1) - 3)
            if n <= 7:
                TALLY.add("section 1: every maximal outerplanar graph is chordal and K4-free", chordal(nb) and k4_free(nb))
            gm, rh = gamma(nb), rho(nb)
            if is_sun(nb) and not no_exception:
                TALLY.add("Theorem B: the sun has gamma = 2 and rho = 1", (gm, rh) == (2, 1))
            else:
                TALLY.add("Theorem B: gamma <= 2 rho - 1 for maximal outerplanar graphs other than the sun (at most 10 vertices)", gm <= 2 * rh - 1)
            TALLY.add("Theorem A: iota <= rho for maximal outerplanar graphs (at most 10 vertices)", iota(nb) <= rh)
            if n > 8:
                continue
            # section 5, for the outer edge ab = (0, n - 1): one triangle abc; M - ab is the series of M1 and M2
            a, b = 0, n - 1
            common = bits(nb[a] & nb[b])
            ok = len(common) == 1
            if ok:
                c = common[0]
                e1 = [e for e in tri if e[1] <= c]
                e2 = [e for e in tri if e[0] >= c]
                ok = sorted(e1 + e2 + [(a, b)]) == sorted(tri)
                ok = ok and len(e1) == (1 if c == 1 else 2 * (c + 1) - 3) and len(e2) == (1 if n - 1 - c == 1 else 2 * (n - c) - 3)
                ok = ok and (0, c) in e1 and (c, n - 1) in e2
            TALLY.add("section 5: an outer edge ab lies in one triangle abc, and M - ab is the series of M1 and M2", ok)
    # the named graphs
    e = O_GRAPH
    t = s_op(e, e)
    w = s_op(t, t)
    x1, x2 = s_op(e, w), s_op(w, e)
    TALLY.add("section 5: T comes from the triangle and W from the 5-vertex graph with a vertex adjacent to all others", sorted(edges_of(with_edge(t))) == [(0, 1), (0, 2), (1, 2)] and len(w) == 5 and any(with_edge(w)[v].bit_count() == 4 for v in range(5)))
    TALLY.add("section 5: the graphs of T and W have gamma = rho = 1", all((gamma(with_edge(g)), rho(with_edge(g))) == (1, 1) for g in (t, w)))
    TALLY.add("section 5: the graph of X1 and of X2 is the sun", is_sun(with_edge(x1)) and is_sun(with_edge(x2)))


# Part 7: outerplanar graphs, Theorem C ---------------------------------------------------------------------


def crosses(e, f) -> bool:
    (a, b), (c, d) = e, f
    return a < c < b < d or c < a < d < b


def part_theorem_c(quick: bool) -> None:
    no_exception = "theorem_C_also_for_C5" in MUT
    # graphs drawn on a circle in the order 0, ..., n - 1 without crossings; if one is not a triangulated polygon, an
    # edge can be added (this is the fact called standard in section 6)
    for n in range(3, 7):
        pairs = [(u, v) for u in range(n) for v in range(u + 1, n)]
        sides = {(i, i + 1) for i in range(n - 1)} | {(0, n - 1)}
        for mask in range(1 << len(pairs)):
            es = [e for i, e in enumerate(pairs) if mask >> i & 1]
            if any(crosses(e, f) for e, f in itertools.combinations(es, 2)):
                continue
            triangulated = len(es) == 2 * n - 3 and sides <= set(es)
            can_add = any(e not in es and not any(crosses(e, f) for f in es) for e in pairs)
            TALLY.add("section 6: a graph on a circle without crossings is a triangulated polygon or takes a further edge", triangulated != can_add)
    path = lambda k: make(k, [(i, i + 1) for i in range(k - 1)])  # noqa: E731
    c5 = make(5, [(i, (i + 1) % 5) for i in range(5)])
    TALLY.add("section 6: K2 and P3 have iota = rho = 1, P4 has iota = 1 and rho = 2, C5 has iota = 2 and rho = 1", [(iota(g), rho(g)) for g in (path(2), path(3), path(4), c5)] == [(1, 1), (1, 1), (1, 2), (2, 1)])
    TALLY.add("section 6: in C5 the set N[v] misses an edge for every v", all(not isolates(c5, c5[v] | 1 << v) for v in range(5)))
    # the named parts: K2 (roots 0, 1), P3 and P4 with the ends as roots
    k2 = E_GRAPH
    p3 = make(3, [(0, 2), (2, 1)])
    p4 = make(4, [(0, 2), (2, 3), (3, 1)])

    def is_path_between_roots(nb, length):
        return len(nb) == length and connected(nb) and sorted(x.bit_count() for x in nb) == [1, 1] + [2] * (length - 2) and nb[0].bit_count() == 1 and nb[1].bit_count() == 1

    def is_c5_with_adjacent_roots(nb):
        return len(nb) == 5 and connected(nb) and all(x.bit_count() == 2 for x in nb) and bool(nb[0] >> 1 & 1)

    TALLY.add("section 6: the open result of (K2, K2) is P3, of (K2, P3) and (P3, K2) is P4", is_path_between_roots(series_graph(k2, k2), 3) and is_path_between_roots(series_graph(k2, p3), 4) and is_path_between_roots(series_graph(p3, k2), 4))
    TALLY.add("section 6: the closed results of (P3, P3), (K2, P4), (P4, K2) are C5", all(is_c5_with_adjacent_roots(with_edge(series_graph(x, y))) for x, y in ((p3, p3), (k2, p4), (p4, k2))))
    # parts and their decomposition; Theorem C
    seen = set()
    for n in range(2, (6 if quick else 7) + 1):
        tris = triangulations(0, n - 1) if n >= 3 else [[(0, 1)]]
        for tri in tris:
            mnb = make(n, tri)
            a, b = 0, n - 1
            c = bits(mnb[a] & mnb[b])[0] if n >= 3 else None
            for mask in range(1 << len(tri)):
                es = tuple(sorted(e for i, e in enumerate(tri) if mask >> i & 1))
                nb = make(n, es)
                comps = components(nb, (1 << n) - 1)
                if (n, es) not in seen and len(comps) == 1:
                    seen.add((n, es))
                    i, r = iota(nb), rho(nb)
                    is_c5 = n == 5 and all(x.bit_count() == 2 for x in nb)
                    if is_c5 and not no_exception:
                        TALLY.add("Theorem C: C5 has iota = 2 and rho = 1", (i, r) == (2, 1))
                    else:
                        TALLY.add("Theorem C: iota <= 2 rho - 1 for connected outerplanar graphs other than C5 (at most 7 vertices)", i <= 2 * r - 1)
                if n < 3 or n > 6 or not all(p & (1 | 1 << b) for p in comps):
                    continue
                # a part with at least 3 vertices
                linked = any(p & 1 and p >> b & 1 for p in comps)
                e1 = [e for e in es if e[1] <= c]
                e2 = [e for e in es if e[0] >= c]
                has_ab = (a, b) in es
                h1 = make(c + 1, e1)
                h2 = make(n - c, [(u - c, v - c) for u, v in e2])
                parts1 = components(h1, (1 << (c + 1)) - 1)
                parts2 = components(h2, (1 << (n - c)) - 1)
                is_part1 = all(p & (1 | 1 << c) for p in parts1)
                is_part2 = all(p & (1 | 1 << (n - 1 - c)) for p in parts2)
                linked1 = any(p & 1 and p >> c & 1 for p in parts1)
                linked2 = any(p & 1 and p >> (n - 1 - c) & 1 for p in parts2)
                ok = sorted(e1 + e2 + ([(a, b)] if has_ab else [])) == list(es) and is_part1 and is_part2 and (linked1 or linked2)
                ok = ok and linked == (has_ab or (linked1 and linked2))
                TALLY.add("section 6: a part is the series of two parts, at least one linked, or that plus ab; linked as stated", ok)
                if n <= 5:
                    # the tables: series, then the union with E if ab is present
                    def rooted(h, last):
                        """The same graph with the roots (0, last) renamed to (0, 1)."""
                        m = list(range(len(h)))
                        if last != 1:
                            m[1], m[last] = last, 1
                        return make(len(h), [(m[u], m[v]) for u, v in edges_of(h)])

                    t1, t2 = tab(rooted(h1, c)), tab(rooted(h2, n - 1 - c))
                    f, r = series_cost(t1[0], t2[0]), series_pack(t1[2], t2[2])
                    if has_ab:
                        te = tab(E_GRAPH)
                        f, r = union_cost(f, te[0]), union_pack(r, te[2])
                    real = tab(rooted(nb, b))
                    TALLY.add("section 6: the tables of a part by Lemmas 1 and 2 from its two parts", (f, r) == (real[0], real[2]))


# Part 8: the families of section 7 ---------------------------------------------------------------------------


def rho_large(nb: list[int]) -> int:
    n = len(nb)
    closed = [nb[v] | 1 << v for v in range(n)]
    clash = [sum(1 << u for u in range(n) if closed[u] & closed[v]) for v in range(n)]
    best = 0

    def go(cands: int, size: int) -> None:
        nonlocal best
        best = max(best, size)
        if size + cands.bit_count() <= best:
            return
        v = (cands & -cands).bit_length() - 1
        go(cands & ~clash[v], size + 1)
        go(cands & ~(1 << v), size)

    go((1 << n) - 1, 0)
    return best


class Polygon:
    """A graph built by putting each new vertex on an outer edge; refuses an edge that is not outer."""

    def __init__(self, order: list[str], diagonals) -> None:
        self.names = list(order)
        self.edges = set()
        self.outer = set()
        self.ok = True
        k = len(order)
        if k == 2:
            self._add(order[0], order[1], True)
        else:
            for i in range(k):
                self._add(order[i], order[(i + 1) % k], True)
            for u, v in diagonals:
                self._add(u, v, False)

    def _add(self, u: str, v: str, outer: bool) -> None:
        e = frozenset((u, v))
        self.edges.add(e)
        if outer:
            self.outer.add(e)

    def put(self, new: str, u: str, v: str) -> None:
        e = frozenset((u, v))
        if e not in self.outer:
            self.ok = False
        self.outer.discard(e)
        self.names.append(new)
        self._add(new, u, True)
        self._add(new, v, True)

    def graph(self):
        pos = {name: i for i, name in enumerate(self.names)}
        return make(len(self.names), [tuple(pos[x] for x in e) for e in self.edges]), pos


def part_families(quick: bool) -> None:
    top = 2 if quick else 3
    for k in range(1, top + 1):
        # family A
        order = [f"{c}{i}" for i in range(1, k + 1) for c in "xy"]
        bases = [[]] if k == 1 else [[(order[u], order[v]) for u, v in tri if (v - u) not in (1, 2 * k - 1)] for tri in triangulations(0, 2 * k - 1)]
        for diagonals in bases:
            poly = Polygon(order, diagonals)
            for i in range(1, k + 1):
                poly.put(f"u{i}", f"x{i}", f"y{i}")
                poly.put(f"w{i}", f"x{i}", f"u{i}")
            nb, pos = poly.graph()
            n = len(nb)
            TALLY.add("family A: a maximal outerplanar graph on 4k vertices (each new vertex on an outer edge)", poly.ok and n == 4 * k and len(edges_of(nb)) == 2 * n - 3)
            ok = True
            for i in range(1, k + 1):
                quad = {pos[f"u{i}"], pos[f"w{i}"], pos[f"x{i}"], pos[f"y{i}"]}
                ok = ok and set(bits(nb[pos[f"u{i}"]] | nb[pos[f"w{i}"]])) | {pos[f"u{i}"], pos[f"w{i}"]} == quad
                ok = ok and all(nb[p] >> q & 1 or nb[p] & nb[q] for p, q in itertools.combinations(quad, 2))
            TALLY.add("family A: N[u_i] and N[w_i] together are {u_i, w_i, x_i, y_i}, a set of diameter at most 2", ok)
            TALLY.add("family A: iota = rho = k", (iota(nb), rho_large(nb)) == (k, k))
        # family B
        poly = Polygon(["c0", "y", "z", "b"], [("y", "b")])
        for i in range(1, k):
            prev, c = f"c{i - 1}", f"c{i}"
            p, q, r, s, u, v = (f"{name}{i}" for name in "pqrsuv")
            poly.put(c, prev, "b")
            poly.put(p, c, prev)
            poly.put(q, p, prev)
            poly.put(r, p, q)
            poly.put(s, p, r)
            poly.put(u, p, s)
            poly.put(v, s, r)
        nb, pos = poly.graph()
        n = len(nb)
        TALLY.add("family B: a maximal outerplanar graph on 7k - 3 vertices, built in the order given", poly.ok and n == 7 * k - 3 and len(edges_of(nb)) == 2 * n - 3)
        ok = True
        for i in range(1, k):
            want = {
                frozenset((f"p{i}", f"r{i}")), frozenset((f"r{i}", f"s{i}")), frozenset((f"p{i}", f"s{i}")),
                frozenset((f"u{i}", f"p{i}")), frozenset((f"u{i}", f"s{i}")), frozenset((f"v{i}", f"s{i}")), frozenset((f"v{i}", f"r{i}")),
                frozenset((f"q{i}", f"p{i}")), frozenset((f"q{i}", f"r{i}")), frozenset((f"c{i - 1}", f"q{i}")), frozenset((f"c{i - 1}", f"p{i}")),
                frozenset((f"c{i}", f"p{i}")), frozenset((f"c{i}", f"c{i - 1}")), frozenset((f"c{i}", "b")),
            }
            ok = ok and want <= poly.edges

            def closed_names(x: str) -> set[str]:
                return {poly.names[w] for w in bits(nb[pos[x]])} | {x}

            ok = ok and closed_names(f"u{i}") == {f"u{i}", f"p{i}", f"s{i}"} and closed_names(f"v{i}") == {f"v{i}", f"s{i}", f"r{i}"}
            ok = ok and closed_names(f"q{i}") == {f"q{i}", f"p{i}", f"r{i}", f"c{i - 1}"}
            six = [pos[f"{name}{i}"] for name in "pqrsuv"]
            ok = ok and all(nb[x] >> y & 1 or nb[x] & nb[y] for x, y in itertools.combinations(six, 2))
        start = {frozenset(e) for e in (("c0", "b"), ("c0", "y"), ("y", "b"), ("y", "z"), ("z", "b"))}
        ok = ok and len(poly.edges) == 5 + 14 * (k - 1) and start <= poly.edges
        ok = ok and {poly.names[w] for w in bits(nb[pos["z"]])} == {"y", "b"}
        ok = ok and all(nb[pos["b"]] >> pos[x] & 1 for x in ["y", "z"] + [f"c{i}" for i in range(k)])
        TALLY.add("family B: the edges and the neighbourhoods used in the proof", ok)
        gm = gamma(nb)
        TALLY.add("family B: rho = k and gamma = 2k - 1", (rho_large(nb), gm) == (k, 2 * k if "family_B_gamma_is_2k" in MUT else 2 * k - 1))
        # family C
        names = ["h", "y", "z"]
        es = [("h", "y"), ("y", "z"), ("h", "z")]
        for i in range(1, k):
            cyc = [f"q{i}"] + [f"d{i}{j}" for j in range(4)]
            names += cyc + [f"c{i}"]
            es += [(cyc[j], cyc[(j + 1) % 5]) for j in range(5)] + [(f"c{i}", "h"), (f"c{i}", f"q{i}")]
        pos = {name: i for i, name in enumerate(names)}
        nb = make(len(names), [(pos[u], pos[v]) for u, v in es])
        TALLY.add("family C: 6k - 3 vertices, connected", len(nb) == 6 * k - 3 and connected(nb))
        TALLY.add("family C: rho = k and iota = 2k - 1", (rho_large(nb), iota(nb)) == (k, 2 * k - 1))


# Part 9: the tables of section 8 -----------------------------------------------------------------------------


def read_section8():
    text = (Path(__file__).with_name("PROOF.md")).read_text()
    text = text[text.index("## 8. The case tables for Theorem A") : text.index("## 9. What is checked")]
    profiles = {}
    for number, cost, pack in re.findall(r"^\| (\d) \| ([^|]*) \| ([^|]*) \|$", text, re.M):
        big_f = {(x, y): BIG for x in S_STATES for y in S_STATES}
        big_r = {(x, y): -BIG for x in Q_STATES for y in Q_STATES}
        for item in cost.split(","):
            key, value = item.split()
            big_f[key[0], key[1]] = int(value)
        for item in pack.split(","):
            key, value = item.split()
            big_r[key[0], key[1]] = int(value)
        profiles[int(number)] = (big_f, big_r)
    grids = {}
    for title in ("Series", "Union", "Hang at a", "Hang at b"):
        block = text[text.index(title + " (row p, column q)") :]
        rows = re.findall(r"^\| \*\*(\d)\*\* \|((?: \d \|){9})$", block, re.M)[:9]
        grids[title] = {int(p): [int(x) for x in cells.replace("|", " ").split()] for p, cells in rows}
    covers_o = int(re.search(r"O is covered by profile (\d)", text).group(1))
    return profiles, grids, covers_o


def part_section8(quick: bool) -> None:
    profiles, grids, covers_o = read_section8()
    TALLY.add("section 8: nine profiles and four tables of 81 entries are printed", sorted(profiles) == list(range(1, 10)) and all(sorted(g) == list(range(1, 10)) and all(len(row) == 9 for row in g.values()) for g in grids.values()))
    if "section8_one_entry_changed" in MUT:
        grids["Series"][2][1] = 5
    fe, _, re_ = tab(E_GRAPH)
    plus = {n: (union_cost(p[0], fe), union_pack(p[1], re_)) for n, p in profiles.items()}
    for n, p in profiles.items():
        j = min(plus[n][0][x, y] for x in "IDU" for y in "IDU")
        k = max(plus[n][1].values())
        TALLY.add("(A0): j(p) <= k(p) for the nine profiles, with p+ = p + E", j <= k)
    fo, _, ro = tab(O_GRAPH)
    TALLY.add("(A1): the tables of O are 1-covered by the profile named", covered(fo, ro, *profiles[covers_o], 1) is not None)
    for p in range(1, 10):
        for q in range(1, 10):
            combos = {
                "Series": (series_cost(plus[p][0], plus[q][0]), series_pack(plus[p][1], plus[q][1])),
                "Union": (union_cost(profiles[p][0], profiles[q][0]), union_pack(profiles[p][1], profiles[q][1])),
                "Hang at a": (hang_cost(profiles[p][0], plus[q][0]), hang_pack(profiles[p][1], plus[q][1])),
                "Hang at b": (mirror(hang_cost(mirror(profiles[p][0]), plus[q][0])), mirror(hang_pack(mirror(profiles[p][1]), plus[q][1]))),
            }
            for title, (cost, pack) in combos.items():
                target = profiles[grids[title][p][q - 1]]
                TALLY.add(f"section 8, table '{title}': the combination is 1-covered by the profile printed", covered(cost, pack, *target, 1) is not None)


PARTS = {
    "lemma0": part_lemma0,
    "union": part_union,
    "series": part_series,
    "hang": part_hang,
    "lemma45": part_lemma45,
    "theorem_a": part_theorem_a,
    "theorem_b": part_theorem_b,
    "theorem_c": part_theorem_c,
    "families": part_families,
    "section8": part_section8,
}

# wrong statement -> the parts that must notice it
MUTANTS = {
    "iota_with_promises": ["lemma0"],
    "gamma_with_promises": ["lemma0"],
    "edge_with_two_uncovered_ends": ["lemma0"],
    "edge_with_two_packed_ends": ["lemma0"],
    "mirror_is_the_same_table": ["lemma0"],
    "split_D_one_side": ["union"],
    "split_A_into_AA": ["union"],
    "union_one_root_counted_twice": ["union"],
    "series_c_counted_twice": ["series"],
    "series_without_U": ["series"],
    "series_packing_A_A": ["series"],
    "hang_z_never_uncovered": ["hang"],
    "hang_a_counted_twice": ["hang"],
    "lemma4_only_one_shift": ["lemma45"],
    "lemma6_several_components_as_series": ["theorem_a"],
    "theorem_A_strict": ["theorem_a"],
    "theorem_B_also_for_the_sun": ["theorem_b"],
    "theorem_C_also_for_C5": ["theorem_c"],
    "family_B_gamma_is_2k": ["families"],
    "section8_one_entry_changed": ["section8"],
}


def run(parts, quick: bool) -> int:
    global TALLY
    TALLY = Tally()
    _CACHE.clear()
    for name in parts:
        PARTS[name](quick)
    return TALLY.failures()


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--self-test"]:
        missed = []
        for name, parts in MUTANTS.items():
            MUT.clear()
            MUT.add(name)
            if run(parts, True) == 0:
                missed.append(name)
        MUT.clear()
        print(f"{len(MUTANTS)} wrong statements, {len(missed)} not noticed" + ("".join(f"\n  not noticed: {m}" for m in missed)))
        return 1 if missed else 0
    if argv:
        print(__doc__)
        return 2
    MUT.clear()
    failures = run(list(PARTS), False)
    for statement, (cases, bad) in TALLY.rows.items():
        print(f"{cases:8d} {bad:4d}  {statement}")
    print(f"{len(TALLY.rows)} statements, {sum(r[0] for r in TALLY.rows.values())} cases, {failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
