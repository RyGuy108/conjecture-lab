"""Second check of the paper papers/pframe_polygon (account D, 2026-12-26).

The paper words some steps of problems/pframe_circle_ngon/PROOF.md differently and describes in words what verify.py
computes.  This program tests those passages from the definitions and from the text of the paper:

  A  Lemma 2.1: the differential equation, the recurrence, b_k = -b_(k-1), the ratio, the bounds w_j and D_k
  B  Lemma 2.3: the two sums
  C  Lemma 3.1 on configurations, and Lemma 3.3: R(Q)/Q is strictly increasing (as polynomials in sqrt Q)
  D  Proposition 4.1: every constant, the bound for the terms i >= 4 of kappa, the part n >= 2, and the conclusion
  E  Section 5 as the paper describes it: Table 1, the cut points, the boxes for N = 7
  F  Section 6 as the paper describes it: Table 2, Lemma 6.2, the number L of Lemma 6.3, the recursion for R_k
  G  Section 7: the two formulas for x^(-N/2) P(x), the configurations, F(m-1) = 0 and F(m-1+t) >= eta t

It imports nothing from problems/ and nothing from the paper's check_numbers.py.  It reads only the parameters in
result.json.  Parts in floating point are tests, not proofs.

    uv run python docs/review-d/pframe_paper_fable_check.py [--self-test] [RESULT_JSON]
"""

from __future__ import annotations

import cmath
import json
import math
import random
import sys
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path

MUT = ""  # the self-test sets this to a wrong variant of a statement
tests: Counter[str] = Counter()
wrong: Counter[str] = Counter()
PI = math.pi


def check(name: str, ok: bool) -> None:
    tests[name] += 1
    if not ok:
        wrong[name] += 1


# ---------------------------------------------------------------- A: Lemma 2.1


def f(theta: float, s: float) -> float:
    return abs(math.cos(theta / 2)) ** (2 * s)


def part_a() -> None:
    points = 1 << 13
    grid = [2 * PI * (i + 0.5) / points for i in range(points)]
    for s in (1.05, 1.5, 2.3, 3.7):
        values = [f(x, s) for x in grid]
        c = [sum(v * math.cos(k * x) for v, x in zip(values, grid)) / points for k in range(11)]
        for x in (0.3, 1.1, 2.0, 3.0, PI, 3.3, 5.5):
            h = 1e-5
            slope = (f(x + h, s) - f(x - h, s)) / (2 * h)
            check("A the differential equation (1 + cos) f' + s sin f = 0", abs((1 + math.cos(x)) * slope + s * math.sin(x) * f(x, s)) < 1e-7)
        for k in range(10):
            before = c[abs(k - 1)]
            check("A the recurrence (k+1+s) c_(k+1) + 2k c_k + (k-1-s) c_(k-1) = 0", abs((k + 1 + s) * c[k + 1] + 2 * k * c[k] + (k - 1 - s) * before) < 1e-6)
            factor = (s - k) / (s + k) if MUT == "ratio" and k else (s - k) / (s + k + 1)
            check("A the ratio c_(k+1)/c_k = (s-k)/(s+k+1), coefficients by the midpoint rule", abs(c[k + 1] - c[k] * factor) < 1e-6)
            closed = 4 ** (-s) * math.gamma(2 * s + 1) / (math.gamma(s + k + 1) * math.gamma(s - k + 1))
            check("A the closed form of c_k", abs(c[k] - closed) < 1e-6)
        check("A c_0 > 0 and k c_k small for large k", c[0] > 0 and abs(10 * c[10]) < 0.05)
    rng = random.Random(7)
    for _ in range(200):  # an identity of polynomials, tested in fractions
        s, k = Fraction(rng.randint(1, 99), rng.randint(1, 9)), rng.randint(-9, 9)
        lo, mid, hi = (Fraction(rng.randint(-99, 99), rng.randint(1, 9)) for _ in range(3))
        b_k = (s + k + 1) * hi - (s - k) * mid
        b_before = (s + k) * mid - (s - k + 1) * lo
        check("A b_k + b_(k-1) is the left side of the recurrence", b_k + b_before == (k + 1 + s) * hi + 2 * k * mid + (k - 1 - s) * lo)
    for m in range(2, 11):
        for step in range(0, 8):
            s = m - 1 + Fraction(step, 7)  # the ends s = m - 1 and s = m are included, for the equality
            inside = 0 < step < 7
            for j in range(1, m + 1):
                if s == m - 1 and j < m:
                    continue  # a factor has the denominator 0 there
                d = Fraction(1)
                for index in range(j, m):
                    d *= Fraction(s + index + 1, s - index)
                w = comb(2 * m, m - j)
                if inside:
                    check("A d_j >= w_j for m-1 < s < m", d >= w and (d > w or j == m))
                elif s == m:
                    check("A d_j = w_j at s = m", d == w)
            for k in range(m + 1, m + 40):
                signed, size = Fraction(1), Fraction(1)
                for index in range(m, k):
                    signed *= Fraction(s - index, s + index + 1)
                    size *= Fraction(index - s, index + s + 1)
                bound = Fraction(1, comb(k + m - 1, 2 * m - 1))
                if inside:
                    check("A the sign of d_k is (-1)^(k-m) and 0 < |d_k| < D_k", abs(signed) == size and (signed > 0) == ((k - m) % 2 == 0) and 0 < size < bound)
                elif s == m - 1:
                    check("A |d_k| = D_k at s = m - 1", size == bound)


# ---------------------------------------------------------------- B: Lemma 2.3


