"""Test the numbered statements of PROOF.md on examples, from the definitions. Not a proof.

    uv run python problems/lose_little_best_tosses/check_lemmas.py               # some seconds
    uv run python problems/lose_little_best_tosses/check_lemmas.py --self-test   # wrong variants must be noticed

Chances are summed over the numbers of heads, Legendre polynomials come from their coefficients, derivatives from exact dual numbers.
Identities are tested with fractions, bounds with roots and exponentials with 50 digits. The coefficients F_1, F_2, F_3 of Lemma 3 are compared
at enough points for their degrees (PROOF.md, section 8), so that part is a proof of the identity.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from fractions import Fraction as Q
from functools import cache
from math import ceil, comb, floor

from mpmath import exp, mp, mpc, mpf, pi, sqrt

HALF = Q(1, 2)


class Wrong(Exception):
    """A statement fails on an example."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


# ---------------------------------------------------------------- the game


@cache
def heads(n: int, p: Q) -> list[Q]:
    return [comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(n + 1)]


def chance(n: int, q: Q, p: Q, lead: Callable[[int], bool]) -> Q:
    """The probability that lead(Alice's heads - Bob's heads) holds after n tosses each"""
    return sum((x * y for i, x in enumerate(heads(n, q)) for j, y in enumerate(heads(n, p)) if lead(i - j)), Q(0))


def f(n: int, q: Q, p: Q) -> Q:
    return chance(n, q, p, lambda k: k > 0)


def u_poly(n: int) -> list[int]:
    return [comb(n, r) ** 2 for r in range(n + 1)]


def v_poly(n: int) -> list[int]:
    return [comb(n, r) * comb(n, r + 1) for r in range(n)]


def at(poly: list, z):
    return sum(c * z**r for r, c in enumerate(poly))


def slope(poly: list) -> list:
    return [r * c for r, c in enumerate(poly)][1:] or [0]


def section_1(change: str = "") -> None:
    grid = [(Q(i, 12), Q(j, 12)) for i in range(1, 11) for j in range(i + 1, 12)]
    for q, p in grid:
        d, a, b = p - q, (1 - p) * (1 - q), p * q
        x, y = p / (1 - p), q / (1 - q)
        most = 8
        win = [f(n, q, p) for n in range(most + 2)]
        tie = [chance(n, q, p, lambda k: k == 0) for n in range(most + 2)]
        where = f"q = {q}, p = {p}"
        for n in range(most + 1):
            one = chance(n, q, p, lambda k: k == 1)
            gain = win[n + 1] - win[n]
            need(gain == q * (1 - p) * tie[n] - p * (1 - q) * one, f"(1), {where}, n = {n}")
            u, v = at(u_poly(n), x * y), at(v_poly(n), x * y)
            need(gain == a ** (n + 1) * y * (u - x * v), f"(2), {where}, n = {n}")
            need(tie[n] == a**n * u and one == a**n * y * v, f"Z_n and E_n, {where}, n = {n}")
            need(chance(n, q, p, lambda k: k == -1) == a**n * x * v, f"P(A = B - 1), {where}, n = {n}")
            keep = 1 - d if change != "keep 1 + d" else 1 + d
            need(2 * gain == keep * tie[n] - tie[n + 1], f"(3), {where}, n = {n}")
            if n * p < 1 - p:
                need(gain > 0, f"Lemma 1 (ii), {where}, n = {n}")
            need(win[n] == f(n, 1 - p, 1 - q), f"Lemma 1 (iii), {where}, n = {n}")
        for n in range(most):
            need(tie[n + 1] ** 2 < tie[n] * tie[n + 2], f"Lemma 1 (i), {where}, n = {n}")
        signs = [win[n + 1] - win[n] for n in range(most + 1)]
        stop = next((n for n, g in enumerate(signs) if g <= 0), most + 1)
        need(stop >= 1 and all(g < 0 for g in signs[stop + 1 :]), f"Lemma 1 (i), one change, {where}")
        # (4): the trapezoid rule with more than n points is exact for a cosine polynomial of degree n
        root = sqrt(mpf(a.numerator) / a.denominator * b.numerator / b.denominator)
        total = mpf((a + b).numerator) / (a + b).denominator
        for n in (1, 4, 7):
            mean = sum((total + 2 * root * mp.cos(2 * pi * k / 9)) ** n for k in range(9)) / 9
            need(abs(mean - mpf(tie[n].numerator) / tie[n].denominator) < mpf(10) ** -40, f"(4), {where}, n = {n}")
        one_, two = mp.mpf((p * (1 - q)).numerator) / (p * (1 - q)).denominator, mp.mpf((q * (1 - p)).numerator) / (q * (1 - p)).denominator
        big = sqrt(one_) + sqrt(two)
        dd = mpf(d.numerator) / d.denominator
        top = total + 2 * root
        need(abs(top + (sqrt(one_) - sqrt(two)) ** 2 - 1) < mpf(10) ** -40, f"(5), {where}")
        need(abs(top - (1 - dd**2 / big**2)) < mpf(10) ** -40 and dd < big**2, f"the limit in Lemma 1, {where}")


