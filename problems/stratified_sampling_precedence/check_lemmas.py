"""Test the steps of PROOF.md on examples, from the definitions.

Run from the repo root: uv run python problems/stratified_sampling_precedence/check_lemmas.py [--self-test]

This proves nothing; it looks for mistakes. Laws of sums are computed by adding one trial after the other, with fractions. The integrals,
the functions with arctan and the limits use floating-point numbers. --self-test puts wrong statements in and expects each to be noticed.
"""

from __future__ import annotations

import cmath
import math
import random
import sys
from collections.abc import Callable
from fractions import Fraction
from math import atan, cos, pi, sin, sqrt, tan

Law = list[Fraction]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def close(left: float, right: float, message: str, error: float = 1e-6) -> None:
    need(abs(left - right) <= error * max(1.0, abs(right)), f"{message}: {left} against {right}")


def law_of(rates: list[Fraction]) -> Law:
    law = [Fraction(1)]
    for x in rates:
        law = [(law[j] if j < len(law) else 0) * (1 - x) + (law[j - 1] if j else 0) * x for j in range(len(law) + 1)]
    return law


def at(law: Law, j: int) -> Fraction:
    return law[j] if 0 <= j < len(law) else Fraction(0)


def advantage(x: Law, y: Law) -> Fraction:
    """P(X > Y) - P(X < Y) for independent X and Y."""
    return sum((p * q * ((i > j) - (i < j)) for i, p in enumerate(x) for j, q in enumerate(y)), Fraction(0))


def against_mean(rates: list[Fraction]) -> Fraction:
    m = sum(rates) / len(rates)
    return advantage(law_of(rates), law_of([m] * len(rates)))


def some_rate(rng: random.Random, top: Fraction = Fraction(1)) -> Fraction:
    d = rng.choice([4, 7, 12, 30])
    return top * Fraction(rng.randint(0, d), d)


def slope(f: Callable[[float], float], x: float) -> float:
    """The derivative from a central difference of order 4."""
    h = 1e-3 * max(abs(x), 1e-2)
    return (8 * (f(x + h) - f(x - h)) - f(x + 2 * h) + f(x - 2 * h)) / (12 * h)


def integral(f: Callable[[float], float], low: float, high: float, steps: int = 2000) -> float:
    """Simpson's rule."""
    h = (high - low) / steps
    return h / 3 * sum((1 if i in (0, steps) else 4 if i % 2 else 2) * f(low + i * h) for i in range(steps + 1))


def theorem_1(change: str = "") -> None:
    rng = random.Random(1)
    top = Fraction(8, 5) if change == "max + 2 mean <= 8/5" else Fraction(3, 2)
    seen = border = 0
    while seen < 700:
        n = rng.randint(2, 9)
        if rng.random() < 0.5:
            rates = [some_rate(rng) for _ in range(n)]
        else:
            # b rates c, the rest low, with c so large that max + 2 mean is exactly the border
            b, low = rng.randint(1, n - 1), some_rate(rng, Fraction(1, 2))
            c = (top - 2 * low * Fraction(n - b, n)) / (1 + Fraction(2 * b, n))
            if not low < c <= 1:
                continue
            rates = [c] * b + [low] * (n - b)
        m, g = sum(rates) / n, against_mean(rates)
        if len(set(rates)) == 1:
            need(g == 0, "equal rates")
        elif max(rates) + 2 * m <= top:
            need(g > 0, f"Theorem 1: {rates}")
            need(against_mean([1 - x for x in rates]) == -g, "exchange of success and failure")
            need(all(2 * x - 1 <= 2 * (1 - 2 * m) for x in rates) or top != Fraction(3, 2), "r_i <= 2 al")
            seen, border = seen + 1, border + (max(rates) + 2 * m == top)
    need(border >= 100, "too few cases on the border")


