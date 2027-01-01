"""Reviewer's own checks of the changed places of seven PROOF.md files (branch fm/a-proof-wording-2).

Account D, model claude-fable-5-2. Run from the repo root:
    uv run python docs/review-d/proof_wording_2_fable_checks.py

Nothing is imported from problems/. Parts 1, 2 and 4 use integers only. Parts 3 and 5 use floating point and are
evidence, not proof; the output says so. Part 6 uses floating point as well.

1. odd_domination_cycle_powers, section 6 and the changed sentences of sections 0 and 3.
2. line_graph_neighbourhoods, the new example in the remark of section 2.
3. simplex_edge_lengthening, Proposition 4: d_ij + t <= pi (floating point).
4. self_generating_numeration_based, Corollary 1: the words of S_F are those of the division algorithm.
5. stratified_sampling_precedence, section 5: the limit of |f(v / sqrt(n))| (floating point); section 6: the four rates.
6. election_solution_points, section 5: a search in four fixed directions stops at a point that is not a local
   minimum of the epsilon radius (floating point; the point was found by the helper's program).
"""

from __future__ import annotations

import cmath
import itertools
import math
import random
from fractions import Fraction

checks = 0


def need(cond: bool, what: str) -> None:
    global checks
    checks += 1
    if not cond:
        print("FAIL:", what)
        raise SystemExit(1)


# ------------------------------------------------------------------------------------------ 1. odd domination


def odd_dominating(adj: list[set[int]], D: set[int]) -> bool:
    return all(len((adj[v] | {v}) & D) % 2 == 1 for v in range(len(adj)))


def G(n: int, k: int) -> list[set[int]]:
    """Complement of the k-th power of the n-cycle: u ~ v iff u - v mod n is one of k + 1, ..., n - k - 1."""
    return [{(v + j) % n for j in range(k + 1, n - k)} for v in range(n)]


def least_g(adj: list[set[int]]) -> int:
    n = len(adj)
    for size in range(n + 1):
        for D in itertools.combinations(range(n), size):
            if odd_dominating(adj, set(D)):
                return size
    raise AssertionError("Sutner: there is always one")


def polymod(a: int, f: int) -> int:
    """Remainder of the F_2-polynomial a (bits = coefficients) on division by f."""
    df = f.bit_length() - 1
    while a.bit_length() - 1 >= df:
        a ^= f << (a.bit_length() - 1 - df)
    return a


def rank_f2(rows: list[int]) -> int:
    rank = 0
    rows = rows[:]
    while rows:
        r = rows.pop()
        if r:
            rank += 1
            low = r & -r
            rows = [x ^ r if x & low else x for x in rows]
    return rank


