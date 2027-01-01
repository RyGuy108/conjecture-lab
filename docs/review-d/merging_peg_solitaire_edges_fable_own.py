"""Reviewer's own check of problems/merging_peg_solitaire_edges/PROOF.md (account D, model claude-fable-5-2).

Run from the repository root:  uv run python docs/review-d/merging_peg_solitaire_edges_fable_own.py

It imports nothing from problems/ and uses whole numbers only.  The solver is written from the rules of the game: a
position is the set of vertices with a peg; a move takes an empty vertex y and two of its neighbours x, z with pegs,
removes those two pegs and puts one on y.  A start y is good if one peg can be left.

What it does NOT do: it does not repeat Computations 1 to 5 of the proof for n >= 10 (the helper's programs and the
author's do that).  Parts 6 and 7 are random tests of the theorem and of Lemma 3: evidence, not a check.
"""
from itertools import combinations, permutations, product
from math import comb
import random
import sys

CHECKS = 0


def ok(cond, what):
    global CHECKS
    CHECKS += 1
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


# ------------------------------------------------------------------ the game

def good_start(n, adj, y):
    """adj[v] = bit mask of the neighbours of v.  Search over all positions reachable from 'all pegs but y'."""
    full = (1 << n) - 1
    start = full & ~(1 << y)
    seen = {start}
    stack = [start]
    pairs = [[(1 << a) | (1 << b) for a, b in combinations([u for u in range(n) if adj[v] >> u & 1], 2)] for v in range(n)]
    while stack:
        pos = stack.pop()
        if pos & (pos - 1) == 0:
            return True
        for v in range(n):
            if pos >> v & 1:
                continue
            for pr in pairs[v]:
                if pos & pr == pr:
                    new = (pos & ~pr) | (1 << v)
                    if new not in seen:
                        seen.add(new)
                        stack.append(new)
    return False


def solvable(n, adj):
    return any(good_start(n, adj, y) for y in range(n))


def adj_of(n, edges):
    adj = [0] * n
    for a, b in edges:
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return adj


def connected(n, adj, removed=0):
    alive = ((1 << n) - 1) & ~removed
    if alive == 0:
        return True
    start = alive & -alive
    seen, frontier = start, start
    while frontier:
        v = frontier.bit_length() - 1
        frontier &= ~(1 << v)
        new = adj[v] & alive & ~seen
        seen |= new
        frontier |= new
    return seen == alive


def classes(n, adj):
    """The two classes if the connected graph is bipartite, else None."""
    colour = {0: 0}
    stack = [0]
    while stack:
        v = stack.pop()
        for u in range(n):
            if adj[v] >> u & 1:
                if u not in colour:
                    colour[u] = 1 - colour[v]
                    stack.append(u)
                elif colour[u] == colour[v]:
                    return None
    return colour


def f(n):
    return comb(n - 6, 2) + 7


def x_graph(n):
    """X_n: a clique on 0..n-7, a path v0 = 0, w1, w2, w3, w4, and a, b joined to w4."""
    k = n - 6
    edges = list(combinations(range(k), 2))
    w1, w2, w3, w4, a, b = range(k, n)
    edges += [(0, w1), (w1, w2), (w2, w3), (w3, w4), (w4, a), (w4, b)]
    return edges


# ------------------------------------------------------------------ part 1: all graphs with 4, 5, 6 vertices

def part1():
    want = {4: (3, 1), 5: (4, 1), 6: (5, 2)}
    out = []
    for n in (4, 5, 6):
        pairs = list(combinations(range(n), 2))
        best, found = -1, set()
        for mask in range(1 << len(pairs)):
            edges = [pairs[i] for i in range(len(pairs)) if mask >> i & 1]
            if len(edges) < max(best, n - 1):
                continue
            adj = adj_of(n, edges)
            if not connected(n, adj) or solvable(n, adj):
                continue
            if len(edges) > best:
                best, found = len(edges), set()
            found.add(mask)
        # up to isomorphism: the least mask over all renamings
        index = {p: i for i, p in enumerate(pairs)}
        names = set()
        for mask in found:
            edges = [pairs[i] for i in range(len(pairs)) if mask >> i & 1]
            names.add(min(sum(1 << index[tuple(sorted((s[a], s[b])))] for a, b in edges) for s in permutations(range(n))))
        ok((best, len(names)) == want[n], f"Computation 1 at n = {n}: {best}, {len(names)}")
        out.append(f"n = {n}: {best} edges, {len(names)} graph(s)")
    print("1. all graphs on 4, 5, 6 named vertices, the connected ones that are not solvable with most edges: " + "; ".join(out) + ": ok")


# ------------------------------------------------------------------ part 2: the facts of section 1 on random graphs