class Case:
    """One list of rates in the notation of sections 1 to 4, all computed from the definition of f(v) or of Phi and R."""

    def __init__(self, rates: list[float]) -> None:
        self.rates, self.n, self.m = rates, len(rates), sum(rates) / len(rates)
        self.r, self.al = [2 * t - 1 for t in rates], 1 - 2 * self.m

    def f(self, v: float) -> complex:
        """E exp(iv(X - Y)), trial by trial."""
        return math.prod(1 - t + t * cmath.exp(1j * v) for t in self.rates) * (1 - self.m + self.m * cmath.exp(-1j * v)) ** self.n

    def phase(self, big: float) -> float:
        return sum(atan(r * big) + atan(self.al * big) for r in self.r)

    def size(self, big: float) -> float:
        return math.prod(sqrt((1 + (r * big) ** 2) * (1 + (self.al * big) ** 2)) / (1 + big**2) for r in self.r)

    def weight(self, big: float) -> float:
        return self.size(big) / (1 + big**2)

    def first_pi(self) -> float | None:
        """The least T with Phi(T) = pi."""
        low = step = 1e-3
        while low < 1e4:
            if self.phase(low + step) >= pi:
                a, b = low, low + step
                for _ in range(60):
                    mid = (a + b) / 2
                    a, b = (a, mid) if self.phase(mid) >= pi else (mid, b)
                return b
            low, step = low + step, 0.02 * (low + step)
        return None


def psi(x: float, a: float) -> float:
    return atan(x) + atan(a) - (x + a) / (1 + a * a)


def nu(x: float, a: float) -> float:
    p, q = 1 / (1 + x * x), 1 / (1 + a * a)
    return x * p + a * q - (x + a) * q * (2 * q - 1)


def cases() -> list[Case]:
    rng, out = random.Random(2), []
    while len(out) < 25:
        n = rng.randint(3, 40)
        top = rng.uniform(0.3, 1)
        case = Case([top if rng.random() < 0.3 else rng.uniform(0, 0.4) * top for _ in range(n)])
        if max(case.rates) + 2 * case.m <= 1.5 and 0 < case.al < 1:
            out.append(case)
    # the hardest shape: some equal rates on the border and the rest 0 or low
    for n, b, low in ((12, 4, 0.0), (30, 10, 0.05), (60, 2, 0.24), (60, 20, 0.0), (9, 3, 0.1), (200, 3, 0.24)):
        c = min(1.0, (1.5 - 2 * low * (n - b) / n) / (1 + 2 * b / n))
        out.append(Case([c] * b + [low] * (n - b)))
    return out


def section_1(change: str = "") -> None:
    factor = 1 if change == "(1) without the 2" else 2
    for rates in ([0.9, 0.2, 0.2], [0.7, 0.4, 0.0, 0.1], [0.5, 0.25, 0.3], [0.6, 0.6, 0.0, 0.0, 0.0]):
        case = Case(rates)
        exact = float(against_mean([Fraction(t) for t in rates]))
        close(integral(lambda v: case.f(v).imag / tan(v / 2) if v else 0.0, 1e-9, pi) / pi, exact, "(2)", 1e-5)
        # (1) with T = tan(v/2), so dT/T = dv/sin(v)
        part = integral(lambda v: case.weight(tan(v / 2)) * sin(case.phase(tan(v / 2))) / sin(v), 1e-9, pi - 1e-9)
        close(factor / pi * part, exact, "(1)", 1e-5)
        for v in (0.1, 0.9, 2.0, 3.0):
            big = tan(v / 2)
            need(abs(case.f(v) - case.size(big) * cmath.exp(1j * case.phase(big))) < 1e-12, "f = R exp(i Phi)")
            close(case.phase(big), sum(psi(r * big, case.al * big) for r in case.r), "(3), Phi")
            for t in rates:
                closed = cmath.exp(0.5j * v) * (1 + 1j * (2 * t - 1) * big) / sqrt(1 + big**2)
                need(abs(1 - t + t * cmath.exp(1j * v) - closed) < 1e-12, "one trial")
    for case in cases():
        for big in (0.3, 1.1, 4.0):
            close(big * slope(case.phase, big), sum(nu(r * big, case.al * big) for r in case.r), "(3), T Phi'")
            need(case.phase(big) > 0, "Phi > 0")
        tiny = 1e-2
        third = sum(4 / 3 * (t - case.m) ** 2 * (3 - 4 * case.m - 2 * t) for t in case.rates)
        close(case.phase(tiny) / tiny**3, third, "Phi near 0", 1e-2)
    top = 3 if change == "Lemma 5 up to 3a" else 2
    for i in range(1, 60):
        a = 0.05 * 1.12**i
        need(all(psi(-a + a * j / 50 * (1 + top), a) > 0 for j in range(1, 51)) and all(psi(-a * 1.1**j, a) > 0 for j in range(1, 80)), "Lemma 5")
        close(slope(lambda b: psi(2 * b, b), a), 18 * a**4 / ((1 + 4 * a**2) * (1 + a**2) ** 2), "(4), derivative", 1e-5)
        y, last = Fraction(i, 7), 17 if change == "(4)" else 18
        need(2 / (1 + 4 * y) + 1 / (1 + y) - 3 * (1 - y) / (1 + y) ** 2 == last * y**2 / ((1 + 4 * y) * (1 + y) ** 2), "(4), the two forms")


