"""Independent re-check of problems/stratified_sampling_precedence/PROOF.md (review by account D's helper).

Run from the repository root:
    uv run python docs/review-d/stratified_sampling_precedence_fable_check.py

Nothing is imported from the repository.  result.json is read as data only.

How each kind of statement is checked
  exact      integers or fractions.Fraction, from the definitions
  outward    rational bounds rounded outward: arctan and pi by alternating series with directed rounding,
             square roots by math.isqrt, exp by a Taylor sum with a bound of the rest
  float      floating point (quadrature, root finding); evidence only, never used for a rounded constant
Deliberately wrong variants are stated with wrong(); each of them must be noticed (found false).
The last line gives the number of checks and of failures; the exit code is 1 if anything failed.
"""

from __future__ import annotations

import itertools
import json
import math
import random
import sys
from fractions import Fraction as Fr
from math import comb, isqrt
from pathlib import Path

CHECKS = 0
FAILS = 0
NOTICED = 0
FAILED_NAMES: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    global CHECKS, FAILS
    CHECKS += 1
    if not ok:
        FAILS += 1
        FAILED_NAMES.append(name)
        print(f"FAIL  {name} {detail}")
    else:
        print(f"ok    {name}")
    return bool(ok)


def wrong(name: str, holds: bool, detail: str = "") -> None:
    """A deliberately wrong variant.  It must NOT hold."""
    global CHECKS, FAILS, NOTICED
    CHECKS += 1
    if holds:
        FAILS += 1
        FAILED_NAMES.append("wrong variant not noticed: " + name)
        print(f"FAIL  wrong variant not noticed: {name} {detail}")
    else:
        NOTICED += 1
        print(f"ok    noticed as wrong: {name}")


def section(title: str) -> None:
    print(f"== {title}")


# --------------------------------------------------------------------------------------------------------------
# rational bounds, rounded outward
# --------------------------------------------------------------------------------------------------------------
SC = 10**36


def _fl(x: Fr) -> int:
    return (x.numerator * SC) // x.denominator


