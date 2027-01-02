"""Reviewer's own exact checks for problems/norm_attaining_points (account D, 2027-01-01).

Imports nothing from problems/. Works from the definitions: S a real matrix, F(z) = sum_i (Sz)_i^p (p even),
N(z) = |z|_2^2, C = the unit vectors where F / N^(p/2) is largest. Whole numbers and fractions only; sympy is
used for exact polynomial algebra (real root isolation with rational end points, Groebner bases, gcd).

Sections
  A  n = 2, even p: the set C by my own method (critical directions are the real zeros of one polynomial;
     each value is enclosed by rational interval arithmetic). Reproduces the 15 recorded numbers, and sweeps
     all invertible matrices with entries in -2..2: card(C) <= p < (p-1)^2.
  B  equation (1) of PROOF.md at every rational critical direction, exactly; the variant with S^T S fails.
  C  part (c): the system x_i^(p-1) = L (Gx)_i has exactly (p-1)^n complex solutions with multiplicity
     (no solution at infinity), for n = 2, 3; the variant p = 2 is not finite.
  D  invertibility is needed: a singular 3 x 3 matrix (and a 4 x 4 one with rational data) attains its norm
     l_2 -> l_4 on a whole circle.
  E  the Proposition for rational a = k/m, n = 2: t_i^k = sum_j c_ij t_j^m has finitely many complex
     solutions for all whole c_ij in -2..2; the variant a = 1 is not finite.
  F  the inequality in (4) of PROOF.md by brute force over vectors with entries p + q*sqrt(2), a = sqrt(2),
     3/2, 2, 3; the variants a = 1 and a = 1/2 fail.
  G  Linde's own 2 x 2 example for p = 4 (a maximum that is flat to the fourth order): C = {e_1, -e_1}.
  H  a 5 x 5 matrix I + cJ, p = 4: the exact numbers used in the reviewer's remark on 12 maximizers.

Run:  uv run --no-sync python norm_attaining_points_fable_own.py      (about 1 minute)
Prints the number of checks; exit code 1 if any check fails or a wrong variant is not noticed.
"""

from __future__ import annotations

import itertools
import sys
from fractions import Fraction
from math import comb

import sympy as sp

CHECKS = 0
FAILS: list[str] = []


