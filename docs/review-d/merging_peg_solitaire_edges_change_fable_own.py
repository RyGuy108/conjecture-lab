"""Reviewer's program for the CHANGED sentences of problems/merging_peg_solitaire_edges (review of a change).

Imports nothing from problems/. Whole numbers only. networkx is used only to list trees and to tell
isomorphic graphs apart. Prints a count of checks; exit code 1 on any failure.

 part 1  (C2), the choice of v.  Graphs are built in which every vertex of N* is poor and some w in N* has a
         neighbour w' in N.  From the definitions of section 4 (N, W, D2, T, thin components, U, N*, poor, (L1),
         (L2), miss, S, omega) it is tested that w' is in N*, that w and w' are each other's only neighbours in N,
         and that for EVERY v in N* other than w and w' the pair (w, v) satisfies (L1) and (L2), w and v are
         not joined, and S(w, v) = 2(r - 2 + tau) + omega(w) + omega(v) + [v has no neighbour in N].
         Wrong variant (must fail): v = w', which the old wording "another vertex of N*" allowed.
 part 2  (C2), the numbers: r = 8, tau = 0, omega = 0 is the only solution; the graph that is left has more than
         f(16) edges whatever W looks like.
 part 3  Section 6: sum of miss(v) = 12 n - 56; mu0 <= 12 - 56/n gives n >= 14, 19, 28, 56; with n >= 16:
         r0 >= 7, 9, 17, 44.
 part 4  Case (b) of section 6 holds no graph: all ways to place the one vertex of degree 8, the edges of the
         seventh vertex of T, and the edges inside {x, p, c}.
 part 5  STATEMENT.md: X_n has C(n-6,2) + 6 edges and is not solvable (real game, n = 7, ..., 12); the largest
         number of edges of a connected graph that is not solvable, found again for n = 7, 8, 9, 10 by adding
         single edges to trees (Lemma 1 (a)), is 6, 8, 10, 12, so X_n has that number for n = 7 and 10 and fewer
         for n = 8 and 9.
 part 6  Section 1: the count modulo 3 on bipartite graphs that are not complete bipartite: an excluded start is
         never a good start (real game).
"""

import random
import sys
from itertools import combinations
from math import comb

import networkx as nx

CHECKS = 0
FAIL = []


