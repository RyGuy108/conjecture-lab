"""Reviewer's own checks for problems/rational_gap_measures (PROOF.md at commit 64d49346).

Run:  uv run --no-sync python rational_gap_measures_fable_own.py [path/to/result.json]

Nothing is imported from problems/. result.json, if given, is read as data only.

Part A is exact (whole numbers and fractions). Part B uses floating point numbers and is evidence, not proof.
In part B the equilibrium measure of a finite union of intervals is computed in a way that differs from the
author's check_lemmas.py: the density is |q(x)| / (pi sqrt|R(x)|), R = product of (x - end point), where the
polynomial q is fixed by "the integral of q / sqrt(R) over every gap is 0" and total mass 1. That this measure
is the equilibrium measure is then tested from the definition (its logarithmic potential is the same constant
at points of the set, and it is a probability measure on the set).

Every part also runs deliberately wrong variants; each of them must be noticed.
The program prints the number of checks and exits with 1 on any failure.
"""

from __future__ import annotations

import cmath
import json
import math
import sys
import time
from fractions import Fraction as Fr

import numpy as np

CHECKS = 0


class Fail(Exception):
    pass


def ok(condition: bool, message: str) -> None:
    global CHECKS
    CHECKS += 1
    if not condition:
        raise Fail(message)


def near(x: float, y: float, tol: float = 1e-8) -> bool:
    return abs(x - y) <= tol


def must_fail(name: str, function, *args) -> None:
    """A wrong variant: the function must raise Fail."""
    global CHECKS
    before = CHECKS
    try:
        function(*args)
    except Fail:
        CHECKS = before + 1
        return
    raise Fail(f"the wrong variant '{name}' was not noticed")


# ----------------------------------------------------------------------------------------------------------
# Part A. Exact arithmetic.
# ----------------------------------------------------------------------------------------------------------


def is_power_of_third(x: Fr) -> bool:
    """x = 3^-m for a whole number m >= 1."""
    if x.numerator != 1 or x.denominator == 1:
        return False
    d = x.denominator
    while d % 3 == 0:
        d //= 3
    return d == 1


def a1_mirror_points(largest: int, base: int = 3, expect_none: bool = True) -> None:
    """Last step of Theorem 1 (a). P = {base^-k : k >= 1}. For a degree N >= 2 and every k with base^k > N the point
    x = base^-k is in (0, 1/N), and its mirror image 2/N - x must lie in (1/N, 2/N). The proof needs: the mirror images
    cannot all be in P. Checked here: (i) they are in (1/N, 2/N) and pairwise different; (ii) P has only finitely
    many points above 1/N, counted exactly; (iii) stronger than the proof needs: for base 3 NO mirror image is in P."""
    for n in range(2, largest + 1):
        k0 = 1
        while base**k0 <= n:
            k0 += 1
        above = [m for m in range(1, k0 + 1) if Fr(1, base**m) > Fr(1, n)]  # points of P above 1/N
        ok(above == list(range(1, len(above) + 1)) and all(base**m < n for m in above) and base ** (len(above) + 1) >= n and len(above) < k0,
           f"N={n}: count of P above 1/N")
        mirrors = []
        hits = 0
        for k in range(k0, k0 + 12):
            x = Fr(1, base**k)
            ok(0 < x < Fr(1, n), f"N={n}, k={k}: x not in (0, 1/N)")
            mirror = Fr(2, n) - x
            ok(Fr(1, n) < mirror < Fr(2, n) and mirror != x, f"N={n}, k={k}: mirror not in (1/N, 2/N)")
            mirrors.append(mirror)
            d = mirror.denominator
            while d % base == 0:
                d //= base
            if mirror.numerator == 1 and mirror.denominator > 1 and d == 1:
                hits += 1
        ok(len(set(mirrors)) == len(mirrors), f"N={n}: mirror points repeat")
        ok(hits <= len(above), f"N={n}: more mirror points in P than P has above 1/N")  # what the proof uses
        ok(hits < len(mirrors), f"N={n}: every mirror point tried is in P")  # the contradiction
        if expect_none:
            ok(hits == 0, f"N={n}: a mirror point is in P")


def a1_wrong_dyadic_all() -> None:
    """Wrong variant: for P = all dyadic rationals in (0, 1) and N = 2 the mirror of a point of P in (0, 1/2) is again in P, so the
    argument 'some mirror point is not a position' must NOT work there. (Such sets can be polynomial inverse images.)"""
    hits = 0
    total = 0
    for k in range(2, 12):
        for a in range(1, 2 ** (k - 1), 2):
            x = Fr(a, 2**k)
            mirror = 1 - x
            total += 1
            d = mirror.denominator
            if 0 < mirror < 1 and d & (d - 1) == 0:
                hits += 1
    ok(hits < total, "for the dyadic rationals every mirror point is a position, so there is no contradiction")


def a1_record(path: str) -> None:
    """The recorded exponents are the least k with 3^k > N, for N = 2, 3, ... (data only)."""
    record = json.loads(open(path).read())
    exps = record["exponents"]
    ok(len(exps) == 1999, "the record does not go from N = 2 to 2000")
    for n, k in enumerate(exps, 2):
        ok(type(k) is int and 3**k > n and 3 ** (k - 1) <= n, f"record: N={n}, k={k}")
        ok(not is_power_of_third(Fr(2, n) - Fr(1, 3**k)), f"record: N={n}: mirror point in P")


