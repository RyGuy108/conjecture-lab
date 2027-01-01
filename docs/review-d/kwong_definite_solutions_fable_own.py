"""Reviewer's own check of problems/kwong_definite_solutions/PROOF.md (account D, 2027-01-01).

Imports nothing from problems/.  Parts A to D and G are exact (fractions, sympy rationals).
Parts E and F repeat the bounds of sections 10 to 12 in floating point: that is evidence that the
recursions of PROOF.md give the numbers it reports, not a proof; the folder's verify_chain.py does
the same with whole numbers.  The radii R of part D and E are read as data: pass the path of
chain.json as the first argument.

A  Alternating sign matrices of order <= 5: counts, A_3, A_4, A_5 as printed, s_3 = 6, s_4 = 2.
B  Formula (2) for n <= 4 at rational points, with E_n from the matrices.
C  Sections 1 and 2 on small matrices: the solution X, and f_t' = f_t / (1 - delta f_t).
D  For n = 15, 16, 20: M_n(2c) is not positive semidefinite for a rational c <= cosh(pi / R).
E  The bounds of sections 10 and 11 for some n: all conditions, and the least lambda at stage 1.
F  The numbers of section 12.
G  Lemma 1 (a formula of algebra for any even F) with F = 1/(1 + cosh x) at rational points.
"""
import json
import math
import sys
from fractions import Fraction
from itertools import product

import sympy as sp

CHECKS = 0


def ok(cond, what):
    global CHECKS
    CHECKS += 1
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


# ---------------------------------------------------------------- A
def rows(n):
    out = []
    for r in product((-1, 0, 1), repeat=n):
        nz = [v for v in r if v]
        if nz and nz[0] == 1 and nz[-1] == 1 and all(nz[i] == -nz[i + 1] for i in range(len(nz) - 1)):
            out.append(r)
    return out


def asms(n):
    rs = rows(n)
    found = []

    def rec(mat, col):
        if len(mat) == n:
            if all(c == 1 for c in col):
                found.append(tuple(mat))
            return
        for r in rs:
            new = [c + v for c, v in zip(col, r)]
            if all(c in (0, 1) for c in new):
                rec(mat + [r], new)
    rec([], [0] * n)
    return found


def mu_d(M):
    n = len(M)
    mu = sum(1 for r in M for v in r if v == -1)
    same = diff = 0
    for i in range(n):
        for j in range(n):
            if M[i][j] == 0:
                h = sum(M[i][:j])
                v = sum(M[k][j] for k in range(i))
                ok(h in (0, 1) and v in (0, 1), "h and v are 0 or 1")
                if h == v:
                    same += 1
                else:
                    diff += 1
    ok((same - diff) % 2 == 0, "d(M) is a whole number")
    return mu, (same - diff) // 2


def part_a():
    s = sp.symbols("s")
    data = {}
    for n, count in ((1, 1), (2, 2), (3, 7), (4, 42), (5, 429)):
        Ms = asms(n)
        ok(len(Ms) == count, f"number of ASMs of order {n}")
        data[n] = [mu_d(M) for M in Ms]
    A = {n: sp.expand(sum((-s) ** mu for mu, _ in data[n])) for n in data}
    ok(A[3] == 6 - s, "A_3(-s)")
    ok(A[4] == sp.expand(24 - 16 * s + 2 * s ** 2), "A_4(-s)")
    ok(A[5] == sp.expand((s - 2) * (s ** 3 - 12 * s ** 2 + 70 * s - 60)), "A_5(-s)")
    ok(min(r for r in sp.real_roots(A[4]) if r > 0) == 2, "s_4 = 2")
    s5 = min(r for r in sp.real_roots(A[5]) if r > 0)
    ok(abs(float(s5) - 1.02048506) < 1e-8, "s_5")
    for n in data:                       # turning upside down: d changes sign, so E_n is even in y
        cnt = {}
        for mu, d in data[n]:
            cnt[(mu, d)] = cnt.get((mu, d), 0) + 1
        ok(all(cnt.get((mu, -d), 0) == c for (mu, d), c in cnt.items()), "E_n is even in y")
    print("A: ASMs of order 1 to 5, A_3, A_4, A_5, s_3, s_4, s_5")
    return data


