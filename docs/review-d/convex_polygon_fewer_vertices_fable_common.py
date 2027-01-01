"""Shared helpers of the reviewer's helper CV1. Own code; nothing is imported from the repository.

Exact enclosures: pi, sin^2(pi/n) and eps(n) = (4/n) sin^2(pi/n) between two fractions.
Polygon helpers with whole numbers or fractions.
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from math import floor

ROUND = 10**60  # all enclosures are rounded outwards to this denominator


def down(x: Fraction) -> Fraction:
    return Fraction(floor(x * ROUND), ROUND)


def up(x: Fraction) -> Fraction:
    return Fraction(-floor(-x * ROUND), ROUND)


def _arctan_inv(q: int, terms: int = 60) -> tuple[Fraction, Fraction]:
    """arctan(1/q) between two consecutive partial sums of its alternating series."""
    total = Fraction(0)
    prev = Fraction(0)
    for j in range(terms):
        prev = total
        total += Fraction((-1) ** j, (2 * j + 1) * q ** (2 * j + 1))
    return min(prev, total), max(prev, total)


_A5 = _arctan_inv(5)
_A239 = _arctan_inv(239)
PI_LO = down(16 * _A5[0] - 4 * _A239[1])
PI_HI = up(16 * _A5[1] - 4 * _A239[0])
assert PI_LO < PI_HI and PI_HI - PI_LO < Fraction(1, 10**55)
assert Fraction(314159265358979, 10**14) < PI_LO and PI_HI < Fraction(314159265358980, 10**14)


def sin_bounds(x_lo: Fraction, x_hi: Fraction) -> tuple[Fraction, Fraction]:
    """sin between fractions for 0 <= x_lo <= x <= x_hi <= 3/2 (sin increases there, the series alternates with decreasing terms)."""
    assert 0 <= x_lo <= x_hi <= Fraction(3, 2)

    def partial(x: Fraction, terms: int) -> Fraction:
        term, total = x, Fraction(0)
        for j in range(terms):
            total += term
            term = -term * x * x / ((2 * j + 2) * (2 * j + 3))
        return total

    return down(partial(down(x_lo), 24)), up(partial(up(x_hi), 25))


@lru_cache(maxsize=None)
def sin2_bounds(n: int) -> tuple[Fraction, Fraction]:
    """sin^2(pi/n), n >= 3."""
    assert n >= 3
    lo, hi = sin_bounds(PI_LO / n, PI_HI / n)
    assert 0 < lo <= hi
    return down(lo * lo), up(hi * hi)


def eps_bounds(n: int) -> tuple[Fraction, Fraction]:
    lo, hi = sin2_bounds(n)
    return Fraction(4, n) * lo, Fraction(4, n) * hi


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def det(u, v):
    return u[0] * v[1] - u[1] * v[0]


def area2(pts) -> object:
    """Twice the signed area (shoelace)."""
    s = 0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return s


def strictly_convex_ccw(pts) -> bool:
    """All turns left and the polygon goes round exactly once."""
    n = len(pts)
    if n < 3:
        return False
    if not all(cross(pts[i - 2], pts[i - 1], pts[i]) > 0 for i in range(n)):
        return False
    return all(cross(pts[0], pts[i], pts[i + 1]) > 0 for i in range(1, n - 1))


def hull(points):
    """Convex hull (monotone chain), counterclockwise, exact for whole numbers and fractions."""
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]