def section_2(change: str = "") -> None:
    lead = 26 if change == "26 in k(a)" else 29

    def k(a: float) -> float:
        return 0.5 + lead / 6 / (1 + a * a)

    rng = random.Random(3)
    for _ in range(300):
        a = 10 ** rng.uniform(-0.7, 1)
        x = rng.uniform(-3, 2) * a
        p, q = 1 / (1 + x * x), 1 / (1 + a * a)
        close(slope(lambda z: psi(z, a), x), p - q, "derivative of psi", 1e-5)
        close(slope(lambda z: k(a) * psi(z, a) - nu(z, a), x), (p - q) * (1.5 + (lead - 12) / 6 * q - 2 * p), "(5)", 1e-5)
    for i in range(400):
        a = 0.06 * 1.03**i
        points = [-a + 3 * a * j / 60 for j in range(61)] + [-a * 1.15**j for j in range(1, 60)] + [j / 60 for j in range(61) if j / 60 <= 2 * a]
        need(all(nu(x, a) <= k(a) * psi(x, a) + 1e-13 for x in points), "Lemma 6")
    # (6), exactly, and the logarithmic derivative before it
    for i in range(1, 3000):
        y = Fraction(i, 40)
        left = Fraction(17, 6) * y / (1 + y) - 8 * y / (1 + 4 * y)
        need(left <= (Fraction(-1, 5) if change == "(6)" else Fraction(1, 3)) + 6 * y / (32 + 3 * y), "(6)")
        need(left == y / (1 + y) * (Fraction(10, 3) * y - Fraction(31, 6)) / (1 + 4 * y) < Fraction(5, 6), "l(y)")
    for a in (0.3, 1.0, 2.5, 8.0):
        y = a * a
        right = 5 - 8 * y / (1 + 4 * y) - 2 * y / (1 + y) - 6 * y / (32 + 3 * y)
        close(a * slope(lambda b: math.log(nu(2 * b, b) / (0.5 + 29 / 6 / (1 + b * b))), a), right, "a w'/w", 1e-5)
        close(nu(2 * a, a), 18 * a**5 / ((1 + 4 * a * a) * (1 + a * a) ** 2), "nu(2a, a)")
    # G(x_0): the constants
    need(pi / 6 * sqrt(3) > 0.9068 and atan(3) - 0.3 > 0.949 and 2.16**2 < 14 / 3 and atan(2.16) - 2.16 / (1 + 2.16**2) > 0.755, "constants")
    need(min(0.4534 * j / 1000 - (j / 1000) / (1 + (j / 1000) ** 2) for j in range(5000)) > -0.1739, "least value of 0.4534 x - x p")
    for i in range(1, 2000):
        a = 2.16 + 0.01 * i
        q = 1 / (1 + a * a)
        u = 0.5 * (atan(a) - a * q) + 29 / 6 * q * (atan(a) - a * q) - 2 * a * q * (1 - q)
        need(u > (0.256 if a >= 3 else 0.202), "U")
        for x in (0.1, 0.3, 0.519, 1 / sqrt(3)):
            p, kk = 1 / (1 + x * x), 0.5 + 29 / 6 * q
            v = kk * (atan(x) - x * q) - x * p - x * q * (1 - 2 * q)
            close(u + v, kk * psi(x, a) - nu(x, a), "G = U + V")
            need(q > 3 / 17 or v > -0.174, "V")