def ok(cond: bool, what: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAIL.append(what)
        if len(FAIL) <= 20:
            print("FAIL:", what)


# ---------------------------------------------------------------- the game, from its definition
def good_starts(n: int, adj: list) -> list:
    """adj[v] = bitmask of neighbours. Returns the list of good starts (real game, all positions)."""
    full = (1 << n) - 1
    memo = {}
    nb = [[u for u in range(n) if adj[v] >> u & 1] for v in range(n)]

    def win(mask: int) -> bool:
        if mask & (mask - 1) == 0:
            return mask != 0
        r = memo.get(mask)
        if r is not None:
            return r
        res = False
        for y in range(n):
            if mask >> y & 1:
                continue
            pegs = [u for u in nb[y] if mask >> u & 1]
            for i in range(len(pegs)):
                for j in range(i + 1, len(pegs)):
                    if win(mask ^ (1 << pegs[i]) ^ (1 << pegs[j]) ^ (1 << y)):
                        res = True
                        break
                if res:
                    break
            if res:
                break
        memo[mask] = res
        return res

    return [y for y in range(n) if win(full ^ (1 << y))]


def adj_from_edges(n: int, edges) -> list:
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def connected(n: int, adj: list, removed: int = 0) -> bool:
    alive = ((1 << n) - 1) & ~removed
    if alive == 0:
        return True
    start = (alive & -alive).bit_length() - 1
    seen = 1 << start
    stack = [start]
    while stack:
        v = stack.pop()
        new = adj[v] & alive & ~seen
        seen |= new
        while new:
            u = (new & -new).bit_length() - 1
            new &= new - 1
            stack.append(u)
    return seen == alive


# ---------------------------------------------------------------- part 1
def part1(trials: int, seed: int) -> dict:
    rng = random.Random(seed)
    st = {"graphs": 0, "w": 0, "v": 0, "wrong_v_fails": 0, "skipped": 0}
    for _ in range(trials):
        r = rng.randint(5, 9)
        mu = rng.randint(0, 6)
        n = 1 + r + mu
        y = 0
        nn = list(range(1, r + 1))
        ww = list(range(r + 1, n))
        edges = {(y, x) for x in nn}
        # inside N: a partial matching, and now and then another edge
        perm = nn[:]
        rng.shuffle(perm)
        for i in range(0, rng.randint(1, r // 2) * 2, 2):
            edges.add((min(perm[i], perm[i + 1]), max(perm[i], perm[i + 1])))
        if rng.random() < 0.15:
            a, b = rng.sample(nn, 2)
            edges.add((min(a, b), max(a, b)))
        for a, b in combinations(ww, 2):
            if rng.random() < 0.4:
                edges.add((a, b))
        for p in ww:
            if rng.random() < 0.7:
                for x in rng.sample(nn, rng.randint(1, r)):
                    edges.add((x, p))
        adj = adj_from_edges(n, edges)
        if not connected(n, adj):
            st["skipped"] += 1
            continue
        nmask = sum(1 << x for x in nn)
        wmask = sum(1 << p for p in ww)
        deg = [bin(adj[v]).count("1") for v in range(n)]
        miss = [n - 1 - deg[v] for v in range(n)]
        d2 = [p for p in ww if adj[p] & nmask]
        tt = [p for p in ww if not adj[p] & nmask]
        tau = len(tt)
        # components of the graph on W, thin ones, the set U
        comps = []
        left = wmask
        while left:
            v = (left & -left).bit_length() - 1
            comp = 1 << v
            stack = [v]
            while stack:
                u = stack.pop()
                new = adj[u] & wmask & ~comp
                comp |= new
                while new:
                    z = (new & -new).bit_length() - 1
                    new &= new - 1
                    stack.append(z)
            comps.append(comp)
            left &= ~comp
        uu = set()
        for comp in comps:
            nbrs = 0
            for v in range(n):
                if comp >> v & 1:
                    nbrs |= adj[v] & nmask
            if bin(nbrs).count("1") <= 2:
                cand = [x for x in nn if nbrs >> x & 1]
                uu.add(rng.choice(cand))
        nstar = [x for x in nn if x not in uu]
        if len(nstar) < 5:
            st["skipped"] += 1
            continue

        def l1(x: int, p: int) -> bool:
            if adj[p] & nmask & ~(1 << x):
                return True
            return bool(nmask >> p & 1) and bool(adj[x] & nmask & ~(1 << p))

        def l2(x: int, p: int) -> bool:
            return connected(n, adj, (1 << x) | (1 << p))

        poor = set()
        for x, x2 in combinations(nstar, 2):
            if not l1(x, x2):
                poor.add(x)
                poor.add(x2)
        if set(nstar) != poor:  # R is not empty: not the case (C2)
            st["skipped"] += 1
            continue
        omega = {v: sum(1 for p in d2 if not adj[v] >> p & 1) for v in nstar}
        found = False
        for w in nstar:
            inn = [x for x in nn if adj[w] >> x & 1]
            if not inn:
                continue
            found = True
            st["w"] += 1
            ok(len(inn) == 1, "a poor vertex has at most one neighbour in N")
            w2 = inn[0]
            ok(w2 in nstar, "w' is in N*")
            ok([x for x in nn if adj[w2] >> x & 1] == [w], "w is the only neighbour of w' in N")
            # the old wording allowed v = w'
            if not l1(w, w2) or (adj[w] >> w2 & 1):
                st["wrong_v_fails"] += 1
            ok(not l1(w, w2), "the pair (w, w') fails (L1)")
            others = [v for v in nstar if v != w and v != w2]
            ok(len(others) >= len(nstar) - 2 >= 3, "at least 3 vertices v are left")
            for v in others:
                st["v"] += 1
                ok(l1(w, v), "(w, v) satisfies (L1)")
                ok(l2(w, v), "(w, v) satisfies (L2)")
                ok(not adj[w] >> v & 1, "w and v are not joined")
                lone = 0 if adj[v] & nmask else 1
                ok(miss[v] == r - 2 + tau + omega[v] + lone, "miss(v) for a poor vertex")
                ok(miss[w] == r - 2 + tau + omega[w], "miss(w)")
                s_wv = miss[w] + miss[v] + (adj[w] >> v & 1)
                ok(s_wv == 2 * (r - 2 + tau) + omega[w] + omega[v] + lone, "S(w, v)")
        if found:
            st["graphs"] += 1
    return st


# ---------------------------------------------------------------- part 2
def part2() -> None:
    sols = []
    for r in range(8, 40):
        for tau in range(0, 8):
            for ow in range(0, 8):
                for ov in range(0, 8):
                    for lone in (0, 1):
                        if 12 >= 2 * (r - 2 + tau) + ow + ov + lone:
                            sols.append((r, tau, ow, ov, lone))
    ok(sols == [(8, 0, 0, 0, 0)], f"(C2): only r = 8, tau = 0, omega = 0 is left (found {sols})")
    # what is left: n = 16, y, N with 8 vertices and a perfect matching inside, W = D2 with 7 vertices, every
    # vertex of N joined to every vertex of D2, any graph on W.  Count the edges from this description.
    n = 16
    f16 = comb(n - 6, 2) + 7
    ok(f16 == 52, "f(16) = 52")
    for ew in range(0, comb(7, 2) + 1):
        e = 8 + 4 + 8 * 7 + ew
        ok(e != f16 and e > f16, f"the graph left in (C2) has {e} edges, not f(16)")
    # the same through alpha, beta and formula (1)
    alpha = comb(8, 2) - 4
    ok(alpha == 24, "alpha = 24")
    g7 = (7 - 5) * (7 - 6) // 2
    ok(8 * 6 - 7 - g7 == 40 and alpha + 0 < 40, "(1) would need alpha + beta >= 40")


# ---------------------------------------------------------------- part 3
def part3() -> int:
    def f(n):
        return comb(n - 6, 2) + 7

    for n in range(14, 3000):
        ok(n * (n - 1) - 2 * f(n) == 12 * n - 56, f"sum of miss at n = {n}")
    least = {}
    for mu0 in (8, 9, 10, 11):
        least[mu0] = next(n for n in range(1, 10000) if mu0 * n <= 12 * n - 56)
    ok([least[m] for m in (8, 9, 10, 11)] == [14, 19, 28, 56], f"n >= 14, 19, 28, 56 (found {least})")
    with16 = [max(16, least[m]) for m in (8, 9, 10, 11)]
    ok(with16 == [16, 19, 28, 56], "with n >= 16: 16, 19, 28, 56")
    ok([with16[i] - 1 - m for i, m in enumerate((8, 9, 10, 11))] == [7, 9, 17, 44], "r0 >= 7, 9, 17, 44")
    ok(all(12 * n <= 12 * n - 56 + 56 and 12 * n > 12 * n - 56 for n in range(16, 100)), "mu0 < 12")
    # wrong variant: "the inequality gives n >= 16 for mu0 = 8" is false, n = 14 and 15 satisfy it
    return sum(1 for n in (14, 15) if 8 * n <= 12 * n - 56)


# ---------------------------------------------------------------- part 4
def part4() -> dict:
    """n = 19, 85 edges, degree 9 everywhere except one vertex of degree 8; y has degree 9; N(y) = N' + x with
    |N'| = 8; outside: p, c and T with 7 vertices; T has no neighbour in N'; six vertices of T have degree 9 and
    are joined to x, p, c and all of T; y is joined to neither p nor c."""
    st = {"placings": 0, "feasible": 0, "least_gap": None}
    ok(comb(19 - 6, 2) + 7 == 85 and 19 * 9 - 1 == 2 * 85, "85 edges, degree sum 170")
    low_choices = ["t7", "x", "p", "c", "N'"]
    for low in low_choices:
        for t7_to in range(8):  # which of x, p, c the seventh vertex of T is joined to
            t7x, t7p, t7c = t7_to & 1, t7_to >> 1 & 1, t7_to >> 2 & 1
            deg_t7 = 6 + t7x + t7p + t7c
            if deg_t7 != (8 if low == "t7" else 9):
                continue
            for inner in range(8):  # edges x-p, x-c, p-c
                xp, xc, pc = inner & 1, inner >> 1 & 1, inner >> 2 & 1
                st["placings"] += 1
                want = {v: 9 for v in "xpc"}
                if low in want:
                    want[low] = 8
                nx_ = want["x"] - (1 + 6 + t7x + xp + xc)  # edges from x to N'
                np_ = want["p"] - (6 + t7p + xp + pc)
                nc_ = want["c"] - (6 + t7c + xc + pc)
                if min(nx_, np_, nc_) < 0 or max(nx_, np_, nc_) > 8:
                    continue
                fixed = 9 + 21 + 18 + (t7x + t7p + t7c) + (xp + xc + pc) + nx_ + np_ + nc_
                e_inside = 85 - fixed  # edges inside N'
                # the same number from the degrees of N'
                degsum = 8 * 9 - (1 if low == "N'" else 0)
                twice = degsum - 8 - (nx_ + np_ + nc_)
                ok(twice == 2 * e_inside, "two counts of the edges inside N' agree")
                gap = e_inside - comb(8, 2)
                st["least_gap"] = gap if st["least_gap"] is None else min(st["least_gap"], gap)
                if 0 <= e_inside <= comb(8, 2):
                    st["feasible"] += 1
    return st


# ---------------------------------------------------------------- part 5
def x_graph(n: int) -> list:
    """clique on n - 6 vertices 0..n-7 (v0 = 0), path v0 w1 w2 w3 w4, two leaves at w4"""
    k = n - 6
    edges = [(i, j) for i in range(k) for j in range(i + 1, k)]
    w1, w2, w3, w4, la, lb = k, k + 1, k + 2, k + 3, k + 4, k + 5
    edges += [(0, w1), (w1, w2), (w2, w3), (w3, w4), (w4, la), (w4, lb)]
    return edges


def most_edges_unsolvable(n: int):
    """largest number of edges of a connected graph with n vertices that is not solvable, by Lemma 1 (a)"""
    level = []
    for tree in nx.nonisomorphic_trees(n):
        edges = [tuple(sorted(e)) for e in tree.edges()]
        if not good_starts(n, adj_from_edges(n, edges)):
            level.append(frozenset(edges))
    e = n - 1
    counts = {e: len(level)}
    last = list(level)
    while level:
        buckets = {}
        nxt = []
        for es in level:
            adj = adj_from_edges(n, es)
            for u, v in combinations(range(n), 2):
                if adj[u] >> v & 1:
                    continue
                es2 = es | {(u, v)}
                adj2 = adj_from_edges(n, es2)
                g2 = nx.Graph(list(es2))
                key = (tuple(sorted(bin(a).count("1") for a in adj2)),
                       nx.weisfeiler_lehman_graph_hash(g2, iterations=3))
                seen = buckets.setdefault(key, [])
                if any(nx.is_isomorphic(g2, h) for h, _ in seen):
                    continue
                unsolv = not good_starts(n, adj2)
                seen.append((g2, unsolv))
                if unsolv:
                    nxt.append(frozenset(es2))
        if not nxt:
            break
        level = nxt
        last = list(nxt)
        e += 1
        counts[e] = len(level)
    return e, counts, last


def part5(nmax_growth: int) -> dict:
    st = {}
    answers = {7: 7, 8: 9, 9: 11}
    for n in range(7, 13):
        edges = x_graph(n)
        ok(len(edges) == comb(n - 6, 2) + 6 and len(set(edges)) == len(edges), f"X_{n} has C(n-6,2)+6 edges")
        adj = adj_from_edges(n, edges)
        ok(connected(n, adj), f"X_{n} is connected")
        ok(good_starts(n, adj) == [], f"X_{n} is not solvable")
        k = answers.get(n, comb(n - 6, 2) + 7)
        one_less = len(edges) == k - 1
        ok(one_less == (n == 7 or n >= 10), f"X_{n} has one edge less than the answer exactly for n = 7, n >= 10")
        if n in (8, 9):
            ok(len(edges) == k - 2, f"X_{n} has two edges less than the answer")
    # wrong variant: X_n with one more edge (n = 10): some such graph must be solvable
    n = 10
    base = set(x_graph(n))
    solv = 0
    for u, v in combinations(range(n), 2):
        if (u, v) not in base:
            if good_starts(n, adj_from_edges(n, base | {(u, v)})):
                solv += 1
    st["x10_plus_edge_solvable"] = solv
    ok(solv == comb(10, 2) - len(base), "X_10 with any one more edge is solvable")
    # the answers for n = 7, ..., nmax_growth found again
    expect_most = {7: 6, 8: 8, 9: 10, 10: 12}
    expect_count = {7: 3, 8: 1, 9: 2, 10: 3}
    for n in range(7, nmax_growth + 1):
        most, counts, last = most_edges_unsolvable(n)
        st[n] = (most, counts)
        ok(most == expect_most[n], f"n = {n}: most edges of a graph that is not solvable is {most}")
        ok(counts[most] == expect_count[n], f"n = {n}: {counts[most]} such graphs")
        xg = nx.Graph(x_graph(n))
        is_in = any(nx.is_isomorphic(xg, nx.Graph(list(es))) for es in last)
        ok(is_in == (n in (7, 10)), f"n = {n}: X_n is among the largest graphs exactly for n = 7, 10")
    return st


# ---------------------------------------------------------------- part 6
def part6(trials: int, seed: int) -> dict:
    rng = random.Random(seed)
    st = {"graphs": 0, "excluded": 0, "not_complete": 0}
    while st["graphs"] < trials:
        na, nb_ = rng.randint(1, 5), rng.randint(1, 5)
        n = na + nb_
        if n < 4:
            continue
        cls_a = list(range(na))
        cls_b = list(range(na, n))
        edges = [(u, v) for u in cls_a for v in cls_b if rng.random() < 0.6]
        adj = adj_from_edges(n, edges)
        if not connected(n, adj):
            continue
        st["graphs"] += 1
        if len(edges) < na * nb_:
            st["not_complete"] += 1
        good = set(good_starts(n, adj))
        for yv in range(n):
            mine, other = (na, nb_) if yv < na else (nb_, na)
            if (mine - 1 - other) % 3 == 0:
                st["excluded"] += 1
                ok(yv not in good, "an excluded start is not a good start")
    return st


def main() -> int:
    fast = "--fast" in sys.argv
    s1 = part1(4000 if fast else 20000, 20270101)
    ok(s1["w"] > 0 and s1["v"] > 0, "part 1 reached the case")
    ok(s1["wrong_v_fails"] == s1["w"], "v = w' must fail every time")
    print(f"part 1: {s1['graphs']} graphs of the case (C2) with a joined pair, {s1['w']} vertices w, "
          f"{s1['v']} pairs (w, v); with v = w' the claim fails {s1['wrong_v_fails']} of {s1['w']} times")
    part2()
    print("part 2: (C2) numbers: r = 8, tau = 0, omega = 0; 68 + e(W) edges against f(16) = 52")
    w3 = part3()
    ok(w3 == 2, "n = 14 and 15 satisfy the inequality for mu0 = 8")
    print("part 3: 12n - 56; n >= 14, 19, 28, 56; with n >= 16: r0 >= 7, 9, 17, 44")
    s4 = part4()
    ok(s4["placings"] > 0 and s4["feasible"] == 0, "case (b) holds no graph")
    print(f"part 4: case (b): {s4['placings']} placings, {s4['feasible']} possible; the edges needed inside N' "
          f"exceed 28 by at least {s4['least_gap']}")
    s5 = part5(9 if fast else 10)
    for n in sorted(k for k in s5 if isinstance(k, int)):
        print(f"part 5: n = {n}: most edges {s5[n][0]}, graphs per number of edges {s5[n][1]}")
    print(f"part 5: X_n not solvable for n = 7..12; X_10 plus one edge solvable in {s5['x10_plus_edge_solvable']} "
          f"of {comb(10, 2) - 12} ways")
    s6 = part6(150 if fast else 400, 7)
    ok(s6["excluded"] > 0 and s6["not_complete"] > 0, "part 6 reached excluded starts on other bipartite graphs")
    print(f"part 6: {s6['graphs']} connected bipartite graphs ({s6['not_complete']} not complete bipartite), "
          f"{s6['excluded']} excluded starts, none good")
    print(f"checks: {CHECKS}, failures: {len(FAIL)}")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