def random_connected(n, m, rng):
    while True:
        order = list(range(n))
        rng.shuffle(order)
        edges = {tuple(sorted((order[i], order[rng.randrange(i)]))) for i in range(1, n)}
        rest = [p for p in combinations(range(n), 2) if p not in edges]
        rng.shuffle(rest)
        edges |= set(rest[: m - len(edges)])
        if len(edges) == m:
            return sorted(edges)


def part2():
    rng = random.Random(20270101)
    used_return = used_mod3 = used_sub = 0
    for trial in range(400):
        n = rng.randrange(6, 10)
        m = rng.randrange(n - 1, min(comb(n, 2), 2 * n) + 1)
        edges = random_connected(n, m, rng)
        adj = adj_of(n, edges)
        good = [good_start(n, adj, y) for y in range(n)]
        col = classes(n, adj)
        if col is not None:
            for y in range(n):
                mine = sum(1 for v in range(n) if col[v] == col[y])
                if (mine - 1 - (n - mine)) % 3 == 0:
                    ok(not good[y], "count modulo 3")
                    used_mod3 += 1
        # Return rule
        for y in range(n):
            for x, u in permutations([v for v in range(n) if adj[y] >> v & 1], 2):
                for p in range(n):
                    if adj[u] >> p & 1 and p not in (x, y, u):
                        rest = [v for v in range(n) if v not in (x, p)]
                        name = {v: i for i, v in enumerate(rest)}
                        sub = adj_of(n - 2, [(name[a], name[b]) for a, b in edges if a in name and b in name])
                        if good_start(n - 2, sub, name[y]):
                            ok(good[y], "Return rule")
                            used_return += 1
        # a connected spanning subgraph
        e2 = list(edges)
        rng.shuffle(e2)
        for cut in e2[:3]:
            sub = [e for e in edges if e != cut]
            a2 = adj_of(n, sub)
            if connected(n, a2):
                for y in range(n):
                    if good_start(n, a2, y):
                        ok(good[y], "subgraphs")
                        used_sub += 1
    print(f"2. section 1 on 400 random connected graphs with 6 to 9 vertices: count modulo 3 ({used_mod3} excluded starts, none good), "
          f"Return rule ({used_return} uses), subgraphs ({used_sub} uses): ok")


# ------------------------------------------------------------------ part 3: X_n, and X_n with one more edge

def part3():
    for n in range(7, 14):
        edges = x_graph(n)
        ok(len(edges) == f(n) - 1 and connected(n, adj_of(n, edges)), "X_n")
        ok(not solvable(n, adj_of(n, edges)), f"X_{n} is not solvable")
    more = 0
    for n in (10, 11, 12):
        edges = x_graph(n)
        for extra in combinations(range(n), 2):
            if extra not in edges:
                ok(solvable(n, adj_of(n, edges + [extra])), f"X_{n} with the edge {extra}")
                more += 1
    # the sentence of STATEMENT.md about n = 8 and 9: the answers are 9 and 11, and X_8, X_9 have 7 and 9 edges
    ok(f(8) - 1 == 7 and f(9) - 1 == 9, "edges of X_8 and X_9")
    print(f"3. X_n is not solvable for n = 7..13 (real game, every start); X_n with any one more edge is solvable for n = 10, 11, 12 ({more} graphs): ok")


# ------------------------------------------------------------------ part 4: the arithmetic of sections 1, 4, 5, 6

def g(mu):
    return (mu - 5) * (mu - 6) // 2


