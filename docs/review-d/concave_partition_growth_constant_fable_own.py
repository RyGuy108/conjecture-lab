"""Reviewer's own check of problems/concave_partition_growth_constant (account D, model claude-fable-5-2).

Run from the repo root:
    uv run python docs/review-d/concave_partition_growth_constant_fable_own.py [B-FILE]

Nothing is imported from problems/. The record result.json is only read as data, and so is the optional copy of the
OEIS b-file of A084913 (lines "n pc(n)").

Exact parts (integers and Fractions only):
  A. pc(n) for n <= 40 from the definition: every partition, I(lambda) integrally closed tested as "no point of the
     Ferrers set lies on or above a segment between two corners of I(lambda)"; for n <= 22 by a second test with
     parameters, and for n <= 30 by the inequalities (6) of Lemma 2.1 of the source, typed in from the paper.
  B. Lemma 1 on every concave partition of n <= 40: the lower hull is a chain of primitive steps, formula (1) gives n,
     the multiset gives the partition back; and every multiset of vectors with n(k) <= 24, listed directly, is met once.
  C. Lemma 1' (area identity (3)) and Lemma 2 on the same chains, X_C integrated as a step function.
  D. Lemma 4: lambda -> (lambda_1 + 1, lambda_2, ...) keeps concavity (n <= 40); N(n) <= (n + 1) pc(n) for n <= 150.
  E. pc(n) for n <= 150 by my own count of chains (steepest edge first, by rows) against the record and the b-file.
  F. Lemma B1, inequality n(k) >= sum k_a c_Xi(a) - (1/2) int Xi^2, for rational step functions Xi on random chains.
  G. Section 3: for blocks with rational budgets, random members of the family have n(k) <= n*(c).
Floating point (evidence only, said so in the output):
  H. the bound (4) against the true ln N(n), n <= 150, for Xi = 0 and for hyperbola-shaped Xi;
  I. the constants kappa, C*, 2 kappa^(1/3), g(eta), L(eta), and the ratio of the Remarks at n = 100 and n = 150.
"""

from __future__ import annotations

import json
import math
import random
import sys
from fractions import Fraction
from math import gcd
from pathlib import Path

RECORD = Path(__file__).resolve().parents[2] / "problems" / "concave_partition_growth_constant" / "result.json"
BRUTE = 40
checks = 0


def need(cond: bool, what: str) -> None:
    global checks
    checks += 1
    if not cond:
        print("FAIL:", what)
        raise SystemExit(1)


# ---------------------------------------------------------------------------------------------- the definition