# ---------------------------------------------------------------- B
def part_b(data):
    X, c = sp.symbols("X c")
    ch = (X + 1 / X) / 2
    f = 1 / (ch + c)
    ders = [f]
    for _ in range(6):
        ders.append(sp.together(X * sp.diff(ders[-1], X)))      # d/dx = X d/dX for X = e^x
    cnt = 0
    for n in (1, 2, 3, 4):
        Wn = (-1) ** (n * (n - 1) // 2) * sp.Matrix(n, n, lambda i, j: ders[i + j]).det()
        for Xv, cv in ((sp.Rational(3, 2), sp.Rational(5, 2)), (sp.Rational(1), sp.Rational(3)), (sp.Rational(5), sp.Rational(1)),
                       (sp.Rational(2, 7), sp.Rational(1, 3)), (sp.Rational(4), sp.Rational(-1, 2))):
            chv = (Xv + 1 / Xv) / 2
            cy = (cv * chv + 1) / (chv + cv)
            E = sum(sp.chebyshevt(abs(d), cy) * (2 * cy - 2 * cv) ** mu for mu, d in data[n])
            fact = sp.prod([sp.factorial(k) for k in range(n)]) ** 2
            rhs = fact * sp.Rational(1, 2 ** (n * (n - 1) // 2)) * (chv + cv) ** (-n * (n + 1) // 2) * E
            lhs = Wn.subs({X: Xv, c: cv})
            ok(sp.nsimplify(lhs - rhs) == 0, f"formula (2), n={n}, X={Xv}, c={cv}")
            cnt += 1
            if cv == 1:
                ok(E == math.factorial(n), "for c = 1, E_n = n!")
    print(f"B: formula (2) exactly at {cnt} points, n <= 4 (negative c and c < 1 among them)")


# ---------------------------------------------------------------- C
def part_c():
    cnt = 0
    for a, t in (((1, 2, 5), sp.Rational(7, 2)), ((2, 3, 7), sp.Rational(-1)), ((1, 4, 9), sp.Rational(8))):
        n = len(a)
        A = sp.diag(*a)
        B = sp.Matrix(n, n, lambda i, j: sp.Rational(1 + (i + 1) * (j + 1) + (i == j)))
        Xm = sp.Matrix(n, n, lambda i, j: B[i, j] / (a[i] ** 2 + a[j] ** 2 + t * a[i] * a[j]))
        ok(A * A * Xm + Xm * A * A + t * A * Xm * A == B, "section 1: X is the entrywise product")
        cnt += 1
    x = sp.symbols("x")
    for cc, c2 in ((sp.Rational(3), sp.Rational(1, 2)), (sp.Rational(2), sp.Rational(-1, 2))):
        delta = cc - c2
        ft, ft2 = 1 / (sp.cosh(x) + cc), 1 / (sp.cosh(x) + c2)
        ok(sp.simplify(ft2 - ft / (1 - delta * ft)) == 0 and delta / (1 + cc) < 1, "section 2")
        cnt += 1
    print(f"C: sections 1 and 2, {cnt} exact checks")


# ---------------------------------------------------------------- D
def taylor_f(c, order):
    """f^(m)(0) for f = 1/(cosh x + c), m <= order, with fractions."""
    den = [Fraction(0)] * (order + 1)
    den[0] = 1 + c
    for j in range(2, order + 1, 2):
        den[j] = Fraction(1, math.factorial(j))
    inv = [Fraction(0)] * (order + 1)
    inv[0] = 1 / den[0]
    for m in range(1, order + 1):
        inv[m] = -sum(den[j] * inv[m - j] for j in range(1, m + 1)) / den[0]
    return [inv[m] * math.factorial(m) for m in range(order + 1)]


def minors_positive(c, n):
    """Signs of the leading principal minors of M_n(2c), by elimination with fractions."""
    d = taylor_f(c, 2 * n - 2)
    M = [[(-1) ** j * d[i + j] for j in range(n)] for i in range(n)]
    signs = []
    for k in range(n):
        piv = M[k][k]
        signs.append(piv > 0)
        if piv == 0:
            return signs
        for i in range(k + 1, n):
            fac = M[i][k] / piv
            for j in range(k, n):
                M[i][j] -= fac * M[k][j]
    return signs                   # all pivots positive  <=>  positive definite


def part_d(radii):
    sp_pi = sp.pi
    for n in (3, 4):
        s_n = {3: 6, 4: 2}[n]
        ok(all(minors_positive(Fraction(2 + s_n, 2) - Fraction(1, 1000), n)), f"M_{n} is positive definite just below 2 + s_n")
        ok(not all(minors_positive(Fraction(2 + s_n, 2) + Fraction(1, 1000), n)), f"M_{n} is not just above")
    for n in (15, 16, 20):
        R = Fraction(radii[n], 10 ** 4)
        ch = sp.cosh(sp_pi / sp.Rational(R.numerator, R.denominator))
        c_lo = Fraction(int(sp.floor(sp.N(ch, 60) * 10 ** 40)), 10 ** 40) - Fraction(1, 10 ** 38)
        ok(not all(minors_positive(c_lo, n)), f"n={n}: M_n(2c) not positive definite for c <= cosh(pi/R), so R <= r_n")
        # and R is not far below r_n: at a radius one percent larger the matrix is positive definite
        R2 = R * Fraction(101, 100)
        c2 = Fraction(int(sp.floor(sp.N(sp.cosh(sp_pi / sp.Rational(R2.numerator, R2.denominator)), 60) * 10 ** 40)), 10 ** 40)
        ok(all(minors_positive(c2, n)), f"n={n}: positive definite at 1.01 R")
    print("D: R < r_n for n = 15, 16, 20 (exact), and r_n < 1.01 R")


# ---------------------------------------------------------------- E
def chain(n, R, M, rounds=8):
    r = R
    a = math.pi / r
    top = 2 * M
    eps = [0.0] * (top + 1)
    for k in range(1, top + 1):
        eps[k] = k * (k + 1) / (4 * M * M * r * r) / (1 - eps[k - 1])
    ok(max(eps) < 0.5, "section 10: all eps below 1/2")
    A = [(1 + a / 2) * (k + 2) / 2 for k in range(top + 1)]
    lam = Lam = None
    for _ in range(rounds):
        t = [A[0]]
        for j in range(1, top + 1):
            t.append((A[j] * (j + 1) + eps[j] * t[j - 1]) / (1 - eps[j]))
        top -= 1
        dev = []
        for k in range(top + 1):
            v = eps[k + 1] * (t[k] + t[k + 1])
            if k >= 1:
                v += eps[k] * (t[k - 1] + t[k])
            dev.append(M * M / (M + 0.5) * v / (k + 1))
        lam = [1 - v for v in dev]
        Lam = [1 + v for v in dev]
        A = Lam[:]
    t = [A[0]]
    for j in range(1, top + 1):
        t.append((A[j] * (j + 1) + eps[j] * t[j - 1]) / (1 - eps[j]))
    beta = [1.0] + [math.exp(M * M / (M + 0.5) * eps[k - 1] / (1 - eps[k - 1])) for k in range(1, top + 1)]
    gam = [0.0] + [(t[k] / r) ** 2 / (M + 0.5) for k in range(1, top + 1)]
    ok(n + M - 1 <= top, "K_M is in the range of the start")
    for l in range(M, 1, -1):
        K = n + l - 1
        rho = l * r
        ok(min(lam[:K + 1]) >= 0, f"n={n}, stage {l}: lambda >= 0")
        e = [0.0] * (K + 1)
        tt = [Lam[0]] + [0.0] * K
        for k in range(1, K + 1):
            if k <= 2 * l + 2:
                B = 1.0
            else:
                B = beta[k] if gam[k] <= 1 else beta[k] * math.exp(gam[k] - 1) / gam[k]
            e[k] = B * k * (k + 1) / (4 * rho * rho) / (1 - e[k - 1])
            ok(e[k] < 0.5, f"n={n}, stage {l}: eps below 1/2")
            tt[k] = (Lam[k] * (k + 1) + e[k] * tt[k - 1]) / (1 - e[k])
        nl, nL, nb, ng = [], [], [1.0], [0.0]
        for k in range(K):
            nl.append(lam[k] * (1 - e[k + 1]) - e[k + 1] * tt[k + 1] / (k + 1))
            nL.append(tt[k] / (k + 1))
            if k >= 1:
                nb.append(beta[k] / (1 - e[k - 1]))
                ng.append(gam[k] + max(0.0, tt[k] ** 2 - (lam[k - 1] * k) ** 2) / (rho * rho))
        lam, Lam, beta, gam = nl, nL, nb, ng
    return min(lam[:n + 1])


def part_e(radii):
    want = {15: 0.05, 16: 0.09, 17: 0.12, 25: 0.12, 40: 0.12, 41: 0.12, 70: 0.12, 99: 0.12}
    out = []
    for n, low in want.items():
        m = chain(n, radii[n] / 10 ** 4, n + 10)
        ok(m > low, f"n={n}: least lambda at stage 1 is {m}, wanted above {low}")
        out.append(f"{n}: {m:.4f}")
    print("E: sections 10 and 11 in floats, least lambda at the stage 1 for n = " + ", ".join(out))


# ---------------------------------------------------------------- F
def small_root(p):
    ok(p <= 0.25, "the equation eps (1 - eps) = p has a root")
    return (1 - math.sqrt(1 - 4 * p)) / 2


def part_f():
    N, eta = 100, 21 / 25
    n, r = N, eta * N
    M = n + 6
    a = math.pi / r
    C = (M / r) ** 2 * (1 + 1 / (2 * M))
    es = small_root(C / M ** 2)
    C1 = C / (1 - es)
    kap = 4 * C1 / (1 - 2 * es)
    A = (1 + a / 2) * (M + 1)
    for _ in range(3):
        A = 1 + kap * A / (M + 0.5)
    lam, Lam = 1 - kap * A / (M + 0.5), 1 + kap * A / (M + 0.5)
    beta = math.exp(C1 / ((1 - es) * (M + 0.5)))
    gam = (A * (2 * n + 6) / (r * (1 - 2 * es))) ** 2 / (M + 0.5)
    bp, bm = beta, 1 - C1 / (M + 0.5)
    # the stages n + 6 to N + 6, summed
    Q = (1 / (N + 6.5) + (2 / math.e + 0.25) / N) / eta ** 2
    qN7 = ((1 / (N + 7) + 1 / N) / eta) ** 2
    e1 = small_root(1.2 * qN7 / 4)
    E = 1.2 * (Q / 4) / (1 - e1)
    Lam1 = Lam * math.exp(2 * E / (1 - 2 * e1))
    lam1 = lam - E * (lam + Lam1 / (1 - 2 * e1))
    beta1 = beta * math.exp(E / (1 - e1))
    gam1 = gam + Lam1 ** 2 * Q / (1 - 2 * e1) ** 2
    ok(beta1 <= 1.2 and gam1 <= 1 and lam1 > 0, f"section 12, stage N + 6: beta {beta1}, gamma {gam1}, lambda {lam1}")
    Q1 = (1 / (N + 6.5) + 1 / (math.e * N)) / (eta ** 2 * N)
    g1 = 1.2 * qN7 / (4 * (1 - e1) ** 2)
    z = 1 / ((1 - e1) ** 2 * (1 - g1))
    bp1 = bp * math.exp(z * Q / 40)
    bm1 = bm - z * (bp1 * Q1 + Q / 40)
    ok(bp1 - bm1 <= 0.1 and bp1 <= 1.2 and bm1 <= 1, f"section 12, x = 0, stage N + 6: {bm1}, {bp1}")
    lam, Lam, beta, gam, bp, bm = lam1, Lam1, beta1, gam1, bp1, bm1
    for l in range(N + 6, 1, -1):
        ok(lam >= 0, "lambda >= 0")
        sq = (1 / l + 1 / N) / eta
        q = sq * sq
        B = beta if gam <= 1 else beta * math.exp(gam - 1) / gam
        e = small_root(B * q / 4)
        lam, Lam, beta, gam = lam * (1 - e) - e * Lam / (1 - 2 * e), Lam / (1 - 2 * e), beta / (1 - e), gam + Lam ** 2 * q / (1 - 2 * e) ** 2
        e0 = small_root(bp * q / 4)
        g = bp * q / (4 * (1 - e0) ** 2)
        ok(g < 1, "g below 1")
        rho_inv = 1 / (eta * l * N)
        Dp = (bm * sq * rho_inv + (bp - bm) * q / 4) / ((1 - e0) * (1 - g))
        Dm = ((bp - bm) * q / 4) / ((1 - e0) * (1 - g))
        bm, bp = bm * (1 - Dp / (1 - e0)), bp * (1 + Dm / (1 - e0))
    ok(lam > 0.14, f"section 12: lambda at the stage 1 is {lam}")
    ok(bm > 0.959 and bp < 1.031, f"section 12: beta- {bm}, beta+ {bp}")
    low = math.sqrt(0.959) * 0.93 * math.cos(math.pi / 10)
    ok(low > 0.866 and low > eta, "(12.4)")
    ok(abs(math.cos(math.pi / 10) ** 2 - (5 + math.sqrt(5)) / 8) < 1e-15, "cos^2(pi/10)")
    # the three elementary inequalities used in the sums
    for u in [1 + i / 50 for i in range(1, 2000)]:
        ok(math.log(u) / u <= 1 / math.e + 1e-15 and (u - 1) / u ** 2 <= 0.25 + 1e-15, "log u / u and (u - 1)/u^2")
    for nn in (101, 150, 400, 5000):
        s1 = sum((1 / l + 1 / nn) ** 2 for l in range(N + 7, nn + 7))
        ok(s1 <= 1 / (N + 6.5) + (2 / math.e + 0.25) / N, "the sum of (1/l + 1/n)^2")
        s2 = sum((1 / l ** 2 + 1 / (l * nn)) / (eta ** 2 * nn) for l in range(N + 7, nn + 7))
        ok(s2 <= Q1, "the sum of q^(1/2)/rho")
    print(f"F: section 12 in floats: lambda {lam:.4f}, beta- {bm:.4f}, beta+ {bp:.4f} at the stage 1; bound {low:.4f} n")


# ---------------------------------------------------------------- G
def part_g():
    X = sp.symbols("X", positive=True)
    D = lambda g: sp.together(X * sp.diff(g, X))
    F = 2 * X / (X + 1) ** 2                 # 1/(1 + cosh x) with X = e^x
    cnt = 0
    for rho in (sp.Rational(3), sp.Rational(7, 2)):
        ders = [F]
        for _ in range(9):
            ders.append(D(ders[-1]))
        new = [sp.together(ders[m] + ders[m + 2] / rho ** 2) for m in range(8)]

        def W(d, k):
            return sp.Integer(1) if k == 0 else sp.together((-1) ** (k * (k - 1) // 2) * sp.Matrix(k, k, lambda i, j: d[i + j]).det())
        Ws = [W(ders, k) for k in range(5)]
        Wn = [W(new, k) for k in range(4)]
        S = [sp.together(-D(w) / w) for w in Ws]
        Sn = [sp.together(-D(w) / w) for w in Wn]
        for Xv in (sp.Rational(2), sp.Rational(5, 3)):
            sub = lambda e: sp.nsimplify(e.subs(X, Xv))
            w = [sub(v) for v in Ws]
            wn = [sub(v) for v in Wn]
            s = [sub(v) for v in S]
            sn = [sub(v) for v in Sn]
            al = [s[k + 1] - s[k] for k in range(4)]
            b = [sp.Integer(0)] + [w[k + 1] * w[k - 1] / w[k] ** 2 for k in range(1, 4)]
            T = (Xv - 1) / (Xv + 1)
            for k in range(4):                                   # (7.4)
                ok(al[k] == (k + 1) * T, "(7.4), alpha")
                if k >= 1:
                    ok(b[k] == sp.Rational(k * (k + 1), 4) * (1 - T ** 2), "(7.4), b")
            r = [rho - sp.I * al[0]]
            for k in range(1, 4):
                r.append(sp.simplify(rho - sp.I * al[k] - b[k] / r[k - 1]))
            Rk = [sp.re(v) for v in r]
            tau = [-sp.im(v) / sp.re(v) for v in r]
            e = [rho - v for v in Rk]
            p2 = sp.Integer(1)
            for k in range(4):
                if k >= 1:
                    ok(sp.simplify(e[k] - b[k] / (Rk[k - 1] * (1 + tau[k - 1] ** 2))) == 0, "(8.0), e_k")
                    ok(sp.simplify(Rk[k] * tau[k] - al[k] - e[k] * tau[k - 1]) == 0, "(8.0), R tau")
                ok(sp.simplify(wn[k] - rho ** (-2 * k - 1) * w[k] * p2 * Rk[k]) == 0, f"Lemma 1, W_{k}^new")
                G = e[k] * (tau[k - 1] + tau[k]) if k >= 1 else 0
                ok(sp.simplify(sn[k] - (s[k] - G)) == 0, f"Lemma 1 (a), k={k}")
                p2 = sp.simplify(p2 * sp.Abs(r[k]) ** 2)
                cnt += 1
            for k in (1, 2):
                bn = wn[k + 1] * wn[k - 1] / wn[k] ** 2
                ok(sp.simplify(bn - b[k] * Rk[k + 1] * (1 + tau[k] ** 2) / (Rk[k - 1] * (1 + tau[k - 1] ** 2))) == 0, "Lemma 1 (c)")
                aln = sn[k + 1] - sn[k]
                ok(sp.simplify(aln - (Rk[k + 1] * tau[k] - e[k + 1] * tau[k + 1])) == 0, "Lemma 1 (b)")
    print(f"G: (7.4), (8.0) and Lemma 1 with (a), (b), (c) exactly, F = 1/(1 + cosh x), k <= 3, {cnt} cases")


if __name__ == "__main__":
    radii = {n: v for n, v in json.load(open(sys.argv[1]))["radii"]}
    data = part_a()
    part_b(data)
    part_c()
    part_d(radii)
    part_e(radii)
    part_f()
    part_g()
    print(f"all parts passed: {CHECKS} checks")