def part4():
    # cut vertices
    for n in range(14, 400):
        ok(max(comb(n - k, 2) + k for k in range(6, n - 1)) < f(n) and n <= f(n), "at most 5 cut vertices")
        ok(f(n) - f(n - 2) == 2 * n - 15 and n * (n - 1) - 2 * f(n) == 12 * n - 56, "f(n) - f(n-2) and the sum of miss")
    ok([g(mu) for mu in range(8)] == [15, 10, 6, 3, 1, 0, 0, 1], "g")
    for r in range(8, 40):
        for mu in range(8):
            ok(comb(r + mu - 5, 2) + 7 == comb(r, 2) + r * (mu - 5) + g(mu) + 7, "f(n) in r and mu")
    # Lemma 2, all cases with s <= 4, h <= 3
    lemma2 = 0
    for s in (2, 3, 4):
        prs = list(combinations(range(s), 2))
        for h in range(0, 4):
            for joined in product((0, 1), repeat=len(prs)):
                for d in product(range(0, 2 * h + 1), repeat=s):
                    if all(d[a] + d[b] <= 2 * h - j for (a, b), j in zip(prs, joined)):
                        ok(sum(d) - joined.count(0) <= s * (h - 1) + 1, "Lemma 2")
                        lemma2 += 1
    # (C1)
    c1, margin1 = 0, None
    for mu in range(8):
        for r in range(max(8, 15 - mu), 13):
            for tau in range(mu + 1):
                D = mu - tau
                if mu >= 1 and D < 1:
                    continue
                for u in range(min(3, tau, D, mu // 2) + 1):
                    for om in range(D + 1):
                        t = 14 - r - 2 * tau - om
                        for z in range(2, min(t, r - u - 1) + 1):
                            R = r - u - z
                            left = r * (6 - tau) - 7 - g(mu) + u
                            first = R * t if R < 2 else min(R * t, R * (5 - tau) + 1)
                            right = first + comb(z, 2) + z * u + comb(u, 2) + z * om + u * (D - 1)
                            ok(left > right, "(C1)")
                            c1 += 1
                            margin1 = left - right if margin1 is None else min(margin1, left - right)
    ok(c1 == 103 and margin1 == 4, f"(C1): {c1} cases, margin {margin1}")
    # (C2a): every r up to 60, not only the least
    c2a = 0
    for mu in range(1, 8):
        for tau in range(mu + 1):
            D = mu - tau
            if D < 1 or tau < D:
                continue
            for u in range(min(3, tau, D, mu // 2) + 1):
                for r in range(max(8, 15 - mu), 61):
                    q = D * (D - 1) + comb(D, 2) + (tau - D) * min(D, 2 * D - 2)
                    ok(u * (r - 2) + q > r * (6 - tau) - 7 - g(mu) + comb(mu, 2) - comb(r, 2) + comb(u, 2), "(C2a)")
                    c2a += 1
    # (C2b)
    c2b, margin2 = 0, None
    for mu in range(1, 8):
        for tau in range(mu + 1):
            D = mu - tau
            if D < 1:
                continue
            for cc in range(min(D - 1, tau) + 1):
                for r in range(max(8, 15 - mu), 11 - tau - cc + 1):
                    left = r * (6 - tau) - 7 - g(mu) + comb(mu, 2) - comb(r, 2)
                    right = (D - cc) * (11 - r - tau) + cc * (r - 1) + comb(cc, 2) + cc * tau - cc + comb(tau, 2)
                    ok(left > right, "(C2b)")
                    c2b += 1
                    margin2 = left - right if margin2 is None else min(margin2, left - right)
    ok(c2b == 24 and margin2 == 4, f"(C2b): {c2b} cases, margin {margin2}")
    # the table of (E): the least of the bounds (3), (4) is below 15 - mu for mu <= 6
    for mu in range(7):
        need = 15 - mu
        ok(min(8 + g(mu) + j * (mu - 5) + comb(j, 2) for j in range(4)) < need, "(4)")
        for u in range(1, mu // 2 + 1):
            if u <= 3:
                ok(8 + g(mu) - u + u * (mu - 6) + comb(u, 2) < need, "(3)")
    # Lemma 4: the class sizes
    def sizes(slack, least):
        res = []
        for m in range(least, 21):
            for a in range(1, m):
                b = m - a
                if b >= m - slack and (a - 1 - b) % 3 == 0 and a * b >= f(m):
                    res.append((a, b))
        return res
    ok(all(f(m) > m * m // 4 for m in range(21, 400)) and f(20) <= 100, "m <= 20")
    ok(sizes(8, 14) == [(6, 8), (5, 10), (8, 7), (7, 9), (6, 11), (8, 10)], "class sizes for deg >= m - 8")
    ok(sizes(9, 17) == [(6, 11), (9, 8), (8, 10), (9, 11)], "class sizes for deg >= m - 9")
    # section 6
    for mu0, least_n, least_r in ((8, 14, 5), (9, 19, 9), (10, 28, 17), (11, 56, 44)):
        ok(min(n for n in range(2, 500) if mu0 * n <= 12 * n - 56) == least_n, "n from mu0")
        for r0 in range(1, 200):
            n = r0 + mu0 + 1
            ok(12 * n - 56 - mu0 * n == {8: 4 * r0 - 20, 9: 3 * r0 - 26, 10: 2 * r0 - 34, 11: r0 - 44}[mu0], "E")
        bounds = [2 * mu0 - 4 * i for i in range(mu0 - 7)]
        ok(all(sum(bounds[:j]) >= 13 * j for j in range(1, len(bounds) + 1)), "the sum of the first j bounds")
    def least_excess(D, r0, tprime_at_least=0, tprime_at_most=8):
        tau, best = 8 - D, None
        def rec(parts, left):
            nonlocal best
            if len(parts) == D:
                if tprime_at_least <= left <= tprime_at_most:
                    val = sum(k * (r0 - k) for k in parts) + left * (r0 - left - D + 1)
                    best = val if best is None else min(best, val)
                return
            for k in range(1, left + 1):
                rec(parts + [k], left - k)
        rec([], tau)
        return best
    for r0 in range(7, 40):
        ok(least_excess(2, r0) == 6 * r0 - 26 and least_excess(3, r0) == 5 * r0 - 11 and least_excess(4, r0) == 4 * r0 - 4, "D = 2, 3, 4")
        ok(least_excess(1, r0, 1) == 7 * r0 - 37 and least_excess(1, r0, 1) > 4 * r0 - 20, "D = 1, t' >= 1")
        ok(min(least_excess(D, r0) for D in (2, 3, 4)) > 4 * r0 - 20, "larger than E")
        ok((7 * (r0 - 7) <= 4 * r0 - 20) == (r0 <= 9), "case (a): r0 <= 9")
    # case (b) is empty: n = 19, all degrees 9 but one 8
    ok(f(19) == 85 and (18 * 9 + 8) // 2 == 85, "case (b): 85 edges")
    for dprime in (2, 3):                 # the seventh vertex of T is joined to 2 or 3 of x, p, c
        rest = 85 - 9 - 21 - 18 - dprime  # edges inside N(y) - x, between it and x, p, c, and inside x, p, c
        for gg in range(4):
            most_to_xpc = (9 - 1 - 6) + 3 + 3 - dprime - 2 * gg      # a + b + d, from the degrees of x, p, c
            ok(rest - gg - most_to_xpc > 28, "case (b) is empty")     # more edges inside N(y) - x than 8 vertices can hold
    print(f"4. arithmetic: cut vertices for n < 400; Lemma 2 in {lemma2} cases; (C1) 103 cases, least margin 4; (C2a) {c2a} cases "
          f"(every r <= 60); (C2b) 24 cases, least margin 4; the table of (E); the class sizes of Lemma 4; section 6; case (b) holds no graph: ok")


# ------------------------------------------------------------------ parts 5, 6, 7: random tests

def legal_pair_exists(n, adj, y):
    N = [v for v in range(n) if adj[y] >> v & 1]
    Nmask = adj[y]
    miss = [n - 1 - bin(adj[v]).count("1") for v in range(n)]
    for x in N:
        for p in range(n):
            if p in (x, y):
                continue
            joined = adj[x] >> p & 1
            l1 = bool(adj[p] & Nmask & ~(1 << x)) or (Nmask >> p & 1 and bool(adj[x] & Nmask & ~(1 << p)))
            if l1 and miss[x] + miss[p] + joined >= 13 and connected(n, adj, (1 << x) | (1 << p)):
                return True
    return False


def part5():
    rng = random.Random(7)
    tested = 0
    for n in (16, 17, 18, 19):
        for trial in range(1500):
            # graphs near the extremal shape: a dense part and a sparse part, exactly f(n) edges
            k = rng.randrange(n - 9, n - 4)
            dense = list(combinations(range(k), 2))
            rng.shuffle(dense)
            edges = set(dense[: rng.randrange(max(0, len(dense) - 12), len(dense) + 1)])
            for v in range(k, n):
                edges.add((rng.randrange(v), v))
            rest = [p for p in combinations(range(n), 2) if p not in edges]
            rng.shuffle(rest)
            while len(edges) < f(n) and rest:
                edges.add(rest.pop())
            edges = sorted(edges)[:]
            if len(edges) > f(n):
                continue
            adj = adj_of(n, edges)
            if len(edges) != f(n) or not connected(n, adj):
                continue
            for y in range(n):
                if n - 1 - bin(adj[y]).count("1") <= 7:
                    ok(legal_pair_exists(n, adj, y), f"Lemma 3 at n = {n}")
                    tested += 1
    print(f"5. Lemma 3 on random connected graphs with 16 to 19 vertices and f(n) edges, near the extremal shape: "
          f"a legal pair for each of {tested} vertices y with miss(y) <= 7 (evidence): ok")


def part6():
    rng = random.Random(11)
    tested = 0
    for n in (10, 11, 12, 13):
        for trial in range(60):
            k = n - 6
            edges = set(combinations(range(k), 2))
            drop = rng.sample(sorted(edges), rng.randrange(0, 4))
            edges -= set(drop)
            for v in range(k, n):
                edges.add((rng.randrange(v), v))
            rest = [p for p in combinations(range(n), 2) if p not in edges]
            rng.shuffle(rest)
            while len(edges) < f(n):
                edges.add(rest.pop())
            if len(edges) != f(n):
                continue
            adj = adj_of(n, sorted(edges))
            if connected(n, adj):
                ok(solvable(n, adj), f"a graph with {n} vertices and f(n) edges")
                tested += 1
    print(f"6. the theorem on {tested} random connected graphs with 10 to 13 vertices and exactly f(n) edges, near X_n: all solvable (evidence): ok")


if __name__ == "__main__":
    part1()
    part3()
    part4()
    part2()
    part5()
    part6()
    print(f"OK: {CHECKS} checks")