def a1_general_lemma(limit: int) -> None:
    """2/N = 3^-k + 3^-m with whole numbers k, m >= 1 forces k = m and N = 3^k. Brute force over k, m <= limit."""
    for k in range(1, limit + 1):
        for m in range(1, limit + 1):
            total = Fr(1, 3**k) + Fr(1, 3**m)
            n = 2 / total
            if n.denominator == 1:
                ok(k == m and n == 3**k, f"2/N = 3^-{k} + 3^-{m} with N = {n}")
            else:
                ok(True, "")


def poly_at(coeffs_low_first: list[Fr], x: Fr) -> Fr:
    out = Fr(0)
    for a in reversed(coeffs_low_first):
        out = out * x + a
    return out


T4 = [Fr(4, 3), Fr(0), Fr(-6), Fr(-4, 3), Fr(2)]  # 2 z^4 - (4/3) z^3 - 6 z^2 + 4/3, lowest degree first


def isolate(coeffs: list[Fr], level: int, low: Fr, high: Fr, width: Fr) -> tuple[Fr, Fr]:
    a = poly_at(coeffs, low) - level
    b = poly_at(coeffs, high) - level
    ok(a * b < 0, "no change of sign")
    while high - low > width:
        mid = (low + high) / 2
        c = poly_at(coeffs, mid) - level
        if c == 0:
            return mid, mid
        if (c > 0) == (a > 0):
            low = mid
        else:
            high = mid
    return low, high


def a2_four_intervals(coeffs: list[Fr], record_path: str | None, expect_asymmetric: bool = True) -> None:
    """T is admissible, T^(-1)[-1, 1] is four disjoint real intervals, and the set has no centre of symmetry."""
    deriv = [coeffs[i] * i for i in range(1, 5)]
    crit = [Fr(-1), Fr(0), Fr(3, 2)]
    for y in crit:
        ok(poly_at(deriv, y) == 0, f"{y} is not a critical point")
    ok(deriv[3] == 8 and coeffs[4] == 2, "leading coefficients")  # T' = 8 (z + 1) z (z - 3/2): no other critical point
    values = [poly_at(coeffs, y) for y in crit]
    ok(values[0] <= -1 and values[1] >= 1 and values[2] <= -1, f"critical values {values} not outside (-1, 1)")
    # T falls on (-inf, -1), rises on (-1, 0), falls on (0, 3/2), rises on (3/2, inf): one solution of T = 1 and one of T = -1 on each.
    cuts = [Fr(-10), *crit, Fr(10)]
    ok(poly_at(coeffs, cuts[0]) > 1 and poly_at(coeffs, cuts[4]) > 1, "T at the outer cuts")
    width = Fr(1, 2**40)
    roots = []
    for i in range(4):
        pair = []
        for level in (1, -1):
            if poly_at(coeffs, cuts[i]) == level or poly_at(coeffs, cuts[i + 1]) == level:
                raise Fail("a critical value is exactly +-1")
            pair.append(isolate(coeffs, level, cuts[i], cuts[i + 1], width))
        roots += sorted(pair)
    roots.sort()
    ok(all(roots[i][1] < roots[i + 1][0] for i in range(7)), "the 8 end points are not separated")
    # 8 different real solutions of T^2 = 1, which has degree 8: these are all, and every value in [-1, 1] has 4 real preimages.
    outer = (roots[0][0] + roots[7][0], roots[0][1] + roots[7][1])
    inner = (roots[1][0] + roots[6][0], roots[1][1] + roots[6][1])
    apart = outer[1] < inner[0] or inner[1] < outer[0]
    if expect_asymmetric:
        ok(apart, "the set may have a centre of symmetry")
    if record_path:
        record = json.loads(open(record_path).read())
        ok([Fr(a, b) for a, b in record["polynomial"]] == coeffs, "the record holds another polynomial")
        for (lo, hi), box in zip(roots, record["ends"], strict=True):
            blo, bhi = Fr(*box[0]), Fr(*box[1])
            ok(lo <= bhi and blo <= hi and bhi - blo <= Fr(1, 2**20), "a recorded interval misses my end point")


def a2_wrong_symmetric() -> None:
    """Wrong variant: an even polynomial, whose set is symmetric. 'No centre of symmetry' must fail."""
    even = [Fr(4, 3), Fr(0), Fr(-6), Fr(0), Fr(2)]  # T(0) = 4/3, T(1) = -8/3, increasing to the right of sqrt(3/2)
    width = Fr(1, 2**40)
    last = isolate(even, 1, Fr(3, 2), Fr(10), width)  # the largest end point; the smallest is its negative
    seventh = isolate(even, -1, Fr(3, 2), Fr(10), width)  # the seventh end point; the second is its negative
    outer = (last[0] - last[1], last[1] - last[0])
    inner = (seventh[0] - seventh[1], seventh[1] - seventh[0])
    ok(outer[1] < inner[0] or inner[1] < outer[0], "the set may have a centre of symmetry")


def a3_logderivative_identity() -> None:
    """For p = product of (y - x_i): p'' p - p'^2 = -p^2 * sum (y - x_i)^-2. (Lemma 3 (a) uses this at p'(y) = 0.)"""
    rng = np.random.default_rng(7)
    for _ in range(40):
        deg = int(rng.integers(2, 7))
        xs = [Fr(int(rng.integers(-9, 10)), int(rng.integers(1, 6))) for _ in range(deg)]
        y = Fr(int(rng.integers(-50, 50)), 7) + Fr(1, 1013)
        p = [Fr(1)]
        for x in xs:  # multiply by (z - x), lowest degree first
            p = [Fr(0), *p]
            for i in range(len(p) - 1):
                p[i] -= x * p[i + 1]
        d1 = [p[i] * i for i in range(1, len(p))]
        d2 = [d1[i] * i for i in range(1, len(d1))]
        lhs = poly_at(d2, y) * poly_at(p, y) - poly_at(d1, y) ** 2
        rhs = -poly_at(p, y) ** 2 * sum(1 / (y - x) ** 2 for x in xs)
        ok(lhs == rhs, "identity for p''p - p'^2")