def partitions(n: int, largest: int | None = None):
    if largest is None:
        largest = n
    if n == 0:
        yield ()
        return
    for first in range(min(n, largest), 0, -1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def corners(lam: tuple[int, ...]) -> list[tuple[int, int]]:
    """The points (lambda_(y+1), y), y = 0..H: the least x in row y that is outside the Ferrers set."""
    return [(lam[y] if y < len(lam) else 0, y) for y in range(len(lam) + 1)]


def concave(lam: tuple[int, ...]) -> bool:
    """No point of F(lambda) is in conv(I(lambda)). conv(I) = conv(corners) + quadrant, so a point p is in it exactly
    when p >= some point of a segment between two corners (or p >= a corner)."""
    cs = corners(lam)
    for y, row in enumerate(lam):
        for x in range(row):
            # is (x, y) >= a point t g1 + (1 - t) g2 ? g1 = (x1, y1) with y1 > y, g2 = (x2, y2) with y2 <= y
            for (x1, y1) in cs:
                if y1 <= y:
                    continue
                for (x2, y2) in cs:
                    if y2 > y:
                        continue
                    # both coordinates: x1 <= x needed for the steep one, x2 > x since (x, y) is in F and y2 <= y
                    if x1 > x:
                        continue
                    # the segment meets the height y at x* = x2 + (x1 - x2)(y - y2)/(y1 - y2); p dominates a point of
                    # the segment iff x* <= x (then that point has height y)
                    if (x2 - x) * (y1 - y2) <= (x2 - x1) * (y - y2):
                        return False
    return True


def concave_slow(lam: tuple[int, ...]) -> bool:
    """A second test, by parameters: p in F lies in conv(I) iff some corners g1, g2 and t in [0, 1] have
    t g1 + (1 - t) g2 <= p in both coordinates. The set of such t is an interval with rational ends."""
    cs = corners(lam)
    for y, row in enumerate(lam):
        for x in range(row):
            for g1 in cs:
                for g2 in cs:
                    lo, hi = Fraction(0), Fraction(1)
                    ok = True
                    for coord, p in ((0, x), (1, y)):
                        a, b = g1[coord], g2[coord]  # t a + (1 - t) b <= p
                        if a == b:
                            if b > p:
                                ok = False
                        elif a > b:
                            hi = min(hi, Fraction(p - b, a - b))
                        else:
                            lo = max(lo, Fraction(p - b, a - b))
                    if ok and lo <= hi:
                        return False
    return True


def concave_source(lam: tuple[int, ...]) -> bool:
    """Lemma 2.1 of the source, form (6): for all positive i < j < k,
    lambda_i (k - j) + lambda_j (i - k) + lambda_k (j - i) >= i - k + 1. Beyond the first zero part a larger k asks less."""
    row = lambda i: lam[i - 1] if i <= len(lam) else 0
    top = len(lam) + 1
    return all(row(i) * (k - j) + row(j) * (i - k) + row(k) * (j - i) >= i - k + 1
               for i in range(1, top + 1) for j in range(i + 1, top + 1) for k in range(j + 1, top + 2))


# ---------------------------------------------------------------------------------------------- chains


def lower_hull(points: list[tuple[int, int]]) -> list[tuple[int, int]]:
    pts = sorted(set(points))
    hull: list[tuple[int, int]] = []
    for p in pts:
        while len(hull) >= 2:
            (ax, ay), (bx, by) = hull[-2], hull[-1]
            if (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax) <= 0:
                hull.pop()
            else:
                break
        hull.append(p)
    return hull


def chain_of(lam: tuple[int, ...]) -> list[tuple[int, int]]:
    """The primitive steps (u, v) of the lower boundary of conv(I(lambda)) from (0, H) to (W, 0), steepest first."""
    if not lam:
        return []
    hull = lower_hull(corners(lam))
    # keep the part from (0, H) to (W, 0)
    need(hull[0] == (0, len(lam)), "hull starts at (0, H)")
    out = []
    i = 0
    while hull[i] != (lam[0], 0):
        (ax, ay), (bx, by) = hull[i], hull[i + 1]
        du, dv = bx - ax, ay - by
        need(du >= 1 and dv >= 1, "edges go right and down")
        g = gcd(du, dv)
        out += [(du // g, dv // g)] * g
        i += 1
    return out


def colength(steps_flattest_first: list[tuple[int, int]]) -> int:
    """Formula (1)."""
    total, h = 0, 0
    for u, v in steps_flattest_first:
        twice = u * v + u + v - 1
        need(twice % 2 == 0, "(uv + u + v - 1) is even for coprime u, v")
        total += u * h + twice // 2
        h += v
    return total


def partition_of(steps_steepest_first: list[tuple[int, int]]) -> tuple[int, ...]:
    """The lattice points strictly below the chain, row by row."""
    H = sum(v for _, v in steps_steepest_first)
    # chain as a function x(y): the least real x on the chain at height y
    verts = [(0, H)]
    for u, v in steps_steepest_first:
        verts.append((verts[-1][0] + u, verts[-1][1] - v))
    lam = []
    for y in range(H):
        # find the edge that contains height y: chain x at height y, then count integers x' < x
        for (ax, ay), (bx, by) in zip(verts, verts[1:]):
            if by <= y <= ay:
                xx = Fraction(ax) + Fraction(bx - ax) * Fraction(ay - y, ay - by)
                lam.append(math.ceil(xx))
                break
    return tuple(lam)


def area_and_X(steps: list[tuple[int, int]]) -> tuple[Fraction, Fraction]:
    """(area under the chain by trapezoids from the vertices, (1/2) integral of X_C^2 from the definition of X_C)."""
    st = sorted(steps, key=lambda a: Fraction(a[1], a[0]), reverse=True)
    H = sum(v for _, v in st)
    area, y = Fraction(0), H
    for u, v in st:
        area += Fraction(u * (2 * y - v), 2)
        y -= v
    slopes = sorted({Fraction(v, u) for u, v in st})
    half, prev = Fraction(0), Fraction(0)
    for r in slopes:
        X = sum(u for u, v in st if Fraction(v, u) > prev)  # X_C on (prev, r): edges with slope > s, s in (prev, r)
        half += Fraction(X * X, 2) * (r - prev)
        prev = r
    return area, half


def vectors(limit: int) -> list[tuple[int, int]]:
    """All (u, v), coprime, u, v >= 1, whose own cost (uv + u + v - 1)/2 is at most limit."""
    out = []
    for u in range(1, 2 * limit + 2):
        for v in range(1, 2 * limit + 2):
            if gcd(u, v) == 1 and (u * v + u + v - 1) // 2 <= limit:
                out.append((u, v))
    return out


def count_chains(top: int) -> list[int]:
    """pc(0..top): multisets of vectors by colength, steepest edge first, counted by rows: the edge (u, v) that follows
    edges of total width w adds v * w + (uv + u + v - 1)/2 points (the transposed form of (1))."""
    vs = sorted(vectors(top), key=lambda a: Fraction(a[1], a[0]), reverse=True)
    # state: (width so far, points so far) -> number of multisets
    state = {(0, 0): 1}
    for u, v in vs:
        own = (u * v + u + v - 1) // 2
        new = dict(state)
        # use the vector m >= 1 times: go through the states in increasing order of points and chain the additions
        frontier = state
        while frontier:
            nxt = {}
            for (w, n), ways in frontier.items():
                n2 = n + v * w + own
                if n2 <= top:
                    key = (w + u, n2)
                    nxt[key] = nxt.get(key, 0) + ways
            for key, ways in nxt.items():
                new[key] = new.get(key, 0) + ways
            frontier = nxt
        state = new
    out = [0] * (top + 1)
    for (_, n), ways in state.items():
        out[n] += ways
    return out


def multisets_by_listing(top: int) -> dict[int, int]:
    """Every multiset of vectors with n(k) <= top, by depth-first listing with formula (1), flattest first."""
    vs = sorted(vectors(top), key=lambda a: Fraction(a[1], a[0]))
    seen: dict[int, int] = {}
    listed: list[tuple[tuple[int, int], ...]] = []

    def go(i: int, h: int, n: int, chosen: tuple[tuple[int, int], ...]) -> None:
        seen[n] = seen.get(n, 0) + 1
        listed.append(chosen)
        for j in range(i, len(vs)):
            u, v = vs[j]
            n2 = n + u * h + (u * v + u + v - 1) // 2
            if n2 <= top:
                go(j, h + v, n2, chosen + ((u, v),))

    go(0, 0, 0, ())
    return seen, listed


def main(argv: list[str]) -> int:
    record = json.loads(RECORD.read_text())
    pc = record["pc"]
    need(len(pc) == 151 and record["n_max"] == 150, "the record has pc(0..150)")

    # A, B, C, D on every partition of n <= BRUTE
    concave_parts: dict[int, list[tuple[int, ...]]] = {}
    chains_seen = set()
    for n in range(BRUTE + 1):
        good = []
        for lam in partitions(n):
            c = concave(lam)
            if n <= 22:
                need(c == concave_slow(lam), f"the two concavity tests agree on {lam}")
            if n <= 30:
                need(c == concave_source(lam), f"Lemma 2.1 of the source agrees on {lam}")
            if c:
                good.append(lam)
        concave_parts[n] = good
        need(len(good) == pc[n], f"pc({n}) from the definition is {len(good)}, the record has {pc[n]}")
        for lam in good:
            steep = chain_of(lam)
            flat = steep[::-1]
            need(all(gcd(u, v) == 1 and u >= 1 and v >= 1 for u, v in steep), "primitive steps")
            need(all(Fraction(a[1], a[0]) >= Fraction(b[1], b[0]) for a, b in zip(steep, steep[1:])), "convex")
            need(colength(flat) == n, f"formula (1) on {lam}")
            need(partition_of(steep) == lam, f"the chain gives {lam} back")
            key = tuple(sorted(steep))
            need(key not in chains_seen, "different concave partitions, different multisets")
            chains_seen.add(key)
            area, half = area_and_X(steep)
            need(area == half, f"(1/2) int X^2 is the area, {lam}")
            need(half + sum(Fraction(u + v - 1, 2) for u, v in steep) == n, f"identity (3), {lam}")
            need(area <= n, "Lemma 2")
            up = (lam[0] + 1,) + lam[1:] if lam else (1,)
            need(concave(up), f"Lemma 4: {up} is concave")
    print(f"A-D: pc(n) from the definition for n <= {BRUTE} equals the record; pc({BRUTE}) = {pc[BRUTE]};")
    print("     a second test (n <= 22) and Lemma 2.1 of the source (n <= 30) give the same concave partitions;")
    need(pc[:21] == [1, 1, 2, 3, 4, 7, 9, 11, 17, 23, 28, 39, 48, 59, 79, 100, 121, 152, 185, 225, 280], "(29) of the source")
    print("     pc(0..20) is the list printed in (29) of the source;")
    print("     Lemma 1 (chain, (1), back, injective), (3), Lemma 2 and the map of Lemma 4 on every concave partition.")

    # a non-concave partition must fail somewhere: its 'chain' does not give it back
    bad = 0
    for n in range(1, 19):
        for lam in partitions(n):
            if not concave(lam):
                bad += 1
                need(partition_of(chain_of(lam)) != lam, f"{lam} is not concave but equals the points below its hull")
    print(f"     {bad} non-concave partitions of n <= 18: none equals the set of points below its hull.")

    seen, listed = multisets_by_listing(24)
    for n in range(25):
        need(seen.get(n, 0) == pc[n], f"multisets with n(k) = {n}: {seen.get(n, 0)}, pc = {pc[n]}")
    for chosen in listed:
        steep = sorted(chosen, key=lambda a: Fraction(a[1], a[0]), reverse=True)
        lam = partition_of(steep)
        need(sum(lam) == colength(list(chosen)) and lam in concave_parts[sum(lam)], "a multiset gives a concave partition")
    print(f"B:   all {len(listed)} multisets of vectors with n(k) <= 24, listed directly: as many as pc(n), each concave.")

    # E
    mine = count_chains(150)
    need(mine == pc, "my chain count for n <= 150 equals the record")
    N = [sum(pc[: n + 1]) for n in range(151)]
    for n in range(150):
        need(pc[n] <= pc[n + 1], "pc is non-decreasing")
    for n in range(151):
        need(N[n] <= (n + 1) * pc[n], "N(n) <= (n + 1) pc(n)")
    print(f"E:   my count of chains by rows gives pc(0..150) of the record; pc(150) = {mine[150]}; monotone; N(n) <= (n+1) pc(n).")
    if len(argv) > 1:
        rows = [line.split() for line in Path(argv[1]).read_text().splitlines() if line.strip() and not line.startswith("#")]
        need([int(a) for a, _ in rows] == list(range(151)), "the b-file has n = 0..150")
        need([int(b) for _, b in rows] == pc, "the b-file equals the record")
        print("     the copy of the OEIS b-file of A084913 equals the record for n = 0..150.")

    # F: Lemma B1's inequality with step functions Xi
    rng = random.Random(20261231)
    vs = vectors(12)
    for trial in range(1500):
        steps = [rng.choice(vs) for _ in range(rng.randint(0, 7))]
        flat = sorted(steps, key=lambda a: Fraction(a[1], a[0]))
        n = colength(flat)
        cuts = sorted({Fraction(rng.randint(1, 40), rng.randint(1, 8)) for _ in range(rng.randint(1, 5))})
        vals = [Fraction(rng.randint(0, 30), rng.randint(1, 4)) for _ in cuts]  # Xi = vals[i] on (cuts[i-1], cuts[i]]

        def integral_to(r: Fraction, square: bool = False) -> Fraction:
            tot, prev = Fraction(0), Fraction(0)
            for cpt, val in zip(cuts, vals):
                hi = min(cpt, r)
                if hi > prev:
                    tot += (val * val if square else val) * (hi - prev)
                prev = cpt
            return tot

        rhs = sum(u * integral_to(Fraction(v, u)) + Fraction(u + v - 1, 2) for u, v in steps) - integral_to(cuts[-1], True) / 2
        need(n >= rhs, "Lemma B1: n(k) >= sum k_a c_Xi(a) - (1/2) int Xi^2")
    print("F:   the inequality of Lemma B1 on 1500 random chains with random rational step functions Xi.")

    # G: section 3 with rational data: s_j = s0 Q^(2j), c/s0 = m0^2, q = Q^2, eta = q - 1
    for (c, m0, Q, J) in ((Fraction(3600), 30, Fraction(3, 2), 3), (Fraction(40000), 50, Fraction(4, 3), 4), (Fraction(10**6), 250, Fraction(5, 4), 5)):
        s0 = c / (m0 * m0)
        q = Q * Q
        eta = q - 1
        s = [s0 * q**j for j in range(J + 1)]
        root = [Fraction(m0) / Q**j for j in range(J + 1)]  # (c / s_j)^(1/2)
        mu = [root[j] - root[j + 1] for j in range(J)]
        need(all(root[j] ** 2 == c / s[j] for j in range(J + 1)), "roots")
        cs_J_root = c / root[J]  # (c s_J)^(1/2)
        nstar = c / 2 * (1 + J * eta) + (root[0] + q * cs_J_root) / 2
        blocks = [[(u, v) for u in range(1, int(mu[j]) + 1) for v in range(1, int(s[j + 1] * u) + 1)
                   if gcd(u, v) == 1 and s[j] < Fraction(v, u) <= s[j + 1]] for j in range(J)]
        biggest = Fraction(0)
        for trial in range(400):
            steps = []
            for j in range(J):
                left = mu[j]
                cand = [a for a in blocks[j] if a[0] <= left]
                while cand and rng.random() < 0.97:
                    a = rng.choice(cand)
                    steps.append(a)
                    left -= a[0]
                    cand = [b for b in cand if b[0] <= left]
            n = colength(sorted(steps, key=lambda a: Fraction(a[1], a[0])))
            area, half = area_and_X(steps) if steps else (Fraction(0), Fraction(0))
            need(area <= c / 2 * (1 + J * eta), "area bound (c/2)(1 + J eta)")
            need(sum(Fraction(u + v, 2) for u, v in steps) <= (root[0] + q * cs_J_root) / 2, "perimeter bound")
            need(n <= nstar, "n(k) <= n*(c)")
            biggest = max(biggest, Fraction(n) / nstar)
        print(f"G:   c = {c}, eta = {eta}, J = {J}: 400 random members of the family, n(k) <= n*(c) = {float(nstar):.1f}; largest n(k)/n* = {float(biggest):.3f}.")

    # H (floating point): the bound (4) against the truth
    lam_ = lambda z: -math.log1p(-math.exp(-z))
    worst = float("inf")
    big = vectors(400)
    for n in (20, 60, 100, 150):
        truth = math.log(N[n])
        for beta in (0.05, 0.1, 0.2, 0.4, 0.8):
            for (c, lo, hi) in ((0.0, 1.0, 1.0), (5.0, 0.2, 5.0), (20.0, 0.1, 10.0), (60.0, 0.05, 20.0), (150.0, 0.5, 2.0)):
                # Xi = sqrt(c/lo) on [0, lo], sqrt(c/s) on (lo, hi], 0 beyond
                int_sq = c * (1 + math.log(hi / lo)) if c else 0.0

                def cost(u: int, v: int) -> float:
                    r = v / u
                    if c == 0:
                        i = 0.0
                    elif r <= lo:
                        i = r * math.sqrt(c / lo)
                    else:
                        i = 2 * math.sqrt(c * min(r, hi)) - math.sqrt(c * lo)
                    return u * i + (u + v - 1) / 2

                bound = beta * n + beta / 2 * int_sq + sum(lam_(beta * cost(u, v)) for u, v in big)
                # the vectors left out (own cost above 400) only add to the right side
                need(bound >= truth - 1e-9, f"bound (4) at n = {n}, beta = {beta}, c = {c}")
                worst = min(worst, bound - truth)
    print(f"H:   (floating point) bound (4) holds against ln N(n), n = 20, 60, 100, 150, for 25 choices of (beta, Xi); least slack {worst:.3f}.")

    # I (floating point): constants
    zeta3 = sum(1 / k**3 for k in range(1, 200000)) + 1 / (2 * 200000**2)
    kappa = 3 * zeta3 / math.pi**2
    cstar = (9 * zeta3 / math.pi**2) ** (1 / 3)
    need(abs(kappa - 0.36538) < 1e-5 and abs(cstar - 1.03107) < 1e-5 and abs(2 * kappa ** (1 / 3) - 1.4298) < 1e-4, "constants")
    g = lambda e: (2 * e) ** (1 / 3) * ((1 - (1 + e) ** -0.5) / 2) ** (2 / 3)
    L = lambda e: 2 * kappa ** (1 / 3) * g(e) / math.log1p(e) * (3 * math.log1p(e) / e) ** (1 / 3)
    need(all(L(e) < cstar for e in (1.0, 0.5, 0.1, 0.01)) and abs(L(1e-6) - cstar) < 1e-5, "L(eta) < C*, L(eta) -> C*")
    ratio = lambda n: math.log(pc[n]) / (n ** (1 / 3) * math.log(n) ** (2 / 3))
    print(f"I:   (floating point) kappa = {kappa:.5f}, C* = {cstar:.5f}, 2 kappa^(1/3) = {2 * kappa ** (1 / 3):.4f}; "
          f"L(1) = {L(1.0):.4f}, L(0.1) = {L(0.1):.4f}, L(0.01) = {L(0.01):.4f}; ratio at n = 100: {ratio(100):.3f}, at 150: {ratio(150):.3f}.")
    print(f"{checks} checks")
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