def part1() -> None:
    for k in range(1, 15):
        n = 2 * k * (k + 1)
        order = 2 * k + 1
        # q(0) = 1, q(1..2k) = 0, and q(j + 2k + 1) = q(j) + q(j + k) + q(j + k + 1) mod 2
        q = [1] + [0] * (2 * k)
        while len(q) < 3 * n + order:
            j = len(q) - order
            q.append(q[j] ^ q[j + k] ^ q[j + k + 1])
        # least period, by brute force on a stretch that determines the sequence (2k + 1 places)
        period = next(p for p in range(1, n + 1) if q[p : p + order] == q[:order])
        need(period == n, f"k = {k}: the least period of q is {period}, not 2k(k+1) = {n}")
        f = 1 | 1 << k | 1 << (k + 1) | 1 << (2 * k + 1)
        least = next(N for N in range(1, n + 1) if polymod(1 | 1 << N, f) == 0)
        need(least == n, f"k = {k}: the least N with f | 1 + x^N is {least}")
        # q, Eq, ..., E^(2k) q are independent: compare their first 2k + 1 places
        rows = [sum(q[i + j] << j for j in range(order)) for i in range(order)]
        need(rank_f2(rows) == order, f"k = {k}: q, Eq, ..., E^(2k) q are independent")
        # the remark: D = {j mod n : q(j) = 1} is an odd dominating set of G(n, k), from the definition
        D = {j for j in range(n) if q[j]}
        need(odd_dominating(G(n, k), D), f"k = {k}: D is odd dominating in G({n}, {k})")
        need(len(D) == n // 2, f"k = {k}: |D| = n/2")
    print("1. k = 1..14: q has least period 2k(k+1), which is the least N with f | 1 + x^N; q, Eq, ..., E^(2k)q are")
    print("   independent; D = {j : q(j) = 1} is an odd dominating set of G(2k(k+1), k) with n/2 elements.")
    # every odd dominating set of G(n, k) satisfies the recurrence, so its period divides 2k(k+1) (n <= 14, all sets)
    for n in range(4, 15):
        for k in range(1, (n - 2) // 2 + 1):
            adj = G(n, k)
            for bits in range(1 << n):
                D = {v for v in range(n) if bits >> v & 1}
                if odd_dominating(adj, D):
                    need(all((j % n in D) ^ ((j + k) % n in D) ^ ((j + k + 1) % n in D) ^ ((j + 2 * k + 1) % n in D) == 0
                             for j in range(n)), f"n = {n}, k = {k}: an odd dominating set solves the recurrence")
    print("   n <= 14, 2k + 2 <= n: every odd dominating set of G(n, k) solves the recurrence of Theorem D.")
    need(odd_dominating(G(12, 3), {0, 4, 8}), "{0, 4, 8} is odd dominating for n = 12, k = 3")
    k2 = [{1}, {0}]
    two_edges = [{1}, {0}, {3}, {2}]
    c4 = [{2, 3}, {2, 3}, {0, 1}, {0, 1}]  # the complement of two disjoint edges
    need(least_g(k2) + least_g([set(), set()]) == 3 and 3 > 2 * 2 - 3, "K_2 and its complement: 1 + 2 = 3 > 2n - 3")
    need(least_g(two_edges) == 2 and least_g(c4) == 4 and 6 > 2 * 4 - 3, "two edges and C_4: 2 + 4 = 6 > 2n - 3")
    for k, ns in ((3, (10, 12)), (4, (12, 14))):
        need({n for n in range(2 * k + 3, 200) if k in (n // 2 - 2, n // 2 - 3) and n % 2 == 0} == set(ns), "k = n/2 - 2 or n/2 - 3")
    print("   {0, 4, 8} is odd dominating for n = 12, k = 3; g(K_2) + g(co-K_2) = 3 and g(2K_2) + g(C_4) = 6, above 2n - 3.")


# ------------------------------------------------------------------------------------------ 2. line graphs


def line_graph(edges: list[tuple[str, str]]) -> dict[str, set[str]]:
    name = lambda e: "".join(e)
    return {name(e): {name(f) for f in edges if f != e and set(e) & set(f)} for e in edges}


def is_line_graph(adj: dict[str, set[str]]) -> bool:
    """Krausz: the edges can be split into complete subgraphs so that every vertex lies in at most two of them."""
    verts = sorted(adj)
    all_edges = {frozenset((a, b)) for a in verts for b in adj[a]}

    def cliques_with(e: frozenset, free: set[frozenset]) -> list[frozenset]:
        a, b = tuple(e)
        common = [c for c in verts if c in adj[a] and c in adj[b]]
        out = []
        for r in range(len(common) + 1):
            for extra in itertools.combinations(common, r):
                members = (a, b) + extra
                pairs = {frozenset(p) for p in itertools.combinations(members, 2)}
                if all(p in free for p in pairs):
                    out.append(frozenset(members))
        return out

    def go(free: set[frozenset], used: dict[str, int]) -> bool:
        if not free:
            return True
        e = min(free, key=sorted)
        for cl in cliques_with(e, free):
            if all(used[x] < 2 for x in cl):
                for x in cl:
                    used[x] += 1
                if go(free - {frozenset(p) for p in itertools.combinations(cl, 2)}, used):
                    return True
                for x in cl:
                    used[x] -= 1
        return False

    return go(set(all_edges), {v: 0 for v in verts})


def with_edges(adj: dict[str, set[str]], new: list[tuple[str, str]]) -> dict[str, set[str]]:
    out = {v: set(nb) for v, nb in adj.items()}
    for a, b in new:
        out.setdefault(a, set()).add(b)
        out.setdefault(b, set()).add(a)
    return out


def part2() -> None:
    claw = {"o": {"a", "b", "c"}, "a": {"o"}, "b": {"o"}, "c": {"o"}}
    need(not is_line_graph(claw), "the claw is not a line graph")
    need(is_line_graph(line_graph([("x", "y"), ("y", "z"), ("x", "z"), ("z", "w"), ("w", "v")])), "a line graph is one")
    G_new = lambda u: [(u, "g"), (u, "c"), ("g", "c"), ("c", "a"), ("c", "b"), ("a", "b"), ("a", "e"), ("b", "e")]
    H_new = lambda u: [(u, "a"), (u, "b"), ("a", "b"), ("a", "d"), ("b", "d"), ("d", "e"), ("d", "g"), ("e", "g")]
    # the construction of section 2 with u at a leaf: R = path X - Y - L, u = the edge at the leaf
    U = line_graph([("X", "Y"), ("Y", "L")])
    need(is_line_graph(with_edges(U, G_new("YL"))) and not is_line_graph(with_edges(U, H_new("YL"))), "Theorem A, n = 7")
    # the new example: R = triangle xyz with two leaves at z, u = the edge xy
    R = [("x", "y"), ("x", "z"), ("y", "z"), ("z", "1"), ("z", "2")]
    U = line_graph(R)
    need(U["xy"] == {"xz", "yz"} and "yz" in U["xz"], "N_U(u) = K_2")
    Gx = with_edges(U, G_new("xy"))
    need(not is_line_graph(Gx), "the G of the new example is not a line graph")
    # the printed reason: triangles p p' u and p p' q, with p = xz, p' = yz, q = z1, q' = z2
    p, p2, u, q, q2 = "xz", "yz", "xy", "z1", "z2"
    need(p2 in Gx[p] and u in Gx[p] and u in Gx[p2] and q in Gx[p] and q in Gx[p2] and q not in Gx[u], "two triangles, u and q not adjacent")
    need(len(Gx["g"] & {p, p2, u}) == 1 and len(Gx[q2] & {p, p2, q}) == 3, "g sees one of p, p', u and q' sees three of p, p', q")
    print("2. the new example (triangle xyz, two leaves at z, u = xy): N_U(u) = K_2, G is not a line graph (by Krausz's")
    print("   criterion, by search), and the adjacencies that Lemma 2 needs are there. With u at a leaf G is one.")


# ------------------------------------------------------------------------------------------ 3. simplex


def part3() -> None:
    worst = -1.0
    for i in range(1, 20000):
        r = (math.pi / 2) * i / 20000
        worst = max(worst, math.asin(math.cos(r) ** 2) - (math.pi - 2 * r))
    need(worst <= 1e-12, "arcsin(cos^2 r) <= pi - 2r on (0, pi/2)")
    rng = random.Random(5)
    for trial in range(2000):
        dim = rng.randint(2, 5)
        r = rng.uniform(0.05, math.pi / 2 - 0.01)
        # unit vectors at angle r from the pole e_0
        pts = []
        for _ in range(dim + 1):
            w = [rng.gauss(0, 1) for _ in range(dim)]
            norm = math.sqrt(sum(x * x for x in w))
            pts.append([math.cos(r)] + [math.sin(r) * x / norm for x in w])
        t = rng.uniform(0, 1) * (math.pi / 2 - math.acos(math.cos(r) ** 2))
        for a, b in itertools.combinations(pts, 2):
            d = math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b)))))
            need(d <= 2 * r + 1e-9 and d + t <= math.pi + 1e-9, "d_ij <= 2r and d_ij + t <= pi")
    print("3. (floating point) arcsin(cos^2 r) <= pi - 2r for 0 < r < pi/2 on a grid; d_ij <= 2r and d_ij + t <= pi for")
    print("   2000 random sets of points on small spheres with t <= pi/2 - arccos(cos^2 r).")