def a4_fold_bookkeeping(wrong: bool = False) -> None:
    """Lemma 5, 'The polynomial': reflecting x -> 2j/d - x for j = 1, 2, ..., i-1 in turn carries s/d to (i-1+s)/d for odd i and to
    (i-s)/d for even i, and d times this is 2m+s resp. 2m-s with a whole number m (the slits of W)."""
    for d in range(2, 11):
        for s in (Fr(1, 2), Fr(1, 3), Fr(2, 7), Fr(5, 6), Fr(1, 97), Fr(96, 97)):
            x = s / d
            for i in range(1, d + 1):
                ok(Fr(i - 1, d) < x < Fr(i, d), "x not in the i-th interval")
                expected = Fr(i - 1 + s) / d if i % 2 == 1 else Fr(i - s) / d
                if wrong:
                    expected = Fr(i - 1 + s) / d
                ok(x == expected, f"d={d}, i={i}, s={s}")
                m2 = d * x - s if i % 2 == 1 else d * x + s
                ok(m2.denominator == 1 and m2 % 2 == 0 and m2 == (i - 1 if i % 2 else i), "slit of W")
                if i < d:
                    x = Fr(2 * i, d) - x


def pull_back(h_inner: dict[Fr, Fr], n: int, between: list[Fr], rises_first: bool) -> dict[Fr, Fr]:
    """The height function of r^(-1)(L) from that of L, by Lemma 3 (b) and (c) only."""
    out: dict[Fr, Fr] = {}
    for i in range(1, n + 1):
        rises = rises_first == (i % 2 == 1)
        for s, v in h_inner.items():
            x = (Fr(i - 1) + s) / n if rises else (Fr(i) - s) / n
            out[x] = v / n
    for i in range(1, n):
        if between[i - 1] > 0:
            out[Fr(i, n)] = between[i - 1]
    return out


def mirror_rule(h: dict[Fr, Fr], n: int, wrong_centre: bool = False) -> None:
    """(R): h(2j/n - x) = h(x) for 1 <= j < n and (j-1)/n < x < j/n. Checked from both sides, for all points where h > 0."""
    for x, v in h.items():
        scaled = x * n
        if scaled.denominator == 1:
            continue
        j = math.floor(scaled) + 1  # (j-1)/n < x < j/n
        centre = Fr(2 * j - 1, 2 * n) if wrong_centre else Fr(j, n)
        if 1 <= j < n:
            ok(h.get(2 * centre - x, Fr(0)) == v, f"(R) for n={n} at x={x}")
        if 2 <= j <= n:  # x is in the right half of a pair: its mirror image at (j-1)/n lies in the interval to the left
            centre = Fr(2 * j - 3, 2 * n) if wrong_centre else Fr(j - 1, n)
            ok(h.get(2 * centre - x, Fr(0)) == v, f"(R) backwards for n={n} at x={x}")


def a5_chain(degrees: tuple[int, ...], test_degrees: tuple[int, ...] | None = None, spoil: bool = False, wrong_centre: bool = False) -> None:
    """Theorem 2 bookkeeping. Build the height function of K = F_n^(-1)(K_n) step by step with Lemma 3 (c), one polynomial at a time,
    and test (R_m) for the products N_m; then test the hypothesis of Lemma 5 for h_(m-1) and d_m, and h_m(s) = d_m h_(m-1)(s/d_m)."""
    rng = np.random.default_rng(11)
    top = {Fr(1, 5): Fr(7), Fr(2, 3): Fr(1), Fr(10, 11): Fr(3, 4)}
    sets = [top]
    for d in reversed(degrees):
        between = [Fr(int(rng.integers(0, 4)), 3) for _ in range(d - 1)]
        sets.append(pull_back(sets[-1], d, between, True))
    sets.reverse()  # sets[m] is the height function of K_m, sets[0] that of K
    h = dict(sets[0])
    if spoil:
        x = max(h)
        h[x] = h[x] + 1
    ok(all(0 < x < 1 and v > 0 for x, v in h.items()), "positions in (0, 1)")
    products = []
    n = 1
    for d in test_degrees or degrees:
        n *= d
        products.append(n)
    for n in products:
        mirror_rule(h, n, wrong_centre)
    if test_degrees is None and not spoil and not wrong_centre:
        n = 1
        for m, d in enumerate(degrees, 1):
            n_before, n = n, n * d
            h_m = {x * n: v * n for x, v in h.items() if x * n < 1}
            ok(h_m == sets[m], f"h_{m} is not the height function of K_{m}")
            h_before = {x * n_before: v * n_before for x, v in h.items() if x * n_before < 1}
            mirror_rule(h_before, d)  # hypothesis of Lemma 5 for K_(m-1) and d_m
            ok(h_m == {s * d: v * d for s, v in h_before.items() if s * d < 1}, "h_m(s) = d_m h_(m-1)(s/d_m)")


