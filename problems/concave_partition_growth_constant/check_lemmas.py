"""Test the numbered statements of PROOF.md on small cases computed from the definitions. Not a proof.

    uv run python problems/concave_partition_growth_constant/check_lemmas.py               # some seconds
    uv run python problems/concave_partition_growth_constant/check_lemmas.py --self-test   # wrong variants must be noticed

Every object is computed from its definition (partitions and their ideals, lattice points under a chain, X_C(s), the
integrals of step functions, coprime counts), never from a formula of PROOF.md, and both sides of each displayed formula
are compared in exact arithmetic (int and Fraction). The analytic estimates of Part B (integrals of lambda(z), the choice
of parameters, the limits) involve logarithms and square roots of non-squares and are not checked here; PROOF.md, section 5,
lists them. Where a statement holds for all real parameters, it is tested at rational parameters chosen so that every
square root and cube root in it is rational.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Iterator
from fractions import Fraction
from math import gcd

Chain = list[tuple[int, int]]  # primitive edges (u, v), meaning the vector (u, -v), with repetition


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


# ---- definitions ---------------------------------------------------------------------------------------------------


def partitions(n: int, largest: int) -> Iterator[tuple[int, ...]]:
    if n == 0:
        yield ()
        return
    for first in range(min(n, largest), 0, -1):
        for rest in partitions(n - first, first):
            yield (first, *rest)


def generators(lam: tuple[int, ...]) -> list[tuple[int, int]]:
    """Minimal generators of I(lambda): the points (lambda_{y+1}, y) where the row length drops, and (0, number of parts)."""
    rows = [*lam, 0]
    return [(rows[0], 0)] + [(rows[y], y) for y in range(1, len(rows)) if rows[y] < rows[y - 1]]


def lower_hull(points: list[tuple[int, int]]) -> list[tuple[int, int]]:
    pts = sorted(points)
    hull: list[tuple[int, int]] = []
    for p in pts:
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) <= 0:  # not a strict left turn
                hull.pop()
            else:
                break
        hull.append(p)
    return hull


def chain_of(lam: tuple[int, ...]) -> Chain:
    """The boundary of conv(I(lambda)) between the axes, as primitive edges."""
    hull = lower_hull(generators(lam))
    edges: Chain = []
    for (x1, y1), (x2, y2) in zip(hull, hull[1:]):
        g = gcd(x2 - x1, y1 - y2)
        edges += [((x2 - x1) // g, (y1 - y2) // g)] * g
    return edges


def points_below(chain: Chain) -> list[int]:
    """Column heights: number of lattice points (x, y), y >= 0, strictly below the chain, for each column x."""
    es = sorted(chain, key=lambda e: Fraction(e[1], e[0]), reverse=True)  # steepest first, from (0, H)
    y = Fraction(sum(v for _, v in es))
    cols = []
    for u, v in es:
        for j in range(u):
            height = y - Fraction(v * j, u)
            cols.append(-((-height.numerator) // height.denominator))  # ceil
        y -= v
    return cols


def partition_of(chain: Chain) -> tuple[int, ...]:
    cols = points_below(chain)
    top = max(cols, default=0)
    return tuple(sum(1 for c in cols if c > row) for row in range(top))


def concave_by_hull(lam: tuple[int, ...]) -> bool:
    """Concave iff F(lambda) misses conv(I(lambda)); the lattice points not in conv(I) are those below its boundary."""
    return sum(points_below(chain_of(lam))) == sum(lam)


def concave_by_triples(lam: tuple[int, ...]) -> bool:
    """Lemma 2.1 of the source: lambda_i (j - k) + lambda_j (k - i) + lambda_k (i - j) < k - i for 1 <= i < j < k."""
    rows = [0, *lam, 0, 0]
    top = len(lam) + 2
    return all(
        rows[i] * (j - k) + rows[j] * (k - i) + rows[k] * (i - j) < k - i
        for i in range(1, top + 1) for j in range(i + 1, top + 1) for k in range(j + 1, top + 1)
    )


def primitive(limit: int) -> list[tuple[int, int]]:
    return [(u, v) for u in range(1, limit + 1) for v in range(1, limit + 1) if gcd(u, v) == 1]


def colength_by_formula(chain: Chain, rows: int = -1) -> Fraction:
    """Lemma 1: sum over edges, flattest first, of u h + (u v + u + v + rows) / 2, h = sum of v over flatter edges."""
    total, h = Fraction(0), 0
    for u, v in sorted(chain, key=lambda e: Fraction(e[1], e[0])):
        total += u * h + Fraction(u * v + u + v + rows, 2)
        h += v
    return total


def area_under(chain: Chain) -> Fraction:
    es = sorted(chain, key=lambda e: Fraction(e[1], e[0]), reverse=True)
    y, area = Fraction(sum(v for _, v in es)), Fraction(0)
    for u, v in es:
        area += Fraction(u * (y + y - v), 2)
        y -= v
    return area


def half_integral_x_squared(chain: Chain, factor: Fraction = Fraction(1, 2)) -> Fraction:
    """factor * integral over s >= 0 of X(s)^2, X(s) = sum of u over edges with slope v/u > s (a step function)."""
    slopes = sorted({Fraction(v, u) for u, v in chain})
    total, prev = Fraction(0), Fraction(0)
    for r in slopes:
        x = sum(u for u, v in chain if Fraction(v, u) > prev)
        total += x * x * (r - prev)
        prev = r
    return factor * total


def random_chain(rng: random.Random, edges: int, size: int) -> Chain:
    chain: Chain = []
    for _ in range(rng.randint(0, edges)):
        while True:
            u, v = rng.randint(1, size), rng.randint(1, size)
            if gcd(u, v) == 1:
                break
        chain += [(u, v)] * rng.randint(1, 3)
    return chain


def multisets(budget: int) -> dict[int, list[Chain]]:
    """All multisets of primitive vectors with colength (counted below the chain) at most budget, by colength."""
    vecs = sorted((e for e in primitive(budget) if sum(points_below([e])) <= budget), key=lambda e: Fraction(e[1], e[0]))
    out: dict[int, list[Chain]] = {m: [] for m in range(budget + 1)}

    def grow(start: int, chain: Chain) -> None:
        m = sum(points_below(chain))
        if m > budget:
            return
        out[m].append(list(chain))
        for i in range(start, len(vecs)):
            chain.append(vecs[i])
            if sum(points_below(chain)) <= budget:
                grow(i, chain)
                chain.pop()
            else:
                chain.pop()
                # a steeper vector of the same u, or any later one, may still fit: keep looking
    grow(0, [])
    return out


# ---- A. Lemma 1, the column sum, Lemma 2, Lemma 4 -----------------------------------------------------------------

SMALL = 18


def lemma1(change: str = "") -> None:
    rows = -2 if change == "column sum" else -1
    for u, v in primitive(30):
        lhs = sum(-((-v * i) // u) for i in range(1, u + 1))
        need(lhs == Fraction(u * v + u + v + rows, 2), f"column sum, (u, v) = ({u}, {v})")
    found = multisets(SMALL)
    for n in range(SMALL + 1):
        seen = {}
        for lam in partitions(n, n):
            by_hull = concave_by_hull(lam)
            need(by_hull == concave_by_triples(lam), f"the two tests of concavity differ at {lam}")
            if not by_hull:
                continue
            chain = chain_of(lam)
            key = tuple(sorted(chain))
            need(key not in seen, f"two concave partitions of {n} give the same chain")
            seen[key] = lam
            need(partition_of(chain) == lam, f"chain of {lam} does not give it back")
            need(colength_by_formula(chain, rows) == n, f"Lemma 1 colength at {lam}")
        need(len(found[n]) == len(seen), f"n = {n}: {len(found[n])} multisets, {len(seen)} concave partitions")
        for chain in found[n]:
            lam = partition_of(chain)
            need(sum(lam) == n and concave_by_hull(lam) and tuple(sorted(chain_of(lam))) == tuple(sorted(chain)), f"multiset {chain}")


def lemma_area(change: str = "") -> None:
    factor = Fraction(1) if change == "area factor" else Fraction(1, 2)
    rng = random.Random(20261227)
    for _ in range(2500):
        chain = random_chain(rng, 6, 9)
        lattice = sum(points_below(chain))
        half = half_integral_x_squared(chain, factor)
        need(area_under(chain) == half, f"Lemma 1' area identity, {chain}")
        need(lattice == half + sum(Fraction(u + v - 1, 2) for u, v in chain), f"Lemma 1' colength, {chain}")
        need(area_under(chain) <= lattice, f"Lemma 2, {chain}")
        need(lattice == colength_by_formula(chain), f"Lemma 1 on a random chain, {chain}")


def lemma4(change: str = "") -> None:
    counts = []
    for n in range(SMALL + 1):
        good = [lam for lam in partitions(n, n) if concave_by_hull(lam)]
        counts.append(len(good))
        for lam in good:
            if not lam:
                continue
            bigger = (lam[0] + 1, *lam[1:]) if change != "second part" else (lam[0], lam[1] + 1 if len(lam) > 1 else 1, *lam[2:])
            ok = all(a >= b for a, b in zip(bigger, bigger[1:])) and concave_by_hull(bigger)
            need(ok, f"Lemma 4 at {lam}")
    for n in range(SMALL + 1):
        factor = n + 1 if change != "no factor" else 1
        need(sum(counts[: n + 1]) <= factor * counts[n], f"N(n) <= (n + 1) pc(n) at n = {n}")
        if n:
            need(counts[n - 1] <= counts[n], f"pc monotone at n = {n}")


# ---- B1: the linearisation and Rankin's bound ----------------------------------------------------------------------


def step_integral(xi: list[tuple[Fraction, Fraction]], r: Fraction) -> Fraction:
    """Integral over [0, r] of the step function equal to value on [left end, right end) pieces listed as (right end, value)."""
    total, prev = Fraction(0), Fraction(0)
    for right, value in xi:
        if prev >= r:
            break
        total += value * (min(right, r) - prev)
        prev = right
    return total


def b1(change: str = "") -> None:
    rng = random.Random(7)
    sign = 1 if change == "plus" else -1
    for _ in range(1500):
        chain = random_chain(rng, 5, 7)
        cuts = sorted({Fraction(rng.randint(1, 40), rng.randint(1, 8)) for _ in range(rng.randint(1, 5))})
        xi = [(c, Fraction(rng.randint(0, 30), rng.randint(1, 3))) for c in cuts]
        sq = sum(value * value * (right - left) for (right, value), left in zip(xi, [Fraction(0)] + [c for c, _ in xi]))
        cost = sum(u * step_integral(xi, Fraction(v, u)) + Fraction(u + v - 1, 2) for u, v in chain)
        lattice = sum(points_below(chain))
        need(lattice >= cost + sign * Fraction(sq, 2), f"B1 linearisation, {chain}, {xi}")
        # with Xi = X_C the inequality is an equality
        slopes = sorted({Fraction(v, u) for u, v in chain})
        own = [(r, Fraction(sum(u for u, v in chain if Fraction(v, u) >= r))) for r in slopes]
        own_sq = sum(value * value * (right - left) for (right, value), left in zip(own, [Fraction(0)] + slopes))
        own_cost = sum(u * step_integral(own, Fraction(v, u)) + Fraction(u + v - 1, 2) for u, v in chain)
        need(lattice == own_cost - Fraction(own_sq, 2), f"B1 equality at Xi = X_C, {chain}")
    # Rankin with Xi = 0 and x = y^2: N(n) <= x^(-n) prod_a (1 - y^(u + v - 1))^(-1); dropping factors (each >= 1) only
    # makes the right side smaller, so the product is taken over the vectors with u + v - 1 <= 2n.
    counts = [len(found) for found in multisets(SMALL).values()]
    for y in (Fraction(1, 2), Fraction(4, 5), Fraction(19, 20)):
        for n in range(SMALL + 1):
            bound = Fraction(1, (y * y) ** n) if change != "no tilt" else Fraction(1)
            for u, v in primitive(2 * n + 1):
                if u + v - 1 <= 2 * n:
                    bound = Fraction(bound, 1 - y ** (u + v - 1))
            need(sum(counts[: n + 1]) <= bound, f"Rankin's bound at n = {n}, y = {y}")


# ---- B2: the costs of the hyperbola Xi at rational square parameters ----------------------------------------------


def b2(change: str = "") -> None:
    # c = d^6 so that c^(1/3) = d^2; T a free rational >= 1; s0 = c^(-1/3) T^(-2), s1 = c^(1/3) T^2, both squares.
    for d in (2, 3, 5):
        for t in (Fraction(1), Fraction(3, 2), Fraction(4)):
            root_c = d**3
            cube = d * d  # c^(1/3)
            s0, s1 = Fraction(1, cube * t * t), cube * t * t
            rs0, rs1 = Fraction(1, d * t), d * t  # square roots
            for p in range(1, 9):
                for q in range(1, 9):
                    if gcd(p, q) != 1:
                        continue
                    u, v = q * q, p * p  # r = v / u = (p / q)^2, so sqrt(r) = p / q
                    r, rr = Fraction(v, u), Fraction(p, q)
                    # u * integral_0^r Xi, Xi = sqrt(c / s0) on [0, s0], sqrt(c / s) on (s0, s1], 0 beyond; the integral of
                    # sqrt(c / s) from a to b is 2 sqrt(c) (sqrt(b) - sqrt(a)).
                    if r <= s0:
                        cost = u * r * Fraction(root_c, rs0)
                        need(cost == v * cube * cube * t, f"flat cost at r = {r}")
                    elif r <= s1:
                        cost = u * (s0 * Fraction(root_c, rs0) + 2 * root_c * (rr - rs0))
                        root_p = root_c * p * q  # sqrt(c u v)
                        half = Fraction(1, 2) if change != "middle factor" else Fraction(1)
                        need(cost == 2 * root_p * (1 - half * Fraction(rs0, rr)), f"middle cost at r = {r}")
                        need(cost >= root_p, f"middle cost >= sqrt(cP) at r = {r}")
                        if r * cube >= 1:
                            need(cost >= 2 * root_p * (1 - Fraction(1, 2 * t)), f"middle cost, r >= c^(-1/3), r = {r}")
                    else:
                        cost = u * (s0 * Fraction(root_c, rs0) + 2 * root_c * (rs1 - rs0))
                        need(cost >= 2 * u * root_c * (rs1 - rs0), f"steep cost at r = {r}")
                        if cube * t * t >= 2:
                            need(cost >= u * cube * cube * t, f"steep cost >= u c^(2/3) T at r = {r}")
            need(Fraction(root_c, rs0) == cube * cube * t, "sqrt(c / s0) = c^(2/3) T")
    # The divisor-type count: primitive (u, v) with u v = P number 2^omega(P), and D(x) = sum_{d <= x} mu(d)^2 floor(x / d).
    top = 2000
    count = [0] * (top + 1)
    for u in range(1, top + 1):
        for v in range(1, top // u + 1):
            if gcd(u, v) == 1:
                count[u * v] += 1
    omega, square_free = [0] * (top + 1), [True] * (top + 1)
    for p in range(2, top + 1):
        if omega[p] == 0:  # no smaller prime divides p, so p is prime
            for m in range(p, top + 1, p):
                omega[m] += 1
            for m in range(p * p, top + 1, p * p):
                square_free[m] = False
    divisors = [0] * (top + 1)
    for a in range(1, top + 1):
        for m in range(a, top + 1, a):
            divisors[m] += 1
    running, harmonic = 0, Fraction(0)
    for x in range(1, top + 1):
        expected = divisors[x] if change == "divisor count" else 2 ** omega[x]
        need(count[x] == expected, f"primitive pairs with uv = {x}")
        running += count[x]
        if square_free[x]:
            harmonic += Fraction(1, x)
        need(running == sum(x // d for d in range(1, x + 1) if square_free[d]), f"D({x}) by mu^2 * 1")
        need(running <= x * harmonic, f"D({x}) <= x sum mu^2(d) / d")


# ---- B3: coprime counts, the colength of the block family, the tilt -------------------------------------------------


def phi(u: int) -> int:
    return sum(1 for v in range(1, u + 1) if gcd(u, v) == 1)


def omega_of(u: int) -> int:
    k, p = 0, 2
    while p * p <= u:
        if u % p == 0:
            k += 1
            while u % p == 0:
                u //= p
        p += 1
    return k + (u > 1)


def b3(change: str = "") -> None:
    # b(u) = #{v : gcd(u, v) = 1, s u < v <= q s u} = eta s phi(u) + theta 2^omega(u), |theta| <= 1.
    for s in (Fraction(1, 7), Fraction(2, 3), Fraction(5, 2), Fraction(31, 4)):
        for q in (Fraction(11, 10), Fraction(3, 2), Fraction(2)):
            for u in range(1, 400):
                b = sum(1 for v in range(1, int(q * s * u) + 2) if s * u < v <= q * s * u and gcd(u, v) == 1)
                error = 1 if change == "error 1" else 2 ** omega_of(u)
                need(abs(b - (q - 1) * s * phi(u)) <= error, f"b(u) at u = {u}, s = {s}, q = {q}")
                need(b <= (q - 1) * s * u + 2 ** omega_of(u), f"b(u) <= eta s u + 2^omega, u = {u}")
    # The family F at rational parameters: c = d^2, s_j = s0 q^j with s0 and q squares, so that every budget is rational.
    rng = random.Random(11)
    for d, s0, q, blocks in ((40, Fraction(1, 4), Fraction(25, 16), 4), (60, Fraction(1, 9), Fraction(9, 4), 3), (30, Fraction(1), Fraction(16, 9), 3)):
        rs0, rq = _root(s0), _root(q)
        eta = q - 1
        s = [s0 * q**j for j in range(blocks + 1)]
        rs = [rs0 * rq**j for j in range(blocks + 1)]
        mu = [Fraction(d, rs[j]) - Fraction(d, rs[j + 1]) for j in range(blocks)]
        need(all(sum(mu[i:]) <= Fraction(d, rs[i]) for i in range(blocks)), "telescoping budgets")
        vecs = [[(u, v) for u in range(1, int(mu[j]) + 1) for v in range(1, int(s[j + 1] * u) + 2)
                 if gcd(u, v) == 1 and s[j] < Fraction(v, u) <= s[j + 1]] for j in range(blocks)]
        area_bound = Fraction(d * d, 2) * (1 + blocks * eta) if change != "no log term" else Fraction(d * d, 2)
        edge_bound = Fraction(sum((1 + s[j + 1]) * mu[j] for j in range(blocks)), 2)
        need(edge_bound <= Fraction(Fraction(d, rs0) + q * d * rs[blocks], 2), "perimeter bound")
        for _ in range(60):
            chain: Chain = []
            for j in range(blocks):
                spent = 0
                for _ in range(200):
                    u, v = rng.choice(vecs[j])
                    if spent + u <= mu[j]:
                        chain.append((u, v))
                        spent += u
            # X(s) <= sqrt(c / s_i) on (s_i, s_{i+1}], <= sqrt(c / s0) below s0
            for i in range(blocks):
                x = sum(u for u, v in chain if Fraction(v, u) > s[i])
                need(x <= Fraction(d, rs[i]), f"X bound on block {i}")
            area = area_under(chain)
            need(area == half_integral_x_squared(chain), "area identity on the family")
            need(area <= area_bound, f"area bound, d = {d}")
            edges = sum(Fraction(u + v - 1, 2) for u, v in chain)
            need(edges <= edge_bound, "perimeter of the family")
            need(sum(points_below(chain)) <= area_bound + edge_bound, f"colength bound n(k) <= n*, d = {d}")
    # The tilt: with x = e^(-t) in (0, 1), #{k : S(k) <= mu} >= x^(-mu') sum_{mu' <= S(k) <= mu} x^S(k).
    for b in ([0, 1, 2, 1, 3, 2, 4], [0, 3, 0, 5, 2, 7, 1, 6]):
        top = 30
        ways = [1] + [0] * top  # multisets of block vectors by S: prod_u (1 - z^u)^(-b(u))
        for u, copies in enumerate(b):
            for _ in range(copies if u else 0):
                for m in range(u, top + 1):
                    ways[m] += ways[m - u]
        for x in (Fraction(1, 2), Fraction(9, 10)):
            for budget in range(1, top + 1):
                for low in range(budget + 1):
                    weight = sum(ways[m] * x**m for m in range(low, budget + 1))
                    shift = Fraction(1, x**low) if change != "wrong tilt" else Fraction(1, x**budget)
                    need(sum(ways[: budget + 1]) >= shift * weight, f"tilt at mu = {budget}, mu' = {low}")


def _root(r: Fraction) -> Fraction:
    p, q = r.numerator, r.denominator
    a, b = _isqrt(p), _isqrt(q)
    need(a * a == p and b * b == q, f"{r} is not a square")
    return Fraction(a, b)


def _isqrt(n: int) -> int:
    x = 0
    while (x + 1) * (x + 1) <= n:
        x += 1
    return x


SECTIONS = {
    "Lemma 1 and the column sum": (lemma1, ["column sum"]),
    "Lemma 1' and Lemma 2": (lemma_area, ["area factor"]),
    "Lemma 4": (lemma4, ["second part", "no factor"]),
    "B1": (b1, ["plus", "no tilt"]),
    "B2": (b2, ["middle factor", "divisor count"]),
    "B3": (b3, ["error 1", "no log term", "wrong tilt"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
