"""Reviewer's own check of problems/lose_little_best_tosses/PROOF.md (account D, model claude-fable-5-2).

Run from the repository root:  uv run python docs/review-d/lose_little_best_tosses_fable_own.py

It imports nothing from problems/.  Everything is computed from the rules of the game: the difference (Alice's heads
minus Bob's heads) is a walk with steps +1, 0, -1 of probabilities q(1-p), qp + (1-q)(1-p), (1-q)p, and f(n) is the
chance that the walk is positive after n steps.  With q = A/D and p = B/D the weights are whole numbers.

Parts 1 to 6 use whole numbers and fractions only.  Part 7 (Theorem C) uses sympy with exact rationals.  Part 8
(Theorem D, large j) uses mpmath with 60 digits and is evidence only; this is said where it is printed.
"""
from fractions import Fraction as Fr
from math import comb, isqrt
import sys

CHECKS = 0


def ok(cond, what):
    global CHECKS
    CHECKS += 1
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


def ceil_fr(x):
    return -((-x.numerator) // x.denominator)


# ------------------------------------------------------------------ the game, from its rules

def walk(A, B, D, nmax):
    """Yield (n, W_n, Z_n, E_n, M_n) as whole numbers over D^(2n): chance of a win, a tie, Alice one ahead, Bob one ahead."""
    up, down = A * (D - B), (D - A) * B
    stay = D * D - up - down
    dist = {0: 1}
    for n in range(nmax + 1):
        yield n, sum(w for k, w in dist.items() if k > 0), dist.get(0, 0), dist.get(1, 0), dist.get(-1, 0)
        new = {}
        for k, w in dist.items():
            new[k + 1] = new.get(k + 1, 0) + w * up
            new[k] = new.get(k, 0) + w * stay
            new[k - 1] = new.get(k - 1, 0) + w * down
        dist = new


def best_n(A, B, D, nmax):
    """N = the smallest n at which f is largest among n <= nmax, and the list of signs of f(n+1) - f(n)."""
    rows = list(walk(A, B, D, nmax))
    f = [Fr(W, D ** (2 * n)) for n, W, *_ in rows]
    top = max(f)
    return f.index(top), [(f[n + 1] > f[n]) - (f[n + 1] < f[n]) for n in range(nmax)], rows


def legendre_pair(n, c):
    """P_n(c) and P_(n+1)(c) by Bonnet's rule, exact.  With c = M/W the numbers Q_k = P_k W^k k! are whole and
    satisfy Q_(k+1) = (2k+1) M Q_k - k^2 W^2 Q_(k-1); this only avoids reducing fractions at every step."""
    M, W = c.numerator, c.denominator
    a, b = 1, M
    for k in range(1, n + 1):
        a, b = b, (2 * k + 1) * M * b - k * k * W * W * a
    # a = Q_n, b = Q_(n+1)
    fact = 1
    for k in range(2, n + 1):
        fact *= k
    return Fr(a, W ** n * fact), Fr(b, W ** (n + 1) * fact * (n + 1))


def legendre_with_derivative(n, c):
    """P_n(c) and P_n'(c), by Bonnet's rule and its derivative."""
    a, b, da, db = Fr(1), c, Fr(0), Fr(1)
    if n == 0:
        return a, da
    for k in range(1, n):
        a, b, da, db = b, ((2 * k + 1) * c * b - k * a) / (k + 1), db, ((2 * k + 1) * (b + c * db) - k * da) / (k + 1)
    return b, db


# ------------------------------------------------------------------ part 1: section 1 and Lemma 1

def part1():
    cases = 0
    for D in (7, 12):
        for A in range(1, D):
            for B in range(A + 1, D):
                q, p = Fr(A, D), Fr(B, D)
                d = p - q
                N, signs, rows = best_n(A, B, D, 40)
                if N >= 38:
                    continue
                cases += 1
                for n, W, Z, E, Mn in rows[:-1]:
                    W1, Z1 = rows[n + 1][1], rows[n + 1][2]
                    scale = D ** (2 * n)
                    f0, f1, z0, z1, e0 = Fr(W, scale), Fr(W1, scale * D * D), Fr(Z, scale), Fr(Z1, scale * D * D), Fr(E, scale)
                    ok(f1 - f0 == q * (1 - p) * z0 - p * (1 - q) * e0, "(1)")
                    ok(2 * (f1 - f0) == (1 - d) * z0 - z1, "(3)")
                    a, x, y = (1 - p) * (1 - q), p / (1 - p), q / (1 - q)
                    U = sum(comb(n, r) ** 2 * (x * y) ** r for r in range(n + 1))
                    V = sum(comb(n, r) * comb(n, r + 1) * (x * y) ** r for r in range(n))
                    ok(z0 == a ** n * U and e0 == a ** n * y * V and Fr(Mn, scale) == a ** n * x * V, "binomial law")
                    ok(f1 - f0 == a ** (n + 1) * y * (U - x * V), "(2)")
                    if n >= 1:
                        zm = Fr(rows[n - 1][2], D ** (2 * n - 2))
                        ok(z0 * z0 < zm * z1, "Lemma 1 (i): the quotient increases")
                # one change of sign, and N is where it happens
                ok(all(s == 1 for s in signs[:N]) and signs[N] <= 0 and all(s == -1 for s in signs[N + 1:]), "Lemma 1 (i): one change")
                ok(N >= 1 and N * p >= 1 - p, "Lemma 1 (ii)")
                N2, _, _ = best_n(D - B, D - A, D, 40)
                ok(N2 == N, "Lemma 1 (iii)")
                # (6): Z_n = w^n P_n(c) when p + q < 1
                w = 1 - p - q
                if w > 0:
                    c = (w + 2 * p * q) / w
                    for n in (1, 2, 5, 9):
                        ok(Fr(rows[n][2], D ** (2 * n)) == w ** n * legendre_pair(n, c)[0], "(6)")
    print(f"1. section 1 and Lemma 1: {cases} pairs (q, p) with denominators 7 and 12, n <= 39, from the walk: ok")


# ------------------------------------------------------------------ part 2: Lemma 2, exact

def part2():
    worst = Fr(0)
    cases = 0
    for n in (190, 191, 250, 400, 700):
        nu = Fr(2 * n + 1, 2)
        # u = e^th rational: s = (u - 1/u)/2.  Take nu*s a little above 60, and larger.
        for target in (Fr(60), Fr(61), Fr(75), Fr(120), Fr(400), Fr(3000), Fr(50000)):
            s0 = target / nu
            # a rational u with sinh >= s0: u = s0 + sqrt(1 + s0^2), rounded up
            den = 10 ** 6
            root = Fr(isqrt(int((1 + s0 * s0) * den * den)) + 1, den)
            u = s0 + root
            c, s = (u + 1 / u) / 2, (u - 1 / u) / 2
            ok(c * c - s * s == 1 and nu * s >= 60, "point of Lemma 2")
            P, dP = legendre_with_derivative(n, c)
            g = c / (2 * s) + s * dP / P                      # the definition of g
            P0, P1 = legendre_pair(n, c)
            ok((n + 1) * P1 / P0 == nu * c + s * g, "(8)")
            ok(0 < g <= n + c / (2 * s) <= nu + 1 / (2 * s), "(9)")
            G = nu - 1 / (8 * nu * s ** 2) - c / (8 * nu ** 2 * s ** 3) - (16 * c * c + 9) / (128 * nu ** 3 * s ** 4)
            bound = Fr(6, 5) * c ** 3 / (nu ** 4 * s ** 5)
            ok(abs(g - G) <= bound, f"Lemma 2 at n = {n}, nu s = {float(nu * s):.1f}")
            worst = max(worst, abs(g - G) / (c ** 3 / (nu ** 4 * s ** 5)))
            cases += 1
    print(f"2. Lemma 2, (8), (9): {cases} exact points, nu = 190.5..700.5, nu s from 60; largest |g - G| nu^4 s^5/c^3 = {float(worst):.4f} (claimed <= 1.2): ok")


# ------------------------------------------------------------------ part 3: Phi, Lemma 3, (15), Theorem A

def constants(q):
    v, h = q * (1 - q), 1 - 2 * q
    a0 = Fr(1, 4) - v
    K = Fr(1, 8) * (Fr(3, 2) - 8 * v + 10 * v * v - h * (1 - 3 * v))
    a1 = -q * h / 4
    a2 = K + v * a1
    return v, h, a0, K, a1, a2


def phi_exact(q, p, n):
    """Phi of section 3 from its definition, with P_(n+1)/P_n from Bonnet's rule."""
    d, w = p - q, 1 - p - q
    c = (w + 2 * p * q) / w
    M, W = c.numerator, c.denominator
    a, b = 1, M
    for k in range(1, n + 1):
        a, b = b, (2 * k + 1) * M * b - k * k * W * W * a
    ratio = Fr(b, a * W * (n + 1))                     # P_(n+1)(c)/P_n(c), see legendre_pair
    return (n + 1) * (1 - d) - w * (n + 1) * ratio


def part3():
    cases = misprint = 0
    worst = Fr(0)
    for q in (Fr(1, 50), Fr(1, 10), Fr(1, 4), Fr(1, 3), Fr(9, 20), Fr(49, 100)):
        v, h, a0, K, a1, a2 = constants(q)
        ok(a2 == (1 - 6 * q + 14 * q ** 2 - 16 * q ** 3 + 12 * q ** 4) / 16 and 0 <= -a1 <= Fr(1, 32) and 0 <= a2 <= Fr(1, 16), "a_1, a_2")
        for tt in (Fr(1, 100), Fr(1, 130), Fr(1, 333)):
            d = v * tt
            p = q + d
            if p + q >= 1:
                continue
            centre = 1 / (2 * d) - Fr(1, 2)
            for n in sorted({int(centre + k / v) for k in (Fr(-1, 2), Fr(-1, 4), Fr(0), a0, Fr(1, 4), Fr(2, 5))} | {int(centre + a0 / v) + e for e in (-1, 0, 1, 2)}):
                nu = Fr(2 * n + 1, 2)
                a = (nu - 1 / (2 * d)) * v
                if abs(a) > Fr(1, 2) or n < 1:
                    continue
                Phi = phi_exact(q, p, n)
                xi = a - a0
                F1, F2, F3 = -xi, -q * h / 4 + v * xi, K + (h * h / 4) * (2 * xi * xi - xi)
                err = abs(Phi - (tt * F1 + tt ** 2 * F2 + tt ** 3 * F3))
                ok(err <= 25 * tt ** 4, f"Lemma 3 at q = {q}, t = {tt}, n = {n}")
                worst = max(worst, err / tt ** 4)
                # the printed F_2 = -qh/4 + vX with X = p + q does not fit
                F2x = -q * h / 4 + v * (p + q)
                misprint += abs(Phi - (tt * F1 + tt ** 2 * F2x + tt ** 3 * F3)) > 25 * tt ** 4
                b = a - (a0 + a1 * tt + a2 * tt ** 2)
                if abs(b) >= 26 * tt ** 3:
                    ok((Phi > 0) == (b < 0) and Phi != 0, "(15)")
                cases += 1
    print(f"3. Phi from its definition against Lemma 3 and (15): {cases} exact cases; largest remainder/t^4 = {float(worst):.3f} (claimed <= 25); "
          f"with F_2 = -qh/4 + v(p + q), as printed, the bound fails in {misprint} of them: ok")


def theorem_a_window(q, p):
    v, h, a0, K, a1, a2 = constants(q)
    d = p - q
    kappa = (1 - 2 * q) / (4 * q * (1 - q) ** 2)
    mu = (1 - 6 * q + 14 * q ** 2 - 16 * q ** 3 + 12 * q ** 4) / (16 * v ** 3)
    nstar = 1 / (2 * d) - Fr(3, 2) + 1 / (4 * v) - kappa * d + mu * d * d
    eps = 26 * d ** 3 / v ** 4
    return ceil_fr(nstar - eps), ceil_fr(nstar + eps), nstar


def true_N(A, B, D):
    """N from the walk: the first n with f(n+1) <= f(n).  (Part 1 tests that this is where f is largest.)"""
    prev = None
    for n, W, *_ in walk(A, B, D, 10 ** 6):
        if prev is not None and W <= prev * D * D:
            return n - 1
        prev = W


def part4():
    cases = wide = 0
    for (A, B, D) in [(200, 201, 1000), (250, 251, 1000), (250, 251, 800), (200, 201, 2000), (300, 301, 900), (449, 450, 1000),
                      (1000, 1007, 4000), (500, 503, 2500), (330, 331, 1000), (120, 121, 3000), (1200, 1203, 3000), (777, 779, 3000)]:
        q, p = Fr(A, D), Fr(B, D)
        v = q * (1 - q)
        ok(p + q < 1 and p - q <= v / 100, "a point of Theorem A")
        lo, hi, nstar = theorem_a_window(q, p)
        N = true_N(A, B, D)
        ok(lo <= N <= hi, f"Theorem A at {q}, {p}: N = {N}, window {lo}..{hi}")
        wide += hi > lo
        # the other half, through Lemma 1 (iii)
        ok(true_N(D - B, D - A, D) == N, "Theorem A for p + q > 1")
        cases += 1
    print(f"4. Theorem A: N from the walk at {cases} pairs with d <= v/100 (N up to about 1500) lies in the window of the theorem "
          f"(the window has two values at {wide} of them), and the mirror pairs give the same N: ok")


# ------------------------------------------------------------------ part 5: Corollary B

def part5():
    cases = agree = 0
    for (A, B, D) in [(200, 201, 1000), (250, 251, 1000), (250, 251, 800), (300, 301, 900), (449, 450, 1000), (330, 331, 1000),
                      (1200, 1203, 3000), (777, 779, 3000), (202, 203, 900), (333, 335, 2000)]:
        q, p = Fr(A, D), Fr(B, D)
        v, d = q * (1 - q), p - q
        ok(d <= v / 100, "a point with d <= v/100")
        t = d / v
        A0 = 1 / (2 * d) - Fr(3, 2) + 1 / (4 * v)
        Aq = 1 / (2 * d) - Fr(3, 2) + 1 / (4 * p * (1 - p))
        b = p * p - 3 * p * q - p + q * q + 2 * q
        ok(b == v - d * (1 + q) + d * d and (1 - p) * q == v - q * d, "b and (1 - p)q")
        quad = lambda n: 2 * n * n * d ** 3 + 2 * n * b * d - (1 - p) * q * (1 - 3 * d)
        e = Fr(24, 10) * t / v
        ok(b > 0 and quad(A0 - e) <= 0 <= quad(A0 + e), "|n^- - A_0| <= 2.4 t/v")
        ok(abs(Aq - A0) <= Fr(26, 100) * t / v, "|A - A_0| <= 0.26 t/v")
        N = true_N(A, B, D)
        ok(abs(N - A0) < 1 + Fr(35, 1000) * t / v and N >= A0 - Fr(35, 1000) * t / v, "N = ceil(A_0 + e_1)")
        # the mirror image keeps b and (1 - p)q
        q2, p2 = 1 - p, 1 - q
        ok(p2 * p2 - 3 * p2 * q2 - p2 + q2 * q2 + 2 * q2 == b and (1 - p2) * q2 == (1 - p) * q, "the mirror keeps N^-")
        near = min(A0 - (A0.numerator // A0.denominator), ceil_fr(A0) - A0)
        if near > e:
            # ceil(n^-) from the sign of the quadratic at whole numbers
            cn = ceil_fr(A0)
            ok(quad(Fr(cn - 1)) < 0 <= quad(Fr(cn)), "ceil(n^-) = ceil(A_0)")
            ok(N == cn == ceil_fr(Aq), "N = N^- = ceil(A) off the bad set")
            agree += 1
        cases += 1
    # the numbers of steps 2 to 4
    ok(Fr(27, 10) * Fr(402, 100) ** 2 / 2 <= 22 and 4 * 22 * Fr(100, 99) <= 90 and 4 * 90 <= 19 ** 2, "step 2: 22, 90, 19")
    ok(Fr(400, 3) <= 134 and Fr(39, 256) / 100 > Fr(15, 10000) and 1 / (2 * Fr(15, 10000)) - Fr(1, 2) < 334, "step 3: 134, 0.0015, 334")
    qmin = (Fr(1, 2) - Fr(1, 1001)) / 2
    ok(qmin >= Fr(249, 1000) and qmin * (1 - qmin) >= Fr(186, 1000) and Fr(2504, 10000) / Fr(186, 1000) < 2, "step 4")
    print(f"5. Corollary B, step 1 and the numbers of steps 2 to 4: {cases} exact pairs, {agree} of them off the bad set, "
          f"and there N = ceil(n^-) = ceil(A) = ceil(A_0): ok")


# ------------------------------------------------------------------ part 6: Theorem D for small j, in Q(sqrt(j(j+1)))

class Quad:
    """a + b sqrt(r) with fractions a, b."""

    def __init__(self, a, b, r):
        self.a, self.b, self.r = Fr(a), Fr(b), r

    def __add__(self, o):
        return Quad(self.a + o.a, self.b + o.b, self.r)

    def __sub__(self, o):
        return Quad(self.a - o.a, self.b - o.b, self.r)

    def __mul__(self, o):
        return Quad(self.a * o.a + self.b * o.b * self.r, self.a * o.b + self.b * o.a, self.r)

    def sign(self):
        a, b, r = self.a, self.b, self.r
        if b == 0:
            return (a > 0) - (a < 0)
        if a == 0:
            return (b > 0) - (b < 0)
        if (a > 0) == (b > 0):
            return 1 if a > 0 else -1
        big = a * a - b * b * r          # sign of |a| - |b| sqrt(r)
        s = (big > 0) - (big < 0)
        return s if a > 0 else -s


def sign_step(j, n):
    """Sign of f(k+1) - f(k) at q = q_j, p = q_j + 1/(2(n+j)-1), k = n + 2j - 1, from the walk."""
    r = j * (j + 1)
    one = Quad(1, 0, r)
    q = Quad(Fr(1, 2), Fr(-1, 2 * (j + 1)), r)        # (1 - sqrt(j/(j+1)))/2, and sqrt(j/(j+1)) = sqrt(j(j+1))/(j+1)
    ok((q * (one - q) - Quad(Fr(1, 4 * (j + 1)), 0, r)).sign() == 0, "v = 1/(4(j+1))")
    p = q + Quad(Fr(1, 2 * (n + j) - 1), 0, r)
    up, down = q * (one - p), (one - q) * p
    stay = one - up - down
    k = n + 2 * j - 1
    dist = {0: one}
    f = []
    for step in range(k + 2):
        tot = Quad(0, 0, r)
        for pos, wgt in dist.items():
            if pos > 0:
                tot = tot + wgt
        f.append(tot)
        new = {}
        for pos, wgt in dist.items():
            for dp, pr in ((1, up), (0, stay), (-1, down)):
                new[pos + dp] = new[pos + dp] + wgt * pr if pos + dp in new else wgt * pr
        dist = new
    return (f[k + 1] - f[k]).sign()


def part6():
    out = []
    for j, n in ((2, 15), (3, 30), (4, 47)):
        s0, s1 = sign_step(j, n), sign_step(j, n + 1)
        ok(s0 >= 0, f"f(k+1) >= f(k) at j = {j}, n = {n}")
        ok(s1 < 0, f"f(k+1) < f(k) at j = {j}, n = {n + 1}")
        out.append(f"j = {j}: sign {s0:+d} at n = {n}, {s1:+d} at n = {n + 1}")
    ok(sign_step(1, 1) < 0 and sign_step(1, 2) < 0 and sign_step(1, 3) < 0, "j = 1")
    print("6. Theorem D, small j, exact in a + b sqrt(j(j+1)), from the walk: " + "; ".join(out) + "; so n_0(j) >= 16, 31, 48 > 3j^2: ok")


# ------------------------------------------------------------------ part 7: Theorem C

def part7():
    import sympy as sp
    z = sp.symbols("z")
    done = []
    for n in range(1, 8):
        U = sum(sp.binomial(n, r) ** 2 * z ** r for r in range(n + 1))
        V = sum(sp.binomial(n, r) * sp.binomial(n, r + 1) * z ** r for r in range(n))
        x, y = U / V, z * V / U
        p, q = sp.cancel(x / (1 + x)), sp.cancel(y / (1 + y))
        # the point of the curve for a rational z really has f(n + 1) = f(n): test with the walk
        for zz in (sp.Rational(1, 3), sp.Rational(3, 4)):
            pq, qq = sp.Rational(p.subs(z, zz)), sp.Rational(q.subs(z, zz))
            D = int(sp.ilcm(pq.q, qq.q))
            rows = list(walk(int(qq * D), int(pq * D), D, n + 1))
            ok(rows[n + 1][1] == rows[n][1] * D * D and pq > qq and pq + qq < 1, "the curve f(n+1) = f(n)")
        dq = sp.cancel(sp.diff(q, z))
        ok(all(sp.Rational(dq.subs(z, sp.Rational(i, 10))) > 0 for i in range(0, 11)), "q increases with z")
        d1 = sp.cancel(sp.diff(p, z) / dq)
        d2 = sp.cancel(sp.diff(d1, z) / dq)
        ok(sp.Rational(q.subs(z, 1)) == sp.Rational(n, 2 * n + 1) and sp.Rational(p.subs(z, 0)) == sp.Rational(1, n + 1), "the ends")
        ok(sp.Rational(d1.subs(z, 0)) == sp.Rational(n, 2 * (n + 1)) and sp.Rational(d1.subs(z, 1)) == 1, "p' at the ends")
        ok(sp.Rational(d2.subs(z, 0)) == sp.Rational(2 * n * n + 5 * n + 2, 6 * (n + 1)), f"p''(0), n = {n}")
        ok(sp.Rational(d2.subs(z, 1)) == sp.Rational(4 * (2 * n + 1), n * (2 * n * n + n - 1)), f"p'' at the other end, n = {n}")
        # (18) along the curve
        lhs = d1 * q * (1 - q) * (q - n * (p - q)) - p * (1 - p) * (n * (p - q) + p - 1)
        ok(sp.cancel(lhs) == 0, "(18)")
        done.append(n)
    print(f"7. Theorem C, exact, n = {done[0]}..{done[-1]}: points of the curve tested with the walk, q increasing, (18), and both limits of p'': ok")


# ------------------------------------------------------------------ part 8: Theorem D, larger j (60 digits, evidence)

def part8():
    import mpmath as mp
    mp.mp.dps = 60
    rows = []
    for j in (20, 60, 150):
        q = (1 - mp.sqrt(mp.mpf(j) / (j + 1))) / 2
        v = q * (1 - q)

        def sign_at(n):
            d = mp.mpf(1) / (2 * (n + j) - 1)
            p = q + d
            w = 1 - p - q
            c = (w + 2 * p * q) / w
            k = n + 2 * j - 1
            a, b = mp.mpf(1), c
            for i in range(1, k + 1):
                a, b = b, ((2 * i + 1) * c * b - i * a) / (i + 1)
                if i % 500 == 0:
                    b, a = b / a, mp.mpf(1)
            return mp.sign((1 - d) - w * b / a)        # sign of f(k+1) - f(k), by (3) and (6)

        lo, hi = 1, 6 * j * j
        ok(sign_at(hi) < 0, "f falls for large n")
        last_plus = max((n for n in range(max(1, 2 * j * j - 40), 2 * j * j + 6 * j + 40) if sign_at(n) >= 0), default=None)
        ok(last_plus is not None and all(sign_at(n) < 0 for n in range(last_plus + 1, last_plus + 30)), "a change of sign near 2j^2")
        n0 = last_plus + 1
        ok(abs(n0 - 2 * j * j) <= 1600 * j, "|n_0 - 2j^2| <= 1600 j")
        rows.append(f"j = {j}: last n with f(k+1) >= f(k) near 2j^2 is {last_plus} = 2j^2 + {last_plus - 2 * j * j}")
    print("8. Theorem D, larger j, 60 digits (evidence, not exact; n only near 2j^2): " + "; ".join(rows) + ": ok")


if __name__ == "__main__":
    part1()
    part2()
    part3()
    part4()
    part5()
    part6()
    part7()
    part8()
    print(f"OK: {CHECKS} checks")
