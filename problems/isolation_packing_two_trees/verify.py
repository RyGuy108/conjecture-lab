"""Check the finite certificates behind Theorems A, B and C of PROOF.md, and the recorded example graphs.

Run from the repo root:
    uv run python problems/isolation_packing_two_trees/verify.py            # the recorded result
    uv run python problems/isolation_packing_two_trees/verify.py PATH       # another input, e.g. a control

What it does, from the definitions, in exact integer arithmetic (standard library only):

1. Control. For every rooted graph that the gluing operations build on at most 5 vertices, and for a fixed
   list of larger ones, the tables given by the gluing formulas (PROOF.md, Lemmas 1-3) are compared with
   tables found by running over all vertex subsets.
2. Certificates. For each of the three profile lists: every listed profile satisfies the final inequality,
   the base cases are covered, and every combination of two listed profiles (and of the named exceptional
   parts) is covered again.
3. Examples. The graphs of the three sharpness families for k = 1..4, the exceptional graphs C5 and the
   6-vertex sun, a 3-tree with iota = 2 > rho = 1, and an outerplanar graph with gamma = 4 = 2 rho,
   each by exhaustive search; and a MOP on 345 vertices with gamma > iota + rho, by the gluing formulas.

It does not check the written part of PROOF.md: that every graph of each class is built by the operations,
and that covering is inherited. Exit 0 only if everything holds.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations, product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
INF = 10**6  # stands for +infinity in minima; -INF for -infinity in maxima
I, D, P, U = range(4)  # states of a root for the sets S (PROOF.md, section 2)
MEMBER, ATMOST, ZERO = range(3)  # states of a root for the packing Q

SPLIT_S = {I: ((I, I),), D: ((D, P), (P, D)), P: ((P, P),), U: ((U, U),)}
SPLIT_Q = {MEMBER: ((MEMBER, MEMBER),), ATMOST: ((ATMOST, ZERO), (ZERO, ATMOST)), ZERO: ((ZERO, ZERO),)}
FAMILIES = 4  # members of each family checked by exhaustive search


class Rejected(Exception):
    """The input does not establish the claims."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Rejected(message)


# ---------------------------------------------------------------- tables: (cost table, packing table)
# kind "iota": 4 x 4 cost table over I, D, P, U.  kind "gamma": 3 x 3 cost table over I, D, P.


def plus(*terms: int) -> int:
    if any(t >= INF for t in terms):
        return INF
    if any(t <= -INF for t in terms):
        return -INF
    return sum(terms)


def size(kind: str) -> int:
    return 4 if kind == "iota" else 3


def union(x, y, kind: str):
    """Two graphs that share exactly the two roots and no edge (Lemma 1)."""
    m = size(kind)
    cost = [
        [
            min(plus(x[0][a1][b1], y[0][a2][b2], -(a == I), -(b == I)) for a1, a2 in SPLIT_S[a] for b1, b2 in SPLIT_S[b])
            for b in range(m)
        ]
        for a in range(m)
    ]
    pack = [
        [
            max(plus(x[1][a1][b1], y[1][a2][b2], -(a == MEMBER), -(b == MEMBER)) for a1, a2 in SPLIT_Q[a] for b1, b2 in SPLIT_Q[b])
            for b in range(3)
        ]
        for a in range(3)
    ]
    return cost, pack


def series(x, y, kind: str):
    """x with roots a, c and y with roots c, b share exactly c; the result has roots a, b (Lemma 2)."""
    m = size(kind)
    middle = [(I, I, -1), (D, P, 0), (P, D, 0)] + ([(U, U, 0)] if kind == "iota" else [])
    cost = [[min(plus(x[0][a][c1], y[0][c2][b], e) for c1, c2, e in middle) for b in range(m)] for a in range(m)]
    middle = [(MEMBER, MEMBER, -1), (ATMOST, ZERO, 0), (ZERO, ATMOST, 0)]
    pack = [[max(plus(x[1][a][c1], y[1][c2][b], e) for c1, c2, e in middle) for b in range(3)] for a in range(3)]
    return cost, pack


