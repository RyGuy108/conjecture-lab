#!/usr/bin/env python3
"""Independent check of problems/gated_transversals_cubic (review by account D, 2026-12-25).

Written from STATEMENT.md and PROOF.md only, before the folder's programs were read. Python standard
library, integers and Fractions only; nothing is imported from problems/. It reads two data files of the
folder, and only in the parts named: result.json (the four recorded graphs, part `five`) and
multigraphs.txt (part `compare`, after this program has made its own list).

    python3 gated_transversals_cubic_fable_check.py                 # statements of PROOF.md on small cases
    python3 gated_transversals_cubic_fable_check.py --self-test     # wrong versions of the statements must be noticed
    python3 gated_transversals_cubic_fable_check.py --part lemma8   # own list of cubic multigraphs to 12 vertices + mass formula
    python3 gated_transversals_cubic_fable_check.py --part lemma9 --procs 2 --time-limit 7200
    python3 gated_transversals_cubic_fable_check.py --part five     # T(K_4) and the four recorded graphs have no colouring
    python3 gated_transversals_cubic_fable_check.py --part direct --direct-max 16
    python3 gated_transversals_cubic_fable_check.py --part compare  # multigraphs.txt against the own list
    python3 gated_transversals_cubic_fable_check.py --part gated    # against Theorem 4.2 of the source, all simple cubic graphs to 12 vertices

Every statement is computed from the definitions (distances by breadth-first search, colourings by
enumeration); no value is taken from a formula of PROOF.md except to compare with it. The exit code is 1 if a
statement failed or a run did not finish.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import sys
import time
from collections import Counter, deque
from fractions import Fraction
from pathlib import Path

INF = 10**9
FREE, A, B, C = 0, 1, 2, 3
T = {A: 3, B: 3, C: 4}
PACKING = (1, 1, 3, 3, 4)
ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "problems" / "gated_transversals_cubic"

tests: Counter = Counter()
failures: Counter = Counter()
DEADLINE = [float("inf")]


class OutOfTime(Exception):
    pass


def tick() -> None:
    if time.time() > DEADLINE[0]:
        raise OutOfTime


def test(ok: bool, name: str, what: object = "") -> bool:
    tests[name] += 1
    if not ok:
        failures[name] += 1
        if failures[name] < 4:
            print("FAIL", name, what, flush=True)
    return ok


# ---------------------------------------------------------------- graphs and the definitions of STATEMENT.md


def make_adj(n: int, edges) -> list[list[int]]:
    adj: list[set[int]] = [set() for _ in range(n)]
    for x, y in edges:
        if x == y or y in adj[x]:
            raise ValueError("not a simple graph")
        adj[x].add(y)
        adj[y].add(x)
    return [sorted(a) for a in adj]


def edges_of(adj) -> list[tuple[int, int]]:
    return [(x, y) for x in range(len(adj)) for y in adj[x] if x < y]


def bfs(adj, s: int) -> list[int]:
    dist = [INF] * len(adj)
    dist[s] = 0
    queue = deque([s])
    while queue:
        x = queue.popleft()
        for y in adj[x]:
            if dist[y] == INF:
                dist[y] = dist[x] + 1
                queue.append(y)
    return dist


def all_dist(adj) -> list[list[int]]:
    return [bfs(adj, s) for s in range(len(adj))]


def connected(adj) -> bool:
    return len(adj) > 0 and max(bfs(adj, 0)) < INF


def subcubic(adj) -> bool:
    return all(len(a) <= 3 for a in adj)


def claw_free(adj) -> bool:
    for v, nb in enumerate(adj):
        for x, y, z in itertools.combinations(nb, 3):
            if y not in adj[x] and z not in adj[x] and z not in adj[y]:
                return False
    return True


def triangles(adj) -> list[tuple[int, int, int]]:
    return [(x, y, z) for x in range(len(adj)) for y in adj[x] if y > x for z in adj[y] if z > y and z in adj[x]]


def free_cycle(adj, label, any_cycle: bool):
    """A cycle of free vertices (an odd one unless any_cycle), as a list of vertices, or None."""
    n = len(adj)
    depth = [-1] * n
    parent = [-1] * n
    for r in range(n):
        if label[r] != FREE or depth[r] >= 0:
            continue
        depth[r] = 0
        queue = deque([r])
        while queue:
            x = queue.popleft()
            for y in adj[x]:
                if label[y] != FREE:
                    continue
                if depth[y] < 0:
                    depth[y] = depth[x] + 1
                    parent[y] = x
                    queue.append(y)
                elif parent[x] != y and parent[y] != x and (any_cycle or depth[y] == depth[x]):
                    px, py = [x], [y]
                    while px[-1] != py[-1]:
                        if depth[px[-1]] >= depth[py[-1]]:
                            px.append(parent[px[-1]])
                        else:
                            py.append(parent[py[-1]])
                    return px + py[-2::-1]
    return None


def is_colouring(adj, label, dist=None, forest: bool = False) -> bool:
    """PROOF.md, Section 0: classes A, B, C at distances > 3, 3, 4 and the rest bipartite (a forest if asked)."""
    n = len(adj)
    if len(label) != n or any(x not in (FREE, A, B, C) for x in label):
        return False
    dist = dist or all_dist(adj)
    for x in range(n):
        if label[x] != FREE:
            for y in range(x + 1, n):
                if label[y] == label[x] and dist[x][y] <= T[label[x]]:
                    return False
    return free_cycle(adj, label, forest) is None


def is_packing(adj, cls, dist=None) -> bool:
    """STATEMENT.md: a (1,1,3,3,4)-packing colouring, cls[v] in 0..4."""
    n = len(adj)
    dist = dist or all_dist(adj)
    return all(cls[x] != cls[y] or dist[x][y] > PACKING[cls[x]] for x in range(n) for y in range(x + 1, n))


def to_packing(adj, label) -> list[int]:
    """The five classes that belong to a colouring (A, B, C): the two sides of the free part, then A, B, C."""
    n = len(adj)
    cls = [-1] * n
    for v in range(n):
        if label[v] != FREE:
            cls[v] = label[v] + 1
    for r in range(n):
        if cls[r] == -1:
            cls[r] = 0
            queue = deque([r])
            while queue:
                x = queue.popleft()
                for y in adj[x]:
                    if label[y] == FREE and cls[y] == -1:
                        cls[y] = 1 - cls[x]
                        queue.append(y)
    return cls


def colourings(adj, dist=None) -> list[tuple[int, ...]]:
    """All colourings (A, B, C) of a graph, by enumeration."""
    n = len(adj)
    dist = dist or all_dist(adj)
    label = [FREE] * n
    out = []

    def rec(v: int) -> None:
        if v == n:
            if free_cycle(adj, label, False) is None:
                out.append(tuple(label))
            return
        rec(v + 1)
        for X in (A, B, C):
            if all(label[x] != X or dist[x][v] > T[X] for x in range(v)):
                label[v] = X
                rec(v + 1)
        label[v] = FREE

    rec(0)
    return out


def has_packing_brute(adj) -> bool:
    """Existence of a (1,1,3,3,4)-packing colouring straight from STATEMENT.md, five classes, no bipartite test."""
    n = len(adj)
    dist = all_dist(adj)
    cls = [-1] * n

    def rec(v: int) -> bool:
        if v == n:
            return True
        for k in range(5):
            if all(cls[x] != k or dist[x][v] > PACKING[k] for x in range(v)):
                cls[v] = k
                if rec(v + 1):
                    return True
        cls[v] = -1
        return False

    return rec(0)


class TooLong(Exception):
    pass


def solve(adj, forest: bool = False, dist=None, t_c: int = 4):
    """A colouring (a forest colouring if asked) or None. The answer None comes only from the last, unlimited
    search, which is exhaustive; the earlier searches are the same search with a limit and a shuffled order,
    to find a colouring quickly when one exists. A colouring that is returned is checked by the caller."""
    dist = dist or all_dist(adj)
    for attempt, limit in enumerate((400, 1500, 5000, 15000, 40000)):
        try:
            return search(adj, forest, dist, t_c, limit, random.Random(attempt) if attempt else None)
        except TooLong:
            pass
    return search(adj, forest, dist, t_c, None, None)


def search(adj, forest: bool, dist, t_c: int, limit, rng):
    """Exhaustive when limit is None: every colouring must put a vertex of A, B or C on each odd cycle
    (each cycle, for a forest colouring) of free vertices, and the search branches on such a cycle."""
    n = len(adj)
    nodes = [0]
    reach = {A: 3, B: 3, C: t_c}
    near = {k: [[y for y in range(n) if y != x and dist[x][y] <= k] for x in range(n)] for k in {3, t_c}}
    tris = triangles(adj)
    label = [FREE] * n
    blocked = [None, [0] * n, [0] * n, [0] * n]
    stay = [False] * n
    count = [0, 0, 0, 0]

    def options(v: int) -> list[int]:
        if stay[v] or label[v] != FREE:
            return []
        return [X for X in (A, B, C) if blocked[X][v] == 0 and not (X == B and count[A] == 0)]

    def pick():
        best = None
        for tri in tris:
            if label[tri[0]] == FREE and label[tri[1]] == FREE and label[tri[2]] == FREE:
                opts = [(v, options(v)) for v in tri]
                size = sum(len(o) for _, o in opts)
                if best is None or size < best[0]:
                    best = (size, opts)
                    if size == 0:
                        break
        if best is not None:
            return best[1]
        cyc = free_cycle(adj, label, forest)
        if cyc is None:
            return None
        return [(v, options(v)) for v in cyc]

    def rec() -> bool:
        tick()
        nodes[0] += 1
        if limit is not None and nodes[0] > limit:
            raise TooLong
        opts = pick()
        if opts is None:
            return True
        if rng is not None:
            opts = [(v, rng.sample(classes, len(classes))) for v, classes in rng.sample(opts, len(opts))]
        marked = []
        for v, classes in opts:
            for X in classes:
                label[v] = X
                count[X] += 1
                for y in near[reach[X]][v]:
                    blocked[X][y] += 1
                if rec():
                    return True
                label[v] = FREE
                count[X] -= 1
                for y in near[reach[X]][v]:
                    blocked[X][y] -= 1
            if not stay[v]:
                stay[v] = True
                marked.append(v)
        for v in marked:
            stay[v] = False
        return False

    return list(label) if rec() else None


# ---------------------------------------------------------------- units, strings, pieces (PROOF.md, Section 1)


class Builder:
    def __init__(self, n: int = 0, edges=()) -> None:
        self.n = n
        self.edges = list(edges)

    def new(self, k: int) -> list[int]:
        self.n += k
        return list(range(self.n - k, self.n))

    def edge(self, x: int, y: int) -> None:
        self.edges.append((x, y))

    def unit(self, kind: str) -> tuple[int, int]:
        """A unit with its two ports: a path vertex, a triangle (two corners), a diamond (its two terminals)."""
        if kind == "p":
            (a,) = self.new(1)
            return a, a
        if kind == "t":
            a, b, c = self.new(3)
            self.edges += [(a, b), (b, c), (a, c)]
            return a, b
        if kind == "D":
            a, b, c, d = self.new(4)
            self.edges += [(a, b), (a, c), (b, c), (b, d), (c, d)]
            return a, d
        raise ValueError(kind)

    def string(self, word: str) -> tuple[int, int]:
        ports = [self.unit(k) for k in word]
        for (_, out), (into, _) in zip(ports, ports[1:]):
            self.edge(out, into)
        return ports[0][0], ports[-1][1]

    def join(self, u: int, v: int, word: str) -> None:
        if not word:
            self.edge(u, v)
            return
        first, last = self.string(word)
        self.edge(u, first)
        self.edge(last, v)

    def adj(self) -> list[list[int]]:
        return make_adj(self.n, self.edges)


def string_graph(word: str):
    """The string of a word alone, with its first and last port."""
    b = Builder()
    first, last = b.string(word)
    return b.adj(), first, last


def piece_s():
    """Lemma 4(b): a triangle x, y, z with an end triangle joined to z; ports x and y."""
    b = Builder()
    x, y, z = b.new(3)
    b.edges += [(x, y), (y, z), (x, z)]
    a, _ = b.unit("t")
    b.edge(z, a)
    return b.adj(), x, y


def two_port(name: str):
    return piece_s() if name == "s" else string_graph(name)


def pendant(name: str):
    """A pendant piece with its root: t', D', wt' (string w, then an end triangle), L(w)."""
    b = Builder()
    if name == "t'":
        a, _ = b.unit("t")
        return b.adj(), a
    if name == "D'":
        a, _ = b.unit("D")
        return b.adj(), a
    if name.startswith("L("):
        x, y, z = b.new(3)
        b.edges += [(x, y), (y, z), (x, z)]
        b.join(x, y, name[2:-1])
        return b.adj(), z
    assert name.endswith("t'")
    first, last = b.string(name[:-2])
    a, _ = b.unit("t")
    b.edge(last, a)
    return b.adj(), first


