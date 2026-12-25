"""Independently re-check the recorded classes of critical points of the (1+N)-vortex potential.

Run from the repo root:
    uv run python problems/one_plus_n_vortex_equilibria/verify.py            # result.json
    uv run python problems/one_plus_n_vortex_equilibria/verify.py PATH       # another record, e.g. a control

What is checked, for every N in the recorded range (which has to start at 3 and miss no N):
  1. The matrix of the operator R_a(P) - a N z P, R_a(P) = z^2 P'' + (a z^2 - (N-1) z - a) P', on
     polynomials of degree at most N is built from its action on z^k, and folded to the sectors
     P(z) = s z^N P(1/z), s = +1, -1. F_s(a) = det(a^2 - folded matrix) is an integer polynomial in a.
  2. All positive zeros of F_s are isolated (Descartes' rule of signs on subintervals): the list is
     complete, each zero simple.
  3. At each of them the one eigenpolynomial of its sector either has N distinct zeros on the unit
     circle (sign changes of a real polynomial of degree r in cos t at r disjoint recorded places), or
     has a real zero off the circle (a sign at -1 or 1 against the sign at infinity).
  4. For the first kind: a^2 is the largest eigenvalue of its sector at this a, the original
     equations sum_j [cot(t_ij/2)/2 - sin t_ij] = 0 hold within the error bounds, |sum z_j| = a within the
     error bounds, and the Hessian of V has kernel (1, .., 1) and the recorded number of negative eigenvalues.
  5. The identity that links the potential to R_a (PROOF.md, Lemma 1) is expanded for N = 3, 4, 5.
  6. The numbers printed by Barry, Hall and Wayne (arXiv:1012.1002, sections 4.2, 4.3) for N = 3, 4.
With sections 2 and 3 of PROOF.md (Lemma 1, Lemma 2, the case a = 0, simple spectrum, equation (3.3);
algebra, valid for every N), 1 to 3 give the exact count.

All arithmetic is on Python integers. Real numbers are intervals [lo, hi] of integers in units of
2^-WORK, rounded outward. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import product
from math import isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
WORK = 340
ONE = 1 << WORK


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


# ---- integer polynomials in one variable, lowest coefficient first -------------------------------

def poly_mul(p: list[int], q: list[int]) -> list[int]:
    out = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        if x:
            for j, y in enumerate(q):
                out[i + j] += x * y
    return out


def poly_sub(p: list[int], q: list[int]) -> list[int]:
    out = [0] * max(len(p), len(q))
    for i, x in enumerate(p):
        out[i] += x
    for i, x in enumerate(q):
        out[i] -= x
    while out and out[-1] == 0:
        out.pop()
    return out


def sign_at(p: list[int], num: int, bits: int) -> int:
    """Sign of p(num / 2^bits)."""
    total = 0
    for i, c in enumerate(reversed(p)):
        total = total * num + (c << (bits * i))
    return (total > 0) - (total < 0)


def sign_changes(p: list[int]) -> int:
    signs = [c > 0 for c in p if c]
    return sum(x != y for x, y in zip(signs, signs[1:]))


def shift_by_one(p: list[int]) -> list[int]:
    """p(x + 1)."""
    out = p[:]
    for i in range(len(out) - 1):
        for j in range(len(out) - 2, i - 1, -1):
            out[j] += out[j + 1]
    return out


def isolate_positive(p: list[int]) -> list[tuple[int, int, int]]:
    """All zeros of p in (0, infinity), as cells (m, w, k): one simple zero in (m / 2^k, (m + w) / 2^k).

    Descartes: (1 + x)^deg p(h / (1 + x)) with v sign changes means v - 2i zeros in (0, h), counted with
    multiplicity. 0 changes: none. 1 change: exactly one, simple. Otherwise the interval is halved.
    A zero at a dyadic midpoint gives the cell (m, 0, k).
    """
    need(bool(p) and p[0] != 0, "a polynomial with a zero at 0 was not reduced")
    top = 1
    while min(_tail(p, top)) < 0 or _tail(p, top)[0] == 0:  # otherwise p has no zero in [2^top, infinity)
        top += 1
        need(top < 64, "no bound for the zeros")
    cells: list[tuple[int, int, int]] = []
    # q(x) = p(2^top x), zeros sought in (0, 1); then in (m, m + 1) / 2^k
    stack = [([c << (top * i) for i, c in enumerate(p)], 0, 0)]
    while stack:
        q, m, k = stack.pop()
        need(k < 200, "zeros too close to separate")
        v = sign_changes(shift_by_one(q[::-1]))
        if v == 0:
            continue
        if v == 1:
            cells.append((m << top, 1 << top, k))
            continue
        d = len(q) - 1
        left = [c << (d - i) for i, c in enumerate(q)]  # 2^d q(x / 2)
        right = shift_by_one(left)  # 2^d q((x + 1) / 2)
        if right[0] == 0:
            need(right[1] != 0, "a double zero")
            cells.append(((2 * m + 1) << top, 0, k + 1))
            right = right[1:]
        stack.append((left, 2 * m, k + 1))
        stack.append((right, 2 * m + 1, k + 1))
    return cells


def _tail(p: list[int], top: int) -> list[int]:
    """Coefficients of p(2^top (x + 1)) times the sign of the leading coefficient."""
    s = 1 if p[-1] > 0 else -1
    return shift_by_one([s * c << (top * i) for i, c in enumerate(p)])


# ---- intervals of integers in units of 2^-WORK -----------------------------------------------------

Interval = tuple[int, int]


def whole(n: int) -> Interval:
    return n << WORK, n << WORK


def add(x: Interval, y: Interval) -> Interval:
    return x[0] + y[0], x[1] + y[1]


def sub(x: Interval, y: Interval) -> Interval:
    return x[0] - y[1], x[1] - y[0]


def neg(x: Interval) -> Interval:
    return -x[1], -x[0]


def scale(n: int, x: Interval) -> Interval:
    return (n * x[0], n * x[1]) if n >= 0 else (n * x[1], n * x[0])


def mul(x: Interval, y: Interval) -> Interval:
    a, b = x
    c, d = y
    if a >= 0 and c >= 0:
        return a * c >> WORK, -(-b * d >> WORK)
    e = (a * c, a * d, b * c, b * d)
    return min(e) >> WORK, -(-max(e) >> WORK)


def div(x: Interval, y: Interval) -> Interval:
    if y[0] <= 0 <= y[1]:
        raise Refused("division by an interval that holds 0")
    a, b = (ONE * ONE) // y[1], -((-ONE * ONE) // y[0])
    return mul(x, (a, b))


def root(x: Interval) -> Interval:
    need(x[0] >= 0, "root of an interval that is not positive")
    return isqrt(x[0] << WORK), isqrt(x[1] << WORK) + 1


def sign(x: Interval) -> int:
    """1, -1, or 0 when the interval does not decide."""
    return 1 if x[0] > 0 else (-1 if x[1] < 0 else 0)


# ---- the eigenvalue problem ---------------------------------------------------------------------------

def operator_rows(n: int) -> list[dict[int, tuple[int, int]]]:
    """rows[k][j] = (u, v): the coefficient of z^k in R_a(z^j) - a n z^(j+1) is u + v a."""
    rows: list[dict[int, tuple[int, int]]] = [{} for _ in range(n + 2)]

    def put(k: int, j: int, u: int, v: int) -> None:
        if (u, v) != (0, 0):
            old = rows[k].get(j, (0, 0))
            rows[k][j] = (old[0] + u, old[1] + v)

    for j in range(n + 1):
        put(j, j, j * (j - 1) - (n - 1) * j, 0)  # z^2 P'' and -(n - 1) z P'
        put(j + 1, j, 0, j - n)  # a z^2 P' and -a n z P
        if j:
            put(j - 1, j, 0, -j)  # -a P'
    need(all(v == (0, 0) for v in rows[n + 1].values()), "the operator leaves degree n")
    return rows[: n + 1]


def folded_matrix(n: int, s: int) -> list[dict[int, tuple[int, int]]]:
    """The operator on coefficient vectors with p_(n-k) = s p_k, in the coordinates p_0, p_1, ..."""
    rows = operator_rows(n)
    size = n // 2 + 1 if n % 2 or s == 1 else n // 2  # for even n and s = -1 the middle one is 0
    out: list[dict[int, tuple[int, int]]] = []
    for k in range(n + 1):
        folded: dict[int, tuple[int, int]] = {}
        for j, (u, v) in rows[k].items():
            image, factor = (j, 1) if j <= n - j else (n - j, s)
            if 2 * j == n and s == -1:
                continue
            old = folded.get(image, (0, 0))
            folded[image] = (old[0] + factor * u, old[1] + factor * v)
        if k < size:
            out.append(folded)
        elif 2 * k == n:
            need(all(e == (0, 0) for e in folded.values()), "the middle row does not vanish")
        else:  # row k has to be s times row n - k, so the sector is invariant
            need({j: (s * u, s * v) for j, (u, v) in out[n - k].items()} == folded, "the operator breaks the symmetry")
    for k, row in enumerate(out):
        need(all(abs(j - k) <= 1 and 0 <= j < size for j in row), "the folded matrix is not tridiagonal")
        need(k == 0 or row.get(k - 1, (0, 0))[1] < 0 == row[k - 1][0], "lower entry")
        need(k == size - 1 or row.get(k + 1, (0, 0))[1] < 0 == row[k + 1][0], "upper entry")
    return out


def level_polynomial(matrix: list[dict[int, tuple[int, int]]]) -> list[int]:
    """det(a^2 - matrix), divided by the power of a that it holds."""
    before, now = [], [1]
    for k, row in enumerate(matrix):
        u, v = row.get(k, (0, 0))
        after = poly_mul([-u, -v, 1], now)
        if k:
            after = poly_sub(after, [0, 0] + [row[k - 1][1] * matrix[k - 1][k][1] * c for c in before])
        before, now = now, after
    while now[0] == 0:
        now = now[1:]
    return now


def refine(p: list[int], lo: int, hi: int, bits: int) -> Interval:
    """The zero of p in (lo, hi) / 2^bits, one sign change there, as a narrow interval."""
    if lo == hi:
        return lo << (WORK - bits), hi << (WORK - bits)
    s_lo, s_hi = sign_at(p, lo, bits), sign_at(p, hi, bits)
    need(s_lo * s_hi == -1, "no sign change on a cell")
    low, high = lo << (WORK - bits), hi << (WORK - bits)
    for _ in range(40):  # halve
        mid = (low + high) >> 1
        t = sign_at(p, mid, WORK)
        if t == 0:
            return mid, mid
        low, high = (mid, high) if t == s_lo else (low, mid)
    slope = [i * c for i, c in enumerate(p)][1:]

    def value(q: list[int], x: int) -> int:  # rounded; only used to guess
        total = 0
        for c in reversed(q):
            total = (total * x >> WORK) + (c << WORK)
        return total

    guess = (low + high) >> 1
    for _ in range(12):  # Newton steps for a guess; the exact sign test below decides
        d = value(slope, guess)
        guess = min(max(guess - ((value(p, guess) << WORK) // d if d else 0), low), high)
    for width in (6, 40, 120, 240):
        x, y = max(low, guess - (1 << width)), min(high, guess + (1 << width))
        if sign_at(p, x, WORK) * sign_at(p, y, WORK) == -1:
            return x, y
    raise Refused("a zero was not refined")


def eigenvector(matrix: list[dict[int, tuple[int, int]]], a: Interval) -> list[Interval]:
    """p_0 = 1, p_1, ... from all rows but the last, at eigenvalue a^2; the last row has to hold 0."""
    p = [whole(1)]
    square = mul(a, a)

    def entry(e: tuple[int, int]) -> Interval:
        return add(whole(e[0]), scale(e[1], a))

    for k, row in enumerate(matrix):
        rest = mul(sub(square, entry(row.get(k, (0, 0)))), p[k])
        if k:
            rest = sub(rest, mul(entry(row[k - 1]), p[k - 1]))
        if k + 1 < len(matrix):
            p.append(div(rest, entry(row[k + 1])))
        else:
            need(sign(rest) == 0, "not an eigenvector")
    return p


class CircleProfile:
    """z^(-n/2) P(z) at z = e^(it), divided by 1, sin t, cos(t/2) or sin(t/2): a polynomial in x = cos t.

    P has coefficients p_0..p_r and p_(n-k) = s p_k. The degree is r and the leading coefficient a
    positive multiple of p_0 = 1. f_j below is cos jt, sin (j+1)t / sin t, cos (j+1/2)t / cos(t/2),
    sin (j+1/2)t / sin(t/2); each satisfies f_(j+1) = 2x f_j - f_(j-1).
    """

    def __init__(self, n: int, s: int, p: list[Interval]) -> None:
        self.r = len(p) - 1
        if n % 2 == 0 and s == 1:  # sum 2 p_k cos((r-k)t) + p_r
            self.weights = [scale(2, e) for e in p[:-1]] + [p[-1]]
            self.start = (1, 0)  # f_1 = 1 x + 0
        else:
            self.weights = p
            self.start = (2, 0) if n % 2 == 0 else ((2, -1) if s == 1 else (2, 1))
        self.at_zero = s == -1  # P(1) = 0
        self.at_pi = s * (-1) ** n == -1  # P(-1) = 0

    def value(self, x: Interval) -> Interval:
        f0, f1 = whole(1), add(scale(self.start[0], x), whole(self.start[1]))
        total = self.weights[-1]
        for k in range(self.r - 1, -1, -1):
            total = add(total, mul(self.weights[k], f1))
            f0, f1 = f1, sub(scale(2, mul(x, f1)), f0)
        return total

    def refine(self, lo: int, hi: int) -> Interval:
        y_lo, y_hi = self.value((lo, lo)), self.value((hi, hi))
        need(sign(y_lo) * sign(y_hi) == -1, "no sign change at a recorded cosine")
        x0, y0, x1, y1 = lo, y_lo[0], hi, y_hi[0]
        for _ in range(12):  # secant steps for a guess; the sign test below decides
            if y1 == y0 or abs(x1 - x0) >> (WORK - 160) == 0:
                break
            x2 = min(max(x1 - y1 * (x1 - x0) // (y1 - y0), lo), hi)
            x0, y0, x1, y1 = x1, y1, x2, self.value((x2, x2))[0]
        for fraction in (180, 140, 100, 60):
            a, b = max(lo, x1 - (ONE >> fraction)), min(hi, x1 + (ONE >> fraction))
            if sign(self.value((a, a))) * sign(self.value((b, b))) == -1:
                return a, b
        return lo, hi


# ---- the configuration ------------------------------------------------------------------------------------

def check_configuration(n: int, cosines: list[Interval], at_zero: bool, at_pi: bool, a: Interval) -> list[list[Interval]]:
    """The original equations and |sum z_j| = a; returns the Hessian of V.

    Points: 1 if at_zero, -1 if at_pi, and e^(it), e^(-it) for each cosine.
    """
    points = [(whole(1), whole(0))] * at_zero + [(whole(-1), whole(0))] * at_pi
    for c in cosines:
        s = root(sub(whole(1), mul(c, c)))
        need(sign(s) == 1, "a sine is not positive")
        points += [(c, s), (c, neg(s))]
    need(len(points) == n, "not n points")
    limit = ONE >> 60
    total = whole(0)
    for c, _ in points:
        total = add(total, c)
    gap = sub(total, a)
    need(gap[0] <= 0 <= gap[1] and gap[1] - gap[0] < limit, "sum z_j is not a")
    hessian = [[whole(0)] * n for _ in range(n)]
    for i, (ci, si) in enumerate(points):
        force = whole(0)
        for j, (cj, sj) in enumerate(points):
            if i == j:
                continue
            cos_ij = add(mul(ci, cj), mul(si, sj))
            sin_ij = sub(mul(si, cj), mul(ci, sj))
            inverse = div(whole(1), scale(2, sub(whole(1), cos_ij)))  # 1 / |z_i - z_j|^2; refuses equal points
            # cot(t/2) / 2 = sin t / (2 - 2 cos t)
            force = add(force, sub(mul(sin_ij, inverse), sin_ij))
            weight = add(cos_ij, inverse)
            hessian[i][j] = neg(weight)
            hessian[i][i] = add(hessian[i][i], weight)
        need(force[0] <= 0 <= force[1] and force[1] - force[0] < limit, "the equilibrium equations fail")
    return hessian


def negative_pivots(matrix: list[list[Interval]]) -> int:
    """Number of negative eigenvalues of a symmetric interval matrix (Sylvester); refuses if a pivot may be 0."""
    m = [row[:] for row in matrix]
    count = 0
    for k in range(len(m)):
        pivot = m[k][k]
        need(sign(pivot) != 0, "a pivot is not decided")
        count += sign(pivot) == -1
        inverse = div(whole(1), pivot)
        for i in range(k + 1, len(m)):
            factor = mul(m[i][k], inverse)
            for j in range(k + 1, i + 1):
                m[i][j] = sub(m[i][j], mul(factor, m[j][k]))
    return count


def index_of_v(hessian: list[list[Interval]]) -> int:
    """Negative eigenvalues of Hess V, which kills (1, .., 1).

    The form does not change when a multiple of (1, .., 1) is added, so it is the form of the matrix
    without its last row and column on vectors with last entry 0. That matrix is invertible (no pivot is
    0) iff the kernel is spanned by (1, .., 1), and it has the same number of negative eigenvalues.
    """
    return negative_pivots([row[:-1] for row in hessian[:-1]])


def eigenvalues_below(hessian: list[list[Interval]], num: int, den: int) -> int:
    mu = div(whole(num), whole(den))
    return negative_pivots([[sub(e, mu) if i == j else e for j, e in enumerate(row)] for i, row in enumerate(hessian)])


# ---- the record -------------------------------------------------------------------------------------------------

def integer(x: object, message: str) -> int:
    need(type(x) is int, message)
    return x  # type: ignore[return-value]


def check_class(n: int, entry: dict, cells: dict, matrices: dict, levels: dict, bits: int) -> list[list[Interval]] | None:
    name, s = entry["class"], integer(entry["sector"], "sector")
    index = integer(entry["index"], "index")
    a_rec = integer(entry["a"], "a")
    cosines = entry["cos"]
    need(isinstance(cosines, list) and all(type(c) is int for c in cosines), "cosines have to be integers")
    if name == "polygon":
        need((s, a_rec) == (1, 0), "the polygon has a = 0 and is recorded in sector +1")
        a, p = whole(0), [whole(1)] + [whole(0)] * (n // 2)  # z^n + 1
    else:
        need(s == ((-1) ** n if name == "A" else -((-1) ** n)), "class in the wrong sector")
        found = [c for c in cells[s] if c[0] >> (WORK - bits) in (a_rec - 1, a_rec, a_rec + 1)]
        need(len(found) == 1, f"N = {n}: recorded a of class {name} is not a zero of the level polynomial")
        cells[s].remove(found[0])
        a = found[0]
        # a^2 is the largest eigenvalue: q_k = (-1)^k p_k > 0 for all k (Perron, PROOF.md Lemmas 4, 5)
        p = eigenvector(matrices[s], a)
        need(all(sign(e) == (-1) ** k for k, e in enumerate(p)), "not the largest eigenvalue of the sector")
    profile = CircleProfile(n, s, p)
    need(len(cosines) == profile.r, f"N = {n}: {len(cosines)} cosines recorded, {profile.r} needed")
    unit = 1 << (WORK - bits)
    edge = ONE
    refined = []
    for c in cosines:  # decreasing, cells of half-width 2^-bits disjoint and inside (-1, 1)
        lo, hi = (c - 1) * unit, (c + 1) * unit
        need(-ONE < lo and hi < edge, f"N = {n}: recorded cosines are not decreasing in (-1, 1)")
        edge = lo
        refined.append(profile.refine(lo, hi))
    # r different zeros of a polynomial of degree r in x = cos t, |x| < 1: all of them; so P has n distinct
    # zeros, all on the circle
    need(2 * len(refined) + profile.at_zero + profile.at_pi == n, "the count of points is not n")
    hessian = check_configuration(n, refined, profile.at_zero, profile.at_pi, a)
    got = index_of_v(hessian)
    need(got == index == {"A": 0, "B": 1, "polygon": 2}[name], f"N = {n}, class {name}: index {got}, recorded {index}")
    return hessian


def off_circle(n: int, s: int, matrix: list[dict[int, tuple[int, int]]], a: Interval) -> bool:
    """True if the eigenpolynomial at a provably has a real zero z with |z| != 1."""
    p = eigenvector(matrix, a)
    profile = CircleProfile(n, s, p)
    # Leading coefficient positive. A sign at x = 1 or -1 opposite to the one at infinity gives a zero
    # x with |x| > 1, x = (z + 1/z)/2 with z real, |z| != 1.
    return sign(profile.value(whole(1))) == -1 or sign(profile.value(whole(-1))) == -((-1) ** profile.r)


def check_case(n: int, case: dict, bits: int) -> dict[str, list[list[Interval]]]:
    need(set(case) == {"n", "classes", "not_on_circle"} and case["n"] == n, f"case {n} missing or out of order")
    matrices = {s: folded_matrix(n, s) for s in (1, -1)}
    levels = {s: level_polynomial(matrices[s]) for s in (1, -1)}
    cells: dict[int, list[Interval]] = {}
    for s in (1, -1):
        cells[s] = [refine(levels[s], m, m + w, k) for m, w, k in isolate_positive(levels[s])]
    need([c["class"] for c in case["classes"]] == ["A", "B", "polygon"], f"N = {n}: classes A, B, polygon expected")
    hessians = {}
    for entry in case["classes"]:
        need(set(entry) == {"class", "sector", "a", "cos", "index"}, "unexpected fields")
        hessians[entry["class"]] = check_class(n, entry, cells, matrices, levels, bits)
    need(case["classes"][0]["a"] > case["classes"][1]["a"] > 0, f"N = {n}: a_A > a_B > 0 fails")
    for entry in case["not_on_circle"]:
        need(set(entry) == {"sector", "a"}, "unexpected fields")
        s, a_rec = integer(entry["sector"], "sector"), integer(entry["a"], "a")
        found = [c for c in cells.get(s, []) if c[0] >> (WORK - bits) in (a_rec - 1, a_rec, a_rec + 1)]
        need(len(found) == 1, f"N = {n}: a recorded level is not a zero of the level polynomial")
        cells[s].remove(found[0])
        need(off_circle(n, s, matrices[s], found[0]), f"N = {n}: a further level is not shown to be off the circle")
    need(cells == {1: [], -1: []}, f"N = {n}: a positive zero of the level polynomial is not in the record")
    return hessians


# ---- the identity behind the operator, and the printed values -----------------------------------------------------

def check_identity(n: int) -> None:
    """Lemma 1 of PROOF.md at i = 1, expanded over the integers in z_1, .., z_n and a.

    z^2 P'' + (a z^2 - (n-1) z - a) P' at z = z_1 equals z_1 P'(z_1) (sum_j (z_1 + z_j)/(z_1 - z_j) + a (z_1 - 1/z_1)),
    where P = prod (z - z_j). Here (z_1 + z_j)/(z_1 - z_j) = -i cot(t_1j/2) and z_1 - 1/z_1 = 2i sin t_1, so the
    bracket is -2i (sum_j cot(t_1j/2)/2 - a sin t_1). By symmetry the same holds at every z_i.
    """
    Poly = dict[tuple[int, ...], int]

    def times(p: Poly, q: Poly) -> Poly:
        out: Poly = {}
        for (e, x), (f, y) in product(p.items(), q.items()):
            g = tuple(u + v for u, v in zip(e, f))
            out[g] = out.get(g, 0) + x * y
        return out

    def plus(*terms: Poly) -> Poly:
        out: Poly = {}
        for p in terms:
            for e, x in p.items():
                out[e] = out.get(e, 0) + x
        return {e: x for e, x in out.items() if x}

    def var(i: int, c: int = 1) -> Poly:  # variables: 0..n-1 are z_1..z_n, n is a, n + 1 is z
        return {tuple(int(k == i) for k in range(n + 2)): c}

    def const(c: int) -> Poly:
        return {(0,) * (n + 2): c}

    def derivative(p: Poly) -> Poly:
        return {e[:-1] + (e[-1] - 1,): x * e[-1] for e, x in p.items() if e[-1]}

    def at_first(p: Poly) -> Poly:  # z := z_1
        return plus(*[{(e[0] + e[-1],) + e[1:-1] + (0,): x} for e, x in p.items()])

    z, a, z1 = var(n + 1), var(n), var(0)
    poly = const(1)
    for j in range(n):
        poly = times(poly, plus(z, var(j, -1)))
    first, second = derivative(poly), derivative(derivative(poly))
    left = plus(times(times(z, z), second),
                times(plus(times(a, times(z, z)), times(const(1 - n), z), times(const(-1), a)), first))
    slope = at_first(first)  # prod_(j > 1) (z_1 - z_j)
    right = times(times(a, plus(times(z1, z1), const(-1))), slope)
    for j in range(1, n):
        term = times(z1, plus(z1, var(j)))
        for m in range(1, n):
            if m != j:
                term = times(term, plus(z1, var(m, -1)))
        right = plus(right, term)
    need(plus(at_first(left), times(const(-1), right)) == {}, f"the identity of Lemma 1 fails for n = {n}")


def check_printed_values(cases: list[dict], hessians: dict[int, dict], bits: int) -> None:
    """Barry, Hall, Wayne, arXiv:1012.1002: section 4.2 (N = 3) and section 4.3 (N = 4)."""
    third, fourth = ({c["class"]: c for c in cases[i]["classes"]} for i in (0, 1))
    # N = 3: a^2 - 2a - 1 = 0 (A) and a^2 + 2a - 1 = 0 (B); in both the pair is at angles +-pi/4 from the
    # direction of S, the third point at 0 (A: gaps pi/4) or pi (B: the pair at 3 pi/4 from the third point)
    need(level_polynomial(folded_matrix(3, -1)) == [-1, -2, 1], "N = 3, A: a is not 1 + sqrt 2")
    need(level_polynomial(folded_matrix(3, 1)) == [-1, 2, 1], "N = 3, B: a is not sqrt 2 - 1")
    for c in (third["A"], third["B"]):
        x = c["cos"][0]
        need(2 * (x - 1) ** 2 < 1 << (2 * bits) < 2 * (x + 1) ** 2, "N = 3: the cosine is not sqrt(1/2)")
    # N = 4, saddle B: a = 1, points 1, -1 and e^(+-i pi/3); Hessian eigenvalues 4, 1, 0, -3/2
    need(level_polynomial(folded_matrix(4, -1)) == [-1, 0, 1], "N = 4, B: a is not 1")
    need(abs(2 * fourth["B"]["cos"][0] - (1 << bits)) <= 2, "N = 4, B: the cosine is not 1/2")
    h = hessians[4]
    for name, values in (("B", (4000, 1000, 0, -1500)), ("polygon", (2000, 0, -500, -500))):
        for v in set(values):  # in units of 1/1000
            got = eigenvalues_below(h[name], v + 1, 1000) - eigenvalues_below(h[name], v - 1, 1000)
            need(got == values.count(v), f"N = 4, {name}: Hessian eigenvalue {v}/1000")
    # N = 4, minimum A: printed 12.4, 8.4, 3.7, "approximately"
    for v in (124, 84, 37):
        got = eigenvalues_below(h["A"], 2 * v + 1, 20) - eigenvalues_below(h["A"], 2 * v - 1, 20)
        need(got == 1, f"N = 4, A: Hessian eigenvalue {v}/10")


def no_reals(token: str) -> int:
    raise Refused(f"non-integer number {token} in record")


def verify(path: Path) -> int:
    data = json.loads(path.read_text(encoding="utf-8"), parse_float=no_reals, parse_constant=no_reals)
    need(isinstance(data, dict) and set(data) == {"problem", "n_min", "n_max", "scale_bits", "cases"}, "unexpected fields")
    need(data["problem"] == "one_plus_n_vortex_equilibria", "another problem's record")
    n_min, n_max = integer(data["n_min"], "n_min"), integer(data["n_max"], "n_max")
    bits, cases = integer(data["scale_bits"], "scale_bits"), data["cases"]
    need(n_min == 3 and n_max >= 4, "the range has to start at 3 and hold 4")
    need(20 <= bits <= 100, "scale_bits out of range")
    need(isinstance(cases, list) and len(cases) == n_max - n_min + 1, "one case for each N expected")
    for n in (3, 4, 5):
        check_identity(n)
    early = {}
    for n, case in zip(range(3, n_max + 1), cases):
        hessians = check_case(n, case, bits)
        if n == 4:
            early[4] = hessians
            check_printed_values(cases, early, bits)
    return n_max


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        n_max = verify(path)
    except (Refused, KeyError, TypeError, ValueError, OSError, IndexError, AttributeError) as error:
        print(f"REJECTED {path}: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    print("CLAIM: the limit potential V of the (1+N)-vortex problem with identical weak vortices has exactly three "
          "critical points up to rotation and relabelling, each nondegenerate, with Hessian indices 2, 0 and 1, "
          f"for every N from 3 to {n_max}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
