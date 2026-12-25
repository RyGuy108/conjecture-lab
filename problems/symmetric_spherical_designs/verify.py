"""Re-check the certificates for T- and O-symmetric spherical t-designs on S^2, independently of search.py.

Run from the repo root:
    uv run python problems/symmetric_spherical_designs/verify.py           # all certificates
    uv run python problems/symmetric_spherical_designs/verify.py PATH ...  # given certificate files

A certificate names a rotation group G (T, order 12, or O, order 24), t, and k rational
points p_1..p_k on S^2 (stereographic images of dyadic (u, v), so exactly on the sphere).
The claimed design is X = union of the orbits G p_i, N = |G| k points.

What is proved, for each certificate:
1. G is built here by closing two integer rotation matrices under multiplication (order
   checked). Its invariant generators g1, g2 (primary) and h (secondary) are checked to be
   G-invariant exactly. For every degree d <= t, the number of products
   (x^2+y^2+z^2)^a g1^b g2^c h^e (e <= 1) of degree d equals the dimension of the
   G-invariant polynomials of degree d, computed by Molien's formula
   (1/|G|) sum_g [s^d] 1/det(I - s g) in exact integers, and those products are linearly
   independent (full rank modulo a prime). So the products g1^b g2^c h^e with
   1 <= deg <= t, together with the constants, span the G-invariant polynomials of degree
   <= t on S^2. Their number must be exactly 2k.
2. Krawczyk test, in Cartesian coordinates with the sphere equations added (3k unknowns,
   3k equations: sum_i q(x_i) = k mean_{S^2}(q) for each product q, and |x_i|^2 = 1), on the
   box of half-width rho = 2^-RHO_LOG2 around the certificate points. Means are exact
   rationals. F at the centre and the Jacobian on the box are enclosed with outward-rounded
   fixed-point integer interval arithmetic (scale 2^-PREC). Y is an approximate inverse of
   the midpoint Jacobian from integer fixed-point Gauss-Jordan elimination (any Y is valid).
   If |Y F(c)| + rho * sum_b |I - Y J(B)|_ab < rho for every row a, the system has exactly
   one solution in the box.
3. The N centre points are pairwise at squared distance > 48 rho^2 (interval lower bound),
   so the exact solution also has N distinct points.
By Sobolev's theorem (a G-invariant point set integrates every polynomial of degree <= t
exactly iff it does so for the G-invariant ones), the exact solution is a spherical t-design
with N = |G| k points. Integer and rational arithmetic only; no floating point.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import isqrt, prod
from pathlib import Path

HERE = Path(__file__).parent
CERT_DIR = HERE.joinpath("certificates")
# (t, N) this problem claims; a run without arguments must prove exactly these
EXPECTED = {(15, 120),
            (20, 216),
            (22, 264),
            (24, 312),
            (26, 360),
            (28, 420),
            (29, 432),
            (30, 480),
            (32, 540),
            (34, 612),
            (36, 684),
            (38, 756),
            (40, 840),
            (42, 924),
            (44, 1008)}
RHO_LOG2 = 80
PREC = 640
PRIME = 2_147_483_579  # 5 is a square mod PRIME (PRIME = 19 mod 20)
SQRT5_MOD = 688_210_965  # SQRT5_MOD^2 = 5 mod PRIME (checked in check_invariant_basis)


class R5:
    """exact number p + q sqrt(5), p and q rational."""

    __slots__ = ("p", "q")

    def __init__(self, p, q=0) -> None:
        self.p, self.q = Fraction(p), Fraction(q)

    def _o(self, o) -> R5:
        return o if isinstance(o, R5) else R5(o)

    def __add__(self, o) -> R5:
        o = self._o(o)
        return R5(self.p + o.p, self.q + o.q)

    __radd__ = __add__

    def __sub__(self, o) -> R5:
        o = self._o(o)
        return R5(self.p - o.p, self.q - o.q)

    def __rsub__(self, o) -> R5:
        return self._o(o) - self

    def __neg__(self) -> R5:
        return R5(-self.p, -self.q)

    def __mul__(self, o) -> R5:
        o = self._o(o)
        return R5(self.p * o.p + 5 * self.q * o.q, self.p * o.q + self.q * o.p)

    __rmul__ = __mul__

    def __bool__(self) -> bool:
        return self.p != 0 or self.q != 0

    def __eq__(self, o) -> bool:
        o = self._o(o)
        return self.p == o.p and self.q == o.q

    def __hash__(self) -> int:
        return hash((self.p, self.q))

    def reciprocal(self) -> R5:
        n = Fraction(self.p * self.p - 5 * self.q * self.q)
        ninv = Fraction(n.denominator, n.numerator)
        return R5(self.p * ninv, -self.q * ninv)


def as_r5(x) -> R5:
    return x if isinstance(x, R5) else R5(x)


def mod_p(x) -> int:
    x = as_r5(x)

    def fr(f: Fraction) -> int:
        return f.numerator * pow(f.denominator, PRIME - 2, PRIME) % PRIME

    return (fr(x.p) + fr(x.q) * SQRT5_MOD) % PRIME


PHI = R5(Fraction(1, 2), Fraction(1, 2))  # golden ratio

# generating rotations (integer matrices, rows)
R_Z4 = ((0, -1, 0), (1, 0, 0), (0, 0, 1))  # quarter turn about z
R_Z2 = ((-1, 0, 0), (0, -1, 0), (0, 0, 1))  # half turn about z
R_111 = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # third turn about (1,1,1)
_H = Fraction(1, 2)
R_5 = (  # fifth turn, entries in Q(sqrt 5)
    (_H * 1, _H * PHI, _H * (PHI - 1)),
    (-_H * PHI, _H * (PHI - 1), _H * 1),
    (_H * (PHI - 1), -_H * 1, _H * PHI),
)
R_5 = tuple(tuple(as_r5(v) for v in row) for row in R_5)
GROUP_GENS = {"T": ((R_Z2, R_111), 12), "O": ((R_Z4, R_111), 24), "I": ((R_5, R_111), 60)}


def matmul(a, b):
    return tuple(
        tuple(sum(a[i][m] * b[m][j] for m in range(3)) for j in range(3))
        for i in range(3)
    )


def build_group(name: str) -> list:
    gens, order = GROUP_GENS[name]
    ident = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    if name == "I":
        ident = tuple(tuple(R5(v) for v in row) for row in ident)
        gens = tuple(tuple(tuple(as_r5(v) for v in row) for row in g) for g in gens)
    elems = {ident}
    frontier = [ident]
    while frontier:
        new = []
        for a in frontier:
            for g in gens:
                c = matmul(a, g)
                if c not in elems:
                    elems.add(c)
                    new.append(c)
        frontier = new
    if len(elems) != order:
        raise ValueError(f"group {name} has {len(elems)} elements, expected {order}")
    # Sobolev's reduction and the distance test need orthogonal matrices: g g^T = 1, exactly
    if any(matmul(g, tuple(zip(*g))) != ident for g in elems):
        raise ValueError(f"group {name}: a matrix is not orthogonal")
    return sorted(elems) if name != "I" else list(elems)


# ---------- exact polynomials as dicts {(a,b,c): coefficient} ----------
def pmul(p: dict, q: dict) -> dict:
    r: dict = {}
    for a, ca in p.items():
        for b, cb in q.items():
            key = (a[0] + b[0], a[1] + b[1], a[2] + b[2])
            r[key] = r.get(key, 0) + ca * cb
    return {key: v for key, v in r.items() if v}


def linear_product(forms) -> dict:
    out = {(0, 0, 0): 1}
    for f in forms:
        out = pmul(out, {(1, 0, 0): f[0], (0, 1, 0): f[1], (0, 0, 1): f[2]})
        out = {key: v for key, v in out.items() if v}
    return out


def psum(*ps: dict) -> dict:
    r: dict = {}
    for p in ps:
        for key, v in p.items():
            r[key] = r.get(key, 0) + v
    return {key: v for key, v in r.items() if v}


X4, Y4, Z4 = {(4, 0, 0): 1}, {(0, 4, 0): 1}, {(0, 0, 4): 1}
SUM4 = psum(X4, Y4, Z4)
F2 = {(2, 0, 0): 1, (0, 2, 0): 1, (0, 0, 2): 1}
COORD = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
FACE_DIAG = [(1, 1, 0), (1, -1, 0), (0, 1, 1), (0, 1, -1), (1, 0, 1), (1, 0, -1)]
def cyclic(v):
    return [v, (v[2], v[0], v[1]), (v[1], v[2], v[0])]


P2 = PHI * PHI
ICO_5FOLD = cyclic((0, PHI, 1)) + cyclic((0, PHI, -1))
DOD_3FOLD = [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)] + cyclic((0, PHI - 1, PHI)) + cyclic((0, PHI - 1, -PHI))
EDGE_2FOLD = COORD + cyclic((1, PHI, P2)) + cyclic((1, -PHI, P2)) + cyclic((-1, PHI, P2)) + cyclic((1, PHI, -P2))
# icosahedron vertices (12, one I-orbit); |v|^2 = PHI^2 + 1
VERTEX_ORBIT = [v for a in ICO_5FOLD for v in (tuple(as_r5(c) for c in a), tuple(-as_r5(c) for c in a))]
# (degree, polynomial) for g1, g2, h
GENERATORS = {
    "T": [(3, linear_product(COORD)), (4, SUM4), (6, linear_product(FACE_DIAG))],
    "O": [
        (4, SUM4),
        (6, linear_product(COORD + COORD)),
        (9, linear_product(COORD + FACE_DIAG)),
    ],
    "I": [(6, linear_product(ICO_5FOLD)), (10, linear_product(DOD_3FOLD)), (15, linear_product(EDGE_2FOLD))],
}


def ppow(p: dict, n: int) -> dict:
    r = {(0, 0, 0): 1}
    for _ in range(n):
        r = pmul(r, p)
    return r


def act(g, p: dict) -> dict:
    """p(g^T x): substitute x_r -> sum_s g[s][r] x_s (exact)."""
    lin = [{(1, 0, 0): g[0][r], (0, 1, 0): g[1][r], (0, 0, 1): g[2][r]} for r in range(3)]
    lin = [{key: v for key, v in f.items() if v} for f in lin]
    out: dict = {}
    for (a, b, c), co in p.items():
        term = pmul(pmul(ppow(lin[0], a), ppow(lin[1], b)), ppow(lin[2], c))
        for key, v in term.items():
            out[key] = out.get(key, 0) + co * v
    return {key: v for key, v in out.items() if v}


def exponents(G: str, t: int) -> list[tuple[int, int, int]]:
    d1, d2, d3 = (d for d, _ in GENERATORS[G])
    return [
        (b, c, e)
        for b in range(t // d1 + 1)
        for c in range(t // d2 + 1)
        for e in range(2)
        if 1 <= b * d1 + c * d2 + e * d3 <= t
    ]


def odd_dfact(n: int) -> int:
    return prod(range(n, 0, -2)) if n > 0 else 1


def sphere_mean(p: dict) -> Fraction:
    total = Fraction(0)
    for (a, b, c), coef in p.items():
        if a % 2 == 0 and b % 2 == 0 and c % 2 == 0:
            total += coef * Fraction(
                odd_dfact(a - 1) * odd_dfact(b - 1) * odd_dfact(c - 1),
                odd_dfact(a + b + c + 1),
            )
    return total


# ---------- step 1: invariant ring check ----------
def molien_dims(grp: list, t: int) -> list[int]:
    """dims[d] = (1/|G|) sum_g [s^d] 1/det(I - s g), exact."""
    total = [0] * (t + 1)
    for g in grp:
        # det(I - s g) = 1 - tr(g) s + c2 s^2 - det(g) s^3
        tr = g[0][0] + g[1][1] + g[2][2]
        c2 = (
            g[0][0] * g[1][1]
            - g[0][1] * g[1][0]
            + g[0][0] * g[2][2]
            - g[0][2] * g[2][0]
            + g[1][1] * g[2][2]
            - g[1][2] * g[2][1]
        )
        det = (
            g[0][0] * (g[1][1] * g[2][2] - g[1][2] * g[2][1])
            - g[0][1] * (g[1][0] * g[2][2] - g[1][2] * g[2][0])
            + g[0][2] * (g[1][0] * g[2][1] - g[1][1] * g[2][0])
        )
        # power series inverse of 1 - tr s + c2 s^2 - det s^3
        ser = [1] + [0] * t
        for d in range(1, t + 1):
            v = tr * ser[d - 1]
            if d >= 2:
                v -= c2 * ser[d - 2]
            if d >= 3:
                v += det * ser[d - 3]
            ser[d] = v
        for d in range(t + 1):
            total[d] += ser[d]
    out = []
    for v in total:
        v = as_r5(v)
        if v.q != 0 or v.p.denominator != 1 or v.p.numerator % len(grp):
            raise ValueError("Molien sums not divisible by |G|")
        out.append(v.p.numerator // len(grp))
    return out


def rank_mod_p(rows: list[list[int]]) -> int:
    rows = [[mod_p(v) for v in r] for r in rows]
    rank, ncols = 0, len(rows[0]) if rows else 0
    for col in range(ncols):
        piv = next((i for i in range(rank, len(rows)) if rows[i][col]), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        inv = pow(rows[rank][col], PRIME - 2, PRIME)
        rows[rank] = [v * inv % PRIME for v in rows[rank]]
        for i in range(len(rows)):
            if i != rank and rows[i][col]:
                f = rows[i][col]
                rows[i] = [(v - f * w) % PRIME for v, w in zip(rows[i], rows[rank])]
        rank += 1
    return rank


_BASIS_OK: dict = {}


def check_invariant_basis(G: str, grp: list, t: int) -> str | None:
    if (G, t) in _BASIS_OK:
        return _BASIS_OK[(G, t)]
    if SQRT5_MOD * SQRT5_MOD % PRIME != 5:
        return "bad square root of 5 mod PRIME"
    gens = GENERATORS[G]
    for _, f in gens:
        for g in grp:
            if act(g, f) != f:
                return "a generator is not invariant"
    dims = molien_dims(grp, t)
    (d1, g1), (d2, g2), (d3, h) = gens
    p1 = [{(0, 0, 0): 1}]
    p2 = [{(0, 0, 0): 1}]
    pf = [{(0, 0, 0): 1}]
    for _ in range(t // d1):
        p1.append(pmul(p1[-1], g1))
    for _ in range(t // d2):
        p2.append(pmul(p2[-1], g2))
    for _ in range(t // 2):
        pf.append(pmul(pf[-1], F2))
    err = None
    for d in range(1, t + 1):
        prods = [
            (a, b, c, e)
            for e in range(2)
            for c in range(d // d2 + 1)
            for b in range(d // d1 + 1)
            for a in range(d // 2 + 1)
            if 2 * a + d1 * b + d2 * c + d3 * e == d
        ]
        if len(prods) != dims[d]:
            err = f"degree {d}: {len(prods)} products but invariant dimension {dims[d]}"
            break
        if not prods:
            continue
        mons = [(a, b, d - a - b) for a in range(d + 1) for b in range(d + 1 - a)]
        polys = []
        for a, b, c, e in prods:
            q = pmul(pmul(pf[a], p1[b]), p2[c])
            polys.append(pmul(q, h) if e else q)
        if rank_mod_p([[p.get(m, 0) for m in mons] for p in polys]) != dims[d]:
            err = f"degree {d}: products are not independent"
            break
    _BASIS_OK[(G, t)] = err
    return err


# ---------- fixed-point interval arithmetic: value = n / 2^PREC ----------
class IV:
    __slots__ = ("hi", "lo")

    def __init__(self, lo: int, hi: int) -> None:
        self.lo, self.hi = lo, hi

    @staticmethod
    def of(x: Fraction | int) -> IV:
        x = Fraction(x)
        n = x.numerator << PREC
        return IV(n // x.denominator, -((-n) // x.denominator))

    def __add__(self, o: IV) -> IV:
        return IV(self.lo + o.lo, self.hi + o.hi)

    def __sub__(self, o: IV) -> IV:
        return IV(self.lo - o.hi, self.hi - o.lo)

    def __mul__(self, o: IV) -> IV:
        ps = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return IV(min(ps) >> PREC, -((-max(ps)) >> PREC))

    def scale(self, n: int) -> IV:
        return IV(min(self.lo * n, self.hi * n), max(self.lo * n, self.hi * n))


ONE = IV(1 << PREC, 1 << PREC)
ZERO = IV(0, 0)
_S5 = isqrt(5 << (2 * PREC))
SQRT5 = IV(_S5, _S5 + 1)  # encloses sqrt(5)


def civ(x) -> IV:
    """enclosure of an exact int, Fraction or R5."""
    if isinstance(x, R5):
        return IV.of(x.p) + IV.of(x.q) * SQRT5
    return IV.of(x)


def isqrt_iv(x: IV) -> IV:
    """enclosure of sqrt(x) for x > 0."""
    return IV(isqrt(x.lo << PREC), isqrt(x.hi << PREC) + 1)


def recip_iv(x: IV) -> IV:
    """enclosure of 1/x for x > 0."""
    return IV((1 << (2 * PREC)) // x.hi, -((-(1 << (2 * PREC))) // x.lo))


def ipow_list(x: IV, n: int) -> list[IV]:
    out = [ONE]
    for _ in range(n):
        out.append(out[-1] * x)
    return out


def ieval(p: dict, pw: list) -> IV:
    """p at the box point whose coordinate powers are pw[r][n]."""
    total = ZERO
    for (a, b, c), co in p.items():
        m = pw[0][a] * pw[1][b] * pw[2][c]
        total = total + (m.scale(co) if isinstance(co, int) else m * civ(co))
    return total


def deriv(p: dict, r: int) -> dict:
    out = {}
    for m, c in p.items():
        if m[r]:
            mm = list(m)
            mm[r] -= 1
            out[tuple(mm)] = c * m[r]
    return out


def values_and_gradients(G: str, box: list[IV], ex: list) -> tuple[list, list]:
    gens = [f for _, f in GENERATORS[G]]
    top = max(max(m) for f in gens for m in f)
    pw = [ipow_list(box[r], top) for r in range(3)]
    F = [ieval(f, pw) for f in gens]
    DF = [[ieval(deriv(f, r), pw) for r in range(3)] for f in gens]
    pows = [ipow_list(F[r], max(e[r] for e in ex)) for r in range(3)]
    vals, grads = [], []
    for e in ex:
        vals.append(pows[0][e[0]] * pows[1][e[1]] * pows[2][e[2]])
        g = [ZERO, ZERO, ZERO]
        for r in range(3):
            if e[r]:
                w = pows[r][e[r] - 1].scale(e[r])
                for s in range(3):
                    if s != r:
                        w = w * pows[s][e[s]]
                g = [g[c] + w * DF[r][c] for c in range(3)]
        grads.append(g)
    return vals, grads


def approx_inverse(m: list[list[int]], bits: int) -> list[list[int]]:
    """integer Y with Y ~ 2^bits * inverse(m) (m given as integers), by fixed-point
    Gauss-Jordan with partial pivoting; only an approximation is needed."""
    n = len(m)
    one = 1 << bits
    a = [[v << bits for v in row] + [one if i == j else 0 for j in range(n)] for i, row in enumerate(m)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(a[r][col]))
        if a[piv][col] == 0:
            raise ZeroDivisionError("singular Jacobian")
        a[col], a[piv] = a[piv], a[col]
        p = a[col][col]
        a[col] = [(x << bits) // p for x in a[col]]
        for r in range(n):
            if r != col and a[r][col]:
                f = a[r][col]
                a[r] = [x - ((f * y) >> bits) for x, y in zip(a[r], a[col])]
    return [row[n:] for row in a]


def check_certificate(cert: dict) -> str | None:
    G = cert["group"]
    if G not in GENERATORS:
        return f"unknown group {G!r}"
    t, k = cert["t"], cert["k"]
    ints = [t, k, cert["N"], cert["den_log2"], *cert["uv_num"]]
    if not all(type(v) is int for v in ints) or t < 1 or k < 1 or cert["den_log2"] < 0:
        return "t, k, N, den_log2 and uv_num must be integers (exact dyadic coordinates)"
    grp = build_group(G)
    ex = exponents(G, t)
    extra = 0
    if G == "I":
        if type(cert.get("vertex_orbit")) is not int or cert["vertex_orbit"] != 12:
            return "I certificates must include the 12-point vertex orbit"
        extra = 12
    elif "vertex_orbit" in cert:
        return f"{G}: no fixed orbit allowed"
    if len(ex) != 2 * k or cert["N"] != len(grp) * k + extra:
        return f"{G} t={t}: {len(ex)} equations, need 2k = {2 * k} and N = {len(grp)}k + {extra}"
    err = check_invariant_basis(G, grp, t)
    if err:
        return f"{G} t={t}: {err}"
    den = 1 << cert["den_log2"]
    if len(cert["uv_num"]) != 2 * k:
        return f"{G} t={t}: need {2 * k} stereographic coordinates"
    uv = [Fraction(n, den) for n in cert["uv_num"]]
    pts = []
    for i in range(k):
        u, v = uv[2 * i], uv[2 * i + 1]
        d = 1 + u * u + v * v
        dinv = Fraction(d.denominator, d.numerator)
        pts.append((2 * u * dinv, 2 * v * dinv, (1 - u * u - v * v) * dinv))
    if any(p[0] ** 2 + p[1] ** 2 + p[2] ** 2 != 1 for p in pts):
        return f"{G} t={t}: a centre point is not on the sphere"
    gens = [f for _, f in GENERATORS[G]]
    degs = [d for d, _ in GENERATORS[G]]
    rhs = []
    if extra:
        # the vertex orbit: exactly 12 points, one orbit of the group
        v0 = VERTEX_ORBIT[0]
        orbit = {tuple(sum((g[r][s] * v0[s] for s in range(3)), R5(0)) for r in range(3)) for g in grp}
        if orbit != set(VERTEX_ORBIT) or len(orbit) != 12:
            return "vertex orbit is not a 12-point orbit"
        norm2 = PHI * PHI + 1
        if any(v[0] * v[0] + v[1] * v[1] + v[2] * v[2] != norm2 for v in VERTEX_ORBIT):
            return "vertices have different lengths"
    for e in ex:
        q = {(0, 0, 0): 1}
        for r in range(3):
            q = pmul(q, ppow(gens[r], e[r]))
        mu = sphere_mean(q)
        if not extra:
            rhs.append(k * mu)
            continue
        # sum of q over the unit vertices: q homogeneous of degree d, so q(v/|v|) = q(v)/|v|^d
        d = sum(e[r] * degs[r] for r in range(3))
        s_v = R5(0)
        for v in VERTEX_ORBIT:
            val = R5(0)
            for (a, b, c), co in q.items():
                term = as_r5(co)
                for _ in range(a):
                    term = term * v[0]
                for _ in range(b):
                    term = term * v[1]
                for _ in range(c):
                    term = term * v[2]
                val = val + term
            s_v = s_v + val
        if d % 2:
            if s_v:
                return "odd-degree sum over the vertices is not zero"
        else:
            for _ in range(d // 2):
                s_v = s_v * norm2.reciprocal()
        rhs.append((as_r5(mu) * cert["N"] - s_v) * Fraction(1, len(grp)))
    n = 3 * k
    rho = Fraction(1, 1 << RHO_LOG2)
    fc = [ZERO - civ(r) for r in rhs]
    jb = [[ZERO] * n for _ in range(n)]
    jc = [[0] * n for _ in range(n)]
    mid_bits = 160
    for i, p in enumerate(pts):
        cen = [IV.of(p[r]) for r in range(3)]
        vals, _ = values_and_gradients(G, cen, ex)
        for j in range(2 * k):
            fc[j] = fc[j] + vals[j]
        box = [IV(IV.of(p[r] - rho).lo, IV.of(p[r] + rho).hi) for r in range(3)]
        _, grads = values_and_gradients(G, box, ex)
        for j, g in enumerate(grads):
            for r in range(3):
                jb[j][3 * i + r] = g[r]
                jc[j][3 * i + r] = (g[r].lo + g[r].hi) >> (PREC - mid_bits + 1)
        for r in range(3):
            jb[2 * k + i][3 * i + r] = IV(IV.of(2 * p[r] - 2 * rho).lo, IV.of(2 * p[r] + 2 * rho).hi)
            jc[2 * k + i][3 * i + r] = (IV.of(2 * p[r]).lo) >> (PREC - mid_bits)
    fc += [ZERO] * k  # sphere equations hold exactly at the centre (checked above)
    ybits = mid_bits + 100
    y_int = approx_inverse(jc, ybits)
    # y_int ~ 2^ybits * inverse(jc), jc ~ 2^mid_bits * J  =>  Y = y_int * 2^(mid_bits - ybits) ~ inverse(J)
    shift = ybits - mid_bits  # Y_ab = y_int[a][b] / 2^shift
    one_scaled = 1 << (PREC + shift)
    for a in range(n):
        lo = hi = 0
        for b in range(n):
            yv = y_int[a][b]
            if yv:
                c1, c2 = fc[b].lo * yv, fc[b].hi * yv
                lo += min(c1, c2)
                hi += max(c1, c2)
        yf = Fraction(max(abs(lo), abs(hi)), 1 << (PREC + shift))
        row_mag = 0
        for b in range(n):
            lo = hi = 0
            for c in range(n):
                yv = y_int[a][c]
                if yv:
                    c1, c2 = jb[c][b].lo * yv, jb[c][b].hi * yv
                    lo += min(c1, c2)
                    hi += max(c1, c2)
            ident = one_scaled if a == b else 0
            row_mag += max(abs(ident - hi), abs(ident - lo))
        bound = yf + rho * Fraction(row_mag, 1 << (PREC + shift))
        if bound >= rho:
            return f"{G} t={t}: Krawczyk test fails in row {a} (bound is {(bound * 100) // rho}% of rho)"
    # distinct points: interval squared distances against 48 rho^2
    allpts = [
        [sum((civ(g[r][s] * p[s]) for s in range(3)), ZERO) for r in range(3)]
        for p in pts
        for g in grp
    ]
    if extra:
        inv_norm = recip_iv(isqrt_iv(civ(PHI * PHI + 1)))
        allpts += [[civ(c) * inv_norm for c in v] for v in VERTEX_ORBIT]
    need = IV.of(48 * rho * rho).hi
    for i in range(len(allpts)):
        for j in range(i):
            d = ZERO
            for r in range(3):
                w = allpts[i][r] - allpts[j][r]
                d = d + w * w
            if d.lo <= need:
                return f"{G} t={t}: points not separated"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    paths = [Path(a) for a in args] or sorted(CERT_DIR.glob("*.json"))
    seen = []
    if not paths:
        print("verify.py: FAIL: no certificates", file=sys.stderr)
        return 1
    proved = []
    for path in paths:
        try:
            cert = json.loads(path.read_text())
            err = check_certificate(cert)
        except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError) as e:
            err = f"cannot check {path}: {e!r}"
        if err:
            print(f"verify.py: FAIL: {path.name}: {err}", file=sys.stderr)
            return 1
        print(
            f"{path.name}: {cert['group']} t = {cert['t']}, N = {cert['N']}: exact "
            f"{cert['group']}-symmetric t-design exists (Krawczyk, box 2^-{RHO_LOG2})"
        )
        seen.append((cert["t"], cert["N"]))
        proved.append(f"CLAIM: there is a spherical {cert['t']}-design on S^2 with {cert['N']} points")
    if not args and (len(seen) != len(EXPECTED) or set(seen) != EXPECTED):
        print(f"verify.py: FAIL: proved {sorted(seen)}, claimed {sorted(EXPECTED)}", file=sys.stderr)
        return 1
    print("\n".join(proved))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