def at_first_pi() -> list[tuple[Case, float]]:
    return [(case, big) for case in cases() if (big := case.first_pi()) is not None]


SI = 1.851937051982466


def section_3(change: str = "") -> None:
    close(integral(lambda y: sin(y) / y if y else 1.0, 0, pi), SI, "Si(pi)", 1e-9)
    found = at_first_pi()
    need(len(found) >= 15, "too few cases in which Phi reaches pi")
    for case, big in found:
        a, s, weight = case.al * big, big**2 / (1 + big**2), case.weight(big)
        # Lemma 7 with T = big exp(-z); P sin(Phi) is of the order T^3 near 0
        before = integral(lambda z: case.weight(big * math.exp(-z)) * sin(case.phase(big * math.exp(-z))), 0, 12)
        need(before >= weight * SI / (0.5 + 29 / 6 / (1 + a * a)), "Lemma 7")
        lead, falling = 0.25 if change == "k(a)/4 in the proof of Lemma 7" else 1, math.inf
        for t in (big * j / 40 for j in range(1, 41)):
            k = lead * (0.5 + 29 / 6 / (1 + (case.al * t) ** 2))
            need(t * slope(case.phase, t) <= k * case.phase(t) * (1 + 1e-6), "T Phi' <= k(a) Phi")
            need(case.weight(t) / k <= falling, "P/k falls")
            falling = case.weight(t) / k
        # (7) and Lemma 8
        e = -big * slope(lambda t: math.log(case.size(t)), big)
        tau = 2 if change == "tau in (7)" else 1
        close(e, sum(1 / (1 + (r * big) ** 2) + 1 / (1 + a * a) - 2 * tau / (1 + big**2) for r in case.r), "(7)", 1e-5)
        after = integral(lambda z: case.weight(big * math.exp(z)), 0, 12)
        need(after < weight / (2 * s + e / 2 + (e if change == "3E/2 in Lemma 8" else 0)), "Lemma 8")
        need(2 * s + e / 2 >= (0.5 + 29 / 6 / (1 + a * a)) / SI, "(8)")
        need(before > after, "the part before T_1 is larger")


