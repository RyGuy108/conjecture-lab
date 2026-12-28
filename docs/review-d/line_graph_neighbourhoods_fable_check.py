"""Independent check of problems/line_graph_neighbourhoods/PROOF.md (review by a different model).

Run from the root of the checkout that is under review:
    PYTHONDONTWRITEBYTECODE=1 uv run python <this file>

Nothing is imported from the repository.  Whole numbers only.  Every object is computed from the
definitions of STATEMENT.md: the line graph L(R) (vertices = edges of R, adjacent if they share an end),
the neighbourhood N(v) (subgraph induced by the vertices adjacent to v), and isomorphism (found by an
explicit bijection).  A graph is a tuple of bit masks, one per vertex.  "Is a line graph" is decided by
a search for a root (a different 2-element set for every vertex, two sets meet exactly if adjacent).
problems/line_graph_neighbourhoods/result.json is read as data only.  networkx is used, if present,
for one thing only: its atlas of graphs, as a second list to compare my own list of graphs with.
The program prints the number of checks and failures and exits 1 on any failure.
"""

from __future__ import annotations

import json
import sys
import time
from functools import lru_cache
from itertools import combinations
from math import factorial
from pathlib import Path

sys.setrecursionlimit(10000)
START = time.time()


class Tally:
    def __init__(self, name: str) -> None:
        self.name = name
        self.checks = 0
        self.fails = 0
        self.msgs: list[str] = []
        self.parts: dict[str, list[int]] = {}

    def ck(self, cond: bool, part: str, msg: str = "") -> bool:
        self.checks += 1
        box = self.parts.setdefault(part, [0, 0])
        box[0] += 1
        if not cond:
            self.fails += 1
            box[1] += 1
            if len(self.msgs) < 40:
                self.msgs.append(f"{part}: {msg}")
        return bool(cond)


# ----------------------------------------------------------------------------- graphs


def mk(n: int, edges) -> tuple[int, ...]:
    adj = [0] * n
    for u, v in edges:
        assert u != v and 0 <= u < n and 0 <= v < n
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return tuple(adj)


def members(mask: int) -> list[int]:
    out = []
    while mask:
        low = mask & -mask
        out.append(low.bit_length() - 1)
        mask ^= low
    return out


def edges_of(adj) -> list[tuple[int, int]]:
    return [(u, v) for u in range(len(adj)) for v in members(adj[u]) if v > u]


def induced(adj, verts: list[int]) -> tuple[int, ...]:
    pos = {v: i for i, v in enumerate(verts)}
    out = []
    for v in verts:
        m = 0
        for w in members(adj[v]):
            i = pos.get(w)
            if i is not None:
                m |= 1 << i
        out.append(m)
    return tuple(out)


def nbhd(adj, v: int) -> tuple[int, ...]:
    """The neighbourhood of v: the subgraph induced by the vertices adjacent to v."""
    return induced(adj, members(adj[v]))


def connected(adj) -> bool:
    n = len(adj)
    if n == 0:
        return True
    seen = 1
    frontier = 1
    while frontier:
        nxt = 0
        for v in members(frontier):
            nxt |= adj[v]
        frontier = nxt & ~seen
        seen |= nxt
    return seen == (1 << n) - 1


def line_graph(edges) -> tuple[int, ...]:
    """L(R) from the definition; vertex i is edges[i]."""
    n = len(edges)
    adj = [0] * n
    for i in range(n):
        a, b = edges[i]
        for j in range(i + 1, n):
            c, d = edges[j]
            if a == c or a == d or b == c or b == d:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    return tuple(adj)


@lru_cache(maxsize=None)
def refine(adj) -> tuple[tuple, tuple[int, ...]]:
    """Colour refinement: an isomorphism invariant, and a colour per vertex that isomorphisms respect."""
    n = len(adj)
    nb = [members(m) for m in adj]
    col = [len(x) for x in nb]
    hist = [tuple(sorted(col))]
    classes = len(set(col))
    while True:
        sig = [(col[v], tuple(sorted(col[w] for w in nb[v]))) for v in range(n)]
        order = sorted(set(sig))
        idx = {s: i for i, s in enumerate(order)}
        new = [idx[s] for s in sig]
        hist.append(tuple(sorted(sig)))
        if len(order) == classes:
            return (n, tuple(hist)), tuple(new)
        classes = len(order)
        col = new


def iso_maps(g, h):
    """All isomorphisms g -> h, as tuples image[v]."""
    ig, cg = refine(g)
    ih, ch = refine(h)
    if ig != ih:
        return
    n = len(g)
    size: dict[int, int] = {}
    for c in cg:
        size[c] = size.get(c, 0) + 1
    placed = 0
    order: list[int] = []
    rest = set(range(n))
    while rest:
        best = min(rest, key=lambda v: (-(g[v] & placed).bit_count(), size[cg[v]], v))
        order.append(best)
        rest.discard(best)
        placed |= 1 << best
    cand: dict[int, list[int]] = {}
    for w in range(n):
        cand.setdefault(ch[w], []).append(w)
    earlier = []
    seen = 0
    for v in order:
        earlier.append(members(g[v] & seen))
        seen |= 1 << v
    img = [-1] * n

    def rec(i: int, used: int):
        if i == n:
            yield tuple(img)
            return
        v = order[i]
        req = 0
        for u in earlier[i]:
            req |= 1 << img[u]
        for w in cand.get(cg[v], ()):
            if not (used >> w) & 1 and (h[w] & used) == req:
                img[v] = w
                yield from rec(i + 1, used | (1 << w))
        img[v] = -1

    yield from rec(0, 0)


def iso(g, h) -> bool:
    if len(g) != len(h):
        return False
    for _ in iso_maps(g, h):
        return True
    return False


class Classes:
    """Numbers for isomorphism classes."""

    def __init__(self) -> None:
        self.buckets: dict[tuple, list[tuple[tuple, int]]] = {}
        self.count = 0
        self.seen: dict[tuple, int] = {}

    def idx(self, g) -> int:
        k = self.seen.get(g)
        if k is not None:
            return k
        bucket = self.buckets.setdefault(refine(g)[0], [])
        for h, k in bucket:
            if iso(g, h):
                break
        else:
            k = self.count
            self.count += 1
            bucket.append((g, k))
        self.seen[g] = k
        return k


def cliques(r: int, s: int, t: int) -> tuple[int, ...]:
    """K_r ∪_t K_s: disjoint K_r and K_s and t independent edges between them."""
    assert 0 <= t <= min(r, s)
    e = [(i, j) for i in range(r) for j in range(i + 1, r)]
    e += [(r + i, r + j) for i in range(s) for j in range(i + 1, s)]
    e += [(i, r + i) for i in range(t)]
    return mk(r + s, e)


def path_graph(n: int):
    return mk(n, [(i, i + 1) for i in range(n - 1)])


def cycle_graph(n: int):
    return mk(n, [(i, (i + 1) % n) for i in range(n)])


K2, P3, P4, C4 = path_graph(2), path_graph(3), path_graph(4), cycle_graph(4)