def hang(x, y, kind: str):
    """x with roots a, b and y with roots a, z share exactly a; the result has roots a, b (Lemma 3)."""
    m = size(kind)
    last = [I, D, U] if kind == "iota" else [I, D]
    ycost = [min(y[0][a][z] for z in last) for a in range(m)]
    ypack = [max(y[1][a][z] for z in range(3)) for a in range(3)]
    cost = [[min(plus(x[0][a1][b], ycost[a2], -(a == I)) for a1, a2 in SPLIT_S[a]) for b in range(m)] for a in range(m)]
    pack = [
        [max(plus(x[1][a1][b], ypack[a2], -(a == MEMBER)) for a1, a2 in SPLIT_Q[a]) for b in range(3)] for a in range(3)
    ]
    return cost, pack


def from_definition(n: int, edges, a: int, b: int, kind: str):
    """The tables of a graph with roots a, b, by running over all vertex subsets."""
    m = size(kind)
    nbr = [0] * n
    for u, v in edges:
        nbr[u] |= 1 << v
        nbr[v] |= 1 << u
    cost = [[INF] * m for _ in range(m)]
    pack = [[-INF] * 3 for _ in range(3)]
    inner = [v for v in range(n) if v not in (a, b)]
    for s in range(1 << n):
        k = s.bit_count()
        reached = s
        for v in range(n):
            if nbr[v] & s:
                reached |= 1 << v

        def states(r: int):
            if s >> r & 1:
                return (I,)
            return tuple(t for t in range(1, m) if t != D or nbr[r] & s)

        for x, y in product(states(a), states(b)):
            if k >= cost[x][y]:
                continue
            covered = reached & ~(1 << a) & ~(1 << b) | (x != U) << a | (y != U) << b
            if kind == "iota":
                good = all((covered >> u | covered >> v) & 1 for u, v in edges)
            else:
                good = all(covered >> v & 1 for v in inner)
            if good:
                cost[x][y] = k
        counts = [((nbr[v] | 1 << v) & s).bit_count() for v in range(n)]
        if max(counts) <= 1:

            def qstates(r: int):
                return (MEMBER,) if s >> r & 1 else (ATMOST, ZERO) if counts[r] == 0 else (ATMOST,)

            for x, y in product(qstates(a), qstates(b)):
                pack[x][y] = max(pack[x][y], k)
    return cost, pack


def finish(x, kind: str) -> tuple[int, int]:
    """(iota or gamma, rho) of the graph itself, no promise left open."""
    done = [I, D, U] if kind == "iota" else [I, D]
    return min(x[0][a][b] for a in done for b in done), max(max(row) for row in x[1])


EDGE = {kind: from_definition(2, [(0, 1)], 0, 1, kind) for kind in ("iota", "gamma")}
EMPTY = {kind: from_definition(2, [], 0, 1, kind) for kind in ("iota", "gamma")}


# ---------------------------------------------------------------- 1. control: formulas against the definition


def relabel(edges, names) -> list[tuple[int, int]]:
    return [(names[u], names[v]) for u, v in edges]


def glue(op: str, g, h):
    """The graph itself. A rooted graph is (n, edges) with roots 0 and 1."""
    (n, e), (m, f) = g, h
    if op == "union":  # roots shared
        return n + m - 2, e + relabel(f, [0, 1] + list(range(n, n + m - 2)))
    if op == "series":  # root 1 of g = root 0 of h; new roots: 0 of g, 1 of h
        return n + m - 1, relabel(e, [0, 2] + list(range(3, n + 1))) + relabel(f, [2, 1] + list(range(n + 1, n + m - 1)))
    return n + m - 1, e + relabel(f, [0] + list(range(n, n + m - 1)))  # hang: root 0 shared


OPERATIONS = {"union": union, "series": series, "hang": hang}


