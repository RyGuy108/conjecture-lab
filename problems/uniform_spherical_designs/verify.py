"""Spherical t-designs on S^2 with at most (t+1)^2/2 points for every t of a range: check the certificates
(unions of orbits of the rotation groups T, O or I).

Run from the repo root:
    uv run python problems/uniform_spherical_designs/verify.py                  # the recorded result (result.json)
    uv run python problems/uniform_spherical_designs/verify.py PATH             # another record, or one certificate
    uv run python problems/uniform_spherical_designs/verify.py PATH --range A B # only the certificates of degree A..B; proves no range claim

RECORD: {"t_first": 1, "t_last": n, "designs": [{"t": t, "design": name, "N": N}, ...]}, one row for each t from
t_first to t_last, in order. name is a certificate file in certificates/ or one of the exact small designs. The degree of the
design must be at least t (a design of higher degree is also a t-design) and 2 N <= (t+1)^2.
A record is refused before any proof if a row is missing, out of order, has the wrong N or breaks the bound.

Exact integer and rational arithmetic only: no floating point number occurs.

CERTIFICATE. group G in {T, O, I} (chiral tetrahedral, octahedral, icosahedral rotation group,
order 12, 24, 60); t; k >= 1 generic orbits given by dyadic stereographic coordinates
(u_i, v_i) = uv_num / 2^den_log2 of p_i = (2u, 2v, 1 - u^2 - v^2) / (1 + u^2 + v^2);
special = [a, b, c], each 0 or 1: which of the three orbits of points on rotation axes are added
(T: 4, 4, 6 points; O: 6, 8, 12; I: 12, 20, 30); fixed = coordinates held constant; N.

WHAT IS PROVED for an accepted certificate: there are points x_1..x_k on S^2, |x_i - p_i| < 3 * 2^-100,
such that the union of the orbits G x_i and of the named special orbits consists of exactly N distinct
points and is a spherical t-design. Nothing about minimality.

PROOF STEPS (each is a test below).
1. G is a set of |G| exact matrices, closed under products, each with g g^T = 1 and det g = 1.
   So averaging over G keeps the sum over X and the sphere mean, and X (G-invariant) is a t-design
   iff its average agrees with the sphere mean for all G-invariant polynomials of degree <= t.
2. Invariants. r2 = x^2+y^2+z^2, g1, g2, h are G-invariant (exact polynomial identities). A reflection
   or the inversion s fixes g1, g2 and changes the sign of h, and det(grad r2, grad g1, grad g2) != 0 at
   one point. So r2, g1, g2 are algebraically independent, and the products r2^a g1^b g2^c h^e, e in {0, 1},
   are linearly independent (apply s to a relation to split it by e). For each degree d <= t their number
   equals the dimension of the invariants (Molien: (1/|G|) sum_g [s^d] 1/det(1 - s g)), so they are a basis.
   On S^2, r2 = 1; hence the functions q = T_b(g1) T_c(g2) h^e (T_n Chebyshev; triangular change of basis),
   0 < deg <= t, together with 1 span the invariant polynomials of degree <= t on S^2. Let E be their number.
3. Sphere means. h changes sign under s, so the mean is 0 for e = 1. For a homogeneous polynomial p of
   degree d >= 1: mean(p) d (d+1) = mean(Laplacian p) (the spherical Laplacian has mean 0). The Laplacians
   of g1, g2 and the products grad gi . grad gj are written as polynomials in r2, g1, g2 (exact identities),
   which gives the exact means of all g1^b g2^c by recursion.
4. Existence. Chart at p_i with the exact orthonormal frame (p_i, e1, e2):
   x(a, b) = ((1 - s) p + 2 a e1 + 2 b e2) / (1 + s), s = a^2 + b^2, always on S^2. System: E equations
   sum_i q(x_i) = (N mean(q) - sum_{special} q) / |G| in the E coordinates that are not fixed (= 0).
   For |a|, |b| <= rho = 2^-100: |x - p| < 3 rho, |dx/da - 2 e1| <= 5 rho and |dx/db - 2 e2| <= 5 rho in
   every coordinate. With J a ball matrix containing the Jacobian on the box and Y any matrix,
   |Y F(0)|_a + rho sum_b |1 - Y J|_ab < rho for all rows a gives a zero in the box (Krawczyk, Brouwer).
5. N distinct points: |p_i - g p_j|^2 > 64 rho^2 for all i <= j, g in G (g != 1 if i = j), the same against
   the special points. The true points move by less than 3 rho each. G acts by isometries, so this covers
   all pairs. In particular no p_i is on a rotation axis and no orbit is repeated.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import isqrt, prod
from pathlib import Path

HERE = Path(__file__).parent
RHO_LOG2 = 100
P = 256  # fixed-point bits: a ball (m, r) is [m - r, m + r] / 2^P
ONE = 1 << P


# ---------- exact numbers p + q sqrt(5) ----------
class R5:
    __slots__ = ("p", "q")

    def __init__(self, p, q=0) -> None:
        self.p, self.q = Fraction(p), Fraction(q)

    def __add__(self, o) -> R5:
        o = r5(o)
        return R5(self.p + o.p, self.q + o.q)

    __radd__ = __add__

    def __sub__(self, o) -> R5:
        o = r5(o)
        return R5(self.p - o.p, self.q - o.q)

    def __rsub__(self, o) -> R5:
        return r5(o) - self

    def __neg__(self) -> R5:
        return R5(-self.p, -self.q)

    def __mul__(self, o) -> R5:
        o = r5(o)
        return R5(self.p * o.p + 5 * self.q * o.q, self.p * o.q + self.q * o.p)

    __rmul__ = __mul__

    def __bool__(self) -> bool:
        return self.p != 0 or self.q != 0

    def __eq__(self, o) -> bool:
        o = r5(o)
        return self.p == o.p and self.q == o.q

    def __hash__(self) -> int:
        return hash((self.p, self.q))

    def inverse(self) -> R5:
        n = self.p * self.p - 5 * self.q * self.q
        n = Fraction(n.denominator, n.numerator)
        return R5(self.p * n, -self.q * n)


def r5(x) -> R5:
    return x if isinstance(x, R5) else R5(x)


HALF = Fraction(1, 2)
PHI = R5(HALF, HALF)

# ---------- balls (m, r): the real numbers in [m - r, m + r] / 2^P ----------
S5 = (isqrt(5 << (2 * P)), 1)


def ball(x) -> tuple[int, int]:
    """ball containing an exact int, Fraction or R5."""
    if isinstance(x, R5):
        return badd(ball(x.p), bmul(ball(x.q), S5)) if x.q else ball(x.p)
    if isinstance(x, int):
        return (x << P, 0)
    return ((x.numerator << P) // x.denominator, 1)


def badd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def bsub(a, b):
    return (a[0] - b[0], a[1] + b[1])


def bmul(a, b):
    # |ab - m| <= |ma| rb + |mb| ra + ra rb, plus 1 for each of the two floors
    ma, ra = a
    mb, rb = b
    return ((ma * mb) >> P, ((abs(ma) * rb + abs(mb) * ra + ra * rb) >> P) + 2)


def bint(n: int, a):
    return (n * a[0], abs(n) * a[1])


def binvsqrt(n: R5):
    """ball containing 1 / sqrt(n), n > 0."""
    m, r = ball(n)
    if m <= r:
        raise ValueError("not positive")
    lo = isqrt((1 << (3 * P)) // (m + r))  # floor(2^P / sqrt(value)) from below
    hi = isqrt((1 << (3 * P)) // (m - r)) + 1
    return ((lo + hi) >> 1, ((hi - lo) >> 1) + 1)


def upper(a) -> int:
    return abs(a[0]) + a[1]


# ---------- exact polynomials in x, y, z: {(i, j, k): coefficient} ----------
def pmul(p: dict, q: dict) -> dict:
    out: dict = {}
    for a, ca in p.items():
        for b, cb in q.items():
            m = (a[0] + b[0], a[1] + b[1], a[2] + b[2])
            out[m] = out.get(m, 0) + ca * cb
    return {m: c for m, c in out.items() if c}


def pcomb(*terms) -> dict:
    """sum of c * p over terms (c, p)."""
    out: dict = {}
    for c, p in terms:
        for m, v in p.items():
            out[m] = out.get(m, 0) + c * v
    return {m: c for m, c in out.items() if c}


def ppow(p: dict, n: int) -> dict:
    out = {(0, 0, 0): 1}
    for _ in range(n):
        out = pmul(out, p)
    return out


def deriv(p: dict, r: int) -> dict:
    out = {}
    for m, c in p.items():
        if m[r]:
            mm = list(m)
            mm[r] -= 1
            out[tuple(mm)] = c * m[r]
    return out


def lin(v) -> dict:
    return {m: c for m, c in (((1, 0, 0), v[0]), ((0, 1, 0), v[1]), ((0, 0, 1), v[2])) if c}


def lprod(forms) -> dict:
    out = {(0, 0, 0): 1}
    for f in forms:
        out = pmul(out, lin(f))
    return out


def substitute(p: dict, g) -> dict:
    """p(g x), exact."""
    forms = [lin(g[r]) for r in range(3)]
    top = [max(m[r] for m in p) for r in range(3)]
    pw = [[{(0, 0, 0): 1}] for _ in range(3)]
    for r in range(3):
        for _ in range(top[r]):
            pw[r].append(pmul(pw[r][-1], forms[r]))
    return pcomb(*((c, pmul(pmul(pw[0][m[0]], pw[1][m[1]]), pw[2][m[2]])) for m, c in p.items()))


def peval(p: dict, x):
    out = r5(0)
    for m, c in p.items():
        out = out + c * prod((x[r] for r in range(3) for _ in range(m[r])), start=r5(1))
    return out


def degree(p: dict) -> int:
    ds = {sum(m) for m in p}
    if len(ds) != 1:
        raise ValueError("not homogeneous")
    return ds.pop()


# ---------- groups and invariants ----------
def cyc(v) -> list:
    return [v, (v[2], v[0], v[1]), (v[1], v[2], v[0])]


TURN3 = ((0, 0, 1), (1, 0, 0), (0, 1, 0))
GENS = {
    "T": (((-1, 0, 0), (0, -1, 0), (0, 0, 1)), TURN3),
    "O": (((0, -1, 0), (1, 0, 0), (0, 0, 1)), TURN3),
    "I": (
        (
            (R5(HALF), HALF * PHI, HALF * (PHI - 1)),
            (-HALF * PHI, HALF * (PHI - 1), R5(HALF)),
            (HALF * (PHI - 1), R5(-HALF), HALF * PHI),
        ),
        TURN3,
    ),
}
ORDER = {"T": 12, "O": 24, "I": 60}
# one point (not normalized) on each type of rotation axis, and the size of its orbit
AXES = {
    "T": (((1, 1, 1), 4), ((-1, -1, -1), 4), ((1, 0, 0), 6)),
    "O": (((1, 0, 0), 6), ((1, 1, 1), 8), ((1, 1, 0), 12)),
    "I": (((0, PHI, 1), 12), ((1, 1, 1), 20), ((1, 0, 0), 30)),
}
SWAP = ((0, 1, 0), (1, 0, 0), (0, 0, 1))
INVERSION = ((-1, 0, 0), (0, -1, 0), (0, 0, -1))

R2 = {(2, 0, 0): 1, (0, 2, 0): 1, (0, 0, 2): 1}
XYZ = {(1, 1, 1): 1}
SUM4 = {(4, 0, 0): 1, (0, 4, 0): 1, (0, 0, 4): 1}
DIAG = lprod([(1, 1, 0), (1, -1, 0), (0, 1, 1), (0, 1, -1), (1, 0, 1), (-1, 0, 1)])
AX = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
AX5 = lprod(cyc((0, PHI, 1)) + cyc((0, PHI, -1)))
AX3 = lprod(
    [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)] + cyc((0, PHI - 1, PHI)) + cyc((0, PHI - 1, -PHI))
)
AX2 = lprod(
    list(AX) + cyc((1, PHI, PHI + 1)) + cyc((1, -PHI, PHI + 1)) + cyc((-1, PHI, PHI + 1)) + cyc((1, PHI, -PHI - 1))
)


def invariants(name: str) -> tuple[list[dict], tuple]:
    """(g1, g2, h) scaled so that their values on S^2 are of size about 1 (only a convenience), and the
    orthogonal map s with g1 o s = g1, g2 o s = g2, h o s = -h. All properties used are tested."""
    if name == "T":
        return [pcomb((5, XYZ)), pcomb((3, SUM4), (-2, ppow(R2, 2))), pcomb((9, DIAG))], SWAP
    if name == "O":
        g2 = pcomb((54, pmul(XYZ, XYZ)), (-1, ppow(R2, 3)))
        return [pcomb((3, SUM4), (-2, ppow(R2, 2))), g2, pcomb((40, pmul(XYZ, DIAG)))], INVERSION
    return [_scaled(AX5, 3), _scaled(AX3, 5), pcomb((_pow10ish(AX2), AX2))], INVERSION


def _scaled(p: dict, half_degree: int) -> dict:
    """c p + e r2^half_degree with value 1 at the 5-fold axis and value -1 or 0 at the 3-fold axis."""
    n5, n3 = PHI * PHI + 1, r5(3)
    v5 = peval(p, (r5(0), PHI, r5(1))) * prod([n5.inverse()] * half_degree, start=r5(1))
    v3 = peval(p, (r5(1), r5(1), r5(1))) * prod([n3.inverse()] * half_degree, start=r5(1))
    c = r5(2) * (v5 - v3).inverse()
    return pcomb((c, p), (1 - c * v5, ppow(R2, half_degree)))


def _pow10ish(p: dict) -> int:
    """a power of 2 near 1 / max|p| on S^2, from the value at one rational point; only a scale."""
    x = (Fraction(3, 13), Fraction(4, 13), Fraction(12, 13))
    m = ball(peval(p, x))[0]
    n = 0
    while abs(m) < ONE >> 1:
        m, n = 2 * m, n + 1
    return 1 << n


def matmul(a, b):
    return tuple(
        tuple(a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j] for j in range(3)) for i in range(3)
    )


def det3(a):
    return (
        a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
        - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
        + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0])
    )


def solve_in_products(target: dict, prods: list[dict]) -> list[R5]:
    """coefficients c with target = sum c_i prods_i (the identity is tested exactly)."""
    n = len(prods)
    mons = sorted({m for p in [*prods, target] for m in p})
    rows = [[r5(p.get(m, 0)) for p in [*prods, target]] for m in mons]
    for col in range(n):
        piv = next((i for i in range(col, len(rows)) if rows[i][col]), None)
        if piv is None:
            raise ValueError("products not independent")
        rows[col], rows[piv] = rows[piv], rows[col]
        inv = rows[col][col].inverse()
        rows[col] = [v * inv for v in rows[col]]
        for i in range(len(rows)):
            if i != col and rows[i][col]:
                f = rows[i][col]
                rows[i] = [v - f * w for v, w in zip(rows[i], rows[col], strict=True)]
    c = [rows[i][n] for i in range(n)]
    if pcomb((1, target), *((-ci, p) for ci, p in zip(c, prods, strict=True))):
        raise ValueError("target is not a combination of the products")
    return c


class Group:
    """steps 1, 2 (all but the count by degree) and the tables for step 3; raises ValueError if a test fails."""

    def __init__(self, name: str) -> None:
        self.name = name
        gens = [tuple(tuple(r5(v) for v in row) for row in g) for g in GENS[name]]
        ident = tuple(tuple(r5(int(i == j)) for j in range(3)) for i in range(3))
        elems, frontier = {ident}, [ident]
        while frontier and len(elems) <= 60:
            new = []
            for a in frontier:
                for g in gens:
                    c = matmul(a, g)
                    if c not in elems:
                        elems.add(c)
                        new.append(c)
            frontier = new
        if len(elems) != ORDER[name]:
            raise ValueError(f"{name}: wrong group order")
        for a in elems:
            if matmul(a, tuple(zip(*a, strict=True))) != ident or det3(a) != 1:
                raise ValueError(f"{name}: an element is not a rotation")
            # every element is a product of gens, so closure under right multiplication by gens is closure
            if any(matmul(a, g) not in elems for g in gens):
                raise ValueError(f"{name}: not closed under products")
        self.ident = ident
        self.elems = [ident] + sorted(elems - {ident}, key=lambda g: [(v.p, v.q) for row in g for v in row])
        inv, s = invariants(name)
        self.inv = inv
        self.deg = [degree(p) for p in inv]
        g1, g2, h = inv
        for p in inv:
            if any(pcomb((1, substitute(p, g)), (-1, p)) for g in gens):
                raise ValueError(f"{name}: a generator polynomial is not invariant")
        smat = tuple(tuple(r5(v) for v in row) for row in s)
        if matmul(smat, tuple(zip(*smat, strict=True))) != ident:
            raise ValueError("s is not orthogonal")
        if pcomb((1, substitute(g1, s)), (-1, g1)) or pcomb((1, substitute(g2, s)), (-1, g2)):
            raise ValueError(f"{name}: s does not fix g1, g2")
        if pcomb((1, substitute(h, s)), (1, h)) or not h:
            raise ValueError(f"{name}: s does not change the sign of h")
        x = (r5(1), r5(2), r5(5))
        if not det3([[peval(deriv(p, r), x) for r in range(3)] for p in (R2, g1, g2)]):
            raise ValueError(f"{name}: r2, g1, g2 not shown independent")
        # step 3 tables: polynomials in (g1, g2) with r2 = 1
        grad = [[deriv(p, r) for r in range(3)] for p in (g1, g2)]
        self.lap = [
            self._express(pcomb(*((1, deriv(grad[i][r], r)) for r in range(3))), self.deg[i] - 2) for i in range(2)
        ]
        self.dots = {
            (i, j): self._express(
                pcomb(*((1, pmul(grad[i][r], grad[j][r])) for r in range(3))), self.deg[i] + self.deg[j] - 2
            )
            for i, j in ((0, 0), (0, 1), (1, 1))
        }
        self.means = {(0, 0): r5(1)}
        # check the recursion against the monomial formula for the sphere mean, low degrees
        for b, c in ((1, 0), (0, 1), (2, 0), (1, 1)):
            if self.mean(b, c) != monomial_mean(pmul(ppow(g1, b), ppow(g2, c))):
                raise ValueError(f"{name}: sphere means disagree")
        # special orbits, exact
        self.special = []
        for v, size in AXES[name]:
            v = tuple(r5(a) for a in v)
            orb = {tuple(sum((g[r][c] * v[c] for c in range(3)), r5(0)) for r in range(3)) for g in elems}
            if len(orb) != size:
                raise ValueError(f"{name}: special orbit has the wrong size")
            n2 = v[0] * v[0] + v[1] * v[1] + v[2] * v[2]
            self.special.append((size, sorted(orb, key=lambda w: [(a.p, a.q) for a in w]), binvsqrt(n2), v))
        self.dcoef = [[[(m, ball(c)) for m, c in deriv(p, r).items()] for r in range(3)] for p in inv]
        self.vcoef = [[(m, ball(c)) for m, c in p.items()] for p in inv]
        self.top = max(max(m) for p in inv for m in p)
        self.belems = [[[ball(v) for v in row] for row in g] for g in self.elems]

    def _express(self, p: dict, d: int) -> dict:
        """p (homogeneous of degree d) as {(b, c): coefficient} in g1, g2 with r2 = 1."""
        d1, d2, _ = self.deg
        if not p:
            return {}
        if degree(p) != d:
            raise ValueError("degree")
        ex = [
            ((d - b * d1 - c * d2) // 2, b, c)
            for b in range(d // d1 + 1)
            for c in range(d // d2 + 1)
            if b * d1 + c * d2 <= d and (d - b * d1 - c * d2) % 2 == 0
        ]
        prods = [pmul(ppow(R2, a), pmul(ppow(self.inv[0], b), ppow(self.inv[1], c))) for a, b, c in ex]
        co = solve_in_products(p, prods)
        return {(b, c): v for (_, b, c), v in zip(ex, co, strict=True) if v}

    def mean(self, b: int, c: int) -> R5:
        """exact mean of g1^b g2^c over S^2 (step 3); recursion on the degree, which drops by 2 or more."""
        if (b, c) in self.means:
            return self.means[(b, c)]
        d = b * self.deg[0] + c * self.deg[1]
        tot = r5(0)
        for n, table, db, dc in (
            (b, self.lap[0], 1, 0),
            (c, self.lap[1], 0, 1),
            (b * (b - 1), self.dots[(0, 0)], 2, 0),
            (2 * b * c, self.dots[(0, 1)], 1, 1),
            (c * (c - 1), self.dots[(1, 1)], 0, 2),
        ):
            if n:
                for (b1, c1), v in table.items():
                    tot = tot + n * v * self.mean(b - db + b1, c - dc + c1)
        self.means[(b, c)] = tot * Fraction(1, d * (d + 1))
        return self.means[(b, c)]

    def exponents(self, t: int) -> list[tuple[int, int, int]]:
        """step 2, counts: the (b, c, e) with 0 < degree <= t, after the test against Molien's formula."""
        d1, d2, d3 = self.deg
        dims = [r5(0)] * (t + 1)
        for g in self.elems:
            tr = g[0][0] + g[1][1] + g[2][2]  # det(1 - s g) = 1 - tr s + tr s^2 - s^3 for a rotation
            ser = [r5(1)]
            for d in range(1, t + 1):
                v = tr * ser[d - 1]
                if d >= 2:
                    v = v - tr * ser[d - 2]
                if d >= 3:
                    v = v + ser[d - 3]
                ser.append(v)
            dims = [a + b for a, b in zip(dims, ser, strict=True)]
        ex = [
            (b, c, e)
            for e in range(2)
            for b in range(t // d1 + 1)
            for c in range(t // d2 + 1)
            if b * d1 + c * d2 + e * d3 <= t
        ]
        for d in range(t + 1):
            count = sum(1 for b, c, e in ex if (d - b * d1 - c * d2 - e * d3) in range(0, d + 1, 2))
            if dims[d] != count * ORDER[self.name]:
                raise ValueError(f"degree {d}: {count} products, Molien dimension differs")
        return [x for x in ex if x != (0, 0, 0)]


def monomial_mean(p: dict) -> R5:
    """mean over S^2 from the formula for monomials: prod (a_i - 1)!! / (a + b + c + 1)!!, all a_i even."""
    out = r5(0)
    for m, c in p.items():
        if all(a % 2 == 0 for a in m):
            out = out + c * Fraction(prod(prod(range(a - 1, 0, -2)) for a in m), prod(range(sum(m) + 1, 0, -2)))
    return out


def chebyshev(n: int) -> list[list[int]]:
    """integer coefficients of T_0..T_n."""
    out = [[1], [0, 1]]
    while len(out) <= n:
        new = [0] + [2 * c for c in out[-1]]
        for i, c in enumerate(out[-2]):
            new[i] -= c
        out.append(new)
    return out[: n + 1]


def _cheb(x, n: int, second: bool) -> tuple[list, list, list]:
    """balls for T_0..T_n, their first and (if asked) second derivatives at x, by the recurrence."""
    val, der, sec = [(ONE, 0), x], [(0, 0), (ONE, 0)], [(0, 0), (0, 0)]
    x2 = bint(2, x)
    for _ in range(1, n):
        if second:  # T'' of 2 x T_n - T_{n-1} is 4 T_n' + 2 x T_n'' - T_{n-1}''
            sec.append(bsub(badd(bint(4, der[-1]), bmul(x2, sec[-1])), sec[-2]))
        der.append(bsub(badd(bint(2, val[-1]), bmul(x2, der[-1])), der[-2]))
        val.append(bsub(bmul(x2, val[-1]), val[-2]))
    return val[: n + 1], der[: n + 1], sec[: n + 1]


def cheb_balls(x, n: int) -> tuple[list, list]:
    """balls for T_0..T_n and their derivatives on the ball x. In the plain recurrence the radii grow
    exponentially with n; the mean value theorem, used twice, avoids that:
    T'(y) in T'(c) + (y - c) T''(x), then T(y) in T(c) + (y - c) T'(x), c the centre of x."""
    if x[1] == 0:
        return _cheb(x, n, False)[:2]
    val, der, _ = _cheb((x[0], 0), n, False)
    _, _, sec = _cheb(x, n, True)
    delta = (0, x[1])
    der = [badd(d, bmul(delta, s)) for d, s in zip(der, sec, strict=True)]
    return [badd(v, bmul(delta, d)) for v, d in zip(val, der, strict=True)], der


def poly_ball(coef, pw):
    m = r = 0
    for e, c in coef:
        t = bmul(bmul(bmul(pw[0][e[0]], pw[1][e[1]]), pw[2][e[2]]), c)
        m += t[0]
        r += t[1]
    return (m, r)


def powers(x, n: int) -> list:
    pw = []
    for a in x:
        q = [(ONE, 0)]
        for _ in range(n):
            q.append(bmul(q[-1], a))
        pw.append(q)
    return pw


def q_values(G: Group, x, ex) -> list:
    """balls for q(x), q = T_b(g1) T_c(g2) h^e, x a triple of balls."""
    pw = powers(x, G.top)
    f = [poly_ball(c, pw) for c in G.vcoef]
    v1, _ = cheb_balls(f[0], max(e[0] for e in ex))
    v2, _ = cheb_balls(f[1], max(e[1] for e in ex))
    out = []
    for b, c, e in ex:
        w = bmul(v1[b], v2[c])
        out.append(bmul(w, f[2]) if e else w)
    return out


def pack(row: list[int], w: int) -> int:
    """sum of row[j] 2^(w j), signed entries."""
    acc = 0
    for i in range((len(row) - 1) // 32 * 32, -1, -32):
        part = row[i : i + 32]
        s = 0
        for v in reversed(part):
            s = (s << w) + v
        acc = (acc << (w * 32)) + s
    return acc


def unpack(x: int, w: int, n: int, offset: int) -> list[int]:
    """the signed entries of a packed row, exact if all |entries| < 2^(w - 1); w a multiple of 8,
    offset = sum of 2^(w j + w - 1)."""
    x += offset
    if x < 0 or x >> (w * n):
        raise ValueError("packing overflow")
    nb, half = w // 8, 1 << (w - 1)
    raw = x.to_bytes(nb * n, "little")
    return [int.from_bytes(raw[i : i + nb], "little") - half for i in range(0, nb * n, nb)]


def approx_inverse(m: list[list[int]], bits: int) -> list[list[int]]:
    """integers Y with Y ~ 2^(2 bits) m^-1 for m ~ 2^bits M: in-place fixed-point Gauss-Jordan with partial
    pivoting, each row packed into one integer. No guarantee is needed or claimed (a field overflow would
    only give a bad Y): the Krawczyk test holds for any Y and fails for a bad one."""
    n = len(m)
    w = (2 * bits + 71) // 8 * 8
    ones = sum(1 << (w * j) for j in range(n))
    offset = ones << (w - 1)
    lift = ones << (w - 2)  # makes the fields of f * row positive before the shift
    drop = ones << (w - 2 - bits)
    mask = ones * ((1 << (w - bits)) - 1)
    field, half = (1 << w) - 1, 1 << (w - 1)
    a = [pack(row, w) for row in m]
    perm = []
    one = 1 << (2 * bits)
    for col in range(n):
        at = w * col
        column = [(((x + offset) >> at) & field) - half for x in a]
        piv = max(range(col, n), key=lambda r: abs(column[r]))
        if column[piv] == 0:
            raise ZeroDivisionError("singular Jacobian")
        a[col], a[piv] = a[piv], a[col]
        column[col], column[piv] = column[piv], column[col]
        perm.append(piv)
        d = one // column[col]
        row = (((((a[col] - (column[col] << at)) * d + lift) >> bits) & mask) - drop) + (d << at)
        a[col] = row
        for r in range(n):
            f = column[r]
            if f and r != col:
                a[r] -= (f << at) + (((f * row + lift) >> bits) & mask) - drop
    out = [unpack(x, w, n, offset) for x in a]
    for col in range(n - 1, -1, -1):
        piv = perm[col]
        if piv != col:
            for row in out:
                row[col], row[piv] = row[piv], row[col]
    return out


def krawczyk(fc: list, jb: list[list], bits: int) -> int | None:
    """step 4: None if |Y F|_a + rho sum_b |1 - Y J|_ab < rho for every row a, else the first bad row.
    Y = y / 2^bits; sums of products are exact integers (rows of J packed into one integer)."""
    n = len(fc)
    cut = P - 128  # J is rounded outward to balls with 128 fractional bits
    jb = [[(m >> cut, (r >> cut) + 2) for m, r in row] for row in jb]
    y = approx_inverse([[(b[0] << bits) >> 128 for b in row] for row in jb], bits)
    ybits = max(abs(v) for row in y for v in row).bit_length()
    jbits = max(abs(b[0]) for row in jb for b in row).bit_length()
    w = (ybits + jbits + n.bit_length() + 15) // 8 * 8  # every sum below is < 2^(w - 2) in absolute value
    packed = [pack([b[0] for b in row], w) for row in jb]
    offset = sum(1 << (w * i + w - 1) for i in range(n))
    rowrad = [sum(b[1] for b in row) for row in jb]
    unit = 1 << (128 + bits)
    for a in range(n):
        ya = y[a]
        acc = res = rad = fr = 0
        for c in range(n):
            v = ya[c]
            if v:
                acc += v * packed[c]
                rad += abs(v) * rowrad[c]
                res += v * fc[c][0]
                fr += abs(v) * fc[c][1]
        row = unpack(acc, w, n, offset)
        row[a] -= unit
        tot = rad + sum(abs(z) for z in row)
        # |Y F|_a <= (|res| + fr) / 2^(P + bits), sum_b |1 - Y J|_ab <= tot / unit
        if ((abs(res) + fr) << RHO_LOG2) + (tot << cut) >= unit << cut:
            return a
    return None


_GROUPS: dict = {}


def check_certificate(cert) -> str | None:
    if type(cert) is not dict:
        return "certificate is not an object"
    name, t, k, N, den = (cert.get(x) for x in ("group", "t", "k", "N", "den_log2"))
    uvn, special, fixed = cert.get("uv_num"), cert.get("special"), cert.get("fixed")
    if type(name) is not str or name not in ORDER:
        return f"unknown group {name!r}"
    if any(type(v) is not int for v in (t, k, N, den)) or any(type(v) is not list for v in (uvn, special, fixed)):
        return "t, k, N, den_log2 must be integers; uv_num, special, fixed lists"
    if any(type(v) is not int for v in [*uvn, *special, *fixed]):
        return "uv_num, special and fixed must contain integers only"
    if t < 1 or k < 1 or den < 0:
        return "need t >= 1, k >= 1, den_log2 >= 0"
    if len(special) != 3 or any(v not in (0, 1) for v in special):
        return "special must be three flags 0 or 1"
    if len(uvn) != 2 * k:
        return f"need {2 * k} stereographic coordinates"
    if len(set(fixed)) != len(fixed) or any(not 0 <= v < 2 * k for v in fixed):
        return "fixed must list distinct coordinate numbers"
    if name not in _GROUPS:
        _GROUPS[name] = Group(name)
    G = _GROUPS[name]
    order = ORDER[name]
    spec = [s for s, on in zip(G.special, special, strict=True) if on]
    if N != order * k + sum(s[0] for s in spec):
        return "N is not |G| k + the special orbits"
    ex = G.exponents(t)
    n = len(ex)
    if n != 2 * k - len(fixed):
        return f"{n} equations but {2 * k - len(fixed)} unknowns"
    if n == 0:
        return "empty system"

    # step 3: right-hand sides
    ch = chebyshev(max(max(e[0], e[1]) for e in ex))
    fc = []
    for b, c, e in ex:
        mu = r5(0)
        if e == 0:
            for i, ci in enumerate(ch[b]):
                for j, cj in enumerate(ch[c]):
                    if ci and cj:
                        mu = mu + ci * cj * G.mean(i, j)
        fc.append(bint(-1, ball(mu * Fraction(N, order))))
    sp_pts = []
    for size, orb, inv_norm, v in spec:
        vals = q_values(G, [bmul(ball(a), inv_norm) for a in v], ex)  # q is constant on the orbit
        co = ball(Fraction(size, order))
        fc = [badd(f, bmul(co, x)) for f, x in zip(fc, vals, strict=True)]
        sp_pts += [[bmul(ball(a), inv_norm) for a in w] for w in orb]

    # step 4: centre values and Jacobian on the box
    rho = ONE >> RHO_LOG2
    keep = sorted(set(range(2 * k)) - set(fixed))
    colno = {c: i for i, c in enumerate(keep)}
    jb = [[(0, 0)] * n for _ in range(n)]
    maxb, maxc = max(e[0] for e in ex), max(e[1] for e in ex)
    pts = []
    for i in range(k):
        u, v = Fraction(uvn[2 * i], 1 << den), Fraction(uvn[2 * i + 1], 1 << den)
        d = 1 + u * u + v * v
        d = Fraction(d.denominator, d.numerator)
        p = (2 * u * d, 2 * v * d, (1 - u * u - v * v) * d)
        e1 = ((1 + v * v - u * u) * d, -2 * u * v * d, -2 * u * d)
        e2 = (-2 * u * v * d, (1 + u * u - v * v) * d, -2 * v * d)
        for a, b, want in ((p, p, 1), (e1, e1, 1), (e2, e2, 1), (p, e1, 0), (p, e2, 0), (e1, e2, 0)):
            if a[0] * b[0] + a[1] * b[1] + a[2] * b[2] != want:
                return "frame is not orthonormal"
        cen = [ball(a) for a in p]
        pts.append(cen)
        fc = [badd(f, x) for f, x in zip(fc, q_values(G, cen, ex), strict=True)]
        box = [(m, r + 3 * rho) for m, r in cen]
        pw = powers(box, G.top)
        val = [poly_ball(c, pw) for c in G.vcoef]
        grad = [[poly_ball(c, pw) for c in dc] for dc in G.dcoef]
        t1, d1 = cheb_balls(val[0], maxb)
        t2, d2 = cheb_balls(val[1], maxc)
        cols = []
        for c, dirn in ((2 * i, e1), (2 * i + 1, e2)):
            if c in colno:
                dv = [(2 * m, 2 * r + 5 * rho) for m, r in (ball(a) for a in dirn)]
                dg = []
                for g in grad:
                    s = [bmul(a, b) for a, b in zip(g, dv, strict=True)]
                    dg.append((s[0][0] + s[1][0] + s[2][0], s[0][1] + s[1][1] + s[2][1]))
                # derivative of T_b(g1), T_c(g2), h along this direction
                cols.append((colno[c], [bmul(a, dg[0]) for a in d1], [bmul(a, dg[1]) for a in d2], dg[2]))
        h = val[2]
        for row, (b, c, e) in zip(jb, ex, strict=True):
            for col, w1, w2, dh in cols:
                x = badd(bmul(w1[b], t2[c]), bmul(t1[b], w2[c]))
                if e:
                    x = badd(bmul(x, h), bmul(bmul(t1[b], t2[c]), dh))
                row[col] = x
    bad = None
    for bits in (76, 120, 200) if t <= 100 else (120, 200):  # precision of the approximate inverse; any Y is allowed
        try:
            bad = krawczyk(fc, jb, bits)
        except (ZeroDivisionError, ValueError):  # singular, or the working precision was too low
            bad = 0
        if bad is None:
            break
    if bad is not None:
        return f"Krawczyk test fails in row {bad}"

    # step 5: N distinct points
    need = 64 * rho * rho
    images = [[[_dot(row, p) for row in g] for g in G.belems] for p in pts]
    for i, p in enumerate(pts):
        for j in range(i + 1):
            for a, w in enumerate(images[j]):
                if (i != j or a) and not _far(p, w, need):
                    return f"points not separated (orbits {j} and {i})"
        if any(not _far(p, w, need) for w in sp_pts):
            return f"orbit {i} is too close to a special orbit"
    for i, p in enumerate(sp_pts):
        if any(not _far(p, w, need) for w in sp_pts[:i]):
            return "special points not separated"
    return None


def _dot(row, p):
    a, b, c = bmul(row[0], p[0]), bmul(row[1], p[1]), bmul(row[2], p[2])
    return (a[0] + b[0] + c[0], a[1] + b[1] + c[1])


def _far(p, w, need: int) -> bool:
    """certified |p - w|^2 > need / 2^(2 P)."""
    s = 0
    for a, b in zip(p, w, strict=True):
        d = abs(a[0] - b[0]) - a[1] - b[1]
        if d > 0:
            s += d * d
    return s > need


# ---------- t <= 5: exact designs without a certificate ----------
def small_designs() -> list[tuple[str, int, int]]:
    """(name, t, N) for two antipodal points, the tetrahedron, octahedron and icosahedron, by exact moments:
    all monomials of degree <= t, for points of equal squared length n2 (odd degrees must sum to 0)."""
    ico = [tuple(s * r5(a) for a in v) for v in cyc((0, PHI, 1)) + cyc((0, PHI, -1)) for s in (1, -1)]
    sets = [
        ("antipodal pair", 1, [(0, 0, 1), (0, 0, -1)]),
        ("tetrahedron", 2, [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]),
        ("octahedron", 3, [tuple(s * a for a in v) for v in AX for s in (1, -1)]),
        ("icosahedron", 5, ico),
    ]
    out = []
    for name, t, pts in sets:
        pts = [tuple(r5(a) for a in v) for v in pts]
        n2 = {v[0] * v[0] + v[1] * v[1] + v[2] * v[2] for v in pts}
        if len(n2) != 1 or len(set(pts)) != len(pts):
            raise ValueError("small design: points not distinct on one sphere")
        n2 = n2.pop()
        for a in range(t + 1):
            for b in range(t + 1 - a):
                for c in range(t + 1 - a - b):
                    s = sum((peval({(a, b, c): 1}, v) for v in pts), r5(0))
                    m = monomial_mean({(a, b, c): 1}) * len(pts)
                    if (a + b + c) % 2:
                        if s:
                            raise ValueError("small design: odd moment")
                    elif s != m * prod([n2] * ((a + b + c) // 2), start=r5(1)):
                        raise ValueError("small design: moment")
        out.append((name, t, len(pts)))
    return out


FIRST = 1  # the record must start here
SLACK2 = 0  # the bound is 2 N <= (t + 1)^2 + SLACK2
CLAIMS_FROM = (1, 46)  # a range claim is printed from each of these degrees
BOUND = "(t+1)^2/2"


def read_rows(data: dict) -> list[tuple[int, str, int]]:
    """the rows of a record, after every test that needs no proof; raises ValueError."""
    if set(data) != {"t_first", "t_last", "designs"}:
        raise ValueError("a record has exactly the keys t_first, t_last, designs")
    lo, hi, rows = data["t_first"], data["t_last"], data["designs"]
    if type(lo) is not int or type(hi) is not int or lo != FIRST or hi < max(CLAIMS_FROM):
        raise ValueError(f"t_first must be {FIRST} and t_last at least {max(CLAIMS_FROM)}")
    if type(rows) is not list or len(rows) != hi - lo + 1:
        raise ValueError(f"need one row for each t from {lo} to {hi}")
    out = []
    for t, row in enumerate(rows, start=lo):
        if type(row) is not dict or set(row) != {"t", "design", "N"}:
            raise ValueError(f"row for t = {t}: need exactly t, design, N")
        if type(row["t"]) is not int or row["t"] != t or type(row["N"]) is not int or type(row["design"]) is not str:
            raise ValueError(f"row for t = {t} is missing, out of order or malformed")
        if 2 * row["N"] > (t + 1) ** 2 + SLACK2:
            raise ValueError(f"t = {t}: {row['N']} points are more than {BOUND}")
        out.append((t, row["design"], row["N"]))
    return out


def check_record(data: dict, only: tuple[int, int] | None) -> list[str]:
    """the lines to print; raises ValueError if anything fails."""
    rows = read_rows(data)
    small = {name: (t, n) for name, t, n in small_designs()}
    certs = {}
    for t, name, n in rows:
        if name in small:
            degree, size = small[name]
        else:
            if name not in certs:
                if not name.endswith(".json") or not name[:-5].isalnum():
                    raise ValueError(f"t = {t}: no design {name!r}")
                certs[name] = json.loads(HERE.joinpath("certificates", name).read_text())
            degree, size = certs[name].get("t"), certs[name].get("N")
        if type(degree) is not int or degree < t or type(size) is not int or size != n:
            raise ValueError(f"t = {t}: {name} has degree {degree} and {size} points, not degree >= {t} and {n} points")
    for name, cert in certs.items():
        if only and not only[0] <= cert["t"] <= only[1]:
            continue
        if err := check_certificate(cert):
            raise ValueError(f"{name}: {err}")
        print(f"{name}: proved, degree {cert['t']}, {cert['N']} points", flush=True)
    if only:
        return [f"certificates of degree {only[0]} to {only[1]} checked; no range is claimed"]
    hi = rows[-1][0]
    return [
        f"CLAIM: there is a spherical t-design on S^2 with at most {BOUND} points for every t from {lo} to {hi}"
        for lo in CLAIMS_FROM
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else list(argv)
    only = None
    if "--range" in args:
        at = args.index("--range")
        only = (int(args[at + 1]), int(args[at + 2]))
        del args[at : at + 3]
    path = Path(args[0]) if args else HERE.joinpath("result.json")
    try:
        data = json.loads(path.read_text())
        if type(data) is not dict or not data:
            raise ValueError("neither a record nor a certificate")
        if "designs" in data or "t_first" in data:
            lines = check_record(data, only)
        else:
            if err := check_certificate(data):
                raise ValueError(err)
            lines = [f"certificate proved: a spherical {data['t']}-design on S^2 with {data['N']} points exists"]
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError, OverflowError) as e:
        print(f"verify.py: FAIL: {path.name}: {e!r}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