def section_4(change: str = "") -> None:
    def mean(low: float, high: float) -> float:
        return (atan(high) - atan(low)) / (high - low) if high - low > 1e-9 else 1 / (1 + low * low)

    for case, big in at_first_pi():
        a, tau = case.al * big, 1 / (1 + big**2)
        q, xs = 1 / (1 + a * a), [r * big for r in case.r]
        e = -big * slope(lambda t, case=case: math.log(case.size(t)), big)
        close(tau * sum((x + big) * ((big - x) / (1 + x * x) + (big + a) * q) for x in xs), e, "(9), E", 1e-5)
        close(sum((x + big) * (mean(-big, x) - mean(a, big)) for x in xs), pi, "(9), pi")
    rng, seen = random.Random(4), [0, 0, 0]
    stretch = 1.2 if change == "(11) with 1.2 lam" else 1
    while min(seen) < 3000:
        ga = rng.uniform(0.01, pi / 2 - 0.01)
        be = ga * rng.uniform(0.02, 0.999)
        big, a = tan(ga), tan(be)
        x = min(2 * a, big) if rng.random() < 0.4 else rng.uniform(-big, min(2 * a, big))
        q, s, xi = 1 / (1 + a * a), big**2 / (1 + big**2), atan(x)
        lam = 2 / pi * ((29 * q / 6 + 0.5) / 1.85 - 2 * s)
        if lam <= 0:
            continue
        gap = mean(-big, x) - mean(a, big)
        need((1 - s) * ((big - x) / (1 + x * x) + (big + a) * q) >= lam * gap - 1e-12, "Lemma 9")
        if x <= -a:
            need(gap <= 1e-12, "A(x) <= B")
            seen[0] += 1
            continue
        seen[1 if x < 0 else 2] += 1

        def h(th: float, ga: float = ga) -> float:
            return (ga + th) * cos(th) / sin(ga + th)

        close(gap, cos(ga) * (h(xi) - h(-be)), "A - B with h", 1e-7)
        need(h(xi) - h(-be) <= sin(ga) * (xi + be) + 1e-9, "the slope of h")
        big_h = (cos(xi) * sin(ga - xi) + cos(be) * sin(ga + be)) / sin(ga)
        need(big_h >= stretch * lam * (xi + be), "(11)")
        close(cos(be) * sin(ga + be) / sin(ga), q * (1 + a / big), "q(1 + a/T)")
        if x < 0 and sin(ga + 2 * be) < sin(ga):
            need(q > 0.3749 and be < 0.913 and lam < 0.5623 and s >= q and big_h >= 2 * q, "the case xi < 0")
        if abs(x - 2 * a) < 1e-12:
            u = 1 / big
            close(big_h, (1 - 2 * a * u) / (1 + 4 * a * a) + (1 + a * u) / (1 + a * a), "(12)")
    # case I with the rounded constants
    need(29 / 6 / 1.85 < 2.6127 and 0.5 / 1.85 < 0.2703 and (atan(1) + 2 * atan(0.5)) / pi < 0.5452 and 0.4138 < 1.3 / pi < 0.4139, "constants, case I")
    need(max(2 * t / pi * (2.883 - 1.7297 * t * t) for t in (j / 1000 for j in range(2000))) < 0.913, "q = 1/(1+y)")

    def tangent(t: Fraction) -> Fraction:
        return Fraction(5452, 10**4) + Fraction(4138 if t <= 1 else 4139, 10**4) * (t - 1)

    def b(t: Fraction) -> Fraction:
        y = t * t
        long = Fraction("10.4508") + Fraction("0.2703") * (4 + y) - 2 * y * (4 + y) / (1 + y)
        need(long == Fraction("5.532") - Fraction("1.7297") * y + 6 / (1 + y), "the two forms of b(T)")
        return long

    for j in range(1, 900):
        need((atan(j / 100) + 2 * atan(j / 200)) / pi <= tangent(Fraction(j, 100)), "the tangent of M")
    ends = [Fraction(x) for x in "0 .5 .6 .69 .76 .83 .9 .97 1.05 1.15 1.3 1.6 2.1".split()]
    table = [Fraction(x) for x in "3.91 3.76 3.89 3.92 3.96 3.98 3.97 3.96 3.94 3.91 3.85 2.80".split()]
    limit = Fraction("3.95") if change == "3.95 for 4 in the table" else 4
    for u, v, bound in zip(ends, ends[1:], table, strict=False):
        need(tangent(v) * b(u) <= bound < limit, f"table, [{u}, {v}]")
    need(b(ends[-1]) < 0, "b(2.1) < 0")
    # case II
    for i in range(1, 200):
        a, u = Fraction(i, 37), Fraction(1, 5)
        y = a * a

        def side(u: Fraction, a: Fraction = a, y: Fraction = y) -> Fraction:
            return (1 - 2 * a * u) / (1 + 4 * y) + (1 + a * u) / (1 + y)

        need((side(u + 1) - side(u)) == a * (2 * y - 1) / ((1 + y) * (1 + 4 * y)), "(12), derivative")
    for low, high, h0, w, big_k, two_s, product in ((0.5, 0.75, 0.821, 1.1212, 2.0121, 4 / 3, 0.7611), (0.75, 1.0, 0.7, 1.2049, 1.7633, 1.5, 0.32)):
        need(1 / (1 + 4 * high) + 1 / (1 + high) >= h0 - 1e-12 and 2 / pi * (atan(2 * sqrt(high)) + atan(sqrt(high))) < w, "case II, H_0 and w")
        need((29 / 6 / (1 + low) + 0.5) / 1.85 < big_k and abs(8 * low / (1 + 4 * low) - two_s) < 1e-12 and w * (big_k - two_s) < product < h0, "case II, K")
    need((29 / 12 + 0.5) / 1.85 < 1.577 < 1.6, "case II, a >= 1")


