#!/usr/bin/env python3
"""Reviewer's own check of the finite and numerical statements of PROOF_BROWNIAN.md (account D).
Imports nothing from problems/. Exact (Fractions) where marked, floating point elsewhere.

The analytic steps (Lemma 5, Propositions 6 and 7) are NOT reached by this program. What it does test:

 1. exact: the summation by parts (4), with C_M from its definition (maximum over integer partitions that majorize)
    and the numbers n_h counted on the path of the closest pair; C_M = 0 for M >= N.
 2. exact: real maximum C_M by a small quadratic program (all active sets), against the integer maximum:
    0 <= real - integer <= 2KN + K^2; homogeneity; formula (9); the case K = 2.
 3. the Taylor errors: a_h - 2 theta tanh(theta h) = O(theta^2), third difference - 2 theta^3 L'''(theta h) = O(theta^4).
 4. Proposition 3: -log E z^T of the game with units (path products; these are tested against the chain in the
    other program) converges to the exponents of (2) and (3) as delta -> 0, also with a player at 0 and for
    starts that are not exact multiples.
 5. Theorem 2 and the remarks: closed forms against (2), (3); means and variances.
 6. consequences of Theorem 1 for phi(T) = exp(-lambda T), which is convex:
      H_mu(x) <= E exp(-lambda T) <= H_nu(x)   for the controls "a merging tree of duels",
      H_mu(x) cosh(2ur) <= (H_mu(x + r d_p) + H_mu(x - r d_p))/2, and >= for nu   (pair p alone until |B| = r).
 7. deliberately wrong variants, which must fail.
"""
import math
import random
import sys
import time
from fractions import Fraction
from itertools import combinations

CHECKS = 0
FAILS = []