def control() -> int:
    """Formula tables = tables by definition, for all parts on at most 5 vertices and some on 7 or 8."""
    parts = {2: [((2, []), False), ((2, [(0, 1)]), True)]}  # (graph, does it contain the edge between the roots)
    tables = {}

    def key(g):
        return g[0], tuple(sorted(tuple(sorted(e)) for e in g[1]))

    def table(g, kind: str):
        if (key(g), kind) not in tables:
            tables[key(g), kind] = from_definition(g[0], g[1], 0, 1, kind)
        return tables[key(g), kind]

    def compare(op: str, g, h):
        big = glue(op, g, h)
        for kind in ("iota", "gamma"):
            ours = OPERATIONS[op](table(g, kind), table(h, kind), kind)
            need(ours == table(big, kind), f"control: formula for {op} differs from the definition on {big}")
        return big

    seen = 0
    for n in range(3, 6):
        new = {}
        for k, m, op in [(k, n + 1 - k, op) for k in range(2, n) for op in ("series", "hang")] + [
            (k, n + 2 - k, "union") for k in range(3, n)
        ]:
            for (g, linked), (h, also) in product(parts[k], parts[m]):
                if op == "union" and linked and also:
                    continue  # would double the edge between the roots
                big = compare(op, g, h)
                seen += 1
                new.setdefault(key(big), (big, op != "series" and (linked or op == "union" and also)))
        for g, linked in list(new.values()):
            if not linked:
                big = compare("union", g, (2, [(0, 1)]))
                seen += 1
                new.setdefault(key(big), (big, True))
        parts[n] = list(new.values())
    # larger parts, picked by a fixed linear congruential sequence
    state = 20261224
    for i in range(60):
        state = (state * 1103515245 + 12345) % 2**31
        g, ge = parts[5][state % len(parts[5])]
        state = (state * 1103515245 + 12345) % 2**31
        h, he = parts[4][state // 7 % len(parts[4])]
        op = ("union", "series", "hang")[i % 3]
        if op == "union" and ge and he:
            continue
        compare(op, g, h)
        seen += 1
    return seen


# ---------------------------------------------------------------- 2. certificates


def entries(table):
    return [v for row in table for v in row]


def covered_by(x, p, factor: int) -> bool:
    """Is there an integer t with x.cost <= p.cost + factor * t and x.pack >= p.pack + t in every entry?"""
    room = INF
    for have, want in zip(entries(x[1]), entries(p[1])):
        if want > -INF:
            if have <= -INF:
                return False
            room = min(room, have - want)
    limit = factor * room
    for have, want in zip(entries(x[0]), entries(p[0])):
        if want < INF and (have >= INF or have - want > limit):
            return False
    return True


def integer(v) -> bool:
    return type(v) is int and abs(v) < 1000


def read_profiles(raw, kind: str, flagged: bool):
    """Each profile: {"cost": m x m, "pack": 3 x 3[, "linked": bool]}; null is an entry that claims nothing."""
    m = size(kind)
    need(type(raw) is list and len(raw) > 0, "no profiles")
    out = []
    for p in raw:
        need(type(p) is dict and set(p) == {"cost", "pack"} | ({"linked"} if flagged else set()), "profile keys")
        for name, k, blank in (("cost", m, INF), ("pack", 3, -INF)):
            t = p[name]
            need(type(t) is list and len(t) == k and all(type(r) is list and len(r) == k for r in t), f"{name} table shape")
            need(all(v is None or integer(v) for r in t for v in r), f"{name} table holds something other than small integers")
            need(any(v is not None for r in t for v in r), f"{name} table claims nothing")
        if flagged:
            need(type(p["linked"]) is bool, "linked must be true or false")
        table = (
            [[INF if v is None else v for v in r] for r in p["cost"]],
            [[-INF if v is None else v for v in r] for r in p["pack"]],
        )
        out.append((table, p.get("linked", True)))
    return out


def inside(x, linked: bool, profiles, factor: int, what: str) -> None:
    need(any(link == linked and covered_by(x, p, factor) for p, link in profiles), f"not covered: {what}")


def certificate_a(raw) -> int:
    """K4-free chordal graphs, iota <= rho. Parts do not contain the edge between their roots."""
    kind = "iota"
    profiles = read_profiles(raw, kind, False)
    closed = []
    for p, _ in profiles:
        q = union(p, EDGE[kind], kind)
        low, high = finish(q, kind)
        need(low < INF and high > -INF and low <= high, f"a profile allows iota - rho = {low - high}")
        closed.append(q)
    inside(EMPTY[kind], True, profiles, 1, "a single edge")
    n = len(profiles)
    for i, j in product(range(n), repeat=2):
        inside(series(closed[i], closed[j], kind), True, profiles, 1, f"series {i} {j}")
        inside(union(profiles[i][0], profiles[j][0], kind), True, profiles, 1, f"union {i} {j}")
        inside(hang(profiles[i][0], closed[j], kind), True, profiles, 1, f"hang {i} {j}")
        inside(mirror(hang(mirror(profiles[i][0]), closed[j], kind)), True, profiles, 1, f"hang at the other root {i} {j}")
    return n


def mirror(x):
    return [list(r) for r in zip(*x[0])], [list(r) for r in zip(*x[1])]


def certificate_b(raw) -> int:
    """Maximal outerplanar graphs other than the sun, gamma <= 2 rho - 1. Series only."""
    kind = "gamma"
    profiles = read_profiles(raw, kind, False)

    def step(x, y):
        return series(union(x, EDGE[kind], kind), union(y, EDGE[kind], kind), kind)

    for p, _ in profiles:
        low, high = finish(union(p, EDGE[kind], kind), kind)
        need(low < INF and high > -INF and low <= 2 * high - 1, "a profile allows gamma > 2 rho - 1")
    edge = EMPTY[kind]
    triangle = step(edge, edge)
    fan = step(triangle, triangle)
    parts = {"edge": edge, "triangle": triangle, "fan": fan, "sun1": step(edge, fan), "sun2": step(fan, edge)}
    named = {("edge", "edge"), ("triangle", "triangle"), ("edge", "fan"), ("fan", "edge")}
    for name, x in parts.items():
        low, high = finish(union(x, EDGE[kind], kind), kind)
        need((low == 2 * high) == name.startswith("sun") and low <= 2 * high, f"unexpected values for the part {name}")
    for x, y in product(parts, repeat=2):
        if (x, y) not in named:
            inside(step(parts[x], parts[y]), True, profiles, 2, f"{x} {y}")
    for name, x in parts.items():
        for j, (p, _) in enumerate(profiles):
            inside(step(x, p), True, profiles, 2, f"{name} {j}")
            inside(step(p, x), True, profiles, 2, f"{j} {name}")
    for (i, (p, _)), (j, (q, _)) in product(enumerate(profiles), repeat=2):
        inside(step(p, q), True, profiles, 2, f"{i} {j}")
    return len(profiles)


def certificate_c(raw) -> int:
    """Connected outerplanar graphs other than C5, iota <= 2 rho - 1. Parts may lack the edge between their roots."""
    kind = "iota"
    profiles = read_profiles(raw, kind, True)
    for p, linked in profiles:
        if linked:
            low, high = finish(p, kind)
            need(low < INF and high > -INF and low <= 2 * high - 1, "a profile allows iota > 2 rho - 1")

    def results(x, y):
        if not (x[1] or y[1]):
            return []  # c would lie in a component that misses both roots
        s = series(x[0], y[0], kind)
        return [("open", s, x[1] and y[1]), ("closed", union(s, EDGE[kind], kind), True)]

    edge = EDGE[kind]
    path3 = series(edge, edge, kind)
    path4 = series(edge, path3, kind)
    cycle5 = union(series(path3, path3, kind), edge, kind)
    parts = {"K2": (edge, True), "P3": (path3, True), "P4": (path4, True), "C5": (cycle5, True)}
    named = {
        ("K2", "K2", "open"): "P3",
        ("K2", "P3", "open"): "P4",
        ("P3", "K2", "open"): "P4",
        ("P3", "P3", "closed"): "C5",
        ("K2", "P4", "closed"): "C5",
        ("P4", "K2", "closed"): "C5",
    }
    for name, (x, _) in parts.items():
        low, high = finish(x, kind)
        need((low == 2 * high) == (name == "C5") and low <= 2 * high, f"unexpected values for the part {name}")
    inside(EMPTY[kind], False, profiles, 2, "two isolated roots")
    for x, y in product(parts, repeat=2):
        for shape, t, linked in results(parts[x], parts[y]):
            if (x, y, shape) in named:
                need(t == parts[named[x, y, shape]][0], f"the {shape} part {x} {y} is not {named[x, y, shape]}")
            else:
                inside(t, linked, profiles, 2, f"{x} {y} {shape}")
    for name, x in parts.items():
        for j, p in enumerate(profiles):
            for first, second in ((x, p), (p, x)):
                for shape, t, linked in results(first, second):
                    inside(t, linked, profiles, 2, f"{name} {j} {shape}")
    for (i, p), (j, q) in product(enumerate(profiles), repeat=2):
        for shape, t, linked in results(p, q):
            inside(t, linked, profiles, 2, f"{i} {j} {shape}")
    return len(profiles)


# ---------------------------------------------------------------- 3. example graphs, by exhaustive search


def neighbourhoods(n: int, edges) -> list[int]:
    closed = [1 << v for v in range(n)]
    for u, v in edges:
        closed[u] |= 1 << v
        closed[v] |= 1 << u
    return closed


def hitting(sets) -> int:
    """Least number of vertices that meet every set in the list (bit masks), by branching on a smallest set."""
    k = 0
    while True:

        def solve(left, budget: int) -> bool:
            if not left:
                return True
            if budget == 0:
                return False
            smallest = min(left, key=int.bit_count)
            while smallest:
                bit = smallest & -smallest
                smallest ^= bit
                if solve([s for s in left if not s & bit], budget - 1):
                    return True
            return False

        if solve(list(sets), k):
            return k
        k += 1


def parameters(n: int, edges) -> tuple[int, int, int]:
    """(iota, rho, gamma)."""
    closed = neighbourhoods(n, edges)

    def pack(v: int, used: int) -> int:
        best = 0
        for w in range(v, n):
            if not closed[w] & used:
                best = max(best, 1 + pack(w + 1, used | closed[w]))
        return best

    return hitting([closed[u] | closed[v] for u, v in edges]), pack(0, 0), hitting(closed)


def simple(n: int, edges) -> bool:
    return all(0 <= u < n and 0 <= v < n and u != v for u, v in edges) and len({frozenset(e) for e in edges}) == len(edges)


def is_mop(n: int, edges) -> bool:
    """2n - 3 edges, and removing degree-2 vertices with adjacent neighbours, each edge used at most twice, ends in an edge."""
    if n < 3 or not simple(n, edges) or len(edges) != 2 * n - 3:
        return False
    adj = {v: set() for v in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    triangles = {frozenset(e): 0 for e in edges}
    for a, b, c in combinations(range(n), 3):
        if b in adj[a] and c in adj[a] and c in adj[b]:
            for e in ((a, b), (a, c), (b, c)):
                triangles[frozenset(e)] += 1
    if max(triangles.values()) > 2:
        return False
    while len(adj) > 2:
        ear = next((v for v in adj if len(adj[v]) == 2 and max(adj[v]) in adj[min(adj[v])]), None)
        if ear is None:
            return False
        for w in adj.pop(ear):
            adj[w].remove(ear)
    return True


def is_outerplanar_with_order(n: int, edges, order) -> bool:
    """The vertices in this cyclic order: no two edges cross."""
    if not simple(n, edges) or sorted(order) != list(range(n)):
        return False
    place = {v: i for i, v in enumerate(order)}
    chords = [tuple(sorted((place[u], place[v]))) for u, v in edges]
    return not any(a < c < b < d or c < a < d < b for (a, b), (c, d) in combinations(chords, 2))


def connected(n: int, edges) -> bool:
    closed = neighbourhoods(n, edges)
    reached = 1
    while True:
        more = reached
        for v in range(n):
            if reached >> v & 1:
                more |= closed[v]
        if more == reached:
            return reached == (1 << n) - 1
        reached = more


def is_three_tree(n: int, edges) -> bool:
    """Removing vertices whose neighbourhood is a triangle ends in K4."""
    if n < 4 or not simple(n, edges):
        return False
    adj = {v: set() for v in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)

    def clique(vs) -> bool:
        return all(y in adj[x] for x, y in combinations(vs, 2))

    while len(adj) > 4:
        leaf = next((v for v in adj if len(adj[v]) == 3 and clique(adj[v])), None)
        if leaf is None:
            return False
        for w in adj.pop(leaf):
            adj[w].remove(leaf)
    return clique(adj)


def family_a(k: int):
    """A MOP on 4k vertices with iota = rho = k: ears u_i, w_i on every second outer edge x_i y_i of a fan on 2k vertices."""
    edges = [(i, i + 1) for i in range(2 * k - 1)] + [(0, i) for i in range(2, 2 * k)]
    for i in range(k):
        x, y, u, w = 2 * i, 2 * i + 1, 2 * k + 2 * i, 2 * k + 2 * i + 1
        edges += [(x, u), (y, u), (x, w), (u, w)]
    return 4 * k, edges


def family_b(k: int):
    """A MOP on 7k - 3 vertices with rho = k and gamma = 2k - 1 (PROOF.md, section 7)."""
    b, c, y, z = range(4)
    edges = [(c, b), (c, y), (y, b), (y, z), (z, b)]
    n = 4
    for _ in range(k - 1):
        a, p, q, r, s, u, v = range(n, n + 7)
        n += 7
        edges += [(p, s), (s, r), (p, r), (p, u), (u, s), (s, v), (v, r), (p, q), (q, r)]  # the sun
        edges += [(q, c), (p, c), (p, a), (a, c), (a, b)]
        c = a
    return n, edges


def family_c(k: int):
    """A connected outerplanar graph on 6k - 3 vertices with rho = k and iota = 2k - 1."""
    edges = [(0, 1), (0, 2), (1, 2)]
    n = 3
    order = [0, 1, 2]
    for _ in range(k - 1):
        c, *cycle = range(n, n + 6)
        n += 6
        edges += [(0, c), (c, cycle[0])] + [(cycle[i], cycle[(i + 1) % 5]) for i in range(5)]
        order += [c, *cycle]
    return n, edges, order


def examples(record) -> None:
    for k in range(1, FAMILIES + 1):
        n, edges = family_a(k)
        need(is_mop(n, edges) and parameters(n, edges)[:2] == (k, k), f"family A, k = {k}")
        n, edges = family_b(k)
        need(is_mop(n, edges) and parameters(n, edges)[1:] == (k, 2 * k - 1), f"family B, k = {k}")
        n, edges, order = family_c(k)
        good = is_outerplanar_with_order(n, edges, order) and connected(n, edges)
        need(good and parameters(n, edges)[:2] == (2 * k - 1, k), f"family C, k = {k}")
    sun = [(0, 1), (1, 2), (0, 2), (0, 3), (3, 1), (1, 4), (4, 2), (2, 5), (5, 0)]
    need(is_mop(6, sun) and parameters(6, sun) == (1, 1, 2), "the sun")
    need(parameters(5, [(i, (i + 1) % 5) for i in range(5)]) == (2, 1, 2), "C5")

    def graph(name: str, extra=()):
        raw = record[name]
        need(type(raw) is dict and set(raw) == {"n", "edges", *extra} and integer(raw["n"]), f"{name}: keys")
        edges = raw["edges"]
        need(type(edges) is list and all(type(e) is list and len(e) == 2 and all(map(integer, e)) for e in edges), f"{name}: edges")
        need(0 < raw["n"] <= 14, f"{name}: order")
        return raw["n"], [tuple(e) for e in edges]

    n, edges = graph("three_tree")
    need(n == 11 and is_three_tree(n, edges), "three_tree is not a 3-tree on 11 vertices")
    need(parameters(n, edges)[:2] == (2, 1), "three_tree does not have iota = 2 and rho = 1")
    n, edges = graph("outerplanar_double", ("order",))
    order = record["outerplanar_double"]["order"]
    need(type(order) is list and all(map(integer, order)), "outerplanar_double: order")
    need(n == 10 and is_outerplanar_with_order(n, edges, order) and connected(n, edges), "outerplanar_double is not as described")
    need(parameters(n, edges)[1:] == (2, 4), "outerplanar_double does not have rho = 2 and gamma = 4")

    text = record["large_mop"]
    need(type(text) is str and len(text) < 5000, "large_mop: a string is needed")
    need(mop_values(text) == (345, 35, 65, 101), "large_mop does not have n = 345, iota = 35, rho = 65, gamma = 101")


def mop_values(text: str) -> tuple[int, int, int, int]:
    """(n, iota, rho, gamma) of the graph that a bracket expression describes, from the tables.

    "e" is the edge between the roots a, b; "(XY)" is the triangle a, b, c with X on a, c and Y on c, b.
    So every expression other than "e" is a MOP rooted at an outer edge."""
    values = []
    order = 0
    for kind in ("iota", "gamma"):
        stack = []
        for symbol in text:
            if symbol == "e":
                stack.append((EDGE[kind], 2))
            elif symbol == ")":
                need(len(stack) >= 3 and stack[-3] == "(", "unbalanced expression")
                (y, m), (x, n) = stack.pop(), stack.pop()
                stack[-1] = (union(series(x, y, kind), EDGE[kind], kind), n + m - 1)
            else:
                need(symbol == "(", "unknown symbol in the expression")
                stack.append(symbol)
        need(len(stack) == 1 and stack[0] != "(", "unbalanced expression")
        order = stack[0][1]
        values.append(finish(stack[0][0], kind))
    need(values[0][1] == values[1][1], "two values of rho")
    return order, values[0][0], values[0][1], values[1][0]


STATEMENTS = {
    "certificate_a": "a list of {a} profiles meets the conditions of PROOF.md, section 4 (iota <= rho for K4-free chordal graphs)",
    "certificate_b": "a list of {b} profiles meets the conditions of PROOF.md, section 5 (gamma <= 2 rho - 1 for maximal outerplanar graphs other than the sun)",
    "certificate_c": "a list of {c} profiles meets the conditions of PROOF.md, section 6 (iota <= 2 rho - 1 for connected outerplanar graphs other than C5)",
    "three_tree": "there is a 3-tree on 11 vertices with isolation number 2 and packing number 1",
    "outerplanar_double": "there is a connected outerplanar graph on 10 vertices with domination number 4 and packing number 2",
    "large_mop": "there is a maximal outerplanar graph on 345 vertices with domination number 101, isolation number 35 and packing number 65",
}


def check(record) -> list[str]:
    keys = {"statements", "certificate_a", "certificate_b", "certificate_c", "three_tree", "outerplanar_double", "large_mop"}
    need(type(record) is dict and set(record) == keys, "keys of the record")
    examples(record)
    counts = {
        "a": certificate_a(record["certificate_a"]),
        "b": certificate_b(record["certificate_b"]),
        "c": certificate_c(record["certificate_c"]),
    }
    said = {name: text.format(**counts) for name, text in STATEMENTS.items()}
    need(record["statements"] == said, "the recorded statements are not the ones checked here")
    return list(said.values())


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        lines = check(record)
        compared = control()
    except (Rejected, OSError, ValueError, KeyError, TypeError) as error:
        print(f"REJECTED {path}: {error}")
        return 1
    print(f"formulas = definition on {compared} gluings")
    for line in lines:
        print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