def part_b() -> None:
    for r in range(2, 10):
        for a in range(r, r + 6):
            last = a + 30
            first = sum(Fraction(1, comb(x, r)) for x in range(a, last + 1))
            check("B the sum of 1/C(x, r), as a partial sum", first == Fraction(r, r - 1) * (Fraction(1, comb(a - 1, r - 1)) - Fraction(1, comb(last, r - 1))))
            if r >= 4:
                second = sum(Fraction(x * (x - 1), comb(x, r)) for x in range(a, last + 1))
                rest = Fraction(1, comb(a - 3, r - 3)) - Fraction(1, comb(last - 2, r - 3))
                check("B the sum of x(x-1)/C(x, r), as a partial sum", second == Fraction(r * (r - 1) * (r - 2), r - 3) * rest)
    check("B (x+1)^2 <= 2x(x-1) for x >= 5, and not for x = 4", all((x + 1) ** 2 <= 2 * x * (x - 1) for x in range(5, 4000)) and 25 > 24)


# ---------------------------------------------------------------- C: Lemmas 3.1 and 3.3


def limits(n: int) -> tuple[int, int]:
    """(k_1, k_2) of Section 5."""
    m = n // 2
    if n <= 9:
        return 3 * n + m, 40 * n
    return (n, 40 * n) if n <= 12 else (n, 4 * n)


def in_b(k: int, n: int) -> bool:
    m = n // 2
    return k > m and ((k - m) % 2 == 0) == (k % n == 0)


def weight(k: int, m: int) -> Fraction:
    return Fraction(1, comb(k + m - 1, 2 * m - 1))


def configuration(rng: random.Random, n: int, noise: float) -> list[complex]:
    """n points on the circle with product 1: a regular n-gon with noise, or random points for a large noise."""
    angles = [2 * PI * j / n + rng.gauss(0, noise) for j in range(n)]
    mean = sum(angles) / n
    return [cmath.exp(1j * (a - mean)) for a in angles]


def normalised(z: list[complex]) -> list[complex]:
    product = 1 + 0j
    for x in z:
        product *= x
    turn = cmath.exp(-1j * cmath.phase(product) / len(z))
    return [x * turn for x in z]


def elementary(z: list[complex]) -> list[complex]:
    poly = [1 + 0j]
    for x in z:
        poly = [(poly[i] if i < len(poly) else 0) - x * (poly[i - 1] if i else 0) for i in range(len(poly) + 1)]
    return [(-1) ** k * poly[k] for k in range(len(z) + 1)]


def part_c_configurations() -> None:
    rng = random.Random(11)
    for n in range(5, 13):
        m = n // 2
        for noise in (0.01, 0.1, 0.4, 3.0, 3.0):
            z = normalised(configuration(rng, n, noise))
            e = elementary(z)
            top = 3 * n + m + 1
            power = [abs(sum(x**k for x in z)) for k in range(top)]
            s = power[: m + 1]
            big = [1.0] + [0.0] * (n - 1)
            for k in range(1, m + 1):
                big[k] = sum(s[i] * big[k - i] for i in range(1, k + 1)) / k
            for k in range(m + 1, n):
                big[k] = big[n - k]
            sigma = sum(big[1:])
            slack = 1e-9 * (1 + max(big))
            check("C product 1, e_N = 1 and e_(N-k) = conj e_k", abs(e[n] - 1) < 1e-9 and all(abs(e[n - k] - e[k].conjugate()) < 1e-9 for k in range(n + 1)))
            check("C |e_k| <= E_k", all(abs(e[k]) <= big[k] + slack for k in range(1, n)))
            gap = 0.0
            for k in range(m + 1, top):
                sums = sum(big[j] * power[k - j] for j in range(1, min(k, n)))
                if k < n:
                    check("C Lemma 3.1(a)", power[k] <= k * big[k] + sums + 1e-7)
                elif k % n:
                    check("C Lemma 3.1(b)", power[k] <= power[k - n] + sums + 1e-7)
                else:
                    gap += sums
                    check("C Lemma 3.1(c)", n * n - power[k] ** 2 <= 2 * n * gap + 1e-7)
                turns = (k + m) // n
                r = abs(k - turns * n)
                if r:
                    check("C Lemma 3.1(d), r not 0", power[k] <= power[r] + turns * n * sigma + 1e-7)
                else:
                    check("C Lemma 3.1(d), r = 0", n * n - power[k] ** 2 <= (turns * n * sigma) ** 2 + 1e-7)


def majorant(n: int, s: list[float], cap: bool) -> float:
    """The bound of Section 5 for the sum over B of D_k T_k, from bounds s[1..m] for |S_1|, ..., |S_m|: R without cap, the capped bound with it."""
    m = n // 2
    k1, k2 = limits(n)
    if cap:
        s = [0.0] + [min(x, n) for x in s[1:]]
    big = [1.0] + [0.0] * (n - 1)
    for k in range(1, m + 1):
        big[k] = sum(s[i] * big[k - i] for i in range(1, k + 1)) / k
    for k in range(m + 1, n):
        big[k] = big[n - k]
    sigma = sum(big[1:])
    power = [float(n)] + list(s[1:])
    gap = [0.0]
    for k in range(m + 1, k1):
        value = sum(big[j] * power[k - j] for j in range(1, min(k, n)))
        if k % n == 0:
            gap.append(gap[-1] + value)
            power.append(float(n))
            continue
        value += k * big[k] if k < n else power[k - n]
        power.append(min(value, n) if cap else value)
    total = 0.0
    for k in range(m + 1, k2):
        if not in_b(k, n):
            continue
        turns = (k + m) // n
        r = abs(k - turns * n)
        if k >= k1:
            bound = ((s[r] if r else 0.0) + turns * n * sigma) ** 2
        elif k % n:
            bound = power[k] ** 2
        else:
            bound = 2 * n * gap[turns]
        total += float(weight(k, m)) * (min(bound, n * n) if cap else bound)
    r = 2 * m - 1
    if cap:
        return total + n * n * float(Fraction(r, (r - 1) * comb(k2 + m - 2, r - 1)))
    return total + (s[m] + n * sigma) ** 2 * float(Fraction(2 * r * (r - 1) * (r - 2), n * n * (r - 3) * comb(k2 + m - 4, r - 3)))


