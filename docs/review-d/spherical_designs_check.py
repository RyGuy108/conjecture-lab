"""Separate check of the spherical-design certificates (review by account D, 2026-12-22).

Own code: imports nothing from problems/. It only READS the certificate JSON files.
Needs python-flint (Arb ball arithmetic), which is not a project dependency:

    uv run --with python-flint python docs/review-d/spherical_designs_check.py            # all 39 certificates
    uv run --with python-flint python docs/review-d/spherical_designs_check.py FILE ...   # given files
    options: --rho-log2 R (box half-width 2^-R in the stereographic coordinates, default 80)
             --prec P (bits, default 512)   --no-evidence   --quiet

Exit code 0 only if every certificate is proved; 1 if any fails; 2 if python-flint is missing.

A certificate gives a rotation group G (T, O or I), a degree t, k rational points p_i on S^2 as
stereographic images of dyadic (u_i, v_i), and for I the 12 icosahedron vertices V as an extra
orbit. The claim is: near the p_i there are points x_i such that X = union of the orbits G x_i
(and V) is a spherical t-design with exactly N = |G| k (+12) distinct points.

The route here is different from the repository's verify.py on purpose:

  repository verify.py                      this file
  ------------------------------------      --------------------------------------------------
  products g1^b g2^c h^e of invariant       zonal sums U_l(a) = sum_{y in X} P_l(<a, y>) at own
  polynomials, completeness by Molien       points a_1..a_m (Legendre polynomials); completeness
  series (determinant formula) and rank     by the SO(3) character formula for dim H_l^G and a
  modulo a prime                            certified nonsingular Gram matrix per degree
  3k Cartesian unknowns + sphere eqs        2k stereographic unknowns (always on the sphere)
  integer fixed-point intervals             Arb balls (python-flint), Y from Arb's inverse
  group from its own two generators         group from own generators (Rodrigues formula for the
                                            five-fold rotation), orthogonality and det checked

What is proved for each certificate (see METHOD_PROOF.md of the review for the full argument):
 1. G is a finite group of rotations: closed set of |G| exact matrices over Q(sqrt 5), each with
    g g^T = I and det g = 1.
 2. m_l = dim of the G-invariant spherical harmonics of degree l, from the character formula
    m_l = (1/|G|) sum_g chi_l(g), chi_l = sum_{m=-l..l} cos(m theta_g), in exact arithmetic; it
    must agree with the textbook generating function, and sum_{l=1..t} m_l must equal 2k.
 3. For each l <= t with m_l > 0 the Gram matrix K_l = [sum_g P_l(<g a_i, a_j>)]_{i,j<m_l} has a
    determinant ball that excludes 0. Then a G-invariant harmonic of degree l that vanishes at
    a_1..a_{m_l} is zero, so:  F(w) = (U_l(a_j))_{l<=t, j<m_l} = 0  implies  X(w) is a t-design.
 4. Krawczyk test for the square system F: R^{2k} -> R^{2k} on the box of half-width
    r = 2^-R around the certificate's (u, v): |Y F(c)|_a + r sum_b |I - Y F'(B)|_ab < r for
    every row a, all in ball arithmetic (F(c) at the exact rational centre, F' over the box).
 5. The N centre points are pairwise further apart than 8 r (squared distance > 64 r^2); the true
    points move by at most 2 sqrt(2) r, so the true design has N distinct points.
Evidence only (not part of the proof, no symmetry argument used): at the centre points, the
zonal sums U_l(b) over ALL N points at 2l+1 further points b, for every l <= t, are bounded and
printed; they must be far below r. U_{t+1} is printed too (it should not be small).

Floating point is used only for printing. The choice of the points a_j and b is arbitrary
(exact rationals from a fixed integer sequence).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

try:
    from flint import arb, arb_mat, ctx, fmpq
except ImportError:  # pragma: no cover
    sys.stderr.write(
        "spherical_designs_check.py needs python-flint:\n"
        "  uv run --with python-flint python docs/review-d/spherical_designs_check.py\n"
    )
    raise SystemExit(2) from None

REPO = Path(__file__).resolve().parents[2]
ORDER = {"T": 12, "O": 24, "I": 60}
# textbook generating functions of dim H_l^G: (1 + s^e) / ((1 - s^d1)(1 - s^d2))
TEXTBOOK = {"T": (6, 3, 4), "O": (9, 4, 6), "I": (15, 6, 10)}


# ---------------------------------------------------------------- exact numbers a + b sqrt(5)
class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0) -> None:
        self.a, self.b = Fraction(a), Fraction(b)

    @staticmethod
    def of(x) -> Q5:
        return x if isinstance(x, Q5) else Q5(x)

    def __add__(self, o) -> Q5:
        o = Q5.of(o)
        return Q5(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self) -> Q5:
        return Q5(-self.a, -self.b)

    def __sub__(self, o) -> Q5:
        o = Q5.of(o)
        return Q5(self.a - o.a, self.b - o.b)

    def __rsub__(self, o) -> Q5:
        return Q5.of(o) - self

    def __mul__(self, o) -> Q5:
        o = Q5.of(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __eq__(self, o) -> bool:
        o = Q5.of(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self) -> int:
        return hash((self.a, self.b))

    def __repr__(self) -> str:
        return f"({self.a} + {self.b} r5)"


ZERO5, ONE5 = Q5(0), Q5(1)
PHI = Q5(Fraction(1, 2), Fraction(1, 2))
IDENT = ((ONE5, ZERO5, ZERO5), (ZERO5, ONE5, ZERO5), (ZERO5, ZERO5, ONE5))


def mat(rows) -> tuple:
    return tuple(tuple(Q5.of(v) for v in row) for row in rows)


def mmul(a, b) -> tuple:
    return tuple(tuple(a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j] for j in range(3)) for i in range(3))


def mtrans(a) -> tuple:
    return tuple(tuple(a[j][i] for j in range(3)) for i in range(3))


def det3(a) -> Q5:
    return (
        a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
        - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
        + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0])
    )


def rodrigues_fifth_turn() -> tuple:
    """Rotation by 2 pi / 5 about n0 = (0, phi, 1):  c I + (1/2) [n0]_x + ((3 - sqrt 5)/4) n0 n0^T,
    c = cos 72 deg = (sqrt 5 - 1)/4 (sin 72 deg / |n0| = 1/2, (1 - c)/|n0|^2 = (3 - sqrt 5)/4).
    Nothing is assumed about this formula: orthogonality, det and order are checked exactly."""
    n0 = (ZERO5, PHI, ONE5)
    c = Q5(Fraction(-1, 4), Fraction(1, 4))
    w = Q5(Fraction(3, 4), Fraction(-1, 4))
    cross = ((ZERO5, -n0[2], n0[1]), (n0[2], ZERO5, -n0[0]), (-n0[1], n0[0], ZERO5))
    half = Fraction(1, 2)
    return tuple(
        tuple((c if i == j else ZERO5) + half * cross[i][j] + w * n0[i] * n0[j] for j in range(3)) for i in range(3)
    )


HALF_TURN_X = mat(((1, 0, 0), (0, -1, 0), (0, 0, -1)))
CYCLE = mat(((0, 1, 0), (0, 0, 1), (1, 0, 0)))  # (x, y, z) -> (y, z, x)
QUARTER_TURN_X = mat(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
_GROUPS: dict = {}


def build_group(name: str) -> list:
    """All elements of G as exact matrices; raises ValueError unless G is a group of |G| rotations."""
    if name in _GROUPS:
        return _GROUPS[name]
    gens = {
        "T": [HALF_TURN_X, CYCLE],
        "O": [QUARTER_TURN_X, CYCLE],
        "I": [HALF_TURN_X, CYCLE, rodrigues_fifth_turn()],
    }[name]
    elems = {IDENT}
    frontier = [IDENT]
    while frontier:
        nxt = []
        for a in frontier:
            for g in gens:
                c = mmul(a, g)
                if c not in elems:
                    elems.add(c)
                    nxt.append(c)
            if len(elems) > 200:
                raise ValueError("closure did not stop")
        frontier = nxt
    if len(elems) != ORDER[name]:
        raise ValueError(f"group {name}: {len(elems)} elements")
    for g in elems:
        if mmul(g, mtrans(g)) != IDENT or det3(g) != ONE5:
            raise ValueError("a group element is not a rotation")
    for a in elems:
        for b in elems:
            if mmul(a, b) not in elems:
                raise ValueError("not closed")
    if name == "I":
        f = gens[2]
        p = IDENT
        for _ in range(5):
            p = mmul(p, f)
        if p != IDENT or f == IDENT:
            raise ValueError("five-fold generator has the wrong order")
    grp = sorted(elems, key=lambda g: tuple((v.a, v.b) for row in g for v in row))
    _GROUPS[name] = grp
    return grp


def harmonic_dims(grp: list, t: int) -> list[int]:
    """m_l = (1/|G|) sum_g chi_l(g) for l = 0..t, chi_l(g) = sum_{m=-l..l} cos(m theta_g), exactly.
    With c = cos theta = (tr g - 1)/2: chi_0 = 1, chi_1 = 1 + 2c, chi_{l+1} = 2c chi_l - chi_{l-1}."""
    tot = [ZERO5] * (t + 1)
    for g in grp:
        c2 = g[0][0] + g[1][1] + g[2][2] - 1  # 2 cos theta
        prev, cur = ONE5, c2 + 1
        tot[0] = tot[0] + prev
        for ell in range(1, t + 1):
            tot[ell] = tot[ell] + cur
            prev, cur = cur, c2 * cur - prev
    out = []
    for v in tot:
        q = v.a / len(grp)
        if v.b != 0 or q.denominator != 1 or q < 0:
            raise ValueError("character sum is not a multiple of |G|")
        out.append(int(q))
    return out


def textbook_dims(name: str, t: int) -> list[int]:
    e, d1, d2 = TEXTBOOK[name]
    ser = [0] * (t + 1)
    for a in range(0, t + 1, d1):
        for b in range(0, t + 1 - a, d2):
            ser[a + b] += 1
            if a + b + e <= t:
                ser[a + b + e] += 1
    return ser


# ---------------------------------------------------------------- points
def sphere_point(u: Fraction, v: Fraction) -> tuple:
    d = 1 + u * u + v * v
    return (2 * u / d, 2 * v / d, (1 - u * u - v * v) / d)


def own_points(count: int, seed: int) -> list[tuple]:
    """count rational points on S^2 from a fixed integer sequence (any points would do)."""
    out, x = [], seed
    while len(out) < count:
        x = (x * 1103515245 + 12345) % (1 << 31)
        a = (x >> 8) % 4001
        x = (x * 1103515245 + 12345) % (1 << 31)
        b = (x >> 8) % 4001
        u, v = Fraction(a - 2000, 1009), Fraction(b - 2000, 1013)
        out.append(sphere_point(u, v))
    return out


def to_arb(x) -> arb:
    """ball containing the exact number x (int, Fraction or Q5)."""
    if isinstance(x, Q5):
        r = arb(fmpq(x.a.numerator, x.a.denominator))
        if x.b != 0:
            r = r + arb(fmpq(x.b.numerator, x.b.denominator)) * arb(5).sqrt()
        return r
    x = Fraction(x)
    return arb(fmpq(x.numerator, x.denominator))


def apply_exact(g, p) -> tuple:
    return tuple(g[i][0] * p[0] + g[i][1] * p[1] + g[i][2] * p[2] for i in range(3))


def vertex_orbit(grp: list) -> list[tuple]:
    """The orbit of (0, phi, 1) as exact vectors; 12 vectors of squared length phi + 2."""
    n0 = (ZERO5, PHI, ONE5)
    orb = {apply_exact(g, n0) for g in grp}
    if len(orb) != 12:
        raise ValueError("vertex orbit does not have 12 points")
    norm2 = PHI + 2
    for v in orb:
        if v[0] * v[0] + v[1] * v[1] + v[2] * v[2] != norm2:
            raise ValueError("vertex of the wrong length")
        if tuple(-c for c in v) not in orb:
            raise ValueError("vertex orbit not antipodal")
    return sorted(orb, key=lambda v: tuple((c.a, c.b) for c in v))


def legendre_upto(s: arb, top: int) -> list:
    """[P_0(s), ..., P_top(s)] by (l+1) P_{l+1} = (2l+1) s P_l - l P_{l-1}."""
    out = [arb(1), s]
    for ell in range(1, top):
        out.append(((2 * ell + 1) * s * out[ell] - ell * out[ell - 1]) / (ell + 1))
    return out[: top + 1]


def dot3(a, b) -> arb:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


# ---------------------------------------------------------------- the check
def parse_group(label) -> str | None:
    if label in ORDER:
        return label
    if isinstance(label, str) and label.startswith("T (chiral tetrahedral rotation group, order 12)"):
        return "T"  # the wording of the first problem's certificates
    return None


def check_certificate(cert: dict, rho_log2: int = 80, evidence: bool = True) -> tuple[str | None, dict]:
    """Returns (error or None, info)."""
    info: dict = {}
    if not isinstance(cert, dict):
        return "certificate is not an object", info
    name = parse_group(cert.get("group"))
    if name is None:
        return f"unknown group {cert.get('group')!r}", info
    for key in ("t", "k", "N", "den_log2"):
        if type(cert.get(key)) is not int:
            return f"{key} must be an integer", info
    t, k, n_pts, den_log2 = cert["t"], cert["k"], cert["N"], cert["den_log2"]
    uv_num = cert.get("uv_num")
    if t < 1 or k < 1 or den_log2 < 0:
        return "t, k, den_log2 out of range", info
    if type(uv_num) is not list or any(type(v) is not int for v in uv_num):
        return "uv_num must be a list of integers (exact dyadic coordinates)", info
    if len(uv_num) != 2 * k:
        return f"need {2 * k} stereographic coordinates, got {len(uv_num)}", info
    extra = 0
    if name == "I":
        if cert.get("vertex_orbit") != 12 or type(cert.get("vertex_orbit")) is not int:
            return "I certificates must name the 12-point vertex orbit", info
        extra = 12
    elif "vertex_orbit" in cert:
        return "vertex orbit only allowed for I", info
    grp = build_group(name)
    order = len(grp)
    if n_pts != order * k + extra:
        return f"N = {n_pts} is not |G| k + {extra} = {order * k + extra}", info

    # step 2: dimensions
    m = harmonic_dims(grp, t + 1)
    if m != textbook_dims(name, t + 1):
        return "character formula and textbook generating function disagree", info
    n = sum(m[1 : t + 1])
    info["m_next"] = m[t + 1]
    if n != 2 * k:
        return f"{name} t={t}: {n} invariant harmonics of degree 1..t, need 2k = {2 * k} (not a square system)", info
    big_m = max(m[1 : t + 1])

    # own points a_j and their orbits, as balls
    aux = own_points(big_m, seed=20261222 + order)
    ga = [[tuple(to_arb(c) for c in apply_exact(g, a)) for g in grp] for a in aux]
    aux_b = [tuple(to_arb(c) for c in a) for a in aux]

    # step 3: Gram matrices
    gram = [[[arb(0)] * big_m for _ in range(big_m)] for _ in range(t + 1)]
    for i in range(big_m):
        for j in range(big_m):
            top = max((ell for ell in range(1, t + 1) if m[ell] > max(i, j)), default=0)
            if not top:
                continue
            for gai in ga[i]:
                pl = legendre_upto(dot3(gai, aux_b[j]), top)
                for ell in range(1, top + 1):
                    if m[ell] > max(i, j):
                        gram[ell][i][j] = gram[ell][i][j] + pl[ell]
    worst_det = None
    for ell in range(1, t + 1):
        if m[ell] == 0:
            continue
        km = arb_mat(m[ell], m[ell], [gram[ell][i][j] for i in range(m[ell]) for j in range(m[ell])])
        d = km.det()
        if not (d.abs_lower() > 0):
            return f"{name} t={t}: Gram matrix of degree {ell} not certified nonsingular", info
        size = float(d.abs_lower().log()) / 0.6931471805599453
        worst_det = size if worst_det is None else min(worst_det, size)
    info["min_log2_det"] = worst_det

    # centre points, exact, on the sphere
    den = 1 << den_log2
    uv = [Fraction(v, den) for v in uv_num]
    pts = [sphere_point(uv[2 * i], uv[2 * i + 1]) for i in range(k)]
    if any(p[0] * p[0] + p[1] * p[1] + p[2] * p[2] != 1 for p in pts):
        return "a centre point is not on the sphere", info

    # rows of the system: (l, j) for l = 1..t, j < m_l
    row_of = [[-1] * (t + 1) for _ in range(big_m)]
    r_idx = 0
    for ell in range(1, t + 1):
        for j in range(m[ell]):
            row_of[j][ell] = r_idx
            r_idx += 1
    top_of = [max((ell for ell in range(1, t + 1) if row_of[j][ell] >= 0), default=0) for j in range(big_m)]
    rad = arb(0, (1, -rho_log2))  # the ball [-r, r], r = 2^-rho_log2
    r_exact = arb((1, -rho_log2))
    zero = arb(0)
    unit_ball = arb(0, 1)  # the ball [-1, 1]
    fc = [zero] * n
    jac = [[zero] * n for _ in range(n)]
    verts = []
    if extra:
        inv_norm = 1 / to_arb(PHI + 2).sqrt()
        verts = [tuple(to_arb(c) * inv_norm for c in v) for v in vertex_orbit(grp)]
        for j in range(big_m):
            for v in verts:
                pl = legendre_upto(dot3(aux_b[j], v), top_of[j])
                for ell in range(1, top_of[j] + 1):
                    if row_of[j][ell] >= 0:
                        fc[row_of[j][ell]] = fc[row_of[j][ell]] + pl[ell]
    for i in range(k):
        xc = tuple(to_arb(c) for c in pts[i])
        u = to_arb(uv[2 * i]) + rad
        v = to_arb(uv[2 * i + 1]) + rad
        d = 1 + u * u + v * v
        d2 = d * d
        xb = (2 * u / d, 2 * v / d, 2 / d - 1)
        xu = ((2 * d - 4 * u * u) / d2, -4 * u * v / d2, -4 * u / d2)
        xv = (-4 * u * v / d2, (2 * d - 4 * v * v) / d2, -4 * v / d2)
        cu, cv = 2 * i, 2 * i + 1
        for j in range(big_m):
            top = top_of[j]
            if not top:
                continue
            rows = row_of[j]
            for gaj in ga[j]:
                # F at the exact centre c, and P_l'(s_c) for the Jacobian.  s_c = <g a, x(c)> is the
                # inner product of two unit vectors (exact data), so the true s_c lies in [-1, 1].
                s = dot3(gaj, xc)
                # delta >= |s(w) - s_c| for every w in the box (ball subtraction, then upper bound)
                delta = (dot3(gaj, xb) - s).abs_upper()
                du, dv = dot3(gaj, xu), dot3(gaj, xv)  # <g a, x_u>, <g a, x_v> over the box
                pm, p = arb(1), s
                dpm, dp = zero, arb(1)
                if rows[1] >= 0:
                    fc[rows[1]] = fc[rows[1]] + p
                    jr = jac[rows[1]]
                    jr[cu] = jr[cu] + du  # P_1' = 1
                    jr[cv] = jr[cv] + dv
                for ell in range(1, top):
                    pn = ((2 * ell + 1) * s * p - ell * pm) / (ell + 1)
                    dpn = dpm + (2 * ell + 1) * p
                    pm, p, dpm, dp = p, pn, dp, dpn
                    rr = rows[ell + 1]
                    if rr >= 0:
                        fc[rr] = fc[rr] + p
                        # mean value form over the box: for w in the box, s(w) and s_c are in [-1, 1] and
                        # |P_L''| <= P_L''(1) = (L-1) L (L+1) (L+2) / 8 there (L = ell + 1), so
                        # P_L'(s(w)) is in P_L'(s_c) + [-1, 1] * delta * P_L''(1).
                        big_l = ell + 1
                        bound2 = fmpq((big_l - 1) * big_l * (big_l + 1) * (big_l + 2), 8)
                        dbox = dp + unit_ball * (delta * bound2)
                        jr = jac[rr]
                        jr[cu] = jr[cu] + dbox * du
                        jr[cv] = jr[cv] + dbox * dv

    # step 4: Krawczyk
    jb = arb_mat(n, n, [jac[a][b] for a in range(n) for b in range(n)])
    try:
        y = jb.mid().inv().mid()  # exact matrix of midpoints: any Y is allowed
    except ZeroDivisionError:
        return f"{name} t={t}: midpoint Jacobian numerically singular", info
    resid = arb_mat(n, n, [1 if a == b else 0 for a in range(n) for b in range(n)]) - y * jb
    z = y * arb_mat(n, 1, fc)
    worst = None
    for a in range(n):
        row_sum = zero
        for b in range(n):
            row_sum = row_sum + resid[a, b].abs_upper()
        bound = z[a, 0].abs_upper() + r_exact * row_sum
        if not (bound < r_exact):
            return f"{name} t={t}: Krawczyk test fails in row {a} (bound / r about {float(bound / r_exact):.3g})", info
        ratio = float((bound / r_exact).abs_upper())
        worst = ratio if worst is None else max(worst, ratio)
    info["krawczyk_worst_ratio"] = worst
    info["max_abs_F_centre_log2"] = max(
        (float(f.abs_upper().log()) / 0.6931471805599453 if f.abs_upper() > 0 else float("-inf")) for f in fc
    )

    # step 5: distinct points (all pairs), at reduced precision (still rigorous balls)
    saved = ctx.prec
    ctx.prec = 128
    try:
        allpts = [tuple(to_arb(c) for c in apply_exact(g, p)) for p in pts for g in grp]
        if extra:
            inv_norm = 1 / to_arb(PHI + 2).sqrt()
            allpts += [tuple(to_arb(c) * inv_norm for c in v) for v in vertex_orbit(grp)]
        if len(allpts) != n_pts:
            return "point count", info
        need = 64 * r_exact * r_exact
        best = None
        for a in range(len(allpts)):
            xa, ya, za = allpts[a]
            for b in range(a):
                xb_, yb_, zb_ = allpts[b]
                dx, dy, dz = xa - xb_, ya - yb_, za - zb_
                d2_ = dx * dx + dy * dy + dz * dz
                if not (d2_ > need):
                    return f"{name} t={t}: points {b} and {a} are not separated", info
                if best is None or d2_ < best:
                    best = d2_
        # printing only: lower bound of the smallest centre distance, rounded DOWN to 4 decimals
        info["min_distance"] = int(float(best.abs_lower().sqrt()) * 10000 - 1e-9) / 10000 if best is not None else None
    finally:
        ctx.prec = saved

    # evidence only: zonal sums over all N centre points at further points b, no symmetry used
    if evidence:
        allc = [tuple(to_arb(c) for c in apply_exact(g, p)) for p in pts for g in grp] + verts
        test = [tuple(to_arb(c) for c in b) for b in own_points(2 * t + 3, seed=7 + order)]
        worst_in, next_deg = zero, zero
        for q, b in enumerate(test):
            lo = (q + 1) // 2  # this point is used for degrees l with 2l + 1 > q
            sums = [zero] * (t + 2)
            for y_ in allc:
                pl = legendre_upto(dot3(b, y_), t + 1)
                for ell in range(max(lo, 1), t + 2):
                    sums[ell] = sums[ell] + pl[ell]
            for ell in range(max(lo, 1), t + 1):
                w = sums[ell].abs_upper()
                if w > worst_in:
                    worst_in = w
            w = sums[t + 1].abs_upper()
            if w > next_deg:
                next_deg = w
        info["evidence_max_zonal_sum_log2"] = (
            float(worst_in.log()) / 0.6931471805599453 if worst_in > 0 else float("-inf")
        )
        info["evidence_next_degree_max"] = float(next_deg)
    return None, info


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--rho-log2", type=int, default=80)
    ap.add_argument("--prec", type=int, default=512)
    ap.add_argument("--no-evidence", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    ctx.prec = args.prec
    paths = [Path(p) for p in args.paths] or sorted(REPO.glob("problems/*spherical_designs*/certificates/*.json"))
    if not paths:
        print("spherical_designs_check.py: FAIL: no certificates", file=sys.stderr)
        return 1
    failed = 0
    for path in paths:
        t0 = time.time()
        try:
            cert = json.loads(path.read_text())
            err, info = check_certificate(cert, args.rho_log2, not args.no_evidence)
        except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError, AttributeError) as e:
            err, info = f"cannot check: {e!r}", {}
        dt = time.time() - t0
        label = "/".join(path.parts[-3:]) if len(path.parts) >= 3 else str(path)
        if err:
            failed += 1
            print(f"FAIL {label}: {err} [{dt:.1f} s]", flush=True)
            continue
        if args.quiet:
            continue
        ev = ""
        if "evidence_max_zonal_sum_log2" in info:
            ev = (
                f"; evidence: all zonal sums l<=t at the centre <= 2^{info['evidence_max_zonal_sum_log2']:.0f},"
                f" degree t+1 up to {info['evidence_next_degree_max']:.3g}"
            )
        print(
            f"PROVED {label}: {parse_group(cert['group'])} t={cert['t']} N={cert['N']} k={cert['k']}"
            f" (box 2^-{args.rho_log2} in (u,v); Krawczyk bound/r <= {info['krawczyk_worst_ratio']:.3g};"
            f" |F(c)| <= 2^{info['max_abs_F_centre_log2']:.0f}; min log2|det K_l| = {info['min_log2_det']:.0f};"
            f" m_(t+1) = {info['m_next']}; min distance >= {info['min_distance']:.4f}{ev}) [{dt:.1f} s]",
            flush=True,
        )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