def part_a(record_path: str | None) -> None:
    a1_mirror_points(3000)
    a1_mirror_points(300, base=2, expect_none=False)
    must_fail("dyadic positions give no contradiction", a1_wrong_dyadic_all)
    a1_general_lemma(40)
    if record_path:
        a1_record(record_path)
    a2_four_intervals(T4, record_path)
    must_fail("an even polynomial has a symmetric set", a2_wrong_symmetric)
    must_fail("critical value inside (-1, 1)", a2_four_intervals, [Fr(1, 2), Fr(0), Fr(-6), Fr(-4, 3), Fr(2)], None)
    a3_logderivative_identity()
    a4_fold_bookkeeping()
    must_fail("fold formula without the even case", a4_fold_bookkeeping, True)
    for degrees in ((2, 3, 2), (3, 2), (2, 2, 2, 2), (5, 2, 3)):
        a5_chain(degrees)
    must_fail("degrees in the wrong order", a5_chain, (2, 3, 2), (3, 2, 2))
    must_fail("one height changed", a5_chain, (2, 3, 2), None, True)
    must_fail("mirror at the middle of the interval", a5_chain, (2, 3, 2), None, False, True)


# ----------------------------------------------------------------------------------------------------------
# Part B. Floating point.
# ----------------------------------------------------------------------------------------------------------

GC = 120
CHEB = np.cos((2 * np.arange(1, GC + 1) - 1) * np.pi / (2 * GC))
GLX, GLW = np.polynomial.legendre.leggauss(80)


class Bands:
    """A finite union of intervals and its equilibrium measure |q| / (pi sqrt|R|)."""

    def __init__(self, ends: list[float]) -> None:
        e = np.array(sorted(float(x) for x in ends))
        ok(len(e) % 2 == 0 and bool(np.all(np.diff(e) > 1e-9)), "end points must be different")
        self.e = e
        self.n = len(e) // 2
        self.lo, self.hi = float(e[0]), float(e[-1])
        n = self.n
        if n > 1:
            matrix = np.zeros((n - 1, n))
            for k in range(n - 1):
                a, b = e[2 * k + 1], e[2 * k + 2]
                x = (a + b) / 2 + (b - a) / 2 * CHEB
                w = 1 / np.sqrt(np.abs(self._rest(x, (2 * k + 1, 2 * k + 2))))
                matrix[k] = (self._basis(x) * w).sum(axis=1) * np.pi / GC
            c = np.linalg.svd(matrix)[2][-1]
        else:
            c = np.array([1.0])
        self.c = c
        if self._q(np.array([self.hi + 1.0]))[0] < 0:
            self.c = -self.c
        raw = np.array([self._band_sum(k, lambda x: np.ones_like(x)) for k in range(n)])
        self.c = self.c / raw.sum()
        self.masses = raw / raw.sum()
        # the zero of q in each gap, and the height of the gap from both sides
        self.crit: list[float] = []
        self.heights: list[float] = []
        for k in range(n - 1):
            a, b = float(e[2 * k + 1]), float(e[2 * k + 2])
            c0 = self._zero(a, b)
            left = self._one_sided(a, c0, 2 * k + 1)
            right = self._one_sided(b, c0, 2 * k + 2)
            ok(near(left, right, 1e-9 * max(1.0, left)), f"g does not return to 0 across a gap: {left} and {right}")
            self.crit.append(c0)
            self.heights.append((left + right) / 2)
        x0 = self.hi + 1.0
        self.logcap = self._potential(x0) - self._one_sided(self.hi, x0, 2 * n - 1)

    def _t(self, x: np.ndarray) -> np.ndarray:
        return (2 * x - self.lo - self.hi) / (self.hi - self.lo)

    def _basis(self, x: np.ndarray) -> np.ndarray:
        t = self._t(x)
        rows = [np.ones_like(t), t]
        for _ in range(2, self.n):
            rows.append(2 * t * rows[-1] - rows[-2])
        return np.array(rows[: self.n])

    def _q(self, x: np.ndarray) -> np.ndarray:
        return self.c @ self._basis(np.asarray(x, dtype=float))

    def _rest(self, x: np.ndarray, skip: tuple[int, ...]) -> np.ndarray:
        out = np.ones_like(x)
        for i, end in enumerate(self.e):
            if i not in skip:
                out = out * (x - end)
        return out

    def _band_sum(self, k: int, f) -> float:
        """(1/pi) * integral over band k of f(x) |q(x)| / sqrt|R(x)| dx."""
        a, b = self.e[2 * k], self.e[2 * k + 1]
        x = (a + b) / 2 + (b - a) / 2 * CHEB
        return float(np.sum(f(x) * np.abs(self._q(x)) / np.sqrt(np.abs(self._rest(x, (2 * k, 2 * k + 1))))) / GC)

    def _zero(self, a: float, b: float) -> float:
        lo, hi = a, b
        flo, fhi = self._q(np.array([lo]))[0], self._q(np.array([hi]))[0]
        ok(flo * fhi < 0, "q has no change of sign on a gap")
        for _ in range(200):
            mid = (lo + hi) / 2
            fm = self._q(np.array([mid]))[0]
            if (fm > 0) == (flo > 0):
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def _one_sided(self, end: float, x1: float, index: int) -> float:
        """|integral from the end point to x1 of q / sqrt(R)|, with x = end +- t^2."""
        sign = 1.0 if x1 > end else -1.0
        top = math.sqrt(abs(x1 - end))
        t = top * (GLX + 1) / 2
        x = end + sign * t * t
        values = 2 * np.abs(self._q(x)) / np.sqrt(np.abs(self._rest(x, (index,))))
        return float(np.sum(values * GLW) * top / 2)

    def _potential(self, z: complex) -> float:
        return sum(self._band_sum(k, lambda x: np.log(np.abs(z - x))) for k in range(self.n))

    def green(self, z: complex) -> float:
        """g(z) for z not on (or very near) a band."""
        return self._potential(z) - self.logcap

    def positions(self) -> list[float]:
        return [float(v) for v in np.cumsum(self.masses)[:-1]]

    def leading(self) -> float:
        """The leading coefficient of q as a polynomial in x; potential theory says it is 1."""
        n = self.n
        if n == 1:
            return float(self.c[0])
        return float(self.c[-1] * 2 ** (n - 2) * (2 / (self.hi - self.lo)) ** (n - 1))

    def mass_between(self, u: float, v: float) -> float:
        return float(sum(m for k, m in enumerate(self.masses) if u - 1e-9 <= self.e[2 * k] and self.e[2 * k + 1] <= v + 1e-9))