# ------------------------------------------------------------------------------------------ 4. numeration


def part4() -> None:
    bound = 1 << 17
    S, todo = {0}, [0]
    while todo:
        x = todo.pop()
        for mul, add in ((2, 0), (4, 1), (16, 3), (32, 11)):
            y = mul * x + add
            if y < bound and y not in S:
                S.add(y)
                todo.append(y)
    elems = sorted(S)  # for binary words without leading zeros the radix order is the order of the numbers
    b = [1, 2, 4, 7, 13]
    while len(b) < 40:
        b.append(b[-1] + b[-2] + b[-4] + b[-5])
    for index, x in enumerate(elems[1:], start=1):
        # the division algorithm of the source, section 1: b_k <= n < b_(k+1), then divide down
        k = max(i for i in range(len(b)) if b[i] <= index)
        digits, rem = [], index
        for i in range(k, -1, -1):
            quo, rem = divmod(rem, b[i])
            digits.append(quo)
        need(rem == 0 and all(dg in (0, 1) for dg in digits), "digits 0 and 1")
        need("".join(map(str, digits)) == bin(x)[2:], f"the division word of {index} is the {index}-th element of S_F")
        w = bin(x)[2:]
        need("111" not in w and "11011" not in w, "no factor 111 or 11011")
    need(len(elems) == sum(1 for x in range(bound) if x == 0 or ("111" not in bin(x)[2:] and "11011" not in bin(x)[2:])), "S_F is all such words")
    print(f"4. F = {{2x, 4x+1, 16x+3, 32x+11}}: for the {len(elems) - 1} elements of S_F below 2^17 the word of the division")
    print("   algorithm of the source for the index n is the binary word of the n-th element; S_F is the words without 111, 11011.")


# ------------------------------------------------------------------------------------------ 5. sampling