def section_5(change: str = "") -> None:
    def cumulant(p: Fraction) -> Fraction:
        return sum((q * (j - p) ** 3 for j, q in enumerate(law_of([p]))), Fraction(0))

    rng = random.Random(5)
    for _ in range(200):
        c, t = some_rate(rng), some_rate(rng)
        need(cumulant(t) == t * (1 - t) * (1 - 2 * t), "third cumulant")
        # the derivative of a cubic polynomial from central differences
        rise = (8 * (cumulant(t + 1) - cumulant(t - 1)) - (cumulant(t + 2) - cumulant(t - 2))) / 12
        need(cumulant(c) - cumulant(t) - (c - t) * rise == (c - t) ** 2 * (2 * c + 4 * t - 3), "(13)")
    # (14) on the vectors c, t, ..., t; the integral is sqrt(pi)/4 (t(1-t))^(-3/2)
    for c, t in ((Fraction(1), Fraction(3, 10)), (Fraction(9, 10), Fraction(35, 100)), (Fraction(3, 5), Fraction(1, 2))):
        need(c + 2 * t > Fraction(3, 2), "Theorem 2: example")
        size = float((c - t) ** 2 * (2 * c + 4 * t - 3))
        wrong = 2 if change == "(14)" else 1
        limit = -wrong * size / (3 * pi) * sqrt(pi) / 4 * float(t * (1 - t)) ** -1.5
        errors = []
        for n in (100, 400, 1600):
            m, tt = float(t + (c - t) / n), float(t)
            y = [math.exp(math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1) + j * math.log(m) + (n - j) * math.log(1 - m)) for j in range(n + 1)]
            one = [math.exp(math.lgamma(n) - math.lgamma(j + 1) - math.lgamma(n - j) + j * math.log(tt) + (n - 1 - j) * math.log(1 - tt)) for j in range(n)]
            x = [(one[j] if j < n else 0) * (1 - float(c)) + (one[j - 1] if j else 0) * float(c) for j in range(n + 1)]
            below, g = 0.0, 0.0
            for j in range(n + 1):
                g += x[j] * (2 * below + y[j] - 1)
                below += y[j]
            errors.append(abs(g * n**1.5 / limit - 1))
        need(errors[2] < 0.02 and errors[2] < errors[1] < errors[0], f"(14): {errors}")


def kleiner_delta(r: int) -> float:
    """The least E F - r over the sums F = l + Bin(m, q) with P(F = r) = P(F = r+2), directly from the binomial law; at most 1."""
    best = 1.0
    for shift in range(r + 1):
        s = r - shift
        for m in range(s + 2, s + 40):
            odds = sqrt(math.comb(m, s) / math.comb(m, s + 2))
            best = min(best, shift + m * odds / (1 + odds) - r)
    return best