def b0_machinery() -> None:
    """The machinery against closed forms and against the definition."""
    one = Bands([-1.0, 1.0])
    ok(near(one.logcap, math.log(0.5), 1e-10), "capacity of [-1, 1]")
    for z in (0.3 + 0.8j, -1.7 + 0j, 2 - 1j, 0.1 + 0.2j):
        ok(near(one.green(z), math.log(abs(z + cmath.sqrt(z - 1) * cmath.sqrt(z + 1))), 1e-9), "g of [-1, 1]")
    two = Bands([-1.0, -0.3, 0.3, 1.0])
    ok(near(two.positions()[0], 0.5, 1e-12), "symmetric set")
    ok(near(two.heights[0], 0.5 * math.acosh((1 + 0.09) / (1 - 0.09)), 1e-10), "height for two symmetric intervals")
    rng = np.random.default_rng(3)
    for n in (1, 2, 3, 4, 5, 6):
        ends = np.sort(rng.uniform(-3, 3, 2 * n)) + 0.2 * np.arange(2 * n)
        s = Bands(list(ends))
        ok(near(s.leading(), 1.0, 1e-8), f"q is not monic: {s.leading()}")
        ok(near(float(sum(s.masses)), 1.0, 1e-12) and min(s.masses) > 0, "masses")
        pos = s.positions()
        ok(all(0 < x < 1 for x in pos) and all(x < y for x, y in zip(pos, pos[1:])), "Lemma 1 (a): positions")
        # Lemma 1 (a): one critical point of g per gap; the potential is the same at the tips of all gaps minus the heights
        for k, (c0, h) in enumerate(zip(s.crit, s.heights)):
            ok(h > 0, "height")
            ok(near(s.green(c0), h, 1e-8), f"Frostman: the potential differs between bands ({s.green(c0)} and {h})")
            a, b = s.e[2 * k + 1], s.e[2 * k + 2]
            xs = np.linspace(a, b, 9)[1:-1]
            gs = [s.green(x) for x in xs]
            ok(all(g > 0 for g in gs) and all(gs[i + 1] - 2 * gs[i] + gs[i - 1] < 0 for i in range(1, len(gs) - 1)), "g concave on a gap")
        z = 1e5 * (1 + 1j)
        ok(near(s.green(z) - math.log(abs(z)), -s.logcap, 1e-4), "g = log|z| - log cap + o(1)")
    # from the definition, with mpmath: the potential at points INSIDE the bands is the constant log cap
    import mpmath as mp

    mp.mp.dps = 20
    s = Bands([-1.0, -0.55, -0.1, 0.35, 0.6, 1.0])
    coefficients = [mp.mpf(float(v)) for v in s.c]
    ends = [mp.mpf(float(v)) for v in s.e]

    def density(t):
        u = (2 * t - ends[0] - ends[-1]) / (ends[-1] - ends[0])
        basis = [mp.mpf(1), u, 2 * u * u - 1]
        q = sum(c * b for c, b in zip(coefficients, basis))
        r = mp.mpf(1)
        for end in ends:
            r *= t - end
        return abs(q) / (mp.pi * mp.sqrt(abs(r)))

    def potential(x):
        total = mp.mpf(0)
        for k in range(3):
            a, b = ends[2 * k], ends[2 * k + 1]
            pts = [a, x, b] if a < x < b else [a, b]
            total += mp.quad(lambda t: mp.log(abs(x - t)) * density(t), pts)
        return total

    for x in (-0.8, -0.6, 0.0, 0.3, 0.75, 0.97):
        ok(near(float(potential(mp.mpf(x))), s.logcap, 1e-9), f"the potential at {x} is not log cap")
    # theta = pi - integral of arg(z - t) + i g, and -cos(theta) = z for K = [-1, 1]
    for z in (0.3 + 0.8j, -1.7 + 0.4j, 2 + 1j, 0.1 + 0.2j):
        real = math.pi - one._band_sum(0, lambda x: np.angle(z - x))
        theta = complex(real, one.green(z))
        ok(0 < real < math.pi, "theta(H) in S")
        ok(abs(-cmath.cos(theta) - z) < 1e-9, "-cos(theta) = z for [-1, 1]")


def preimage(r: list[float], ends: list[float]) -> list[float]:
    """End points of r^(-1)(set); r with the highest coefficient first."""
    out: list[float] = []
    for end in ends:
        p = np.array(r, dtype=float)
        p[-1] -= end
        roots = np.roots(p)
        ok(float(np.abs(roots.imag).max()) < 1e-7, "the inverse image is not real")
        out += [float(x) for x in roots.real]
    return sorted(out)