def glue(k_adj, u: int, v: int, piece):
    """K[u, w, v]: the vertices of K first, then those of the piece in their own order. piece None is the empty word."""
    k = len(k_adj)
    b = Builder(k, edges_of(k_adj))
    if piece is None:
        b.edge(u, v)
    else:
        adj, first, last = piece
        b.new(len(adj))
        b.edges += [(k + x, k + y) for x, y in edges_of(adj)]
        b.edge(u, k + first)
        b.edge(k + last, v)
    return b.adj()


def glue_pendant(k_adj, u: int, piece):
    k = len(k_adj)
    adj, r = piece
    b = Builder(k, edges_of(k_adj))
    b.new(len(adj))
    b.edges += [(k + x, k + y) for x, y in edges_of(adj)]
    b.edge(u, k + r)
    return b.adj()


def theta_formula(word: str) -> int:
    return 1 + sum({"p": 1, "t": 2, "D": 3}[k] for k in word)


def theta_measured(piece) -> int:
    """The distance from u to v through the piece when K has the two vertices u, v and no edge."""
    return bfs(glue([[], []], 0, 1, piece), 0)[1]


# ---------------------------------------------------------------- profiles (PROOF.md, Section 2)


def joint_of(adj, first: int, last: int, label):
    if label[first] != FREE or label[last] != FREE:
        return None
    depth = {first: 0}
    queue = deque([first])
    while queue:
        x = queue.popleft()
        for y in adj[x]:
            if label[y] == FREE and y not in depth:
                depth[y] = depth[x] + 1
                queue.append(y)
    return depth[last] % 2 if last in depth else None


def profile(adj, dist, first: int, last: int, label, caps=(1, 1, 0)):
    """(a, b, c for A, B, C; joint) of a colouring of a string, from the definitions. caps are added to T_X."""
    out = []
    for X in (A, B, C):
        xs = [v for v in range(len(adj)) if label[v] == X]
        out.append(min([1 + dist[first][x] for x in xs] + [T[X] + caps[0]]))
        out.append(min([1 + dist[x][last] for x in xs] + [T[X] + caps[1]]))
        out.append(min([2 + dist[first][x] + dist[y][last] for x in xs for y in xs if x != y] + [T[X] + caps[2]]))
    return tuple(out), joint_of(adj, first, last, label)


EPS_PROFILE = ((4, 4, 3, 4, 4, 3, 5, 5, 4), 1)


def better(new, old) -> bool:
    return all(x >= y for x, y in zip(new[0], old[0])) and (new[1] is None or new[1] == old[1])


_string_cache: dict = {}


def string_data(name: str):
    """(piece, distances, list of (colouring, profile)) for a word or for s."""
    if name not in _string_cache:
        if name == "":
            _string_cache[name] = (None, None, [((), EPS_PROFILE)])
        else:
            piece = two_port(name)
            dist = all_dist(piece[0])
            cols = [(c, profile(piece[0], dist, piece[1], piece[2], c)) for c in colourings(piece[0], dist)]
            _string_cache[name] = (piece, dist, cols)
    return _string_cache[name]


def dominates(new: str, old: str, rule=better) -> bool:
    news = {p for _, p in string_data(new)[2]}
    olds = {p for _, p in string_data(old)[2]}
    return theta_measured(string_data(new)[0]) >= theta_measured(string_data(old)[0]) and all(
        any(rule(p, q) for p in news) for q in olds
    )


def pendant_profile(adj, dist, r: int, label):
    return tuple(min([1 + dist[r][x] for x in range(len(adj)) if label[x] == X] + [T[X] + 1]) for X in (A, B, C))


_pendant_cache: dict = {}


def pendant_data(name: str):
    if name not in _pendant_cache:
        adj, r = pendant(name)
        dist = all_dist(adj)
        _pendant_cache[name] = ((adj, r), dist, [(c, pendant_profile(adj, dist, r, c)) for c in colourings(adj, dist)])
    return _pendant_cache[name]


def pendant_dominates(new: str, old: str) -> bool:
    news = {p for _, p in pendant_data(new)[2]}
    return all(any(all(x >= y for x, y in zip(p, q)) for p in news) for q in {p for _, p in pendant_data(old)[2]})


TABLE1 = [("pp", ""), ("pt", "t"), ("pDp", "D"), ("Dt", "tt"), ("pDDp", "DD"), ("DDD", "t"), ("tttt", "tt"), ("DDpD", "t")]
FACTORS = sorted({w for w, _ in TABLE1} | {w[::-1] for w, _ in TABLE1})
TABLE2 = [(p, "t'") for p in ("D'", "pt'", "tt'", "Dt'", "L(pp)", "L(t)", "L(D)", "L(Dp)", "L(DDp)", "L(DpD)", "L(ttt)")]
TABLE2.append(("L(DD)", "L(tt)"))
W12 = {"", "p", "t", "D", "Dp", "pD", "tt", "DD", "DDp", "pDD", "DpD", "ttt"}


def labelled_graphs(k: int):
    pairs = list(itertools.combinations(range(k), 2))
    for mask in range(1 << len(pairs)):
        yield make_adj(k, [p for i, p in enumerate(pairs) if mask >> i & 1])


