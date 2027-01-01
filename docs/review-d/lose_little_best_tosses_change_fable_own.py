"""Reviewer's program for the CHANGED sentences of problems/lose_little_best_tosses/PROOF.md (review of a change).

Imports nothing from problems/. Exact arithmetic (fractions, whole numbers, numbers x + y sqrt(D) with rational
x, y; sympy only for exact polynomials and exact root counts). Prints a count of checks; exit code 1 on failure.

 part 1  Formula (1) of the proof against the game itself (f(n) summed over all pairs of numbers of heads).
 part 2  Lemma 3 with the corrected F_2 = -qh/4 + v xi.  Phi is computed from the game (ties Z_n as sums of
         binomial probabilities) and, a second way, from Legendre polynomials; then
         |Phi - (t F_1 + t^2 F_2 + t^3 F_3)| <= 25 t^4 is tested at exact points with t <= 1/100, |a| <= 1/2.
         Wrong variant (must fail): the old print F_2 = -qh/4 + v X with X = p + q.
 part 3  The coefficients of t, t^2, t^3 of Phi_0 (formula (12)) as polynomials in q and a, by exact series.
 part 4  The definition of n_0(j).  On the line p = q + d, d = 1/(2(n+j)-1) (the source's L_{n+j-1}), the
         polynomial f(k+1) - f(k), k = n + 2j - 1, has exactly one zero q_{n,j} with 0 < q and p + q < 1 (none
         for n = 1, where the zero is q = 0), it is positive to the left of it, and so
         "q_{n,j} < q_j" is the same as "f(k+1) < f(k) at q = q_j".  Both sides are computed exactly.
         The line as printed in the source's definition, L_{n+j+1}, does not meet the curve at all for j = 1, 2
         (wrong variant: it must give no zero).
 part 5  Small j: f(k+1) >= f(k) at n = 15, 30, 47 for j = 2, 3, 4, exact in x + y sqrt(j(j+1)).
 part 6  (only with a path to the arXiv TeX source as argument) the numbers "Theorem 13" and "Lemma 8", and the
         two places L_{n+j+1} / L_{n+j-1}.
"""

import sys
from fractions import Fraction as Fr
from math import comb, isqrt

import sympy as sp

CHECKS = 0
FAIL = []