def b3_lemma3(r: list[float], inner_ends: list[float], variant: str = "") -> None:
    """Lemma 3 (b), (c), (d), g_K = g_L(r)/N and Lemma 4, for K = r^(-1)(L)."""
    n = len(r) - 1
    inner = Bands(inner_ends)
    outer_ends = preimage(r, inner_ends)
    outer = Bands(outer_ends)
    a, b = inner.lo, inner.hi
    hull = preimage(r, [a, b])  # the end points of J_1, ..., J_N
    ok(len(hull) == 2 * n, "number of intervals J_i")
    pieces = [(hull[2 * i], hull[2 * i + 1]) for i in range(n)]
    value = lambda x: float(np.polyval(r, x))  # noqa: E731
    rises = [value(v) > value(u) for u, v in pieces]
    ok(all(rises[i] != rises[i + 1] for i in range(n - 1)), "(a): neighbours in opposite directions")
    for u, v in pieces:
        ok(near(min(value(u), value(v)), a, 1e-7) and near(max(value(u), value(v)), b, 1e-7), "(a): J_i is mapped onto [a, b]")
    crit_points = sorted(float(x.real) for x in np.roots(np.polyder(np.array(r, dtype=float))))
    ok(len(crit_points) == n - 1 and all(value(y) <= a + 1e-9 or value(y) >= b - 1e-9 for y in crit_points), "(a): critical values")
    for u, v in pieces:  # (b)
        mass = outer.mass_between(u, v)
        if variant == "mass by length":
            ok(near(mass, (v - u) / sum(q - p for p, q in pieces), 1e-6), "mass of J_i by length")
        else:
            ok(near(mass, 1 / n, 1e-9), f"(b): mass of J_i is {mass}")
    inner_gaps = list(zip(inner.e[1:-1:2], inner.e[2:-1:2], inner.positions(), inner.heights))
    found = list(zip(outer.e[1:-1:2], outer.e[2:-1:2], outer.positions(), outer.heights))
    seen = 0
    for number, (u, v, x, h) in enumerate(found):
        mid = (u + v) / 2
        index = [i for i, (p, q) in enumerate(pieces, 1) if p < mid < q]
        if not index:  # a gap between J_i and J_(i+1)
            i = sum(1 for p, q in pieces if q <= u + 1e-9)
            ok(near(x, i / n, 1e-9), f"(b): position {x} of the gap between J_{i} and J_{i + 1}")
            y = [c for c in crit_points if u - 1e-9 <= c <= v + 1e-9]
            ok(len(y) == 1 and near(h, inner.green(value(y[0])) / n, 1e-8), "height of a gap between two J_i")
            ok(near(outer.crit[number], y[0], 1e-6), "the maximum of g is at the critical point of r")
            continue
        i = index[0]
        ok(Fr(i - 1, n) < x < Fr(i, n), "(b): position strictly inside")
        image = value(mid)
        match = [(s, k) for p, q, s, k in inner_gaps if p < image < q]
        ok(len(match) == 1, "the gap is not mapped into a gap of L")
        s, k = match[0]
        up = rises[i - 1] if variant != "direction swapped" else not rises[i - 1]
        wanted = (i - 1 + s) / n if up else (i - s) / n
        ok(near(x, wanted, 1e-8), f"(c): position {x}, expected {wanted}")
        ok(near(h, k / (1 if variant == "height not divided" else n), 1e-8), f"(c): height {h}, expected {k / n}")
        seen += 1
    ok(seen == n * len(inner_gaps), "(c): number of gaps inside the J_i")
    for u, v, x, h in found:  # (d), from the computed data of K alone
        for j in range(1, n):
            if (j - 1) / n + 1e-7 < x < j / n - 1e-7:
                mirror = x + 1 / n if variant == "shift" else 2 * j / n - x
                hit = [k for _, _, y, k in found if near(y, mirror, 1e-8)]
                ok(len(hit) == 1 and near(hit[0], h, 1e-8), f"(d): no gap of the same height at {mirror}")
    for z in (0.37 + 0.61j, -1.9 + 0.3j, 2.2 - 1.4j, 0.05 + 2.5j):  # g_K = g_L(r)/N
        ok(near(outer.green(z), inner.green(complex(np.polyval(r, z))) / n, 1e-8), "g_K = g_L(r)/N")
    for w in (0.15 + 0.9j, 3 - 2j, -2.5 + 0.4j):  # Lemma 4: U(w) = sum of g_K over r(z) = w is g_L(w)
        p = np.array(r, dtype=complex)
        p[-1] -= w
        total = sum(outer.green(complex(z)) for z in np.roots(p))
        ok(near(total, inner.green(w), 1e-7), "Lemma 4: U = g_L")


QUARTIC = [2.0, -4 / 3, -6.0, 0.0, 4 / 3]
LEMMA3_CASES = [
    ([2.3, 0.0, -1.35], [-1.0, -0.35, 0.1, 1.0]),
    ([0.7, 0.0, -2.1, 0.1], [-1.0, -0.35, 0.1, 1.0]),
    ([-0.7, 0.0, 2.1, 0.1], [-1.0, -0.2, 0.45, 1.0]),
    (QUARTIC, [-1.0, 0.2, 0.5, 1.0]),
    ([2.1, 0.3, -1.5], [-1.2, -0.7, -0.4, 0.1, 0.5, 0.9]),
    ([0.9, 0.2, -2.6, -0.3], [-0.8, 0.0, 0.3, 1.1]),
]