@lru_cache(maxsize=None)
def triples(X) -> tuple[tuple[int, int, int], ...]:
    """All (r, s, t) with 0 <= t <= r <= s and X isomorphic to K_r ∪_t K_s (by an isomorphism test)."""
    m = len(X)
    e = sum(a.bit_count() for a in X) // 2
    out = []
    for r in range(0, m // 2 + 1):
        s = m - r
        t = e - r * (r - 1) // 2 - s * (s - 1) // 2
        if 0 <= t <= r and iso(X, cliques(r, s, t)):
            out.append((r, s, t))
    return tuple(out)


@lru_cache(maxsize=None)
def in_f(X) -> bool:
    """Membership in f = {K_r ∪_t K_s : r = 2 or s = 2} without K_2, P_3, C_4."""
    if not any(r == 2 or s == 2 for r, s, t in triples(X)):
        return False
    return not (iso(X, K2) or iso(X, P3) or iso(X, C4))


def is_line(adj) -> bool:
    """Root search, component by component, in breadth-first order."""
    n = len(adj)
    seen = 0
    for s0 in range(n):
        if (seen >> s0) & 1:
            continue
        order = [s0]
        comp = 1 << s0
        i = 0
        while i < len(order):
            for w in members(adj[order[i]] & ~comp):
                comp |= 1 << w
                order.append(w)
            i += 1
        seen |= comp
        if not _root_search(adj, order):
            return False
    return True


def _root_search(adj, order: list[int]) -> bool:
    k = len(order)
    pm = [0] * k
    pm[0] = 0b11
    first_nb = [0] * k
    adjpos = [0] * k
    for i in range(1, k):
        v = order[i]
        m = 0
        for q in range(i):
            if (adj[v] >> order[q]) & 1:
                m |= 1 << q
        adjpos[i] = m
        first_nb[i] = (m & -m).bit_length() - 1

    def rec(i: int, used: int) -> bool:
        if i == k:
            return True
        base = pm[first_nb[i]]
        am = adjpos[i]
        for e in members(base):
            for c in range(used + 1):
                if c == e:
                    continue
                mask = (1 << e) | (1 << c)
                ok = True
                for q in range(i):
                    cnt = (mask & pm[q]).bit_count()
                    if cnt == 2 or (cnt == 1) != bool((am >> q) & 1):
                        ok = False
                        break
                if ok:
                    pm[i] = mask
                    if rec(i + 1, used + 1 if c == used else used):
                        return True
        return False

    return rec(1, 2)


def is_line_naive(adj) -> bool:
    """A second root search without the breadth-first shortcut (for the small graphs)."""
    n = len(adj)
    pairs: list[tuple[int, int]] = []

    def rec(i: int, used: int) -> bool:
        if i == n:
            return True
        cands = [(a, b) for a in range(used) for b in range(a + 1, used)] + [(a, used) for a in range(used)] + [(used, used + 1)]
        for a, b in cands:
            ok = True
            for q in range(i):
                c = (a in pairs[q]) + (b in pairs[q])
                if c == 2 or (c == 1) != bool((adj[i] >> q) & 1):
                    ok = False
                    break
            if ok:
                pairs.append((a, b))
                if rec(i + 1, max(used, b + 1)):
                    return True
                pairs.pop()
        return False

    return rec(0, 0)


def types(adj) -> list[tuple[int, int, int]]:
    """The type ({d(u), d(v)}, t) of every edge, from degrees and common neighbours."""
    deg = [a.bit_count() for a in adj]
    return [(min(deg[u], deg[v]), max(deg[u], deg[v]), (adj[u] & adj[v]).bit_count()) for u, v in edges_of(adj)]


def nb_classes(adj, cl: Classes) -> list[int]:
    return [cl.idx(nbhd(adj, v)) for v in range(len(adj))]


class NG:
    """A graph with named vertices."""

    def __init__(self) -> None:
        self.ix: dict = {}
        self.names: list = []
        self.adj: list[int] = []

    def v(self, name) -> int:
        i = self.ix.get(name)
        if i is None:
            i = len(self.names)
            self.ix[name] = i
            self.names.append(name)
            self.adj.append(0)
        return i

    def e(self, a, b) -> None:
        assert a != b
        i, j = self.v(a), self.v(b)
        self.adj[i] |= 1 << j
        self.adj[j] |= 1 << i

    def has(self, a, b) -> bool:
        return bool((self.adj[self.ix[a]] >> self.ix[b]) & 1)

    def g(self) -> tuple[int, ...]:
        return tuple(self.adj)

    def copy(self) -> "NG":
        o = NG()
        o.ix = dict(self.ix)
        o.names = list(self.names)
        o.adj = list(self.adj)
        return o

    def edge_names(self) -> set:
        return {frozenset((self.names[u], self.names[v])) for u, v in edges_of(self.adj)}

    def nb_names(self, a) -> set:
        return {self.names[w] for w in members(self.adj[self.ix[a]])}

    def nb_graph(self, a):
        return nbhd(self.adj, self.ix[a])

    def nb_edges(self, a) -> set:
        ns = self.nb_names(a)
        return {frozenset((x, y)) for x, y in combinations(sorted(ns, key=repr), 2) if self.has(x, y)}


def E(u, v):
    return tuple(sorted((u, v)))


def line_named(root_edges) -> NG:
    """L(R) with vertices named by the edges of R."""
    names = [E(u, v) for u, v in root_edges]
    assert len(set(names)) == len(names), "multiple edge in a root"
    g = NG()
    for nm in names:
        g.v(nm)
    for x, y in combinations(names, 2):
        if set(x) & set(y):
            g.e(x, y)
    return g


def disjoint(g, h) -> tuple[int, ...]:
    n = len(g)
    return tuple(g) + tuple(a << n for a in h)


def lemma2_hyp(adj, a, b, c, d, need_nonadjacent: bool = True) -> bool:
    A = lambda u, v: (adj[u] >> v) & 1  # noqa: E731
    if c == d or not (A(a, b) and A(a, c) and A(b, c) and A(a, d) and A(b, d)):
        return False
    if need_nonadjacent and A(c, d):
        return False

    def odd(tri) -> bool:
        for x in range(len(adj)):
            if x not in tri and (A(x, tri[0]) + A(x, tri[1]) + A(x, tri[2])) in (1, 3):
                return True
        return False

    return odd((a, b, c)) and odd((a, b, d))


# ----------------------------------------------------------------------------- S0: all small graphs


def all_graphs(nmax: int) -> dict[int, list[tuple[int, ...]]]:
    lists = {1: [(0,)]}
    for n in range(2, nmax + 1):
        cl = Classes()
        out = []
        for g in lists[n - 1]:
            for mask in range(1 << (n - 1)):
                new = tuple(g[v] | (((mask >> v) & 1) << (n - 1)) for v in range(n - 1)) + (mask,)
                before = cl.count
                cl.idx(new)
                if cl.count > before:
                    out.append(new)
        lists[n] = out
    return lists


def section_lists(T: Tally, ctx: dict) -> None:
    lists = all_graphs(7)
    ctx["lists"] = lists
    known = {1: 1, 2: 2, 3: 4, 4: 11, 5: 34, 6: 156, 7: 1044}
    for n in range(1, 8):
        T.ck(len(lists[n]) == known[n], "S0 number of graphs", f"n={n}: {len(lists[n])}")
        total = 0
        exact = True
        for g in lists[n]:
            aut = sum(1 for _ in iso_maps(g, g))
            exact &= factorial(n) % aut == 0
            total += factorial(n) // aut
        T.ck(exact and total == 1 << (n * (n - 1) // 2), "S0 labelled count n!/|Aut| sums to 2^C(n,2)", f"n={n}: {total}")
    # second list: the atlas of networkx, if it is there
    try:
        from networkx.generators.atlas import graph_atlas_g  # type: ignore

        atlas = [a for a in graph_atlas_g() if 1 <= a.number_of_nodes() <= 7]
        by_n: dict[int, Classes] = {}
        mine: dict[int, set[int]] = {}
        for n in range(1, 8):
            by_n[n] = Classes()
            mine[n] = {by_n[n].idx(g) for g in lists[n]}
        hit: dict[int, set[int]] = {n: set() for n in range(1, 8)}
        new_class = 0
        for a in atlas:
            nodes = sorted(a.nodes())
            pos = {v: i for i, v in enumerate(nodes)}
            g = mk(len(nodes), [(pos[u], pos[v]) for u, v in a.edges()])
            n = len(g)
            before = by_n[n].count
            k = by_n[n].idx(g)
            new_class += by_n[n].count > before
            hit[n].add(k)
        T.ck(new_class == 0 and all(hit[n] == mine[n] for n in range(1, 8)) and len(atlas) == sum(known.values()), "S0 my list = atlas of networkx", f"new={new_class}")
        ctx["atlas"] = "compared"
    except ImportError:
        ctx["atlas"] = "networkx not there: comparison with the atlas skipped"
    # line graphs
    isl: dict[tuple, bool] = {}
    counts = {}
    for n in range(1, 8):
        c = 0
        for g in lists[n]:
            a = is_line(g)
            b = is_line_naive(g)
            T.ck(a == b, "S0 two root searches agree", f"{g}")
            isl[g] = a
            c += a
        counts[n] = c
    ctx["isl"] = isl
    ctx["line_counts"] = counts
    # number of line graphs: (graphs with n edges, no isolated vertex) minus (those with n-3 edges), by Whitney: 1,2,4,10,24,63,166
    expected = {1: 1, 2: 2, 3: 4, 4: 10, 5: 24, 6: 63, 7: 166}
    for n in range(1, 8):
        T.ck(counts[n] == expected[n], "S0 number of line graphs (1,2,4,10,24,63,166)", f"n={n}: {counts[n]}")


# ----------------------------------------------------------------------------- S1: Lemma 1, types, f


def section_lemma1(T: Tally, ctx: dict, shift: int = 1) -> None:
    lists = ctx["lists"]
    cl = Classes()
    nroots = 0
    for n in range(2, 8):
        for R in lists[n]:
            ed = edges_of(R)
            if not ed:
                continue
            nroots += 1
            L = line_graph(ed)
            deg = [a.bit_count() for a in R]
            tp = []
            kinds = []
            for i, (u, v) in enumerate(ed):
                t = (R[u] & R[v]).bit_count()
                r, s = sorted((deg[u] - shift, deg[v] - shift))
                X = nbhd(L, i)
                T.ck(t <= r and iso(X, cliques(r, s, t)) if t <= r else False, "L1 neighbourhood of uv in L(R) is K_(d(u)-1) ∪_t K_(d(v)-1)", f"R={R} edge {u}{v}")
                tp.append((min(deg[u], deg[v]), max(deg[u], deg[v]), t))
                kinds.append(cl.idx(X))
            different_types = len(set(tp)) == len(tp)
            different_nb = len(set(kinds)) == len(kinds)
            T.ck(different_types == different_nb, "L1 types different <=> neighbourhoods in L(R) pairwise nonisomorphic", f"R={R}")
            if (2, 2, 1) in tp and (1, 3, 0) in tp:
                T.ck(not different_types, "L1 a root with types ({2,2},1) and ({1,3},0) has two edges of one type", f"R={R}")
    ctx["lemma1_roots"] = nroots
    if shift != 1:
        return
    # second part: K_r ∪_t K_s pairwise nonisomorphic, one exception
    S = 7
    listed = [(r, s, t) for s in range(1, S + 1) for r in range(s + 1) for t in range(r + 1)]
    for a, b in combinations(listed, 2):
        same = iso(cliques(*a), cliques(*b))
        T.ck(same == ({a, b} == {(0, 2, 0), (1, 1, 1)}), "L1 K_r ∪_t K_s nonisomorphic for different (r,s,t), s<=7, except K_0∪K_2 = K_1∪_1K_1", f"{a} {b}")
    T.ck(iso(cliques(0, 2, 0), K2) and iso(cliques(1, 1, 1), K2), "L1 the exception is K_2")
    # any t independent edges give the same graph (r, s <= 4)
    for s in range(1, 5):
        for r in range(s + 1):
            cross = [(i, r + j) for i in range(r) for j in range(s)]
            for t in range(r + 1):
                want = cliques(r, s, t)
                base = edges_of(cliques(r, s, 0))
                for pick in combinations(cross, t):
                    if len({a for a, _ in pick}) == t and len({b for _, b in pick}) == t:
                        T.ck(iso(mk(r + s, base + list(pick)), want), "L1 K_r ∪_t K_s does not depend on the choice of the t independent edges")
    # the largest complete subgraph of K_r ∪_t K_s has s vertices for s >= 2 (proof of Lemma 1), s <= 5
    for r, s, t in listed:
        if 2 <= s <= 5:
            g = cliques(r, s, t)
            best = 0
            for size in range(1, r + s + 1):
                if any(all((g[a] >> b) & 1 for a, b in combinations(c, 2)) for c in combinations(range(r + s), size)):
                    best = size
            T.ck(best == s, "L1 largest complete subgraph of K_r ∪_t K_s has s vertices (s>=2)", f"{(r, s, t)}")
    # the description of f in the text
    desc = {(1, 2, 0)} | {(2, s, 0) for s in range(2, 9)} | {(2, s, 1) for s in range(2, 9)} | {(2, s, 2) for s in range(3, 9)}
    got = set()
    for s in range(1, 9):
        for r in range(s + 1):
            for t in range(r + 1):
                if (r == 2 or s == 2) and not any(iso(cliques(r, s, t), x) for x in (K2, P3, C4)):
                    got.add((r, s, t))
                T.ck(in_f(cliques(r, s, t)) == ((r, s, t) in desc), "f: membership test agrees with the list in PROOF.md (s<=8)", f"{(r, s, t)}")
    T.ck(got == desc, "f = K_2∪K_s (s>=1), K_2∪_1K_s (s>=2), K_2∪_2K_s (s>=3), for s<=8")
    T.ck(iso(cliques(2, 2, 1), P4) and iso(cliques(1, 2, 1), P3) and iso(cliques(2, 2, 2), C4), "f: P_4 = K_2∪_1K_2, P_3 = K_1∪_1K_2, C_4 = K_2∪_2K_2")


# ----------------------------------------------------------------------------- S2: Lemma 2


def section_lemma2(T: Tally, ctx: dict, need_nonadjacent: bool = True, nmax: int = 7) -> None:
    lists, isl = ctx["lists"], ctx["isl"]
    graphs_with = 0
    for n in range(4, nmax + 1):
        for g in lists[n]:
            found = False
            for a, b in edges_of(g):
                common = members(g[a] & g[b])
                for c, d in combinations(common, 2):
                    if lemma2_hyp(g, a, b, c, d, need_nonadjacent):
                        found = True
                        break
                if found:
                    break
            if found:
                graphs_with += 1
                T.ck(not isl[g], "L2 a graph with two such triangles is not a line graph (all graphs, n<=7)", f"{g}")
    T.ck(graphs_with > 0, "L2 cases exist")
    ctx["lemma2_graphs"] = graphs_with


# ----------------------------------------------------------------------------- S3: Theorem A


def exchange(R, x: int, y: int):
    """Section 2: U = L(R), u = xy, and the graphs H and G; also the root given for G."""
    rn = lambda i: f"r{i}"  # noqa: E731
    redges = [(rn(a), rn(b)) for a, b in edges_of(R)]
    U = line_named(redges)
    u = E(rn(x), rn(y))
    H = U.copy()
    for a, b in [(u, "a"), (u, "b"), ("a", "b"), ("a", "d"), ("b", "d"), ("d", "e"), ("d", "g"), ("e", "g")]:
        H.e(a, b)
    G = U.copy()
    for a, b in [(u, "g"), (u, "c"), ("g", "c"), ("c", "a"), ("c", "b"), ("a", "b"), ("a", "e"), ("b", "e")]:
        G.e(a, b)
    yy = rn(y)
    root = redges + [(yy, "y'"), (yy, "z"), ("z", "z'"), ("z", "z''"), ("z'", "z''")]
    names = {"g": E(yy, "y'"), "c": E(yy, "z"), "a": E("z", "z'"), "b": E("z", "z''"), "e": E("z'", "z''")}
    return U, u, H, G, root, names


def same_named(G: NG, L: NG, names: dict) -> bool:
    f = lambda a: names.get(a, a)  # noqa: E731
    if {f(a) for a in G.names} != set(L.names) or len(G.names) != len(L.names):
        return False
    return {frozenset((f(a), f(b))) for a, b in (tuple(e) for e in G.edge_names())} == L.edge_names()


def check_exchange(T: Tally, R, x: int, y: int, cl: Classes, leaf: bool = True, tag: str = "A") -> None:
    U, u, H, G, root, names = exchange(R, x, y)
    r = R[x].bit_count() - 1
    m = len(edges_of(R))
    if leaf:
        T.ck(r >= 1 and iso(U.nb_graph(u), cliques(0, r, 0)), f"{tag} N_U(u) = K_r")
    lo, hi = sorted((r, 2))
    Hg, Gg = H.g(), G.g()
    # the neighbourhoods named in the text
    T.ck(iso(H.nb_graph(u), cliques(lo, hi, 0)) and iso(G.nb_graph(u), cliques(lo, hi, 0)), f"{tag} N(u) = K_r ∪ K_2 in H and G")
    T.ck(H.nb_edges("a") == {frozenset((u, "b")), frozenset(("b", "d"))} and H.nb_names("a") == {u, "b", "d"}, f"{tag} N_H(a) is the path u,b,d")
    T.ck(H.nb_edges("b") == {frozenset((u, "a")), frozenset(("a", "d"))} and H.nb_names("b") == {u, "a", "d"}, f"{tag} N_H(b) is the path u,a,d")
    T.ck(H.nb_names("d") == {"a", "b", "e", "g"} and H.nb_edges("d") == {frozenset(("a", "b")), frozenset(("e", "g"))}, f"{tag} N_H(d) = K_2 ∪ K_2")
    T.ck(iso(H.nb_graph("e"), K2) and iso(H.nb_graph("g"), K2), f"{tag} N_H(e) = N_H(g) = K_2")
    T.ck(G.nb_edges("a") == {frozenset(("c", "b")), frozenset(("b", "e"))} and G.nb_names("a") == {"c", "b", "e"}, f"{tag} N_G(a) is the path c,b,e")
    T.ck(G.nb_edges("b") == {frozenset(("c", "a")), frozenset(("a", "e"))} and G.nb_names("b") == {"c", "a", "e"}, f"{tag} N_G(b) is the path c,a,e")
    T.ck(G.nb_names("c") == {u, "g", "a", "b"} and G.nb_edges("c") == {frozenset((u, "g")), frozenset(("a", "b"))}, f"{tag} N_G(c) = K_2 ∪ K_2 with parts {{u,g}}, {{a,b}}")
    T.ck(iso(G.nb_graph("e"), K2) and iso(G.nb_graph("g"), K2), f"{tag} N_G(e) = N_G(g) = K_2")
    keep = all(X.nb_names(w) == U.nb_names(w) and X.nb_edges(w) == U.nb_edges(w) for X in (H, G) for w in U.names if w != u)
    T.ck(keep, f"{tag} the vertices of U other than u keep their neighbourhoods")
    T.ck(sorted(nb_classes(Hg, cl)) == sorted(nb_classes(Gg, cl)), f"{tag} H and G have the same neighbourhoods")
    ia, ib, iu, idd = H.ix["a"], H.ix["b"], H.ix[u], H.ix["d"]
    T.ck(lemma2_hyp(Hg, ia, ib, iu, idd), f"{tag} Lemma 2 applies to H with the triangles abu, abd")
    T.ck(not is_line(Hg), f"{tag} H is not a line graph (root search)")
    T.ck(is_line(Gg), f"{tag} G is a line graph (root search)", f"R={R} x={x} y={y}")
    if leaf:
        T.ck(same_named(G, line_named(root), names), f"{tag} G is the line graph of the root given in the text, edge by edge")
    T.ck(connected(Hg) and connected(Gg), f"{tag} both connected")
    T.ck(len(Hg) == m + 5 and len(Gg) == m + 5, f"{tag} |E(R)| + 5 vertices")


def section_theorem_a(T: Tally, ctx: dict) -> None:
    lists, isl = ctx["lists"], ctx["isl"]
    cl = Classes()
    nroots = 0
    for n in range(3, 8):
        for R in lists[n]:
            if not connected(R) or (n == 7 and len(edges_of(R)) > 12):
                continue
            for y in range(n):
                if R[y].bit_count() == 1:
                    x = members(R[y])[0]
                    if R[x].bit_count() >= 2:
                        nroots += 1
                        check_exchange(T, R, x, y, cl)
    for m in range(2, 26):  # paths with m edges: n = m + 5 = 7, ..., 30
        check_exchange(T, path_graph(m + 1), 1, 0, cl, tag="A(path)")
    ctx["exchange_roots"] = nroots
    # all pairs with at most 7 vertices
    clN = Classes()
    pairs = []
    for n in range(1, 8):
        groups: dict[tuple, tuple[list, list]] = {}
        for g in lists[n]:
            key = tuple(sorted(nb_classes(g, clN)))
            groups.setdefault(key, ([], []))[isl[g]].append(g)
        found = [(g, h) for others, lines in groups.values() for g in lines for h in others]
        pairs += found
        T.ck(len(found) == (1 if n == 7 else 0), "A number of pairs (line graph, not a line graph, same neighbourhoods): 0 for n<=6, 1 for n=7", f"n={n}: {len(found)}")
        ctx.setdefault("groups", {})[n] = groups
    ctx["pairs"] = pairs
    ctx["clN"] = clN
    if len(pairs) == 1:
        G7, H7 = pairs[0]
        _, _, H, G, _, _ = exchange(path_graph(3), 1, 0)
        T.ck(iso(G7, G.g()) and iso(H7, H.g()), "A the pair with 7 vertices is the one of section 2 for the path with two edges")
        T.ck(connected(G7) and connected(H7), "A the pair with 7 vertices is connected")
        kinds = [triples(nbhd(G7, v)) for v in range(7)]
        T.ck(any((1, 2, 0) in k for k in kinds) and any((2, 2, 0) in k for k in kinds), "A/C(d) the 7-vertex pair has the neighbourhoods K_1∪K_2 and K_2∪K_2 (both in f)")
        T.ck(in_f(cliques(1, 2, 0)) and in_f(cliques(2, 2, 0)), "C(d) K_1∪K_2 and K_2∪K_2 are in f")
    # Remark of section 2: N_U(u) complete is not enough.  u = xy of type ({2,2},1), not at a leaf.
    bad = good = 0
    for n in range(3, 7):
        for R in lists[n]:
            if not connected(R):
                continue
            for x, y in edges_of(R):
                if R[x].bit_count() == 2 and R[y].bit_count() == 2 and (R[x] & R[y]).bit_count() == 1:
                    _, u, H, G, _, _ = exchange(R, x, y)
                    if is_line(G.g()):
                        good += 1
                    else:
                        bad += 1
    T.ck(bad > 0, "A Remark: with N_U(u) complete but u not at a leaf, G can fail to be a line graph", f"bad={bad} good={good}")
    ctx["remark"] = (bad, good)


# ----------------------------------------------------------------------------- S4: Theorem B


def block(k: int, variant: str = ""):
    """B_k of section 3.  Returns (number of vertices, edges, names)."""
    x = list(range(k))
    w, r, q, y = k, k + 1, k + 2, k + 3
    l = [k + 3 + j for j in range(1, k + 1)]  # l[j-1] = l_j
    ed = [(a, b) for a, b in combinations(x + [w], 2)]
    ed += [(r, xi) for xi in x] + [(r, w)]
    if variant == "q joined to w instead of y":
        ed += [(q, xi) for xi in x] + [(q, w)]
    else:
        ed += [(q, xi) for xi in x] + [(q, y)]
    ed += [(y, w)]
    ed += [(l[j - 1], x[i - 1]) for j in range(1, k + 1) for i in range(1, j + 1)]
    return 2 * k + 4, ed, {"x": x, "w": w, "r": r, "q": q, "y": y, "l": l, "T": x[0]}


def b_size(k: int) -> int:
    return k * k + 3 * k + 3


TAILS = {
    2: ([("h0", "z")], [(1, 2, 0)]),
    3: ([("h0", "g"), ("g", "z")], [(2, 2, 0), (1, 2, 0)]),
    4: ([("h0", "z"), ("h0", "g"), ("g", "u")], [(1, 3, 0), (2, 3, 0), (1, 2, 0)]),
    5: ([("h0", "z"), ("h0", "g"), ("g", "h"), ("h", "u")], [(1, 3, 0), (2, 3, 0), (2, 2, 0), (1, 2, 0)]),
    6: ([("h0", "z"), ("h0", "g"), ("h0", "h"), ("g", "h"), ("g", "u")], [(1, 4, 0), (3, 4, 1), (2, 4, 1), (2, 3, 1), (1, 3, 0)]),
}


def lemma4_i(k: int, m: int):
    """The graph of Lemma 4 (i).  Returns (n, edges, info)."""
    n, ed, nm = block(k)
    ed = list(ed)
    info = {"T": nm["T"], "l1": nm["l"][0], "new": [], "leaf": nm["l"][0]}
    if m == 0:
        return n, ed, info
    if m == 1:
        ed.append((nm["l"][0], n))
        info["new"] = [(nm["l"][0], n)]
        info["leaf"] = n
        return n + 1, ed, info
    ids: dict[str, int] = {}

    def vid(name: str) -> int:
        if name not in ids:
            ids[name] = n + len(ids)
        return ids[name]

    h0 = vid("h0")
    ed.append((nm["T"], h0))
    new = []
    for a, b in TAILS[m][0]:
        new.append((vid(a), vid(b)))
    ed += new
    info["new"] = new
    info["h0"] = h0
    return n + len(ids), ed, info


def lemma4_ii(k: int, Fn: int, Fed, z: int):
    """The graph of Lemma 4 (ii): B_k and F without its leaf z, and the edge T h_0."""
    n, ed, nm = block(k)
    ed = list(ed)
    nbrs = [b if a == z else a for a, b in Fed if z in (a, b)]
    assert len(nbrs) == 1
    h0 = nbrs[0]
    ren = {}
    for v in range(Fn):
        if v != z:
            ren[v] = n + len(ren)
    for a, b in Fed:
        if z not in (a, b):
            ed.append((ren[a], ren[b]))
    ed.append((nm["T"], ren[h0]))
    return n + len(ren), ed, {"T": nm["T"], "l1": nm["l"][0], "h0": ren[h0], "F": set(ren.values())}


def type_of(adj, u: int, v: int) -> tuple[int, int, int]:
    du, dv = adj[u].bit_count(), adj[v].bit_count()
    return (min(du, dv), max(du, dv), (adj[u] & adj[v]).bit_count())


def line_nb_different(n: int, ed) -> bool:
    """Pairwise nonisomorphic neighbourhoods in the line graph itself."""
    L = line_graph(ed)
    cl = Classes()
    ks = nb_classes(L, cl)
    return len(set(ks)) == len(ks)


def section_lemma3(T: Tally, ctx: dict, variant: str = "", ks=range(2, 15)) -> None:
    for k in ks:
        n, ed, nm = block(k, variant)
        g = mk(n, ed)
        deg = [a.bit_count() for a in g]
        T.ck(connected(g), "L3 B_k connected", f"k={k}")
        T.ck(len(ed) == len(set(map(frozenset, ed))) == b_size(k), "L3 b_k = k^2+3k+3 edges", f"k={k}")
        T.ck(len(ed) == k * (k + 1) // 2 + (k + 1) + (k + 1) + 1 + k * (k + 1) // 2, "L3 the count in the proof")
        want = {nm["x"][i - 1]: 2 * k + 3 - i for i in range(1, k + 1)}
        want |= {nm["w"]: k + 2, nm["r"]: k + 1, nm["q"]: k + 1, nm["y"]: 2}
        want |= {nm["l"][j - 1]: j for j in range(1, k + 1)}
        T.ck(all(deg[v] == d for v, d in want.items()) and len(want) == n, "L3 degrees", f"k={k}")
        T.ck(all(max(deg[u], deg[v]) >= k + 1 for u, v in ed), "L3 every edge has an end of degree >= k+1", f"k={k}")
        tp = types(g)
        T.ck(len(set(tp)) == len(tp), "L3 the types in B_k are different", f"k={k}")
        same = {frozenset((u, v)) for u, v in combinations(range(n), 2) if deg[u] == deg[v]}
        T.ck(same == {frozenset((nm["r"], nm["q"])), frozenset((nm["y"], nm["l"][1]))}, "L3 the only pairs of equal degree are {r,q} and {y,l_2}", f"k={k}")
        T.ck(all(not (g[u] >> v) & 1 for u, v in map(tuple, same)), "L3 they are not adjacent")
        T.ck(all(deg[u] != deg[v] for u, v in ed), "L3 the ends of an edge have different degrees")
        T.ck(members(g[nm["r"]] & g[nm["q"]]) == sorted(nm["x"]), "L3 the common neighbours of r and q are the x_i")
        T.ck(all((g[nm["r"]] & g[xi]).bit_count() == k and (g[nm["q"]] & g[xi]).bit_count() == k - 1 for xi in nm["x"]), "L3 r x_i in k triangles, q x_i in k-1")
        T.ck(g[nm["y"]] & g[nm["l"][1]] == 0 and members(g[nm["y"]]) == sorted((nm["q"], nm["w"])) and members(g[nm["l"][1]]) == sorted(nm["x"][:2]), "L3 y and l_2 have no common neighbour")
        between = [(u, v) for u, v in ed if {deg[u], deg[v]} == {k + 1, 2} and {u, v} & {nm["r"], nm["q"]} and {u, v} & {nm["y"], nm["l"][1]}]
        T.ck(len(between) == 1 and set(between[0]) == {nm["q"], nm["y"]}, "L3 only qy lies between {r,q} and {y,l_2}")
        Tv = nm["T"]
        T.ck(deg[Tv] == 2 * k + 2 == max(deg) and deg.count(2 * k + 2) == 1, "L3 T = x_1 is the only vertex of the largest degree 2k+2")
        T.ck(deg[nm["l"][0]] == 1 and (g[Tv] >> nm["l"][0]) & 1, "L3 l_1 is a leaf at T")
        T.ck(all((g[Tv] & g[nm["l"][j - 1]]).bit_count() == j - 1 for j in range(2, k + 1)), "L3 T l_j lies in j-1 triangles")
        if k <= 8:
            T.ck(line_nb_different(n, ed), "L3 L(B_k) has pairwise nonisomorphic neighbourhoods (line graph itself, k<=8)", f"k={k}")


def check_lemma4_graph(T: Tally, k: int, n: int, ed, info: dict, edges_wanted: int, tag: str, deep: bool) -> bool:
    g = mk(n, ed)
    deg = [a.bit_count() for a in g]
    ok = T.ck(len(set(map(frozenset, ed))) == len(ed) == edges_wanted, f"{tag} number of edges b_k + m", f"k={k}")
    ok &= T.ck(connected(g), f"{tag} connected")
    ok &= T.ck(1 in deg, f"{tag} has a leaf")
    ok &= T.ck(max(deg) <= 2 * k + 3, f"{tag} largest degree <= 2k+3")
    tp = types(g)
    ok &= T.ck(len(set(tp)) == len(tp), f"{tag} the types are different", f"k={k} edges={edges_wanted}")
    if deep:
        ok &= T.ck(line_nb_different(n, ed), f"{tag} line graph itself: neighbourhoods pairwise nonisomorphic")
    return ok


def section_lemma4(T: Tally, ctx: dict) -> None:
    for k in range(3, 11):
        for m in range(0, 7):
            if m == 6 and k < 4:
                continue
            n, ed, info = lemma4_i(k, m)
            g = mk(n, ed)
            deg = [a.bit_count() for a in g]
            check_lemma4_graph(T, k, n, ed, info, b_size(k) + m, "L4(i)", deep=k <= 6)
            T.ck(deg[info["leaf"]] == 1, "L4(i) the leaf named in the text is a leaf")
            if m == 1:
                l1 = info["l1"]
                T.ck(deg[l1] == 2 and type_of(g, *info["new"][0]) == (1, 2, 0), "L4(i) m=1: l_1 has degree 2, new edge of type ({1,2},0)")
                T.ck([e for e in ed if max(deg[e[0]], deg[e[1]]) < k + 1] == info["new"], "L4(i) m=1: the only edge without an end of degree >= k+1")
                T.ck(type_of(g, info["T"], l1) == (2, 2 * k + 2, 0), "L4(i) m=1: T l_1 has type ({2,2k+2},0)")
            if m >= 2:
                got = [type_of(g, a, b) for a, b in info["new"]]
                T.ck(got == TAILS[m][1], "L4(i) the types of the new edges are those listed", f"k={k} m={m}: {got}")
                T.ck(len(set(got)) == len(got), "L4(i) they are different from each other")
                newv = {v for e in info["new"] for v in e}
                T.ck(max(deg[v] for v in newv) <= (3 if m <= 5 else 4) <= k, "L4(i) new degrees <= 3 (m<=5), <= 4 (m=6), so <= k")
                Tv, h0 = info["T"], info["h0"]
                T.ck(deg[Tv] == 2 * k + 3 and deg.count(max(deg)) == 1 and max(deg) == 2 * k + 3, "L4(i) T has degree 2k+3, larger than all others")
                T.ck(type_of(g, Tv, h0) == (deg[h0], 2 * k + 3, 0) and 2 <= deg[h0] <= k, "L4(i) T h_0 has type ({d(h_0),2k+3},0), 2 <= d(h_0) <= k")
                # the other edges at T, as the text sorts them
                n0, ed0, nm = block(k)
                for v in members(g[Tv]):
                    if v == h0:
                        continue
                    if v == nm["l"][0]:
                        T.ck(type_of(g, Tv, v)[:2] == (1, 2 * k + 3), "L4(i) T l_1 has the degrees 1 and 2k+3")
                    elif v in nm["l"]:
                        T.ck(type_of(g, Tv, v)[2] >= 1, "L4(i) T l_j (j>=2) lies in a triangle")
                    else:
                        T.ck(deg[v] >= k + 1, "L4(i) the other edges at T have an other end of degree >= k+1")
    # Lemma 4 (ii): every small F and every leaf z
    fam = []
    for m in range(2, 11):
        for F in ctx["by_edges"][m]:
            ed = edges_of(F)
            deg = [a.bit_count() for a in F]
            if 1 in deg:
                tp = types(F)
                if len(set(tp)) == len(tp):
                    fam.append((len(F), ed, max(deg)))
    ctx["lemma4_small"] = len(fam)
    for n, ed in ctx.get("record_roots", {}).values():
        g = mk(n, ed)
        fam.append((n, ed, max(a.bit_count() for a in g)))
    ctx["lemma4_family"] = len(fam)
    used = 0
    for k in range(3, 10):
        for Fn, Fed, Fmax in fam:
            if Fmax > k:
                continue
            F = mk(Fn, Fed)
            for z in range(Fn):
                if F[z].bit_count() != 1:
                    continue
                used += 1
                n, ed, info = lemma4_ii(k, Fn, Fed, z)
                check_lemma4_graph(T, k, n, ed, info, b_size(k) + len(Fed), "L4(ii)", deep=(k <= 4 and len(Fed) <= 9))
                g = mk(n, ed)
                h0 = info["h0"]
                T.ck(g[h0].bit_count() == F[members(F[z])[0]].bit_count() >= 2, "L4(ii) h_0 has the same degree as in F, at least 2")
                T.ck(g[info["l1"]].bit_count() == 1, "L4(ii) l_1 is a leaf")
                T.ck(sorted(type_of(g, a, b) for a, b in ed if a in info["F"] and b in info["F"]) == sorted(type_of(F, a, b) for a, b in Fed if z not in (a, b)), "L4(ii) the edges of F without z keep their types")
    ctx["lemma4_ii_cases"] = used
    T.ck(used > 100, "L4(ii) enough cases", f"{used}")


def claimed_bound(m: int) -> int:
    """The bound on the largest degree of F(m) that the text of the induction uses."""
    if 7 <= m <= 11:
        return 4
    if 12 <= m <= 20:
        return max(4, (m - 2) // 2)  # ceil((m-3)/2) = (m-2)//2
    if 27 <= m <= 30:
        return 12
    k = k_of(m)
    return 2 * k + 3


def k_of(n: int) -> int:
    k = 3
    while b_size(k + 1) <= n:
        k += 1
    return k


BASE = [*range(7, 21), *range(27, 31)]
MMAX = 11


def section_induction(T: Tally, ctx: dict, n_types: int = 3000, n_line: int = 220) -> None:
    roots = ctx["record_roots"]
    built: dict[int, tuple[int, list]] = {}
    for n in BASE:
        T.ck(n in roots, "IND a root for each n = 7..20, 27..30 is in result.json", f"n={n}")
        if n not in roots:
            continue
        rn, ed = roots[n]
        g = mk(rn, ed)
        deg = [a.bit_count() for a in g]
        T.ck(len(ed) == n and connected(g) and 1 in deg, "IND base graph: n edges, connected, a leaf", f"n={n}")
        tp = types(g)
        T.ck(len(set(tp)) == len(tp), "IND base graph: types different", f"n={n}")
        T.ck(line_nb_different(rn, ed), "IND base graph: line graph itself has pairwise nonisomorphic neighbourhoods", f"n={n}")
        if n <= 11:
            T.ck(max(deg) <= 4, "IND base: largest degree <= 4 for n <= 11", f"n={n}: {max(deg)}")
        elif n <= 20:
            # ceil((n-3)/2) computed two ways in whole numbers
            c = -((3 - n) // 2)
            T.ck(c == (n - 2) // 2 and max(deg) <= max(4, c), "IND base: largest degree <= max(4, ceil((n-3)/2)) for 12..20", f"n={n}: {max(deg)}")
        else:
            T.ck(max(deg) <= 12, "IND base: largest degree <= 12 for 27..30", f"n={n}: {max(deg)}")
        built[n] = (rn, ed)
    T.ck(b_size(3) == 21 and b_size(4) == 31, "IND b_3 = 21, b_4 = 31")
    maxdeg: dict[int, int] = {}
    for n, (rn, ed) in built.items():
        maxdeg[n] = max(a.bit_count() for a in mk(rn, ed))
    for n in range(7, n_types + 1):
        if n in BASE:
            continue
        T.ck((21 <= n <= 26) or n >= 31, "IND the other numbers are 21..26 and >= 31")
        k = k_of(n)
        m = n - b_size(k)
        T.ck(k >= 3 and b_size(k) <= n < b_size(k + 1) and 0 <= m <= 2 * k + 3, "IND k >= 3, b_k <= n < b_(k+1), 0 <= m <= 2k+3", f"n={n}")
        if k == 3:
            T.ck(n <= 26 and m <= 5, "IND k = 3: n <= 26 and m <= 5", f"n={n}")
        else:
            T.ck(n >= 31, "IND k >= 4 for n >= 31")
        if m <= 6:
            T.ck(m <= 5 or k >= 4, "IND Lemma 4 (i) applies")
            vn, ed, info = lemma4_i(k, m)
        else:
            T.ck(k >= 4 and 7 <= m < b_size(k) <= n and m in built, "IND Lemma 4 (ii): F(m) is there, 7 <= m < b_k <= n", f"n={n}")
            T.ck(2 * k >= m - 3, "IND k >= (m-3)/2")
            T.ck(maxdeg[m] <= claimed_bound(m) <= k, "IND largest degree of F(m) <= bound of the text <= k", f"n={n} m={m} k={k}: {maxdeg[m]} {claimed_bound(m)}")
            Fn, Fed = built[m]
            F = mk(Fn, Fed)
            leaves = [v for v in range(Fn) if F[v].bit_count() == 1]
            T.ck(len(leaves) >= 1, "IND F(m) has a leaf")
            for z in leaves[1:] if n <= 400 else []:
                vn2, ed2, info2 = lemma4_ii(k, Fn, Fed, z)
                tp2 = types(mk(vn2, ed2))
                T.ck(len(set(tp2)) == len(tp2) == n, "IND every choice of the leaf z gives different types (n<=400)", f"n={n} z={z}")
            vn, ed, info = lemma4_ii(k, Fn, Fed, leaves[0])
        g = mk(vn, ed)
        deg = [a.bit_count() for a in g]
        T.ck(len(ed) == n == len(set(map(frozenset, ed))), "IND F(n) has n edges", f"n={n}")
        T.ck(connected(g) and 1 in deg, "IND F(n) connected with a leaf", f"n={n}")
        tp = types(g)
        T.ck(len(set(tp)) == n, "IND the types in F(n) are different", f"n={n}")
        T.ck(max(deg) <= 2 * k + 3 == claimed_bound(n), "IND largest degree of F(n) <= 2k+3", f"n={n}")
        if n <= n_line:
            T.ck(line_nb_different(vn, ed), "IND line graph of F(n) itself: n vertices, neighbourhoods pairwise nonisomorphic (n<=%d)" % n_line, f"n={n}")
            T.ck(connected(line_graph(ed)), "IND L(F(n)) connected")
        built[n] = (vn, ed)
        maxdeg[n] = max(deg)
    ctx["built_to"] = n_types
    # information only (no check): what the construction gives for n = 27..30 with k = 3, where the text uses recorded graphs
    note = []
    for n in range(27, 31):
        m = n - b_size(3)
        if m == 6:
            vn, ed, _ = lemma4_i(3, 6)
        else:
            Fn, Fed = built[m]
            F = mk(Fn, Fed)
            vn, ed, _ = lemma4_ii(3, Fn, Fed, [v for v in range(Fn) if F[v].bit_count() == 1][0])
        tp = types(mk(vn, ed))
        note.append(f"n={n}: {'types different' if len(set(tp)) == len(tp) else 'two edges of one type'}")
    ctx["k3_note"] = "; ".join(note)
    n1, e1, _ = block(1)
    t1 = types(mk(n1, e1))
    ctx["b1_note"] = f"B_1 has {len(e1)} edges, types {'different' if len(set(t1)) == len(t1) else 'not different'}"
    # the bounds alone, for every n up to 300000 (whole numbers)
    N = 300000
    k = 3
    bad = 0
    kk: dict[int, int] = {}
    for n in range(21, N + 1):
        while b_size(k + 1) <= n:
            k += 1
        kk[n] = k
        if n in BASE:
            continue
        m = n - b_size(k)
        if not (0 <= m <= 2 * k + 3):
            bad += 1
        if k == 3 and not (n <= 26 and m <= 5):
            bad += 1
        if m >= 7:
            if 7 <= m <= 11:
                bound = 4
            elif m <= 20:
                bound = max(4, (m - 2) // 2)
            elif 27 <= m <= 30:
                bound = 12
            else:
                bound = 2 * kk[m] + 3
            if not (k >= 4 and bound <= k and m < b_size(k)):
                bad += 1
    T.ck(bad == 0, "IND the bounds of the induction hold for every n up to 300000", f"bad={bad}")
    # the stated ranges, each m with the least k that can occur
    for m in [*range(12, 21), *range(27, 31)]:
        kmin = max(4, (m - 2) // 2)  # least k with m <= 2k+3 and k >= 4
        T.ck(2 * kmin + 3 >= m and (kmin == 4 or 2 * (kmin - 1) + 3 < m), "IND least k for m")
        T.ck(maxdeg[m] <= claimed_bound(m) <= kmin, "IND m in 12..20, 27..30: largest degree <= bound <= least k", f"m={m}: {maxdeg[m]} {claimed_bound(m)} {kmin}")
        T.ck(m <= 20 or kmin >= 12, "IND 27 <= m <= 30 gives k >= 12")
    for kp in range(3, 2000):
        T.ck(kp * (kp + 3) >= 2 * (2 * kp + 3) and kp * kp - kp - 6 == (kp - 3) * (kp + 2) >= 0, "IND k'(k'+3)/2 >= 2k'+3 for k' >= 3")
    for kp in range(3, 400):
        T.ck(b_size(kp + 1) - b_size(kp) == 2 * kp + 4, "IND b_(k+1) - b_k = 2k+4")


def section_few_vertices(T: Tally, ctx: dict) -> None:
    lists, isl, clN = ctx["lists"], ctx["isl"], ctx["clN"]
    info = {}
    for n in range(1, 8):
        line_irr = 0
        any_irr = 0
        for g in lists[n]:
            ks = nb_classes(g, clN)
            if len(set(ks)) == n:
                any_irr += 1
                line_irr += isl[g]
        info[n] = (any_irr, line_irr)
        if 2 <= n <= 6:
            T.ck(line_irr == 0, "B no line graph with 2..6 vertices has pairwise nonisomorphic neighbourhoods", f"n={n}")
        if n == 7:
            T.ck(line_irr >= 1, "B a line graph with 7 vertices and pairwise nonisomorphic neighbourhoods exists")
        if 2 <= n <= 5:
            T.ck(any_irr == 0, "STATEMENT no graph at all with 2..5 vertices has pairwise nonisomorphic neighbourhoods")
        if n in (6, 7):
            T.ck(any_irr >= 1, "STATEMENT such graphs exist for n = 6, 7")
    ctx["irregular"] = info


# ----------------------------------------------------------------------------- S5: Theorem C


def kind_ok(G: NG, name, triple) -> bool:
    return triple in triples(G.nb_graph(name))


def f_members(g, cl: Classes) -> set[int]:
    return {cl.idx(nbhd(g, v)) for v in range(len(g)) if in_f(nbhd(g, v))}


def case_a(s: int, variant: str = ""):
    R0 = []
    for i in (1, 2, 3):
        R0.append(("O", f"m{i}"))
        for j in range(1, s + 1):
            R0.append((f"m{i}", f"l{i}_{j}"))
    L0 = line_named(R0)
    p = {i: E(f"m{i}", f"l{i}_1") for i in (1, 2, 3)}
    H = L0.copy()
    third = p[3] if variant != "e, g at p_2 in H" else p[2]
    for a, b in [("a", "b"), ("a", p[1]), ("b", p[1]), ("a", p[2]), ("b", p[2]), ("e", "g"), ("e", third), ("g", third)]:
        H.e(a, b)
    G = L0.copy()
    for a, b in [("a", "b"), ("a", p[1]), ("b", p[1]), ("a", "e"), ("b", "e"), ("g", p[2]), ("g", p[3]), (p[2], p[3])]:
        G.e(a, b)
    root = []
    for u, v in R0:
        u2 = "L" if u in ("l2_1", "l3_1") else u
        v2 = "L" if v in ("l2_1", "l3_1") else v
        root.append((u2, v2))
    root += [("l1_1", "v"), ("l1_1", "v'"), ("v", "v'"), ("L", "g'")]
    names = {"a": E("l1_1", "v"), "b": E("l1_1", "v'"), "e": E("v", "v'"), "g": E("L", "g'"), p[2]: E("m2", "L"), p[3]: E("m3", "L")}
    return R0, L0, p, H, G, root, names


def section_c_a(T: Tally, ctx: dict, variant: str = "", ss=range(1, 10)) -> None:
    for s in ss:
        cl = Classes()
        R0, L0, p, H, G, root, names = case_a(s, variant)
        lo, hi = sorted((2, s))
        tau = (lo, hi, 0)
        T.ck(in_f(cliques(*tau)), "C(a) τ = K_2 ∪ K_s is in f")
        T.ck(all(kind_ok(L0, E("O", f"m{i}"), tau) for i in (1, 2, 3)), "C(a) O m_i has τ in L(R_0)")
        T.ck(all(kind_ok(L0, E(f"m{i}", f"l{i}_{j}"), (0, s, 0)) for i in (1, 2, 3) for j in range(1, s + 1)), "C(a) leaf edges have K_s")
        T.ck(not in_f(cliques(0, s, 0)), "C(a) K_s is not in f")
        T.ck(not any(L0.has(p[i], p[j]) for i, j in ((1, 2), (1, 3), (2, 3))), "C(a) p_1, p_2, p_3 pairwise not adjacent")
        for X, nm in ((H, "H"), (G, "G")):
            T.ck(all(kind_ok(X, p[i], tau) for i in (1, 2, 3)), f"C(a) p_i have τ in {nm}", f"s={s}")
            T.ck(iso(X.nb_graph("a"), P3) and iso(X.nb_graph("b"), P3), f"C(a) a, b have P_3 in {nm}")
            T.ck(iso(X.nb_graph("e"), K2) and iso(X.nb_graph("g"), K2), f"C(a) e, g have K_2 in {nm}")
            keep = all(X.nb_names(w) == L0.nb_names(w) and X.nb_edges(w) == L0.nb_edges(w) for w in L0.names if w not in p.values())
            T.ck(keep, f"C(a) the other vertices keep their neighbourhoods in {nm}")
            T.ck(connected(X.g()) and len(X.g()) == 3 * s + 7, f"C(a) {nm} connected with 3s+7 vertices")
            T.ck(f_members(X.g(), cl) == {cl.idx(cliques(*tau))}, f"C(a) τ is the only member of f in {nm}", f"s={s}")
        Hg, Gg = H.g(), G.g()
        T.ck(sorted(nb_classes(Hg, cl)) == sorted(nb_classes(Gg, cl)), "C(a) same neighbourhoods", f"s={s}")
        ia, ib, i1, i2 = H.ix["a"], H.ix["b"], H.ix[p[1]], H.ix[p[2]]
        T.ck(lemma2_hyp(Hg, ia, ib, i1, i2), "C(a) Lemma 2 applies to H with the triangles a b p_1, a b p_2")
        for i in (1, 2):
            w = E("O", f"m{i}")
            T.ck([H.has(w, x) for x in ("a", "b", p[i])] == [False, False, True], "C(a) O m_i is adjacent to exactly p_i among a, b, p_i")
        T.ck(not is_line(Hg), "C(a) H is not a line graph (root search)")
        T.ck(is_line(Gg), "C(a) G is a line graph (root search)")
        T.ck(same_named(G, line_named(root), names), "C(a) G is the line graph of the root given in the text, edge by edge")


def core_b(s: int) -> tuple[int, ...]:
    """P = 0..s (v_1 = 0, x = 1), Q = s+1..2s+1 (v_2 = s+1, v_3 = s+2)."""
    P = list(range(s + 1))
    Q = list(range(s + 1, 2 * s + 2))
    ed = list(combinations(P, 2)) + list(combinations(Q, 2)) + [(0, s + 1), (0, s + 2), (s + 1, 1)]
    return mk(2 * s + 2, ed)


def core_c(s: int, variant: str = "") -> tuple[int, ...]:
    """P = 0..s (p_i = i-1), Q = s+1..2s+1 (q_j = s+j)."""
    P = list(range(s + 1))
    Q = list(range(s + 1, 2 * s + 2))
    cross = [(i - 1, s + j) for i in (1, 2, 3) for j in (1, 2, 3) if i != j]
    if variant == "five edges in the core":
        cross = cross[1:]
    return mk(2 * s + 2, list(combinations(P, 2)) + list(combinations(Q, 2)) + cross)


def frame_edges() -> list:
    out = []
    for i in range(1, 7):
        out += [("O", f"c{i}"), (f"c{i}", f"c{i}a"), (f"c{i}", f"c{i}b"), (f"c{i}", f"B{i}")]
    return out


def pad(T: Tally, ed: list, s: int, tag: str) -> dict[int, list]:
    """Give each B_i leaves up to degree s+1.  Returns the leaf edges at each B_i."""
    out = {}
    for i in range(1, 7):
        B = f"B{i}"
        d = sum(B in e for e in ed)
        T.ck(d <= s + 1, f"{tag} B_i has degree <= s+1 before the leaves are added")
        out[i] = []
        for j in range(1, s + 2 - d):
            ed.append((B, f"B{i}_leaf{j}"))
            out[i].append(E(B, f"B{i}_leaf{j}"))
    return out


def count_kinds(X: NG, names, triple) -> int:
    return sum(1 for a in names if triple in triples(X.nb_graph(a)))


def check_frame(T: Tally, X: NG, s: int, tag: str) -> None:
    ok = all(kind_ok(X, E("O", f"c{i}"), (3, 5, 0)) and kind_ok(X, E(f"c{i}", f"B{i}"), (3, s, 0)) and kind_ok(X, E(f"c{i}", f"c{i}a"), (0, 3, 0)) and kind_ok(X, E(f"c{i}", f"c{i}b"), (0, 3, 0)) for i in range(1, 7))
    T.ck(ok, f"{tag} frame: O c_i has K_3∪K_5, c_i B_i has K_3∪K_s, leaf edges at c_i have K_3")


def section_c_b(T: Tally, ctx: dict, variant: str = "") -> None:
    T.ck(not in_f(cliques(3, 5, 0)) and not in_f(cliques(0, 3, 0)), "C frame: K_3∪K_5 and K_3 are not in f")
    for s in range(2, 9):
        cl = Classes()
        tau = (2, s, 1)
        core = core_b(s)
        v1, x, v2, v3 = 0, 1, s + 1, s + 2
        T.ck(in_f(cliques(*tau)), "C(b) τ = K_2 ∪_1 K_s is in f")
        # the core, vertex by vertex
        nb1 = set(members(core[v1]))
        T.ck(nb1 == set(range(1, s + 1)) | {v2, v3} and [(a, b) for a in range(1, s + 1) for b in (v2, v3) if (core[a] >> b) & 1] == [(x, v2)], "C(b) core: N(v_1) is K_s on P-v_1, K_2 on v_2 v_3, only the edge x v_2 between")
        nb2 = set(members(core[v2]))
        T.ck(nb2 == set(range(s + 2, 2 * s + 2)) | {v1, x} and [(a, b) for a in range(s + 2, 2 * s + 2) for b in (v1, x) if (core[a] >> b) & 1] == [(v3, v1)], "C(b) core: N(v_2) is K_s on Q-v_2, K_2 on v_1 x, only the edge v_3 v_1 between")
        T.ck(triples(nbhd(core, v1)) == (tau,) and triples(nbhd(core, v2)) == (tau,), "C(b) core: v_1 and v_2 have τ")
        T.ck((1, s, 1) in triples(nbhd(core, x)) and (1, s, 1) in triples(nbhd(core, v3)), "C(b) core: x and v_3 have K_1 ∪_1 K_s")
        T.ck(not in_f(cliques(1, s, 1)) and (s != 2 or iso(cliques(1, s, 1), P3)), "C(b) K_1 ∪_1 K_s is not in f (P_3 for s=2)")
        rest = [v for v in range(2 * s + 2) if v not in (v1, x, v2, v3)]
        T.ck(len(rest) == 2 * (s - 1) and all((0, s, 0) in triples(nbhd(core, v)) for v in rest), "C(b) core: the other 2(s-1) vertices have K_s")
        T.ck(lemma2_hyp(core, v1, v2, v3, x), "C(b) core: Lemma 2 applies with the triangles v_1 v_2 v_3 and v_1 v_2 x")
        third_p, third_q = 2, s + 3
        T.ck([(core[third_p] >> a) & 1 for a in (v1, v2, v3)] == [1, 0, 0] and [(core[third_q] >> a) & 1 for a in (v1, v2, x)] == [0, 1, 0], "C(b) core: the third vertices of P and Q are as the text says")
        T.ck(not is_line(core), "C(b) the core is not a line graph (root search)")
        # disconnected, 2s+6 vertices
        paw = [("a1", "a2"), ("a2", "a3"), ("a1", "a3"), ("a1", "a4")]
        Lp = line_named(paw)
        T.ck(sorted(sorted(triples(Lp.nb_graph(a))) for a in Lp.names) == sorted([[(1, 2, 1)], [(1, 2, 1)], [(0, 2, 0), (1, 1, 1)], [(0, 2, 0), (1, 1, 1)]]), "C(b) line graph of a triangle with one leaf: P_3, P_3, K_2, K_2")
        H = disjoint(core, Lp.g())
        R1 = [("p", "q"), ("p", "B"), ("q", "B"), ("p", "lp")] + [("B", f"lB{j}") for j in range(1, s)]
        L1 = line_named(R1)
        T.ck(kind_ok(L1, E("p", "B"), tau) and kind_ok(L1, E("q", "B"), (1, s, 1)) and iso(L1.nb_graph(E("p", "q")), P3) and iso(L1.nb_graph(E("p", "lp")), K2) and all(kind_ok(L1, E("B", f"lB{j}"), (0, s, 0)) for j in range(1, s)), "C(b) L(R_1): pB has τ, qB has K_1∪_1K_s, pq has P_3, leaf at p has K_2, leaf edges at B have K_s")
        G = disjoint(L1.g(), L1.g())
        T.ck(len(H) == len(G) == 2 * s + 6, "C(b) disconnected: 2s+6 vertices")
        T.ck(sorted(nb_classes(H, cl)) == sorted(nb_classes(G, cl)), "C(b) disconnected: same neighbourhoods", f"s={s}")
        T.ck(f_members(H, cl) == f_members(G, cl) == {cl.idx(cliques(*tau))}, "C(b) disconnected: τ is the only member of f", f"s={s}")
        T.ck(not is_line(H) and is_line(G), "C(b) disconnected: H is not a line graph, G is (root search)")
        T.ck(not connected(H) and not connected(G), "C(b) disconnected: neither is connected")
        if s == 2:
            T.ck(iso(cliques(*tau), P4), "C(b) s=2: τ = P_4")
        # connected, 6s+22 vertices, s >= 3 (variant: also s = 2)
        if s < 3 and variant != "connected for s=2":
            continue
        if variant == "connected for s=2" and s != 2:
            continue
        edH = frame_edges() + [("q", "r"), ("q", "B1"), ("r", "B1"), ("B2", "B3"), ("B3", "B4"), ("B2", "B4")]
        leavesH = pad(T, edH, s, "C(b)")
        Hn = line_named(edH)
        nv1, nx = leavesH[5][0], leavesH[5][1]
        nv2, nv3 = leavesH[6][0], leavesH[6][1]
        for a, b in [(nv1, nv2), (nv1, nv3), (nv2, nx)]:
            Hn.e(a, b)
        edG = frame_edges() + [("p", "B1"), ("p", "B2"), ("B1", "B2"), ("q", "B3"), ("q", "B4"), ("B3", "B4"), ("r", "B5"), ("r", "B6"), ("B5", "B6"), ("p", "lp")]
        leavesG = pad(T, edG, s, "C(b)")
        Gn = line_named(edG)
        Hg, Gg = Hn.g(), Gn.g()
        T.ck(len(Hg) == len(Gg) == 6 * s + 22 == 24 + 1 + 4 + 3 + 2 + 6 * (s - 2), "C(b) connected: 6s+22 vertices", f"s={s}")
        check_frame(T, Hn, s, "C(b) H")
        check_frame(T, Gn, s, "C(b) G")
        T.ck(not in_f(cliques(min(3, s), max(3, s), 0)), "C(b) K_3∪K_s is not in f", f"s={s}")
        T.ck(iso(Hn.nb_graph(E("q", "r")), K2), "C(b) H: qr has K_2")
        T.ck(all(kind_ok(Hn, a, (1, s, 1)) for a in (E("q", "B1"), E("r", "B1"), nx, nv3)), "C(b) H: q B_1, r B_1, x, v_3 have K_1∪_1K_s")
        T.ck(all(kind_ok(Hn, E(a, b), (s, s, 1)) for a, b in (("B2", "B3"), ("B3", "B4"), ("B2", "B4"))), "C(b) H: the edges of the triangle B_2B_3B_4 have K_s∪_1K_s")
        T.ck(kind_ok(Hn, nv1, tau) and kind_ok(Hn, nv2, tau), "C(b) H: v_1 and v_2 have τ")
        restH = [a for i in range(1, 7) for a in leavesH[i] if a not in (nv1, nx, nv2, nv3)]
        T.ck(len(restH) == 6 * (s - 2) and all(kind_ok(Hn, a, (0, s, 0)) for a in restH) and all(len(leavesH[i]) == (s - 2 if i <= 4 else s) for i in range(1, 7)), "C(b) H: 6(s-2) leaf edges with K_s, s-2 at each B_i")
        T.ck(iso(Gn.nb_graph(E("p", "lp")), K2), "C(b) G: the leaf edge at p has K_2")
        T.ck(all(kind_ok(Gn, a, (1, s, 1)) for a in (E("q", "B3"), E("q", "B4"), E("r", "B5"), E("r", "B6"))), "C(b) G: q B_3, q B_4, r B_5, r B_6 have K_1∪_1K_s")
        T.ck(all(kind_ok(Gn, E(a, b), (s, s, 1)) for a, b in (("B1", "B2"), ("B3", "B4"), ("B5", "B6"))), "C(b) G: B_1B_2, B_3B_4, B_5B_6 have K_s∪_1K_s")
        T.ck(kind_ok(Gn, E("p", "B1"), tau) and kind_ok(Gn, E("p", "B2"), tau), "C(b) G: p B_1 and p B_2 have τ")
        restG = [a for i in range(1, 7) for a in leavesG[i]]
        T.ck(len(restG) == 6 * (s - 2) and all(kind_ok(Gn, a, (0, s, 0)) for a in restG) and all(len(leavesG[i]) == s - 2 for i in range(1, 7)), "C(b) G: s-2 leaf edges at each B_i with K_s")
        T.ck(sorted(nb_classes(Hg, cl)) == sorted(nb_classes(Gg, cl)), "C(b) connected: same neighbourhoods", f"s={s}")
        T.ck(f_members(Hg, cl) == f_members(Gg, cl) == {cl.idx(cliques(*tau))}, "C(b) connected: τ is the only member of f", f"s={s}")
        T.ck(not in_f(cliques(s, s, 1)) and not in_f(cliques(1, s, 1)), "C(b) K_s∪_1K_s and K_1∪_1K_s are not in f", f"s={s}")
        T.ck(connected(Hg) and connected(Gg), "C(b) connected: both connected")
        Pn = [nv1, nx] + [a for a in leavesH[5] if a not in (nv1, nx)] + [E("c5", "B5")]
        Qn = [nv2, nv3] + [a for a in leavesH[6] if a not in (nv2, nv3)] + [E("c6", "B6")]
        T.ck(induced(Hg, [Hn.ix[a] for a in Pn + Qn]) == core, "C(b) connected: H contains the core as an induced subgraph, with P, Q the edges at B_5, B_6")
        T.ck(not is_line(Hg), "C(b) connected: H is not a line graph (root search)")
        T.ck(is_line(Gg), "C(b) connected: G is a line graph (root search)")


def section_c_c(T: Tally, ctx: dict, variant: str = "") -> None:
    C4kind = (2, 2, 2)
    for s in range(3, 9):
        cl = Classes()
        tau = (2, s, 2)
        core = core_c(s, variant)
        p = [0, 1, 2]
        q = [s + 1, s + 2, s + 3]
        T.ck(in_f(cliques(*tau)), "C(c) τ = K_2 ∪_2 K_s is in f")
        T.ck(set(members(core[p[0]])) == set(range(1, s + 1)) | {q[1], q[2]} and sorted((a, b) for a in range(1, s + 1) for b in (q[1], q[2]) if (core[a] >> b) & 1) == [(p[1], q[2]), (p[2], q[1])], "C(c) core: N(p_1) is K_s on P-p_1, K_2 on q_2 q_3, with the edges p_3 q_2 and p_2 q_3 between")
        T.ck(all(triples(nbhd(core, v)) == (tau,) for v in p + q), "C(c) core: all six vertices have τ", f"s={s}")
        rest = [v for v in range(2 * s + 2) if v not in p + q]
        T.ck(len(rest) == 2 * (s - 2) and all((0, s, 0) in triples(nbhd(core, v)) for v in rest), "C(c) core: the other 2(s-2) vertices have K_s")
        T.ck(lemma2_hyp(core, p[0], q[1], q[2], p[2]), "C(c) core: Lemma 2 applies with the triangles p_1 q_2 q_3 and p_1 q_2 p_3")
        T.ck([(core[3] >> a) & 1 for a in (p[0], q[1], q[2])] == [1, 0, 0] and [(core[s + 4] >> a) & 1 for a in (p[0], q[1], p[2])] == [0, 1, 0], "C(c) core: the fourth vertices of P and Q are as the text says")
        T.ck(not is_line(core), "C(c) the core is not a line graph (root search)")
        # disconnected, 2s+8 vertices
        K4 = list(combinations(("k1", "k2", "k3", "k4"), 2))
        LK4 = line_named(K4)
        T.ck(all(iso(LK4.nb_graph(a), C4) for a in LK4.names) and len(LK4.names) == 6, "C(c) L(K_4): all six neighbourhoods are C_4")
        H = disjoint(core, LK4.g())
        R2 = K4 + [("k1", f"lk{j}") for j in range(1, s - 1)]
        L2 = line_named(R2)
        T.ck(count_kinds(L2, L2.names, tau) == 3 and count_kinds(L2, L2.names, C4kind) == 3 and count_kinds(L2, L2.names, (0, s, 0)) == s - 2 and len(L2.names) == s + 4, "C(c) each copy: three times τ, three times C_4, s-2 times K_s")
        G = disjoint(L2.g(), L2.g())
        T.ck(len(H) == len(G) == 2 * s + 8, "C(c) disconnected: 2s+8 vertices")
        T.ck(sorted(nb_classes(H, cl)) == sorted(nb_classes(G, cl)), "C(c) disconnected: same neighbourhoods", f"s={s}")
        T.ck(f_members(H, cl) == f_members(G, cl) == {cl.idx(cliques(*tau))}, "C(c) disconnected: τ is the only member of f", f"s={s}")
        T.ck(not is_line(H) and is_line(G), "C(c) disconnected: H is not a line graph, G is (root search)")
        # connected, 6s+18 vertices
        edH = frame_edges() + [(f"B{i}", f"B{j}") for i, j in combinations(range(1, 5), 2)]
        leavesH = pad(T, edH, s, "C(c)")
        Hn = line_named(edH)
        pn, qn = leavesH[5][:3], leavesH[6][:3]
        cross = [(pn[i], qn[j]) for i in range(3) for j in range(3) if i != j]
        if variant == "five edges in the core":
            cross = cross[1:]
        for a, b in cross:
            Hn.e(a, b)
        edG = frame_edges() + list(combinations(("p", "B1", "B2", "B3"), 2)) + list(combinations(("q", "B4", "B5", "B6"), 2))
        leavesG = pad(T, edG, s, "C(c)")
        Gn = line_named(edG)
        Hg, Gg = Hn.g(), Gn.g()
        T.ck(len(Hg) == len(Gg) == 6 * s + 18, "C(c) connected: 6s+18 vertices", f"s={s}")
        check_frame(T, Hn, s, "C(c) H")
        check_frame(T, Gn, s, "C(c) G")
        T.ck(all(kind_ok(Hn, E(f"B{i}", f"B{j}"), (s, s, 2)) for i, j in combinations(range(1, 5), 2)), "C(c) H: the six edges between B_1..B_4 have K_s∪_2K_s")
        T.ck(not in_f(cliques(s, s, 2)), "C(c) K_s∪_2K_s is not in f")
        T.ck(all(kind_ok(Hn, a, tau) for a in pn + qn), "C(c) H: the six vertices of the core have τ", f"s={s}")
        restH = [a for i in range(1, 7) for a in leavesH[i] if a not in pn + qn]
        T.ck(len(restH) == 6 * (s - 3) and all(kind_ok(Hn, a, (0, s, 0)) for a in restH), "C(c) H: s-3 leaf edges at each B_i have K_s")
        T.ck(all(kind_ok(Gn, E("p", f"B{i}"), tau) for i in (1, 2, 3)) and all(kind_ok(Gn, E("q", f"B{i}"), tau) for i in (4, 5, 6)), "C(c) G: p B_i and q B_i have τ")
        T.ck(all(kind_ok(Gn, E(f"B{i}", f"B{j}"), (s, s, 2)) for tri in ((1, 2, 3), (4, 5, 6)) for i, j in combinations(tri, 2)), "C(c) G: the six edges B_iB_j have K_s∪_2K_s")
        restG = [a for i in range(1, 7) for a in leavesG[i]]
        T.ck(len(restG) == 6 * (s - 3) and all(kind_ok(Gn, a, (0, s, 0)) for a in restG) and all(len(leavesG[i]) == s - 3 for i in range(1, 7)), "C(c) G: s-3 leaf edges at each B_i have K_s")
        T.ck(sorted(nb_classes(Hg, cl)) == sorted(nb_classes(Gg, cl)), "C(c) connected: same neighbourhoods", f"s={s}")
        T.ck(f_members(Hg, cl) == f_members(Gg, cl) == {cl.idx(cliques(*tau))}, "C(c) connected: τ is the only member of f", f"s={s}")
        T.ck(connected(Hg) and connected(Gg), "C(c) connected: both connected")
        Pn = pn + [a for a in leavesH[5] if a not in pn] + [E("c5", "B5")]
        Qn = qn + [a for a in leavesH[6] if a not in qn] + [E("c6", "B6")]
        T.ck(induced(Hg, [Hn.ix[a] for a in Pn + Qn]) == core, "C(c) connected: H contains the core as an induced subgraph")
        T.ck(not is_line(Hg), "C(c) connected: H is not a line graph (root search)")
        T.ck(is_line(Gg), "C(c) connected: G is a line graph (root search)")


def connected_by_edges(mmax: int) -> dict[int, list[tuple[int, ...]]]:
    """All connected graphs with m edges, m = 1..mmax, up to isomorphism (by adding one edge)."""
    out = {1: [mk(2, [(0, 1)])]}
    for m in range(2, mmax + 1):
        cl = Classes()
        new = []
        for g in out[m - 1]:
            n = len(g)
            cands = []
            for u in range(n):
                for v in range(u + 1, n):
                    if not (g[u] >> v) & 1:
                        h = list(g)
                        h[u] |= 1 << v
                        h[v] |= 1 << u
                        cands.append(tuple(h))
                h = list(g) + [1 << u]
                h[u] |= 1 << n
                cands.append(tuple(h))
            for h in cands:
                before = cl.count
                cl.idx(h)
                if cl.count > before:
                    new.append(h)
        out[m] = new
    return out


def section_c_d(T: Tally, ctx: dict) -> None:
    lists = ctx["lists"]
    by_edges = ctx["by_edges"]
    mmax = max(by_edges)
    known = {1: 1, 2: 1, 3: 3, 4: 5, 5: 12, 6: 30, 7: 79, 8: 227, 9: 710, 10: 2322, 11: 8071}
    for m in range(1, mmax + 1):
        T.ck(len(by_edges[m]) == known[m], "C(d) number of connected graphs with m edges (1,1,3,5,12,30,79,227,710,2322,8071)", f"m={m}: {len(by_edges[m])}")
    # the same numbers from my list of graphs with at most 7 vertices
    for m in range(1, mmax + 1):
        for n in range(2, 8):
            a = sum(1 for g in by_edges[m] if len(g) == n)
            b = sum(1 for g in lists[n] if connected(g) and len(edges_of(g)) == m)
            T.ck(a == b, "C(d) connected graphs with n<=7 vertices and m edges: two lists agree", f"n={n} m={m}: {a} {b}")
    # the four roots of the text
    base = [("p", "B"), ("p", "q"), ("B", "q"), ("p", "w"), ("B", "z")]
    four = {
        "case 1, d(q)=2": base,
        "case 1, d(q)=3": base + [("q", "v")],
        "case 2, d(w)=2": base + [("q", "w")],
        "case 2, d(w)=3": base + [("q", "w"), ("w", "v")],
    }
    four_g = {}
    for name, ed in four.items():
        vs = sorted({v for e in ed for v in e})
        pos = {v: i for i, v in enumerate(vs)}
        four_g[name] = mk(len(vs), [(pos[a], pos[b]) for a, b in ed])
    T.ck(sorted(len(edges_of(g)) for g in four_g.values()) == [5, 6, 6, 7], "C(d) the four roots have 5, 6, 6, 7 edges")
    hits = []
    star_ok = True
    for m in range(1, mmax + 1):
        for R in by_edges[m]:
            ed = edges_of(R)
            L = line_graph(ed)
            nbs = [nbhd(L, i) for i in range(len(ed))]
            members_f = [X for X in nbs if in_f(X)]
            if members_f and all(iso(X, P4) for X in members_f):
                hits.append(R)
                # (*) for this root
                deg = [a.bit_count() for a in R]
                for u, v in ed:
                    for a, b in ((u, v), (v, u)):
                        if deg[a] == 3:
                            e = deg[b]
                            star_ok &= e == 1 or (e in (2, 3) and (R[a] & R[b]) != 0)
    T.ck(star_ok, "C(d) (*) holds in every connected root with <= %d edges whose line graph has P_4 and no other member of f" % mmax)
    T.ck(len(hits) == 4 and all(sum(iso(R, g) for g in four_g.values()) == 1 for R in hits) and all(sum(iso(R, g) for R in hits) == 1 for g in four_g.values()), "C(d) connected roots with <= %d edges, P_4 and no other member of f in the line graph: exactly the four of the text" % mmax, f"{len(hits)}")
    ctx["d_hits"] = [len(edges_of(R)) for R in hits]
    # none of the four line graphs is the G of a pair with at most 7 vertices
    groups, clN = ctx["groups"], ctx["clN"]
    for name, g in four_g.items():
        L = line_graph(edges_of(g))
        key = tuple(sorted(nb_classes(L, clN)))
        others, lines = groups[len(L)].get(key, ([], []))
        T.ck(len(others) == 0 and any(iso(L, x) for x in lines), "C(d) no graph that is not a line graph has the neighbourhoods of L(R), for each of the four roots", name)
    # directly: no pair with at most 7 vertices has a connected G in which P_4 is the only member of f
    bad = 0
    for G, H in ctx["pairs"]:
        fm = [nbhd(G, v) for v in range(len(G)) if in_f(nbhd(G, v))]
        if connected(G) and fm and all(iso(X, P4) for X in fm):
            bad += 1
    T.ck(bad == 0, "C(d) no pair with at most 7 vertices has P_4 as its only member of f")


def section_theorem5(T: Tally, ctx: dict) -> None:
    """The cited Theorem 5 (C2) of the source, on all graphs with at most 7 vertices (a sanity test of the citation)."""
    lists, isl = ctx["lists"], ctx["isl"]
    seen = 0
    for n in range(2, 8):
        for g in lists[n]:
            if any(a == 0 for a in g):
                continue
            nbs = [nbhd(g, v) for v in range(n)]
            if any(in_f(X) for X in nbs):
                continue
            seen += 1
            T.ck(isl[g] == all(len(triples(X)) > 0 for X in nbs), "Source Thm 5 (C2) on all graphs with <= 7 vertices", f"{g}")
    ctx["thm5_graphs"] = seen


# ----------------------------------------------------------------------------- record


def read_record(T: Tally, ctx: dict) -> None:
    path = Path("problems/line_graph_neighbourhoods/result.json")
    data = json.loads(path.read_text())
    roots = {}
    T.ck(isinstance(data, dict) and set(data) == {"roots", "pairs"} and len(data["roots"]) == len(BASE), "REC result.json has 18 roots and the pairs")
    for n, ed in zip(BASE, data["roots"]):
        ok = all(type(a) is int and type(b) is int and 0 <= a < b for a, b in ed) and len({(a, b) for a, b in ed}) == len(ed) == n
        T.ck(ok, "REC root: n different edges, whole numbers", f"n={n}")
        vn = max(b for _, b in ed) + 1
        roots[n] = (vn, [(a, b) for a, b in ed])
    ctx["record_roots"] = roots
    ctx["record_pairs"] = data["pairs"]


def section_record_pair(T: Tally, ctx: dict) -> None:
    rp = ctx["record_pairs"]
    T.ck(len(rp) == 1 and rp[0]["vertices"] == 7, "REC one pair, with 7 vertices")
    if len(ctx["pairs"]) == 1 and len(rp) == 1:
        G7, H7 = ctx["pairs"][0]
        g = mk(7, [tuple(e) for e in rp[0]["line_graph"]])
        h = mk(7, [tuple(e) for e in rp[0]["not_line_graph"]])
        T.ck(iso(g, G7) and iso(h, H7), "REC the pair of result.json is the pair that my list gives")
        T.ck(is_line(g) and not is_line(h), "REC its first graph is a line graph, its second is not")


# ----------------------------------------------------------------------------- wrong variants


def wrong_variants(T: Tally, ctx: dict) -> list[str]:
    out = []

    def run(name: str, fn) -> None:
        t = Tally(name)
        fn(t)
        noticed = t.fails > 0
        T.ck(noticed, "WRONG VARIANT is noticed", name)
        out.append(f"{name}: {t.fails} of {t.checks} checks fail -> {'noticed' if noticed else 'NOT NOTICED'}")

    small = {"lists": {n: ctx["lists"][n] for n in range(1, 7)} | {7: []}, "isl": ctx["isl"]}
    run("Lemma 2 without 'c and d not adjacent'", lambda t: section_lemma2(t, dict(small), need_nonadjacent=False, nmax=6))
    run("Lemma 1 with K_d(u) ∪_t K_d(v) (degrees not lowered by 1)", lambda t: section_lemma1(t, {"lists": {n: ctx["lists"][n] for n in range(1, 6)} | {6: [], 7: []}}, shift=0))

    def not_leaf(t: Tally) -> None:
        cl = Classes()
        for n in range(3, 7):
            for R in ctx["lists"][n]:
                if connected(R):
                    for x, y in edges_of(R):
                        if R[x].bit_count() == 2 and R[y].bit_count() == 2 and (R[x] & R[y]).bit_count() == 1:
                            check_exchange(t, R, x, y, cl, leaf=False, tag="A*")

    run("Theorem A with u any vertex of U with a complete neighbourhood (type ({2,2},1), not at a leaf)", not_leaf)
    run("Lemma 3 with q joined to w instead of y", lambda t: section_lemma3(t, {}, variant="q joined to w instead of y", ks=range(2, 6)))
    run("Theorem C (a) with e, g joined to p_2 in H", lambda t: section_c_a(t, {}, variant="e, g at p_2 in H", ss=range(1, 4)))
    run("Theorem C (b), connected graphs, used for s = 2 (τ = P_4)", lambda t: section_c_b(t, {}, variant="connected for s=2"))
    run("Theorem C (c) with five of the six edges in the core", lambda t: section_c_c(t, {}, variant="five edges in the core"))

    def no_degree_bound(t: Tally) -> None:
        # Lemma 4 (ii) for k = 3 with graphs F of largest degree 4 = k + 1
        for n in range(3, 8):
            for F in ctx["lists"][n]:
                ed = edges_of(F)
                deg = [a.bit_count() for a in F]
                if connected(F) and len(ed) >= 2 and 1 in deg and max(deg) == 4 and len(set(types(F))) == len(ed):
                    for z in range(n):
                        if deg[z] == 1:
                            vn, e2, info = lemma4_ii(3, n, ed, z)
                            check_lemma4_graph(t, 3, vn, e2, info, b_size(3) + len(ed), "L4(ii)*", deep=False)

    run("Lemma 4 (ii) without the bound: k = 3 and F of largest degree 4", no_degree_bound)

    def record_edge_changed(t: Tally) -> None:
        vn, ed = ctx["record_roots"][7]
        for i in range(len(ed)):
            for a, b in combinations(range(vn), 2):
                if (a, b) not in ed:
                    e2 = ed[:i] + [(a, b)] + ed[i + 1 :]
                    if connected(mk(vn, e2)):
                        t.ck(line_nb_different(vn, e2), "root 7 with one edge moved")

    run("the root for n = 7 with one edge moved (some choice)", record_edge_changed)
    return out


# ----------------------------------------------------------------------------- main


def main() -> int:
    T = Tally("main")
    ctx: dict = {}
    stamps = []

    def lap(name: str) -> None:
        stamps.append((name, time.time() - START))
        print(f"  [{time.time() - START:7.1f} s] {name}: {T.checks} checks, {T.fails} failures so far", flush=True)

    read_record(T, ctx)
    section_lists(T, ctx)
    lap("S0 all graphs with at most 7 vertices, line graphs among them")
    ctx["by_edges"] = connected_by_edges(MMAX)
    lap("all connected graphs with at most %d edges" % MMAX)
    section_lemma1(T, ctx)
    lap("Lemma 1, types, the set f")
    section_lemma2(T, ctx)
    lap("Lemma 2")
    section_theorem_a(T, ctx)
    lap("Theorem A")
    section_record_pair(T, ctx)
    section_few_vertices(T, ctx)
    section_lemma3(T, ctx)
    lap("Theorem B: few vertices, Lemma 3")
    section_lemma4(T, ctx)
    lap("Lemma 4")
    section_induction(T, ctx)
    lap("the induction")
    section_c_a(T, ctx)
    lap("Theorem C (a)")
    section_c_b(T, ctx)
    lap("Theorem C (b)")
    section_c_c(T, ctx)
    lap("Theorem C (c)")
    section_c_d(T, ctx)
    lap("Theorem C (d)")
    section_theorem5(T, ctx)
    lap("Theorem 5 (C2) of the source on small graphs")
    variants = wrong_variants(T, ctx)
    lap("wrong variants")

    print()
    print("checks by statement (checks / failures):")
    for part, (c, f) in T.parts.items():
        print(f"  {c:7d} / {f:3d}  {part}")
    print()
    print("notes:")
    print(f"  atlas: {ctx['atlas']}")
    print(f"  line graphs with n = 1..7 vertices: {ctx['line_counts']}")
    print(f"  Lemma 1 was tested on {ctx['lemma1_roots']} roots (all graphs with 2..7 vertices and an edge)")
    print(f"  Lemma 2: {ctx['lemma2_graphs']} graphs with at most 7 vertices have two such triangles")
    print(f"  Theorem A: {ctx['exchange_roots']} (root, leaf) choices (all connected roots with at most 6 vertices, and with 7 vertices and at most 12 edges), and paths with 2..25 edges")
    print(f"  Remark of section 2: G is not a line graph in {ctx['remark'][0]} cases, is one in {ctx['remark'][1]} cases")
    print(f"  graphs / line graphs with pairwise nonisomorphic neighbourhoods, n = 1..7: {ctx['irregular']}")
    print(f"  Lemma 4 (ii): {ctx['lemma4_family']} graphs F ({ctx['lemma4_small']} = all connected graphs with 2..10 edges, a leaf and different types; and the 18 of result.json), {ctx['lemma4_ii_cases']} cases (k = 3..9, F, z)")
    print(f"  induction: F(n) built for every n up to {ctx['built_to']}")
    print(f"  information only: the construction with k = 3 for n = 27..30 (not used in the text): {ctx['k3_note']}")
    print(f"  information only: {ctx['b1_note']} (Lemma 3 is stated for k >= 2)")
    print(f"  Theorem C (d): edge numbers of the roots found: {ctx['d_hits']}")
    print(f"  Theorem 5 (C2): {ctx['thm5_graphs']} graphs without isolated vertices and without a neighbourhood in f")
    print("wrong variants:")
    for v in variants:
        print(f"  {v}")
    if T.msgs:
        print("failures:")
        for m in T.msgs:
            print(f"  {m}")
    print(f"TOTAL: {T.checks} checks, {T.fails} failures, {time.time() - START:.1f} s")
    return 1 if T.fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