def part5() -> None:
    worst = 0.0
    for (t, c) in ((0.3, 0.6), (0.5, 0.1), (0.2, 0.25), (0.7, 0.95)):
        for v in (0.5, 1.0, 2.0, 3.0):
            last = None
            for n in (10**3, 10**4, 10**5, 10**6):
                m = t + (c - t) / n  # the mean rate
                u = v / math.sqrt(n)
                # X: n - 1 trials with rate t and one with rate c; Y: n trials with rate m; f = E exp(iu(X - Y))
                logabs = ((n - 1) * math.log(abs(1 - t + t * cmath.exp(1j * u))) + math.log(abs(1 - c + c * cmath.exp(1j * u)))
                          + n * math.log(abs(1 - m + m * cmath.exp(-1j * u))))
                gap = abs(logabs + t * (1 - t) * v * v)
                if last is not None:
                    need(gap < last, "the distance to the limit goes down")
                last = gap
            worst = max(worst, last)
            need(last < 2e-5 * (1 + v**4), f"log|f(v/sqrt(n))| is close to -t(1-t)v^2 at n = 10^6 (t = {t}, c = {c}, v = {v})")
    print(f"5. (floating point) log|f(v/sqrt(n))| tends to -t(1-t)v^2: 16 cases, n up to 10^6, last gap at most {worst:.1e}.")
    rates = [Fraction(0), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)]
    mean = sum(rates) / 4
    after = sorted([Fraction(1, 4), Fraction(1, 4), Fraction(1, 2), Fraction(1, 2)])
    need(min(rates) + max(rates) == Fraction(1, 2) and after[0] + after[-1] == Fraction(3, 4), "min + max: 1/2, then 3/4")
    need(max(rates) + mean == max(after) + sum(after) / 4 == Fraction(7, 8), "max + mean stays 7/8")
    print("   the rates 0, 1/2, 1/2, 1/2: min + max is 1/2, and 3/4 after one averaging step; max + m stays 7/8.")


VOTERS = ((4.0, 8.0), (6.0, 3.0), (11.0, 14.0), (1.0, 5.0), (9.0, 2.5))  # the five voters of Tovey 2010, as in PROOF.md


def eps_radius(x: tuple[float, float], tol: float = 1e-6) -> float:
    """sup over y of the third largest of |v - x| - |v - y| (majority of five), by halving squares.

    Each of the five numbers changes by at most |y - y'| when y moves, so over a square with centre c and half
    diagonal h the value is at most the value at c plus h. Squares that cannot reach the best value are dropped.
    """
    dx = [math.hypot(v[0] - x[0], v[1] - x[1]) for v in VOTERS]

    def third(y0: float, y1: float) -> float:
        return sorted(dx[i] - math.hypot(VOTERS[i][0] - y0, VOTERS[i][1] - y1) for i in range(5))[2]

    half = 18.0
    cells = [(6.0, 8.0)]  # the square [-12, 24] x [-10, 26] holds every y with a gain >= 0 for x near the voters
    best = 0.0  # y = x
    while True:
        vals = [(third(a, b), a, b) for a, b in cells]
        best = max(best, max(v for v, _, _ in vals))
        hd = half * math.sqrt(2.0)
        if hd < tol:
            return best
        half /= 2
        cells = [(a + i * half, b + j * half) for v, a, b in vals if v + hd >= best for i in (-1, 1) for j in (-1, 1)]


def part6() -> None:
    p = (4.907819, 5.303137)
    e0 = eps_radius(p)
    need(abs(e0 - 0.542160) < 2e-5, "eps at the stopping point is 0.54216")
    low = min(eps_radius((p[0] + h * a, p[1] + h * b)) for h in (0.001, 0.01, 0.1) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    need(low > e0 - 4e-6, "no point at distance 0.001, 0.01 or 0.1 along the axes is lower")
    drop = min(eps_radius((p[0] + 0.01 * math.cos(k * math.pi / 36), p[1] + 0.01 * math.sin(k * math.pi / 36))) for k in range(72)) - e0
    need(drop < -1e-3, "a point at distance 0.01 in another direction is lower by more than 0.001")
    least = eps_radius((5.1784, 5.7557))
    need(abs(least - 0.44254) < 2e-5 and least < e0 - 0.09, "the least value 0.44254 is far below")
    print(f"6. (floating point) five voters: eps = {e0:.6f} at (4.907819, 5.303137); least over the 12 axis points {low:.6f};")
    print(f"   least over 72 directions at distance 0.01: {e0 + drop:.6f} ({drop:+.2e}); eps = {least:.5f} near the minimum.")


def main() -> int:
    part1()
    part2()
    part3()
    part4()
    part5()
    part6()
    print(f"{checks} checks")
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