def roots_of(n: int, q: float) -> list[float]:
    m = n // 2
    return [0.0] + [math.sqrt(q / comb(2 * m, m - j)) for j in range(1, m + 1)]


def q_star(n: int) -> Fraction:
    """The upper bound for Q* of Section 5.2: the terms k < k_2 and the tail from (2.9)."""
    m, (_, k2) = n // 2, limits(n)
    r = 2 * m - 1
    return n * n * (sum(weight(k, m) for k in range(m + 1, k2) if in_b(k, n)) + Fraction(r, (r - 1) * comb(k2 + m - 2, r - 1)))


def padd(a: list[float], b: list[float]) -> list[float]:
    return [(a[i] if i < len(a) else 0.0) + (b[i] if i < len(b) else 0.0) for i in range(max(len(a), len(b)))]


def pmul(a: list[float], b: list[float]) -> list[float]:
    out = [0.0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


def part_c_scaling() -> None:
    """Lemma 3.3: every U_k as a polynomial in x = sqrt Q, built as Section 3 says."""
    for n in range(6, 13):
        m = n // 2
        k1, k2 = limits(n)
        s = [[0.0]] + [[0.0, 1 / math.sqrt(comb(2 * m, m - j))] for j in range(1, m + 1)]
        big = [[1.0]] + [[0.0]] * (n - 1)
        for k in range(1, m + 1):
            total = [0.0]
            for i in range(1, k + 1):
                total = padd(total, pmul(s[i], big[k - i]))
            big[k] = [x / k for x in total]
        for k in range(m + 1, n):
            big[k] = big[n - k]
        sigma = [0.0]
        for k in range(1, n):
            sigma = padd(sigma, big[k])
        power = [[float(n)]] + s[1:]
        gap = [[0.0]]
        for k in range(m + 1, k1):
            value = [0.0]
            for j in range(1, min(k, n)):
                value = padd(value, pmul(big[j], power[k - j]))
            if k % n == 0:
                gap.append(padd(gap[-1], value))
                power.append([float(n)])
                continue
            power.append(padd(value, [k * x for x in big[k]] if k < n else power[k - n]))
        whole = [0.0]
        for k in range(m + 1, min(k2, k1 + 6 * n)):
            if not in_b(k, n):
                continue
            turns = (k + m) // n
            r = abs(k - turns * n)
            if k >= k1:
                root = padd(s[r] if r else [0.0], [turns * n * x for x in sigma])
                bound = pmul(root, root)
            elif k % n:
                bound = pmul(power[k], power[k])
            else:
                bound = [2 * n * x for x in gap[turns]]
            check("C every U_k has coefficients >= 0 and no term of degree below 2 in sqrt Q", min(bound) >= 0 and bound[0] == 0 and bound[1] == 0)
            if k == m + 1:
                product = 1 / math.sqrt(comb(2 * m, m - 1))  # E_1 s_m = Q / sqrt(w_1)
                check("C m + 1 is in B and below k_1, and U_(m+1) has the term (E_1 s_m)^2, of degree 4", in_b(k, n) and k < k1 and bound[4] >= product**2 * (1 - 1e-12))
            whole = padd(whole, [float(weight(k, m)) * x for x in bound])
        check("C R has a term of degree above 2, so R(Q)/Q is strictly increasing", any(x > 0 for x in whole[3:]) and whole[0] == 0 and whole[1] == 0)
    for n in list(range(6, 21)) + [40, 81]:
        cap = MUT == "cap"
        values = [majorant(n, roots_of(n, q), cap) / q for q in (0.01 * 1.3**i for i in range(41))]
        check("C R(Q)/Q is strictly increasing on a grid of Q", all(a < b for a, b in zip(values, values[1:])))
        capped = [majorant(n, roots_of(n, q), True) for q in (0.01 * 1.3**i for i in range(41))]
        check("C the capped bound does not decrease in Q and is at most R", all(a <= b * (1 + 1e-12) for a, b in zip(capped, capped[1:])) and all(majorant(n, roots_of(n, q), True) <= majorant(n, roots_of(n, q), False) * (1 + 1e-12) for q in (0.5, 3.0)))


# ---------------------------------------------------------------- D: Proposition 4.1


def special(n: int, u: float) -> list[float]:
    """The angles of the configuration of Section 7: e_m = e_(N-m) = u, and all other e_k with 0 < k < N are 0."""
    m = n // 2
    sign = (-1) ** m

    def real(theta: float) -> float:
        if n % 2:
            return math.sin(n * theta / 2) + sign * u * math.sin(theta / 2)
        return 2 * math.cos(m * theta) + sign * u

    marks = [(2 * j + 1) * PI / n for j in range(n + 1)] if n % 2 else [PI * j / m for j in range(n + 1)]
    angles = []
    for a, b in zip(marks, marks[1:]):
        for _ in range(200):
            mid = (a + b) / 2
            a, b = (a, mid) if real(a) * real(mid) <= 0 else (mid, b)
        angles.append(a)
    return angles


def part_d() -> None:
    def term(m: int, i: int) -> float:
        return m / (m - i) / math.sqrt(comb(2 * m, i))

    def rest(m: int) -> float:
        return m * (1 + math.log(m)) / math.sqrt(comb(2 * m, 4))

    start = 20 if MUT == "m20" else 40
    check("D the terms i = 1, 2, 3 of kappa at m = 40", term(start, 1) < 0.115 and term(start, 2) < 0.019 and term(start, 3) < 0.004)
    check("D the bound for the terms i >= 4 at m = 40", rest(start) < 0.150)
    check("D sigma' <= 1.3 sqrt(2m+3)/m <= 0.297", 1.3 * math.sqrt(2 * start + 3) / start <= 0.297)
    check("D (e^x - 1)/x <= 1.165 at x = 0.297; 2 * 1.165 * 1.3 <= 3.03; (2m+1) 3.03/m <= 6.16", math.expm1(0.297) / 0.297 <= 1.165 and 2 * 1.165 * 1.3 <= 3.03 and (2 * start + 1) * 3.03 / start <= 6.16)
    for m in range(start, 2001):
        second = math.sqrt(6) * (1 + math.log(m)) / m * math.sqrt(m**3 / ((2 * m - 1) * (m - 1) * (2 * m - 3)))
        check("D the displayed form of m (1 + ln m) / sqrt C(2m, 4)", abs(rest(m) - second) < 1e-12)
        check("D the four bounds decrease in m", all(term(m + 1, i) < term(m, i) for i in (1, 2, 3)) and rest(m + 1) < rest(m))
        check("D the sum of m/(m-i) over 4 <= i < m is at most m (1 + ln m)", sum(m / (m - i) for i in range(4, m)) <= m * (1 + math.log(m)))
        kappa = 1 + sum(m / (m - i) * math.exp(-0.5 * (math.lgamma(2 * m + 1) - math.lgamma(i + 1) - math.lgamma(2 * m - i + 1))) for i in range(1, m))
        check("D kappa < 1.3, computed in full", kappa < 1.3 and kappa <= 1 + term(m, 1) + term(m, 2) + term(m, 3) + rest(m))
        one = 7.16**2 * (1 / (2 * m) + 6 / ((2 * m + 1) * 2 * m * (2 * m - 2)))
        check("D the part n = 1 is at most 0.643 Q", one <= 0.643)
        factors = Fraction(666, 100) ** 2 / (4 * m * m) * 2 * (2 * m - 1) * (2 * m - 2) * (2 * m - 3) / (2 * m - 4)
        check("D the part n >= 2: C(4m-4, 2m-4) >= 2^(2m-4), the other factors < 100, together < 0.001", comb(4 * m - 4, 2 * m - 4) >= 2 ** (2 * m - 4) and factors < 100 and factors / comb(4 * m - 4, 2 * m - 4) < Fraction(1, 1000))
        check("D Q* <= 2m + 3 from (4.1)", (2 * m + 1) ** 2 * (Fraction(1, 2 * m) + Fraction(6, (2 * m + 1) * 2 * m * (2 * m - 2))) <= 2 * m + 3)
    for n in (80, 81, 90, 101, 160, 161):
        m = n // 2
        r = 2 * m - 1
        k2 = 6 * n
        star = n * n * (sum(weight(k, m) for k in range(m + 1, k2) if in_b(k, n)) + Fraction(r, (r - 1) * comb(k2 + m - 2, r - 1)))
        check("D m + 1 is in B, m + 2 is not, and Q* <= 2m + 3, from the definition", in_b(m + 1, n) and not in_b(m + 2, n) and star <= 2 * m + 3)
        q = math.sqrt(2 * m + 3)
        s = [0.0] + [q / math.sqrt(comb(2 * m, m - j)) for j in range(1, m + 1)]
        big = [1.0] + [0.0] * (n - 1)
        for k in range(1, m + 1):
            big[k] = sum(s[i] * big[k - i] for i in range(1, k + 1)) / k
        for k in range(m + 1, n):
            big[k] = big[n - k]
        sigma = sum(big[1:])
        prime = sum(s[k] / k for k in range(1, m + 1))
        check("D E_1 + ... + E_m <= e^sigma' - 1 and N sigma <= 6.16 q", sum(big[1 : m + 1]) <= math.expm1(prime) and n * sigma <= 6.16 * q)
        total = 0.0
        for k in range(m + 1, k2):
            if in_b(k, n):
                turns = (k + m) // n
                rem = abs(k - turns * n)
                check("D T_k <= Q (1 + 6.16 n)^2 from Lemma 3.1(d)", ((s[rem] if rem else 0.0) + turns * n * sigma) ** 2 <= q * q * (1 + 6.16 * turns) ** 2)
                total += float(weight(k, m)) * ((s[rem] if rem else 0.0) + turns * n * sigma) ** 2
        check("D the sum with the true E_k is at most 0.65 Q at Q = 2m + 3", total + 1e-9 <= 0.65 * q * q)
        if n > 101:
            continue
        # configurations with 0 < Q < Q*: those of Section 7, where S_1 = ... = S_(m-1) = 0 and Q = m^2 u^2 exactly
        for u in (0.01, 0.1, 0.2):
            z = [cmath.exp(1j * a) for a in special(n, u)]
            value = (m * u) ** 2
            power = [abs(sum(x**k for x in z)) ** 2 for k in range(3 * n)]
            lost = sum(float(weight(k, m)) * (n * n - power[k] if k % n == 0 else power[k]) for k in range(m + 1, 3 * n) if in_b(k, n))
            check("D on configurations with 0 < Q < Q*: the sum over B (k < 3N) is at most 0.65 Q", 0 < value < float(star) and max(power[1:m]) < 1e-18 and lost <= 0.65 * value)


# ---------------------------------------------------------------- E: Section 5

TABLE_5 = {
    6: ("6.205", "0.725", "0.589", "1.395 2.351 3.396 4.317 5.017 5.5 5.814 6.011 6.132 6.205"),
    7: ("9.728", "0.1", "0.903", ""),
    8: ("8.838", "3.439", "0.328", "8.838"),
    9: ("10.836", "2.644", "0.520", "4.655 6.78 8.909 10.836"),
    10: ("10.467", "10.467", "0.108", ""),
    11: ("12.749", "12.749", "0.391", ""),
    12: ("12.446", "12.446", "0.042", ""),
    20: ("20.270", "20.270", "0.005", ""),
    40: ("40.141", "40.141", "0.001", ""),
    81: ("82.087", "82.087", "0.014", ""),
}


def up3(x: float) -> Fraction:
    return Fraction(math.ceil(x * 1000 - 1e-7), 1000)


def part_e(record: dict) -> None:
    check("E the record goes to N = 81", record["n_max"] == 81)
    largest, capped_largest = (0.0, 0), 0.0
    below: list[int] = []  # rows of Table 1 whose Q* is printed below its value, against the caption
    for n in range(6, 82):
        cuts = [Fraction(x) for x in record["cuts"][str(n)]]
        star = q_star(n)
        first = majorant(n, roots_of(n, float(cuts[0])), False) / float(cuts[0])
        check("E R(q_0) <= q_0", first <= 1)
        steps = [majorant(n, roots_of(n, float(b)), True) / float(a) for a, b in zip(cuts, cuts[1:])]
        check("E the capped bound at q_(i+1) is at most q_i", all(x <= 1 for x in steps))
        capped_largest = max([capped_largest] + steps)
        if n != 7:
            check("E the last cut point is at least Q*", cuts[-1] >= star)
        if n >= 10:
            check("E one cut point for 10 <= N <= 81", len(cuts) == 1)
            largest = max(largest, (first, n))
        if n in TABLE_5:
            printed = TABLE_5[n]
            check("E Table 1: Q*, rounded up to three decimals", 0 <= Fraction(printed[0]) - star < Fraction(1, 1000))
            if Fraction(printed[0]) < star:
                below.append(n)
            check("E Table 1: q_0 and the further cut points", cuts == [Fraction(x) for x in [printed[1]] + printed[3].split()])
            check("E Table 1: R(q_0)/q_0, rounded up", up3(first) == Fraction(printed[2]))
    check("E 11, 1, 2 and 5 cut points for N = 6, 7, 8, 9", [len(record["cuts"][str(n)]) for n in (6, 7, 8, 9)] == [11, 1, 2, 5])
    check("E the largest R(q_0)/q_0 for N >= 10 is 0.391, for N = 11", largest[1] == 11 and up3(largest[0]) == Fraction("0.391"))
    check("E the largest quotient of the capped bound is 0.99998", round(capped_largest, 5) == 0.99998)
    # N = 7, item (c): boxes in (|S_1|, |S_2|, |S_3|); a box that fails is halved along the side with the largest w_j (h_j - l_j)^2.
    # For the first box all three sides tie exactly, so the number of boxes depends on rounding; each choice at a tie is tried.
    star, start, w = float(q_star(7)), float(Fraction(record["cuts"]["7"][0])), [15, 6, 1]
    counts = []
    for prefer in (0, 1, 2):
        stack = [((0.0, 0.0, 0.0), tuple(roots_of(7, star)[1:]))]
        count = 0
        while stack and count < 100000:
            low, high = stack.pop()
            least = sum(c * x * x for c, x in zip(w, low))
            if least >= star or sum(c * x * x for c, x in zip(w, high)) <= start:
                continue
            count += 1
            if majorant(7, [0.0, *high], True) <= least:
                continue
            i = max(range(3), key=lambda j: (round(w[j] * (high[j] - low[j]) ** 2, 9), j == prefer))
            mid = (low[i] + high[i]) / 2
            stack.append((low, (*high[:i], mid, *high[i + 1 :])))
            stack.append(((*low[:i], mid, *low[i + 1 :]), high))
        check("E N = 7: the boxes of item (c) all get settled", not stack)
        counts.append(count)
    print(f"        Table 1: Q* is printed below its value for N = {below}; N = 7: {counts} boxes for the three choices at a tie (the paper's program: 528)")
    print(f"        largest R(q_0)/q_0 for N >= 10: {largest[0]:.4f} (N = {largest[1]}); largest capped quotient {capped_largest:.6f}")


# ---------------------------------------------------------------- F: Section 6

TABLE_6 = [
    ("0", "1/50", "0.16", 1, 40, 3252),
    ("1/50", "1/20", "0.16", 1, 40, 8223),
    ("1/20", "3/40", "0.16", 1, 40, 6957),
    ("3/40", "1/10", "0.16", 1, 40, 6622),
    ("1/10", "1/8", "0.12", 1, 40, 7580),
    ("1/8", "3/20", "0.12", 1, 40, 5996),
    ("3/20", "1/5", "0.1", 1, 40, 8895),
    ("1/5", "1/4", "0.1", 1, 40, 4321),
    ("1/4", "13/40", "0.1", 1, 40, 3125),
    ("13/40", "2/5", "0.08", 1, 40, 1638),
    ("2/5", "9/20", "0.1", 2, 30, 900),
    ("9/20", "1/2", "0.1", 2, 30, 693),
    ("1/2", "7/10", "0.1", 2, 20, 803),
    ("7/10", "1", "0.1", 2, 20, 241),
]


def size_of(k: int, t: float) -> float:
    """|d_k| for N = 5 and k >= 2."""
    value = 1.0
    for index in range(2, k):
        value *= (index - 1 - t) / (index + 2 + t)
    return value


def lemma_62(t1: float, t2: float, rho: float) -> float:
    """The 40 inequalities of Lemma 6.2, as its proof describes them; the largest left side over right side."""
    s = 1 + t1
    d = [0.0, 0.0, 1.0]
    for k in range(2, 4000):
        d.append(d[k] * (k - s) / (k + s + 1))
    worst = 0.0
    for i in range(40):
        x0, x1 = i / 40, (i + 1) / 40
        a, b = x1 * rho, (1 - x0) * rho
        big = [1.0, a, b, b, a]
        first = [0.0, a, a * a + 2 * b]
        power, gap = [5.0, a, a * a + 2 * b], [0.0]
        for k in range(3, 40):
            value = sum(big[j] * power[k - j] for j in range(1, min(k, 5)))
            if k % 5 == 0:
                gap.append(gap[-1] + value)
                power.append(5.0)
                continue
            power.append(value + (k * big[k] if k < 5 else power[k - 5]))
        sigma, c = 2 * (a + b), a + a * a + 2 * b
        left = 0.0
        for k in range(3, 4000):
            if not ((k % 2 and k % 5) or k % 10 == 0):
                continue
            if k < 40:
                left += d[k] * (power[k] ** 2 if k % 5 else 10 * gap[k // 5])
            else:
                turns = (k + 2) // 5
                left += d[k] * (first[abs(k - 5 * turns)] + 5 * turns * sigma) ** 2
        closed = (4000 + s - 1) / (2 * (s - 1)) if MUT != "tele" else (4000 + s - 1) / (2 * s)
        left += d[4000] * closed * (c + 4002 * sigma) ** 2
        right = ((3 + t2) / t2 - 4 * rho) * (x0 * rho) ** 2 + 4 * ((1 - x1) * rho) ** 2
        worst = max(worst, left / right)
    return worst


def loss(terms: int, t1: float, t2: float) -> float:
    """The number L of (6.12), with mu found as the proof of Lemma 6.3 says, 9/4 for sqrt 5 and W(t_1) - W(t_2) twice."""
    r = [1.0]
    for k in range(terms, 8 * terms):
        r.append(r[-1] * (k - 1 - t1) / (k + 2 + t1))
    rest = r[-1] * (8 * terms + 1 + t1) / (2 * (1 + t1))
    slope = sum((terms + i) * r[i] for i in range(7 * terms))
    lowest = 0.0
    for i in range(241):
        phi = 2 * math.atan(i / (40 * terms))
        lowest = min(lowest, sum(r[j] * math.cos((terms + j) * phi) for j in range(7 * terms)))
    mu = max(-lowest + slope / (40 * terms) + rest, math.sqrt(1 + terms * terms / 36))
    spread = (terms + 1 + t1) / (2 * (1 + t1)) - (terms + 1 + t2) / (2 * (1 + t2))
    return 20 * size_of(terms, t1) * (9 / 4 + mu + 2 * spread)


def part_f(record: dict) -> None:
    star = 25 * (sum(Fraction(1, comb(k + 1, 3)) for k in range(3, 1000) if (k % 2 and k % 5) or k % 10 == 0) + Fraction(3, 2 * comb(1000, 2)))
    check("F Q* < 7.4 for N = 5, and the region (6.3)", star < Fraction(37, 5) and math.sqrt(7.4 / 4) < 1.37 and (math.sqrt(7.4) + 1.37**2) / 2 < 2.3)
    check("F B for N = 5: the odd k >= 3 not divisible by 5 and the multiples of 10", all(in_b(k, 5) == bool((k % 2 and k % 5) or k % 10 == 0) for k in range(3, 500)))
    rows = [(p["from"], p["to"], Fraction(p["rho"]), 1 if p["near"] == "curvature" else 2, p["terms"]) for p in record["five"]]
    check("F Table 2 is the recorded list of intervals", rows == [(a, b, Fraction(rho), kind, terms) for a, b, rho, kind, terms, _ in TABLE_6])
    check("F the boxes of Table 2 add up to 59,246", sum(row[5] for row in TABLE_6) == 59246)
    check("F Lemma 6.1 is used up to t = 2/5 and Lemma 6.2 beyond", all((Fraction(b) <= Fraction(2, 5)) == (kind == 1) for _, b, _, kind, _, _ in TABLE_6))
    losses = []
    for a, b, rho, kind, terms, _ in TABLE_6:
        t1, t2 = float(Fraction(a)), float(Fraction(b))
        losses.append(loss(terms, t1, t2))
        if kind == 2:
            check("F Lemma 6.2: the 40 inequalities, as the proof describes them", lemma_62(t1, t2, float(Fraction(rho))) <= 1)
    check("F the values of L are between 0.0017 and 0.0294", 0.0016 < min(losses) < 0.00175 and 0.0285 < max(losses) < 0.0294)
    print("        L for the 14 intervals:", " ".join(f"{x:.4f}" for x in losses))
    for s in (Fraction(7, 5), Fraction(3, 2), Fraction(9, 5)):  # (6.9) and W(t), as partial sums in fractions
        size = [Fraction(0), Fraction(0), Fraction(1)]
        for k in range(2, 120):
            size.append(size[k] * (k - s) / (k + s + 1))
        for k0 in (3, 20, 40):
            first = sum(size[k] * (k * k - s * s) for k in range(k0, 100))
            closed = Fraction(k0 + s - 1, 2 * (s - 1)) if MUT != "tele" else Fraction(k0 + s - 1, 2 * s)
            check("F the sum (6.9), as a partial sum", first == size[k0] * (k0 * k0 - s * s) * closed - size[100] * (100 * 100 - s * s) * Fraction(100 + s - 1, 2 * (s - 1)))
            check("F the sum W(t) of the r_k, as a partial sum", sum(size[k] for k in range(k0, 100)) == size[k0] * Fraction(k0 + s, 2 * s) - size[100] * Fraction(100 + s, 2 * s))
    rng = random.Random(3)
    for trial in range(400):  # (6.2) and the recursion for R_k
        z = normalised(configuration(rng, 5, (0.003, 0.03, 0.3, 3.0)[trial % 4]))
        e = elementary(z)
        e1, e2 = e[1], e[2]
        true = [sum(x**k for x in z) for k in range(40)]
        again = [5 + 0j, e1, e1 * e1 - 2 * e2]
        again.append(e1 * again[2] - e2 * again[1] + 3 * e2.conjugate())
        again.append(e1 * again[3] - e2 * again[2] + e2.conjugate() * again[1] - 4 * e1.conjugate())
        for k in range(5, 40):
            again.append(e1 * again[k - 1] - e2 * again[k - 2] + e2.conjugate() * again[k - 3] - e1.conjugate() * again[k - 4] + again[k - 5])
        check("F the recursion (6.2) gives the power sums", all(abs(x - y) < 1e-6 * (1 + abs(x)) for x, y in zip(true[:25], again[:25])))
        centre = e2 * (1 - 0.3 * rng.random()) if trial % 2 else e2 + 0.05 * rng.random() * cmath.exp(2j * PI * rng.random())
        r, a1, size = abs(e2 - centre), abs(e1), abs(centre)
        c = [5 + 0j, 0j, -2 * centre, 3 * centre.conjugate(), 2 * centre * centre]
        for k in range(5, 40):
            c.append(-centre * c[k - 2] + centre.conjugate() * c[k - 3] + c[k - 5])
        radius = [0.0, a1, a1 * a1 + 2 * r]
        cover = [5.0, a1, min(5.0, abs(c[2]) + radius[2])]
        for k in range(3, 40):
            centres = 0.0 if MUT == "radius" else r * (abs(c[k - 2]) + abs(c[k - 3]))
            if k == 3:
                value = a1 * cover[2] + (size + r) * radius[1] + r * abs(c[1]) + 3 * r
            elif k == 4:
                value = a1 * cover[3] + (size + r) * (radius[2] + radius[1]) + centres + 4 * a1
            else:
                value = a1 * (cover[k - 1] + cover[k - 4]) + (size + r) * (radius[k - 2] + radius[k - 3]) + centres + radius[k - 5]
            radius.append(value)
            cover.append(min(5.0, abs(c[k]) + value))
            check("F |S_k - c_k| <= R_k for the recursion of Lemma 6.3", abs(true[k] - c[k]) <= value * (1 + 1e-9) + 1e-11)
            check("F |S_k| lies between |c_k| - R_k and min(5, |c_k| + R_k)", max(0.0, abs(c[k]) - value) - 1e-9 <= abs(true[k]) <= cover[k] + 1e-9)


# ---------------------------------------------------------------- G: Section 7


def energy(angles: list[float], s: float) -> float:
    """The sum over i != j of |<x_i, x_j>|^(2s), where x_j has the angle angles[j]/2."""
    total = 0.0
    for i, a in enumerate(angles):
        for j, b in enumerate(angles):
            if i != j:
                y = (1 + math.cos(a - b)) / 2
                if y > 0:
                    total += y**s
    return total


def curvature(theta: float, t: float) -> float:
    """g'' from (6.7), with M = ln(1/y) at t = 0."""
    y = math.cos(theta / 2) ** 2
    big = math.log(1 / y) if t == 0 else (1 - y**t) / t
    return ((3 - 4 * y) + t * (2 - 2 * y) - big * ((1 - 2 * y) + t * (3 - 4 * y) + t * t * (2 - 2 * y))) / 2


def part_g() -> None:
    rng = random.Random(2)
    for n in range(5, 15):
        m = n // 2
        for u in (0.05, 0.16, 0.5, 0.9):
            sign = (-1) ** (m + 1 if MUT == "sign" else m)

            def real(theta: float) -> float:
                if n % 2:
                    return math.sin(n * theta / 2) + sign * u * math.sin(theta / 2)
                return 2 * math.cos(m * theta) + sign * u

            e = [0.0] * (n + 1)
            e[0] = e[n] = 1.0
            e[m] = e[n - m] = u
            for _ in range(5):
                theta = rng.uniform(0, 2 * PI)
                x = cmath.exp(1j * theta)
                value = sum((-1) ** k * e[k] * x ** (n - k) for k in range(n + 1)) * cmath.exp(-0.5j * n * theta)
                check("G the two formulas for x^(-N/2) P(x)", abs(value - (2j * real(theta) if n % 2 else real(theta))) < 1e-9)
            if MUT == "sign":
                continue
            marks = [(2 * j + 1) * PI / n for j in range(n + 1)] if n % 2 else [PI * j / m for j in range(n + 1)]
            check("G N sign changes on an interval of length 2 pi", all(real(a) * real(b) < 0 for a, b in zip(marks, marks[1:])))
            angles = []
            for a, b in zip(marks, marks[1:]):
                for _ in range(200):
                    mid = (a + b) / 2
                    a, b = (a, mid) if real(a) * real(mid) <= 0 else (mid, b)
                angles.append(a)
            z = [cmath.exp(1j * a) for a in angles]
            found = elementary(z)
            check("G the roots have e_m = e_(N-m) = u, e_N = 1 and all other e_k = 0", all(abs(found[k] - e[k]) < 1e-9 for k in range(n + 1)))
            power = [abs(sum(x**k for x in z)) for k in range(m + 1)]
            check("G S_1 = ... = S_(m-1) = 0 and |S_m| = m u", max(power[1:m] + [0.0]) < 1e-9 and abs(power[m] - m * u) < 1e-9)
            polygon = [2 * PI * j / n for j in range(n)]

            def diff(s: float) -> float:
                return energy(angles, s) - energy(polygon, s)

            check("G F(m - 1) = 0", abs(diff(m - 1)) < 1e-10)
            above = [diff(m - 1 + t) / t for t in (1e-2, 1e-3, 1e-4)]
            below = [diff(m - 1 - t) / t for t in (1e-2, 1e-3, 1e-4)]
            check("G F(m - 1 + t) >= eta t with eta > 0: F/t is positive and settles", min(above) > 0 and abs(above[1] - above[2]) < 0.02 * above[2])
            check("G F < 0 just below m - 1", max(below) < 0 and abs(below[2] + above[2]) < 0.02 * above[2])
            check("G F(m - 1 + t) > 0 for all t in (0, 1)", all(diff(m - 1 + i / 20) > 0 for i in range(1, 20)))
            squares = [abs(sum(x**k for x in z)) ** 2 for k in range(1, 3001)]
            for t in (0.05, 0.4):  # F = 2 c_m Phi and c_m = c_(m-1) t/(s+m), with Phi as a series
                s = m - 1 + t
                d = {m: 1.0}
                for k in range(m, 3000):
                    d[k + 1] = d[k] * (s - k) / (s + k + 1)
                for k in range(m, 1, -1):
                    d[k - 1] = d[k] * (s + k) / (s - k + 1)
                phi = sum(d[k] * (squares[k - 1] - (n * n if k % n == 0 else 0)) for k in range(1, 3001))
                c_m = 4 ** (-s) * math.gamma(2 * s + 1) / (math.gamma(s + m + 1) * math.gamma(s - m + 1))
                c_before = 4 ** (-s) * math.gamma(2 * s + 1) / (math.gamma(s + m) * math.gamma(s - m + 2))
                check("G F = 2 c_m Phi and c_m = c_(m-1) t/(s+m)", abs(diff(s) - 2 * c_m * phi) < 1e-6 * (1 + abs(diff(s))) + 2e-7 and abs(c_m - c_before * t / (s + m)) < 1e-12)
                lost = sum(float(weight(k, m)) * (n * n - squares[k - 1] if k % n == 0 else squares[k - 1]) for k in range(m + 1, 3001) if in_b(k, n))
                check("G Phi >= Q - the sum over B of D_k T_k, and Q = m^2 u^2", phi >= (m * u) ** 2 - lost - 1e-9)
    # N = 5, u <= 4/25: the argument of Lemma 6.1
    u, rho = 0.16, 0.16
    marks = [(2 * j + 1) * PI / 5 for j in range(-1, 5)]
    angles = []
    for a, b in zip(marks, marks[1:]):
        for _ in range(200):
            mid = (a + b) / 2
            a, b = (a, mid) if (math.sin(2.5 * a) + u * math.sin(a / 2)) * (math.sin(2.5 * mid) + u * math.sin(mid / 2)) <= 0 else (mid, b)
        angles.append(a)
    delta = [angles[j] - 2 * PI * j / 5 for j in range(5)]
    reach = 0.8 * math.asin(rho)
    first = sum((delta[(j + 1) % 5] - delta[j]) ** 2 for j in range(5))
    second = sum((delta[(j + 2) % 5] - delta[j]) ** 2 for j in range(5))
    check("G N = 5: the roots are within (2/5) arcsin rho of the pentagon's, and A_1 > 0", max(abs(x) for x in delta) <= 0.4 * math.asin(rho) + 1e-12 and first > 0)
    check("G N = 5: A_2 <= ((3 + sqrt 5)/2) A_1", second <= (3 + math.sqrt(5)) / 2 * first)
    for t in (0.0, 1e-4, 0.005, 0.02):
        g1 = min(curvature(0.4 * PI + reach * (i / 200 - 1), t) for i in range(401))
        g2 = min(curvature(0.8 * PI + reach * (i / 200 - 1), t) for i in range(401))
        check("G N = 5: (6.6) holds for t in [0, 1/50], rho = 4/25", g1 > 0 and g1 + (3 + math.sqrt(5)) / 2 * min(g2, 0.0) > 0)
        if t:
            gain = energy(angles, 1 + t) - energy([2 * PI * j / 5 for j in range(5)], 1 + t)
            check("G N = 5: (6.5), E(z) - E(pentagon) >= t (gamma_1 A_1 + gamma_2 A_2)", gain >= t * (g1 * first + g2 * second) - 1e-13)
            h = 1e-3
            for theta in (1.0, 1.3, 2.4, 2.6):
                def g(x: float) -> float:
                    y = math.cos(x / 2) ** 2
                    return (y ** (1 + t) - y) / t
                check("G the formula (6.7) for g''", abs((g(theta + h) - 2 * g(theta) + g(theta - h)) / (h * h) - curvature(theta, t)) < 1e-4)


# ---------------------------------------------------------------- main

PARTS = {"ratio": "A", "cap": "C", "m20": "D", "tele": "F", "radius": "F", "sign": "G"}
NAMES = {
    "ratio": "the ratio (s-k)/(s+k) in Lemma 2.1",
    "cap": "Lemma 3.3 for the capped bound",
    "m20": "the constants of Proposition 4.1 at m = 20",
    "tele": "the closed form (6.9) with 2s in place of 2(s-1)",
    "radius": "R_k without the term r (|c_(k-2)| + |c_(k-3)|)",
    "sign": "the formulas of Section 7 with (-1)^(m+1)",
}


def run(record: dict, only: str = "") -> int:
    tests.clear()
    wrong.clear()
    for letter, part in (("A", part_a), ("B", part_b), ("C", part_c_configurations), ("C", part_c_scaling), ("D", part_d), ("E", lambda: part_e(record)), ("F", lambda: part_f(record)), ("G", part_g)):
        if not only or only == letter:
            part()
    return sum(wrong.values())


def main(argv: list[str]) -> int:
    global MUT
    args = [a for a in argv if not a.startswith("--")]
    path = Path(args[0]) if args else Path(__file__).resolve().parents[2] / "problems" / "pframe_circle_ngon" / "result.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    if "--self-test" in argv:
        missed = 0
        for key, letter in PARTS.items():
            MUT = key
            bad = run(record, letter)
            print(f"self-test: {NAMES[key]}: {'noticed' if bad else 'NOT noticed'} ({bad} failures)")
            missed += not bad
        return 1 if missed else 0
    bad = run(record)
    for name in sorted(tests):
        print(f"{tests[name]:8d} tests, {wrong[name]} wrong: {name}")
    print("RESULT: no statement failed" if not bad else f"RESULT: {bad} FAILURES")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
