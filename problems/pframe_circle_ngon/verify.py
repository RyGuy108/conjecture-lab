"""Check the finite part of PROOF.md: Lemma 5 (6 <= N <= 81) and Lemmas 7, 8, 9 (N = 5).

Run from the repo root:
    uv run python problems/pframe_circle_ngon/verify.py            # the recorded result
    uv run python problems/pframe_circle_ngon/verify.py PATH       # another input, e.g. a control

The input holds only parameters: up to which N the finite check goes, where to cut the range of Q for each N, and for N = 5 the
slices of t with their radius rho and the length K of the exact part of the series. Every inequality is computed here.
Numbers are integers in units of 1/ONE. Functions called *_up round up and *_lo round down.
"""

from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction
from math import comb, isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
ONE = 1 << 64


class Failed(Exception):
    pass


def need(condition: bool, what: str) -> None:
    if not condition:
        raise Failed(what)


def up(x: Fraction | int) -> int:
    x = Fraction(x) * ONE
    return -((-x.numerator) // x.denominator)


def lo(x: Fraction | int) -> int:
    x = Fraction(x) * ONE
    return x.numerator // x.denominator


def mul_up(a: int, b: int) -> int:
    return -((-a * b) // ONE)


def sqrt_up(a: int) -> int:
    """Upper bound for the square root of a/ONE, in units of 1/ONE."""
    r = isqrt(a * ONE)
    return r if r * r == a * ONE else r + 1


def frac(text: object) -> Fraction:
    need(isinstance(text, str), f"not an exact fraction: {text!r}")
    return Fraction(text)  # type: ignore[arg-type]


# ---------------------------------------------------------------- N >= 6


class Majorant:
    """Upper bounds for the power sums of N points with |S_j| <= s_j (j <= m), and for the sum over B of D_k T_k (PROOF.md, 2)."""

    def __init__(self, n: int) -> None:
        self.n, self.m = n, n // 2
        m = self.m
        self.w = [0] + [comb(2 * m, m - j) for j in range(1, m + 1)]
        self.last = 40 * n if n <= 12 else 4 * n  # terms k < last are taken one by one
        self.direct = (
            3 * n + m if n < 10 else n
        )  # for k < direct by the recursion for power sums, then by (5)
        self.terms = []
        for k in range(m + 1, self.last):
            multiple = k % n == 0
            if ((k - m) % 2 == 0) == multiple:
                self.terms.append((k, up(Fraction(1, comb(k + m - 1, 2 * m - 1)))))
        # sum of D_k over all k >= last
        r = 2 * m - 1
        self.tail = up(Fraction(r, (r - 1) * comb(self.last + m - 2, r - 1)))
        self.q_star = n * n * (sum(d for _, d in self.terms) + self.tail)
        # sum over k >= last of 2 a (a - 1) D_k / N^2 with a = k + m - 1, which is at least the sum of n_k^2 D_k
        self.tail2 = up(
            Fraction(
                2 * r * (r - 1) * (r - 2),
                n * n * (r - 3) * comb(self.last + m - 4, r - 3),
            )
        )

    def roots(self, q: int) -> list[int]:
        return [0] + [sqrt_up(-((-q) // self.w[j])) for j in range(1, self.m + 1)]

    def bad(self, s: list[int], cap: bool) -> int:
        """Upper bound for the sum. With cap, |S_k| <= N is used too; without it Lemma 3 applies."""
        n, m = self.n, self.m
        big = n * ONE
        if cap:
            s = [min(x, big) for x in s]
        e = [ONE] + [0] * (n - 1)
        for j in range(1, m + 1):
            e[j] = -((-sum(s[i] * e[j - i] for i in range(1, j + 1))) // (j * ONE))
        for j in range(m + 1, n):
            e[j] = e[n - j]
        sigma = sum(e[1:])
        power = [big] + s[1:]
        gap = [0]  # |S_{nN}| >= N - gap[n]
        for k in range(m + 1, self.direct):
            v = -((-sum(e[j] * power[k - j] for j in range(1, min(k, n)))) // ONE)
            if k % n == 0:
                gap.append(gap[-1] + v)
                power.append(big)
                continue
            v += k * e[k] if k < n else power[k - n]
            power.append(min(v, big) if cap else v)
        total = 0
        for k, d in self.terms:
            turns = (k + m) // n
            if k >= self.direct:
                r = abs(k - turns * n)
                t = (s[r] if r else 0) + turns * n * sigma
                t = mul_up(t, t)
            elif k % n:
                t = mul_up(power[k], power[k])
            else:
                t = 2 * n * gap[turns]
            if cap:
                t = min(t, n * big)
            total += mul_up(d, t)
        if cap:
            return total + n * n * self.tail
        t = s[m] + n * sigma
        return total + mul_up(self.tail2, mul_up(t, t))


def check_n(n: int, cuts: list[Fraction]) -> None:
    """Lemma 5 for one N, from cut points q_0 < q_1 < ... of the range of Q."""
    major = Majorant(n)
    q = [lo(c) for c in cuts]
    need(
        bool(q) and q[0] > 0 and all(a < b for a, b in itertools.pairwise(q)),
        f"N = {n}: cut points out of order",
    )
    need(
        major.bad(major.roots(q[0]), cap=False) <= q[0],
        f"N = {n}: the first range fails",
    )
    for a, b in itertools.pairwise(q):
        need(
            major.bad(major.roots(b), cap=True) <= a,
            f"N = {n}: Q from {a} to {b} fails",
        )
    if n != 7:
        need(q[-1] >= major.q_star, f"N = {n}: the cut points stop below Q*")
        return
    # N = 7: boxes in (|S_1|, |S_2|, |S_3|) for q_last < Q < Q*
    top = tuple(major.roots(major.q_star)[1:])
    w = major.w[1:]
    stack = [((0, 0, 0), top, 0)]
    while stack:
        low, high, depth = stack.pop()
        q_low = sum(c * (x * x // ONE) for c, x in zip(w, low, strict=True))
        if (
            q_low >= major.q_star
            or sum(c * mul_up(x, x) for c, x in zip(w, high, strict=True)) <= q[-1]
        ):
            continue
        if major.bad([0, *high], cap=True) <= q_low:
            continue
        need(depth < 40, "N = 7: a box could not be settled")
        i = max(range(3), key=lambda j: w[j] * (high[j] - low[j]) ** 2)
        mid = (low[i] + high[i]) // 2
        stack.append((low, (*high[:i], mid, *high[i + 1 :]), depth + 1))
        stack.append(((*low[:i], mid, *low[i + 1 :]), high, depth + 1))


# ---------------------------------------------------------------- N = 5, t = p/2 - 1


def coefficient(k: int, t: Fraction) -> Fraction:
    """|d_k| for k >= 2: the product of (l - 1 - t)/(l + 2 + t) over 2 <= l < k. It decreases in t."""
    value = Fraction(1)
    for step in range(2, k):
        value *= Fraction(step - 1 - t, step + 2 + t)
    return value


def arcsin_up(x: Fraction) -> Fraction:
    """arcsin x <= x + x^3/6 + (3/40) x^5/(1 - x^2) for 0 <= x < 1, since its Taylor coefficients decrease."""
    return x + x**3 * Fraction(1, 6) + Fraction(3 * x**5, 40 * (1 - x * x))


def log_bounds(y: Fraction) -> tuple[Fraction, Fraction]:
    """Bounds for ln(1/y), 0 < y <= 1, from 2 artanh(v) with v = (1 - y)/(1 + y)."""
    v = Fraction(1 - y, 1 + y)
    terms = 40
    total = sum(
        (Fraction(2 * v ** (2 * i + 1), 2 * i + 1) for i in range(terms)), Fraction(0)
    )
    rest = Fraction(2 * v ** (2 * terms + 1), (2 * terms + 1) * (1 - v * v))
    return Fraction(lo(total), ONE), Fraction(up(total + rest), ONE)


def exp_defect(x: Fraction, terms: int) -> Fraction:
    """x - x^2/2 + x^3/6 - ..., with the given number of terms: above 1 - exp(-x) for x >= 0 if it is odd, below if even."""
    total, term = Fraction(0), Fraction(-1)
    for i in range(1, terms + 1):
        term *= Fraction(-x, i)
        total += term
    return total


def curvature_low(
    y1: Fraction,
    y2: Fraction,
    t1: Fraction,
    t2: Fraction,
    log1: Fraction,
    log2: Fraction,
) -> Fraction:
    """Lower bound for 2 g_t'' = (3 - 4y) + t (2 - 2y) - M B on [y1, y2] x [t1, t2] (PROOF.md, Lemma 7).

    M = (1 - y^t)/t increases in ln(1/y) and decreases in t; B = (1 - 2y) + t (3 - 4y) + t^2 (2 - 2y).
    log1 >= ln(1/y1) and log2 <= ln(1/y2).
    """
    m_up = Fraction(exp_defect(t1 * log1, 9), t1) if t1 else log1
    m_low = Fraction(exp_defect(t2 * log2, 8), t2)
    b_up = (
        1 - 2 * y1 + max(t1 * (3 - 4 * y1), t2 * (3 - 4 * y1)) + t2 * t2 * (2 - 2 * y1)
    )
    product = m_up * b_up if b_up >= 0 else m_low * b_up
    return 3 - 4 * y2 + t1 * (2 - 2 * y2) - product


def check_near(t1: Fraction, t2: Fraction, rho: Fraction) -> None:
    """Lemma 7: the N-gon is the only minimum among the configurations with |e_1| + |e_2| <= rho, for t in [t1, t2]."""
    need(
        0 <= t1 < t2 <= 1 and 0 < rho < Fraction(1, 5),
        "Lemma 7: parameters out of range",
    )
    a = Fraction(4, 5) * arcsin_up(rho)
    sin_a, cos_a = a, 1 - a * a * Fraction(1, 2)  # sin a <= a, cos a >= 1 - a^2/2
    root5_lo, root5_up = Fraction(root_lo(5), ONE), Fraction(root_lo(5) + 1, ONE)
    # cos 72 = (sqrt 5 - 1)/4, cos 144 = -(sqrt 5 + 1)/4, sin 72 = sqrt(10 + 2 sqrt 5)/4, sin 144 = sqrt(10 - 2 sqrt 5)/4
    sin72 = Fraction(isqrt_up(10 + 2 * root5_up), 4 * ONE)
    sin144 = Fraction(isqrt_up(10 - 2 * root5_lo), 4 * ONE)
    c72_lo, c72_up = (root5_lo - 1) * Fraction(1, 4), (root5_up - 1) * Fraction(1, 4)
    c144_lo, c144_up = (
        -(root5_up + 1) * Fraction(1, 4),
        -(root5_lo + 1) * Fraction(1, 4),
    )
    # y = (1 + cos theta)/2 for theta within a of 72 or 144 degrees
    ranges = (
        (
            (1 + c72_lo * cos_a - sin72 * sin_a) * Fraction(1, 2),
            (1 + c72_up + sin72 * sin_a) * Fraction(1, 2),
        ),
        (
            (1 + c144_lo - sin144 * sin_a) * Fraction(1, 2),
            (1 + c144_up * cos_a + sin144 * sin_a) * Fraction(1, 2),
        ),
    )
    cells, slices = 32, 16
    marks = []
    for y_low, y_high in ranges:
        need(0 < y_low < y_high < 1, "Lemma 7: a distance reaches the singular point")
        row = [
            Fraction(lo(y_low + (y_high - y_low) * Fraction(i, cells)), ONE)
            for i in range(cells)
        ]
        row.append(Fraction(up(y_high), ONE))
        marks.append([(y, *log_bounds(y)) for y in row])
    for piece in range(slices):
        u1 = t1 + (t2 - t1) * Fraction(piece, slices)
        u2 = t1 + (t2 - t1) * Fraction(piece + 1, slices)
        near, far = (
            min(
                curvature_low(p[0], q[0], u1, u2, p[2], q[1])
                for p, q in itertools.pairwise(row)
            )
            for row in marks
        )
        need(near > 0, "Lemma 7: negative curvature near 72 degrees")
        # the sum of (delta_{i+2} - delta_i)^2 is at most (3 + sqrt 5)/2 times the sum of (delta_{i+1} - delta_i)^2
        need(
            near + min(far, Fraction(0)) * (3 + root5_up) * Fraction(1, 2) > 0,
            "Lemma 7: the quadratic form is not positive",
        )


def root_lo(x: int) -> int:
    """floor(sqrt(x) ONE)."""
    return isqrt(x * ONE * ONE)


def isqrt_up(x: Fraction) -> int:
    """An integer at least sqrt(x) ONE."""
    return isqrt(up(x) * ONE) + 1


def check_ratio(
    t1: Fraction, t2: Fraction, rho: Fraction, direct: int, last: int, directions: int
) -> None:
    """Lemma 8: the same region for t in [t1, t2], from the power sums alone."""
    need(
        0 < t1 < t2 <= 1 and 0 < rho <= Fraction(1, 5) and 5 < direct <= last,
        "Lemma 8: parameters out of range",
    )
    s = 1 + t1
    d = [0] * (last + 1)
    value = ONE
    for k in range(2, last + 1):
        d[k] = value
        ratio = Fraction(k - s, k + s + 1)
        value = -((-value * ratio.numerator) // ratio.denominator)
    for i in range(directions):
        x0, x1 = Fraction(i, directions), Fraction(i + 1, directions)
        a, b = up(x1 * rho), up((1 - x0) * rho)
        e = [ONE, a, b, b, a]
        first, second = a, mul_up(a, a) + 2 * b
        big = 5 * ONE
        power = [big, first, second, 3 * b + 3 * mul_up(a, b) + mul_up(a, mul_up(a, a))]
        eta = [0]  # |S_{5n} - 5| <= eta[n]
        total = 0
        for k in range(4, direct):
            if k == 4:
                power.append(
                    4 * a - ((-sum(e[j] * power[k - j] for j in range(1, k))) // ONE)
                )
            elif k % 5:
                power.append(
                    power[k - 5]
                    - ((-sum(e[j] * power[k - j] for j in range(1, 5))) // ONE)
                )
            else:
                eta.append(
                    eta[-1] - ((-sum(e[j] * power[k - j] for j in range(1, 5))) // ONE)
                )
                power.append(big)
        for k in range(3, direct):
            if k % 2 and k % 5:
                total += mul_up(d[k], mul_up(power[k], power[k]))
            elif k % 10 == 0:
                total += mul_up(d[k], 10 * eta[k // 5])
        sigma = 2 * (a + b)
        for k in range(direct, last):
            turns = (k + 2) // 5
            r = abs(k - 5 * turns)
            if (k % 2 and k % 5) or k % 10 == 0:
                bound = [0, first, second][r] + 5 * turns * sigma
                total += mul_up(d[k], mul_up(bound, bound))
        # k >= last: |S_k| <= second + first + (k + 2) sigma, and the sum of |d_k| (k^2 - s^2) is known in closed form
        bound = first + second + (last + 2) * sigma
        closed = mul_up(d[last], up(Fraction(last + s - 1, 2 * (s - 1))))
        total += mul_up(closed, mul_up(bound, bound))
        left = (Fraction(3 + t2, t2) - 4 * rho) * (x0 * rho) ** 2 + 4 * (
            (1 - x1) * rho
        ) ** 2
        need(total <= lo(left), f"Lemma 8: direction {i} fails for t from {t1} to {t2}")


def tail_loss(k0: int, t1: Fraction, t2: Fraction) -> int:
    """Upper bound for what the terms k >= k0 can lose (PROOF.md, Lemma 9), for all t in [t1, t2]."""
    last, steps, reach = 8 * k0, 40 * k0, 6
    # r_k = |d_k|/|d_k0| at t1; r[i] is an upper bound for r_{k0 + i}, rounded up in each step
    r = [Fraction(1)]
    for k in range(k0, last):
        step = Fraction(k - 1 - t1, k + 2 + t1)
        r.append(Fraction(up(r[-1] * step), ONE))
    whole1 = Fraction(k0 + 1 + t1, 2 * (1 + t1))  # sum of r_k over k >= k0
    whole2 = Fraction(k0 + 1 + t2, 2 * (1 + t2))
    rest = r[-1] * Fraction(last + 1 + t1, 2 * (1 + t1))
    slope = sum((k0 + i) * x for i, x in enumerate(r[:-1]))
    # the recurrence for cos(k phi) multiplies a rounding error by less than 4 in each step
    bits = 2 * last + 100
    shift = 1 << bits
    weights = [up(x) for x in r[:-1]]
    lowest = 0
    points = 0
    while Fraction(points, steps) <= Fraction(reach, k0):
        # phi = 2 arctan(points/steps)
        c = (
            (steps * steps - points * points)
            * shift
            // (steps * steps + points * points)
        )
        before, now = shift, c
        total = 0
        for k in range(1, last):
            if k >= k0:
                total += weights[k - k0] * (now >> (bits - 100))
            before, now = now, (2 * c * now) // shift - before
        lowest = min(lowest, total // (1 << 100))
        points += 1
    # between two grid points the first part changes by at most slope/steps (half a step of at most 2/steps on either side);
    # the last 1/1000 is far above all rounding: at most about last^2 units of 1/ONE from the weights, and less from the cosines
    grid = (
        -Fraction(lowest, ONE) + slope * Fraction(1, steps) + rest + Fraction(1, 1000)
    )
    # beyond the grid: 1/sin(phi/2)
    far = Fraction(isqrt_up(Fraction(steps * steps, (points - 1) ** 2) + 1), ONE)
    lowest_up = max(grid, far)
    average = Fraction(9, 4)  # at least sqrt 5 = (1/sin 54 + 1/sin 18)/2
    return up(coefficient(k0, t1) * 20 * (average + lowest_up + 2 * (whole1 - whole2)))


def check_boxes(t1: Fraction, t2: Fraction, rho: Fraction, k0: int) -> int:
    """Lemma 9: no configuration with |e_1| + |e_2| > rho has an energy at most that of the N-gon, for t in [t1, t2]."""
    need(
        0 <= t1 < t2 <= 1 and rho > 0 and 10 <= k0 <= 80,
        "Lemma 9: parameters out of range",
    )
    loss = tail_loss(k0, t1, t2)
    unit = 1 << 48
    down = ONE // unit
    loss = loss // down + 1
    high = [0, 0, 0] + [up(coefficient(k, t1)) // down + 1 for k in range(3, k0)]
    low = [0, 0, 0] + [lo(coefficient(k, t2)) // down for k in range(3, k0)]
    first = (Fraction(3 + t2, t2) * unit).__floor__()
    rho_units = (rho * unit).__floor__()
    five, unit2 = 5 * unit, unit * unit
    kinds = [0] * k0  # 1: odd, 2: even, 3: odd multiple of 5, 4: multiple of 10
    for k in range(3, k0):
        kinds[k] = (3 if k % 2 else 4) if k % 5 == 0 else (1 if k % 2 else 2)

    def settled(a0: int, a1: int, x: int, y: int, rad: int) -> bool:
        """|e_1| in [a0, a1], |e_2 - (x + iy)| <= rad; S_k = centre + an error of at most err."""
        size = isqrt(x * x + y * y) + 1 + rad
        cx, cy = [five, 0, -2 * x], [0, 0, -2 * y]
        err = [0, a1, a1 * a1 // unit + 1 + 2 * rad]
        length = [five, 0, isqrt(4 * (x * x + y * y)) + 1]  # of the centre, rounded up
        top = [five, a1, min(five, length[2] + err[2])]
        value = first * (a0 * a0 // unit) // unit - loss
        base = max(0, length[2] - 1 - err[2])
        value += base * base // unit
        for k in range(3, k0):
            # S_k = e1 S_{k-1} - e2 S_{k-2} + conj(e2) S_{k-3} - conj(e1) S_{k-4} + S_{k-5}, with k e_k in place of S_0 for k < 5
            px, py, qx, qy = cx[k - 2], cy[k - 2], cx[k - 3], cy[k - 3]
            if k == 3:
                qx, qy = 3 * unit, 0
            zx = -(x * px - y * py) + (x * qx + y * qy)
            zy = -(x * py + y * px) + (x * qy - y * qx)
            e = a1 * top[k - 1]
            if k == 3:
                e += size * err[1] + rad * 3 * unit
            elif k == 4:
                e += size * (err[2] + err[1]) + rad * length[2] + 4 * a1 * unit
            else:
                e += (
                    a1 * top[k - 4]
                    + size * (err[k - 2] + err[k - 3])
                    + rad * (length[k - 2] + length[k - 3])
                )
            nx, ny, ne = zx // unit, zy // unit, e // unit + 3
            if k >= 5:
                nx, ny, ne = nx + cx[k - 5], ny + cy[k - 5], ne + err[k - 5]
            size_k = isqrt(nx * nx + ny * ny) + 1
            t = min(five, size_k + ne)
            cx.append(nx)
            cy.append(ny)
            err.append(ne)
            length.append(size_k)
            top.append(t)
            kind = kinds[k]
            if kind == 1:
                value -= high[k] * (t * t) // unit2 + 1
            else:
                b = max(0, size_k - 1 - ne)
                if kind == 2:
                    value += low[k] * (b * b) // unit2
                elif kind == 3:
                    value += low[k] * (25 * unit2 - t * t) // unit2
                else:
                    value -= high[k] * (25 * unit2 - b * b) // unit2 + 1
        return value > 0

    # Q < 7.4 gives |e_1| <= 1.4 and |e_2| <= 2.4; by symmetry the argument of e_2 is in [0, 36] degrees, and tan 36 < 0.727
    h = unit // 10
    stack = [
        (0, 14 * h, (2 * i + 1) * h, (2 * j + 1) * h, h, 0)
        for i in range(12)
        for j in range(8)
    ]
    count = 0
    while stack:
        a0, a1, x, y, h, depth = stack.pop()
        if 1000 * (y - h) > 727 * (x + h):
            continue
        rad = isqrt(2 * h * h) + 1
        if a1 + isqrt(x * x + y * y) + 1 + rad <= rho_units:
            continue
        count += 1
        if settled(a0, a1, x, y, rad):
            continue
        need(depth < 40, f"Lemma 9: a box could not be settled for t from {t1} to {t2}")
        if a1 - a0 > h:
            mid = (a0 + a1) // 2
            stack += [(a0, mid, x, y, h, depth + 1), (mid, a1, x, y, h, depth + 1)]
        else:
            half = (h + 1) // 2
            stack += [
                (a0, a1, x + i * half, y + j * half, half, depth + 2)
                for i in (-1, 1)
                for j in (-1, 1)
            ]
    return count


def check_five(slices: list[dict[str, object]]) -> int:
    """N = 5: the slices cover 0 < t < 1, and each satisfies Lemma 7 or 8 and Lemma 9."""
    # Q* for N = 5: 25 times the sum of D_k = 6/((k+1) k (k-1)) over odd k not divisible by 5 and over multiples of 10
    last = 1000
    q_star = 25 * sum(
        (
            Fraction(1, comb(k + 1, 3))
            for k in range(3, last)
            if (k % 2 and k % 5) or k % 10 == 0
        ),
        Fraction(0),
    ) + 25 * Fraction(3, 2 * comb(last, 2))
    need(q_star < Fraction(37, 5), "N = 5: Q* is not below 7.4")
    at = Fraction(0)
    boxes = 0
    for part in slices:
        t1, t2, rho = frac(part["from"]), frac(part["to"]), frac(part["rho"])
        k0 = part["terms"]
        need(type(k0) is int, "terms is not an integer")
        need(t1 == at, f"N = 5: the slices leave a gap at t = {at}")
        if part["near"] == "curvature":
            check_near(t1, t2, rho)
        else:
            need(part["near"] == "power sums", "unknown method")
            check_ratio(t1, t2, rho, 40, 4000, 40)
        boxes += check_boxes(t1, t2, rho, k0)  # type: ignore[arg-type]
        at = t2
    need(at == 1, "N = 5: the slices stop before t = 1")
    return boxes


def run(data: dict[str, object]) -> str:
    n_max = data["n_max"]
    need(type(n_max) is int and n_max >= 6, "n_max is not an integer from 6 on")
    cuts = data["cuts"]
    need(isinstance(cuts, dict), "cuts is not a table")
    for n in range(6, n_max + 1):  # type: ignore[operator]
        row = cuts.get(str(n))  # type: ignore[union-attr]
        need(isinstance(row, list), f"N = {n}: no cut points")
        check_n(n, [frac(c) for c in row])
    boxes = check_five(data["five"])  # type: ignore[arg-type]
    print(f"N = 5: {boxes} boxes; N = 6 to {n_max}: checked")
    return (
        "CLAIM: for 5 <= N <= n and every real p with 2 floor(N/2) - 2 < p < 2 floor(N/2), the N equally spaced lines are, "
        f"up to rotation, the only minimum of the p-frame energy of N points on the circle, for n = {n_max}"
    )


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        print(run(json.loads(path.read_text(encoding="utf-8"))))
    except (Failed, KeyError, TypeError, ValueError, AttributeError) as error:
        print(f"rejected: {error!r}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