def b4_four_intervals() -> None:
    """The example of claims.toml: T^(-1)[-1, 1] has gap positions 1/4, 1/2, 3/4; heights arccosh|T(y)|/4; not mirrored at 1/2."""
    ends = preimage(QUARTIC, [-1.0, 1.0])
    s = Bands(ends)
    ok(all(near(x, i / 4, 1e-10) for i, x in enumerate(s.positions(), 1)), f"positions {s.positions()}")
    for h, y in zip(s.heights, (-1.0, 0.0, 1.5)):
        ok(near(h, math.acosh(abs(float(np.polyval(QUARTIC, y)))) / 4, 1e-9), "height = arccosh|T(y)|/4")
    ok(abs(s.heights[0] - s.heights[2]) > 0.1, "heights at 1/4 and 3/4 agree")
    ok(abs((ends[0] + ends[7]) - (ends[1] + ends[6])) > 1e-3, "a centre of symmetry")


def newton(rest, start: np.ndarray, valid) -> np.ndarray:
    u = np.array(start, dtype=float)
    now = rest(u)
    for _ in range(80):
        size = float(np.abs(now).max())
        if size < 1e-12:
            break
        jac = np.array([(rest(u + 1e-7 * e) - now) / 1e-7 for e in np.eye(len(u))]).T
        step = np.linalg.solve(jac, -now)
        t = 1.0
        better = None
        while t > 1e-8 and better is None:
            trial = u + t * step
            if valid(trial):
                new = rest(trial)
                if float(np.abs(new).max()) < size:
                    better = (trial, new)
            t /= 2
        if better is None:
            break
        u, now = better
    ok(float(np.abs(now).max()) < 1e-10, "Newton's method did not end")
    return u


def b5_lemma5_degree2(fixed: tuple[float, float, float], start: tuple[float, float, float], unequal: float = 1.0) -> None:
    """Lemma 5 for d = 2, the other way round from Lemma 3. K = [-1, b1] u [a2, b2] u [a3, b3] u [a4, 1] with b1, a2, b2 given.
    Find a3, b3, a4 such that the positions are x, 1/2, 1 - x and the heights at x and 1 - x agree. Lemma 5 then gives a polynomial f
    of degree 2 with K = f^(-1)(L), so K must be symmetric about 0: a3 = -b2, b3 = -a2, a4 = -b1."""
    b1, a2, b2 = fixed

    def ends(u: np.ndarray) -> list[float]:
        return [-1.0, b1, a2, b2, float(u[0]), float(u[1]), float(u[2]), 1.0]

    def valid(u: np.ndarray) -> bool:
        e = ends(u)
        return all(y - x > 1e-4 for x, y in zip(e, e[1:]))

    def rest(u: np.ndarray) -> np.ndarray:
        s = Bands(ends(u))
        p = s.positions()
        return np.array([p[1] - 0.5, p[0] + p[2] - 1.0, math.log(s.heights[2] / (unequal * s.heights[0]))])

    u = newton(rest, np.array(start), valid)
    ok(near(u[0], -b2, 1e-7) and near(u[1], -a2, 1e-7) and near(u[2], -b1, 1e-7), f"the set {ends(u)} is not symmetric")
    # and the polynomial: f(z) = A z^2 + 1 - A with f(1) = 1 and f(b2) = -1 must send the end points to the end points of one set L
    a = 2 / (1 - b2 * b2)
    f = lambda z: a * z * z + 1 - a  # noqa: E731
    e = ends(u)
    ok(near(f(e[0]), 1) and near(f(e[3]), -1) and near(f(e[4]), -1, 1e-6) and near(f(e[7]), 1), "f at the ends of J_1 and J_2")
    ok(near(f(e[1]), f(e[6]), 1e-6) and near(f(e[2]), f(e[5]), 1e-6), "f at the inner end points")
    inner = Bands([-1.0, f(e[2]), f(e[1]), 1.0])
    s = Bands(e)
    # f falls on J_1 = [-1, b2]: the gap of K at position x in (0, 1/2) belongs to the gap of L at position s = 1 - 2x
    ok(near(inner.heights[0], 2 * s.heights[0], 1e-7), "h_L = d h_K: height")
    ok(near(inner.positions()[0], 1 - 2 * s.positions()[0], 1e-7), "h_L = d h_K: position")


def b5_lemma5_degree3(b1: float, a3: float, variant: str = "") -> None:
    """Lemma 5 for d = 3 and gaps only at 1/3 and 2/3 (the hypothesis is empty, L = [-1, 1]): K = [-1, b1] u [a2, b2] u [a3, 1] with
    b1, a3 given; find a2, b2 with positions 1/3 and 2/3. Then a polynomial f of degree 3 must send the end points to -1, 1, 1, -1, -1, 1.
    f is fixed by the four outer conditions; the two inner ones are checked. (Newton's method knows nothing of f.)"""

    def ends(u: np.ndarray) -> list[float]:
        return [-1.0, b1, float(u[0]), float(u[1]), a3, 1.0]

    def valid(u: np.ndarray) -> bool:
        e = ends(u)
        return all(y - x > 1e-4 for x, y in zip(e, e[1:]))

    target = (1 / 3, 2 / 3) if variant != "other positions" else (0.32, 0.68)

    def rest(u: np.ndarray) -> np.ndarray:
        p = Bands(ends(u)).positions()
        return np.array([p[0] - target[0], p[1] - target[1]])

    e = ends(newton(rest, np.array([b1 + 0.45 * (a3 - b1), b1 + 0.7 * (a3 - b1)]), valid))
    f = np.polyfit([e[0], e[1], e[4], e[5]], [-1.0, 1.0, -1.0, 1.0], 3)
    ok(near(float(np.polyval(f, e[2])), 1.0, 1e-6) and near(float(np.polyval(f, e[3])), -1.0, 1e-6), "no polynomial of degree 3")
    s = Bands(e)
    crit = sorted(float(x.real) for x in np.roots(np.polyder(f)))
    for h, y in zip(s.heights, crit):
        ok(near(h, math.acosh(abs(float(np.polyval(f, y)))) / 3, 1e-7), "g_L(f) = d g_K at the critical points")