# ---------------------------------------------------------------- section 2: exact at points where c and s are rational


class Dual:
    """x + y e with e^2 = 0: y is the derivative with respect to th"""

    def __init__(self, x: Q, y: Q = Q(0)) -> None:
        self.x, self.y = Q(x), Q(y)

    @staticmethod
    def of(z: object) -> Dual:
        return z if isinstance(z, Dual) else Dual(Q(z))

    def __add__(self, z):
        z = Dual.of(z)
        return Dual(self.x + z.x, self.y + z.y)

    __radd__ = __add__

    def __neg__(self):
        return Dual(-self.x, -self.y)

    def __sub__(self, z):
        return self + -Dual.of(z)

    def __rsub__(self, z):
        return Dual.of(z) - self

    def __mul__(self, z):
        z = Dual.of(z)
        return Dual(self.x * z.x, self.x * z.y + self.y * z.x)

    __rmul__ = __mul__

    def __truediv__(self, z):
        z = Dual.of(z)
        return Dual(self.x / z.x, (self.y * z.x - self.x * z.y) / z.x**2)

    def __rtruediv__(self, z):
        return Dual.of(z) / self

    def __pow__(self, k: int):
        out = Dual(Q(1))
        for _ in range(k):
            out = out * self
        return out


def legendre(n: int) -> list[Q]:
    """The coefficients of P_n, from Rodrigues' formula"""
    return [Q((-1) ** ((n - i) // 2) * comb(n, (n - i) // 2) * comb(n + i, n), 2**n) if (n - i) % 2 == 0 else Q(0) for i in range(n + 1)]


def big_g(nu, c, s, change: str = ""):
    nine = 8 if change == "16c^2 + 8" else 9
    return nu - 1 / (8 * nu * s**2) - c / (8 * nu**2 * s**3) - (16 * c**2 + nine) / (128 * nu**3 * s**4)


def rest(nu, c, s):
    """r in (10)"""
    return (
        c * (4 * c**2 + 9) / (16 * nu**3 * s**5)
        + (24 * c**2 + 9) / (512 * nu**4 * s**6)
        + c * (16 * c**2 + 9) / (512 * nu**5 * s**7)
        + (16 * c**2 + 9) ** 2 / (16384 * nu**6 * s**8)
    )


def section_2_exact(change: str = "") -> None:
    for k in (Q(11, 10), Q(3, 2), Q(2), Q(7, 2), Q(9)):
        c0, s0 = (k + 1 / k) / 2, (k - 1 / k) / 2
        c, s = Dual(c0, s0), Dual(s0, c0)
        for n in range(1, 13):
            nu = n + HALF
            poly = legendre(n)
            value, derived = at(poly, c), at(slope(poly), c)
            legs = (value, at(legendre(n + 1), c))
            g = c / (2 * s) + s * derived / value
            big_q = nu**2 - 1 / (4 * s0**2)
            where = f"n = {n}, e^th = {k}"
            need(g.y == big_q - g.x**2, f"(7), {where}")
            need((n + 1) * legs[1].x / legs[0].x == nu * c0 + s0 * g.x, f"(8), {where}")
            need(0 < g.x <= n + c0 / (2 * s0) <= nu + 1 / (2 * s0), f"(9), {where}")
            big = big_g(nu, c, s, change)
            need(big.y + big.x**2 - big_q == rest(nu, c0, s0), f"(10), {where}")
            m = c**3 / s**5
            need(-m.y / m.x == 5 * c0 / s0 - 3 * s0 / c0, f"the derivative of c^3/s^5, {where}")
    # (6), for all p, q with p + q < 1 in a grid
    for i in range(1, 12):
        for j in range(i + 1, 24 - i):
            q, p = Q(i, 24), Q(j, 24)
            w = 1 - p - q
            for n in (1, 2, 5):
                need(chance(n, q, p, lambda e: e == 0) == w**n * at(legendre(n), (w + 2 * p * q) / w), f"(6), q = {q}, p = {p}")


def quotient(n: int, c: mpf) -> mpf:
    """P_(n+1)(c)/P_n(c)"""
    r = c
    for k in range(1, n + 1):
        r = ((2 * k + 1) * c - k / r) / (k + 1)
    return r


def slope_g(n: int, c: mpf, s: mpf) -> mpf:
    """g = c/(2s) + s P_n'(c)/P_n(c), with (c^2 - 1) P_n' = n (c P_n - P_(n-1))"""
    return c / (2 * s) + n * (c - 1 / quotient(n - 1, c)) / s


def lemma_2(change: str = "") -> None:
    for n in (190, 400, 1000):
        nu = n + mpf(1) / 2
        for z in (20, 30, 60, 100, 300, 1000, 10**4, 10**6):
            s = z / nu
            c = sqrt(1 + s * s)
            size = c**3 / s**5
            big = big_g(nu, c, s, change)
            where = f"n = {n}, nu s = {z}"
            need(0 < rest(nu, c, s) <= mpf("0.82") * size / nu**3, f"the bound for r, {where}")
            need(mpf("0.999") * nu <= big <= nu, f"the bounds for G, {where}")
            need(0 <= 5 * c / s - 3 * s / c <= mpf("0.28") * nu, f"the bound for S'/S, {where}")
            g = slope_g(n, c, s)
            need(0 < g <= mpf("1.025") * nu, f"the bound for g, {where}")
            if z >= 60:
                need(abs(g - big) <= mpf(6) / 5 * size / nu**4, f"Lemma 2, {where}")
                need(size / nu**4 / 10 <= big - g, f"the size of G - g, {where}")  # not in the proof: the bound is not far off
    th = mp.asinh(mpf(60) / 190) - mp.asinh(mpf(20) / 190)
    need(190 * th > 38 and exp(-mpf("0.719") * 38) < mpf(2) / 10**12, "the first term in step 3")


# ---------------------------------------------------------------- sections 3 and 4


def places() -> list[tuple[Q, Q, Q]]:
    """q, p, T with p + q < 1 and T rational: p/(1 - p) = k^2 q/(1 - q)"""
    out = []
    for y in (Q(1, 20), Q(1, 5), Q(2, 5), Q(3, 4)):
        for k in (Q(11, 10), Q(6, 5), Q(3, 2), Q(2)):
            x = k * k * y
            if x * y < 1:
                q, p = y / (1 + y), x / (1 + x)
                out.append((q, p, k * y * (1 - p) * (1 - q)))
    return out


def phi_0(a, t, v, h, r, change: str = ""):
    """(12), with r = R"""
    w, m = h - v * t, 1 - 2 * v - v * h * t
    b = 1 / (2 + h * t + 2 * r)
    e = 1 + 2 * a * t
    last = 128 if change != "64 in (12)" else 64
    return (
        (1 - v * t) / 2
        - e / 2 * (1 - t * b)
        + w**2 * t / (8 * e * r)
        + m * w**2 * t**2 / (8 * e**2 * r**2)
        + (16 * m**2 + 9 * w**2) * w**2 * t**3 / (last * e**3 * r**3)
    )


def section_3(change: str = "") -> None:
    for q, p, big_t in places():
        d, v, w, h = p - q, q * (1 - q), 1 - p - q, 1 - 2 * q
        need(big_t**2 == p * q * (1 - p) * (1 - q), "T")
        c, s, t, r = (w + 2 * p * q) / w, 2 * big_t / w, d / v, big_t / v
        need(c * c - s * s == 1, "c^2 - s^2")
        d2 = p * (1 - q) + q * (1 - p) + 2 * big_t
        need(w * (c + s) == 1 - d * d / d2, "w(c + s)")
        need(r**2 == 1 + h * t - v * t**2 == (1 + h * t / 2) ** 2 - t**2 / 4 and d2 == v * (2 + h * t + 2 * r), "R^2 and D^2")
        need(h**2 == 1 - 4 * v and w == h - v * t and w + 2 * p * q == 1 - 2 * v - v * h * t, "h, w, m")
        for n in range(1, 9):
            nu = n + HALF
            poly = legendre(n)
            g = c / (2 * s) + s * at(slope(poly), c) / at(poly, c)
            phi = (nu + HALF) * (1 - d) - w * (nu * c + s * g)
            gain = f(n + 1, q, p) - f(n, q, p)
            where = f"q = {q}, p = {p}, n = {n}"
            need((phi > 0) == (gain > 0) and (phi < 0) == (gain < 0), f"the sign of Phi, {where}")
            e = g - nu + 1 / (8 * nu * s**2)
            need(phi == (1 - d) / 2 - nu * d * (1 - d / d2) + w**2 / (16 * nu * big_t) - 2 * big_t * e, f"(11), {where}")
            a = v * (nu - 1 / (2 * d))
            need(nu * d == HALF + a * t, f"a, {where}")
            need(phi == phi_0(a, t, v, h, r, change) + 2 * big_t * (big_g(nu, c, s) - g), f"(12), {where}")


Series = list[Q]


def mul(a: Series, b: Series) -> Series:
    return [sum((a[i] * b[k - i] for i in range(k + 1)), Q(0)) for k in range(len(a))]


def inverse(a: Series) -> Series:
    out = [1 / Q(a[0])]
    for k in range(1, len(a)):
        out.append(-sum((a[i] * out[k - i] for i in range(1, k + 1)), Q(0)) / a[0])
    return out


def root_of(a: Series) -> Series:
    """The square root of a series with constant term 1"""
    out = [Q(1)]
    for k in range(1, len(a)):
        out.append((a[k] - sum((out[i] * out[k - i] for i in range(1, k)), Q(0))) / 2)
    return out


def coefficients(q: Q, a: Q) -> Series:
    """Phi_0 up to t^3, from (12)"""

    def up(x: Series, k: int) -> Series:
        return [*[Q(0)] * k, *x][:4]

    v, h = q * (1 - q), 1 - 2 * q
    r = root_of([Q(1), h, -v, Q(0)])
    b = inverse([2 + 2 * r[0], h + 2 * r[1], 2 * r[2], 2 * r[3]])
    e, w, m = [Q(1), 2 * a, Q(0), Q(0)], [h, -v, Q(0), Q(0)], [1 - 2 * v, -v * h, Q(0), Q(0)]
    w2, er = mul(w, w), mul(e, r)
    parts = [
        [HALF, -v / 2, Q(0), Q(0)],
        [-x / 2 for x in e],
        [x / 2 for x in up(mul(e, b), 1)],
        [x / 8 for x in up(mul(w2, inverse(er)), 1)],
        [x / 8 for x in up(mul(mul(m, w2), inverse(mul(er, er))), 2)],
        [x / 128 for x in up(mul(mul([16 * x + 9 * y for x, y in zip(mul(m, m), w2)], w2), inverse(mul(er, mul(er, er)))), 3)],
    ]
    return [sum(column, Q(0)) for column in zip(*parts)]


def big_k(v, h, change: str = ""):
    return (Q(3, 2) - 8 * v + 10 * v**2 - h * (1 - (4 if change == "1 - 4v in K" else 3) * v)) / 8


def forms(q, a, change: str = ""):
    """F_1, F_2, F_3 of Lemma 3"""
    v, h = q * (1 - q), 1 - 2 * q
    xi = a - Q(1, 4) + v if isinstance(q, Q) else a - mpf(1) / 4 + v
    k = big_k(v, h, change) if isinstance(q, Q) else (mpf(3) / 2 - 8 * v + 10 * v**2 - h * (1 - 3 * v)) / 8
    return -xi, -q * h / 4 + v * xi, k + h**2 / 4 * (2 * xi**2 - xi)


def a_2(q):
    return (1 - 6 * q + 14 * q**2 - 16 * q**3 + 12 * q**4) / 16


def lemma_3_identity(change: str = "") -> None:
    for i in range(9):
        q = Q(i, 9)  # more than 6 different values
        v, h = q * (1 - q), 1 - 2 * q
        a_1 = -q * h / 4
        need(a_2(q) == big_k(v, h, change) + v * a_1, f"a_2, q = {q}")
        need(16 * a_2(q) == (1 - 3 * q) ** 2 + q**2 * (1 - 2 * q) * (5 - 6 * q), f"16 a_2, q = {q}")
        need(1 - 16 * a_2(q) == 2 * q * (3 - 7 * q + 8 * q**2 - 6 * q**3), f"1 - 16 a_2, q = {q}")
        for a in (Q(-1), Q(-1, 3), Q(0), Q(2, 5), Q(3)):  # more than 3 different values
            need(coefficients(q, a) == [0, *forms(q, a, change)], f"F_1, F_2, F_3, q = {q}, a = {a}")
            for t in (Q(1, 100), Q(1, 7)):
                one, two, three = forms(q, a, change)
                b, xi = a - (Q(1, 4) - v + a_1 * t + a_2(q) * t**2), a - Q(1, 4) + v
                right = -b * (1 - t * v) + t**3 * v * a_2(q) + t**2 * h**2 / 4 * xi * (2 * xi - 1)
                need(one + t * two + t**2 * three == right, f"(14), q = {q}, a = {a}, t = {t}")
    for i in range(51):
        q = Q(i, 100)
        need(0 <= a_2(q) <= Q(1, 16) and 0 <= q * (1 - 2 * q) / 4 <= Q(1, 32), f"the bounds for a_1, a_2, q = {q}")


def lemma_3_circle(change: str = "") -> None:
    for i in range(1, 20):
        q = mpf(i) / 40
        v, h = q * (1 - q), 1 - 2 * q
        for k in range(48):
            t = mp.expjpi(mpf(k) / 24) / 2
            r2 = 1 + h * t - v * t * t
            r = sqrt(r2)
            b = 1 / (2 + h * t + 2 * r)
            where = f"q = {i}/40, t = e^(2 pi i {k}/48)/2"
            need(abs(h - v * t) <= 1 and abs(1 - 2 * v - v * h * t) <= 1 and 2 * abs(r2 - 1) <= 1 + mpf(10) ** -40, f"w, m, R^2, {where}")
            need(r.real >= mpf("0.683") and abs(r - 1) <= mpf("0.298") and abs(b) <= mpf("0.3444"), f"R and B, {where}")
            for a in (mpf(-1) / 2, mpf(0), mpf(1) / 2):
                need(abs(phi_0(a, t, v, h, r)) <= mpf("1.43"), f"Phi_0 on the circle, {where}")


def real_phi(q: mpf, t: mpf, n: int) -> tuple[mpf, mpf, mpf]:
    """a, Phi from the Legendre polynomials, and Phi_0"""
    v, h = q * (1 - q), 1 - 2 * q
    d = v * t
    p, w, nu = q + d, h - v * t, n + mpf(1) / 2
    a = v * (nu - 1 / (2 * d))
    c = (w + 2 * p * q) / w
    phi = (nu + mpf(1) / 2) * (1 - d) - w * (n + 1) * quotient(n, c)
    return a, phi, phi_0(a, t, v, h, sqrt(1 + h * t - v * t * t))


def remainders(change: str = "") -> None:
    """(13), the remainder in Lemma 3, and (15)"""
    for q in ("0.01", "0.1", "0.25", "0.4", "0.49"):
        q = mpf(q)
        v, h = q * (1 - q), 1 - 2 * q
        for t in (mpf(1) / 100, mpf(1) / 300):
            star = mpf(1) / 4 - v - q * h / 4 * t + a_2(q) * t * t
            centre = 1 / (2 * v * t) - mpf(1) / 2
            low, high = floor(centre - 1 / (2 * v)) + 1, ceil(centre + 1 / (2 * v)) - 1
            middle = floor(centre + star / v)
            for n in sorted({low, middle - 2, middle - 1, middle, middle + 1, middle + 2, high}):
                if not low <= n <= high:
                    continue
                a, phi, main = real_phi(q, t, n)
                where = f"q = {q}, t = {t}, n = {n}"
                need(2 * abs(a) <= 1, f"the range of a, {where}")
                need(abs(phi - main) <= mpf("1.25") * t**4, f"(13), {where}")
                one, two, three = forms(q, a)
                if change == "no F_3":
                    three = 0
                short = t * one + t**2 * two + t**3 * three
                need(abs(main - short) <= mpf("23.4") * t**4, f"Lemma 3, {where}")
                need(abs(phi - short) <= t**4, f"the size of the remainder, {where}")  # not in the proof: 25 is far from sharp
                if abs(a - star) >= 26 * t**3:
                    need(phi * (star - a) > 0, f"(15), {where}")


# ---------------------------------------------------------------- Theorem A, section 5


def best(q: mpf, p: mpf) -> int:
    """The least n with Z_(n+1) >= (1 - d) Z_n; section_1 tests this rule and quotient() against the game"""
    w = 1 - p - q
    c, limit = (w + 2 * p * q) / w, (1 - p + q) / w
    r, n = c, 0
    while r < limit:
        n += 1
        r = ((2 * n + 1) * c - n / r) / (n + 1)
    return n


def theorem_a(change: str = "") -> None:
    for i in range(1, 25):
        q = mpf(i) / 50
        v = q * (1 - q)
        for k in range(12):
            t = 1 / (100 + 17 * mpf(k) + mpf(k * i) / 7)
            d = v * t
            kappa, mu = (1 - 2 * q) / (4 * q * (1 - q) ** 2), a_2(q) / v**3
            star = 1 / (2 * d) - mpf(3) / 2 + 1 / (4 * v) - (kappa if change != "no kappa" else 0) * d + mu * d * d
            # not in the proof: the observed error is less than d^3/v^4, a small part of 26 d^3/v^4
            error = d**3 / v**4
            need(ceil(star - error) <= best(q, q + d) <= ceil(star + error), f"Theorem A, q = {q}, t = {t}")


def section_5(change: str = "") -> None:
    for i in range(1, 50):
        for k in (100, 150, 400, 10**4):
            q, t = Q(i, 100), Q(1, k)
            v = q * (1 - q)
            d = v * t
            p = q + d
            where = f"q = {q}, t = {t}"
            b = p**2 - 3 * p * q - p + q**2 + 2 * q
            beta, alpha = b / v, (1 - p) * q * (1 - 3 * d) / v
            need(beta == 1 - (1 + q) * t + v * t * t and alpha == (1 - q * t) * (1 - 3 * v * t), f"alpha and beta, {where}")
            other = ((1 - q) ** 2 - 3 * (1 - q) * (1 - p) - (1 - q) + (1 - p) ** 2 + 2 * (1 - p), (1 - (1 - q)) * (1 - p))
            need(other == (b, (1 - p) * q), f"the image of b and (1 - p)q, {where}")
            need(alpha - beta == (1 - 3 * v) * t + v * (3 * q - 1) * t * t, f"alpha - beta, {where}")
            shift = Q(3, 2) if change != "1/2 in A_0" else HALF
            a_0 = 1 / (2 * d) - shift + 1 / (4 * v)
            big_a = 1 / (2 * d) - Q(3, 2) + 1 / (4 * p * (1 - p))
            need(v * a_0 == 1 / (2 * t) - 3 * v / 2 + Q(1, 4), f"v A_0, {where}")
            need(abs(big_a - a_0) <= Q(26, 100) * t / v, f"A - A_0, {where}")
            four = (
                (1 - 3 * v) * (1 - beta) / (2 * beta),
                v * (3 * q - 1) * t / (2 * beta),
                (1 - alpha**2 / beta**3) / 4,
                t * alpha**3 / (4 * beta**5),
            )
            need(all(abs(x) <= y * t for x, y in zip(four, (Q(77, 100), Q(13, 100), Q(12, 10), Q(27, 100)))), f"the four terms, {where}")
            need(t / 32 + t**2 / 16 + 26 * t**3 <= Q(35, 1000) * t, f"e_1, {where}")
            # the root itself
            dd, bb, cc = (mpf(z.numerator) / z.denominator for z in (d, b, (1 - p) * q * (1 - 3 * d)))
            root = (sqrt(bb**2 + 2 * dd * cc) - bb) / (2 * dd**2)
            need(abs(2 * root**2 * dd**3 + 2 * root * bb * dd - cc) < mpf(10) ** -30, f"the root n^-, {where}")
            diff = v.numerator * (root - mpf(a_0.numerator) / a_0.denominator) / v.denominator
            low = sum((mpf(x.numerator) / x.denominator for x in four[:3]), mpf(0))
            high = low + mpf(four[3].numerator) / four[3].denominator
            need(low - mpf(10) ** -30 <= diff <= high + mpf(10) ** -30, f"v(n^- - A_0), {where}")
            need(abs(diff) <= mpf("2.4") * t.numerator / t.denominator, f"n^- - A_0, {where}")
            # steps 2 to 4
            big_x, big_y = p + q, 1 / (2 * d) - HALF
            need(100 * big_x <= 201 * q and v >= q / 2 and v * Q(402, 100) >= big_x, f"X, q and v, {where}")
            need(d**2 * abs(1 - 2 * p) / (4 * p**2 * (1 - p) ** 2) < Q(1, 100), f"dA/dY, {where}")
            need(a_0 - 1 / (4 * v) == big_y - 1, f"A_0 and Y, {where}")
            need(Q(27, 10) * d / v**2 <= 22 / (big_y * big_x**2), f"the bad distance, {where}")
    # dA/dY as a difference quotient at fixed X
    for big_x, y in ((mpf("0.3"), 700), (mpf("0.9"), 400)):

        def value(yy: mpf) -> mpf:
            p = (big_x + 1 / (2 * yy + 1)) / 2
            return yy - 1 + 1 / (4 * p * (1 - p))

        step, d = mpf(10) ** -15, mpf(1) / (2 * y + 1)
        p = (big_x + d) / 2
        need(abs((value(y + step) - value(y - step)) / (2 * step) - 1 - d**2 * (1 - 2 * p) / (4 * p**2 * (1 - p) ** 2)) < mpf(10) ** -20, "dA/dY")
    for i in range(1, 60):  # step 3
        for k in range(i + 1, 120):
            q, p = Q(i, 1000), Q(k, 240)
            d, v = p - q, q * (1 - q)
            if 0 < d and 100 * d > v and p + q <= HALF:
                need(q <= 134 * d and p <= 135 * d and p + q <= 269 * d and (1 - p) / p >= 1 / (270 * d), f"step 3, q = {q}, p = {p}")
    need(Q(3, 16) * Q(13, 16) == Q(39, 256) and Q(39, 25600) > Q(15, 10000) and (1 / Q(15, 10000) - 1) / 2 < 334, "step 3, X > 1/2")
    need((HALF - Q(1, 1001)) / 2 >= Q(249, 1000) and Q(249, 1000) * Q(751, 1000) >= Q(186, 1000) and Q(1, 1001) <= Q(186, 10**5), "step 4")
    need(Q(2504, 10000) / Q(186, 1000) < 2, "step 4, the last bound")


# ---------------------------------------------------------------- section 6


def section_6(change: str = "") -> None:
    for n in range(1, 11):
        u, v = u_poly(n), v_poly(n)
        du, dv = slope(u), slope(v)
        n_v = n if change == "n V in (17)" else n + 1
        for i in range(0, 13):
            z = Q(i, 12)
            big_u, big_v = at(u, z), at(v, z)
            need((1 - z) * at(du, z) == n_v * big_v - n * big_u, f"(17), first, n = {n}, z = {z}")
            need(z * (1 - z) * at(dv, z) == n * big_u - (1 + n * z) * big_v, f"(17), second, n = {n}, z = {z}")
            x, y = big_u / big_v, z * big_v / big_u
            q, p = y / (1 + y), x / (1 + x)
            dx = (at(du, z) * big_v - big_u * at(dv, z)) / big_v**2
            dy = big_v / big_u + z * (at(dv, z) * big_u - big_v * at(du, z)) / big_u**2
            need(dy > 0 and p > q and (p + q < 1 or z == 1), f"y increases and p > q, n = {n}, z = {z}")
            dp, dq = dx / (1 + x) ** 2, dy / (1 + y) ** 2
            p_dash = dp / dq
            need(p_dash * q * (1 - q) * (q - n * (p - q)) == p * (1 - p) * (n * (p - q) + p - 1), f"(18), n = {n}, z = {z}")
            if 0 < i < 12 and n <= 6:
                need(f(n + 1, q, p) == f(n, q, p), f"(16), n = {n}, z = {z}")
            if i == 0:
                need((q, p, p_dash) == (0, Q(1, n + 1), Q(n, 2 * (n + 1))), f"the end q = 0, n = {n}")
                need(second(n, z) == Q(2 * n * n + 5 * n + 2, 6 * (n + 1)), f"4(a), n = {n}")
            if i == 12:
                need((q, p, p_dash) == (Q(n, 2 * n + 1), Q(n + 1, 2 * n + 1), 1), f"the end q = n/(2n + 1), n = {n}")
                wanted = Q(4 * (2 * n + 1), n * (2 * n * n + n - (1 if change != "2n^2 + n + 1" else -1)))
                need(second(n, z) == wanted, f"4(b), n = {n}")


def second(n: int, z: Q) -> Q:
    """p''(q) at the point z of the curve (16), from power series in the parameter"""

    def shifted(poly: list[int]) -> Series:
        return [sum((Q(comb(r, i) * c) * z ** (r - i) for r, c in enumerate(poly) if r >= i), Q(0)) for i in range(3)]

    u, v = shifted(u_poly(n)), shifted(v_poly(n))
    x, y = mul(u, inverse(v)), mul(mul([z, Q(1), Q(0)], v), inverse(u))
    p, q = (mul(e, inverse([1 + e[0], e[1], e[2]])) for e in (x, y))
    first = p[1] / q[1]
    return 2 * (p[2] - first * q[2]) / q[1] ** 2


# ---------------------------------------------------------------- section 7


def section_7(change: str = "") -> None:
    for i in range(26):
        q = Q(i, 100)
        v, h = q * (1 - q), 1 - 2 * q
        k = big_k(v, h)
        need(8 * k - HALF == -3 * q - q**2 + 6 * q**3 + 10 * v**2, f"K, q = {q}")
        need(-Q(325, 100) * q <= 8 * k - HALF <= 0 and Q(1, 16) - Q(41, 100) * q <= k <= Q(1, 16), f"the bounds for K, q = {q}")
        need(-q * h / 4 == -q / 4 + q * q / 2, f"qh/4, q = {q}")
    for j in range(1, 13):
        q = (1 - sqrt(mpf(j) / (j + 1))) / 2
        v = q * (1 - q)
        need(abs(v - mpf(1) / (4 * (j + 1))) < mpf(10) ** -45, f"v, j = {j}")
        for n in (1, 5, 40):
            d, k = mpf(1) / (2 * (n + j) - 1), n + 2 * j - 1
            a = v * (k + mpf(1) / 2 - 1 / (2 * d))
            need(abs(a - (mpf(1) / 4 - v)) < mpf(10) ** -45 and 2 * q + d < 1, f"a = a_0, j = {j}, n = {n}")
            need(abs(n + j - mpf(1) / 2 - 2 * (j + 1) * v / d) < mpf(10) ** -40, f"t and n, j = {j}, n = {n}")
    wide = mpf(1600 if change != "160 j" else 160)
    for j in (3000, 5000, 20000):
        mp.dps = 80
        q = (1 - sqrt(mpf(j) / (j + 1))) / 2
        v, h = q * (1 - q), 1 - 2 * q
        need(q < mpf("8.4e-5") and abs(1 / q - 4 * (j + 1) * (1 - q)) < mpf(10) ** -50, f"q, j = {j}")

        def sign(n: int) -> int:
            """The sign of Phi from (12) and (13), if they decide it"""
            t = 2 * (j + 1) / (n + j - mpf(1) / 2)
            main = phi_0(mpf(1) / 4 - v, t, v, h, sqrt(1 + h * t - v * t * t))
            error = mpf("1.25") * t**4
            return 1 if main > error else -1 if main < -error else 0

        # both bounds of Theorem D: f falls at 2 j^2 + 1600 j and rises shortly above 2 j^2 - 1600 j
        need(sign(2 * j * j + 1600 * j) == -1 and sign(2 * j * j - int(wide) * j + j) == 1, f"Theorem D, j = {j}")
        l_value = (j + 1) / (2 * q * (1 + mpf("2512.5") * q))
        need(l_value > mpf("0.41") * (j + 1) / q > 2 * (j + 1) / (5 * q) + 1, f"L, j = {j}")
        need(l_value - 1 - j + mpf(1) / 2 > 2 * j * j - wide * j, f"the lower bound, j = {j}")
        top = (j + 1) / (2 * q * (1 - mpf("2512.5") * q))
        need(top - j + mpf(3) / 2 <= 2 * j * j + wide * j, f"the upper bound, j = {j}")
        for t in (q, 4 * q - 10050 * q * q, 4 * q + 10050 * q * q, 5 * q):
            phi = phi_0(mpf(1) / 4 - v, t, v, h, sqrt(1 + h * t - v * t * t))
            need(abs(phi / t**2 - (t - 4 * q) / 16) <= 628 * q * q, f"E, j = {j}")
            need((phi > mpf("1.25") * t**4) if t > 4 * q else (phi < -mpf("1.25") * t**4), f"the sign for t near 4q, j = {j}")
        mp.dps = 50


CHECKS: list[tuple[Callable[[str], None], str, tuple[str, ...]]] = [
    (section_1, "section 1: (1) to (5), Lemma 1", ("keep 1 + d",)),
    (section_2_exact, "section 2: (6) to (10)", ("16c^2 + 8",)),
    (lemma_2, "Lemma 2 and the bounds in its proof", ("16c^2 + 8",)),
    (section_3, "section 3: (11), (12)", ("64 in (12)",)),
    (lemma_3_identity, "Lemma 3: F_1, F_2, F_3 as identities, a_2, (14)", ("1 - 4v in K",)),
    (lemma_3_circle, "Lemma 3: the bounds on the circle", ()),
    (remainders, "(13), the remainder in Lemma 3, (15)", ("no F_3",)),
    (theorem_a, "Theorem A", ("no kappa",)),
    (section_5, "section 5: the bounds in steps 1 to 4", ("1/2 in A_0",)),
    (section_6, "section 6: (16) to (18), question 4", ("n V in (17)", "2n^2 + n + 1")),
    (section_7, "section 7: Theorem D", ("160 j",)),
]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    mp.dps = 50
    if args == ["--self-test"]:
        for check, name, changes in CHECKS:
            for change in changes:
                try:
                    check(change)
                except Wrong as error:
                    print(f"noticed: {name}, with {change!r}: {error}")
                else:
                    print(f"NOT noticed: {name}, with {change!r}", file=sys.stderr)
                    return 1
        return 0
    for check, name, _ in CHECKS:
        try:
            check("")
        except Wrong as error:
            print(f"WRONG: {error}", file=sys.stderr)
            return 1
        print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