def spread(items: list, cap: int) -> list:
    if cap <= 0 or len(items) <= cap:
        return items
    return [items[i * len(items) // cap] for i in range(cap)]


def lemma2_on(k_adj, new: str, old: str, cap: int, rule=better, tag: str = "") -> None:
    """Lemma 2 and the three distance formulas of its proof on K[0, w, 1], straight from the definitions."""
    k = len(k_adj)
    piece, dw, new_cols = string_data(new)
    old_piece, old_dw, _ = string_data(old)
    g0 = glue(k_adj, 0, 1, old_piece)
    g = glue(k_adj, 0, 1, piece)
    dk, dg = all_dist(k_adj), all_dist(g)
    first, last = piece[1], piece[2]
    theta = theta_measured(piece)
    for x in range(k):
        for y in range(k):
            through = min(dk[x][0] + theta + dk[1][y], dk[x][1] + theta + dk[0][y])
            test(min(dg[x][y], INF) == min(dk[x][y], through, INF), tag + "Lemma 2 (i): distance between two vertices of K")
        for s in range(len(piece[0])):
            want = min(dk[x][0] + 1 + dw[first][s], dk[x][1] + 1 + dw[s][last])
            test(min(dg[x][k + s], INF) == min(want, INF), tag + "Lemma 2 (ii): distance from K into the string")
    for s in range(len(piece[0])):
        for r in range(len(piece[0])):
            if r != s:
                around = min(2 + dw[first][s] + dk[0][1] + dw[r][last], 2 + dw[first][r] + dk[0][1] + dw[s][last])
                test(dg[k + s][k + r] == min(dw[s][r], around), tag + "Lemma 2 (iii): distance inside the string")
    seen = set()
    for c0 in colourings(g0):
        rest = c0[k:]
        prof = profile(old_piece[0], old_dw, old_piece[1], old_piece[2], rest) if old else EPS_PROFILE
        if old:
            test(is_colouring(old_piece[0], rest, old_dw), tag + "Lemma 2: the restriction to the string is a colouring")
        if (c0[:k], prof) in seen:
            continue
        seen.add((c0[:k], prof))
        good = [c for c, p in new_cols if rule(p, prof)]
        test(bool(good), tag + "Lemma 2: a colouring of the longer string with a profile at least as good exists")
        for c in spread(good, cap):
            test(is_colouring(g, c0[:k] + c, dg), tag + "Lemma 2: K-part + at-least-as-good string colouring is a colouring", (edges_of(k_adj), new, old, c0, c))


def lemma3_on(k_adj, new: str, old: str, cap: int) -> None:
    k = len(k_adj)
    (adj, r), dp, new_cols = pendant_data(new)
    (old_adj, old_r), old_dp, _ = pendant_data(old)
    g0 = glue_pendant(k_adj, 0, (old_adj, old_r))
    g = glue_pendant(k_adj, 0, (adj, r))
    dk, dg = all_dist(k_adj), all_dist(g)
    for x in range(k):
        for s in range(len(adj)):
            test(min(dg[x][k + s], INF) == min(dk[x][0] + 1 + dp[r][s], INF), "Lemma 3: d(x, x') = d_K(x, u) + d(u, x')")
        for y in range(k):
            test(dg[x][y] == dk[x][y], "Lemma 3: distances within K do not change")
    for s in range(len(adj)):
        for q in range(len(adj)):
            test(dg[k + s][k + q] == dp[s][q], "Lemma 3: distances within P do not change")
    seen = set()
    for c0 in colourings(g0):
        prof = pendant_profile(old_adj, old_dp, old_r, c0[k:])
        test(is_colouring(old_adj, c0[k:], old_dp), "Lemma 3: the restriction to the piece is a colouring")
        if (c0[:k], prof) in seen:
            continue
        seen.add((c0[:k], prof))
        good = [c for c, p in new_cols if all(x >= y for x, y in zip(p, prof))]
        test(bool(good), "Lemma 3: a colouring of the larger piece with a profile at least as good exists")
        for c in spread(good, cap):
            test(is_colouring(g, c0[:k] + c, dg), "Lemma 3: K-part + at-least-as-good piece colouring is a colouring")


# ---------------------------------------------------------------- canonical forms, automorphisms, multigraphs


def canon(n: int, mult: dict):
    """Smallest edge list over all numberings got by refinement and singling out, and the numberings that give it.
    mult maps (i, j) with i <= j to a multiplicity; (i, i) is a loop (also used as a mark on a vertex)."""
    nb: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    loops = [0] * n
    for (i, j), m in mult.items():
        if i == j:
            loops[i] = m
        else:
            nb[i].append((j, m))
            nb[j].append((i, m))
    items = list(mult.items())
    best: list = [None]
    labs: list[tuple[int, ...]] = []

    def refine(col: list[int]) -> list[int]:
        classes = len(set(col))
        while True:
            sig = [(col[v], tuple(sorted((col[w], m) for w, m in nb[v]))) for v in range(n)]
            order = {s: i for i, s in enumerate(sorted(set(sig)))}
            col = [order[s] for s in sig]
            if len(order) == classes:
                return col
            classes = len(order)

    def rec(col: list[int]) -> None:
        col = refine(col)
        k = max(col) + 1
        if k == n:
            cert = tuple(sorted((min(col[i], col[j]), max(col[i], col[j]), m) for (i, j), m in items))
            if best[0] is None or cert < best[0]:
                best[0] = cert
                labs.clear()
            if cert == best[0]:
                labs.append(tuple(col))
            return
        size = [0] * k
        for c in col:
            size[c] += 1
        target = next(c for c in range(k) if size[c] > 1)
        for v in range(n):
            if col[v] == target:
                new = [2 * c + 1 for c in col]
                new[v] = 2 * target
                rec(new)

    first = sorted({(loops[v], len(nb[v])) for v in range(n)})
    rec([first.index((loops[v], len(nb[v]))) for v in range(n)])
    return best[0], labs


def simple_canon(adj, marks: dict | None = None):
    mult = {e: 1 for e in edges_of(adj)}
    for v, m in (marks or {}).items():
        mult[v, v] = m
    return canon(len(adj), mult)[0]


def automorphisms(n: int, mult: dict) -> list[tuple[int, ...]]:
    """All vertex permutations that keep every multiplicity (loops too), by plain backtracking."""
    m = [[0] * n for _ in range(n)]
    for (i, j), k in mult.items():
        m[i][j] = m[j][i] = k
    out = []
    img = [-1] * n
    used = [False] * n

    def rec(v: int) -> None:
        if v == n:
            out.append(tuple(img))
            return
        for w in range(n):
            if not used[w] and m[w][w] == m[v][v] and all(m[v][x] == m[w][img[x]] for x in range(v)):
                img[v] = w
                used[w] = True
                rec(v + 1)
                used[w] = False
        img[v] = -1

    rec(0)
    return out


def multi_connected(n: int, mult: dict) -> bool:
    adj = [set() for _ in range(n)]
    for i, j in mult:
        adj[i].add(j)
        adj[j].add(i)
    return connected([sorted(a) for a in adj])


def multi_degrees(n: int, mult: dict) -> list[int]:
    deg = [0] * n
    for (i, j), m in mult.items():
        deg[i] += m
        deg[j] += m  # a loop (i == j) adds 2
    return deg


def grow(n: int, mult: dict):
    """Cubic multigraphs on n + 2 vertices from one on n vertices. Completeness is NOT taken from this:
    it is tested afterwards by the mass formula of Lemma 8."""
    inst = [e for e, m in mult.items() for _ in range(m)]
    a, b = n, n + 1

    def changed(remove, add) -> dict:
        d = dict(mult)
        for e in remove:
            d[e] -= 1
            if d[e] == 0:
                del d[e]
        for x, y in add:
            e = (min(x, y), max(x, y))
            d[e] = d.get(e, 0) + 1
        return d

    seen = set()
    for x in range(len(inst)):
        (i, j) = inst[x]
        if inst[x] not in seen:
            yield changed([inst[x]], [(i, a), (a, b), (a, b), (b, j)])
            yield changed([inst[x]], [(i, a), (a, j), (a, b), (b, b)])
        for y in range(x + 1, len(inst)):
            key = (inst[x], inst[y])
            if key in seen:
                continue
            seen.add(key)
            (k, l) = inst[y]
            yield changed([inst[x], inst[y]], [(i, a), (a, j), (k, b), (b, l), (a, b)])
        seen.add(inst[x])


def double_factorial(k: int) -> int:
    return math.prod(range(k, 0, -2)) if k > 0 else 1


def connected_matchings(nmax: int) -> dict[int, int]:
    """c_n of Lemma 8 by its recurrence."""
    total = lambda n: 0 if n % 2 else double_factorial(3 * n - 1)  # noqa: E731
    c: dict[int, int] = {}
    for n in range(1, nmax + 1):
        c[n] = total(n) - sum(math.comb(n - 1, k - 1) * c[k] * total(n - k) for k in range(1, n))
    return c


def stabiliser_formula(n: int, mult: dict, aut: int) -> int:
    out = aut
    for (i, j), m in mult.items():
        out *= 2**m * math.factorial(m) if i == j else math.factorial(m)
    return out


def mass(n: int, graphs: list[dict], auts: list[int], formula=stabiliser_formula) -> Fraction:
    return sum((Fraction(math.factorial(n) * 6**n, formula(n, g, a)) for g, a in zip(graphs, auts)), Fraction(0))


def cubic_multigraphs(nmax: int, log=print) -> dict[int, list[tuple[dict, int, tuple]]]:
    """For n = 2, 4, ..., nmax: (multigraph, |Aut|, canonical form) of every connected cubic multigraph found."""
    lists: dict[int, list] = {}
    level = {}
    for g in ({(0, 1): 3}, {(0, 0): 1, (0, 1): 1, (1, 1): 1}):
        level[canon(2, g)[0]] = g
    n = 2
    while True:
        lists[n] = []
        for cert, g in sorted(level.items()):
            tick()
            lists[n].append((g, len(automorphisms(n, g)), cert))
        log(f"  own list: {len(lists[n])} connected cubic multigraphs on {n} vertices", flush=True)
        if n >= nmax:
            return lists
        nxt = {}
        for g, _, _ in lists[n]:
            tick()
            for h in grow(n, g):
                if multi_connected(n + 2, h):
                    nxt.setdefault(canon(n + 2, h)[0], h)
        level = nxt
        n += 2


# ---------------------------------------------------------------- instances of Lemma 9

WORDS6 = ("", "t", "D", "tt", "DD", "ttt")
COST = {"p": 1, "t": 3, "D": 4}


def word_size(word: str) -> int:
    return sum(COST[k] for k in word)


def expand(n: int, mult: dict, words: dict, loop_word: str = "tt") -> list[list[int]]:
    """T(H) with a word in each link; words[(i, j)] is a tuple with one word for each parallel edge."""
    b = Builder()
    corner = []
    for _ in range(n):
        x, y, z = b.new(3)
        b.edges += [(x, y), (y, z), (x, z)]
        corner.append([x, y, z])
    for (i, j), m in sorted(mult.items()):
        if i == j:
            b.join(corner[i].pop(), corner[i].pop(), loop_word)
        else:
            for w in words[i, j]:
                b.join(corner[i].pop(), corner[j].pop(), w)
    return b.adj()


def instances(n: int, mult: dict, auts: list[tuple[int, ...]], max_order: int = 36, reduce: bool = True):
    """One assignment of the six words from each orbit of the automorphisms (all of them if not reduce)."""
    pairs = sorted(e for e in mult if e[0] != e[1])
    budget = max_order - 3 * n - 6 * sum(1 for e in mult if e[0] == e[1])
    index = {e: i for i, e in enumerate(pairs)}
    images = [[index[min(g[i], g[j]), max(g[i], g[j])] for i, j in pairs] for g in auts] if reduce else []
    choices = {m: list(itertools.combinations_with_replacement(range(6), m)) for m in (1, 2, 3)}
    sizes = [word_size(w) for w in WORDS6]
    cur: list = []

    def rec(i: int, left: int):
        if i == len(pairs):
            a = tuple(cur)
            for image in images:
                moved = [None] * len(pairs)
                for k, t in enumerate(image):
                    moved[t] = a[k]
                if tuple(moved) < a:
                    return
            yield {e: tuple(WORDS6[x] for x in a[index[e]]) for e in pairs}
            return
        for choice in choices[mult[pairs[i]]]:
            cost = sum(sizes[x] for x in choice)
            if cost <= left:
                cur.append(choice)
                yield from rec(i + 1, left - cost)
                cur.pop()

    if budget >= 0:
        yield from rec(0, budget)


def from_graph6(text: str) -> list[list[int]]:
    data = [ord(ch) - 63 for ch in text.strip()]
    n = data[0]
    assert n < 63
    bits = [d >> s & 1 for d in data[1:] for s in (5, 4, 3, 2, 1, 0)]
    pairs = [(i, j) for j in range(n) for i in range(j)]
    assert len(bits) >= len(pairs) and not any(bits[len(pairs) :])
    return make_adj(n, [p for p, bit in zip(pairs, bits) if bit])


def contract_triangles(adj):
    """For a graph whose vertex set is a disjoint union of triangles: the multigraph of the triangles, or None."""
    tris = triangles(adj)
    owner = {}
    for i, tri in enumerate(tris):
        for v in tri:
            if v in owner:
                return None
            owner[v] = i
    if len(owner) != len(adj):
        return None
    mult: dict = {}
    for x, y in edges_of(adj):
        if owner[x] != owner[y]:
            e = (min(owner[x], owner[y]), max(owner[x], owner[y]))
            mult[e] = mult.get(e, 0) + 1
    return len(tris), mult, tris


def transversal_exists(adj, tris, dist, t_c: int = 4) -> bool:
    """Is there one vertex with one class in each triangle that meets the distance conditions? (Lemma 10)"""
    reach = {A: 3, B: 3, C: t_c}
    order = [0]
    while len(order) < len(tris):  # triangles in an order in which each is near an earlier one
        order.append(min((i for i in range(len(tris)) if i not in order), key=lambda i: min(dist[tris[i][0]][tris[j][0]] for j in order)))
    chosen: list[tuple[int, int]] = []

    def rec(i: int) -> bool:
        if i == len(order):
            return True
        tick()
        for v in tris[order[i]]:
            for X in (A, B, C):
                if X == B and not any(Y == A for _, Y in chosen):
                    continue
                if all(Y != X or dist[v][w] > reach[X] for w, Y in chosen):
                    chosen.append((v, X))
                    if rec(i + 1):
                        return True
                    chosen.pop()
        return False

    return rec(0)


def bridges(adj) -> int:
    count = 0
    for x, y in edges_of(adj):
        rest = make_adj(len(adj), [e for e in edges_of(adj) if e != (x, y)])
        count += not connected(rest)
    return count


# ---------------------------------------------------------------- all small graphs, and Lemma 1 on them


def small_graphs(nmax: int, log=None) -> dict[int, list[list[list[int]]]]:
    """Every connected claw-free subcubic graph on 1..nmax vertices, one from each isomorphism class, made by
    adding one vertex at a time (a connected graph has a vertex whose removal leaves it connected)."""
    out = {1: [[[]]]}
    for n in range(1, nmax):
        found = {}
        for adj in out[n]:
            tick()
            low = [v for v in range(n) if len(adj[v]) < 3]
            for k in (1, 2, 3):
                for nbrs in itertools.combinations(low, k):
                    if k == 3 and not any(y in adj[x] for x, y in itertools.combinations(nbrs, 2)):
                        continue
                    if any(len(adj[x]) == 2 and adj[x][1] not in adj[adj[x][0]] and not set(adj[x]) & set(nbrs) for x in nbrs):
                        continue
                    new = make_adj(n + 1, edges_of(adj) + [(x, n) for x in nbrs])
                    found.setdefault(simple_canon(new), new)
        out[n + 1] = [found[k] for k in sorted(found)]
        if log:
            log(f"  {len(out[n + 1])} connected claw-free subcubic graphs on {n + 1} vertices", flush=True)
    return out


class Shape:
    """The units of Lemma 1, computed from the triangles of the graph. ok is False if a statement of Lemma 1 fails."""

    def __init__(self, adj) -> None:
        n = len(adj)
        self.adj = adj
        self.ok = True
        self.units: list[tuple[str, tuple[int, ...]]] = []
        self.unit_of = [-1] * n
        tris = triangles(adj)
        at: list[list[tuple[int, int, int]]] = [[] for _ in range(n)]
        for tri in tris:
            for v in tri:
                at[v].append(tri)

        def add(kind: str, vertices: tuple[int, ...]) -> None:
            for v in vertices:
                if self.unit_of[v] != -1:
                    self.ok = False
                self.unit_of[v] = len(self.units)
            self.units.append((kind, vertices))

        for v in range(n):
            if not at[v]:
                self.ok &= len(adj[v]) == 2
                add("p", (v,))
        for tri in tris:
            if all(len(at[v]) == 1 for v in tri):
                add("t", tri)
        for v in range(n):
            if len(at[v]) >= 2 and self.unit_of[v] == -1:
                four = sorted(set(at[v][0]) | set(at[v][1]))
                inside = [(x, y) for x, y in itertools.combinations(four, 2) if y in adj[x]]
                self.ok &= len(at[v]) == 2 and len(four) == 4 and len(inside) == 5
                self.ok &= all(set(tri) <= set(four) for x in four for tri in at[x])
                self.ok &= sum(set(tri) <= set(four) for tri in tris) == 2
                centres = [x for x in four if sum(y in adj[x] for y in four) == 3]
                add("D", tuple(sorted(four, key=lambda x: (x in centres, x))))  # terminals first
        self.ok &= all(u != -1 for u in self.unit_of)
        self.links: list[list[tuple[int, int]]] = [[] for _ in self.units]
        for x in range(n):
            for y in adj[x]:
                if self.unit_of[x] != self.unit_of[y]:
                    self.links[self.unit_of[x]].append((x, y))
        for (kind, vertices), links in zip(self.units, self.links):
            mine = [x for x, _ in links]
            if kind == "p":
                self.ok &= len(links) == 2 and links[0][1] != links[1][1]
            elif kind == "t":
                self.ok &= len(set(mine)) == len(mine)
            elif self.ok:
                self.ok &= len(set(mine)) == len(mine) and set(mine) <= set(vertices[:2])

    def kind(self, i: int) -> str:
        kind, links = self.units[i][0], len(self.links[i])
        if kind == "t":
            return {0: "alone", 1: "end", 2: "t", 3: "full"}[links]
        if kind == "D":
            return {0: "alone", 1: "end", 2: "D"}[links]
        return "p"

    def chain(self, x: int):
        """From a port x follow its link through units with two links: (word, [(unit, in, out)], end vertex)."""
        word, steps = "", []
        (y,) = [b for a, b in self.links[self.unit_of[x]] if a == x][:1] or (None,)
        prev = x
        while True:
            i = self.unit_of[y]
            if self.kind(i) not in ("p", "t", "D") or len(steps) > len(self.adj):
                return word, steps, y
            if self.units[i][0] == "p":
                (nxt,) = [b for a, b in self.links[i] if b != prev]
                out = y
            else:
                ((out, nxt),) = [(a, b) for a, b in self.links[i] if a != y]
            word += self.units[i][0]
            steps.append((i, y, out))
            prev, y = out, nxt


def replace_units(adj, drop: set[int], u: int, v: int, word: str):
    """The graph without the vertices in drop and with the string of the word put between u and v. None if not simple."""
    keep = [x for x in range(len(adj)) if x not in drop]
    new = {x: i for i, x in enumerate(keep)}
    b = Builder(len(keep), [(new[x], new[y]) for x, y in edges_of(adj) if x in new and y in new])
    b.join(new[u], new[v], word)
    try:
        return b.adj()
    except ValueError:
        return None


# ---------------------------------------------------------------- the statements of PROOF.md on small cases


def check_section0(graphs) -> None:
    for k in range(1, 5):
        for adj in labelled_graphs(k):
            cols = colourings(adj)
            test(bool(cols) == has_packing_brute(adj), "Section 0: a colouring (A, B, C) exists iff a (1,1,3,3,4)-packing colouring exists")
            for c in cols:
                test(is_packing(adj, to_packing(adj, c)), "Section 0: a colouring gives a (1,1,3,3,4)-packing colouring")
    for n in sorted(graphs):
        if n <= 9:
            for adj in graphs[n]:
                test((solve(adj) is not None) == has_packing_brute(adj), "Section 0: a colouring (A, B, C) exists iff a (1,1,3,3,4)-packing colouring exists")
    tk4 = expand(4, {e: 1 for e in itertools.combinations(range(4), 2)}, {e: ("",) for e in itertools.combinations(range(4), 2)})
    test(len(tk4) == 12, "Section 0: T(K_4) has 12 vertices")
    test(not has_packing_brute(tk4) and solve(tk4) is None, "Remarks: T(K_4) has no colouring (five classes, and A, B, C)")
    plus = make_adj(13, edges_of(tk4))
    test(solve(plus) is None and not connected(plus), "Remarks: T(K_4) with an isolated vertex has no colouring")
    k4 = make_adj(4, itertools.combinations(range(4), 2))
    test(solve(k4) is not None and has_packing_brute(k4), "Remarks: K_4 has a colouring")
    for a, b in itertools.combinations([g for n in (3, 4, 5) if n in graphs for g in graphs[n]] + [tk4], 2):
        both = make_adj(len(a) + len(b), edges_of(a) + [(x + len(a), y + len(a)) for x, y in edges_of(b)])
        test((solve(both) is not None) == (solve(a) is not None and solve(b) is not None), "Remarks: a graph has a colouring iff each component has one")


def check_lemma1(graphs) -> None:
    k4 = simple_canon(make_adj(4, itertools.combinations(range(4), 2)))
    for n in sorted(graphs):
        for adj in graphs[n]:
            if min(len(a) for a in adj) >= 2 and simple_canon(adj) != k4:
                test(Shape(adj).ok, "Lemma 1: path vertices, triangles and diamonds; numbers of links", edges_of(adj))


def check_theta() -> None:
    for length in range(1, 5):
        for word in map("".join, itertools.product("ptD", repeat=length)):
            test(theta_measured(string_graph(word)) == theta_formula(word), "Section 1: through length, p adds 1, t adds 2, D adds 3")
            adj, first, last = string_graph(word)
            back = string_graph(word[::-1])
            same = first == last or simple_canon(adj, {first: 5, last: 7}) == simple_canon(back[0], {back[1]: 7, back[2]: 5})
            test(same, "Section 1: the word read backwards gives the same graph with the ports exchanged")
    test(theta_measured(None) == 1 == theta_formula(""), "Section 1: through length of the empty word is 1")
    test(theta_measured(piece_s()) == 3 == theta_formula("t"), "Lemma 4(b): s and t have through length 3")


def check_lemma4(big: bool) -> None:
    for new, old in TABLE1:
        for a, b in {(new, old), (new[::-1], old[::-1])}:
            if big or len(string_graph(a)[0]) <= 10:
                test(dominates(a, b), "Lemma 4(a): Table 1, the word dominates the shorter word (also reversed)", (a, b))
                test(len(string_graph(a)[0]) > word_size(b), "Lemma 4: the word has more vertices than the one it dominates")
    test(dominates("s", "t"), "Lemma 4(b): s dominates t")
    for new, old in TABLE2:
        if big or len(pendant(new)[0]) <= 10:
            test(pendant_dominates(new, old), "Lemma 4(c): Table 2, the piece dominates the one beside it", (new, old))
            test(len(pendant(new)[0]) > len(pendant(old)[0]), "Lemma 4: the piece has more vertices than the one it dominates")
    for word in ("Dp", "DDp", "pp", "t", "D", "DpD", "ttt", "DD", "tt"):
        (a, ra), (b, rb) = pendant("L(" + word + ")"), pendant("L(" + word[::-1] + ")")
        test(simple_canon(a, {ra: 5}) == simple_canon(b, {rb: 5}), "Lemma 4: L(w) and L(w reversed) are isomorphic")


def check_lemma5() -> None:
    def irreducible(word: str) -> bool:
        return not any(f in word for f in FACTORS)

    short = {w for k in range(5) for w in map("".join, itertools.product("ptD", repeat=k)) if irreducible(w)}
    test(short == W12, "Lemma 5: the words of at most 4 letters without a factor of Table 1 are the 12 of W", sorted(short))
    for k in range(5, 9):
        test(not any(irreducible(w) for w in map("".join, itertools.product("ptD", repeat=k))), "Lemma 5: no longer word is without such a factor")


def check_lemma2(kmax: int, kmax_big: int, cap: int) -> None:
    """Lemma 2 for every row of Table 1 (and reversed) and for s: every graph K on 2..kmax vertices with u = 0, v = 1
    (2..kmax_big for the rows whose string has more than 10 vertices)."""
    rows = [(a, b) for new, old in TABLE1 for a, b in sorted({(new, old), (new[::-1], old[::-1])})] + [("s", "t")]
    for new, old in rows:
        size = len(string_data(new)[0][0])
        for k in range(2, (kmax if size <= 10 else kmax_big) + 1):
            for k_adj in labelled_graphs(k):
                if old == "" and 1 in k_adj[0]:
                    continue
                tick()
                lemma2_on(k_adj, new, old, cap)


def check_lemma3(kmax: int, kmax_big: int, cap: int) -> None:
    for new, old in TABLE2:
        size = len(pendant(new)[0])
        for k in range(1, (kmax if size <= 10 else kmax_big) + 1):
            for k_adj in labelled_graphs(k):
                tick()
                lemma3_on(k_adj, new, old, cap)


def ring(word: str):
    b = Builder()
    first, last = b.string(word)
    b.edge(last, first)
    try:
        return b.adj()
    except ValueError:
        return None


def check_lemma6(graphs, ring_max: int) -> None:
    b = Builder()
    x, _ = b.unit("t")
    y, _ = b.unit("t")
    b.edge(x, y)
    for name, adj in (("a vertex", [[]]), ("a triangle", string_graph("t")[0]), ("a diamond", string_graph("D")[0]), ("two triangles and a link", b.adj())):
        label = solve(adj)
        test(label is not None and is_colouring(adj, label), "Lemma 6 [program]: " + name + " has a colouring")
    for m in range(2, ring_max + 1):
        for word in map("".join, itertools.product("ptD", repeat=m)):
            if word != min(word[i:] + word[:i] for i in range(m)):
                continue
            adj = ring(word)
            proper = adj is not None and connected(adj) and Shape(adj).ok and sorted(kind for kind, _ in Shape(adj).units) == sorted(word)
            if word in ("pp", "pt", "tp", "ppp"):  # ppp is a triangle: one unit, not a ring of three (not said in PROOF.md)
                test(not proper, "Lemma 6: pp, pt, tp (and ppp) do not give a ring of these units")
                continue
            if not test(proper, "Lemma 6: a word of 2 to 5 letters closes to a ring with these units", word):
                continue
            label = solve(adj)
            test(label is not None and is_colouring(adj, label), "Lemma 6 [program]: every ring of at most 5 units has a colouring", word)
    for n in sorted(graphs):
        for adj in graphs[n]:
            tick()
            for x in range(n):
                if len(adj[x]) == 1 and n > 2:
                    keep = [v for v in range(n) if v != x]
                    new = {v: i for i, v in enumerate(keep)}
                    rest = make_adj(n - 1, [(new[a], new[b]) for a, b in edges_of(adj) if x not in (a, b)])
                    test(connected(rest) and claw_free(rest) and subcubic(rest), "Lemma 6: G - x is connected, claw-free, subcubic for x of degree 1")
                    if n <= 9:
                        for c in spread(colourings(rest), 50):
                            full = [FREE] * n
                            for v in keep:
                                full[v] = c[new[v]]
                            test(is_colouring(adj, full), "Lemma 6: a colouring of G - x is one of G (x free)")
            if min(len(a) for a in adj) < 2 or n == 4 and len(edges_of(adj)) == 6:
                continue
            shape = Shape(adj)
            if not shape.ok:
                continue
            kinds = [shape.kind(i) for i in range(len(shape.units))]
            if "full" not in kinds and "end" not in kinds and "alone" not in kinds:
                m = len(kinds)
                word, steps, _ = shape.chain(shape.links[0][0][0])
                test(m >= 2 and len(steps) >= m, "Lemma 6: without full triangles and end units G is a ring of at least 2 units")
            if "full" not in kinds and "end" not in kinds:
                test("alone" not in kinds or len(kinds) == 1, "Lemma 6: a unit with no link is all of G")


def check_exchanges(graphs) -> None:
    """Section 3 and Lemma 7 on every small graph with a full triangle: chains, the multigraph H, the exchanges."""
    tk4 = simple_canon(expand(4, {e: 1 for e in itertools.combinations(range(4), 2)}, {e: ("",) for e in itertools.combinations(range(4), 2)}))
    shorter = {}
    for new, old in TABLE1:
        shorter[new] = old
        shorter[new[::-1]] = old[::-1]
    for n in sorted(graphs):
        for adj in graphs[n]:
            tick()
            if min(len(a) for a in adj) < 2 or n == 4 and len(edges_of(adj)) == 6:
                continue
            shape = Shape(adj)
            if not shape.ok:
                continue
            kinds = [shape.kind(i) for i in range(len(shape.units))]
            full = [i for i, k in enumerate(kinds) if k == "full"]
            if not full or "end" in kinds:
                continue
            number = {u: i for i, u in enumerate(full)}
            mult: dict = {}
            total = 3 * len(full)
            fine = True
            chains = []
            for i in full:
                for x in shape.units[i][1]:
                    word, steps, y = shape.chain(x)
                    j = shape.unit_of[y]
                    fine &= test(kinds[j] == "full" and x != y, "Lemma 7: a chain ends at a corner y != x of a full triangle")
                    if x < y:
                        e = (min(number[i], number[j]), max(number[i], number[j]))
                        mult[e] = mult.get(e, 0) + 1
                        total += word_size(word)
                        chains.append((x, y, word, steps))
                        if i == j:
                            test(word not in ("", "p"), "Lemma 7: the word of a loop is not empty and not p")
            if not fine:
                continue
            test(multi_degrees(len(full), mult) == [3] * len(full) and multi_connected(len(full), mult), "Lemma 7: H is a connected cubic multigraph")
            test(total == n and len(full) % 2 == 0, "Section 3: G has 3f + (vertices of the words) vertices, f even")
            has = solve(adj) is not None
            for x, y, word, steps in chains:
                for f, old in shorter.items():
                    for at in range(len(word) - len(f) + 1):
                        if word[at : at + len(f)] != f:
                            continue
                        u = steps[at - 1][2] if at else x
                        v = steps[at + len(f)][1] if at + len(f) < len(word) else y
                        test(u != v, "Lemma 7: the two vertices to which a factor is linked are different")
                        if f == "pp" and v in adj[u]:
                            test(shape.unit_of[x] == shape.unit_of[y] and word == "pp", "Lemma 7: u, v adjacent only for the word pp on a loop")
                            continue
                        drop = {w for i, _, _ in steps[at : at + len(f)] for w in shape.units[i][1]}
                        new = replace_units(adj, drop, u, v, old)
                        good = new is not None and connected(new) and subcubic(new) and claw_free(new) and len(new) < n
                        if test(good, "Section 3: after an exchange G' is simple, connected, subcubic, claw-free, smaller", (edges_of(adj), f)):
                            test(simple_canon(new) != tk4 or f == "pp", "Section 3: G' = T(K_4) only when pp is replaced by the empty word")
                            test(has or solve(new) is None, "Lemma 2 in G: if G' has a colouring then G has one")


def check_lemma7_program() -> None:
    k4 = {e: 1 for e in itertools.combinations(range(4), 2)}
    for e in k4:
        adj = expand(4, k4, {f: ("pp" if f == e else "",) for f in k4})
        label = solve(adj)
        test(label is not None and is_colouring(adj, label) and is_packing(adj, to_packing(adj, label)), "Lemma 7 [program]: T(K_4) with pp in a link has a colouring")
    tk4 = expand(4, k4, {f: ("",) for f in k4})
    for x, y in edges_of(tk4):
        if any(x in tri and y in tri for tri in triangles(tk4)):
            b = Builder(12, [e for e in edges_of(tk4) if e != (x, y)])
            b.join(x, y, "pp")
            test(not claw_free(b.adj()), "Lemma 7: pp in an edge of a triangle of T(K_4) gives a claw")
    for mask in range(1, 64):
        adj = expand(4, k4, {f: ("p" if mask >> i & 1 else "",) for i, f in enumerate(sorted(k4))})
        label = solve(adj)
        test(label is not None and is_colouring(adj, label), "End of the proof [program]: T(K_4) with p in some links (63 cases) has a colouring")


def check_lemma8_small(lists) -> None:
    """Lemma 8 from the definitions for n = 2 and 4: matchings of half-edges, the group, stabilisers."""
    c = connected_matchings(4)
    for n in (2, 4):
        points = 3 * n

        def matchings(free: tuple[int, ...]):
            if not free:
                yield ()
                return
            for i in range(1, len(free)):
                for rest in matchings(free[1:i] + free[i + 1 :]):
                    yield ((free[0], free[i]),) + rest

        def graph_of(match) -> dict:
            mult: dict = {}
            for x, y in match:
                e = (min(x // 3, y // 3), max(x // 3, y // 3))
                mult[e] = mult.get(e, 0) + 1
            return mult

        number = 0
        classes: dict = {}
        for match in matchings(tuple(range(points))):
            mult = graph_of(match)
            test(multi_degrees(n, mult) == [3] * n, "Lemma 8: a matching of half-edges gives a cubic multigraph")
            if multi_connected(n, mult):
                number += 1
                cert = canon(n, mult)[0]
                classes.setdefault(cert, [0, match])[0] += 1
        test(number == c[n], f"Lemma 8: the recurrence gives the number of connected matchings (n = {n})", (number, c[n]))
        test(double_factorial(points - 1) == sum(1 for _ in matchings(tuple(range(points)))), "Lemma 8: (3n - 1)!! matchings in all")
        test(set(classes) == {cert for _, _, cert in lists[n]}, f"Lemma 8: the classes of connected matchings are those of the own list (n = {n})")
        order = math.factorial(n) * 6**n
        for g, aut, cert in lists[n]:
            if cert not in classes:
                continue
            size, match = classes[cert]
            test(order % stabiliser_formula(n, g, aut) == 0 and order // stabiliser_formula(n, g, aut) == size, f"Lemma 8: orbit = n! 6^n / (|Aut| prod m! prod 2^l l!) (n = {n})", (g, size))
            fixed = 0
            target = {frozenset(e) for e in match}
            for sigma in itertools.permutations(range(n)):
                for taus in itertools.product(list(itertools.permutations(range(3))), repeat=n):
                    move = lambda h: 3 * sigma[h // 3] + taus[h // 3][h % 3]  # noqa: E731
                    fixed += all(frozenset((move(x), move(y))) in target for x, y in match)
            test(fixed == stabiliser_formula(n, g, aut), f"Lemma 8: order of the stabiliser, counted element by element (n = {n})", (g, fixed))


def check_lemma8(lists, claimed=(2, 5, 17, 71, 388, 2592)) -> None:
    c = connected_matchings(max(lists))
    for n in sorted(lists):
        graphs = [g for g, _, _ in lists[n]]
        auts = [a for _, a, _ in lists[n]]
        test(all(multi_degrees(n, g) == [3] * n and multi_connected(n, g) for g in graphs), f"Lemma 8: each multigraph is cubic and connected (n = {n})")
        test(len({cert for _, _, cert in lists[n]}) == len(graphs), f"Lemma 8: canonical forms differ (n = {n})")
        test(mass(n, graphs, auts) == c[n], f"Lemma 8: sum of n! 6^n / stabiliser over the own list = c_n (n = {n})", (mass(n, graphs, auts), c[n]))
        test(len(graphs) == claimed[n // 2 - 1], f"Lemma 8: the number of connected cubic multigraphs on {n} vertices", (len(graphs), claimed[n // 2 - 1]))
        if n <= 8:
            for g, aut, _ in lists[n]:
                test(len(canon(n, g)[1]) == aut, "Section 4: the numberings that give the smallest list are one for each automorphism")


def check_lemma9_statements(lists, nmax: int, limit: int) -> int:
    """Lemma 9 and the end of the proof on the smallest multigraphs. Returns the number of instances."""
    number = 0
    for n in sorted(lists):
        if n > nmax:
            break
        for mult, _, _ in lists[n]:
            auts = automorphisms(n, mult)
            orbit_reps = set()
            done = 0
            for words in instances(n, mult, auts):
                tick()
                if done >= limit:
                    break
                done += 1
                number += 1
                adj = expand(n, mult, words)
                loops = sum(1 for e in mult if e[0] == e[1])
                test(len(adj) == 3 * n + 6 * loops + sum(word_size(w) for ws in words.values() for w in ws) <= 36, "Section 3: G has 3f + 6l + sum |w| vertices")
                test(connected(adj) and subcubic(adj) and claw_free(adj), "Lemma 9: the graph of an assignment is connected, subcubic and claw-free")
                orbit_reps.add(simple_canon(adj) if len(adj) <= 18 else None)
                label = solve(adj, forest=True)
                if label is None:
                    test(len(adj) == 12 and n == 4 and not any(e[0] == e[1] for e in mult) and len(mult) == 6, "Lemma 9: without a forest colouring only T(K_4) or a recorded graph", words)
                    continue
                test(is_colouring(adj, label, forest=True), "Lemma 9 [program]: a forest colouring, checked from the definition")
                # end of the proof: the same three sets in every graph G got by putting p back into the words
                variants = {"": ("", "p"), "D": ("D", "Dp", "pD"), "DD": ("DD", "DDp", "pDD", "DpD")}
                pairs = [(e, i) for e in sorted(words) for i in range(len(words[e]))]
                options = [variants.get(words[e][i], (words[e][i],)) for e, i in pairs]
                combos = list(itertools.product(*options))
                for combo in spread([c for c in combos if 3 * n + 6 * loops + sum(map(word_size, c)) <= 36], 6):
                    new_words = {e: [] for e in words}
                    for (e, _), w in zip(pairs, combo):
                        new_words[e].append(w)
                    big, old_at = expand_tracked(n, mult, new_words)
                    lab = [FREE] * len(big)
                    small_at = expand_tracked(n, mult, words)[1]
                    for key, v in small_at.items():
                        lab[old_at[key]] = label[v]
                    test(is_colouring(big, lab), "End of the proof: a forest colouring of G° is a colouring of G (p put back)", (words, combo))
    return number


def expand_tracked(n: int, mult: dict, words: dict):
    """expand(), and a map from (place of a unit, vertex in the unit) to its vertex, with path vertices left out."""
    b = Builder()
    where: dict = {}
    corner = []
    for i in range(n):
        tri = b.new(3)
        b.edges += [(tri[0], tri[1]), (tri[1], tri[2]), (tri[0], tri[2])]
        for k, v in enumerate(tri):
            where["H", i, k] = v
        corner.append(list(tri))
    for (i, j), m in sorted(mult.items()):
        all_words = ["tt"] if i == j else list(words[i, j])
        for copy, word in enumerate(all_words):
            u, v = (corner[i].pop(), corner[i].pop()) if i == j else (corner[i].pop(), corner[j].pop())
            prev, unit_no = u, 0
            for kind in word:
                start = b.n
                first, last = b.unit(kind)
                b.edge(prev, first)
                prev = last
                if kind != "p":
                    for k in range(b.n - start):
                        where[i, j, copy, unit_no, k] = start + k
                    unit_no += 1
            b.edge(prev, v)
    return b.adj(), where


def check_lemma10(lists) -> None:
    for n in (2, 4):
        for mult, _, _ in lists[n]:
            if any(e[0] == e[1] for e in mult):
                continue
            adj = expand(n, mult, {e: ("",) * m for e, m in mult.items()})
            got = contract_triangles(adj)
            test(got is not None and all(sum(adj[v][k] not in tri for k in range(len(adj[v]))) <= 1 for tri in got[2] for v in tri), "Lemma 10: hypothesis for T(H)")
            dist = all_dist(adj)
            cols = colourings(adj, dist)
            test(bool(cols) == transversal_exists(adj, got[2], dist), "Lemma 10: a colouring exists iff one vertex and class in each triangle fit the distances")
            for c in spread(cols, 300):
                test(all(any(c[v] != FREE for v in tri) for tri in got[2]), "Lemma 10: each triangle meets A, B or C")
                for keep in spread(list(itertools.product(*[[v for v in tri if c[v] != FREE] for tri in got[2]])), 4):
                    one = [c[v] if v in keep else FREE for v in range(len(adj))]
                    test(is_colouring(adj, one, dist), "Lemma 10: keeping one vertex of A, B, C in each triangle is a colouring")


def check_forest_needed() -> None:
    """Why Lemma 9 asks for a forest: a colouring that is not a forest colouring can be lost when a link is subdivided."""
    square = ring("pppp")
    test(is_colouring(square, [FREE] * 4) and not is_colouring(square, [FREE] * 4, forest=True), "End of the proof: a 4-cycle is bipartite and not a forest")
    test(not is_colouring(ring("ppppp"), [FREE] * 5), "End of the proof: the same sets are no colouring after one subdivision")


def statements(args) -> None:
    print("small graphs ...", flush=True)
    graphs = small_graphs(args.small_max, log=print)
    lists = cubic_multigraphs(args.multi_max)
    for name, run in (
        ("Section 0", lambda: check_section0(graphs)),
        ("Lemma 1", lambda: check_lemma1(graphs)),
        ("through length", check_theta),
        ("Lemma 4", lambda: check_lemma4(True)),
        ("Lemma 5", check_lemma5),
        ("Lemma 2", lambda: check_lemma2(args.k_max, args.k_max_big, args.cap)),
        ("Lemma 3", lambda: check_lemma3(args.k_max, args.k_max_big, args.cap)),
        ("Lemma 6", lambda: check_lemma6(graphs, args.ring_max)),
        ("Section 3 and Lemma 7", lambda: check_exchanges(graphs)),
        ("Lemma 7, program parts", check_lemma7_program),
        ("Lemma 8, definitions", lambda: check_lemma8_small(lists)),
        ("Lemma 8", lambda: check_lemma8(lists)),
        ("Lemma 9, small", lambda: check_lemma9_statements(lists, args.lemma9_max, args.lemma9_limit)),
        ("Lemma 10", lambda: check_lemma10(lists)),
        ("forest", check_forest_needed),
    ):
        start = time.time()
        run()
        print(f"[{time.time() - start:7.1f} s] {name}", flush=True)
    counts = {n: len(g) for n, g in graphs.items()}
    two = {n: sum(min(len(a) for a in adj) >= 2 for adj in g) for n, g in graphs.items() if n >= 3}
    print("connected claw-free subcubic graphs by order:", counts, "total", sum(counts.values()))
    print("of minimum degree at least 2 (K_4 included):", two)


# ---------------------------------------------------------------- the long parts


def lemma9_graph(job):
    """All instances of one multigraph: (number, list of (words, graph6-free edge list) without a forest colouring)."""
    n, mult, deadline = job
    DEADLINE[0] = deadline
    auts = automorphisms(n, mult)
    number, bad, orders = 0, [], Counter()
    for words in instances(n, mult, auts):
        adj = expand(n, mult, words)
        loops = sum(1 for e in mult if e[0] == e[1])
        size = 3 * n + 6 * loops + sum(word_size(w) for ws in words.values() for w in ws)
        if len(adj) != size or size > 36:
            return n, mult, -1, [], orders
        dist = all_dist(adj)
        label = solve(adj, forest=True, dist=dist)
        number += 1
        orders[size] += 1
        if label is None:
            bad.append((words, edges_of(adj), solve(adj, forest=False, dist=dist) is None))
        elif not is_colouring(adj, label, dist, forest=True):
            return n, mult, -2, [], orders
    return n, mult, number, bad, orders


def part_lemma8(args) -> None:
    lists = cubic_multigraphs(12)
    check_lemma8(lists)
    print("c_n:", connected_matchings(12))


def part_lemma9(args) -> None:
    import multiprocessing

    lists = cubic_multigraphs(12)
    check_lemma8(lists)
    jobs = [(n, g, DEADLINE[0]) for n in sorted(lists, reverse=True) for g, _, _ in lists[n]]
    total, bad_all, orders = 0, [], Counter()
    per_n: Counter = Counter()
    with multiprocessing.Pool(args.procs) as pool:
        for done, (n, mult, number, bad, sizes) in enumerate(pool.imap_unordered(lemma9_graph, jobs, chunksize=4)):
            test(number >= 0, "Lemma 9: vertex count 3f + 6l + sum |w| and the check of each forest colouring", (n, mult, number))
            total += max(number, 0)
            per_n[n] += max(number, 0)
            orders.update(sizes)
            bad_all += [(n, mult, *b) for b in bad]
            if done % 200 == 0 or (n <= 8 and done % 5 == 0):
                print(f"  {done + 1}/{len(jobs)} multigraphs, {total} instances, {len(bad_all)} without a forest colouring", flush=True)
    print("instances by number of vertices of H:", dict(sorted(per_n.items())), "total", total)
    print("instances by order of the graph:", dict(sorted(orders.items())))
    test(total == 38467, "Lemma 9: 38,467 assignments, one from each orbit", total)
    recorded = [from_graph6(g) for g in json.loads((FOLDER / "result.json").read_text())["graphs"]]
    want = sorted([simple_canon(g) for g in recorded] + [simple_canon(expand(4, {e: 1 for e in itertools.combinations(range(4), 2)}, {e: ("",) for e in itertools.combinations(range(4), 2)}))])
    got = []
    for n, mult, words, edges, no_colouring in bad_all:
        size = 1 + max(max(e) for e in edges)
        print(f"  no forest colouring: H on {n} vertices {mult}, words {({e: w for e, w in words.items() if any(w)})}, order {size}, no colouring at all: {no_colouring}")
        test(no_colouring, "Lemma 9: an instance without a forest colouring has no colouring at all")
        got.append(simple_canon(make_adj(size, edges)))
    test(sorted(got) == want, "Lemma 9: the instances without a forest colouring are T(K_4) and the four recorded graphs", len(got))


def part_five(args) -> None:
    record = json.loads((FOLDER / "result.json").read_text())
    k4 = {e: 1 for e in itertools.combinations(range(4), 2)}
    graphs = [("T(K_4)", expand(4, k4, {e: ("",) for e in k4}))] + [(f"graph {i + 1}", from_graph6(g)) for i, g in enumerate(record["graphs"])]
    test(record["min_order"] == 36 and record["graphs_at_min_order"] == 4 == len(record["graphs"]), "result.json: min_order 36, four graphs")
    forms = []
    for name, adj in graphs:
        start = time.time()
        dist = all_dist(adj)
        got = contract_triangles(adj)
        hyp = got is not None and all(sum(w not in tri for w in adj[v]) <= 1 for tri in got[2] for v in tri)
        test(hyp, "Lemma 10: hypothesis for " + name)
        test(connected(adj) and claw_free(adj) and subcubic(adj) and len(adj) == (12 if name == "T(K_4)" else 36), "Theorem: connected, claw-free, subcubic, order: " + name)
        test(solve(adj, dist=dist) is None, "Theorem: no colouring, search on odd cycles from the definition: " + name)
        test(not transversal_exists(adj, got[2], dist), "Theorem: no colouring, one vertex and class in each triangle: " + name)
        test(solve(adj, dist=dist, t_c=3) is not None or name == "T(K_4)", "sensitivity: with distance > 3 in place of > 4 for C a colouring exists: " + name)
        degrees = Counter(len(a) for a in adj)
        n, mult, _ = got
        doubles = sorted(m for m in mult.values() if m > 1)
        print(f"  {name}: {len(adj)} vertices, {len(edges_of(adj))} edges, degrees {dict(degrees)}, bridges {bridges(adj)}, triangle multigraph on {n} vertices with multiple edges {doubles}, |Aut| of it {len(automorphisms(n, mult))}  [{time.time() - start:.1f} s]", flush=True)
        forms.append(simple_canon(adj))
    test(len(set(forms)) == 5, "Theorem: the five graphs are pairwise non-isomorphic")
    # RESULT.md: the table of the four graphs
    g = [adj for _, adj in graphs[1:]]
    test([len(edges_of(a)) for a in g] == [53, 54, 54, 54] and [bridges(a) for a in g] == [1, 1, 0, 0], "RESULT.md: edges 53, 54, 54, 54 and bridges 1, 1, 0, 0")
    test([all(len(x) == 3 for x in a) for a in g] == [False, True, True, True], "claim: three of the four graphs are cubic")
    test(sorted(len(x) for x in g[0]).count(2) == 2, "RESULT.md: graph 1 has two vertices of degree 2")
    two = contract_triangles(g[1])
    owner = {v: i for i, tri in enumerate(two[2]) for v in tri}
    parallel = [(x, y) for x, y in edges_of(g[1]) if owner[x] != owner[y] and two[1][min(owner[x], owner[y]), max(owner[x], owner[y])] == 2]
    less = [simple_canon(make_adj(36, [e for e in edges_of(g[1]) if e != link])) for link in parallel]
    test(len(parallel) == 2 and all(f == forms[1] for f in less), "RESULT.md: graph 1 is graph 2 without one of a pair of links between the same two triangles")
    test(sorted(contract_triangles(g[2])[1].values()) == [1] * 18, "RESULT.md: graph 3 is the expansion of a simple cubic graph")
    r3: dict = {}
    for i in range(3):
        a, b, c, d = range(4 * i, 4 * i + 4)
        for x, y in ((a, b), (a, c), (b, c), (b, d), (c, d), (d, (d + 1) % 12)):
            r3[min(x, y), max(x, y)] = 1
    test(simple_canon(expand(12, r3, {e: ("",) for e in r3})) == forms[4], "RESULT.md: graph 4 is T(R_3), R_3 the ring of three diamonds")
    # RESULT.md, crosscheck.py `listed`: deleting a vertex or an edge
    without = []
    for i, adj in enumerate(g):
        for x in range(36):
            keep = [v for v in range(36) if v != x]
            new = {v: k for k, v in enumerate(keep)}
            rest = make_adj(35, [(new[a], new[b]) for a, b in edges_of(adj) if x not in (a, b)])
            test(solve(rest) is not None, "RESULT.md: a recorded graph without a vertex has a colouring")
        for e in edges_of(adj):
            rest = make_adj(36, [f for f in edges_of(adj) if f != e])
            if solve(rest) is None:
                without.append((i + 1, e, simple_canon(rest) == forms[1]))
    print("  edges whose deletion leaves no colouring (graph, edge, result is graph 1):", without)
    test(len(without) == 2 and all(i == 2 and same for i, _, same in without), "RESULT.md: only graph 2 without either of two links has no colouring, and that is graph 1")


def part_direct(args) -> None:
    graphs = small_graphs(args.direct_max, log=print)
    k4 = {e: 1 for e in itertools.combinations(range(4), 2)}
    tk4 = simple_canon(expand(4, k4, {e: ("",) for e in k4}))
    none = []
    for n in sorted(graphs):
        start = time.time()
        for adj in graphs[n]:
            tick()
            test(connected(adj) and claw_free(adj) and subcubic(adj), "direct: the graph is connected, claw-free and subcubic")
            label = solve(adj)
            if label is None:
                none.append((n, simple_canon(adj) == tk4))
            else:
                test(is_colouring(adj, label) and is_packing(adj, to_packing(adj, label)), "direct: the colouring found is a (1,1,3,3,4)-packing colouring by STATEMENT.md")
        two = sum(min(len(a) for a in adj) >= 2 for adj in graphs[n]) if n >= 3 else 0
        print(f"  order {n}: {len(graphs[n])} graphs ({two} of minimum degree >= 2), without a colouring so far: {none}  [{time.time() - start:.1f} s]", flush=True)
    test(none == ([(12, True)] if args.direct_max >= 12 else []), f"direct: on 1 to {args.direct_max} vertices only T(K_4) has no colouring", none)
    if args.direct_max >= 13:
        test(sum(len(graphs[n]) for n in range(1, 14)) == 1530, "RESULT.md: 1530 connected claw-free subcubic graphs on 1 to 13 vertices")
    claimed = [1, 2, 3, 6, 8, 13, 21, 35, 58, 107, 182, 338, 615, 1146]
    for n in range(3, min(args.direct_max, 16) + 1):
        two = sum(min(len(a) for a in adj) >= 2 for adj in graphs[n]) - (n == 4)
        test(two == claimed[n - 3], f"RESULT.md: number of graphs of minimum degree >= 2 other than K_4, order {n}", (two, claimed[n - 3]))


def has_gated_transversal(n: int, mult: dict) -> bool:
    """Romaniello, Section 4.1: an independent set C with G - C bipartite in which every vertex of C has a
    neighbour x with N(x) and C sharing that vertex only. For a simple graph, from the definition."""
    adj = make_adj(n, list(mult))
    for mask in range(1 << n):
        chosen = [v for v in range(n) if mask >> v & 1]
        if any(y in adj[x] for x, y in itertools.combinations(chosen, 2)):
            continue
        if not all(any(sum(mask >> y & 1 for y in adj[x]) == 1 for x in adj[c]) for c in chosen):
            continue
        if free_cycle(adj, [A if mask >> v & 1 else FREE for v in range(n)], False) is None:
            return True
    return False


def part_gated(args) -> None:
    """A check against a published theorem (Romaniello, arXiv:2610.33803v1, Theorem 4.2): for a simple cubic
    graph G, T(G) has a colouring iff G has a gated independent odd-cycle transversal."""
    lists = cubic_multigraphs(12)
    without = []
    for n in sorted(lists):
        for mult, _, _ in lists[n]:
            if any(m != 1 for m in mult.values()) or any(i == j for i, j in mult):
                continue
            tick()
            adj = expand(n, mult, {e: ("",) for e in mult})
            label = solve(adj)
            test(label is None or is_colouring(adj, label), "gated: the colouring found for T(G) is one")
            gated = has_gated_transversal(n, mult)
            test((label is not None) == gated, "Theorem 4.2 of the source: T(G) has a colouring iff G has a gated independent odd-cycle transversal", mult)
            if not gated:
                without.append((n, simple_canon(adj)))
    recorded = [simple_canon(from_graph6(g)) for g in json.loads((FOLDER / "result.json").read_text())["graphs"]]
    print("  simple connected cubic graphs without a gated independent odd-cycle transversal, by order:", sorted(Counter(n for n, _ in without).items()))
    test(sorted(n for n, _ in without) == [4, 12, 12], "gated: only K_4 and two graphs on 12 vertices have no such transversal", [n for n, _ in without])
    test({f for n, f in without if n == 12} == {recorded[2], recorded[3]}, "novelty.toml: these two give graphs 3 and 4 of result.json")


def part_compare(args) -> None:
    """multigraphs.txt against the own list. The format is guessed from the file: see read_folder_list."""
    lists = cubic_multigraphs(12)
    check_lemma8(lists)
    theirs = read_folder_list(FOLDER / "multigraphs.txt")
    for n in sorted(lists):
        mine = {cert for _, _, cert in lists[n]}
        forms = [canon(n, g)[0] for g in theirs.get(n, [])]
        test(len(forms) == len(set(forms)) == len(mine) and set(forms) == mine, f"multigraphs.txt holds exactly the own list for n = {n}", (len(forms), len(mine)))


def read_folder_list(path: Path) -> dict[int, list[dict]]:
    out: dict[int, list[dict]] = {}
    for line in path.read_text().splitlines():
        nums = [int(x) for x in line.split()]
        if not nums:
            continue
        n, ne = nums[0], nums[1]
        assert len(nums) == 2 + 3 * ne, "unexpected line in multigraphs.txt"
        mult: dict = {}
        for k in range(ne):
            i, j, m = nums[2 + 3 * k : 5 + 3 * k]
            mult[min(i, j), max(i, j)] = mult.get((min(i, j), max(i, j)), 0) + m
        out.setdefault(n, []).append(mult)
    return out


# ---------------------------------------------------------------- self-test: wrong statements must be noticed


def self_test() -> int:
    caught = []

    def must_fail(name: str, run) -> None:
        before = sum(failures.values())
        saved_t, saved_f = Counter(tests), Counter(failures)
        import contextlib
        import io

        with contextlib.redirect_stdout(io.StringIO()):
            run()
        noticed = sum(failures.values()) > before
        tests.clear()
        tests.update(saved_t)
        failures.clear()
        failures.update(saved_f)
        caught.append((name, noticed))
        print(("noticed    " if noticed else "NOT NOTICED"), name, flush=True)

    lists = cubic_multigraphs(6, log=lambda *a, **k: None)
    path4 = make_adj(4, [(0, 2), (2, 3), (3, 1)])
    # wrong tables
    for new, old in (("p", ""), ("t", ""), ("D", ""), ("D", "t"), ("t", "p"), ("tt", "t"), ("t", "D")):
        must_fail(f"Table 1 with the row {new or 'empty'} dominates {old or 'empty'}", lambda new=new, old=old: test(dominates(new, old), "x"))
    must_fail("Table 2 with the row L(DD) dominates t'", lambda: test(pendant_dominates("L(DD)", "t'"), "x"))
    must_fail("Table 2 with the row L(tt) dominates t'", lambda: test(pendant_dominates("L(tt)", "t'"), "x"))
    # wrong definitions of 'at least as good', caught by Lemma 2 computed from the definitions
    no_joint = lambda new, old: all(x >= y for x, y in zip(new[0], old[0]))  # noqa: E731
    must_fail("Lemma 2 with the joint left out of the profile (p for the empty word, K a path)", lambda: lemma2_on(path4, "p", "", 0, rule=no_joint))
    no_c = lambda new, old: all(x >= y for i, (x, y) in enumerate(zip(new[0], old[0])) if i % 3 != 2) and (new[1] is None or new[1] == old[1])  # noqa: E731
    must_fail("Lemma 2 with c_X left out of the profile (DDD for t, K an edge)", lambda: lemma2_on(make_adj(2, [(0, 1)]), "DDD", "t", 0, rule=no_c))
    no_a = lambda new, old: all(x >= y for i, (x, y) in enumerate(zip(new[0], old[0])) if i % 3 == 2) and (new[1] is None or new[1] == old[1])  # noqa: E731
    must_fail("Lemma 2 with a_X and b_X left out of the profile", lambda: [lemma2_on(k, w, w0, 0, rule=no_a) for k in labelled_graphs(3) for w, w0 in (("pt", "t"), ("Dt", "tt"), ("pDp", "D"))])
    must_fail("through length with D adding 2", lambda: test(theta_measured(string_graph("D")) == 1 + 2, "x"))
    must_fail("Lemma 2 (i) with a through length too small by 1", lambda: _wrong_theta())
    # Lemma 5 with a factor forgotten
    for gone in FACTORS:
        must_fail(f"Lemma 5 without the factor {gone}", lambda gone=gone: test({w for k in range(6) for w in map("".join, itertools.product("ptD", repeat=k)) if not any(f in w for f in FACTORS if f != gone)} == W12, "x"))
    # Lemma 8
    g6 = [g for g, _, _ in lists[6]]
    a6 = [a for _, a, _ in lists[6]]
    c = connected_matchings(6)
    must_fail("Lemma 8 with one multigraph missing", lambda: test(mass(6, g6[:-1], a6[:-1]) == c[6], "x"))
    must_fail("Lemma 8 with one multigraph twice", lambda: test(mass(6, [*g6, g6[0]], [*a6, a6[0]]) == c[6], "x"))
    must_fail("Lemma 8 with a multigraph missing and another twice", lambda: test(mass(6, [*g6[:-1], g6[0]], [*a6[:-1], a6[0]]) == c[6], "x"))
    must_fail("Lemma 8 with 16 multigraphs on 6 vertices claimed", lambda: check_lemma8({6: lists[6]}, claimed=(2, 5, 16)))
    must_fail("Lemma 8 without the factor 2^l for loops", lambda: test(mass(6, g6, a6, lambda n, g, a: a * math.prod(math.factorial(m) for m in g.values())) == c[6], "x"))
    must_fail("Lemma 8 without the factor m! for parallel edges", lambda: test(mass(6, g6, a6, lambda n, g, a: a * math.prod(2 for e in g if e[0] == e[1])) == c[6], "x"))
    must_fail("Lemma 8 with (3n - 3)!! matchings", lambda: test(connected_matchings(4)[4] == sum(1 for g, a, _ in lists[4] for _ in range(1)) * 0 + _wrong_c4(), "x"))
    must_fail("Lemma 8 with an automorphism group too small by a factor 2", lambda: test(mass(6, g6, [a if i else a // 2 or 1 for i, a in enumerate(a6)]) == c[6], "x"))
    # colourings
    k4 = {e: 1 for e in itertools.combinations(range(4), 2)}
    tk4 = expand(4, k4, {e: ("",) for e in k4})
    must_fail("T(K_4) has a colouring", lambda: test(solve(tk4) is not None, "x"))
    must_fail("T(K_4) has no colouring even when C needs distance > 2 only", lambda: test(solve(tk4, t_c=2) is None, "x"))
    must_fail("K_4 has no colouring", lambda: test(solve(make_adj(4, k4)) is None, "x"))
    must_fail("a colouring with two vertices of C at distance 4", lambda: test(is_colouring(ring("p" * 8), [C, 0, 0, 0, C, 0, 0, 0]), "x"))
    must_fail("a colouring with two vertices of A at distance 3", lambda: test(is_colouring(ring("p" * 8), [A, 0, 0, A, 0, 0, 0, 0]), "x"))
    must_fail("a colouring whose free part is a 5-cycle", lambda: test(is_colouring(ring("p" * 5), [0] * 5), "x"))
    must_fail("a forest colouring whose free part is a 4-cycle", lambda: test(is_colouring(ring("p" * 4), [0] * 4, forest=True), "x"))
    must_fail("End of the proof with 'bipartite' in place of 'forest' (4-cycle, one link subdivided)", lambda: test(is_colouring(ring("ppppp"), [FREE] * 5), "x"))
    must_fail("Lemma 9 with T(K_4) not excepted", lambda: test(solve(tk4, forest=True) is not None, "x"))
    must_fail("Lemma 7 with pp in a triangle edge of T(K_4) allowed", lambda: _pp_in_triangle(tk4))
    must_fail("Lemma 1 for a graph with a claw", lambda: test(Shape(make_adj(7, [(0, 1), (0, 2), (0, 3), (1, 4), (2, 5), (3, 6), (4, 5), (5, 6), (4, 6)])).ok, "x"))
    must_fail("Lemma 1 for K_4", lambda: test(Shape(make_adj(4, k4)).ok, "x"))
    must_fail("Lemma 10 for a graph with a diamond (hypothesis)", lambda: test(contract_triangles(string_graph("D")[0]) is not None, "x"))
    must_fail("Section 0 with the classes (1,1,3,3,4) read as (1,3,3,4): one free class only", lambda: test(bool(colourings(make_adj(5, itertools.combinations(range(5), 2)))) == _one_free_class(make_adj(5, itertools.combinations(range(5), 2))), "x"))
    missed = [name for name, noticed in caught if not noticed]
    print(f"self-test: {len(caught)} wrong statements, {len(caught) - len(missed)} noticed, {len(missed)} not noticed")
    return 1 if missed else 0


def _wrong_theta() -> None:
    k_adj = make_adj(3, [(0, 2), (2, 1)])
    g = glue(k_adj, 0, 1, string_graph("p"))
    dk, dg = all_dist(make_adj(3, [])), all_dist(glue(make_adj(3, []), 0, 1, string_graph("p")))
    test(dg[0][1] == dk[0][0] + (theta_formula("p") - 1) + dk[1][1], "x")
    del g


def _wrong_c4() -> int:
    total = lambda n: 0 if n % 2 else double_factorial(3 * n - 3)  # noqa: E731
    c: dict[int, int] = {}
    for n in range(1, 5):
        c[n] = total(n) - sum(math.comb(n - 1, k - 1) * c[k] * total(n - k) for k in range(1, n))
    return c[4]


def _pp_in_triangle(tk4) -> None:
    x, y, _ = triangles(tk4)[0]
    b = Builder(12, [e for e in edges_of(tk4) if e != (x, y)])
    b.join(x, y, "pp")
    test(claw_free(b.adj()), "x")


def _one_free_class(adj) -> bool:
    dist = all_dist(adj)
    return any(is_colouring(adj, c, dist) and not any(c[y] == FREE for x in range(len(adj)) if c[x] == FREE for y in adj[x]) for c in itertools.product(range(4), repeat=len(adj)))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--part", choices=["statements", "lemma8", "lemma9", "five", "direct", "compare", "gated"], default="statements")
    parser.add_argument("--small-max", type=int, default=12, help="statements: all graphs up to this order")
    parser.add_argument("--multi-max", type=int, default=8, help="statements: cubic multigraphs up to this order")
    parser.add_argument("--k-max", type=int, default=3, help="statements: graphs K up to this order in Lemmas 2 and 3")
    parser.add_argument("--k-max-big", type=int, default=2, help="the same for the rows whose string or piece has more than 10 vertices")
    parser.add_argument("--cap", type=int, default=20, help="statements: string colourings tried for each case (0 = all)")
    parser.add_argument("--ring-max", type=int, default=5)
    parser.add_argument("--lemma9-max", type=int, default=2)
    parser.add_argument("--lemma9-limit", type=int, default=10**9)
    parser.add_argument("--direct-max", type=int, default=14)
    parser.add_argument("--procs", type=int, default=2)
    parser.add_argument("--time-limit", type=int, default=3600, help="seconds")
    args = parser.parse_args(argv)
    args.procs = min(args.procs, 2)
    DEADLINE[0] = time.time() + args.time_limit
    start = time.time()
    if args.self_test:
        return self_test()
    try:
        {"statements": statements, "lemma8": part_lemma8, "lemma9": part_lemma9, "five": part_five, "direct": part_direct, "compare": part_compare, "gated": part_gated}[args.part](args)
        finished = True
    except OutOfTime:
        finished = False
        print(f"NOT FINISHED: the time limit of {args.time_limit} s was reached; what is below is incomplete")
    for name, count in sorted(tests.items()):
        print(f"{count:9d} {name}" + (f"   FAILED {failures[name]}" if failures[name] else ""))
    print(f"{len(tests)} statements, {sum(tests.values())} cases, {sum(failures.values())} failures, {time.time() - start:.0f} s" + ("" if finished else ", NOT FINISHED"))
    return 0 if finished and not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