def ok(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        if len(FAILS) <= 20:
            print("FAIL:", msg)
    return cond


def logcosh(a):
    a = abs(a)
    return a + math.log1p(math.exp(-2 * a)) - math.log(2)


# ------------------------------------------------------------------ the game with units
def partitions(n, largest=None):
    if largest is None:
        largest = n
    if n == 0:
        yield ()
        return
    for first in range(min(n, largest), 0, -1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def majorizes(y, x):
    n = max(len(x), len(y))
    y = tuple(y) + (0,) * (n - len(y))
    x = tuple(x) + (0,) * (n - len(x))
    sy = sx = 0
    for a, b in zip(y, x):
        sy += a
        sx += b
        if sy < sx:
            return False
    return sy == sx


def path_top(state):
    st = sorted((v for v in state if v > 0), reverse=True)
    diffs = []
    while len(st) > 1:
        diffs.append(st[0] - st[1])
        st[0] += 1
        st[1] -= 1
        if st[1] == 0:
            st.pop(1)
        else:
            k = 1
            while k + 1 < len(st) and st[k] < st[k + 1]:
                st[k], st[k + 1] = st[k + 1], st[k]
                k += 1
    return diffs


def path_closest(state):
    st = sorted((v for v in state if v > 0), reverse=True)
    diffs = []
    while len(st) > 1:
        k = min(range(len(st) - 1), key=lambda q: st[q] - st[q + 1])
        diffs.append(st[k] - st[k + 1])
        st[k] += 1
        st[k + 1] -= 1
        if st[k + 1] == 0:
            st.pop(k + 1)
        st.sort(reverse=True)
    return diffs


def unit_exponent(diffs, theta):
    return sum(logcosh(theta * (g + 2)) - logcosh(theta * g) for g in diffs)


# ------------------------------------------------------------------ the real maximum C_M
def solve(mat, rhs):
    """Gaussian elimination; works for Fractions and floats; None if singular"""
    n = len(mat)
    a = [list(row) + [rhs[i]] for i, row in enumerate(mat)]
    exact = isinstance(a[0][0], Fraction)
    for col in range(n):
        piv = max(range(col, n), key=lambda q: abs(a[q][col]))
        if (a[piv][col] == 0) if exact else (abs(a[piv][col]) < 1e-11):
            return None
        a[col], a[piv] = a[piv], a[col]
        for q in range(col + 1, n):
            f = a[q][col] / a[col][col]
            if f:
                for c in range(col, n + 1):
                    a[q][c] -= f * a[col][c]
    out = [0] * n
    for q in range(n - 1, -1, -1):
        out[q] = (a[q][n] - sum(a[q][c] * out[c] for c in range(q + 1, n))) / a[q][q]
    return out


def constraints(k):
    """rows (vector, kind, index): partial sums >= X_j, y_j >= y_(j+1), y_K >= 0"""
    rows = []
    for j in range(1, k):
        rows.append(([1] * j + [0] * (k - j), "sum", j))
    for j in range(k - 1):
        rows.append(([0] * j + [1, -1] + [0] * (k - j - 2), "order", j))
    rows.append(([0] * (k - 1) + [1], "last", 0))
    return rows


_INV = {}


def kkt_inverses(k):
    """for floats: the inverse of the KKT matrix of every active set, once for each K"""
    if k in _INV:
        return _INV[k]
    rows = constraints(k)
    out = []
    for size in range(0, k):
        for sub in combinations(range(len(rows)), size):
            a = [[1.0] * k] + [[float(v) for v in rows[s][0]] for s in sub]
            m = k + len(a)
            mat = [[0.0] * m for _ in range(m)]
            for i in range(k):
                mat[i][i] = 2.0
            for q, row in enumerate(a):
                for i in range(k):
                    mat[i][k + q] = row[i]
                    mat[k + q][i] = row[i]
            cols = []
            singular = False
            for e in range(m):
                unit = [0.0] * m
                unit[e] = 1.0
                sol = solve(mat, unit)
                if sol is None:
                    singular = True
                    break
                cols.append(sol)
            if not singular:
                inv = [[cols[c][rw] for c in range(m)] for rw in range(k)]  # only the rows of y
                out.append((sub, inv))
    _INV[k] = (rows, out)
    return _INV[k]


def cm_real(x, m):
    """max of N^2 - sum y_i^2 - 2M sum (i-1) y_i over real y_1 >= ... >= y_K >= 0 with sum N that majorize x (floats)"""
    x = sorted(x, reverse=True)
    k, n = len(x), sum(x)
    if k == 1:
        return 0.0
    rows, invs = kkt_inverses(k)
    xs = [sum(x[:j]) for j in range(k + 1)]
    best = None
    tol = 1e-9 * max(1.0, n)
    for sub, inv in invs:
        rhs = [-2.0 * m * i for i in range(k)] + [float(n)] + [float(xs[rows[s][2]]) if rows[s][1] == "sum" else 0.0 for s in sub]
        y = [sum(inv[i][c] * rhs[c] for c in range(len(rhs))) for i in range(k)]
        run, good = 0.0, y[-1] >= -tol
        for j in range(k - 1):
            run += y[j]
            if run < xs[j + 1] - tol or y[j] < y[j + 1] - tol:
                good = False
                break
        if good:
            val = n * n - sum(v * v for v in y) - 2 * m * sum(i * v for i, v in enumerate(y))
            if best is None or val > best:
                best = val
    return best


def cm_real_exact(x, m):
    """the same with Fractions, every active set solved from scratch"""
    x = sorted(x, reverse=True)
    k, n = len(x), sum(x)
    rows = constraints(k)
    xs = [sum(x[:j]) for j in range(k + 1)]
    best = None
    for size in range(0, k):
        for sub in combinations(range(len(rows)), size):
            a = [[Fraction(1)] * k] + [[Fraction(v) for v in rows[s][0]] for s in sub]
            b = [Fraction(n)] + [Fraction(xs[rows[s][2]]) if rows[s][1] == "sum" else Fraction(0) for s in sub]
            size_m = k + len(a)
            mat = [[Fraction(0)] * size_m for _ in range(size_m)]
            for i in range(k):
                mat[i][i] = Fraction(2)
            for q, row in enumerate(a):
                for i in range(k):
                    mat[i][k + q] = row[i]
                    mat[k + q][i] = row[i]
            sol = solve(mat, [Fraction(-2) * m * i for i in range(k)] + b)
            if sol is None:
                continue
            y = sol[:k]
            if y[-1] < 0 or any(y[j] < y[j + 1] for j in range(k - 1)) or any(sum(y[:j]) < xs[j] for j in range(1, k)):
                continue
            val = n * n - sum(v * v for v in y) - 2 * m * sum(i * v for i, v in enumerate(y))
            if best is None or val > best:
                best = val
    return best


def cm_int(x, m, maj=None):
    n = sum(x)
    xs = tuple(sorted((v for v in x if v > 0), reverse=True))
    cand = maj if maj is not None else [y for y in partitions(n) if len(y) <= len(x) and majorizes(y, xs)]
    return max(n * n - sum(v * v for v in y) - 2 * m * sum(i * v for i, v in enumerate(y)) for y in cand)


# ------------------------------------------------------------------ the exponents of (2) and (3)
def simpson(f, a, b, panels):
    if b <= a:
        return 0.0
    h = (b - a) / panels
    s = f(a) + f(b)
    for q in range(1, panels):
        s += (4 if q % 2 else 2) * f(a + q * h)
    return s * h / 3


def exponent_mu(x, lam, panels=240, c0_factor=0.5):
    n = float(sum(x))
    u = math.sqrt(lam / 2)

    def integrand(m):
        t = math.tanh(u * m)
        return cm_real(x, m) * (-2 * u**3 * t * (1 - t * t))  # l''(M) = u^3 L'''(uM), L''' = -2 tanh sech^2

    return c0_factor * lam * cm_real(x, 0.0) + simpson(integrand, 0.0, n, panels)


def m_of(x_sorted, sigma):
    """the m >= 0 with sum_{i >= 2} (x_i - m)^+ = sigma"""
    rest = x_sorted[1:]
    tot = 0.0
    for j in range(1, len(rest) + 1):
        tot += rest[j - 1]
        m = (tot - sigma) / j
        nxt = rest[j] if j < len(rest) else 0.0
        if m >= nxt - 1e-12:
            return max(m, 0.0)
    return 0.0


def exponent_nu(x, lam, panels=2000, factor=2.0):
    xs = sorted((float(v) for v in x), reverse=True)
    n = sum(xs)
    u = math.sqrt(lam / 2)
    return factor * simpson(lambda s: u * math.tanh(u * (s - m_of(xs, s - xs[0]))), xs[0], n, panels)


def h_mu(x, lam):
    return math.exp(-exponent_mu(x, lam))


def h_nu(x, lam):
    return math.exp(-exponent_nu(x, lam))


# ------------------------------------------------------------------ tests
def test_summation_by_parts():
    rnd = random.Random(5)
    cnt = 0
    for n in range(2, 13):
        parts = list(partitions(n))
        for st in parts:
            if len(st) == 1:
                continue
            maj = [y for y in parts if majorizes(y, st)]
            c = [cm_int(st, m, maj) for m in range(0, n + 3)]
            ok(all(v == 0 for v in c[n:]) and all(v >= 0 for v in c) and c[0] == n * n - sum(v * v for v in st), f"C_M at {st}")
            diffs = path_closest(st)
            nh = [diffs.count(h) for h in range(n + 1)]
            ok(all(2 * nh[h] == c[h] - 2 * c[h + 1] + c[h + 2] for h in range(n + 1)), f"Corollary 6 at {st}")
            # any numbers a_h with a_(-1) = 0 and a_(-2) = -a_0
            a = {h: Fraction(rnd.randint(-50, 50), rnd.randint(1, 9)) for h in range(0, n + 3)}
            a[-1] = Fraction(0)
            a[-2] = -a[0]
            left = sum(nh[h] * a[h] for h in range(n + 1))
            right = c[0] * a[0] / 2 + sum(Fraction(c[h]) * (a[h] - 2 * a[h - 1] + a[h - 2]) for h in range(0, n + 3)) / 2
            ok(left == right, f"(4) at {st}")
            # without a_(-2) = -a_0 the identity must fail (for a_0 != 0 and C_0 != 0)
            a[-2] = -a[0] + 1
            wrong = c[0] * a[0] / 2 + sum(Fraction(c[h]) * (a[h] - 2 * a[h - 1] + a[h - 2]) for h in range(0, n + 3)) / 2
            ok(left != wrong, f"(4) with another a_(-2) should fail at {st}")
            cnt += 1
    return cnt


def test_real_against_integer():
    cnt = 0
    for n in range(2, 10):
        for st in partitions(n):
            k = len(st)
            if k == 1 or k > 4:
                continue
            for pad in (0, 1):
                x = st + (0,) * pad
                if len(x) > 4:
                    continue
                kk = len(x)
                for m in (Fraction(0), Fraction(1, 3), Fraction(1), Fraction(5, 2), Fraction(n, 2), Fraction(n)):
                    real = cm_real_exact(x, m)
                    ok(abs(cm_real(x, float(m)) - float(real)) < 1e-7 * (1 + n * n), f"float and exact quadratic program at {x}, M={m}")
                    if m.denominator == 1:
                        integer = cm_int(x, int(m))
                        ok(0 <= real - integer <= 2 * kk * n + kk * kk, f"real and integer maximum at {x}, M={m}: {real}, {integer}")
                    # homogeneity: C_(cM)(cx) = c^2 C_M(x)
                    ok(cm_real_exact(tuple(3 * v for v in x), 3 * m) == 9 * real, f"homogeneity at {x}, M={m}")
                    if m == 0:
                        ok(real == n * n - sum(v * v for v in x), f"C_0 at {x}")
                    if m >= n:
                        ok(real == 0, f"C_M = 0 for M >= N at {x}")
                    cnt += 1
                # a player with fortune 0 may be left out
                if pad == 1:
                    ok(all(cm_real_exact(x, m) == cm_real_exact(st, m) for m in (Fraction(1, 2), Fraction(2))), f"zero player at {x}")
    # the integer maximum of the scaled problem comes near the real one
    for x in ((3, 2, 1), (2, 2, 1), (4, 1, 1, 1), (5, 3)):
        n, k = sum(x), len(x)
        m = Fraction(1)
        real = cm_real_exact(x, m)
        for c in (2, 4, 6):
            integer = cm_int(tuple(c * v for v in x), c * m)
            ok(0 <= c * c * real - integer <= 2 * k * c * n + k * k, f"scaled integer maximum at {x}, c={c}")
            cnt += 1
    return cnt


def test_k2_and_equal():
    cnt = 0
    # K = 2: C_M = 2 x_2 (x_1 - M) for M <= x_1 - x_2, (N - M)^2/2 above; both exponents = log cosh(uN) - log cosh(u(x_1 - x_2))
    for x1, x2 in ((3, 1), (2, 2), (7, 2), (5, 4)):
        n = x1 + x2
        for m in (Fraction(0), Fraction(1, 2), Fraction(x1 - x2), Fraction(x1 - x2) + Fraction(1, 3), Fraction(n)):
            want = 2 * x2 * (x1 - m) if m <= x1 - x2 else (n - m) ** 2 / 2
            ok(cm_real_exact((x1, x2), m) == want, f"K=2 C_M at {(x1, x2)}, M={m}")
        for lam in (0.3, 2.0):
            u = math.sqrt(lam / 2)
            want = logcosh(u * n) - logcosh(u * (x1 - x2))
            ok(abs(exponent_mu((x1, x2), lam, panels=2000) - want) < 2e-7 * (1 + want), f"(2) for K=2 at {(x1, x2)}, lambda={lam}")
            ok(abs(exponent_nu((x1, x2), lam) - want) < 2e-7 * (1 + want), f"(3) for K=2 at {(x1, x2)}, lambda={lam}")
            cnt += 2
    # equal fortunes: (9), Theorem 2
    for k in range(2, 5):
        n = Fraction(k)  # N = K, every fortune 1
        x = (1,) * k
        gk = {q: n / (q * (q - 1) // 2) for q in range(2, k + 1)}
        gk[k + 1] = Fraction(0)
        for q in range(2, k + 1):
            for m in (gk[q + 1], (gk[q] + gk[q + 1]) / 2, gk[q]):
                want = n * n - (n + m * (q * (q - 1) // 2)) ** 2 / q + m * m * q * (q - 1) * (2 * q - 1) / 6
                ok(cm_real_exact(x, m) == want, f"(9) at K={k}, k={q}, M={m}")
                cnt += 1
        for lam in (0.2, 1.0, 5.0):
            u = math.sqrt(lam / 2)
            want_mu = sum((q * (q - 1) // 2) * logcosh(u * float(gk[q])) for q in range(2, k + 1))
            want_nu = (2 - 2 / k) * logcosh(u * k)
            got_mu, got_nu = exponent_mu(x, lam, panels=1200), exponent_nu(x, lam)
            ok(abs(got_mu - want_mu) < 1e-6 * (1 + want_mu), f"Theorem 2, mu, K={k}, lambda={lam}: {got_mu} {want_mu}")
            ok(abs(got_nu - want_nu) < 1e-6 * (1 + want_nu), f"Theorem 2, nu, K={k}, lambda={lam}: {got_nu} {want_nu}")
            # wrong variants
            ok(abs(got_nu - (2 - 1 / k) * logcosh(u * k)) > 1e-3, "wrong exponent 2 - 1/K should fail")
            if k >= 3:
                wrong_mu = sum((q * (q - 1) // 2) * logcosh(u * k / ((q + 1) * q // 2)) for q in range(2, k + 1))
                ok(abs(got_mu - wrong_mu) > 1e-3, "wrong g_k should fail")
            ok(abs(exponent_mu(x, lam, panels=1200, c0_factor=1.0) - want_mu) > 1e-3, "(2) with lambda C_0 should fail")
            ok(abs(exponent_nu(x, lam, factor=1.0) - want_nu) > 1e-3, "(3) without the factor 2 should fail")
            cnt += 2
        # means and variances from the closed forms, by differences at small lambda (cumulants of T)
        def cum(f):
            e = 1e-2
            f1, f2, f3 = f(e), f(2 * e), f(3 * e)  # f(lam) = -log E exp(-lam T) = k1 lam - k2 lam^2/2 + k3 lam^3/6 ...
            k1 = (3 * f1 - 1.5 * f2 + f3 / 3) / e
            k2 = -(-5 * f1 + 4 * f2 - f3) / (e * e)
            return k1, k2
        f_mu = lambda lam: sum((q * (q - 1) // 2) * logcosh(math.sqrt(lam / 2) * float(gk[q])) for q in range(2, k + 1))
        f_nu = lambda lam: (2 - 2 / k) * logcosh(math.sqrt(lam / 2) * k)
        nn = float(n)
        mean = (1 - 1 / k) * nn * nn / 2
        var_mu = nn**4 / 24 * sum((q * (q - 1) / 2) ** -3 for q in range(2, k + 1))
        var_nu = nn**4 / 12 * (1 - 1 / k)
        for f, var, name in ((f_mu, var_mu, "mu"), (f_nu, var_nu, "nu")):
            k1, k2 = cum(f)
            ok(abs(k1 - mean) < 2e-3 * mean and abs(k2 - var) < 3e-2 * var, f"mean and variance under {name}, K={k}: {k1} {mean} {k2} {var}")
            cnt += 1
    return cnt


def test_taylor():
    worst1 = worst3 = 0.0
    for theta in (0.2, 0.05, 0.01):
        for h in range(0, int(12 / theta)):
            a = lambda q: logcosh(theta * (q + 2)) - logcosh(theta * q) if q >= 0 else (0.0 if q == -1 else -(logcosh(2 * theta)))
            t = math.tanh(theta * h)
            e1 = abs(a(h) - 2 * theta * t) / theta**2
            third = a(h) - 2 * a(h - 1) + a(h - 2)
            e3 = abs(third - 2 * theta**3 * (-2 * t * (1 - t * t))) / theta**4
            worst1, worst3 = max(worst1, e1), max(worst3, e3)
    ok(worst1 <= 2.0 + 1e-9, f"a_h = 2 theta tanh(theta h) + O(theta^2): constant {worst1}")
    ok(worst3 <= 5.0, f"third difference = 2 theta^3 L''' + O(theta^4): constant {worst3}")
    return worst1, worst3


def test_limits():
    rows = []
    starts = [((1, 1, 1), None), ((3, 2, 1), None), ((5, 3, 1), None), ((4, 3, 2, 1), None), ((6, 1, 1, 1), None),
              ((2, 2, 1, 1), None), ((3, 2, 0), (0, -1, 1)), ((2, 2, 1), (1, -2, 1)), ((5, 5, 2), (-1, 2, -1))]
    for x, shift in starts:
        for lam in (0.5, 3.0):
            e_mu, e_nu = exponent_mu(x, lam, panels=1600), exponent_nu(x, lam, panels=4000)
            errs = []
            for scale in (8, 32, 128, 512):
                state = [scale * v for v in x]
                if shift:
                    state = [v + s for v, s in zip(state, shift)]
                theta = math.acosh(math.exp(lam / scale**2)) / 2
                errs.append((abs(unit_exponent(path_closest(state), theta) - e_mu), abs(unit_exponent(path_top(state), theta) - e_nu)))
            for which, name, limit in ((0, "mu", e_mu), (1, "nu", e_nu)):
                e = [v[which] for v in errs]
                ok(e[-1] < 4e-3 * (1 + limit), f"limit {name} at {x}, lambda={lam}: errors {e}")
                ok(all(e[q + 1] < 0.45 * e[q] or e[q + 1] < 2e-6 for q in range(3)), f"rate of the limit {name} at {x}, lambda={lam}: errors {e}")
            # the mean: exponent/lambda -> (N^2 - |x|^2)/2 as lambda -> 0, and Jensen
            n = sum(x)
            mean = (n * n - sum(v * v for v in x)) / 2
            ok(e_mu <= lam * mean * (1 + 1e-9) and e_nu <= e_mu * (1 + 1e-7), f"order of the exponents at {x}, lambda={lam}")
            rows.append((x, lam, e_mu, e_nu, errs[-1]))
        small = 1e-4
        n = sum(x)
        mean = (n * n - sum(v * v for v in x)) / 2
        ok(abs(exponent_mu(x, small, panels=400) / small - mean) < 2e-3 * mean and abs(exponent_nu(x, small) / small - mean) < 2e-3 * mean, f"mean at {x}")
    return rows


def duel_trees(values):
    """Laplace exponents of all merging trees: sum over duels of log cosh(u(a+b)) - log cosh(u(a-b)), as pairs (a, b)"""
    if len(values) == 1:
        yield []
        return
    for i, j in combinations(range(len(values)), 2):
        rest = [v for q, v in enumerate(values) if q not in (i, j)] + [values[i] + values[j]]
        for tree in duel_trees(rest):
            yield [(values[i], values[j])] + tree


def test_controls():
    rnd = random.Random(11)
    cnt = 0
    slack = []
    for trial in range(28):
        k = 3 if trial % 2 == 0 else 4
        x = [rnd.uniform(0.2, 3.0) for _ in range(k)]
        if trial % 7 == 0:
            x[1] = x[0]  # a tie
        lam = rnd.choice((0.3, 1.0, 4.0))
        u = math.sqrt(lam / 2)
        emu, enu = exponent_mu(x, lam, panels=480), exponent_nu(x, lam)
        ok(enu <= emu + 1e-7, f"nu against mu at {x}")
        for tree in duel_trees(x):
            e = sum(logcosh(u * (a + b)) - logcosh(u * abs(a - b)) for a, b in tree)
            ok(enu - 1e-6 <= e <= emu + 1e-6, f"a merging tree between the two laws at {x}, lambda={lam}: {enu} {e} {emu}")
            slack.append((min(e - enu, emu - e), [round(v, 4) for v in x], lam, [(round(a, 4), round(b, 4)) for a, b in tree]))
            cnt += 1
        # one pair alone until |B| = r
        for _ in range(3):
            i, j = rnd.sample(range(k), 2)
            r = min(x[i], x[j]) * rnd.choice((0.1, 0.5, 1.0))  # r = min: a player dies at one end
            xp, xm = list(x), list(x)
            xp[i] += r
            xp[j] -= r
            xm[i] -= r
            xm[j] += r
            xp = [max(v, 0.0) for v in xp]
            xm = [max(v, 0.0) for v in xm]
            c = math.cosh(2 * u * r)
            hm = (math.exp(-exponent_mu(xp, lam, panels=480)) + math.exp(-exponent_mu(xm, lam, panels=480))) / 2
            hn = (math.exp(-exponent_nu(xp, lam)) + math.exp(-exponent_nu(xm, lam))) / 2
            ok(math.exp(-emu) * c <= hm * (1 + 2e-6), f"one pair, mu, at {x}, pair {(i, j)}, r={r}: {math.exp(-emu) * c} {hm}")
            ok(math.exp(-enu) * c >= hn * (1 - 2e-6), f"one pair, nu, at {x}, pair {(i, j)}, r={r}: {math.exp(-enu) * c} {hn}")
            cnt += 2
    return cnt, slack


def test_wrong_variants():
    """the tests of part 6 with mu and nu exchanged must fail somewhere"""
    rnd = random.Random(3)
    bad_tree = bad_pair_mu = bad_pair_nu = 0
    for _ in range(10):
        x = [rnd.uniform(0.3, 3.0) for _ in range(3)]
        lam = 1.0
        u = math.sqrt(lam / 2)
        emu, enu = exponent_mu(x, lam, panels=480), exponent_nu(x, lam)
        for tree in duel_trees(x):
            e = sum(logcosh(u * (a + b)) - logcosh(u * abs(a - b)) for a, b in tree)
            if not (emu - 1e-6 <= e <= enu + 1e-6):
                bad_tree += 1
        i, j = rnd.sample(range(3), 2)
        r = 0.5 * min(x[i], x[j])
        xp, xm = list(x), list(x)
        xp[i] += r
        xp[j] -= r
        xm[i] -= r
        xm[j] += r
        c = math.cosh(2 * u * r)
        if not math.exp(-enu) * c <= (math.exp(-exponent_nu(xp, lam)) + math.exp(-exponent_nu(xm, lam))) / 2 * (1 + 2e-6):
            bad_pair_nu += 1
        if not math.exp(-emu) * c >= (math.exp(-exponent_mu(xp, lam, panels=480)) + math.exp(-exponent_mu(xm, lam, panels=480))) / 2 * (1 - 2e-6):
            bad_pair_mu += 1
    ok(bad_tree > 0, "exchanged laws: the merging trees should fail")
    ok(bad_pair_nu > 0, "exchanged laws: the one-pair inequality for nu should fail")
    ok(bad_pair_mu > 0, "exchanged laws: the one-pair inequality for mu should fail")
    return bad_tree, bad_pair_mu, bad_pair_nu


def main():
    t0 = time.time()
    c = test_summation_by_parts()
    print(f"1. (4), Corollary 6 and C_M = 0 for M >= N, exact, at {c} states with N <= 12  [{time.time() - t0:.1f}s]")
    c = test_real_against_integer()
    print(f"2. real against integer maximum, homogeneity, zero players: {c} cases, exact  [{time.time() - t0:.1f}s]")
    c = test_k2_and_equal()
    print(f"2./5. K = 2, formula (9), Theorem 2, means and variances: {c} cases  [{time.time() - t0:.1f}s]")
    w1, w3 = test_taylor()
    print(f"3. Taylor errors: |a_h - 2 theta tanh| <= {w1:.3f} theta^2, |third difference - 2 theta^3 L'''| <= {w3:.3f} theta^4  [{time.time() - t0:.1f}s]")
    rows = test_limits()
    for x, lam, e_mu, e_nu, err in rows:
        print(f"4. start {x}, lambda {lam}: exponent (2) {e_mu:.8f}, (3) {e_nu:.8f}; units at scale 512 differ by {err[0]:.2e}, {err[1]:.2e}")
    print(f"   [{time.time() - t0:.1f}s]")
    c, slack = test_controls()
    print(f"6. {c} comparisons with explicit controls (merging trees, one pair until |B| = r); least slack {min(slack)[0]:.3e} at start {min(slack)[1]}, lambda {min(slack)[2]}, duels {min(slack)[3]}  [{time.time() - t0:.1f}s]")
    b = test_wrong_variants()
    print(f"7. exchanged laws are caught: {b}  [{time.time() - t0:.1f}s]")
    print(f"checks: {CHECKS}, failures: {len(FAILS)}, time {time.time() - t0:.1f}s")
    if FAILS:
        print("FAILED")
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