def _ce(x: Fr) -> int:
    return -((-x.numerator * SC) // x.denominator)


def _atan_series(X: int, lower: bool) -> int:
    """A bound for SC * arctan(X / SC), 0 <= X <= SC / 2: partial sums of the alternating series, every term rounded the safe way."""
    if X == 0:
        return 0
    x2lo = (X * X) // SC
    x2hi = -((-X * X) // SC)
    plo = phi = X
    total = 0
    terms = 64 if lower else 65  # an even number of terms is below arctan, an odd number above
    for k in range(terms):
        d = 2 * k + 1
        if k % 2 == 0:
            total += (plo // d) if lower else -((-phi) // d)
        else:
            total -= -((-phi) // d) if lower else (plo // d)
        plo = (plo * x2lo) // SC
        phi = -((-phi * x2hi) // SC)
    return total


_ATAN: dict[tuple[Fr, bool], Fr] = {}
PI_LO = Fr(0)
PI_HI = Fr(0)


def _atan_bound(x: Fr, lower: bool) -> Fr:
    if x < 0:
        return -_atan_bound(-x, not lower)
    if x == 0:
        return Fr(0)
    key = (x, lower)
    if key in _ATAN:
        return _ATAN[key]
    if 2 * x <= 1:
        out = Fr(_atan_series(_fl(x) if lower else _ce(x), lower), SC)
    elif x <= 1:
        out = (PI_LO if lower else PI_HI) / 4 - _atan_bound((1 - x) / (1 + x), not lower)
    else:
        out = (PI_LO if lower else PI_HI) / 2 - _atan_bound(1 / x, not lower)
    _ATAN[key] = out
    return out


def atan_lo(x: Fr) -> Fr:
    return _atan_bound(Fr(x), True)


def atan_hi(x: Fr) -> Fr:
    return _atan_bound(Fr(x), False)


# Machin: pi = 16 arctan(1/5) - 4 arctan(1/239)
PI_LO = 16 * atan_lo(Fr(1, 5)) - 4 * atan_hi(Fr(1, 239))
PI_HI = 16 * atan_hi(Fr(1, 5)) - 4 * atan_lo(Fr(1, 239))


def sqrt_lo(x: Fr) -> Fr:
    return Fr(isqrt((x.numerator * SC * SC) // x.denominator), SC)


def sqrt_hi(x: Fr) -> Fr:
    return Fr(isqrt(-((-x.numerator * SC * SC) // x.denominator)) + 1, SC)


def si_pi_bounds() -> tuple[Fr, Fr]:
    """Si(pi) = sum (-1)^k pi^(2k+1) / ((2k+1) (2k+1)!), an alternating series with falling terms."""

    def partial(terms: int, lower: bool) -> Fr:
        total = Fr(0)
        for k in range(terms):
            d = (2 * k + 1) * math.factorial(2 * k + 1)
            if k % 2 == 0:
                total += (PI_LO if lower else PI_HI) ** (2 * k + 1) / d
            else:
                total -= (PI_HI if lower else PI_LO) ** (2 * k + 1) / d
        return total

    return partial(24, True), partial(25, False)


def exp_hi(y: Fr, terms: int = 40) -> Fr:
    """An upper bound of exp(y), 0 <= y < terms."""
    total, term = Fr(0), Fr(1)
    for k in range(terms):
        total += term
        term = term * y / (k + 1)
    return total + term / (1 - y / (terms + 1))


def dec(text: str) -> Fr:
    return Fr(text)


# --------------------------------------------------------------------------------------------------------------
# the quantity of the proof, from the definition
# --------------------------------------------------------------------------------------------------------------
def law_of_sum(rates: list[Fr]) -> list[Fr]:
    law = [Fr(1)]
    for t in rates:
        new = [Fr(0)] * (len(law) + 1)
        for j, pj in enumerate(law):
            new[j] += pj * (1 - t)
            new[j + 1] += pj * t
        law = new
    return law


def binomial_law(n: int, theta: Fr) -> list[Fr]:
    return [comb(n, j) * theta**j * (1 - theta) ** (n - j) for j in range(n + 1)]


def g_def(rates: list[Fr], theta: Fr | None = None) -> Fr:
    """P(X > Y) - P(X < Y) by the plain double sum; Y is binomial with the mean rate, or with theta if given."""
    n = len(rates)
    m = sum(rates, Fr(0)) / n if theta is None else theta
    lx, ly = law_of_sum(rates), binomial_law(n, m)
    out = Fr(0)
    for i in range(n + 1):
        for j in range(n + 1):
            if i > j:
                out += lx[i] * ly[j]
            elif i < j:
                out -= lx[i] * ly[j]
    return out


def g_grid_numerator(vec: tuple[int, ...], d: int) -> int:
    """g times d^n (n d)^n for the rates vec[i] / d, with integers."""
    n = len(vec)
    law = [1]
    for r in vec:
        new = [0] * (len(law) + 1)
        for j, pj in enumerate(law):
            new[j] += pj * (d - r)
            new[j + 1] += pj * r
        law = new
    tot = sum(vec)
    ly = [comb(n, j) * tot**j * (n * d - tot) ** (n - j) for j in range(n + 1)]
    out = 0
    for i in range(n + 1):
        out += law[i] * (sum(ly[:i]) - sum(ly[i + 1 :]))
    return out


def g_one_high(c: Fr, t: Fr, n: int) -> Fr:
    """g for the n rates c, t, ..., t, with integers (binomial law of the n - 1 equal trials in closed form)."""
    den = math.lcm(c.denominator, t.denominator)
    ci, ti = int(c * den), int(t * den)
    one = [comb(n - 1, j) * ti**j * (den - ti) ** (n - 1 - j) for j in range(n)]
    lx = [(one[j] if j < n else 0) * (den - ci) + (one[j - 1] if j else 0) * ci for j in range(n + 1)]
    tot = ci + (n - 1) * ti
    ly = [comb(n, j) * tot**j * (n * den - tot) ** (n - j) for j in range(n + 1)]
    whole, below, acc = sum(ly), 0, 0
    for j in range(n + 1):
        acc += lx[j] * (below - (whole - below - ly[j]))
        below += ly[j]
    return Fr(acc, sum(lx) * whole)


def g_fast(rates: list[Fr]) -> Fr:
    """g for any list of rational rates, with integers over a common denominator."""
    n = len(rates)
    den = math.lcm(*[t.denominator for t in rates])
    vec = [int(t * den) for t in rates]
    law = [1]
    for r in vec:
        new = [0] * (len(law) + 1)
        for j, pj in enumerate(law):
            new[j] += pj * (den - r)
            new[j + 1] += pj * r
        law = new
    tot = sum(vec)
    ly = [comb(n, j) * tot**j * (n * den - tot) ** (n - j) for j in range(n + 1)]
    whole, below, acc = sum(ly), 0, 0
    for j in range(n + 1):
        acc += law[j] * (2 * below + ly[j] - whole)
        below += ly[j]
    return Fr(acc, sum(law) * whole)


def top_of(rates: list[Fr]) -> Fr:
    return max(rates) + 2 * sum(rates, Fr(0)) / len(rates)


def bottom_of(rates: list[Fr]) -> Fr:
    return min(rates) + 2 * sum(rates, Fr(0)) / len(rates)


# --------------------------------------------------------------------------------------------------------------
# A. Theorem 1, the corollary, the counterexamples above 3/2
# --------------------------------------------------------------------------------------------------------------
def part_a() -> None:
    section("A. Theorem 1 and its sharpness, exact")
    rng = random.Random(20261228)

    # the two ways of computing g agree
    ok = True
    for _ in range(60):
        n = rng.randint(2, 7)
        d = rng.randint(2, 12)
        vec = tuple(sorted(rng.randint(0, d) for _ in range(n)))
        rates = [Fr(v, d) for v in vec]
        ok &= g_def(rates) == Fr(g_grid_numerator(vec, d), d**n * (n * d) ** n)
        c, t = Fr(rng.randint(1, d), d), Fr(rng.randint(0, d), d)
        ok &= g_def([c] + [t] * (n - 1)) == g_one_high(c, t, n)
        ok &= g_def(rates) == g_fast(rates)
    check("A0 four programs for g agree (double sum with fractions, grid integers, closed form for c,t,...,t, integers over a common denominator)", ok)

    # A1: all vectors on grids (other grids than verify.py)
    grids = [(2, 60), (3, 30), (4, 18), (5, 12), (6, 9), (7, 7), (8, 6), (9, 5), (10, 4)]
    bad_85 = bad_3120 = 0
    for n, d in grids:
        viol = hyp = border = rev = 0
        least_losing = None
        for vec in itertools.combinations_with_replacement(range(d + 1), n):
            num = g_grid_numerator(vec, d)
            tot = sum(vec)
            if vec[0] == vec[-1]:
                viol += num != 0
                continue
            # max + 2 mean <= 3/2  <=>  2 (n max + 2 tot) <= 3 n d
            lhs_max = 2 * (n * vec[-1] + 2 * tot)
            lhs_min = 2 * (n * vec[0] + 2 * tot)
            if lhs_max <= 3 * n * d:
                hyp += 1
                border += lhs_max == 3 * n * d
                viol += num <= 0
            if lhs_min >= 3 * n * d:
                rev += 1
                viol += num >= 0
            if num <= 0:
                val = Fr(lhs_max, 2 * n * d)
                least_losing = val if least_losing is None else min(least_losing, val)
            # wrong constants 8/5 and 31/20:  5 (n max + 2 tot) <= 8 n d ; 20 (..) <= 31 n d
            if 5 * (n * vec[-1] + 2 * tot) <= 8 * n * d and num <= 0:
                bad_85 += 1
            if 20 * (n * vec[-1] + 2 * tot) <= 31 * n * d and num <= 0:
                bad_3120 += 1
        check(f"A1 Theorem 1 on the grid n={n}, d={d}: {hyp} vectors with max+2m<=3/2 ({border} on the border), {rev} with min+2m>=3/2", viol == 0, f"violations {viol}")
        if least_losing is not None:
            print(f"   grid ({n},{d}): least max+2m among vectors with g <= 0 (not all equal): {least_losing} = {float(least_losing):.5f}")
        check(f"A1 grid ({n},{d}): every vector with g <= 0 has max+2m > 3/2", least_losing is None or least_losing > Fr(3, 2))
    wrong("Theorem 1 with 8/5 in place of 3/2 holds on the grids", bad_85 == 0)
    wrong("Theorem 1 with 31/20 in place of 3/2 holds on the grids", bad_3120 == 0)

    # A2: random lists exactly on the border max + 2m = 3/2, and their mirror images
    made = viol = 0
    while made < 400:
        n = rng.randint(2, 9)
        den = rng.choice([7, 12, 20, 33, 60, 97])
        others = [Fr(rng.randint(0, den), den) * rng.choice([Fr(1, 2), Fr(1, 3), Fr(3, 4), Fr(1)]) for _ in range(n - 1)]
        c = (3 * n - 4 * sum(others, Fr(0))) / (2 * (n + 2))
        if not (max(others) <= c <= 1) or all(o == c for o in others):
            continue
        rates = others + [c]
        made += 1
        viol += top_of(rates) != Fr(3, 2)
        viol += g_def(rates) <= 0
        mirror = [1 - t for t in rates]
        viol += bottom_of(mirror) != Fr(3, 2)
        viol += g_def(mirror) >= 0
    check("A2 400 random lists with max+2m = 3/2 exactly: g > 0; mirror lists with min+2m = 3/2: g < 0", viol == 0, f"violations {viol}")

    # A3: border lists c, t, ..., t with many rates
    viol = 0
    for c in (Fr(1), Fr(4, 5), Fr(3, 5), Fr(11, 20)):
        for n in (20, 100, 400):
            t = (Fr(3 * n, 2) - c * (n + 2)) / (2 * (n - 1))
            rates_ok = 0 < t < c and c + 2 * (c + (n - 1) * t) / n == Fr(3, 2)
            viol += (not rates_ok) or g_one_high(c, t, n) <= 0
    check("A3 border lists (c, t, ..., t) with max+2m = 3/2, n = 20, 100, 400, c = 1, 4/5, 3/5, 11/20: g > 0", viol == 0)

    # A3b: border lists with three different values and up to 60 rates
    made = viol = 0
    least = None
    while made < 150:
        n = rng.randint(10, 60)
        k1 = rng.randint(1, n // 2)
        k2 = rng.randint(1, n - k1 - 1) if n - k1 - 1 >= 1 else 0
        if k2 == 0:
            continue
        c = Fr(rng.randint(50, 100), 100)
        u = Fr(rng.randint(0, 100), 100) * c
        k3 = n - k1 - k2
        # c + 2 (k1 c + k2 u + k3 t)/n = 3/2
        t = (Fr(3 * n, 4) - Fr(n, 2) * c - k1 * c - k2 * u) / k3
        if not (0 <= t <= c):
            continue
        rates = [c] * k1 + [u] * k2 + [t] * k3
        if len(set(rates)) == 1:
            continue
        made += 1
        gval = g_fast(rates)
        viol += top_of(rates) != Fr(3, 2) or gval <= 0
        spread = sum(((x - sum(rates, Fr(0)) / n) ** 2 for x in rates), Fr(0))
        ratio = gval / spread
        least = ratio if least is None else min(least, ratio)
    check(f"A3b 150 random border lists with three values, 10 to 60 rates, max+2m = 3/2: g > 0 (least g / sum (t_i - m)^2: {float(least):.2e})", viol == 0)

    # A4: explicit lists just above 3/2 with g < 0
    path = Path("problems/stratified_sampling_precedence/result.json")
    recorded = []
    try:
        record = json.loads(path.read_text())
        scale = record["scale"]
        recorded = [(Fr(c, scale), Fr(t, scale), n) for c, t, n in record["losing"]]
        check("A4 result.json read as data", len(recorded) == 5 and record["max_plus_twice_mean"] == [3, 2] and record["margin"] == [1, 100])
    except (OSError, ValueError, KeyError) as error:
        check("A4 result.json read as data (run from the repository root)", False, str(error))
    for c, t, n in recorded:
        m = (c + (n - 1) * t) / n
        gval = g_one_high(c, t, n)
        check(f"A4 recorded list c={c}, t={t}, n={n}: 3/2 < max+2m = {float(c + 2 * m):.5f} < 3/2 + 1/100 and g < 0 (g = {float(gval):.3e})", Fr(3, 2) < c + 2 * m < Fr(3, 2) + Fr(1, 100) and gval < 0)
    mine = [(Fr(3, 5), Fr(4497, 10000), 200, Fr(1, 1000)), (Fr(4, 5), Fr(3499, 10000), 800, Fr(1, 1000)), (Fr(3, 5), Fr(9, 20), 800, Fr(1, 2000)), (Fr(1), Fr(1, 4), 1600, Fr(1, 1000))]
    for c, t, n, margin in mine:
        m = (c + (n - 1) * t) / n
        gval = g_one_high(c, t, n)
        check(f"A4 own list c={c}, t={t}, n={n}: 3/2 < max+2m = {float(c + 2 * m):.6f} < 3/2 + {margin}, mean = {float(m):.5f}, g < 0 (g = {float(gval):.3e})", Fr(3, 2) < c + 2 * m < Fr(3, 2) + margin and gval < 0)
    # two rates: g = (1 - 2m)(t1 - t2)^2 / 4, so (1/2, 1/2 + e) is a list with max + 2m = 3/2 + 2e and g < 0
    ok = True
    for den in (4, 10, 100, 10**4, 10**8):
        e = Fr(1, den)
        rates = [Fr(1, 2), Fr(1, 2) + e]
        gval = g_def(rates)
        ok &= top_of(rates) == Fr(3, 2) + 2 * e and gval == -(e**3) / 4 and gval < 0
    check("A4 two rates 1/2 and 1/2 + e: max+2m = 3/2 + 2e and g = -e^3/4 < 0, e = 1/4 ... 1/10^8", ok)
    ok = True
    for _ in range(200):
        t1, t2 = Fr(rng.randint(0, 50), 50), Fr(rng.randint(0, 50), 50)
        m = (t1 + t2) / 2
        ok &= g_def([t1, t2]) == (1 - 2 * m) * (t1 - t2) ** 2 / 4
    check("A4 two rates: g = (1 - 2m)(t1 - t2)^2/4 (so g >= 0 iff m <= 1/2; the source's Example 3 as quoted in STATEMENT.md)", ok)
    wrong("the list (3/5, 3/10) is a counterexample (g < 0)", g_def([Fr(3, 5), Fr(3, 10)]) < 0)
    wrong("the border list c=1, t = (3n/2 - (n+2))/(2(n-1)), n = 100 has g < 0", g_one_high(Fr(1), (Fr(150) - 102) / 198, 100) < 0)

    # A5: corollary
    viol = cases = 0
    for n, d in [(3, 16), (5, 8), (7, 4)]:
        for vec in itertools.combinations_with_replacement(range(d + 1), n):
            if vec[0] == vec[-1]:
                continue
            num = g_grid_numerator(vec, d)
            if 4 * sum(vec) <= n * d:  # mean <= 1/4
                cases += 1
                viol += num <= 0
            if 2 * vec[-1] <= d:  # all rates <= 1/2
                cases += 1
                viol += num <= 0
            if 2 * vec[0] > d:  # all rates > 1/2
                viol += num >= 0
    check(f"A5 corollary on grids (3,16), (5,8), (7,4): mean <= 1/4 or all rates <= 1/2 gives g > 0 ({cases} cases); all rates > 1/2 gives g < 0", viol == 0)

    # A6: theta_sp exists and is unique (monotone in theta); the geometric means of STATEMENT.md
    viol = 0
    for _ in range(40):
        n = rng.randint(2, 6)
        rates = [Fr(rng.randint(1, 19), 20) for _ in range(n)]
        values = [g_def(rates, Fr(j, 24)) for j in range(25)]
        viol += not all(values[j] > values[j + 1] for j in range(24))
        viol += not (values[0] > 0 > values[-1])
        if len(set(rates)) > 1:
            geo = math.prod(float(t) for t in rates) ** (1 / n)
            geo_hi = Fr(int(geo * 10**9) + 2, 10**9)
            viol += not (geo_hi**n >= math.prod(rates))
            viol += not (g_def(rates, geo_hi) >= 0)  # then theta_sp >= geo_hi >= geometric mean
            cgeo = 1 - math.prod(float(1 - t) for t in rates) ** (1 / n)
            cgeo_lo = Fr(int(cgeo * 10**9) - 2, 10**9)
            viol += not ((1 - cgeo_lo) ** n >= math.prod(1 - t for t in rates))
            viol += not (g_def(rates, cgeo_lo) <= 0)  # then theta_sp <= cgeo_lo <= complementary geometric mean
    check("A6 P(X>Y')-P(X<Y') falls strictly in theta (one theta_sp); geometric mean <= theta_sp <= complementary geometric mean, 40 random lists", viol == 0)


# --------------------------------------------------------------------------------------------------------------
# helpers for the phase
# --------------------------------------------------------------------------------------------------------------
class Phase:
    """The objects of sections 1 to 4 for a list of rational rates."""

    def __init__(self, rates: list[Fr]) -> None:
        self.rates = rates
        self.n = len(rates)
        self.m = sum(rates, Fr(0)) / self.n
        self.r = [2 * t - 1 for t in rates]
        self.al = 1 - 2 * self.m
        self.rf = [float(x) for x in self.r]
        self.alf = float(self.al)

    # floats
    def phi(self, T: float) -> float:
        return sum(math.atan(ri * T) for ri in self.rf) + self.n * math.atan(self.alf * T)

    def big_r(self, T: float) -> float:
        out = 1.0
        base = math.sqrt(1 + (self.alf * T) ** 2) / (1 + T * T)
        for ri in self.rf:
            out *= math.sqrt(1 + (ri * T) ** 2) * base
        return out

    def p(self, T: float) -> float:
        return self.big_r(T) / (1 + T * T)

    # exact
    def nu_sum(self, T: Fr) -> Fr:
        a = self.al * T
        q = 1 / (1 + a * a)
        return sum((nu(ri * T, a) for ri in self.r), Fr(0))

    def phi_bounds(self, T: Fr) -> tuple[Fr, Fr]:
        a = self.al * T
        lo = sum((atan_lo(ri * T) for ri in self.r), Fr(0)) + self.n * atan_lo(a)
        hi = sum((atan_hi(ri * T) for ri in self.r), Fr(0)) + self.n * atan_hi(a)
        return lo, hi

    def r_squared(self, T: Fr) -> Fr:
        a = self.al * T
        out = Fr(1)
        for ri in self.r:
            out *= (1 + (ri * T) ** 2) * (1 + a * a) / (1 + T * T) ** 2
        return out

    def e_of(self, T: Fr) -> Fr:
        a = self.al * T
        q, tau = 1 / (1 + a * a), 1 / (1 + T * T)
        return sum((1 / (1 + (ri * T) ** 2) + q - 2 * tau for ri in self.r), Fr(0))


def psi_bounds(x: Fr, a: Fr) -> tuple[Fr, Fr]:
    q = 1 / (1 + a * a)
    return atan_lo(x) + atan_lo(a) - (x + a) * q, atan_hi(x) + atan_hi(a) - (x + a) * q


def nu(x: Fr, a: Fr) -> Fr:
    p, q = 1 / (1 + x * x), 1 / (1 + a * a)
    return x * p + a * q - (x + a) * q * (2 * q - 1)


def k_of(a: Fr) -> Fr:
    return Fr(1, 2) + Fr(29, 6) / (1 + a * a)


def simpson(f, lo: float, hi: float, steps: int) -> float:
    h = (hi - lo) / steps
    total = f(lo) + f(hi)
    for i in range(1, steps):
        total += f(lo + i * h) * (4 if i % 2 else 2)
    return total * h / 3


def first_pi(ph: Phase) -> float | None:
    """The least T with Phi(T) = pi (float), or None."""
    steps = 6000
    prev = 0.0
    for i in range(1, steps):
        th = (math.pi / 2) * i / steps
        if ph.phi(math.tan(th)) >= math.pi:
            lo, hi = prev, th
            for _ in range(70):
                mid = (lo + hi) / 2
                if ph.phi(math.tan(mid)) >= math.pi:
                    hi = mid
                else:
                    lo = mid
            return math.tan(hi)
        prev = th
    return None


def random_lists(rng: random.Random, how_many: int, need_hypothesis: bool = True) -> list[list[Fr]]:
    out = []
    while len(out) < how_many:
        n = rng.randint(2, 14)
        kind = rng.random()
        if kind < 0.35:
            rates = [Fr(rng.randint(0, 100), 100) for _ in range(n)]
        else:
            high = rng.randint(1, max(1, n // 2))
            rates = [Fr(rng.randint(50, 100 if kind < 0.7 else 75), 100) for _ in range(high)] + [Fr(rng.randint(0, 30 if kind < 0.7 else 50), 100) for _ in range(n - high)]
        if len(set(rates)) == 1:
            continue
        if need_hypothesis and top_of(rates) > Fr(3, 2):
            continue
        out.append(rates)
    return out


FIXED_LISTS = [
    [Fr(3, 5)] * 2 + [Fr(1, 10)] * 4,
    [Fr(1)] * 3 + [Fr(0)] * 9,
    [Fr(1)] * 2 + [Fr(0)] * 6,
    [Fr(3, 4)] * 2 + [Fr(0)] * 6,
    [Fr(7, 10)] * 3 + [Fr(1, 10)] * 9,
    [Fr(1, 2)] * 4 + [Fr(2, 5)],
    [Fr(3, 5)] * 4 + [Fr(3, 10)] * 12,
    [Fr(307, 500), Fr(707, 1000), Fr(83, 500), Fr(17, 1000)],
    [Fr(579, 1000), Fr(277, 1000), Fr(93, 200), Fr(449, 1000), Fr(139, 1000)],
    [Fr(x, 1000) for x in (558, 813, 800, 742, 291, 110, 157, 9, 40, 58, 56, 52, 33)],
    [Fr(9, 10)] * 2 + [Fr(0)] * 10,
    [Fr(9, 10)] + [Fr(1, 5)] * 6,
    [Fr(1, 4), Fr(1, 8), Fr(0), Fr(1, 16)],
    [Fr(1), Fr(1, 4), Fr(1, 5), Fr(1, 5), Fr(1, 10), Fr(0), Fr(0), Fr(0)],
]


LONG_LISTS = [
    [Fr(1)] * 10 + [Fr(0)] * 30,
    [Fr(1)] * 25 + [Fr(0)] * 75,
    [Fr(4, 5)] * 12 + [Fr(1, 10)] * 36,
    [Fr(3, 5)] * 20 + [Fr(1, 5)] * 20,
    [Fr(9, 10)] * 6 + [Fr(3, 4)] * 6 + [Fr(1, 20)] * 48,
    [Fr(1)] * 4 + [Fr(7, 10)] * 6 + [Fr(1, 50)] * 50,
    [Fr(1, 2)] * 30 + [Fr(1, 10)] * 10,
    [Fr(1)] * 8 + [Fr(1, 8)] * 16 + [Fr(0)] * 16,
]


# --------------------------------------------------------------------------------------------------------------
# B. Lemma 4
# --------------------------------------------------------------------------------------------------------------
def cmul(u: tuple[Fr, Fr], v: tuple[Fr, Fr]) -> tuple[Fr, Fr]:
    return u[0] * v[0] - u[1] * v[1], u[0] * v[1] + u[1] * v[0]


def part_b() -> None:
    section("B. Lemma 4: (1), (2) and the change of variable")
    # the kernel: sin(jv) cot(v/2) = 1 + 2 sum_{k<j} cos(kv) + cos(jv); as Laurent polynomials in z = exp(iv):
    # (z^j - z^-j)(z + 1) = (z - 1)(z^-j + 2 sum_{|k|<j} z^k + z^j)
    ok = True
    for j in range(1, 16):
        left: dict[int, int] = {}
        for e, cf in ((j + 1, 1), (j, 1), (-j + 1, -1), (-j, -1)):
            left[e] = left.get(e, 0) + cf
        inner = {e: 2 for e in range(-j + 1, j)}
        inner[j] = inner.get(j, 0) + 1
        inner[-j] = inner.get(-j, 0) + 1
        right: dict[int, int] = {}
        for e, cf in inner.items():
            right[e + 1] = right.get(e + 1, 0) + cf
            right[e] = right.get(e, 0) - cf
        ok &= {e: cf for e, cf in left.items() if cf} == {e: cf for e, cf in right.items() if cf}
    check("B1 sin(jv) cot(v/2) = 1 + 2 cos v + ... + 2 cos((j-1)v) + cos(jv), j = 1..15, as polynomials (so its integral over [0, pi] is pi)", ok)
    ok = True
    for j in (-7, -2, -1, 0, 1, 2, 3, 9):
        val = simpson(lambda v: math.sin(j * v) / math.tan(v / 2) if v > 0 else 2.0 * j, 0.0, math.pi, 4000) / math.pi
        ok &= abs(val - ((j > 0) - (j < 0))) < 1e-9
    check("B1 float: (1/pi) integral of sin(jv) cot(v/2) is the sign of j", ok)

    rng = random.Random(7)
    lists = FIXED_LISTS + random_lists(rng, 12, need_hypothesis=False)
    ok = ok_wrong = True
    for rates in lists[:16]:
        ph = Phase(rates)
        for T in (Fr(1, 3), Fr(1), Fr(7, 4), Fr(5)):
            z = (Fr(1 - T * T) / (1 + T * T), 2 * T / (1 + T * T))  # exp(iv) with T = tan(v/2)
            zbar = (z[0], -z[1])
            f = (Fr(1), Fr(0))
            for t in rates:
                f = cmul(f, (1 - t + t * z[0], t * z[1]))
            for _ in rates:
                f = cmul(f, (1 - ph.m + ph.m * zbar[0], ph.m * zbar[1]))
            a = ph.al * T
            prod = (Fr(1), Fr(0))
            prod_wrong = (Fr(1), Fr(0))
            for ri in ph.r:
                prod = cmul(prod, (Fr(1), ri * T))
                prod = cmul(prod, (Fr(1), a))
                prod_wrong = cmul(prod_wrong, (Fr(1), ri * T))
                prod_wrong = cmul(prod_wrong, (Fr(1), -a))
            scale = (1 + T * T) ** ph.n
            ok &= f == (prod[0] / scale, prod[1] / scale)
            ok &= f[0] ** 2 + f[1] ** 2 == ph.r_squared(T)
            ok_wrong &= f == (prod_wrong[0] / scale, prod_wrong[1] / scale)
    check("B2 E exp(iv(X-Y)) = prod (1 + i x_i)(1 + i a) / (1 + T^2)^n and |f|^2 = R^2, exact at T = 1/3, 1, 7/4, 5 for 16 lists", ok)
    wrong("the trials of Y give the factors 1 - ia", ok_wrong)

    ok = ok2 = True
    worst = 0.0
    wrong_ok = True
    for rates in lists:
        ph = Phase(rates)
        exact = float(g_def(rates))
        eps = 1e-9
        val = (2 / math.pi) * simpson(lambda th: ph.big_r(math.tan(th)) * math.cos(th) * math.sin(ph.phi(math.tan(th))) / math.sin(th), eps, math.pi / 2 - eps, 6000)
        worst = max(worst, abs(val - exact))
        ok &= abs(val - exact) < 1e-8
        wrong_ok &= abs(val / 2 - exact) < 1e-8

        def im_f(v: float) -> float:
            z = complex(math.cos(v), math.sin(v))
            f = complex(1.0)
            for t in rates:
                f *= 1 - float(t) + float(t) * z
            f *= (1 - float(ph.m) + float(ph.m) / z) ** ph.n
            return f.imag / math.tan(v / 2)

        val2 = simpson(im_f, eps, math.pi, 6000) / math.pi
        ok2 &= abs(val2 - exact) < 1e-8
    check(f"B3 float: formula (1) against g from the definition, {len(lists)} lists (largest difference {worst:.1e})", ok)
    check(f"B3 float: formula (2) against g from the definition, {len(lists)} lists", ok2)
    wrong("formula (1) with 1/pi in place of 2/pi", wrong_ok)


# --------------------------------------------------------------------------------------------------------------
# C. (3), Lemma 5, (4)
# --------------------------------------------------------------------------------------------------------------
def e_bounds(a: Fr) -> tuple[Fr, Fr]:
    return atan_lo(2 * a) + atan_lo(a) - 3 * a / (1 + a * a), atan_hi(2 * a) + atan_hi(a) - 3 * a / (1 + a * a)


def e_prime(a: Fr) -> Fr:
    return 18 * a**4 / ((1 + 4 * a * a) * (1 + a * a) ** 2)


def part_c() -> None:
    section("C. (3), Lemma 5, (4)")
    rng = random.Random(11)
    lists = FIXED_LISTS + random_lists(rng, 10)
    ok = ok_f = True
    for rates in lists:
        ph = Phase(rates)
        for T in (Fr(1, 4), Fr(2), Fr(9)):
            a = ph.al * T
            q = 1 / (1 + a * a)
            ok &= sum((ri * T + a for ri in ph.r), Fr(0)) == 0
            ok &= ph.nu_sum(T) == sum((ri * T / (1 + (ri * T) ** 2) + a * q for ri in ph.r), Fr(0))
            lo, hi = ph.phi_bounds(T)
            plo = sum((psi_bounds(ri * T, a)[0] for ri in ph.r), Fr(0))
            phi_ = sum((psi_bounds(ri * T, a)[1] for ri in ph.r), Fr(0))
            ok &= plo <= hi and lo <= phi_ and hi - lo < Fr(1, 10**30)
            h = 1e-5
            tf = float(T)
            ok_f &= abs(tf * (ph.phi(tf + h) - ph.phi(tf - h)) / (2 * h) - float(ph.nu_sum(T))) < 1e-7
    check("C1 (3): sum (x_i + a) = 0, sum nu = sum (x_i p_i + a q) exact; Phi = sum psi (outward)", ok)
    check("C1 float: T Phi'(T) by a difference quotient equals sum nu(x_i, a)", ok_f)

    # Lemma 5 on a grid, outward
    a_grid = [Fr(1, 1000), Fr(1, 100)] + [Fr(j, 10) for j in range(1, 61)] + [Fr(25), Fr(100)]
    u_grid = [Fr(j, 10) for j in range(-60, 21)] + [Fr(-1000), Fr(-100), Fr(-20), Fr(199, 100), Fr(-101, 100), Fr(-99, 100)]
    viol = points = 0
    least = None
    for a in a_grid:
        for u in u_grid:
            x = a * u
            lo, hi = psi_bounds(x, a)
            points += 1
            if u == -1:
                viol += not (lo <= 0 <= hi)
            else:
                viol += lo <= 0
    check(f"C2 Lemma 5 (outward): psi(x, a) > 0 at {points} points, a from 1/1000 to 100, x = u a with u from -1000 to 2, and psi(-a, a) = 0", viol == 0, f"violations {viol}")
    wrong("Lemma 5 for x <= 3a: psi(3a, a) >= 0 at a = 1/10", psi_bounds(Fr(3, 10), Fr(1, 10))[1] >= 0)
    wrong("Lemma 5 for x <= 2.1 a: psi(2.1 a, a) >= 0 at a = 1/100", psi_bounds(Fr(21, 1000), Fr(1, 100))[1] >= 0)
    # monotone pieces of the proof: derivative p - q
    ok = True
    for a in (Fr(1, 3), Fr(1), Fr(4)):
        for x in (Fr(-9), Fr(-1, 7), Fr(0), Fr(1, 5), Fr(5, 2), Fr(7)):
            h = Fr(1, 10**6)
            dq = (psi_bounds(x + h, a)[0] - psi_bounds(x - h, a)[1]) / (2 * h)
            ok &= abs(dq - (1 / (1 + x * x) - 1 / (1 + a * a))) < Fr(1, 10**9)
    check("C2 the x-derivative of psi is p - q (difference quotient, outward)", ok)

    # (4)
    ok = ok_w = ok_dq = True
    for j in range(1, 60):
        a = Fr(j, 7)
        left = 2 / (1 + 4 * a * a) + 1 / (1 + a * a) - 3 * (1 - a * a) / (1 + a * a) ** 2
        ok &= left == e_prime(a)
        ok_w &= left == 16 * a**4 / ((1 + 4 * a * a) * (1 + a * a) ** 2)
        h = Fr(1, 10**6)
        dq_lo = (e_bounds(a + h)[0] - e_bounds(a - h)[1]) / (2 * h)
        dq_hi = (e_bounds(a + h)[1] - e_bounds(a - h)[0]) / (2 * h)
        ok_dq &= abs(dq_lo - left) < Fr(1, 10**9) and abs(dq_hi - left) < Fr(1, 10**9)
    check("C3 (4): the two closed forms of e'(a) agree exactly, a = 1/7 ... 59/7", ok)
    check("C3 (4): e'(a) against a difference quotient of e (outward)", ok_dq)
    wrong("(4) with 16 a^4 in place of 18 a^4", ok_w)
    lo0, hi0 = e_bounds(Fr(0))
    check("C3 e(0) = 0", lo0 == 0 == hi0)

    # the remark after Lemma 5
    ok = True
    for _ in range(100):
        t, m, T = Fr(rng.randint(0, 40), 40), Fr(rng.randint(1, 39), 80), Fr(rng.randint(1, 30), 7)
        x, a = (2 * t - 1) * T, (1 - 2 * m) * T
        ok &= (x + a) ** 2 * (2 * a - x) / 3 == Fr(4, 3) * (t - m) ** 2 * (3 - 4 * m - 2 * t) * T**3
    for t, m in ((Fr(3, 10), Fr(1, 5)), (Fr(9, 10), Fr(3, 10)), (Fr(0), Fr(2, 5)), (Fr(1), Fr(1, 4))):
        for T in (Fr(1, 10), Fr(1, 100), Fr(1, 1000)):
            x, a = (2 * t - 1) * T, (1 - 2 * m) * T
            lo, hi = psi_bounds(x, a)
            lead = (x + a) ** 2 * (2 * a - x) / 3
            ok &= abs(lo - lead) <= 3 * T**5 and abs(hi - lead) <= 3 * T**5
    check("C4 psi(x, a) = (x+a)^2 (2a-x)/3 + O(T^5) and (x+a)^2 (2a-x)/3 = (4/3)(t-m)^2 (3-4m-2t) T^3", ok)


# --------------------------------------------------------------------------------------------------------------
# D. Lemma 6
# --------------------------------------------------------------------------------------------------------------
def part_d() -> None:
    section("D. Lemma 6 and its constants")
    ok = True
    for j in range(0, 80):
        a = Fr(j, 9)
        ok &= k_of(a) == (32 + 3 * a * a) / (6 * (1 + a * a))
        y = a * a
        ok &= k_of(a) == Fr(16, 3) - Fr(29, 6) * y / (1 + y)
    check("D1 k(a) = 1/2 + (29/6) q = (32 + 3a^2)/(6(1 + a^2)) = 16/3 - (29/6) y/(1+y)", ok)

    ok = ok5 = True
    h = Fr(1, 10**7)
    for a in (Fr(1, 5), Fr(1), Fr(5, 2), Fr(6)):
        q = 1 / (1 + a * a)
        k = k_of(a)
        for x in (Fr(-8), Fr(-1), Fr(-1, 3), Fr(0), Fr(2, 7), Fr(1), Fr(3), Fr(11)):
            p = 1 / (1 + x * x)
            dq = (nu(x + h, a) - nu(x - h, a)) / (2 * h)
            ok &= abs(dq - (p - q) * (2 * p + 2 * q - 1)) < Fr(1, 10**10)
            dq_xp = ((x + h) / (1 + (x + h) ** 2) - (x - h) / (1 + (x - h) ** 2)) / (2 * h)
            ok &= abs(dq_xp - (2 * p * p - p)) < Fr(1, 10**10)
            ok5 &= k * (p - q) - (p - q) * (2 * p + 2 * q - 1) == (p - q) * (Fr(3, 2) + Fr(17, 6) * q - 2 * p)
            ok5 &= (p - q) * (k + 1 - 2 * p - 2 * q) == (p - q) * (Fr(3, 2) + Fr(17, 6) * q - 2 * p)
    check("D2 the x-derivative of xp is 2p^2 - p and that of nu is (p - q)(2p + 2q - 1) (exact difference quotients)", ok)
    check("D2 (5): G' = (p - q)(k + 1 - 2p - 2q) = (p - q)(3/2 + (17/6) q - 2p), exact", ok5)

    ok = ok_w = ok_dq = True
    for j in range(1, 90):
        a = Fr(j, 11)
        y = a * a
        n2 = nu(2 * a, a)
        ok &= n2 == 18 * a**5 / ((1 + 4 * a * a) * (1 + a * a) ** 2) == a * e_prime(a)
        w = n2 / k_of(a)
        ok &= w == 108 * a**5 / ((1 + 4 * y) * (1 + y) * (32 + 3 * y))
        hh = Fr(1, 10**7)

        def w_of(b: Fr) -> Fr:
            return nu(2 * b, b) / k_of(b)

        dq = a * (w_of(a + hh) - w_of(a - hh)) / (2 * hh) / w
        ok_dq &= abs(dq - (5 - 8 * y / (1 + 4 * y) - 2 * y / (1 + y) - 6 * y / (32 + 3 * y))) < Fr(1, 10**9)
    check("D3 nu(2a, a) = 18 a^5/((1+4a^2)(1+a^2)^2) = a e'(a); w = nu(2a,a)/k(a) = 108 a^5/((1+4y)(1+y)(32+3y)), exact", ok)
    check("D3 a w'/w = 5 - 8y/(1+4y) - 2y/(1+y) - 6y/(32+3y) (exact difference quotient)", ok_dq)

    # (6)
    def left6(y: Fr) -> Fr:
        return Fr(17, 6) * y / (1 + y) - 8 * y / (1 + 4 * y)

    def right6(y: Fr) -> Fr:
        return Fr(1, 3) + 6 * y / (32 + 3 * y)

    def l_closed(y: Fr) -> Fr:
        return (y / (1 + y)) * ((Fr(10, 3) * y - Fr(31, 6)) / (1 + 4 * y))

    ys = [Fr(j, 50) for j in range(0, 5001)] + [Fr(10**e) for e in range(3, 9)]
    ok = all(left6(y) == l_closed(y) for y in ys[::37])
    check("D4 the left side of (6) equals l(y) = [y/(1+y)] [(10y/3 - 31/6)/(1+4y)], exact", ok)
    ok = all(left6(y) < right6(y) for y in ys)
    check("D4 (6) holds for y = 0, 1/50, ..., 100 and y = 10^3 ... 10^8, exact", ok)
    ok = all(5 - 8 * y / (1 + 4 * y) - 2 * y / (1 + y) - 6 * y / (32 + 3 * y) <= Fr(16, 3) - Fr(29, 6) * y / (1 + y) for y in ys)
    check("D4 a w'/w <= k on the same values of y, exact", ok)
    ok = all(l_closed(y) <= 0 for y in ys if y <= Fr(31, 20)) and all(l_closed(y) > 0 for y in ys if y > Fr(31, 20))
    big = [y for y in ys if y >= Fr(31, 20)]
    ok &= all(l_closed(big[i]) < l_closed(big[i + 1]) for i in range(len(big) - 1)) and all(l_closed(y) < Fr(5, 6) for y in big)
    ok &= all(right6(ys[i]) < right6(ys[i + 1]) for i in range(len(ys) - 1))
    check("D4 l(y) <= 0 for y <= 31/20; l grows after that and stays below 5/6; the right side of (6) grows", ok)
    check("D4 constant: l(3.6) < 0.35", l_closed(dec("3.6")) < dec("0.35"), f"l(3.6) = {float(l_closed(dec('3.6'))):.6f}")
    check("D4 constant: the right side of (6) at y = 31/20 is above 1/3 + 0.25", right6(Fr(31, 20)) > Fr(1, 3) + dec("0.25"))
    check("D4 constant: 1/3 + 21.6/42.8 > 0.837 > 5/6, and it is the right side at y = 3.6", right6(dec("3.6")) == Fr(1, 3) + dec("21.6") / dec("42.8") and right6(dec("3.6")) > dec("0.837") > Fr(5, 6))
    check("D4 constant: 0.35 < 1/3 + 0.25", dec("0.35") < Fr(1, 3) + dec("0.25"))
    wrong("(6) with 29/6 in place of 17/6 on the left", all(Fr(29, 6) * y / (1 + y) - 8 * y / (1 + 4 * y) <= right6(y) for y in ys))
    wrong("l(3.6) < 0.34", l_closed(dec("3.6")) < dec("0.34"))

    # G(2a) >= 0 and the whole lemma on a grid (outward)
    viol = 0
    a_grid = [Fr(1, 1000), Fr(1, 100)] + [Fr(j, 20) for j in range(1, 401)] + [Fr(50), Fr(200), Fr(1000)]
    for a in a_grid:
        viol += k_of(a) * e_bounds(a)[0] - nu(2 * a, a) <= 0
    check(f"D5 G(2a) = k e(a) - nu(2a, a) > 0 (outward) for {len(a_grid)} values of a from 1/1000 to 1000", viol == 0)

    a_grid = [Fr(1, 1000), Fr(1, 100)] + [Fr(j, 8) for j in range(1, 201)] + [Fr(217, 100), Fr(11, 5), Fr(23, 10), Fr(30), Fr(50), Fr(100), Fr(1000)]
    u_grid = [Fr(-1000), Fr(-100), Fr(-20), Fr(-5), Fr(-3), Fr(-2), Fr(-3, 2), Fr(-11, 10), Fr(-101, 100), Fr(-99, 100), Fr(-9, 10), Fr(-1, 2), Fr(-1, 5)] + [Fr(j, 10) for j in range(0, 21)] + [Fr(199, 100)]
    x_abs = [Fr(j, 20) for j in range(0, 13)] + [Fr(519, 1000), Fr(577, 1000)]
    viol = points = 0
    least_ratio = None
    for a in a_grid:
        k = k_of(a)
        xs = [a * u for u in u_grid] + [x for x in x_abs if x <= 2 * a]
        for x in xs:
            lo, _ = psi_bounds(x, a)
            gval = k * lo - nu(x, a)
            points += 1
            viol += gval < 0 or lo <= 0
            if lo > 0:
                ratio = gval / lo
                least_ratio = ratio if least_ratio is None else min(least_ratio, ratio)
    check(f"D6 Lemma 6 (outward): nu <= k psi at {points} points, a from 1/1000 to 1000, x from -1000a to 2a", viol == 0, f"violations {viol}")
    print(f"   least value of (k psi - nu)/psi on the grid: {float(least_ratio):.4f}")
    rng = random.Random(66)
    viol = 0
    for _ in range(3000):
        a = Fr(rng.randint(1, 3000), 100)
        x = a * Fr(rng.randint(-3000, 200), 100)
        if x == -a:
            continue
        lo, _ = psi_bounds(x, a)
        viol += lo <= 0 or k_of(a) * lo - nu(x, a) < 0
    check("D6 Lemma 6 (outward) at 3000 random points, a up to 30, x from -30a to 2a", viol == 0, f"violations {viol}")
    a = Fr(1, 100)
    k4 = Fr(1, 2) + 4 / (1 + a * a)
    wrong("Lemma 6 with k = 1/2 + 4q: holds at a = 1/100, x = 2a", k4 * e_bounds(a)[1] - nu(2 * a, a) >= 0)
    k2 = Fr(1, 2) + 2 / (1 + a * a)
    wrong("Lemma 6 with k = 1/2 + 2q: holds at a = 1/100, x = 0", k2 * psi_bounds(Fr(0), a)[1] - nu(Fr(0), a) >= 0)
    wrong("Lemma 6 for x = 3a at a = 1/10 (psi is negative there, nu <= k psi)", k_of(Fr(1, 10)) * psi_bounds(Fr(3, 10), Fr(1, 10))[1] - nu(Fr(3, 10), Fr(1, 10)) >= 0)

    # constants of the part G(x_0) >= 0
    check("D7 q < 3/17 means a^2 > 14/3, and then a > 2.16", 1 / (1 + Fr(14, 3)) == Fr(3, 17) and dec("2.16") ** 2 < Fr(14, 3))
    check("D7 p >= 3/4 means x^2 <= 1/3", 1 / (1 + Fr(1, 3)) == Fr(3, 4))
    # m_0 = (pi/6) sqrt 3 = arctan(1/sqrt 3) sqrt 3
    m0_lo = PI_LO / 6 * sqrt_lo(Fr(3))
    m0_hi = PI_HI / 6 * sqrt_hi(Fr(3))
    check(f"D7 constant: m_0 = (pi/6) sqrt 3 > 0.9068 (m_0 in [{float(m0_lo):.7f}, {float(m0_hi):.7f}])", m0_lo > dec("0.9068"))
    wrong("m_0 > 0.9070", m0_hi > dec("0.9070"))
    viol = 0
    for j in range(1, 578):
        x = Fr(j, 1000)  # 0 < x <= 0.577 < 1/sqrt 3
        viol += atan_lo(x) < dec("0.9068") * x
    viol += Fr(577, 1000) ** 2 * 3 >= 1
    check("D7 arctan x >= 0.9068 x for x = 0.001 ... 0.577 (outward)", viol == 0)
    m0 = dec("0.9068")
    check("D7 constants in c: m_0/2 >= 0.4534, 29 m_0/6 - 3/2 >= 2.88, 17/6 <= 2.84 (with m_0 = 0.9068)", m0 / 2 >= dec("0.4534") and 29 * m0 / 6 - Fr(3, 2) >= dec("2.88") and Fr(17, 6) <= dec("2.84"))
    ok = True
    for j in range(0, 301):
        q = Fr(j, 1700)  # 0 <= q <= 3/17
        c_val = (Fr(1, 2) + 29 * q / 6) * (m0 - q) - q + 2 * q * q
        ok &= c_val == m0 / 2 + (29 * m0 / 6 - Fr(3, 2)) * q - Fr(17, 6) * q * q
        ok &= c_val >= dec("0.4534") + dec("2.88") * q - dec("2.84") * q * q >= dec("0.4534")
    check("D7 c = (1/2 + 29q/6)(m_0 - q) - q + 2q^2 >= 0.4534 + 2.88 q - 2.84 q^2 >= 0.4534 for 0 <= q <= 3/17, exact", ok)
    # least value of 0.4534 x - x/(1+x^2) for x >= 0:  0.4534 x (1+x^2) - x + b (1+x^2) > 0 with b = 0.174
    # on [u, v]: the cubic is at least 0.4534 u^3 + b u^2 - 0.5466 v + b
    def cubic_ok(b: Fr, steps: int = 40000) -> bool:
        cA = dec("0.4534")
        cB = 1 - cA
        for i in range(steps):
            u, v = Fr(2 * i, steps), Fr(2 * (i + 1), steps)
            if cA * u**3 + b * u * u - cB * v + b <= 0:
                return False
        return cA * 4 > cB  # for x >= 2: 0.4534 x^3 > 0.5466 x

    check("D7 constant: 0.4534 x - x/(1+x^2) > -0.174 for all x >= 0 (exact, 40000 intervals on [0, 2])", cubic_ok(dec("0.174")))
    x519 = dec("0.519")
    v519 = dec("0.4534") * x519 - x519 / (1 + x519 * x519)
    check(f"D7 its value at x = 0.519 is {float(v519):.6f}, between -0.174 and -0.1735", dec("-0.174") < v519 < dec("-0.1735"))
    wrong("the least value of 0.4534 x - x/(1+x^2) is above -0.1735", v519 > dec("-0.1735"))
    # V on a grid, with the true arctan
    viol = 0
    for jq in range(0, 31):
        q = Fr(3 * jq, 17 * 30) if jq < 30 else Fr(3, 17) - Fr(1, 10**6)
        k = Fr(1, 2) + 29 * q / 6
        for jx in range(1, 58):
            x = Fr(jx, 100)
            v_lo = k * (atan_lo(x) - x * q) - x / (1 + x * x) - x * q * (1 - 2 * q)
            viol += v_lo <= dec("-0.174")
    check("D7 V > -0.174 (outward) for q = 0 ... 3/17 and x = 0.01 ... 0.57", viol == 0)
    # U
    a3 = atan_lo(Fr(3)) - dec("0.3")
    check(f"D7 constant: arctan 3 - 0.3 > 0.949 (lower bound {float(a3):.7f})", a3 > dec("0.949"))
    wrong("arctan 3 - 0.3 > 0.9491", atan_hi(Fr(3)) - dec("0.3") > dec("0.9491"))
    check("D7 constants: 0.949/2 = 0.4745, 29*0.949/6 >= 4.586, 4.586/2 = 2.293, 0.4745 - 1/(2*2.293) > 0.256", dec("0.949") / 2 == dec("0.4745") and 29 * dec("0.949") / 6 >= dec("4.586") and dec("4.586") / 2 == dec("2.293") and dec("0.4745") - 1 / (2 * dec("2.293")) > dec("0.256"))
    a216 = dec("2.16")
    v216 = atan_lo(a216) - a216 / (1 + a216 * a216)
    check(f"D7 constant: arctan a - aq at a = 2.16 is above 0.755 (lower bound {float(v216):.7f})", v216 > dec("0.755"))
    wrong("arctan a - aq at a = 2.16 is above 0.757", atan_hi(a216) - a216 / (1 + a216 * a216) > dec("0.757"))
    check(
        "D7 constants: 0.755/2 = 0.3775, 29*0.755/6 >= 3.649, 3.649/2 = 1.8245, 100/81 > 1.2345, 3.649/100 >= 0.0364, 2(3-1.8245)/9 <= 0.2613, 0.2613/1.2345 - 0.0364 < 0.1753, 0.3775 - 0.1753 > 0.202",
        dec("0.755") / 2 == dec("0.3775")
        and 29 * dec("0.755") / 6 >= dec("3.649")
        and dec("3.649") / 2 == dec("1.8245")
        and Fr(100, 81) > dec("1.2345")
        and dec("3.649") / 100 >= dec("0.0364")
        and 2 * (3 - dec("1.8245")) / 9 <= dec("0.2613")
        and dec("0.2613") / dec("1.2345") - dec("0.0364") < dec("0.1753")
        and dec("0.3775") - dec("0.1753") > dec("0.202"),
    )
    check("D7 0.256 - 0.174 > 0 and 0.202 - 0.174 > 0", dec("0.256") > dec("0.174") and dec("0.202") > dec("0.174"))
    viol = 0
    ok_alg = True
    least_u_hi = least_u_lo = None
    for j in range(0, 600):
        a = dec("2.1603") + Fr(j, 100) if j else dec("2.1603")
        if j >= 300:
            a = Fr(5 + (j - 300))
        q = 1 / (1 + a * a)
        k = k_of(a)
        u_lo = k * (atan_lo(a) - a * q) - 2 * a * q * (1 - q)
        if a >= 3:
            viol += u_lo <= dec("0.256")
            least_u_hi = u_lo if least_u_hi is None else min(least_u_hi, u_lo)
            ok_alg &= dec("0.4745") + q * (dec("4.586") - 2 * a * (1 - q)) == dec("0.4745") - (2 * a**3 - dec("4.586") * a * a - dec("4.586")) / (1 + a * a) ** 2
            ok_alg &= (2 * a**3 - dec("4.586") * a * a - dec("4.586")) / (1 + a * a) ** 2 <= 2 * max(a - dec("2.293"), 0) / (a * a) <= 1 / (2 * dec("2.293"))
        else:
            viol += u_lo <= dec("0.202")
            least_u_lo = u_lo if least_u_lo is None else min(least_u_lo, u_lo)
            ok_alg &= dec("0.3775") + q * (dec("3.649") - 2 * a * (1 - q)) == dec("0.3775") - (2 * a**3 - dec("3.649") * a * a - dec("3.649")) / (1 + a * a) ** 2
            ok_alg &= (1 + a * a) ** 2 >= Fr(100, 81) * a**4 and (1 + a * a) ** 2 <= 100
            ok_alg &= (2 * a**3 - dec("3.649") * a * a - dec("3.649")) / (1 + a * a) ** 2 <= 2 * (a - dec("1.8245")) / (dec("1.2345") * a * a) - dec("0.0364") < dec("0.1753")
    check(f"D7 U > 0.202 for 2.1603 <= a < 3 and U > 0.256 for 3 <= a <= 304 (outward; least values {float(least_u_lo):.4f} and {float(least_u_hi):.4f})", viol == 0)
    check("D7 the two rewritings of the bound for U and the chains of inequalities after them, exact on the grid", ok_alg)
    ok = True
    for a in (Fr(1, 2), Fr(2), Fr(7)):
        hh = Fr(1, 10**6)
        f_lo = lambda b: atan_lo(b) - b / (1 + b * b)  # noqa: E731
        f_hi = lambda b: atan_hi(b) - b / (1 + b * b)  # noqa: E731
        dq = (f_lo(a + hh) - f_hi(a - hh)) / (2 * hh)
        ok &= abs(dq - 2 * a * a / (1 + a * a) ** 2) < Fr(1, 10**9)
    check("D7 the derivative of arctan a - aq is 2 a^2 q^2 (difference quotient, outward)", ok)
    ok = all((a - b) / (a * a) <= 1 / (4 * b) for a in [Fr(j, 10) for j in range(1, 200)] for b in (dec("2.293"), dec("1.8245"), Fr(1)))
    check("D7 (a - b)/a^2 <= 1/(4b), exact on a grid", ok)


# --------------------------------------------------------------------------------------------------------------
# E, F, G. Lemmas 7 and 8, (7), (8), (9), E >= lam pi
# --------------------------------------------------------------------------------------------------------------
def part_efg() -> None:
    section("E-G. Lemma 7, Lemma 8, (7), (8), (9), and E >= lam pi")
    si_lo, si_hi = si_pi_bounds()
    check(f"E0 Si(pi) in [{float(si_lo):.10f}, {float(si_hi):.10f}]: 1.8519 < Si(pi) < 1.8520 and Si(pi) > 1.85 (outward)", dec("1.8519") < si_lo and si_hi < dec("1.8520") and si_lo > dec("1.85") and si_hi - si_lo < Fr(1, 10**20))
    wrong("Si(pi) > 1.86", si_hi > dec("1.86"))
    si_float = simpson(lambda y: math.sin(y) / y if y else 1.0, 0.0, math.pi, 2000)
    check("E0 float: the integral of sin(y)/y over (0, pi) agrees with the series", abs(si_float - float(si_lo)) < 1e-10)
    check(f"E0 pi in [{float(PI_LO):.12f}, ...], width below 10^-30, and arctan bounds agree with math.atan", PI_HI - PI_LO < Fr(1, 10**30) and abs(float(PI_LO) - math.pi) < 1e-15 and all(abs(float(atan_lo(Fr(j, 13))) - math.atan(j / 13)) < 1e-15 and atan_hi(Fr(j, 13)) - atan_lo(Fr(j, 13)) < Fr(1, 10**30) and atan_lo(Fr(j, 13)) <= atan_hi(Fr(j, 13)) for j in range(-40, 80)))

    rng = random.Random(3)
    lists = FIXED_LISTS + LONG_LISTS + random_lists(rng, 70)
    check("E0 all lists used here have max + 2m <= 3/2 and are not constant", all(top_of(rates) <= Fr(3, 2) and len(set(rates)) > 1 for rates in lists))

    # T Phi' <= k Phi and the monotone factor, for all lists (with or without a point where Phi = pi)
    viol = viol_mono = points = 0
    ok7 = ok9 = ok_sig = True
    for rates in lists:
        ph = Phase(rates)
        prev = None
        for T in [Fr(1, 50), Fr(1, 10), Fr(1, 3), Fr(2, 3), Fr(1), Fr(3, 2), Fr(2), Fr(3), Fr(5), Fr(8), Fr(13), Fr(40), Fr(200)]:
            a = ph.al * T
            lo, hi = ph.phi_bounds(T)
            points += 1
            if ph.nu_sum(T) > k_of(a) * lo or lo <= 0:
                viol += 1
                print("   E1 violation:", [str(t) for t in rates], "T =", T, "Phi >=", float(lo), "T Phi' =", float(ph.nu_sum(T)), "k =", float(k_of(a)))
            # (P/k)^2 exact
            val = ph.r_squared(T) / (1 + T * T) ** 2 / k_of(a) ** 2
            if prev is not None:
                viol_mono += val > prev
            prev = val
            # (7): -T (ln R)' by an exact difference quotient of R^2
            hh = Fr(1, 10**7)
            dq = -T * (ph.r_squared(T + hh) - ph.r_squared(T - hh)) / (2 * hh) / (2 * ph.r_squared(T))
            e_val = ph.e_of(T)
            ok7 &= abs(dq - e_val) < Fr(1, 10**8)
            # (9), first identity, exact; second identity with Phi in place of pi, outward
            q, tau = 1 / (1 + a * a), 1 / (1 + T * T)
            e9 = tau * sum(((ri * T + T) * ((T - ri * T) / (1 + (ri * T) ** 2) + (T + a) * q) for ri in ph.r), Fr(0))
            ok9 &= e9 == e_val
            ok9 &= sum((ri * T + T for ri in ph.r), Fr(0)) == ph.n * (T - a)
            b_lo = (atan_lo(T) - atan_hi(a)) / (T - a)
            b_hi = (atan_hi(T) - atan_lo(a)) / (T - a)
            s_lo = sum(((atan_lo(ri * T) + atan_lo(T)) - (ri * T + T) * b_hi for ri in ph.r), Fr(0))
            s_hi = sum(((atan_hi(ri * T) + atan_hi(T)) - (ri * T + T) * b_lo for ri in ph.r), Fr(0))
            ok9 &= s_lo <= hi and lo <= s_hi and s_hi - s_lo < Fr(1, 10**25)
            # E = 2 s (1 - s) sig with sig = -(d/ds) ln R = (1/2) sum c_j/(1 - c_j s), c_j = 1 - r_j^2 and 1 - al^2
            s = T * T / (1 + T * T)
            sig = Fr(0)
            for ri in ph.r:
                for cj in (1 - ri * ri, 1 - ph.al**2):
                    sig += Fr(1, 2) * cj / (1 - cj * s)
            ok_sig &= e_val == 2 * s * (1 - s) * sig and sig >= 0
            ok_sig &= all((1 + ri * ri * T * T) / (1 + T * T) == 1 - (1 - ri * ri) * s for ri in ph.r)
            # ln R is concave in s: R^2(s)^2 >= R^2(s - e) R^2(s + e), with R^2 as a function of s
            e = min(s, 1 - s) / 3

            def r2_of_s(sv: Fr) -> Fr:
                out = Fr(1)
                for rj in ph.r:
                    out *= (1 - (1 - rj * rj) * sv) * (1 - (1 - ph.al**2) * sv)
                return out

            ok_sig &= r2_of_s(s) == ph.r_squared(T) and r2_of_s(s) ** 2 >= r2_of_s(s - e) * r2_of_s(s + e)
    check(f"E1 T Phi' <= k(a) Phi and Phi > 0 (outward) at {points} points of {len(lists)} lists with max+2m <= 3/2", viol == 0, f"violations {viol}")
    check("E1 P/k does not increase along T = 1/50 ... 200 (squares compared exactly)", viol_mono == 0)
    # the three factors of P/k one by one
    ok = True
    grid_t = [Fr(j, 4) for j in range(0, 41)]
    for r in [Fr(j, 10) for j in range(-10, 11)]:
        vals = [(1 + r * r * T * T) / (1 + T * T) for T in grid_t]
        ok &= all(vals[i] >= vals[i + 1] for i in range(40))
    for al in [Fr(j, 20) for j in range(1, 20)]:
        vals = [(1 + al * al * T * T) / (1 + T * T) for T in grid_t]
        ok &= all(vals[i] > vals[i + 1] for i in range(40))
        vals = [6 / (32 + 3 * al * al * T * T) for T in grid_t]
        ok &= all(vals[i] > vals[i + 1] for i in range(40))
    check("E1 the factors (1 + r^2 T^2)/(1 + T^2) for |r| <= 1, (1 + a^2)/(1 + T^2) and 6/(32 + 3a^2) for 0 < al < 1 do not increase in T, exact", ok)
    al = Fr(3, 2)
    wrong("(1 + a^2)/(1 + T^2) falls in T also for al = 3/2", all((1 + al * al * grid_t[i] ** 2) / (1 + grid_t[i] ** 2) >= (1 + al * al * grid_t[i + 1] ** 2) / (1 + grid_t[i + 1] ** 2) for i in range(40)))
    check("F1 (7): E = sum (p_i + q - 2 tau) equals -T (ln R)' (exact difference quotient of R^2)", ok7)
    check("G1 (9): E = tau sum (x_i + T)[(T - x_i) p_i + (T + a) q] exactly; sum (x_i + T) = n(T - a); Phi = sum (x_i + T)[A(x_i) - B] (outward)", ok9)
    check("F1 (1 + r^2 T^2)/(1 + T^2) = 1 - (1 - r^2) s, E = 2 s (1 - s) sig with sig = -(d/ds) ln R >= 0, and R^2 is log-concave in s, exact", ok_sig)
    bad = Phase([Fr(1), Fr(3, 10), Fr(3, 10)])
    T = Fr(1, 10)
    wrong("T Phi' <= k Phi for the rates 1, 3/10, 3/10 (max + 2m > 3/2) at T = 1/10", bad.nu_sum(T) <= k_of(bad.al * T) * bad.phi_bounds(T)[0])
    ph = Phase(FIXED_LISTS[0])
    T = Fr(1, 50)
    wrong("T Phi' <= 2.9 Phi at T = 1/50 for the first list", ph.nu_sum(T) <= dec("2.9") * ph.phi_bounds(T)[1])

    # exp(-y) >= (2 - y)/(2 + y)
    ok = all(exp_hi(Fr(j, 100)) * (2 - Fr(j, 100)) <= 2 + Fr(j, 100) for j in range(0, 200))
    check("F2 exp(-y) >= (2 - y)/(2 + y) for y = 0, 0.01, ..., 1.99 (outward; for y >= 2 the right side is <= 0)", ok)
    ok = all(abs(float(exp_hi(Fr(j, 10))) - math.exp(j / 10)) < 1e-12 * math.exp(j / 10) for j in range(0, 30))
    check("F2 the bound for exp agrees with math.exp", ok)
    wrong("exp(-y) >= (3 - y)/(3 + y) at y = 1", 1 / exp_hi(Fr(1)) >= Fr(2, 4))

    # lists for which Phi reaches pi
    reach = 0
    with_lam = 0
    ok_l7 = ok_l8 = ok_8 = ok_elam = ok_g = ok_term = True
    wrong_l8 = True
    wrong_l7 = True
    least8 = least_l8 = None
    for rates in lists:
        ph = Phase(rates)
        t1 = first_pi(ph)
        if t1 is None:
            # then g > 0 since sin(Phi) > 0 everywhere
            ok_g &= g_fast(rates) > 0
            continue
        reach += 1
        th1 = math.atan(t1)
        eps = 1e-9
        head = simpson(lambda th: ph.big_r(math.tan(th)) * math.cos(th) * math.sin(ph.phi(math.tan(th))) / math.sin(th), eps, th1, 4000)
        tail = simpson(lambda th: ph.big_r(math.tan(th)) * math.cos(th) / math.sin(th), th1, math.pi / 2 - eps, 4000)
        a1 = ph.alf * t1
        q = 1 / (1 + a1 * a1)
        k1 = 0.5 + 29 * q / 6
        p1 = ph.p(t1)
        s1 = t1 * t1 / (1 + t1 * t1)
        tau = 1 - s1
        e_val = sum(1 / (1 + (ri * t1) ** 2) + q - 2 * tau for ri in ph.rf)
        si = float(si_lo)
        ok_l7 &= head >= p1 * si / k1 * (1 - 1e-9)
        wrong_l7 &= head >= 1.0 * si / (16 / 3)  # P and k at T = 0 in place of T_1
        ok_l8 &= tail < p1 / (2 * s1 + e_val / 2)
        wrong_l8 &= tail < p1 / (2 * s1 + e_val)
        margin8 = 2 * s1 + e_val / 2 - k1 / si
        ok_8 &= margin8 >= 0
        least8 = margin8 if least8 is None else min(least8, margin8)
        rel = (p1 / (2 * s1 + e_val / 2) - tail) / p1
        least_l8 = rel if least_l8 is None else min(least_l8, rel)
        big_k = k1 / 1.85
        lam = (2 / math.pi) * (big_k - 2 * s1)
        if lam > 0:
            with_lam += 1
            ok_elam &= e_val >= lam * math.pi
            # (10) for every trial, at T_1
            for ri in ph.rf:
                x = ri * t1
                lhs = tau * ((t1 - x) / (1 + x * x) + (t1 + a1) * q)
                a_x = (math.atan(x) + math.atan(t1)) / (x + t1) if x + t1 > 1e-12 else tau
                b_val = (math.atan(t1) - math.atan(a1)) / (t1 - a1)
                ok_term &= lhs >= lam * (a_x - b_val) - 1e-12
        # R(s) <= R_1 exp(-sig (s - s_1)) for s >= s_1
        sig = e_val / (2 * s1 * (1 - s1))
        r1 = ph.big_r(t1)
        for j in range(1, 20):
            s = s1 + (1 - s1) * j / 20
            tt = math.sqrt(s / (1 - s))
            ok_l8 &= ph.big_r(tt) <= r1 * math.exp(-sig * (s - s1)) * (1 + 1e-9)
        # the conclusion: g = (2/pi)(head + signed tail) > 0
        gval = float(g_fast(rates))
        ok_g &= gval > 0 and gval >= (2 / math.pi) * (head - tail) - 1e-9
    check(f"E2 float: {reach} lists reach Phi = pi; {len(lists) - reach} do not (for these g > 0 exactly)", reach >= 20 and ok_g)
    check("E2 float: Lemma 7, the integral over (0, T_1) is at least P_1 Si(pi)/k(a_1)", ok_l7)
    check(f"F3 float: Lemma 8, the integral over (T_1, infinity) is below P_1/(2 s_1 + E/2) (least room, relative to P_1: {least_l8:.2e}); R <= R_1 exp(-sig(s - s_1))", ok_l8)
    check(f"G2 float: (8) holds at T_1 (least value of 2 s_1 + E/2 - k/Si(pi): {least8:.3f})", ok_8)
    check(f"G2 float: E >= lam pi and (10) for every trial at T_1, for the {with_lam} lists with lam > 0", ok_elam and ok_term and with_lam >= 8)
    wrong("Lemma 8 with E in place of E/2", wrong_l8)
    wrong("Lemma 7 with P(0)/k(0) in place of P_1/k(a_1)", wrong_l7)


# --------------------------------------------------------------------------------------------------------------
# H. Lemma 9
# --------------------------------------------------------------------------------------------------------------
def big_k_of(q: Fr, divisor: Fr = Fr(185, 100)) -> Fr:
    return (29 * q / 6 + Fr(1, 2)) / divisor


def part_h() -> None:
    section("H. Lemma 9: (10), (11), cases, constants, the table")
    # the grid: lam > 0 forces a^2 < 5/3
    a_grid = [Fr(1, 50), Fr(1, 10), Fr(1, 5), Fr(3, 10), Fr(2, 5), Fr(9, 20), Fr(23, 50), Fr(1, 2), Fr(3, 5), Fr(7, 10), Fr(71, 100), Fr(3, 4), Fr(79, 100), Fr(4, 5), Fr(17, 20), Fr(9, 10), Fr(1), Fr(11, 10), Fr(6, 5), Fr(5, 4), Fr(129, 100)]
    mults = [Fr(10001, 10000), Fr(101, 100), Fr(21, 20), Fr(6, 5), Fr(3, 2), Fr(19, 10), Fr(2), Fr(21, 10), Fr(5, 2), Fr(3), Fr(5), Fr(10), Fr(30), Fr(100), Fr(1000)]
    viol10 = viol11 = viol_h = viol_first = viol_mono = viol_neg = 0
    points = neg_second = 0
    least11 = least10 = None
    not_noticed_div1 = True
    for a in a_grid:
        q = 1 / (1 + a * a)
        big_k = big_k_of(q)
        for mult in mults:
            T = a * mult
            s = T * T / (1 + T * T)
            tau = 1 - s
            # the wrong variant K = k(a) (divisor 1 in place of 1.85)
            for divisor, is_wrong in ((Fr(185, 100), False), (Fr(1), True)):
                kk = big_k_of(q, divisor)
                if kk - 2 * s <= 0:
                    continue
                lam_hi = 2 / PI_LO * (kk - 2 * s)
                top = min(2 * a, T)
                xs = sorted(set([-T + (top + T) * Fr(j, 24) for j in range(25)] + [-a, Fr(0), min(a, top), top, -a / 2, -a * Fr(99, 100)]))
                b_lo = (atan_lo(T) - atan_hi(a)) / (T - a)
                b_hi = (atan_hi(T) - atan_lo(a)) / (T - a)
                prev_h = None
                for x in xs:
                    p = 1 / (1 + x * x)
                    lhs = tau * ((T - x) * p + (T + a) * q)
                    if x == -T:
                        a_lo = a_hi = tau
                    else:
                        a_lo = (atan_lo(x) + atan_lo(T)) / (x + T)
                        a_hi = (atan_hi(x) + atan_hi(T)) / (x + T)
                    diff_hi = a_hi - b_lo
                    holds10 = diff_hi <= 0 or lhs >= lam_hi * diff_hi
                    if is_wrong:
                        not_noticed_div1 &= holds10
                        continue
                    points += 1
                    viol10 += not holds10
                    if x < -a:
                        viol_first += not (a_hi <= b_lo)  # A(x) <= B
                    if x > -a:
                        big_h = p * (1 - x / T) + q * (1 + a / T)
                        angle_hi = atan_hi(x) + atan_hi(a)
                        angle_lo = atan_lo(x) + atan_lo(a)
                        viol11 += not (big_h >= lam_hi * angle_hi)
                        rel = (big_h - lam_hi * angle_hi) / big_h
                        least11 = rel if least11 is None else min(least11, rel)
                        # A(x) - B <= cos(ga) sin(ga) (xi + be) = T/(1+T^2) (xi + be)
                        viol_h += not (diff_hi <= T / (1 + T * T) * angle_lo + Fr(1, 10**25))
                        if lhs > 0 and diff_hi > 0:
                            rel10 = (lhs - lam_hi * diff_hi) / lhs
                            least10 = rel10 if least10 is None else min(least10, rel10)
                        if x >= 0:
                            if prev_h is not None:
                                viol_mono += big_h > prev_h
                            prev_h = big_h
                        else:
                            h0 = 1 + q * (1 + a / T)
                            if a * T > 1:  # this is sin(ga + 2 be) < sin(ga)
                                neg_second += 1
                                viol_neg += not (big_h >= 2 * q * (1 + a / T) >= 2 * q)
                                viol_neg += not (s >= q and q > dec("0.3749") and lam_hi < dec("0.5623"))
                                viol_neg += not (atan_hi(a) < dec("0.913") and lam_hi * atan_hi(a) < dec("0.514") < 2 * q)
                            else:
                                viol_neg += not (big_h >= h0)
    check(f"H1 (10) holds (outward) at {points} points (a, T, x) with lam > 0: a from 1/50 to 1.29, T from 1.0001a to 1000a, x from -T to min(2a, T)", viol10 == 0, f"violations {viol10}")
    check("H1 (11): H(xi) >= lam (xi + be) at the points with x > -a (outward)", viol11 == 0, f"violations {viol11}")
    print(f"   least room in (11), relative to H: {float(least11):.4f}; in (10), relative to its left side: {float(least10):.4f}")
    check("H1 A(x) <= B for x < -a, and A(x) - B <= sin(ga) cos(ga) (xi + be) for x > -a (outward)", viol_first == 0 and viol_h == 0)
    check(f"H1 case xi < 0: H(xi) >= H(0) if aT <= 1; if aT > 1 ({neg_second} points): H >= 2q(1 + a/T), s >= q, q > 0.3749, lam < 0.5623, be < 0.913, lam be < 0.514 < 2q", viol_neg == 0, f"violations {viol_neg}")
    check("H1 case xi >= 0: H does not increase in x (exact)", viol_mono == 0)
    wrong("(10) with K = k(a_1) in place of k(a_1)/1.85", not_noticed_div1)
    rng = random.Random(77)
    viol = done = 0
    least_r = None
    while done < 3000:
        a = Fr(rng.randint(1, 129), 100)
        T = a * (1 + Fr(rng.randint(1, 400), 100)) if rng.random() < 0.7 else a * rng.randint(5, 2000)
        q, s = 1 / (1 + a * a), T * T / (1 + T * T)
        if big_k_of(q) - 2 * s <= 0:
            continue
        done += 1
        lam_hi = 2 / PI_LO * (big_k_of(q) - 2 * s)
        top = min(2 * a, T)
        x = -T + (top + T) * Fr(rng.randint(0, 1000), 1000)
        p = 1 / (1 + x * x)
        lhs = (1 - s) * ((T - x) * p + (T + a) * q)
        a_hi = (atan_hi(x) + atan_hi(T)) / (x + T) if x > -T else 1 - s
        b_lo = (atan_lo(T) - atan_hi(a)) / (T - a)
        viol += not (a_hi - b_lo <= 0 or lhs >= lam_hi * (a_hi - b_lo))
        if x > -a:
            big_h = p * (1 - x / T) + q * (1 + a / T)
            viol += not (big_h >= lam_hi * (atan_hi(x) + atan_hi(a)))
            rel = (big_h - lam_hi * (atan_hi(x) + atan_hi(a))) / big_h
            least_r = rel if least_r is None else min(least_r, rel)
    check(f"H1 (10) and (11) at 3000 random points with lam > 0 (outward; least room in (11), relative to H: {float(least_r):.4f})", viol == 0, f"violations {viol}")

    # trigonometric rewritings, float
    ok = True
    rng = random.Random(9)
    for _ in range(400):
        ga = rng.uniform(0.05, 1.5)
        be = rng.uniform(0.01, ga - 0.01) if ga > 0.03 else 0.01
        xi = rng.uniform(-be + 1e-3, ga)
        T, a, x = math.tan(ga), math.tan(be), math.tan(xi)
        tau, p, q = 1 / (1 + T * T), 1 / (1 + x * x), 1 / (1 + a * a)
        ok &= abs(tau * (T - x) * p - math.cos(ga) * math.cos(xi) * math.sin(ga - xi)) < 1e-12
        ok &= abs(tau * (T + a) * q - math.cos(ga) * math.cos(be) * math.sin(ga + be)) < 1e-12

        def h(th: float) -> float:
            return (ga + th) * math.cos(th) / math.sin(ga + th)

        a_x = (math.atan(x) + math.atan(T)) / (x + T)
        b_val = (math.atan(T) - math.atan(a)) / (T - a)
        ok &= abs((a_x - b_val) - math.cos(ga) * (h(xi) - h(-be))) < 1e-10
        w = ga + xi
        ok &= abs(h(xi) - (math.cos(ga) * w / math.tan(w) + w * math.sin(ga))) < 1e-10
        ok &= (h(xi + 1e-6) - h(xi - 1e-6)) / 2e-6 <= math.sin(ga) + 1e-6
        ok &= abs(math.cos(be) * math.sin(ga + be) / math.sin(ga) - q * (1 + a / T)) < 1e-10
        big_h = (math.cos(xi) * math.sin(ga - xi) + math.cos(be) * math.sin(ga + be)) / math.sin(ga)
        ok &= abs(big_h - (p * (1 - x / T) + q * (1 + a / T))) < 1e-10
        ok &= abs(q - math.cos(be) ** 2) < 1e-12 and abs(T * T / (1 + T * T) - math.sin(ga) ** 2) < 1e-12
        ok &= (math.sin(ga + 2 * be) < math.sin(ga)) == (a * T > 1) or abs(a * T - 1) < 1e-9
    ok &= all((w + 1e-6) / math.tan(w + 1e-6) < w / math.tan(w) for w in [0.01 * j for j in range(1, 313)])
    check("H2 float: the rewritings with ga, be, xi; h(th) = cos(ga) w cot w + w sin(ga); h' <= sin(ga); w cot w falls on (0, pi)", ok)

    # constants of the case xi < 0
    c1 = Fr(29, 6) / Fr(185, 100)
    c2 = Fr(1, 2) / Fr(185, 100)
    check("H3 constants: 29/(6*1.85) < 2.6127 and 1/(2*1.85) < 0.2703", c1 < dec("2.6127") and c2 < dec("0.2703"))
    wrong("29/(6*1.85) < 2.6126", c1 < dec("2.6126"))
    qmin = Fr(32, 10) / (Fr(29, 6) + Fr(37, 10))
    check(f"H3 (29/6) q + 1/2 > 3.7 (1 - q) means q > {qmin}, which is above 0.3749", qmin == Fr(3, 8) and qmin > dec("0.3749"))
    r_hi = sqrt_hi((1 - dec("0.3749")) / dec("0.3749"))  # tan(be) < this
    check(f"H3 constant: q > 0.3749 gives be < 0.913 (upper bound {float(atan_hi(r_hi)):.6f})", atan_hi(r_hi) < dec("0.913"))
    wrong("q > 0.3749 gives be < 0.9117", atan_lo(sqrt_lo((1 - dec("0.3749")) / dec("0.3749"))) < dec("0.9117"))
    check("H3 constants: 2.6127 - 2 = 0.6127; (2/pi)(0.6127 + 0.2703) < 0.5623; 0.5623*0.913 < 0.514 < 2*0.3749", 2 / PI_LO * (dec("0.6127") + dec("0.2703")) < dec("0.5623") and dec("0.5623") * dec("0.913") < dec("0.514") < 2 * dec("0.3749"))
    wrong("(2/pi)(0.6127 + 0.2703) < 0.5621", 2 / PI_HI * (dec("0.6127") + dec("0.2703")) < dec("0.5621"))

    # case I
    def big_m_bounds(T: Fr) -> tuple[Fr, Fr]:
        return (atan_lo(T) + 2 * atan_lo(T / 2)) / PI_HI, (atan_hi(T) + 2 * atan_hi(T / 2)) / PI_LO

    viol = 0
    least = None
    t_grid = [Fr(j, 200) for j in range(1, 1201)] + [Fr(j) for j in range(7, 60)] + [Fr(1000)]
    for T in t_grid:
        y = T * T
        m_lo, m_hi = big_m_bounds(T)
        viol += not (atan_hi(T) <= 2 * atan_lo(T / 2) + Fr(1, 10**25))  # arctan T <= 2 arctan(T/2)
        for q in (1 / (1 + y), 4 / (4 + y), (1 / (1 + y) + 4 / (4 + y)) / 2):
            val = big_k_of(q) - 2 * y / (1 + y)
            bound = m_hi * val if val > 0 else m_lo * val
            viol += not (q >= bound)
            rel = (q - bound) / q
            least = rel if least is None else min(least, rel)
    check(f"H4 case I (outward): q >= M (K - 2s) at q = 1/(1+y), 4/(4+y) and their mean, T = 0.005 ... 6, 7 ... 59, 1000 (least room, relative to q: {float(least):.4f})", viol == 0)
    viol = 0
    for a in a_grid:
        for rho in (Fr(1, 2), Fr(3, 5), Fr(3, 4), Fr(9, 10), Fr(999, 1000)):
            T = a / rho
            m_lo, _ = big_m_bounds(T)
            angle_hi = 2 / PI_LO * (atan_hi(T) + atan_hi(a))
            viol += not (angle_hi <= (1 + rho) * m_lo + Fr(1, 10**25))
            viol += not (atan_hi(a) <= rho * 2 * atan_lo(T / 2) + Fr(1, 10**25))
    check("H4 case I (outward): (2/pi)(xi + be) <= (1 + rho) M and arctan a <= 2 rho arctan(T/2) for rho = a/T in [1/2, 1)", viol == 0)
    check("H4 constants: 2.6127 + 0.2703 = 2.883, 0.2703 - 2 = -1.7297, 3 * 1.7297 = 5.1891", dec("2.6127") + dec("0.2703") == dec("2.883") and dec("0.2703") - 2 == dec("-1.7297") and 3 * dec("1.7297") == dec("5.1891"))
    # the largest value of T (2.883 - 1.7297 T^2) is (2/3) 2.883 sqrt(2.883/5.1891)
    peak_sq = Fr(4, 9) * dec("2.883") ** 2 * dec("2.883") / dec("5.1891")
    check(f"H4 constant: the largest value of T(2.883 - 1.7297 T^2) is below 1.4327 (it is {math.sqrt(float(peak_sq)):.6f})", peak_sq < dec("1.4327") ** 2)
    wrong("the largest value of T(2.883 - 1.7297 T^2) is below 1.4326", peak_sq < dec("1.4326") ** 2)
    check("H4 constant: (2/pi) 1.4327 < 0.913", 2 / PI_LO * dec("1.4327") < dec("0.913"))
    viol = 0
    for T in t_grid:
        y = T * T
        _, m_hi = big_m_bounds(T)
        viol += not (m_hi <= 2 * T / PI_LO)
        val = dec("2.883") - dec("1.7297") * y
        viol += not (val <= 0 or m_hi * val <= 1)
        viol += not ((1 + y) * (big_k_of(1 / (1 + y)) - 2 * y / (1 + y)) <= val)
    check("H4 first end q = 1/(1+y): M <= 2T/pi, (1+y)(K - 2s) <= 2.883 - 1.7297 y, and M(2.883 - 1.7297 y) <= 1 (outward)", viol == 0)

    # second end and the table
    def b_printed(T: Fr) -> Fr:
        y = T * T
        return dec("5.532") - dec("1.7297") * y + 6 / (1 + y)

    def b_long(T: Fr) -> Fr:
        y = T * T
        return dec("10.4508") + dec("0.2703") * (4 + y) - 2 * y * (4 + y) / (1 + y)

    def b_true(T: Fr) -> Fr:
        y = T * T
        return (4 + y) * (big_k_of(4 / (4 + y)) - 2 * y / (1 + y))

    ok = all(b_printed(T) == b_long(T) and b_true(T) <= b_printed(T) for T in t_grid)
    ok &= dec("2.6127") * 4 == dec("10.4508")
    ok &= all(b_printed(t_grid[i]) > b_printed(t_grid[i + 1]) for i in range(1199))
    check("H5 the two forms of b(T) agree; b falls; the true (4+y)(K - 2s) is at most b(T), exact", ok)
    m1_lo, m1_hi = big_m_bounds(Fr(1))
    d1_lo, d1_hi = Fr(13, 10) / PI_HI, Fr(13, 10) / PI_LO
    check(f"H5 constants: M(1) < 0.5452 (it is {float(m1_hi):.6f}); M'(1) = 1.3/pi is between 0.4138 and 0.4139 (it is {float(d1_lo):.6f})", m1_hi < dec("0.5452") and dec("0.4138") < d1_lo and d1_hi < dec("0.4139"))
    wrong("M(1) < 0.5451", m1_hi < dec("0.5451"))
    ok = True
    hh = Fr(1, 10**6)
    dq = (big_m_bounds(1 + hh)[0] - big_m_bounds(1 - hh)[1]) / (2 * hh)
    ok &= abs(dq - d1_lo) < Fr(1, 10**9)

    def tangent_hi(v: Fr) -> Fr:
        return dec("0.5452") + (dec("0.4139") if v >= 1 else dec("0.4138")) * (v - 1)

    ok &= all(big_m_bounds(T)[1] <= tangent_hi(T) for T in t_grid)
    check("H5 M'(1) = 1.3/pi (difference quotient) and M(T) lies below the tangent at T = 1, with the rounded constants (outward)", ok)
    ends = ["0", ".5", ".6", ".69", ".76", ".83", ".9", ".97", "1.05", "1.15", "1.3", "1.6", "2.1"]
    printed = ["3.91", "3.76", "3.89", "3.92", "3.96", "3.98", "3.97", "3.96", "3.94", "3.91", "3.85", "2.80"]
    rows = []
    ok_table = ok_round = ok_own = True
    largest_own = Fr(0)
    for i, text in enumerate(printed):
        u, v = dec(ends[i]), dec(ends[i + 1])
        product = tangent_hi(v) * b_printed(u)
        ok_table &= b_printed(u) > 0 and product <= dec(text) < 4
        ok_round &= dec(text) - Fr(1, 100) < product
        own = big_m_bounds(v)[1] * b_true(u)  # sup of M b over [u, v] is at most this, without the tangent and the rounded constants
        ok_own &= own < 4
        largest_own = max(largest_own, own)
        rows.append(f"[{ends[i]},{ends[i + 1]}] {float(product):.4f}<={text}")
    check("H5 the table: tangent(v) * b(u) <= the printed bound < 4 in all 12 columns (exact, rounded constants as in the proof)", ok_table)
    check("H5 the table: each printed bound is the product rounded up to two places", ok_round)
    print("   table recomputed: " + "; ".join(rows))
    check(f"H5 own bound M(v) b_true(u) < 4 in all 12 columns (outward; largest {float(largest_own):.4f})", ok_own)
    check("H5 the columns cover [0, 2.1] without a gap and b(2.1) < 0", b_printed(dec("2.1")) < 0 and ends[0] == "0" and ends[-1] == "2.1")
    viol = 0
    for T in t_grid:
        _, m_hi = big_m_bounds(T)
        viol += not (b_true(T) <= 0 or m_hi * b_true(T) < 4)
    check("H5 directly: M(T) (4+y)(K - 2s) < 4 at q = 4/(4+y) for all T of the grid (outward)", viol == 0)
    u, v = dec(".83"), dec(".9")
    wrong("the column [.83, .9] with the bound 3.97", tangent_hi(v) * b_printed(u) <= dec("3.97"))
    wrong("one column [.6, .9] is enough (bound below 4)", tangent_hi(dec(".9")) * b_printed(dec(".6")) < 4)

    # case II
    ok = True
    for a in a_grid + [Fr(2, 3), Fr(1, 3)]:
        for uu in (Fr(1, 100), Fr(1, 7), Fr(1, 3)):
            if uu >= 1 / (2 * a):
                continue
            T = 1 / uu
            x = 2 * a
            big_h = (1 / (1 + x * x)) * (1 - x / T) + (1 / (1 + a * a)) * (1 + a / T)
            ok &= big_h == (1 - 2 * a * uu) / (1 + 4 * a * a) + (1 + a * uu) / (1 + a * a)
            u2 = uu / 2
            h2 = (1 - 2 * a * u2) / (1 + 4 * a * a) + (1 + a * u2) / (1 + a * a)
            ok &= (big_h - h2) / (uu - u2) == a * (2 * a * a - 1) / ((1 + a * a) * (1 + 4 * a * a))
            ok &= T * T / (1 + T * T) == 1 / (1 + uu * uu)
            ok &= 2 * T * T / (1 + T * T) >= 8 * a * a / (1 + 4 * a * a)
    check("H6 (12): H at x = 2a, its derivative in u = 1/T, s = 1/(1+u^2), and 2s >= 8a^2/(1+4a^2) for T > 2a, exact", ok)

    def w_hi(a_sq: Fr) -> Fr:
        root = sqrt_hi(a_sq)
        return 2 / PI_LO * (atan_hi(2 * root) + atan_hi(root))

    check("H6 constants, a^2 in [1/2, 3/4]: H_0 >= 1/4 + 4/7 > 0.821", 1 / (1 + 4 * Fr(3, 4)) + 1 / (1 + Fr(3, 4)) == Fr(1, 4) + Fr(4, 7) > dec("0.821"))
    check(f"H6 constant: w < 1.1212 at a^2 = 3/4 (it is {float(w_hi(Fr(3, 4))):.6f})", w_hi(Fr(3, 4)) < dec("1.1212"))
    check(f"H6 constant: K < 2.0121 at a^2 = 1/2 (it is {float(big_k_of(Fr(2, 3))):.6f})", big_k_of(Fr(2, 3)) < dec("2.0121"))
    check("H6 constants: 2s >= 4/3 at a^2 = 1/2; 1.1212 (2.0121 - 4/3) < 0.7611 < 0.821", 8 * Fr(1, 2) / 3 == Fr(4, 3) and dec("1.1212") * (dec("2.0121") - Fr(4, 3)) < dec("0.7611") < dec("0.821"))
    check("H6 constants, a^2 in [3/4, 1]: H_0 >= 1/5 + 1/2 = 0.7", Fr(1, 5) + Fr(1, 2) == dec("0.7"))
    check(f"H6 constant: w < 1.2049 at a = 1 (it is {float(w_hi(Fr(1))):.6f})", w_hi(Fr(1)) < dec("1.2049"))
    check(f"H6 constant: K < 1.7633 at a^2 = 3/4 (it is {float(big_k_of(Fr(4, 7))):.6f})", big_k_of(Fr(4, 7)) < dec("1.7633"))
    check("H6 constants: 2s >= 3/2 at a^2 = 3/4; 1.2049 (1.7633 - 1.5) < 0.32 < 0.7", 8 * Fr(3, 4) / 4 == Fr(3, 2) and dec("1.2049") * (dec("1.7633") - dec("1.5")) < dec("0.32") < dec("0.7"))
    check(f"H6 constants, a^2 >= 1: K < 1.577 (it is {float(big_k_of(Fr(1, 2))):.6f}) and 2s >= 8/5 = 1.6", big_k_of(Fr(1, 2)) < dec("1.577") < Fr(8, 5))
    wrong("w < 1.2048 at a = 1", w_hi(Fr(1)) < dec("1.2048") and 2 / PI_HI * (atan_lo(Fr(2)) + atan_lo(Fr(1))) < dec("1.2048"))
    wrong("K < 1.7631 at a^2 = 3/4", big_k_of(Fr(4, 7)) < dec("1.7631"))
    wrong("w < 2 can be improved to w < 1 for all a", all(w_hi(Fr(j * j, 100)) < 1 for j in range(1, 30)))
    # case II on a grid, a^2 > 1/2: H_0 > w (K - 2s) with 2s replaced by 8a^2/(1+4a^2)
    viol = 0
    for j in range(0, 200):
        a_sq = Fr(1, 2) + Fr(j, 100)
        k_val = big_k_of(1 / (1 + a_sq))
        s2 = 8 * a_sq / (1 + 4 * a_sq)
        h0 = 1 / (1 + 4 * a_sq) + 1 / (1 + a_sq)
        if k_val - s2 > 0:
            viol += not (h0 > w_hi(a_sq) * (k_val - s2))
        if a_sq >= 1:
            viol += k_val - s2 > 0
    check("H6 case II, a^2 > 1/2 (outward): H_0 > w (K - 8a^2/(1+4a^2)) for a^2 = 0.5 ... 2.49; for a^2 >= 1 the bracket is negative", viol == 0)


# --------------------------------------------------------------------------------------------------------------
# I. Theorem 2
# --------------------------------------------------------------------------------------------------------------
def part_i() -> None:
    section("I. Theorem 2")

    def cu(p: Fr) -> Fr:
        return p * (1 - p) * (1 - 2 * p)

    ok = ok_w = True
    for i in range(0, 21):
        for j in range(0, 21):
            c, t = Fr(i, 20), Fr(j, 20)
            big_l = cu(c) - cu(t) - (c - t) * (1 - 6 * t + 6 * t * t)
            ok &= big_l == (c - t) ** 2 * (2 * c + 4 * t - 3)
            ok_w &= big_l == (c - t) ** 2 * (2 * c + 2 * t - 3)
            ok &= (big_l > 0) == (c != t and c + 2 * t > Fr(3, 2))
    check("I1 (13): cu(c) - cu(t) - (c - t) cu'(t) = (c - t)^2 (2c + 4t - 3), and it is > 0 exactly if c + 2t > 3/2 (c != t), exact", ok)
    wrong("(13) with 2c + 2t - 3", ok_w)
    hh = Fr(1, 10**7)
    ok = all(abs((cu(p + hh) - cu(p - hh)) / (2 * hh) - (1 - 6 * p + 6 * p * p)) < Fr(1, 10**10) for p in (Fr(0), Fr(1, 3), Fr(7, 10), Fr(1)))
    check("I1 cu'(p) = 1 - 6p + 6p^2", ok)

    ok = True
    for T in (Fr(1, 5), Fr(1), Fr(3)):
        cosv = (1 - T * T) / (1 + T * T)
        sinv = 2 * T / (1 + T * T)
        for p in (Fr(0), Fr(1, 4), Fr(2, 3), Fr(1)):
            ok &= (1 - p + p * cosv) ** 2 + (p * sinv) ** 2 == 1 - 2 * p * (1 - p) * (1 - cosv)
    check("I2 |1 - p + p exp(iv)|^2 = 1 - 2p(1-p)(1 - cos v), exact", ok)
    ok = all(1 - math.cos(v) >= 2 * v * v / math.pi**2 - 1e-15 for v in [math.pi * j / 500 for j in range(501)])
    ok &= all(1 - z <= math.exp(-z) for z in [j / 100 for j in range(0, 51)])
    check("I2 float: 1 - cos v >= 2v^2/pi^2 on [0, pi]; 1 - z <= exp(-z)", ok)
    ok = True
    for p in [j / 20 for j in range(1, 21)]:
        for v in (0.2, 0.1, 0.05, 0.025):
            arg = math.atan2(p * math.sin(v), 1 - p + p * math.cos(v))
            ok &= abs(arg - p * v + float(cu(Fr(p).limit_denominator(1000))) * v**3 / 6) <= 0.2 * v**5
    check("I2 float: the argument of 1 - p + p exp(iv) is pv - cu(p) v^3/6 + O(v^5), uniformly in p", ok)

    # the sign for large n, and the limit (14)
    ok = True
    notes = []
    for c, t in ((Fr(1), Fr(3, 10)), (Fr(4, 5), Fr(2, 5)), (Fr(3, 5), Fr(1, 2)), (Fr(1), Fr(13, 50))):
        big_l = float((c - t) ** 2 * (2 * c + 4 * t - 3))
        beta = float(t * (1 - t))
        limit = -(big_l / (3 * math.pi)) * math.sqrt(math.pi) / (4 * beta**1.5)
        ratios = []
        for n in (100, 400, 1600):
            gval = float(g_one_high(c, t, n))
            ratios.append(n**1.5 * gval / limit)
        notes.append(f"c={c}, t={t}: n^1.5 g / limit = " + ", ".join(f"{r:.4f}" for r in ratios))
        ok &= abs(ratios[2] - 1) < abs(ratios[1] - 1) < abs(ratios[0] - 1) or abs(ratios[2] - 1) < 0.01
        ok &= abs(ratios[2] - 1) < 0.25 and ratios[2] > 0
        ok &= g_one_high(c, t, 1600) < 0
    for note in notes:
        print("   " + note)
    check("I3 exact g < 0 at n = 1600 for four pairs with c + 2t > 3/2; float: n^(3/2) g approaches the limit in (14)", ok)
    wrong("g < 0 for c = 1, t = 1/5 (c + 2t < 3/2), n = 400", g_one_high(Fr(1), Fr(1, 5), 400) < 0)
    wrong("the limit (14) with L/(6 pi) in place of L/(3 pi) (ratio near 1 at n = 1600)", abs(1600**1.5 * float(g_one_high(Fr(1), Fr(3, 10), 1600)) / (-(0.098 / (6 * math.pi)) * math.sqrt(math.pi) / (4 * 0.21**1.5)) - 1) < 0.25)
    # the last statements: mean <= B
    c, t, n = Fr(1), Fr(13, 50), 1600
    m = (c + (n - 1) * t) / n
    check(f"I4 c = 1, t = 13/50, n = 1600: mean = {float(m):.5f} < 0.2605 and g < 0, so 'mean <= B' is not enough for B = 0.2605", m < dec("0.2605") and g_one_high(c, t, n) < 0)
    c, t, n = Fr(1), Fr(1, 4), 1600
    m = (c + (n - 1) * t) / n
    check(f"I4 c = 1, t = 1/4, n = 1600: mean = {float(m):.6f} < 0.2505 and g < 0", m < dec("0.2505") and g_one_high(c, t, n) < 0)

    # I5 float: |f(v)| <= exp(-d n v^2), the dominating function and the pointwise limit of the proof of (14)
    ok_mod = ok_dom = ok_lim = True
    for cf, tf in ((1.0, 0.3), (0.8, 0.4), (0.6, 0.5)):
        big_l = (cf - tf) ** 2 * (2 * cf + 4 * tf - 3)
        d = tf * (1 - tf) / math.pi**2
        sups = []
        for n in (100, 400, 1600, 6400):
            mf = tf + (cf - tf) / n

            def f_of(v: float) -> complex:
                z = complex(math.cos(v), math.sin(v))
                return (1 - cf + cf * z) * (1 - tf + tf * z) ** (n - 1) * (1 - mf + mf / z) ** n

            sup = 0.0
            for j in range(1, 2001):
                v = math.pi * j / 2000
                fv = f_of(v)
                ok_mod &= abs(fv) <= math.exp(-d * n * v * v) * (1 + 1e-9)
                if v <= 1.0:
                    x = v * math.sqrt(n)
                    sup = max(sup, n * abs(fv.imag) / math.tan(v / 2) / (x * x * math.exp(-d * x * x)))
            sups.append(sup)
            if n == 6400:
                for x in (0.5, 1.0, 2.0, 3.0):
                    v = x / math.sqrt(n)
                    val = n * f_of(v).imag / math.tan(v / 2)
                    target = -(big_l / 3) * x * x * math.exp(-tf * (1 - tf) * x * x)
                    ok_lim &= abs(val - target) <= 0.05 * abs(target)
        print(f"   c={cf}, t={tf}: sup over v <= 1 of n |Im f| cot(v/2) / (x^2 exp(-d x^2)), n = 100, 400, 1600, 6400: " + ", ".join(f"{sv:.4f}" for sv in sups))
        ok_dom &= max(sups) <= 2 * big_l + 0.5 and sups[3] <= 1.05 * sups[2] + 1e-3
    check("I5 float: |f(v)| <= exp(-d n v^2) on (0, pi] with d = t(1-t)/pi^2, n = 100 ... 6400", ok_mod)
    check("I5 float: n |Im f(x/sqrt n)| cot(x/(2 sqrt n)) <= const x^2 exp(-d x^2) for x <= sqrt n, with a constant that does not grow with n", ok_dom)
    check("I5 float: n Im f(x/sqrt n) cot(x/(2 sqrt n)) is within 5% of -(L/3) x^2 exp(-t(1-t)x^2) at n = 6400, x = 0.5, 1, 2, 3", ok_lim)


# --------------------------------------------------------------------------------------------------------------
# J. Section 6: Darroch, Lemma 10, Proposition 3, Kleiner
# --------------------------------------------------------------------------------------------------------------
def delta_bounds(k: int) -> tuple[Fr, Fr, int]:
    """Kleiner's Delta_k, (1.2) and (1.3) of arXiv:2610.10664v1, as rational bounds."""
    d = 2
    while k >= 8 * d * d - 2 * d - 4:
        d += 1
    big_a = Fr((k + 1) * (k + 2))
    big_h = Fr(d * (d - 1))
    lo = (d * sqrt_lo(big_a) - k * sqrt_hi(big_h)) / (sqrt_hi(big_a) + sqrt_hi(big_h))
    hi = (d * sqrt_hi(big_a) - k * sqrt_lo(big_h)) / (sqrt_lo(big_a) + sqrt_lo(big_h))
    return lo, hi, d


def int_law(vec: tuple[int, ...], d: int) -> list[int]:
    law = [1]
    for r in vec:
        new = [0] * (len(law) + 1)
        for j, pj in enumerate(law):
            new[j] += pj * (d - r)
            new[j + 1] += pj * r
        law = new
    return law


def part_j() -> None:
    section("J. Section 6: Darroch's theorem as used, Lemma 10, Proposition 3, Kleiner's theorem as used")
    rng = random.Random(21)
    # (D) on grids
    viol = sums = 0
    for n, d in [(1, 12), (2, 12), (3, 12), (4, 10), (5, 6), (6, 5), (7, 4), (8, 3)]:
        for vec in itertools.combinations_with_replacement(range(d + 1), n):
            law = int_law(vec, d)
            sums += 1
            tot = sum(vec)  # mean = tot / d
            top = max(law)
            modes = [j for j, v in enumerate(law) if v == top]
            fl = tot // d
            viol += not all(mode in (fl, fl + 1) for mode in modes)
            if tot % d == 0:
                viol += modes != [fl]
            for r in range(0, n):
                if tot <= r * d:
                    viol += law[r] < law[r + 1]
            viol += not all(law[j] ** 2 >= law[j - 1] * law[j + 1] for j in range(1, n))
    check(f"J1 (D) for all {sums} sums of n <= 8 trials on grids: modes are floor(mean) or floor(mean)+1, one mode if the mean is an integer, log-concave, and E S <= r gives P(S=r) >= P(S=r+1)", viol == 0, f"violations {viol}")
    wrong("E S <= r + 1/2 gives P(S=r) >= P(S=r+1), for three trials with rates in quarters", all(int_law(vec, 4)[r] >= int_law(vec, 4)[r + 1] for vec in itertools.combinations_with_replacement(range(5), 3) for r in range(3) if 2 * sum(vec) <= (2 * r + 1) * 4))

    # Lemma 10
    ok = ok_w = True
    for _ in range(60):
        n = rng.randint(2, 7)
        rest = [Fr(rng.randint(0, 10), 10) for _ in range(n - 2)]
        m = Fr(rng.randint(1, 19), 20)
        ly = binomial_law(n, m)
        lw = law_of_sum(rest)

        def g_fixed(t1: Fr, t2: Fr) -> Fr:
            return g_def([t1, t2] + rest, theta=m)

        g00, g10, g01, g11 = g_fixed(Fr(0), Fr(0)), g_fixed(Fr(1), Fr(0)), g_fixed(Fr(0), Fr(1)), g_fixed(Fr(1), Fr(1))
        big_c = g11 - g10 - g01 + g00
        formula = sum(lw[w] * ((ly[w + 2] if w + 2 <= n else 0) - ly[w]) for w in range(len(lw)))
        ok &= big_c == formula and g10 == g01
        ok_w &= big_c == sum(lw[w] * ((ly[w + 1] if w + 1 <= n else 0) - ly[w]) for w in range(len(lw)))
        t1, t2 = Fr(rng.randint(0, 10), 10), Fr(rng.randint(0, 10), 10)
        ok &= g_fixed(t1, t2) == g00 + (g10 - g00) * (t1 + t2) + big_c * t1 * t2
        # h(x+1) - h(x) = P(Y = x) + P(Y = x+1)
        hval = [sum(ly[:x]) - sum(ly[x + 1 :]) for x in range(n + 1)]
        ok &= all(hval[x + 1] - hval[x] == ly[x] + ly[x + 1] for x in range(n))
        ok &= g_fixed(t1, t2) == sum(px * hval[x] for x, px in enumerate(law_of_sum([t1, t2] + rest)))
        # F = Y + (n - 2 - W), (16) and the mean of F
        k = n - 1
        lf = law_of_sum([m] * n + [1 - t for t in rest])
        ok &= len(lf) == 2 * k + 1
        ok &= big_c == lf[k + 1] - lf[k - 1]
        lfh = law_of_sum([m] * n + [1 - t for t in rest] + [Fr(1, 2)])
        ok &= lfh[k + 1] - lfh[k] == big_c / 2
        if True:
            tt1, tt2 = Fr(rng.randint(0, 10), 10), Fr(rng.randint(0, 10), 10)
            mm = (tt1 + tt2 + sum(rest, Fr(0))) / n
            lf2 = law_of_sum([mm] * n + [1 - t for t in rest])
            ok &= sum(j * pj for j, pj in enumerate(lf2)) == k - 1 + tt1 + tt2
    check("J2 Lemma 10: g = A + B(t1 + t2) + C t1 t2 with (15); h(x+1) - h(x); C = P(F=k+1) - P(F=k-1); (16); E F = k - 1 + t1 + t2; exact, 60 random cases", ok)
    wrong("(15) with P(Y = W+1) in place of P(Y = W+2)", ok_w)

    # C <= 0 under max + m <= 1/2 (and under Kleiner's weaker condition), the averaging step, Proposition 3
    deltas = {k: delta_bounds(k) for k in range(0, 12)}
    viol = cases = cases_k = viol_k = 0
    c_positive_seen = 0
    for n, d in [(2, 40), (3, 24), (4, 16), (5, 12), (6, 8), (7, 6)]:
        for vec in itertools.combinations_with_replacement(range(d + 1), n):
            if vec[0] == vec[-1]:
                continue
            tot = sum(vec)
            rates = [Fr(v, d) for v in vec]
            m = Fr(tot, n * d)
            small = 2 * (n * vec[-1] + tot) <= n * d  # max + m <= 1/2
            kleiner = Fr(vec[-1], d) + m <= deltas[n - 2][0]
            if not (small or kleiner):
                continue
            # C for the least and the greatest rate
            rest = rates[1:-1]
            lf = law_of_sum([m] * n + [1 - t for t in rest])
            k = n - 1
            big_c = lf[k + 1] - lf[k - 1]
            num = g_grid_numerator(vec, d)
            if small:
                cases += 1
                viol += big_c > 0 or num <= 0
            if kleiner:
                cases_k += 1
                viol_k += big_c > 0 or num <= 0
            # one averaging step
            mid = (rates[0] + rates[-1]) / 2
            new = sorted([mid, mid] + rest)
            viol += not (g_def(new) <= Fr(num, d**n * (n * d) ** n))
            viol += not (max(new) + m <= max(rates) + m and sum(new, Fr(0)) == sum(rates, Fr(0)))
            before = sum(((t - m) ** 2 for t in rates), Fr(0))
            after = sum(((t - m) ** 2 for t in new), Fr(0))
            viol += not (before - after == (rates[-1] - rates[0]) ** 2 / 2 and before - after >= before / (2 * n))
    check(f"J3 Proposition 3 on grids n = 2..7: {cases} lists with max + m <= 1/2 have C <= 0 and g > 0; one averaging step does not raise g, keeps max + m, and lowers sum (t_i - m)^2 by (t_2 - t_1)^2/2 >= 1/(2n) of it", viol == 0, f"violations {viol}")
    check(f"J3 the same under max + m <= Delta_(n-2): {cases_k} lists with C <= 0 and g > 0", viol_k == 0 and cases_k > cases)
    # the sign of C under weaker conditions
    found = False
    for vec in itertools.combinations_with_replacement(range(41), 2):
        if vec[0] == vec[-1]:
            continue
        m = Fr(sum(vec), 80)
        if Fr(vec[-1], 40) + m <= Fr(11, 10):
            lf = law_of_sum([m] * 2)
            found |= lf[2] - lf[0] > 0
    wrong("C <= 0 whenever max + m <= 11/10 (two rates in fortieths)", not found)
    six = [Fr(1, 5)] * 6 + [Fr(9, 10)]
    m = sum(six, Fr(0)) / 7
    lf = law_of_sum([m] * 7 + [Fr(4, 5)] * 5)
    wrong("C <= 0 for six rates 1/5 and one rate 9/10 (max + 2m = 3/2)", lf[7] - lf[5] <= 0)

    # the two cautions of section 6
    rates = [Fr(0), Fr(1, 2), Fr(1, 2), Fr(1, 2)]
    new = sorted([Fr(1, 4), Fr(1, 4), Fr(1, 2), Fr(1, 2)])
    m = sum(rates, Fr(0)) / 4
    check("J4 caution 1: for 0, 1/2, 1/2, 1/2 min + max is 1/2 and after one step 3/4, while max + m stays 7/8", min(rates) + max(rates) == Fr(1, 2) and min(new) + max(new) == Fr(3, 4) and max(rates) + m == max(new) + m == Fr(7, 8))
    rates = [Fr(1, 5)] * 6 + [Fr(9, 10)]
    new = [Fr(1, 5)] * 5 + [Fr(11, 20)] * 2
    check(f"J4 caution 2: six rates 1/5 and one 9/10 have max + 2m = 3/2, and one averaging step makes g larger ({float(g_def(rates)):.6f} -> {float(g_def(new)):.6f})", top_of(rates) == Fr(3, 2) and g_def(new) > g_def(rates) > 0)

    # Kleiner's Delta_k
    ok = True
    for k in range(0, 5001):
        lo, hi, d = delta_bounds(k)
        # (1.2): d_k = max(2, floor((9 + sqrt(8k + 33))/8)):  8d - 9 <= sqrt(8k+33) < 8d - 1
        d_formula = max(2, (9 + isqrt(8 * k + 33)) // 8)
        ok &= d == d_formula
        ok &= lo > Fr(1, 2) and hi - lo < Fr(1, 10**25) and hi <= 1 + Fr(1, 10**25)
        ok &= lo >= Fr(1, 2) + Fr(1, k + 3)  # the bound from Darroch's rule in section 9 of his paper
        if k >= 1:
            root = sqrt_lo(Fr(1, 2 * k))
            ok &= abs(lo - Fr(1, 2) - root) <= Fr(1, k)
    ok &= delta_bounds(0)[0] <= 1 <= delta_bounds(0)[1]
    ok &= [delta_bounds(k)[2] for k in (0, 23, 24, 61, 62, 115, 116)] == [2, 2, 3, 3, 4, 4, 5]
    check("J5 Kleiner's Delta_k for k = 0 ... 5000 (outward): above 1/2 (even >= 1/2 + 1/(k+3)), at most 1, Delta_0 = 1, |Delta_k - 1/2 - 1/sqrt(2k)| <= 1/k; d_k as in (1.2) and as in his section 9", ok)
    wrong("Delta_k >= 1/2 + 1/sqrt(2k) for k = 50", delta_bounds(50)[1] >= Fr(1, 2) + sqrt_lo(Fr(1, 100)))
    # Delta_k is the least value of phi_k(d) over d >= 2 (float)
    ok = True
    for k in range(1, 400):
        big_a = math.sqrt((k + 1) * (k + 2))
        best = min((d * big_a - k * math.sqrt(d * (d - 1))) / (big_a + math.sqrt(d * (d - 1))) for d in range(2, k + 3))
        ok &= abs(best - float(delta_bounds(k)[0])) < 1e-12
    check("J5 float: Delta_k is the least value of his phi_k(d), k = 1 ... 399", ok)
    # his theorem on grids: P(S = k+2) > P(S = k) implies E S > k + Delta_k
    viol = reversals = viol_zero = 0
    for n, d in [(2, 16), (3, 16), (4, 12), (5, 8), (6, 6), (7, 5), (8, 4)]:
        for vec in itertools.combinations_with_replacement(range(d + 1), n):
            law = int_law(vec, d)
            mean = Fr(sum(vec), d)
            for k in range(0, n - 1):
                if law[k + 2] > law[k]:
                    reversals += 1
                    viol += not (mean > k + deltas[k][1])
                    viol_zero += not (mean > k)
    check(f"J5 Kleiner's Theorem 1.1 for r = 2 on grids of n <= 8 trials: {reversals} cases with P(S=k+2) > P(S=k), all with E S > k + Delta_k", viol == 0, f"violations {viol}")
    # sharpness: Bin(k + d_k, q) with q a little above q_k
    ok = True
    for k in (1, 2, 5, 24, 30):
        lo, hi, d = delta_bounds(k)
        big_a, big_h = math.sqrt((k + 1) * (k + 2)), math.sqrt(d * (d - 1))
        q = Fr(big_a / (big_a + big_h)).limit_denominator(10**6) + Fr(1, 10**4)
        law = binomial_law(k + d, q)
        ok &= law[k + 2] > law[k] and (k + d) * q < k + hi + Fr(1, 100)
    check("J5 sharpness: Bin(k + d_k, q_k + 0.0001) has P(S=k+2) > P(S=k) and mean below k + Delta_k + 0.01, k = 1, 2, 5, 24, 30", ok)
    # PROOF.md calls Delta_r "the least number" D such that P(F=r+2) > P(F=r) implies E F > r + D.  The number D = 0 < Delta_r
    # has the same property (on the grids: no violation), so Delta_r is the greatest such number, not the least one.
    wrong("no number below Delta_r has the property 'P(F=r+2) > P(F=r) implies E F > r + D' (D = 0 tried on the grids)", viol_zero != 0)


def main() -> int:
    part_a()
    part_b()
    part_c()
    part_d()
    part_efg()
    part_h()
    part_i()
    part_j()
    print(f"wrong variants noticed: {NOTICED}")
    for name in FAILED_NAMES:
        print(f"FAILED: {name}")
    print(f"stratified_sampling_precedence_fable_check: {CHECKS} checks, {FAILS} failures")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