def ok(cond: bool, what: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAIL.append(what)
        if len(FAIL) <= 20:
            print("FAIL:", what)


# ---------------------------------------------------------------- the game, from its definition
def pmf(n: int, x: Fr) -> list:
    return [comb(n, i) * x**i * (1 - x) ** (n - i) for i in range(n + 1)]


def f_direct(n: int, q: Fr, p: Fr) -> Fr:
    """Alice (q) has strictly more heads than Bob (p) after n tosses each."""
    pa, pb = pmf(n, q), pmf(n, p)
    return sum(pa[i] * pb[j] for i in range(n + 1) for j in range(i))


def ties(n: int, q: Fr, p: Fr) -> Fr:
    pa, pb = pmf(n, q), pmf(n, p)
    return sum(pa[i] * pb[i] for i in range(n + 1))


def lead_one(n: int, q: Fr, p: Fr) -> Fr:
    pa, pb = pmf(n, q), pmf(n, p)
    return sum(pa[i + 1] * pb[i] for i in range(n))


def part1() -> None:
    for q, p in [(Fr(1, 5), Fr(1, 3)), (Fr(1, 3), Fr(1, 2)), (Fr(2, 5), Fr(7, 10)), (Fr(1, 10), Fr(3, 20))]:
        for n in range(0, 9):
            lhs = f_direct(n + 1, q, p) - f_direct(n, q, p)
            rhs = q * (1 - p) * ties(n, q, p) - p * (1 - q) * lead_one(n, q, p)
            ok(lhs == rhs, f"(1) at q={q}, p={p}, n={n}")
            d = p - q
            ok(2 * lhs == (1 - d) * ties(n, q, p) - ties(n + 1, q, p), f"(3) at q={q}, p={p}, n={n}")


# ---------------------------------------------------------------- part 2
def z_scaled(n: int, qn: int, pn: int, den: int) -> int:
    """Z_n * den^(2n) for q = qn/den, p = pn/den."""
    x = pn * qn
    y = (den - pn) * (den - qn)
    return sum(comb(n, r) ** 2 * x**r * y ** (n - r) for r in range(n + 1))


def legendre_with_derivative(n: int, c: Fr):
    """P_n(c), P_(n+1)(c), P_n'(c) by Bonnet's recurrence and its derivative."""
    p0, p1 = Fr(1), c
    d0, d1 = Fr(0), Fr(1)
    if n == 0:
        return p0, p1, d0
    for k in range(1, n):
        p0, p1 = p1, ((2 * k + 1) * c * p1 - k * p0) / (k + 1)
        d0, d1 = d1, ((2 * k + 1) * (p0 + c * d1) - k * d0) / (k + 1)
    pn1 = ((2 * n + 1) * c * p1 - n * p0) / (n + 1)
    return p1, pn1, d1


def part2() -> dict:
    st = {"points": 0, "worst": Fr(0), "old_print_fails": 0}
    for q in [Fr(1, 10), Fr(1, 5), Fr(1, 3), Fr(2, 5), Fr(9, 20)]:
        v = q * (1 - q)
        h = 1 - 2 * q
        for tinv in (100, 160, 300):
            t = Fr(1, tinv)
            d = v * t
            p = q + d
            ok(p + q < 1, "p + q < 1")
            den = (q.denominator * p.denominator)
            qn, pn = int(q * den), int(p * den)
            w = 1 - p - q
            m = w + 2 * p * q
            c = m / w
            big_x = p + q
            n_lo = int(Fr(1, 2) / d - Fr(1, 2) - Fr(1, 2) / v) - 1
            n_hi = int(Fr(1, 2) / d - Fr(1, 2) + Fr(1, 2) / v) + 1
            cand = [n for n in range(max(1, n_lo), n_hi + 1) if abs(v * (n + Fr(1, 2) - 1 / (2 * d))) <= Fr(1, 2)]
            for n in sorted(set([cand[0], cand[len(cand) // 3], cand[len(cand) // 2], cand[-1]])):
                nu = n + Fr(1, 2)
                a = v * (nu - 1 / (2 * d))
                ok(abs(a) <= Fr(1, 2) and nu * d == Fr(1, 2) + a * t, "a belongs to n")
                # Phi from the game: (n+1) ((1-d) - Z_(n+1)/Z_n)
                zn = Fr(z_scaled(n, qn, pn, den), den ** (2 * n))
                zn1 = Fr(z_scaled(n + 1, qn, pn, den), den ** (2 * n + 2))
                phi_game = (n + 1) * ((1 - d) - zn1 / zn)
                # Phi from its definition with g: (nu + 1/2)(1-d) - w (nu c + s g), s g = c/2 + s^2 P_n'/P_n
                pl, pl1, dl = legendre_with_derivative(n, c)
                sg = c / 2 + (c * c - 1) * dl / pl
                phi_def = (nu + Fr(1, 2)) * (1 - d) - w * (nu * c + sg)
                ok(phi_game == phi_def, f"Phi two ways, q={q}, t={t}, n={n}")
                ok(zn == w**n * pl and zn1 == w ** (n + 1) * pl1, "(6)")
                xi = a - (Fr(1, 4) - v)
                f1 = -xi
                f2 = -q * h / 4 + v * xi
                kk = Fr(1, 8) * (Fr(3, 2) - 8 * v + 10 * v * v - h * (1 - 3 * v))
                f3 = kk + (h * h / 4) * (2 * xi * xi - xi)
                err = abs(phi_game - (t * f1 + t**2 * f2 + t**3 * f3))
                ok(err <= 25 * t**4, f"Lemma 3 bound, q={q}, t={t}, n={n}: {float(err / t**4):.3f} t^4")
                st["worst"] = max(st["worst"], err / t**4)
                st["points"] += 1
                f2_old = -q * h / 4 + v * big_x
                if abs(phi_game - (t * f1 + t**2 * f2_old + t**3 * f3)) > 25 * t**4:
                    st["old_print_fails"] += 1
    return st


# ---------------------------------------------------------------- part 3
def part3() -> None:
    q, a, t = sp.symbols("q a t")
    v = q * (1 - q)
    h = 1 - 2 * q
    rr = sp.sqrt(1 + h * t - v * t**2)
    bb = 1 / (2 + h * t + 2 * rr)
    w = h - v * t
    m = 1 - 2 * v - v * h * t
    phi0 = ((1 - v * t) / 2 - (sp.Rational(1, 2) + a * t) * (1 - t * bb)
            + w**2 * t / (8 * (1 + 2 * a * t) * rr)
            + m * w**2 * t**2 / (8 * (1 + 2 * a * t) ** 2 * rr**2)
            + (16 * m**2 + 9 * w**2) * w**2 * t**3 / (128 * (1 + 2 * a * t) ** 3 * rr**3))
    ser = sp.Poly(sp.expand(sp.series(phi0, t, 0, 4).removeO()), t)  # coefficients collected by power of t


    def co(i):
        return ser.coeff_monomial(t**i)

    xi = a - (sp.Rational(1, 4) - v)
    f1 = -xi
    f2 = -q * h / 4 + v * xi
    kk = sp.Rational(1, 8) * (sp.Rational(3, 2) - 8 * v + 10 * v**2 - h * (1 - 3 * v))
    f3 = kk + (h**2 / 4) * (2 * xi**2 - xi)
    ok(sp.expand(co(0)) == 0, "coefficient of t^0 is 0")
    ok(sp.expand(co(1) - f1) == 0, "coefficient of t is F_1")
    ok(sp.expand(co(2) - f2) == 0, "coefficient of t^2 is F_2 = -qh/4 + v xi")
    ok(sp.expand(co(3) - f3) == 0, "coefficient of t^3 is F_3")
    # wrong variant: v X, X = p + q = 2q + v t, whose value at t = 0 is 2q
    ok(sp.expand(co(2) - (-q * h / 4 + v * 2 * q)) != 0, "old print of F_2 must differ")


# ---------------------------------------------------------------- part 4
class Qs:
    """x + y sqrt(D), x, y rational, D a fixed whole number that is not a square."""

    __slots__ = ("x", "y", "dd")

    def __init__(self, x, y, dd):
        self.x, self.y, self.dd = Fr(x), Fr(y), dd

    def __add__(self, o):
        o = o if isinstance(o, Qs) else Qs(o, 0, self.dd)
        return Qs(self.x + o.x, self.y + o.y, self.dd)

    __radd__ = __add__

    def __neg__(self):
        return Qs(-self.x, -self.y, self.dd)

    def __sub__(self, o):
        return self + (-o if isinstance(o, Qs) else Qs(-Fr(o), 0, self.dd))

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        o = o if isinstance(o, Qs) else Qs(o, 0, self.dd)
        return Qs(self.x * o.x + self.y * o.y * self.dd, self.x * o.y + self.y * o.x, self.dd)

    __rmul__ = __mul__

    def sign(self) -> int:
        x, y, dd = self.x, self.y, self.dd
        sx = (x > 0) - (x < 0)
        sy = (y > 0) - (y < 0)
        if sy == 0:
            return sx
        if sx == 0:
            return sy
        if sx == sy:
            return sx
        # opposite signs: compare x^2 with y^2 D
        cmp = (x * x > y * y * dd) - (x * x < y * y * dd)
        return sx * cmp


def q_inf(j: int) -> Qs:
    """q_j = (1 - sqrt(j/(j+1)))/2 = 1/2 - sqrt(j(j+1))/(2(j+1))"""
    dd = j * (j + 1)
    ok(isqrt(dd) ** 2 != dd, "j(j+1) is not a square")
    return Qs(Fr(1, 2), Fr(-1, 2 * (j + 1)), dd)


def diff_sign_at(k: int, qv, pv) -> int:
    """sign of f(k+1) - f(k) = q(1-p) Z_k - p(1-q) E_k at a point of Q(sqrt D), sums over numbers of heads"""
    one_q, one_p = 1 - qv, 1 - pv
    pw = lambda base, e: _pow(base, e)  # noqa: E731
    qpow = [pw(qv, i) for i in range(k + 2)]
    ppow = [pw(pv, i) for i in range(k + 2)]
    oqpow = [pw(one_q, i) for i in range(k + 2)]
    oppow = [pw(one_p, i) for i in range(k + 2)]
    pa = [comb(k, i) * qpow[i] * oqpow[k - i] for i in range(k + 1)]
    pb = [comb(k, i) * ppow[i] * oppow[k - i] for i in range(k + 1)]
    z = pa[0] * pb[0]
    for i in range(1, k + 1):
        z = z + pa[i] * pb[i]
    e = pa[1] * pb[0]
    for i in range(1, k):
        e = e + pa[i + 1] * pb[i]
    val = qv * one_p * z - pv * one_q * e
    return val.sign() if isinstance(val, Qs) else (val > 0) - (val < 0)


def _pow(base, e: int):
    r = base * 0 + 1 if isinstance(base, Qs) else Fr(1)
    for _ in range(e):
        r = r * base
    return r


def diff_poly(k: int, d: Fr) -> sp.Poly:
    """(f(k+1) - f(k))/q on the line p = q + d, as a polynomial in q with rational coefficients"""
    x = sp.symbols("x")
    dq = sp.Rational(d.numerator, d.denominator)
    p = x + dq
    z = sum(sp.binomial(k, r) ** 2 * (p * x) ** r * ((1 - p) * (1 - x)) ** (k - r) for r in range(k + 1))
    e_over_q = sum(sp.binomial(k, r + 1) * sp.binomial(k, r) * x**r * (1 - x) ** (k - r - 1) * p**r
                   * (1 - p) ** (k - r) for r in range(k))
    return sp.Poly(sp.expand((1 - p) * z - p * (1 - x) * e_over_q), x, domain="QQ")


def roots_inside(poly: sp.Poly, right: Fr) -> int:
    """number of different zeros in the open interval (0, right)"""
    x = poly.gens[0]
    sq = sp.Poly(poly.sqf_part(), x, domain="QQ")
    hi = sp.Rational(right.numerator, right.denominator)
    cnt = sq.count_roots(0, hi)
    if sq.eval(0) == 0:
        cnt -= 1
    if sq.eval(hi) == 0:
        cnt -= 1
    return cnt


def part4(jn: dict) -> dict:
    st = {"lines": 0, "left_of_limit": 0, "right_of_limit": 0, "printed_line_zeros": 0, "printed_lines": 0}
    x = sp.symbols("x")
    for j, nmax in jn.items():
        qj = q_inf(j)
        for n in range(1, nmax + 1):
            k = n + 2 * j - 1
            d = Fr(1, 2 * (n + j) - 1)
            right = (1 - d) / 2  # p + q = 1 on the line
            poly = diff_poly(k, d)
            cnt = roots_inside(poly, right)
            st["lines"] += 1
            # the point (q_j, q_j + d) lies in p + q < 1
            ok((1 - d - 2 * qj).sign() > 0, f"point inside, j={j}, n={n}")
            sgn_direct = diff_sign_at(k, qj, qj + d)
            # the polynomial agrees with the sums at a rational test point
            qt = Fr(1, 7)
            if 2 * qt + d < 1:
                val = poly.eval(sp.Rational(1, 7))
                ok(int(sp.sign(val)) == diff_sign_at(k, qt, qt + d), "polynomial against the sums")
            if n == 1:
                ok(poly.eval(0) == 0 and cnt == 0, f"n = 1: the zero is q = 0 and no other, j={j}")
                ok(sgn_direct < 0, f"n = 1: f(k+1) < f(k) at q_j, j={j}")
                st["left_of_limit"] += 1
                continue
            ok(cnt == 1, f"exactly one zero on the line, j={j}, n={n} (found {cnt})")
            ok(poly.eval(0) > 0, f"positive at q = 0, j={j}, n={n}")
            if cnt != 1:
                continue
            # bisection for the zero; stop when its interval lies on one side of q_j
            lo, hi = Fr(0), right
            side = 0
            for _ in range(400):
                # is q_j outside [lo, hi]?
                if (qj - hi).sign() > 0:
                    side = -1  # zero < q_j
                    break
                if (qj - lo).sign() < 0:
                    side = 1  # zero > q_j
                    break
                mid = (lo + hi) / 2
                vm = poly.eval(sp.Rational(mid.numerator, mid.denominator))
                if vm > 0:
                    lo = mid
                elif vm < 0:
                    hi = mid
                else:
                    lo = hi = mid
            ok(side != 0, f"zero separated from q_j, j={j}, n={n}")
            # the claim of PROOF.md: q_{n,j} < q_j  <=>  f(k+1) < f(k) at q_j
            ok((side == -1) == (sgn_direct < 0), f"equivalence, j={j}, n={n}")
            ok(sgn_direct != 0, "no equality at q_j")
            st["left_of_limit" if side == -1 else "right_of_limit"] += 1
        # wrong variant: the line as the source's definition prints it, L_{n+j+1}
        if j <= 2:
            for n in range(1, min(nmax, 8) + 1):
                k = n + 2 * j - 1
                d2 = Fr(1, 2 * (n + j + 1) + 1)
                st["printed_lines"] += 1
                st["printed_line_zeros"] += roots_inside(diff_poly(k, d2), (1 - d2) / 2)
    return st


# ---------------------------------------------------------------- part 5
def part5() -> None:
    for j, n in ((2, 15), (3, 30), (4, 47)):
        qj = q_inf(j)
        k = n + 2 * j - 1
        d = Fr(1, 2 * (n + j) - 1)
        ok(diff_sign_at(k, qj, qj + d) >= 0, f"f(k+1) >= f(k) at n = {n}, j = {j}")
        k2 = (n + 1) + 2 * j - 1
        d2 = Fr(1, 2 * (n + 1 + j) - 1)
        ok(diff_sign_at(k2, qj, qj + d2) < 0, f"f(k+1) < f(k) at n = {n + 1}, j = {j}")
        ok(n + 1 >= 3 * j * j, f"n_0({j}) >= {n + 1} >= 3 j^2 = {3 * j * j}")


# ---------------------------------------------------------------- part 6
def part6(path: str) -> None:
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().split("\n")
    th = lem = 0
    th_no = lem_no = None
    for ln in lines:
        if "\\begin{theorem}" in ln:
            th += 1
            if "th:xxx1" in ln:
                th_no = th
        if "\\begin{lemma}" in ln:
            lem += 1
            if "lem:fact3" in ln:
                lem_no = lem
    ok(th_no == 13, f"the theorem on q_(n,j) < q_(oo,j) is Theorem 13 in the arXiv source (found {th_no})")
    ok(lem_no == 8, f"the derivative formula is Lemma 8 in the arXiv source (found {lem_no})")
    text = "\n".join(lines)
    ok("intersection point of $L_{n+j+1}$ and $p_{n+2j-1}$" in text, "the definition prints L_{n+j+1}")
    ok("after substituting $p=L_{n+j-1}(q)$" in text, "the substitution uses L_{n+j-1}")
    ok("$L_{n+j-1}(q_{\\infty,j})$ lies above $p_{n+2j-1}(q_{\\infty,j})$" in text, "the proof uses L_{n+j-1}")
    ok("$p\\le 1/(2n+1)+q$" in text, "L_n is p = q + 1/(2n+1)")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    part1()
    print(f"part 1: formulas (1) and (3) against the game, checks so far {CHECKS}")
    s2 = part2()
    ok(s2["old_print_fails"] > 0, "the old print of F_2 must break the bound somewhere")
    print(f"part 2: Lemma 3 at {s2['points']} exact points, largest remainder {float(s2['worst']):.3f} t^4 "
          f"(bound 25 t^4); with the old print 'v X' the bound fails at {s2['old_print_fails']} of them")
    part3()
    print("part 3: coefficients of t, t^2, t^3 of Phi_0 are F_1, F_2 = -qh/4 + v xi, F_3 (exact series)")
    fast = "--fast" in sys.argv
    s4 = part4({1: 8, 2: 7, 3: 6} if fast else {1: 12, 2: 16, 3: 8})
    ok(s4["printed_line_zeros"] == 0, "the printed line L_{n+j+1} meets the curve nowhere for j = 1, 2")
    ok(s4["left_of_limit"] > 0 and (fast or s4["right_of_limit"] > 0), "both sides of q_j occur (full run)")
    print(f"part 4: {s4['lines']} lines; zero left of q_j on {s4['left_of_limit']}, right of q_j on "
          f"{s4['right_of_limit']}; the line as printed (L_(n+j+1)) has {s4['printed_line_zeros']} zeros on "
          f"{s4['printed_lines']} lines with j = 1, 2")
    part5()
    print("part 5: f(k+1) >= f(k) at n = 15, 30, 47 and f(k+1) < f(k) at n = 16, 31, 48 for j = 2, 3, 4")
    if args:
        part6(args[0])
        print("part 6: numbers and the two places in the arXiv TeX source")
    print(f"checks: {CHECKS}, failures: {len(FAIL)}")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