def b6_real_reading() -> None:
    """A remark on the reading of F_n^(-1)[-1, 1] (see REVIEW.md, point 1). f_1 = 2z^2 - 1, f_2 = (8/15)(z + 1)^2 - 17/15, so that
    f_2^(-1)[-1, 1] = [-3, -3/2] u [-1/2, 1]; f_3 = (2z^2 - 1 - a^2)/(1 - a^2); f_n = 2z^2 - 1 for n >= 4. All are admissible. The REAL
    points x with F_n(x) in [-1, 1] decrease with n, and their intersection is f_1^(-1)(J'), J' = the part of f_2^(-1)([-1, -a] u [a, 1])
    in [-1/2, 1]. The gap of J' has a position s(a) that is not 1/2 and changes with a, so the positions (1-s)/2, 1/2, (1+s)/2 of the
    intersection are irrational for most a. With inverse images in C (the reading of PROOF.md) the sets do not decrease."""
    f1 = [2.0, 0.0, -1.0]
    f2 = [8 / 15, 16 / 15, 8 / 15 - 17 / 15]
    ok(near(float(np.polyval(f2, -0.5)), -1.0) and near(float(np.polyval(f2, 1.0)), 1.0) and near(float(np.polyval(f2, -3.0)), 1.0), "f_2")
    ok(float(np.polyval(f2, -1.0)) <= -1, "f_2 is admissible: critical value")
    found = []
    for a in (0.3, 0.6):
        branch = lambda w: -1 + math.sqrt((w + 17 / 15) * 15 / 8)  # noqa: E731  the inverse of f_2 on [-1/2, 1]
        jprime = [branch(-1.0), branch(-a), branch(a), branch(1.0)]
        ok(near(jprime[0], -0.5) and near(jprime[3], 1.0), "J' has the smallest interval [-1/2, 1]")
        s = Bands(jprime).positions()[0]
        k = Bands(preimage(f1, jprime))
        ok(len(k.positions()) == 3, "four intervals")
        ok(near(k.positions()[0], (1 - s) / 2) and near(k.positions()[1], 0.5) and near(k.positions()[2], (1 + s) / 2), "positions of the intersection")
        ok(abs(s - 0.5) > 1e-3, "s = 1/2")
        found.append(s)
        # the real sets decrease: S_3 = f_1^(-1)(J') is inside S_2 = [-1, -1/2] u [1/2, 1] which is inside S_1 = [-1, 1]
        e = k.e
        ok(near(e[0], -1) and e[3] <= -0.5 + 1e-12 and e[4] >= 0.5 - 1e-12 and near(e[7], 1), "S_3 inside S_2")
        # in C the second set is not inside the first: F_2(i/2) = f_2(-3/2) = -1, and i/2 is not in [-1, 1]
        ok(near(float(np.polyval(f2, np.polyval(f1, 0.5j)).real), -1.0), "F_2(i/2) = -1")
    ok(abs(found[0] - found[1]) > 1e-3, "s does not change with a")
    print(f"    remark on the real reading: s(0.3) = {found[0]:.6f}, s(0.6) = {found[1]:.6f}")


def part_b() -> None:
    b0_machinery()
    for r, inner in LEMMA3_CASES:
        b3_lemma3(r, inner)
    r, inner = LEMMA3_CASES[1]
    for variant in ("mass by length", "direction swapped", "height not divided", "shift"):
        must_fail(f"Lemma 3, {variant}", b3_lemma3, r, inner, variant)
    must_fail("Lemma 3, quartic, direction swapped", b3_lemma3, *LEMMA3_CASES[3], "direction swapped")
    b4_four_intervals()
    b5_lemma5_degree2((-0.7, -0.45, -0.2), (0.1, 0.5, 0.8))
    b5_lemma5_degree2((-0.5, -0.3, -0.25), (0.35, 0.4, 0.45))
    b5_lemma5_degree2((-0.5, -0.3, -0.25), (0.2, 0.35, 0.6))  # the same set from another start (uniqueness in Lemma 2)
    must_fail("Lemma 5 with unequal heights", b5_lemma5_degree2, (-0.7, -0.45, -0.2), (0.1, 0.5, 0.8), 1.3)
    b5_lemma5_degree3(-0.6, 0.7)
    b5_lemma5_degree3(-0.75, 0.55)
    must_fail("Lemma 5, positions 0.32 and 0.68", b5_lemma5_degree3, -0.6, 0.7, "other positions")
    b6_real_reading()


def main(argv: list[str]) -> int:
    record = argv[0] if argv else None
    started = time.time()
    try:
        part_a(record)
        print(f"part A (exact): ok, {CHECKS} checks so far, {time.time() - started:.1f} s")
        part_b()
    except Fail as error:
        print(f"FAIL after {CHECKS} checks: {error}")
        return 1
    print("part B (floating point): ok")
    print(f"ALL OK: {CHECKS} checks, {time.time() - started:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