def ok(cond: bool, what: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(what)


def must_fail(found_violation: bool, what: str) -> None:
    """A deliberately wrong variant: the test must notice it."""
    global CHECKS
    CHECKS += 1
    if not found_violation:
        FAILS.append("wrong variant NOT noticed: " + what)


# ---------------------------------------------------------------- A: n = 2, even p, my own method

T = sp.symbols("t")


def f_poly(rows, weights, p):
    """F(1, t) = sum_i w_i (a_i + b_i t)^p as a sympy Poly over Q."""
    return sp.Poly(sum(sp.Rational(w) * (a + b * T) ** p for (a, b), w in zip(rows, weights)), T, domain="QQ")


def ipow(lo: Fraction, hi: Fraction, k: int) -> tuple[Fraction, Fraction]:
    """[lo, hi]^k for a whole k >= 0."""
    if k % 2 == 1 or lo >= 0:
        return lo**k, hi**k
    if hi <= 0:
        return hi**k, lo**k
    return Fraction(0), max(lo**k, hi**k)


def h_range(rows, weights, p, lo: Fraction, hi: Fraction) -> tuple[Fraction, Fraction]:
    """An enclosure of h(t) = F(1,t) / (1+t^2)^(p/2) for t in [lo, hi]."""
    flo = fhi = Fraction(0)
    for (a, b), w in zip(rows, weights):
        u, v = sorted((a + b * lo, a + b * hi))
        x, y = ipow(u, v, p)
        flo += w * x
        fhi += w * y
    s_lo, s_hi = ipow(lo, hi, 2)
    n_lo, n_hi = (1 + s_lo) ** (p // 2), (1 + s_hi) ** (p // 2)
    return flo / n_hi, fhi / n_lo


def maximizers_2d(rows, p, weights=None, eps=Fraction(1, 10**40)):
    """Directions where F/N^(p/2) is largest. Returns (exact, directions, certainly_not_more_than).

    exact is True when every candidate is a rational direction, so the list is proved complete and exact.
    Otherwise `directions` lists rational ones and the count bound is the number of candidate critical points.
    """
    weights = weights or [1] * len(rows)
    rows = [(Fraction(a), Fraction(b)) for a, b in rows]
    weights = [Fraction(w) for w in weights]
    f = f_poly(rows, weights, p)
    # d/dt of F(1,t) (1+t^2)^(-p/2) has the sign of q(t) = F'(t) (1+t^2) - p t F(t)
    q = f.diff(T) * sp.Poly(1 + T**2, T) - sp.Poly(p * T, T) * f
    cands = []  # (value_lo, value_hi, direction or None)
    inf_val = sum(w * b**p for (a, b), w in zip(rows, weights))  # direction (0, 1)
    cands.append((inf_val, inf_val, (Fraction(0), Fraction(1))))
    if not q.is_zero:
        for (lo, hi), _mult in q.intervals(eps=sp.Rational(eps.numerator, eps.denominator)):
            lo, hi = Fraction(int(lo.p), int(lo.q)), Fraction(int(hi.p), int(hi.q))
            if lo == hi:
                v = h_range(rows, weights, p, lo, hi)
                cands.append((v[0], v[1], (Fraction(1), lo)))
            else:
                v = h_range(rows, weights, p, lo, hi)
                cands.append((v[0], v[1], None))
    else:
        return False, [], None  # F / N^(p/2) is constant: every direction is a maximizer
    best_lo = max(c[0] for c in cands)
    top = [c for c in cands if c[1] >= best_lo]
    exact = all(c[2] is not None and c[0] == c[1] for c in top)
    if exact:
        vmax = max(c[0] for c in top)
        top = [c for c in top if c[0] == vmax]
    return exact, [c[2] for c in top if c[2] is not None], len(top)


def canon(d):
    a, b = d
    den = sp.ilcm(a.denominator, b.denominator)
    a, b = int(a * den), int(b * den)
    g = sp.igcd(a, b)
    a, b = a // g, b // g
    if a < 0 or (a == 0 and b < 0):
        a, b = -a, -b
    return (a, b)


def section_a() -> None:
    recorded = {  # matrix -> number of maximizing unit vectors, as in the folder's claims.toml
        ((1, 0), (0, 1)): 4, ((1, 1), (1, -1)): 4, ((2, 1), (1, 2)): 2, ((2, 0), (0, 1)): 2, ((1, 2), (2, -1)): 4,
    }
    expected_dirs = {
        ((1, 0), (0, 1)): {(0, 1), (1, 0)}, ((1, 1), (1, -1)): {(1, -1), (1, 1)}, ((2, 1), (1, 2)): {(1, 1)},
        ((2, 0), (0, 1)): {(1, 0)}, ((1, 2), (2, -1)): {(1, 2), (2, -1)},
    }
    for s, count in recorded.items():
        for p in (4, 6, 8):
            exact, dirs, bound = maximizers_2d(s, p)
            ok(exact and 2 * len(dirs) == count and {canon(d) for d in dirs} == expected_dirs[s], f"A recorded {s} p={p}")
    # wrong variant: a wrong expected number must be noticed
    exact, dirs, _ = maximizers_2d(((2, 1), (1, 2)), 4)
    must_fail(not (exact and 2 * len(dirs) == 4), "A: [[2,1],[1,2]], p = 4 with 4 points")
    # sweep
    hist: dict[tuple[int, int, bool], int] = {}
    for a, b, c, d in itertools.product(range(-2, 3), repeat=4):
        if a * d == b * c:
            continue
        if (a, b, c, d) > (-a, -b, -c, -d):  # S and -S have the same F
            continue
        for p in (4, 6, 8):
            exact, dirs, bound = maximizers_2d(((a, b), (c, d)), p)
            ok(bound is not None and 1 <= bound and 2 * bound <= p and 2 * bound < (p - 1) ** 2, f"A sweep {(a, b, c, d)} p={p}: {bound}")
            key = (p, 2 * bound, exact)
            hist[key] = hist.get(key, 0) + 1
    print("A: sweep histogram (p, points or upper bound, exact?):", dict(sorted(hist.items())))
    # wrong variant: the bound 'at most 2 points' is false, and the sweep notices it
    must_fail(any(k[1] > 2 and k[2] for k in hist), "A: card(C) <= 2 for all 2 x 2 matrices")


# ---------------------------------------------------------------- B: equation (1)


def section_b() -> None:
    non_normal = 0
    seen_wrong_fail = False
    for a, b, c, d in itertools.product(range(-3, 4), repeat=4):
        det = a * d - b * c
        if det == 0:
            continue
        for p in (4, 6):
            f = f_poly([(Fraction(a), Fraction(b)), (Fraction(c), Fraction(d))], [1, 1], p)
            q = f.diff(T) * sp.Poly(1 + T**2, T) - sp.Poly(p * T, T) * f
            if q.is_zero:
                continue
            for root in sp.roots(q, filter="Q"):
                t = Fraction(int(root.p), int(root.q))
                z = (Fraction(1), t)
                x = (a * z[0] + b * z[1], c * z[0] + d * z[1])  # Sz
                nz = z[0] ** 2 + z[1] ** 2
                fz = x[0] ** p + x[1] ** p
                y = (x[0] ** (p - 1), x[1] ** (p - 1))
                # (1) without normalisation: N(z) y = F(z) S^{-T} z, where S^{-T} z = G S z and G = (S S^T)^{-1}
                sit = (Fraction(d * z[0] - c * z[1], det), Fraction(-b * z[0] + a * z[1], det))  # S^{-T} z
                ok(nz * y[0] == fz * sit[0] and nz * y[1] == fz * sit[1], f"B (1) at {(a, b, c, d)} p={p} t={t}")
                # G x computed directly, as a second route
                ss = ((a * a + b * b, a * c + b * d), (a * c + b * d, c * c + d * d))
                dg = ss[0][0] * ss[1][1] - ss[0][1] * ss[1][0]
                gx = (Fraction(ss[1][1] * x[0] - ss[0][1] * x[1], dg), Fraction(-ss[1][0] * x[0] + ss[0][0] * x[1], dg))
                ok(gx == sit, "B: G S z = S^{-T} z")
                # wrong variant: G' = (S^T S)^{-1}
                st = ((a * a + c * c, a * b + c * d), (a * b + c * d, b * b + d * d))
                dg2 = st[0][0] * st[1][1] - st[0][1] * st[1][0]
                gx2 = (Fraction(st[1][1] * x[0] - st[0][1] * x[1], dg2), Fraction(-st[1][0] * x[0] + st[0][0] * x[1], dg2))
                if not (nz * y[0] == fz * gx2[0] and nz * y[1] == fz * gx2[1]):
                    seen_wrong_fail = True
                if (a * a + b * b, a * c + b * d, c * c + d * d) != (a * a + c * c, a * b + c * d, b * b + d * d):
                    non_normal += 1
    ok(non_normal > 100, "B: enough matrices with S S^T != S^T S were reached")
    must_fail(seen_wrong_fail, "B: (1) with G = (S^T S)^{-1}")
    print(f"B: rational critical directions at matrices with S S^T != S^T S: {non_normal}")


# ---------------------------------------------------------------- C: part (c)


def quotient_dimension(eqs, gens) -> int | None:
    """Number of complex solutions with multiplicity, or None if there are infinitely many."""
    g = sp.groebner(eqs, *gens, order="grevlex", domain="QQ")
    if not g.is_zero_dimensional:
        return None
    leads = [sp.Poly(e, *gens).monoms(order="grevlex")[0] for e in g.exprs]
    bound = max(sum(m) for m in leads) * len(gens)
    count = 0
    for total in range(bound + 1):
        for m in itertools.product(range(total + 1), repeat=len(gens)):
            if sum(m) == total and not any(all(mi >= li for mi, li in zip(m, lead)) for lead in leads):
                count += 1
    return count


def section_c() -> None:
    xs = sp.symbols("x1:4")
    cases2 = [((1, 0), (0, 1)), ((2, 1), (1, 2)), ((1, 2), (0, 1)), ((3, -1), (1, 2)), ((1, 1), (-2, 1))]
    for s in cases2:
        sm = sp.Matrix(s)
        g = (sm * sm.T).inv()
        for p in (4, 6):
            for big_l in (sp.Rational(1), sp.Rational(7, 3)):
                eqs = [xs[i] ** (p - 1) - big_l * sum(g[i, j] * xs[j] for j in range(2)) for i in range(2)]
                dim = quotient_dimension(eqs, xs[:2])
                ok(dim == (p - 1) ** 2, f"C n=2 {s} p={p} L={big_l}: {dim}")
    cases3 = [sp.eye(3), sp.Matrix([[1, 1, 0], [0, 1, 1], [1, 0, 2]]), sp.Matrix([[2, 1, 1], [1, 2, 1], [1, 1, 2]])]
    for sm in cases3:
        g = (sm * sm.T).inv()
        eqs = [xs[i] ** 3 - 2 * sum(g[i, j] * xs[j] for j in range(3)) for i in range(3)]
        dim = quotient_dimension(eqs, xs)
        ok(dim == 27, f"C n=3 p=4: {dim}")
    # the real solutions of one case, counted exactly for n = 2, S = I, p = 4, L = 1: x_i^3 = x_i, 9 real solutions, 8 not 0
    sols = sp.solve([xs[0] ** 3 - xs[0], xs[1] ** 3 - xs[1]], xs[:2], dict=True)
    ok(len(sols) == 9, "C: x^3 = x in two variables has 9 solutions")
    # wrong variant: p = 2. S = diag(1, 2), G = diag(1, 1/4), L = 1: the equations x_i = L (Gx)_i leave the whole line x2 = 0
    sm = sp.diag(1, 2)
    g = (sm * sm.T).inv()
    eqs = [sp.expand(xs[i] - sum(g[i, j] * xs[j] for j in range(2))) for i in range(2)]
    eqs = [e for e in eqs if e != 0]
    must_fail(len(eqs) == 1 and quotient_dimension(eqs, xs[:2]) is None, "C: p = 2 is finite")


# ---------------------------------------------------------------- D: singular matrices


def section_d() -> None:
    z1, z2, z3, z4 = sp.symbols("z1:5")
    r3 = sp.sqrt(3)
    s = sp.Matrix([[1, 0, 0], [sp.Rational(1, 2), r3 / 2, 0], [-sp.Rational(1, 2), r3 / 2, 0]])
    ok(s.det() == 0 and s.rank() == 2, "D: the 3 x 3 matrix has rank 2")
    f = sum(c**4 for c in (s * sp.Matrix([z1, z2, z3])))
    ok(sp.expand(f - sp.Rational(9, 8) * (z1**2 + z2**2) ** 2) == 0, "D: |Sz|_4^4 = (9/8)(z1^2+z2^2)^2")
    # so on the unit sphere |Sz|_4^4 = (9/8)(1 - z3^2)^2 <= 9/8, with equality exactly on the circle z3 = 0.
    # Rational data, 4 x 4 of rank 2: rows (1,1,0,0), (1,-1,0,0), 4^(1/4) (1,0,0,0), 4^(1/4) (0,1,0,0).
    f4 = (z1 + z2) ** 4 + (z1 - z2) ** 4 + 4 * z1**4 + 4 * z2**4
    ok(sp.expand(f4 - 6 * (z1**2 + z2**2) ** 2) == 0, "D: 4 x 4 example")
    # a point check with fractions on the circle: z = (3/5, 4/5, 0) and z = (5/13, 12/13, 0), and off it
    for a, b in ((Fraction(3, 5), Fraction(4, 5)), (Fraction(5, 13), Fraction(12, 13)), (Fraction(1), Fraction(0))):
        ok((a + b) ** 4 + (a - b) ** 4 + 4 * a**4 + 4 * b**4 == 6, "D: value 6 on the circle")
    # wrong variant: change one entry; the identity must fail
    fbad = (z1 + z2) ** 4 + (z1 - z2) ** 4 + 4 * z1**4 + 5 * z2**4
    must_fail(sp.expand(fbad - 6 * (z1**2 + z2**2) ** 2) != 0, "D: a changed weight")
    # invertible neighbours of the 2 x 2 block are finite: (x+y)^4 + (x-y)^4 alone, n = 2
    exact, dirs, bound = maximizers_2d(((1, 1), (1, -1)), 4)
    ok(exact and len(dirs) == 2, "D: the invertible 2 x 2 block has 4 maximizers")


# ---------------------------------------------------------------- E: the Proposition for rational a


def section_e() -> None:
    t1, t2 = sp.symbols("t1 t2")
    finite = 0
    for k, m in ((3, 2), (2, 1), (5, 3), (3, 1)):
        for c11, c12, c21, c22 in itertools.product(range(-2, 3), repeat=4):
            f1 = sp.Poly(t1**k - c11 * t1**m - c12 * t2**m, t1, t2, domain="QQ")
            f2 = sp.Poly(t2**k - c21 * t1**m - c22 * t2**m, t1, t2, domain="QQ")
            g = sp.gcd(f1, f2)
            ok(g.total_degree() == 0, f"E: common curve for a={k}/{m}, c={(c11, c12, c21, c22)}")
            finite += 1
    # exact count with multiplicity in a few cases: k^2 (no solution at infinity)
    for k, m, c in ((3, 2, (1, 1, 1, -1)), (2, 1, (1, 2, 0, 1)), (5, 3, (0, 1, 1, 0))):
        eqs = [t1**k - c[0] * t1**m - c[1] * t2**m, t2**k - c[2] * t1**m - c[3] * t2**m]
        ok(quotient_dimension(eqs, (t1, t2)) == k * k, f"E: Bezout number for a={k}/{m}")
    # wrong variant a = 1 (k = m), c = identity: the two equations vanish identically
    f1 = sp.Poly(t1 - t1, t1, t2, domain="QQ")
    must_fail(f1.is_zero, "E: a = 1 with the identity matrix is finite")
    # wrong variant a = 1, c = [[2, -1], [1, 0]]: t1 = 2 t1 - t2, t2 = t1: the line t1 = t2
    g = sp.gcd(sp.Poly(t1 - (2 * t1 - t2), t1, t2, domain="QQ"), sp.Poly(t2 - t1, t1, t2, domain="QQ"))
    must_fail(g.total_degree() > 0, "E: a = 1 with c = [[2,-1],[1,0]] is finite")
    print(f"E: systems with rational a and n = 2 shown finite: {finite}")


# ---------------------------------------------------------------- F: inequality (4)


class Q2:
    """p + q sqrt(2) with whole p, q: exact order."""

    __slots__ = ("p", "q")

    def __init__(self, p: int, q: int = 0) -> None:
        self.p, self.q = p, q

    def sign(self) -> int:
        p, q = self.p, self.q
        if q == 0:
            return (p > 0) - (p < 0)
        if p == 0:
            return (q > 0) - (q < 0)
        if (p > 0) == (q > 0):
            return 1 if p > 0 else -1
        # opposite signs: compare p^2 with 2 q^2
        big = p * p - 2 * q * q
        s = (big > 0) - (big < 0)
        return s if p > 0 else -s

    def __sub__(self, o: "Q2") -> "Q2":
        return Q2(self.p - o.p, self.q - o.q)

    def times_sqrt2(self) -> "Q2":
        return Q2(2 * self.q, self.p)

    def __eq__(self, o: object) -> bool:
        return isinstance(o, Q2) and self.p == o.p and self.q == o.q

    def __hash__(self) -> int:
        return hash((self.p, self.q))

    def __lt__(self, o: "Q2") -> bool:
        return (self - o).sign() < 0


def min_twice(values) -> bool:
    lowest = min(values)
    return sum(1 for v in values if v == lowest) >= 2


def section_f() -> None:
    # (4): if for every i the least of {a n_i} and {n_j : c_ij != 0} occurs twice, and n != 0, then all n_i >= 0 and H > 0.
    # a = sqrt(2), entries p + q sqrt(2)
    vals = [Q2(p, q) for p in range(-3, 4) for q in range(-2, 3)]
    zero = Q2(0)
    violations = tested = 0
    for n in (1, 2, 3):
        subsets = [js for r in range(1, n + 1) for js in itertools.combinations(range(n), r)]
        for vec in itertools.product(vals, repeat=n):
            if all(v == zero for v in vec):
                continue
            # the rows are independent: the hypothesis holds for some matrix c iff every row has a set of non-zero c_ij that works
            if all(any(min_twice([vec[i].times_sqrt2()] + [vec[j] for j in js]) for js in subsets) for i in range(n)):
                tested += 1
                if not (all(not (v < zero) for v in vec) and any(zero < v for v in vec)):
                    violations += 1
    ok(violations == 0 and tested > 0, f"F: (4) with a = sqrt(2): {violations} violations in {tested} cases")
    print(f"F: a = sqrt(2): {tested} vectors (n <= 3) satisfy the hypothesis of (4) for some c; violations {violations}")

    def rational_run(a: Fraction, nmax: int, rng: int) -> tuple[int, int]:
        viol = test = 0
        for n in range(1, nmax + 1):
            patterns = list(itertools.product((0, 1), repeat=n * n))
            for vec in itertools.product(range(-rng, rng + 1), repeat=n):
                if not any(vec):
                    continue
                for pat in patterns:
                    good = True
                    for i in range(n):
                        terms = [a * vec[i]] + [Fraction(vec[j]) for j in range(n) if pat[i * n + j]]
                        if len(terms) < 2 or not min_twice(terms):
                            good = False
                            break
                    if good:
                        test += 1
                        if min(vec) < 0 or sum(vec) <= 0:
                            viol += 1
        return viol, test

    for a in (Fraction(3, 2), Fraction(2), Fraction(3)):
        viol, test = rational_run(a, 3, 3)
        ok(viol == 0 and test > 0, f"F: (4) with a = {a}: {viol} violations in {test}")
    for a in (Fraction(1), Fraction(1, 2)):
        viol, test = rational_run(a, 2, 3)
        must_fail(viol > 0, f"F: (4) with a = {a}")


# ---------------------------------------------------------------- G: Linde's example, p = 4


def section_g() -> None:
    # S = 2^(-1/4) [[1, 3^(-1/2)], [1, -3^(-1/2)]]. With the second variable scaled, F(x, y) = ((x + y/sqrt3)^4 + (x - y/sqrt3)^4)/2
    x, y = sp.symbols("x y")
    f = sp.expand(((x + y / sp.sqrt(3)) ** 4 + (x - y / sp.sqrt(3)) ** 4) / 2)
    d = sp.expand((x**2 + y**2) ** 2 - f)
    ok(sp.simplify(d - sp.Rational(8, 9) * y**4) == 0, "G: (x^2+y^2)^2 - F = (8/9) y^4")
    # Linde's remark: the coefficient of t^4 is p^2 (p-2) / (12 (p-1)) = 8/9 for p = 4
    ok(Fraction(16 * 2, 12 * 3) == Fraction(8, 9), "G: Linde's coefficient")
    # so C = {e_1, -e_1}: D >= 0 with equality only for y = 0, a zero of order 4 (the Hessian test fails there)


# ---------------------------------------------------------------- H: numbers for the remark on 12 maximizers


def section_h() -> None:
    n, p = 5, 4
    c1 = Fraction(4, 25)

    def f_c(c: Fraction, z: tuple[Fraction, ...]) -> Fraction:
        s = sum(z)
        return sum((zi + c * s) ** p for zi in z)

    def ratio(c: Fraction, z: tuple[Fraction, ...]) -> Fraction:
        return f_c(c, z) / sum(zi * zi for zi in z) ** (p // 2)

    centre = (Fraction(1),) * n
    a_c1 = ratio(c1, centre)
    ok(a_c1 == Fraction(9, 5) ** 4 / 5, "H: value at the centre is (1+5c)^4/5")
    witness = (Fraction(6), Fraction(1), Fraction(1), Fraction(1), Fraction(1))
    best = max(((ratio(c1, (Fraction(k), 1, 1, 1, 1)), k) for k in range(2, 40)))
    print(f"H: c = 4/25: centre {float(a_c1):.6f}; direction (k,1,1,1,1), best k = {best[1]}: {float(best[0]):.6f}")
    ok(ratio(c1, witness) > a_c1, "H: the direction (6,1,1,1,1) beats the centre at c = 4/25")
    ok((1 + 5 * c1) ** 2 > 3, "H: (1+5c)^2 > p - 1 at c = 4/25: the centre is a strict local maximum for c >= 4/25")
    ok(a_c1 > 1, "H: the value at the centre is above 1 = the largest value on sum z_i = 0")
    # beta = (1+5c)^2 >= 10: beta^2/5 - 6 beta/5 - 2 sqrt(beta/5) - 1 > 0; at beta = 10: 20 - 12 - 2 sqrt 2 - 1 > 0 since 7^2 > 8
    ok(7 * 7 > 8, "H: the bracket is positive at beta = 10")
    # a check of the upper bound for F - A used in the remark, at random rational points (not a proof)
    import random

    rnd = random.Random(5)
    for _ in range(300):
        z = tuple(Fraction(rnd.randint(-9, 9)) for _ in range(n))
        if not any(z):
            continue
        c = Fraction(rnd.randint(0, 60), 100)
        nz = sum(zi * zi for zi in z)
        s = sum(z)
        tau = 1 - s * s / (n * nz)  # |w|^2 for the unit vector z / |z|
        beta = (1 + n * c) ** 2
        lhs = ratio(c, z) - beta**2 / n  # F - A
        # F - A <= tau [ -beta^2 (2 - tau)/n + 6 (1 - tau) beta / n + 4 sqrt((1 - tau) beta tau / n) + tau ]; use sqrt(x) <= (1 + x)/2
        root_upper = (1 + (1 - tau) * beta * tau / n) / 2
        rhs = tau * (-(beta**2) * (2 - tau) / n + 6 * (1 - tau) * beta / n + 4 * root_upper + tau)
        ok(lhs <= rhs, "H: the bound for F - A")
    # wrong variant: at c = 1/2 the direction (6,1,1,1,1) does not beat the centre
    must_fail(not (ratio(Fraction(1, 2), witness) > ratio(Fraction(1, 2), centre)), "H: the witness also wins at c = 1/2")


def main() -> int:
    for name, section in (("A", section_a), ("B", section_b), ("C", section_c), ("D", section_d), ("E", section_e), ("F", section_f), ("G", section_g), ("H", section_h)):
        before = CHECKS
        section()
        print(f"section {name}: {CHECKS - before} checks", flush=True)
    print(f"checks: {CHECKS}, failures: {len(FAILS)}")
    for line in FAILS[:20]:
        print("FAIL:", line)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