def section_6(change: str = "") -> None:
    rng = random.Random(6)
    for _ in range(300):
        # (15): g with a fixed law of Y is a polynomial in the first two rates
        rest = [some_rate(rng) for _ in range(rng.randint(0, 5))]
        n = len(rest) + 2
        y = law_of([some_rate(rng)] * n)
        value = {(i, j): advantage(law_of([Fraction(i), Fraction(j), *rest]), y) for i in (0, 1) for j in (0, 1)}
        second = value[1, 1] - value[1, 0] - value[0, 1] + value[0, 0]
        w = law_of(rest)
        gap = 1 if change == "(15)" else 2
        need(second == sum(w[j] * (at(y, j + gap) - at(y, j)) for j in range(n - 1)), "(15)")
        t1, t2 = some_rate(rng), some_rate(rng)
        need(advantage(law_of([t1, t2, *rest]), y) == value[0, 0] + (value[1, 0] - value[0, 0]) * (t1 + t2) + second * t1 * t2, "Lemma 10")
        # (D)
        rates = [some_rate(rng) for _ in range(n)]
        p = law_of(rates)
        need(all(sum(rates) > r or at(p, r) >= at(p, r + 1) for r in range(n + 1)), "(D)")

    def small(top: Fraction) -> list[Fraction]:
        while True:
            rates = [some_rate(rng, top) for _ in range(rng.randint(2, 7))]
            if len(set(rates)) > 1 and max(rates) + sum(rates) / len(rates) <= top:
                return sorted(rates)

    for _ in range(400):
        rates = small(Fraction(7, 10) if change == "Proposition 3 with 7/10" else Fraction(1, 2))
        n, m = len(rates), sum(rates) / len(rates)
        k = n - 1
        f = law_of([m] * n + [1 - x for x in rates[1:-1]])
        mean = sum(j * q for j, q in enumerate(f))
        need(mean == k - 1 + rates[0] + rates[-1], "mean of F")
        coin = law_of([Fraction(1, 2), *[m] * n, *[1 - x for x in rates[1:-1]]])
        need(at(coin, k + 1) - at(coin, k) == (at(f, k + 1) - at(f, k - 1)) / 2, "(16)")
        need(mean + Fraction(1, 2) <= k and at(f, k + 1) <= at(f, k - 1), "C <= 0")
        mid = (rates[0] + rates[-1]) / 2
        after = [mid, mid, *rates[1:-1]]
        need(against_mean(rates) >= against_mean(after) >= 0 and max(after) <= rates[-1], "averaging, Proposition 3")
        drop = sum((x - m) ** 2 for x in rates) - sum((x - m) ** 2 for x in after)
        need(drop == (rates[-1] - rates[0]) ** 2 / 2 and drop * 2 * n >= sum((x - m) ** 2 for x in rates), "size of a step")
    deltas = [kleiner_delta(r) for r in range(8)]
    need(abs(deltas[0] - 1) < 1e-9 and all(d > 0.5 for d in deltas) and abs(kleiner_delta(400) - 0.5 - 1 / sqrt(800) + 1 / 1600) < 1e-3, "Delta_r")
    for _ in range(300):
        rates = small(Fraction(1))
        if float(max(rates) + sum(rates) / len(rates)) <= deltas[len(rates) - 2]:
            need(against_mean(rates) >= 0, "Kleiner's theorem with averaging")
    # min + max is not kept by averaging
    start = [Fraction(0), *[Fraction(1, 2)] * 3]
    after = sorted([(start[0] + start[-1]) / 2] * 2 + start[1:-1])
    need(start[0] + start[-1] == Fraction(1, 2) and after[0] + after[-1] == Fraction(3, 4), "the example 0, 1/2, 1/2, 1/2")
    # with max + 2 mean <= 3/2, averaging can make g larger
    start = [*[Fraction(1, 5)] * 6, Fraction(9, 10)]
    mid = (min(start) + max(start)) / 2
    after = [mid, mid, *sorted(start)[1:-1]]
    need(max(start) + 2 * sum(start) / len(start) <= Fraction(3, 2) and against_mean(after) > against_mean(start) > 0, "a step that makes g larger")


SECTIONS = {
    "Theorem 1": (theorem_1, ["max + 2 mean <= 8/5"]),
    "section 1": (section_1, ["(1) without the 2", "Lemma 5 up to 3a", "(4)"]),
    "section 2": (section_2, ["26 in k(a)", "(6)"]),
    "section 3": (section_3, ["k(a)/4 in the proof of Lemma 7", "tau in (7)", "3E/2 in Lemma 8"]),
    "section 4": (section_4, ["(11) with 1.2 lam", "3.95 for 4 in the table"]),
    "section 5": (section_5, ["(14)"]),
    "section 6": (section_6, ["(15)", "Proposition 3 with 7/10"]),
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
