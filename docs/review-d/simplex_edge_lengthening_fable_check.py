"""Independent check of problems/simplex_edge_lengthening/PROOF.md (review by account D, helper on Fable).

Run from the repository root:
    uv run python docs/review-d/simplex_edge_lengthening_fable_check.py

Nothing is imported from the repository.  result.json is read as data only (its ranges are recounted).

How each statement is tested
  exact      = rational arithmetic only (Fraction / int); squared volumes come from the Cayley-Menger determinant,
               Gram matrices from the squared edges, circumradius from the definition (the point at equal distance).
  bounds     = irrational numbers (roots) are enclosed between two rationals that differ by 10^-60 or less; a
               determinant of such a matrix is enclosed with |det(A+E)-det(A)| <= k |E| (|A|+|E|)^(k-1); an
               inequality counts only if it holds for the whole enclosure.  These are rigorous.
  numeric    = mpmath with 40 digits and a tolerance; not rigorous.  Used only for Theorem 3 (b) (the Jacobian, the
               hyperbolic areas) and for one matrix inequality in Proposition 4.
The last line gives the number of checks and of failures; the exit code is 1 if any check failed.
"""

from __future__ import annotations

import json
import math
import random
import sys
import time
from fractions import Fraction as Fr
from itertools import combinations, product
from math import factorial, gcd, isqrt, lcm
from pathlib import Path

import mpmath as mp

DIG = 60
CHECKS = 0
FAILS: list[str] = []
PER_SECTION: dict[str, list[int]] = {}
SECTION = "start"


def section(name: str) -> None:
    global SECTION
    SECTION = name
    PER_SECTION.setdefault(name, [0, 0])


def ok(condition: bool, label: str) -> bool:
    global CHECKS
    CHECKS += 1
    PER_SECTION[SECTION][0] += 1
    if not condition:
        PER_SECTION[SECTION][1] += 1
        FAILS.append(f"{SECTION}: {label}")
        if len(FAILS) <= 40:
            print(f"| FAIL {SECTION}: {label}")
    return bool(condition)


# ---------------------------------------------------------------- exact linear algebra

def to_int(M):
    L = 1
    for row in M:
        for x in row:
            if isinstance(x, Fr):
                L = lcm(L, x.denominator)
    return [[int(x * L) for x in row] for row in M], L


def det_int(a):
    a = [row[:] for row in a]
    n = len(a)
    if n == 0:
        return 1
    sign, prev = 1, 1
    for k in range(n - 1):
        if a[k][k] == 0:
            for r in range(k + 1, n):
                if a[r][k] != 0:
                    a[k], a[r] = a[r], a[k]
                    sign = -sign
                    break
            else:
                return 0
        p = a[k][k]
        rk = a[k]
        for i in range(k + 1, n):
            ri = a[i]
            f = ri[k]
            for j in range(k + 1, n):
                ri[j] = (ri[j] * p - f * rk[j]) // prev
        prev = p
    return sign * a[n - 1][n - 1]


def det(M) -> Fr:
    a, L = to_int(M)
    return Fr(det_int(a), L ** len(a))


def lead_minors(M) -> list[Fr]:
    """Leading principal minors, in order; stops after the first zero."""
    a, L = to_int(M)
    n, out, prev = len(a), [], 1
    for k in range(n):
        p = a[k][k]
        out.append(Fr(p, L ** (k + 1)))
        if p == 0:
            break
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[i][j] * p - a[i][k] * a[k][j]) // prev
        prev = p
    return out


def is_pd(M) -> bool:
    m = lead_minors(M)
    return len(m) == len(M) and all(x > 0 for x in m)


def solve(A, b):
    n = len(A)
    a = [[Fr(x) for x in A[i]] + [Fr(b[i])] for i in range(n)]
    for k in range(n):
        piv = next(r for r in range(k, n) if a[r][k] != 0)
        a[k], a[piv] = a[piv], a[k]
        inv = 1 / a[k][k]
        a[k] = [x * inv for x in a[k]]
        for i in range(n):
            if i != k and a[i][k] != 0:
                f = a[i][k]
                a[i] = [x - f * y for x, y in zip(a[i], a[k])]
    return [a[i][n] for i in range(n)]


def inertia(M) -> tuple[int, int, int]:
    """(positive, negative, zero) eigenvalues of a rational symmetric matrix, exactly: characteristic polynomial by
    Faddeev-LeVerrier, then Descartes' rule, which is exact because all roots are real."""
    n = len(M)
    M = [[Fr(x) for x in row] for row in M]
    coeff = [Fr(1)]
    Mk = [[Fr(int(i == j)) for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        AM = [[sum(M[i][r] * Mk[r][j] for r in range(n)) for j in range(n)] for i in range(n)]
        ck = -sum(AM[i][i] for i in range(n)) / k
        coeff.append(ck)
        Mk = [[AM[i][j] + (ck if i == j else 0) for j in range(n)] for i in range(n)]
    zero = 0
    while zero < n and coeff[n - zero] == 0:
        zero += 1

    def changes(c):
        s = [x for x in c if x != 0]
        return sum(1 for u, v in zip(s, s[1:]) if (u > 0) != (v > 0))

    pos = changes(coeff)
    neg = changes([c * (-1) ** (n - k) for k, c in enumerate(coeff)])
    assert pos + neg + zero == n, "inertia"
    return pos, neg, zero


# ---------------------------------------------------------------- rational enclosures

def iroot(N: int, k: int) -> int:
    if N < 2 or k == 1:
        return N
    if k == 2:
        return isqrt(N)
    x = 1 << ((N.bit_length() + k - 1) // k)
    while True:
        y = ((k - 1) * x + N // x ** (k - 1)) // k
        if y >= x:
            return x
        x = y


def root_bounds(x, k: int, P: int = DIG) -> tuple[Fr, Fr]:
    """lo <= x^(1/k) <= hi, with lo == hi when the root is rational."""
    x = Fr(x)
    assert x >= 0
    if k == 1:
        return x, x
    a, b = x.numerator, x.denominator
    s = 10 ** P
    N = a * b ** (k - 1) * s ** k
    r = iroot(N, k)
    if r ** k == N:
        return Fr(r, b * s), Fr(r, b * s)
    return Fr(r, b * s), Fr(r + 1, b * s)


def det_bounds(mid, rad) -> tuple[Fr, Fr]:
    k = len(mid)
    alpha = sum(abs(x) for row in mid for x in row)
    eps = sum(x for row in rad for x in row)
    d = det(mid)
    err = k * eps * (alpha + eps) ** (k - 1)
    return d - err, d + err


def minors_bounds(mid, rad) -> list[tuple[Fr, Fr]]:
    return [det_bounds([r[:k] for r in mid[:k]], [r[:k] for r in rad[:k]]) for k in range(1, len(mid) + 1)]


# ---------------------------------------------------------------- simplices from squared edges

def cm_matrix(D):
    k = len(D)
    return [[0] + [1] * k] + [[1] + list(D[i]) for i in range(k)]


def vol2(D) -> Fr:
    """Squared volume from the Cayley-Menger determinant."""
    n = len(D) - 1
    return Fr((-1) ** (n + 1)) * det(cm_matrix(D)) / (2 ** n * factorial(n) ** 2)


def gram(D):
    n = len(D) - 1
    return [[(Fr(D[0][j]) + D[0][k] - D[j][k]) / 2 for k in range(1, n + 1)] for j in range(1, n + 1)]


def is_simplex(D) -> bool:
    return is_pd(gram(D))


def circ2(D) -> Fr:
    """Squared circumradius from the definition: the point c = sum a_j (y_j - y_0) with |c| = |c - (y_j - y_0)|."""
    G = gram(D)
    n = len(G)
    a = solve(G, [G[j][j] / 2 for j in range(n)])
    return sum(a[j] * G[j][j] for j in range(n)) / 2


def facet(D, i):
    idx = [j for j in range(len(D)) if j != i]
    return [[D[a][b] for b in idx] for a in idx]


def alt2(D, V2=None) -> list[Fr]:
    """Squared altitudes from V = h_i * V(facet_i) / n."""
    n = len(D) - 1
    V2 = vol2(D) if V2 is None else V2
    return [n * n * V2 / vol2(facet(D, i)) for i in range(n + 1)]


def alt0_from_distance(D) -> Fr:
    """Squared distance from y_0 to the hyperplane through the other vertices: min a^T G a with sum a = 1."""
    G = gram(D)
    x = solve(G, [1] * len(G))
    return 1 / sum(x)


def reg_D(n, e2=Fr(1)):
    return [[Fr(0) if i == j else Fr(e2) for j in range(n + 1)] for i in range(n + 1)]


def epow(E, k):
    return [[x ** k for x in row] for row in E]


def sym(n, values):
    """Symmetric zero-diagonal (n+1)x(n+1) matrix from the list of values in the order of combinations."""
    M = [[Fr(0)] * (n + 1) for _ in range(n + 1)]
    for (i, j), v in zip(combinations(range(n + 1), 2), values, strict=True):
        M[i][j] = M[j][i] = Fr(v)
    return M


def offdiag(M):
    n = len(M)
    return [M[i][j] for i in range(n) for j in range(i + 1, n)]


RHO2 = {n: Fr(n, 2 * (n + 1)) for n in range(1, 9)}
ETA2 = {n: Fr(n + 1, 2 * n) for n in range(1, 9)}
VSTAR2 = {n: Fr(n + 1, 2 ** n * factorial(n) ** 2) for n in range(0, 9)}


# ---------------------------------------------------------------- A. constants of the regular simplex

def check_constants() -> None:
    section("A constants")
    for n in range(1, 8):
        D = reg_D(n)
        V2 = vol2(D)
        ok(V2 == VSTAR2[n], f"V_*^2 n={n}")
        ok(circ2(D) == RHO2[n], f"rho^2 = n/(2(n+1)), n={n}")
        h2 = alt2(D)
        ok(all(h == ETA2[n] for h in h2), f"eta^2 = (n+1)/(2n), n={n}")
        ok(alt0_from_distance(D) == ETA2[n], f"eta^2 as a distance, n={n}")
        ok(4 * RHO2[n] * ETA2[n] == 1, f"2 rho eta = 1, n={n}")
        # inradius: r = n V / (sum of facet volumes) = eta/(n+1) since all facets are equal
        A2 = vol2(facet(D, 0))
        ok(n * n * V2 / ((n + 1) ** 2 * A2) == ETA2[n] / (n + 1) ** 2, f"r_* = eta/(n+1), n={n}")
        ok(det(gram(D)) == factorial(n) ** 2 * V2, f"det Gram = (n! V)^2, regular n={n}")


# ---------------------------------------------------------------- B. Lemma 1

def check_lemma1(rng) -> None:
    section("B Lemma 1")
    negative_weights = 0
    wrong_sign_noticed = 0
    for n in range(1, 7):
        done = 0
        while done < 12:
            pts = [[Fr(rng.randint(-9, 9)) for _ in range(n)] for _ in range(n + 1)]
            E = [[pts[j][c] - pts[0][c] for c in range(n)] for j in range(1, n + 1)]
            if det(E) == 0:
                continue
            done += 1
            o_rel = solve([[2 * x for x in row] for row in E], [sum(x * x for x in row) for row in E])
            o = [pts[0][c] + o_rel[c] for c in range(n)]
            Q2 = sum(x * x for x in o_rel)
            ok(all(sum((p[c] - o[c]) ** 2 for c in range(n)) == Q2 for p in pts), f"circumcentre n={n}")
            D = [[sum((p[c] - q[c]) ** 2 for c in range(n)) for q in pts] for p in pts]
            ok(circ2(D) == Q2, f"circ2 agrees with coordinates n={n}")
            ok(Q2 == -det(D) / (2 * det(cm_matrix(D))), f"R^2 = -det D / (2 det CM), n={n}")
            for _ in range(4):
                l = [Fr(rng.randint(-30, 30), rng.randint(1, 7)) for _ in range(n)]
                l.append(1 - sum(l))
                lhs = sum(l[i] * l[j] * D[i][j] for i in range(n + 1) for j in range(i + 1, n + 1))
                y = [sum(l[i] * pts[i][c] for i in range(n + 1)) - o[c] for c in range(n)]
                dist2 = sum(x * x for x in y)
                ok(lhs == Q2 - dist2, f"identity of Lemma 1, n={n}")
                ok(lhs <= Q2, f"Q^2 is the maximum, n={n}")
                if dist2 != 0 and lhs != Q2 + dist2:
                    wrong_sign_noticed += 1
            # barycentric coordinates of the circumcentre: sum lam_i y_i = o, sum lam_i = 1
            lam_rest = solve([[E[j][c] for j in range(n)] for c in range(n)], o_rel)
            lam = [1 - sum(lam_rest)] + lam_rest
            lhs = sum(lam[i] * lam[j] * D[i][j] for i in range(n + 1) for j in range(i + 1, n + 1))
            ok(lhs == Q2, f"the maximum is attained at the circumcentre, n={n}")
            negative_weights += any(x < 0 for x in lam)
    ok(negative_weights > 0, "some circumcentres have a negative weight (so Lemma 3 needs real weights)")
    ok(wrong_sign_noticed > 0, "WRONG VARIANT noticed: Lemma 1 with + in place of -")
    print(f"| B: circumcentres with a negative barycentric weight: {negative_weights}")


# ---------------------------------------------------------------- C. Lemma 2

def series_coeffs(s: Fr, N: int) -> list[Fr]:
    """Taylor coefficients f_0..f_N of (1-b)^s from (1-b) f' = -s f, f(0) = 1."""
    f = [Fr(1)]
    for k in range(N):
        f.append((k - s) * f[k] / (k + 1))
    return f


def check_lemma2() -> None:
    section("C Lemma 2")
    N = 48
    for s in [Fr(1, 2), Fr(1, 3), Fr(2, 3), Fr(1, 4), Fr(3, 4), Fr(1, 10), Fr(9, 10), Fr(1, 100), Fr(99, 100)]:
        f = series_coeffs(s, N + 2)
        a = [Fr(0)] + [-f[k] for k in range(1, N + 3)]
        closed = [Fr(0), s]
        for k in range(2, N + 3):
            closed.append(closed[-1] * (k - 1 - s) / k)
        ok(a == closed, f"a_k = s(1-s)...(k-1-s)/k!, s={s}")
        ok(a[1] == s and all(x > 0 for x in a[1:]), f"a_1 = s, a_k > 0, s={s}")
        # 1 - sum_{k<=K} a_k = prod_{j<=K} (1 - s/j), which is positive and tends to 0 (it is < exp(-s H_K))
        part, prod_ = Fr(0), Fr(1)
        good = True
        for k in range(1, N + 3):
            part += a[k]
            prod_ *= 1 - s / k
            good &= (1 - part == prod_) and prod_ > 0
        ok(good, f"1 - partial sum of a_k = prod (1 - s/j), s={s}")
        g = [a[j + 2] / a[2] for j in range(N + 1)]
        ok(g[0] == 1 and all(x > 0 for x in g), f"g_0 = 1, g_j > 0, s={s}")
        ok(all(g[j + 1] / g[j] == Fr(j + 2 - s) / (j + 3) for j in range(N)), f"g_(j+1)/g_j = (j+2-s)/(j+3), s={s}")
        ok(all(g[j] ** 2 <= g[j - 1] * g[j + 1] for j in range(1, N)), f"g log-convex, s={s}")
        # 1/G = 1 - B
        beta = [Fr(0)]
        for k in range(1, N + 1):
            beta.append(g[k] - sum(beta[j] * g[k - j] for j in range(1, k)))
        ok(all(x >= 0 for x in beta) and beta[1] == g[1] > 0, f"Kaluza: beta_j >= 0, s={s}")
        ok(all(beta[j] <= g[j] for j in range(1, N + 1)), f"beta_j <= g_j (so B converges on |b| <= 1), s={s}")
        G1 = (1 - s) / a[2]
        ok(sum(beta) < 1 - 1 / G1, f"partial sums of B(1) below 1 - 1/G(1) < 1, s={s}")
        # square root of G as a formal series, and the binomial series in B
        h = [Fr(1)]
        for k in range(1, N + 1):
            h.append((g[k] - sum(h[i] * h[k - i] for i in range(1, k))) / 2)
        ok(all(x >= 0 for x in h), f"sqrt(G) has coefficients >= 0, s={s}")
        ok(all(sum(h[i] * h[k - i] for i in range(k + 1)) == g[k] for k in range(N + 1)), f"sqrt(G)^2 = G, s={s}")
        comp = [Fr(0)] * (N + 1)
        power = [Fr(1)] + [Fr(0)] * N
        for j in range(N + 1):
            c = Fr(math.comb(2 * j, j), 4 ** j)
            for k in range(N + 1):
                comp[k] += c * power[k]
            power = [sum(power[i] * beta[k - i] for i in range(k + 1)) for k in range(N + 1)]
        ok(comp == h, f"sum binom(2j,j) 4^-j B^j = sqrt(G) to order {N}, s={s}")
        # kappa = sqrt(a_2/(1-s)) b sqrt(G):  c_1^2 = a_2/(1-s) = s/2;  kappa(1)^2 = (a_2/(1-s)) G(1) = 1
        ok(a[2] / (1 - s) == s / 2 and (a[2] / (1 - s)) * G1 == 1, f"c_1^2 = s/2 and kappa(1) = 1, s={s}")
        ok(sum(h) ** 2 < G1, f"partial sums of kappa(1) below 1, s={s}")
        # (1-s) kappa^2 = a_2 b^2 G = sum_{k>=2} a_k b^k : coefficientwise
        ok(all(a[2] * g[j] == a[j + 2] for j in range(N + 1)), f"(1-s) kappa^2 = sum_(k>=2) a_k b^k, s={s}")
        # the only zero: (1-b)^s < 1 - s b for b != 0 in [-1, 1]  <=>  (1-b)^p < (1 - p b/q)^q
        p, q = s.numerator, s.denominator
        grid = [Fr(k, 40) for k in range(-40, 41)]
        ok(all(((1 - b) ** p < (1 - s * b) ** q) == (b != 0) for b in grid), f"kappa(b) = 0 only at b = 0, s={s}")
    # the series against the function, where the function is rational
    for s, pts in [(Fr(1, 2), [Fr(3, 4), Fr(5, 9), Fr(-9, 16), Fr(-5, 4) / 2, Fr(-1)]), (Fr(1, 3), [Fr(7, 8), Fr(19, 27), Fr(-37, 64)]), (Fr(2, 3), [Fr(7, 8), Fr(19, 27)])]:
        K = 400
        f = series_coeffs(s, K)
        for b in pts:
            lo, hi = root_bounds((1 - b) ** s.numerator, s.denominator)
            part = sum(-f[k] * b ** k for k in range(1, K + 1))
            tail = abs(b) ** (K + 1) / (1 - abs(b)) if abs(b) < 1 else Fr(1)  # a_k <= 1; at |b| = 1 the tail is < 1 - partial(1)
            if abs(b) == 1:
                tail = 1 - sum(-f[k] for k in range(1, K + 1))
            ok(part - tail <= 1 - lo and 1 - hi <= part + tail, f"series of 1-(1-b)^s at b={b}, s={s}")
    # wrong variants
    a_bad = [-x for x in series_coeffs(Fr(3, 2), 6)[1:]]
    ok(any(x < 0 for x in a_bad), "WRONG VARIANT noticed: a_k > 0 fails for s = 3/2")
    gbad = [Fr(1, factorial(j)) for j in range(12)]  # log-concave
    beta = [Fr(0)]
    for k in range(1, 12):
        beta.append(gbad[k] - sum(beta[j] * gbad[k - j] for j in range(1, k)))
    ok(any(x < 0 for x in beta), "WRONG VARIANT noticed: Kaluza's conclusion fails for a log-concave sequence")


# ---------------------------------------------------------------- D. Lemma 3

def unit_vector(rng, k):
    """A rational unit vector in R^k (stereographic)."""
    if k == 1:
        return [Fr(rng.choice([-1, 1]))]
    p = [Fr(rng.randint(-4, 4), rng.randint(1, 3)) for _ in range(k - 1)]
    q = sum(x * x for x in p)
    return [2 * x / (q + 1) for x in p] + [(q - 1) / (q + 1)]


def lemma3_value_upper(B, l, p, q):
    """Rigorous upper bound of sum_{i,j} l_i l_j (1-b_ij)^(p/q), and whether it is exact."""
    m = len(B)
    total = Fr(0)
    for i in range(m):
        for j in range(m):
            if i == j:
                continue
            lo, hi = root_bounds((1 - B[i][j]) ** p, q)
            w = l[i] * l[j]
            total += w * (hi if w >= 0 else lo)
    return total


def lemma3_kappa_lower(B, l, p, q):
    """Rigorous lower bound of sum l_i l_j kappa(b_ij)^2, kappa^2 = (1 - (1-b)^s - s b)/(1-s)."""
    m, s = len(B), Fr(p, q)
    total = Fr(0)
    for i in range(m):
        for j in range(m):
            lo, hi = root_bounds((1 - B[i][j]) ** p, q)
            k_lo, k_hi = (1 - hi - s * B[i][j]) / (1 - s), (1 - lo - s * B[i][j]) / (1 - s)
            w = l[i] * l[j]
            total += w * (k_lo if w >= 0 else k_hi)
    return total


def float_solve(A, b):
    n = len(A)
    a = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for k in range(n):
        piv = max(range(k, n), key=lambda r: abs(a[r][k]))
        if abs(a[piv][k]) < 1e-12:
            return None
        a[k], a[piv] = a[piv], a[k]
        for i in range(n):
            if i != k:
                f = a[i][k] / a[k][k]
                a[i] = [x - f * y for x, y in zip(a[i], a[k])]
    return [a[i][n] / a[i][i] for i in range(n)]


def check_lemma3(rng) -> None:
    section("D Lemma 3")
    exps = [(1, 2), (1, 3), (2, 3), (1, 4), (3, 4)]
    mats = []
    for m in range(2, 8):
        mats.append(("identity", [[Fr(int(i == j)) for j in range(m)] for i in range(m)]))
        for k in range(1, m + 1):
            for _ in range(2):
                v = [unit_vector(rng, k) for _ in range(m)]
                C = [[sum(x * y for x, y in zip(v[i], v[j])) for j in range(m)] for i in range(m)]
                mats.append((f"rank<={k}", [[Fr(1, m) + Fr(m - 1, m) * C[i][j] for j in range(m)] for i in range(m)]))
    # B from simplices with integer corners, as in the proof of Theorem 1 (a)
    for n in range(2, 6):
        got = 0
        while got < 3:
            pts = [[Fr(rng.randint(-6, 6)) for _ in range(n)] for _ in range(n + 1)]
            E = [[pts[j][c] - pts[0][c] for c in range(n)] for j in range(1, n + 1)]
            if det(E) == 0:
                continue
            got += 1
            o_rel = solve([[2 * x for x in row] for row in E], [sum(x * x for x in row) for row in E])
            o = [pts[0][c] + o_rel[c] for c in range(n)]
            R2 = sum(x * x for x in o_rel)
            m = n + 1
            C = [[sum((pts[i][c] - o[c]) * (pts[j][c] - o[c]) for c in range(n)) / R2 for j in range(m)] for i in range(m)]
            D = [[sum((pts[i][c] - pts[j][c]) ** 2 for c in range(n)) for j in range(m)] for i in range(m)]
            Bm = [[Fr(1, m) + Fr(m - 1, m) * C[i][j] for j in range(m)] for i in range(m)]
            ok(all(D[i][j] == 2 * R2 * (1 - C[i][j]) for i in range(m) for j in range(m)), "d_ij^2 = 2R^2(1-c_ij)")
            ok(all(1 - C[i][j] == Fr(m, m - 1) * (1 - Bm[i][j]) for i in range(m) for j in range(m)), "1-c = m/(m-1) (1-b)")
            mats.append(("simplex", Bm))
    strict = equal = undecided_K = decided_K = 0
    weaker_bound_noticed = flipped_noticed = 0
    for name, B in mats:
        m = len(B)
        ok(all(B[i][i] == 1 for i in range(m)), "b_ii = 1")
        pos, neg, zero = inertia(B)
        ok(neg == 0, f"B is positive semidefinite ({name}, m={m})")
        pos2, neg2, _ = inertia([[B[i][j] - Fr(1, m) for j in range(m)] for i in range(m)])
        ok(neg2 == 0, f"B - J/m is positive semidefinite ({name}, m={m})")
        ok(all(abs(B[i][j]) <= 1 for i in range(m) for j in range(m)), "|b_ij| <= 1")
        is_identity = name == "identity"
        for p, q in exps:
            ls = [[Fr(1, m)] * m]
            l = [Fr(rng.randint(1, 20)) for _ in range(m)]
            ls.append([x / sum(l) for x in l])
            for _ in range(2):
                l = [Fr(rng.randint(-40, 40), rng.randint(1, 5)) for _ in range(m - 1)]
                ls.append(l + [1 - sum(l)])
            # the weights that maximise the left side: A x = 1, l = x / sum x
            A = [[0.0 if i == j else float((1 - B[i][j]) ** p) ** (1 / q) for j in range(m)] for i in range(m)]
            x = float_solve(A, [1.0] * m)
            if x is not None and abs(sum(x)) > 1e-9:
                l = [Fr(round(v / sum(x) * 10 ** 9), 10 ** 9) for v in x[:-1]]
                ls.append(l + [1 - sum(l)])
            for idx, l in enumerate(ls):
                bound = 1 - Fr(1, m)
                up = lemma3_value_upper(B, l, p, q)
                ok(up <= bound, f"Lemma 3 ({name}, m={m}, s={p}/{q}, weights {idx})")
                ok(sum(l[i] * l[j] * B[i][j] for i in range(m) for j in range(m)) >= Fr(1, m), "l^T B l >= 1/m")
                ok(lemma3_kappa_lower(B, l, p, q) >= Fr(1, m) - Fr(1, 10 ** 40), "sum l_i l_j kappa(b_ij)^2 >= 1/m (trace step, real weights)")
                uniform = all(x == Fr(1, m) for x in l)
                if is_identity and uniform:
                    ok(up == bound, f"equality for B = I and equal weights, m={m}")
                    equal += 1
                    if up > bound - Fr(1, 1000):
                        weaker_bound_noticed += 1
                elif is_identity:
                    ok(up < bound, f"strict for B = I and unequal weights, m={m}")
                    strict += up < bound
                else:
                    strict += up < bound
                    if any(B[i][j] != 0 for i in range(m) for j in range(m) if i != j):
                        ok(up < bound, f"strict when some b_ij != 0 ({name}, m={m}, s={p}/{q})")
                if up < bound:
                    flipped_noticed += 1
        # K = (kappa(b_ij)) positive semidefinite with unit diagonal, s = 1/2 and 1/3
        for p, q in [(1, 2), (1, 3)]:
            s = Fr(p, q)
            mid = [[Fr(0)] * m for _ in range(m)]
            rad = [[Fr(0)] * m for _ in range(m)]
            for i in range(m):
                for j in range(m):
                    lo, hi = root_bounds((1 - B[i][j]) ** p, q)
                    k_lo, k_hi = max((1 - hi - s * B[i][j]) / (1 - s), Fr(0)), (1 - lo - s * B[i][j]) / (1 - s)
                    r_lo, r_hi = root_bounds(k_lo, 2)[0], root_bounds(k_hi, 2)[1]
                    if B[i][j] < 0:
                        r_lo, r_hi = -r_hi, -r_lo
                    mid[i][j], rad[i][j] = (r_lo + r_hi) / 2, (r_hi - r_lo) / 2
            ok(all(mid[i][i] == 1 and rad[i][i] == 0 for i in range(m)), "K_ii = 1")
            mb = minors_bounds(mid, rad)
            if all(lo > 0 for lo, _ in mb):
                decided_K += 1
            else:
                ok(all(hi >= 0 for _, hi in mb), f"K not shown indefinite ({name}, m={m})")
                undecided_K += 1
    ok(weaker_bound_noticed > 0, "WRONG VARIANT noticed: bound 1 - 1/m - 1/1000 fails at B = I")
    ok(flipped_noticed > 0, "WRONG VARIANT noticed: Lemma 3 with >= in place of <=")
    # without the hypothesis B - J/m >= 0: two opposite unit vectors, equal weights
    B = [[Fr(1), Fr(-1)], [Fr(-1), Fr(1)]]
    lo = sum(Fr(1, 4) * root_bounds(Fr(2), 2)[0] for _ in range(2))
    ok(lo > Fr(1, 2), "WRONG VARIANT noticed: Lemma 3 without B - J/m >= 0 fails (m = 2, b_12 = -1)")
    print(f"| D: matrices {len(mats)}; strict cases {strict}; equality cases {equal}; K shown positive definite {decided_K}, singular or undecided {undecided_K}")


# ---------------------------------------------------------------- E, F. Theorems 1, 2 and the corollaries, rational edges

def sample_points(n, shape, rng):
    if shape == "nearreg":
        return [[(1.0 if c == i else 0.0) + 0.04 * rng.gauss(0, 1) for c in range(n + 1)] for i in range(n + 1)]
    pts = [[rng.gauss(0, 1) for _ in range(n)] for _ in range(n + 1)]
    if shape == "flat":
        for p in pts:
            p[-1] *= 0.02
    elif shape == "needle":
        for p in pts:
            p[0] *= 25
    elif shape == "cluster":
        pts[1] = [x + 0.03 * rng.gauss(0, 1) for x in pts[0]]
    return pts


def rational_simplex(n, shape, q, rng):
    """E2 (rational, symmetric) such that E2^q are the squared edges of a simplex X; X^(p/q) has squared edges E2^p.
    The edge lengths of X are rational: E2^(q/2) for even q, e^q with E2 = e^2 for odd q."""
    for _ in range(200):
        pts = sample_points(n, shape, rng)
        vals, edges = [], []
        for i, j in combinations(range(n + 1), 2):
            L = math.dist(pts[i], pts[j])
            if q % 2 == 0:
                x = Fr(round(L ** (2 / q) * 10 ** 5), 10 ** 5)
                vals.append(x)
                edges.append(x ** (q // 2))
            else:
                e = Fr(round(L ** (1 / q) * 10 ** 5), 10 ** 5)
                vals.append(e * e)
                edges.append(e ** q)
        if min(vals) <= 0:
            continue
        E2 = sym(n, vals)
        if is_simplex(epow(E2, q)):
            return E2, sym(n, edges)
    raise RuntimeError("no simplex found")


TALLY: dict[str, int] = {}


def tally(name, hit=True):
    TALLY[name] = TALLY.get(name, 0) + int(bool(hit))


def theorem1_checks(E2, q, tag) -> None:
    n = len(E2) - 1
    D = epow(E2, q)
    regular = len(set(offdiag(E2))) == 1
    V2, R2 = vol2(D), circ2(D)
    h2 = alt2(D, V2)
    ok(V2 > 0, f"{tag}: X nondegenerate")
    ok(alt0_from_distance(D) == h2[0], f"{tag}: altitude as a distance = n V / V(facet)")
    ok(det(gram(D)) == factorial(n) ** 2 * V2, f"{tag}: det Gram = (n! V)^2")
    rstar2 = ETA2[n] / (n + 1) ** 2
    ratio = {q: V2 / VSTAR2[n]}
    for p in range(1, q):
        Ds = epow(E2, p)
        ok(is_simplex(Ds), f"{tag}: X^s exists, s={p}/{q} (Schoenberg)")
        V2s, R2s = vol2(Ds), circ2(Ds)
        h2s = alt2(Ds, V2s)
        ratio[p] = V2s / VSTAR2[n]
        lhs, rhs = R2s ** q, R2 ** p * RHO2[n] ** (q - p)
        ok(lhs <= rhs and (lhs == rhs) == regular, f"{tag}: Theorem 1 (a), s={p}/{q}")
        tally("1a reversed", lhs < rhs)
        for i in range(n + 1):
            lhs, rhs = h2s[i] ** q, h2[i] ** p * ETA2[n] ** (q - p)
            ok(lhs >= rhs and (lhs == rhs) == regular, f"{tag}: Theorem 1 (b), s={p}/{q}, i={i}")
            tally("1b with rho for eta", lhs < h2[i] ** p * (1 / RHO2[n]) ** (q - p))
        lhs, rhs = V2s ** q, V2 ** p * VSTAR2[n] ** (q - p)
        ok(lhs >= rhs and (lhs == rhs) == regular, f"{tag}: Theorem 1 (c), s={p}/{q}")
        tally("1c reversed", lhs > rhs)
        tally("1c constant 1.001", lhs < rhs * Fr(1001, 1000) ** (2 * q))
        # (d): r = 1 / sum(1/h_i)
        if regular:
            ok((h2s[0] / (n + 1) ** 2) ** q == (h2[0] / (n + 1) ** 2) ** p * rstar2 ** (q - p), f"{tag}: Theorem 1 (d), equality, s={p}/{q}")
        else:
            rs_lo = 1 / sum(1 / root_bounds(x, 2)[0] for x in h2s)
            r_hi = 1 / sum(1 / root_bounds(x, 2)[1] for x in h2)
            ok(rs_lo ** (2 * q) > r_hi ** (2 * p) * rstar2 ** (q - p), f"{tag}: Theorem 1 (d), s={p}/{q}")
    # Corollary 1: (V(X^s)/V_*)^(1/s) is nonincreasing in s
    for p1 in range(1, q):
        for p2 in range(p1 + 1, q + 1):
            ok(ratio[p1] ** p2 >= ratio[p2] ** p1, f"{tag}: Corollary 1, monotone, {p1}/{q} < {p2}/{q}")
    # Corollary 1 for p = 2 when X^2 exists
    D2 = epow(D, 2)
    if is_simplex(D2):
        tally("X^2 exists")
        V22, R22 = vol2(D2), circ2(D2)
        ok(V22 * VSTAR2[n] <= V2 ** 2, f"{tag}: Corollary 1, volume, p=2")
        ok(R22 * RHO2[n] >= R2 ** 2, f"{tag}: Corollary 1, circumradius, p=2")
        ok(all(a * ETA2[n] <= b * b for a, b in zip(alt2(D2, V22), h2)), f"{tag}: Corollary 1, altitudes, p=2")
    else:
        tally("X^2 does not exist")


def inversion_check(d, tag) -> None:
    """Proof of Theorem 1 (b): the inverted simplex has circumradius 1/(2 h_0)."""
    n = len(d) - 1
    star = [[Fr(0)] * (n + 1) for _ in range(n + 1)]
    for j in range(1, n + 1):
        star[0][j] = star[j][0] = 1 / d[0][j]
        for k in range(1, n + 1):
            if j != k:
                star[j][k] = d[j][k] / (d[0][j] * d[0][k])
    Dstar = epow(star, 2)
    ok(is_simplex(Dstar), f"{tag}: inverted simplex exists")
    ok(circ2(Dstar) == 1 / (4 * alt2(epow(d, 2))[0]), f"{tag}: R(X*) = 1/(2 h_0)")


def corollary2_check(D, tag) -> None:
    n = len(D) - 1
    V2 = vol2(D)
    prod2 = Fr(1)
    for x in offdiag(D):
        prod2 *= x
    lhs, rhs = (V2 / VSTAR2[n]) ** (n + 1), prod2 ** 2
    regular = len(set(offdiag(D))) == 1
    ok(lhs <= rhs and (lhs == rhs) == regular, f"{tag}: Corollary 2 (Korchmaros)")
    tally("Cor 2 reversed", lhs < rhs)


T_VALUES = [Fr(1, 100), Fr(1, 3), Fr(1), Fr(7, 2), Fr(50), Fr(10 ** 4)]


def theorem2_checks(d, tag, ts=T_VALUES) -> None:
    """d: rational edge lengths (symmetric matrix)."""
    n = len(d) - 1
    m = n * (n + 1) // 2
    D = epow(d, 2)
    G0, Gh, G1 = gram(D), gram(d), gram(reg_D(n))
    regular = len(set(offdiag(d))) == 1
    ok(is_pd(G0) and is_pd(Gh) and is_pd(G1), f"{tag}: the three Gram matrices are positive definite")
    d0, dh, d1 = det(G0), det(Gh), det(G1)
    V2 = vol2(D)
    ok(d0 == factorial(n) ** 2 * V2 and d1 == factorial(n) ** 2 * VSTAR2[n], f"{tag}: det Gram = (n! V)^2")
    ok(dh * dh >= d0 * d1 and ((dh * dh == d0 * d1) == regular), f"{tag}: (n! V(X^1/2))^(2/n) >= u u_*")
    edges = offdiag(d)
    S, dmin, dmax = sum(edges), min(edges), max(edges)
    hm = m / sum(1 / x for x in edges)
    prod = Fr(1)
    for x in edges:
        prod *= x
    gm_lo = root_bounds(prod, m)[0]
    for t in ts:
        Dt = [[Fr(0) if i == j else (d[i][j] + t) ** 2 for j in range(n + 1)] for i in range(n + 1)]
        Gt = gram(Dt)
        ok(all(Gt[j][k] == G0[j][k] + 2 * t * Gh[j][k] + t * t * G1[j][k] for j in range(n) for k in range(n)), f"{tag}: G((d+t)^2) = G(d^2) + 2t G(d) + t^2 G(1)")
        ok(is_pd(Gt), f"{tag}: X_t exists, t={t}")
        dt = det(Gt)
        V2t = dt / factorial(n) ** 2
        # headline, exact
        lhs, rhs = V2t * S ** (2 * n), V2 * (S + m * t) ** (2 * n)
        ok(lhs >= rhs and (lhs == rhs) == regular, f"{tag}: V(X_t)/V(X) >= (1 + t/mean)^n, t={t}")
        tally("T2 reversed", lhs > rhs)
        tally("T2 exponent n+1", V2t * S ** (2 * n + 2) < V2 * (S + m * t) ** (2 * n + 2))
        tally("T2 exponent n+1 at a regular simplex", regular and V2t * S ** (2 * n + 2) < V2 * (S + m * t) ** (2 * n + 2))
        tally("T2 smallest edge", V2t * dmin ** (2 * n) < V2 * (dmin + t) ** (2 * n))
        tally("T2 harmonic mean", V2t * hm ** (2 * n) < V2 * (hm + t) ** (2 * n))
        tally("T2 largest edge (weaker, true)", V2t * dmax ** (2 * n) < V2 * (dmax + t) ** (2 * n))
        # stronger form with the geometric mean, which the proof also gives
        ok(V2t >= V2 * (1 + t / gm_lo) ** (2 * n) or regular, f"{tag}: geometric-mean form, t={t}")
        # first statement: V_t^(1/n) >= V^(1/n) + t V_*^(1/n)
        if regular:
            e = edges[0]
            ok(V2t == (e + t) ** (2 * n) * VSTAR2[n] and V2 == e ** (2 * n) * VSTAR2[n], f"{tag}: equality in Theorem 2, t={t}")
            tally("T2 first statement with 1.01 t", True)
        else:
            a_lo, a_hi = root_bounds(V2t, 2 * n)
            b_lo, b_hi = root_bounds(V2, 2 * n)
            c_lo, c_hi = root_bounds(VSTAR2[n], 2 * n)
            ok(a_lo > b_hi + t * c_hi, f"{tag}: V_t^(1/n) >= V^(1/n) + t V_*^(1/n), strict, t={t}")
            tally("T2 first statement with 1.01 t", a_hi < b_lo + Fr(101, 100) * t * c_lo)
        # Minkowski with three terms
        m_lo = root_bounds(dt, n)[0]
        m_hi = root_bounds(d0, n)[1] + 2 * t * root_bounds(dh, n)[1] + t * t * root_bounds(d1, n)[1]
        if regular:
            ok(root_bounds(dt, n)[1] >= root_bounds(d0, n)[0] + 2 * t * root_bounds(dh, n)[0] + t * t * root_bounds(d1, n)[0], f"{tag}: Minkowski, three terms (equality case), t={t}")
        else:
            ok(m_lo >= m_hi, f"{tag}: Minkowski, three terms, t={t}")


def check_rational_simplices(rng) -> None:
    section("E Theorem 1, Corollaries 1, 2 (exact)")
    cases = []
    for n in range(2, 7):
        for shape in ["gauss", "flat", "needle", "cluster", "nearreg"]:
            for q in [2, 3, 4] + ([5] if n <= 3 else []):
                reps = 3 if n <= 4 else (2 if q <= 3 else 1)
                for _ in range(reps):
                    E2, d = rational_simplex(n, shape, q, rng)
                    cases.append((f"n={n} {shape} q={q}", E2, d, q))
        for q in [2, 3, 4]:
            E2 = reg_D(n, Fr(9, 4))
            cases.append((f"n={n} regular q={q}", E2, epow(E2, q // 2) if q % 2 == 0 else reg_D(n, Fr(3, 2) ** q), q))
    for tag, E2, d, q in cases:
        ok(epow(d, 2) == epow(E2, q), f"{tag}: edge lengths rational")
        theorem1_checks(E2, q, tag)
        inversion_check(d, tag)
        corollary2_check(epow(d, 2), tag)
    # structured simplices with s = 1/2 only (any rational edges work: X^(1/2) has squared edges d)
    special = []
    for N in [2, 3, 50, 10 ** 6]:
        special.append((f"triangle ({N},{N},{2 * N - 1})", sym(2, [N, N, 2 * N - 1])))
    special += [("triangle (3,4,5)", sym(2, [3, 4, 5])), ("triangle (1,1,1)", sym(2, [1, 1, 1])), ("triangle (1,100,100)", sym(2, [1, 100, 100])),
                ("tetrahedron 4,5,6 opposite equal", sym(3, [4, 5, 6, 6, 5, 4])),
                ("tetrahedron near a square", sym(3, [1, Fr(14142, 10000), 1, 1, Fr(14142, 10000), 1])),
                ("tetrahedron needle", sym(3, [Fr(1, 1000), 7, 7, 7, 7, Fr(1, 1000)])),
                ("tetrahedron one long edge", sym(3, [Fr(17, 10), 1, 1, 1, 1, 1]))]
    for n in range(4, 7):
        vals = [Fr(1)] * (n * (n + 1) // 2)
        vals[0] = Fr(141, 100) if n == 4 else Fr(14, 10)
        special.append((f"n={n} regular with one edge {vals[0]}", sym(n, vals)))
        vals = [Fr(1)] * (n * (n + 1) // 2)
        vals[0] = Fr(1, 1000)
        special.append((f"n={n} regular with one edge 1/1000", sym(n, vals)))
    for tag, d in special:
        ok(is_simplex(epow(d, 2)), f"{tag}: is a simplex")
        theorem1_checks(d, 2, tag)
        inversion_check(d, tag)
        corollary2_check(epow(d, 2), tag)
    # derivative used in Corollary 2: at the regular simplex, d log V / d log d_ij = 2/(n+1) for each edge
    for n in range(2, 7):
        D = reg_D(n)
        F0 = vol2(D)
        vals = []
        for i, j in combinations(range(n + 1), 2):
            up = [row[:] for row in D]
            dn = [row[:] for row in D]
            up[i][j] = up[j][i] = Fr(2)
            dn[i][j] = dn[j][i] = Fr(0)
            vals.append((vol2(up) - vol2(dn)) / 2 / F0)  # V^2 is quadratic in one squared edge, so this is the derivative
        ok(all(v == Fr(2, n + 1) for v in vals) and sum(vals) == n, f"d log V / d log d_ij = 2/(n+1) at the regular simplex, n={n}")
    for name in ["1a reversed", "1c reversed", "1c constant 1.001", "1b with rho for eta", "Cor 2 reversed"]:
        ok(TALLY.get(name, 0) > 0, f"WRONG VARIANT noticed: {name} ({TALLY.get(name, 0)} violations)")
    print(f"| E: simplices {len(cases) + len(special)}; X^2 exists {TALLY.get('X^2 exists', 0)}, does not {TALLY.get('X^2 does not exist', 0)}")

    section("F Theorem 2 (exact and bounds)")
    for tag, E2, d, q in cases:
        theorem2_checks(d, tag)
    for tag, d in special:
        theorem2_checks(d, tag)
    for n in range(2, 7):
        theorem2_checks(reg_D(n, Fr(1)), f"n={n} regular edge 1")
        theorem2_checks(reg_D(n, Fr(7, 3)), f"n={n} regular edge 7/3")
    # n = 1: a segment, equality always
    ok(all((Fr(3) + t) == Fr(3) * (1 + t / 3) for t in T_VALUES), "n = 1: equality for every segment")
    for name in ["T2 reversed", "T2 exponent n+1", "T2 exponent n+1 at a regular simplex", "T2 smallest edge", "T2 harmonic mean", "T2 first statement with 1.01 t"]:
        ok(TALLY.get(name, 0) > 0, f"WRONG VARIANT noticed: {name} ({TALLY.get(name, 0)} violations)")
    ok(TALLY.get("T2 largest edge (weaker, true)", 0) == 0, "largest edge in place of the mean edge: weaker and never violated")
    print("| F: violations found for the wrong variants: " + "; ".join(f"{k}: {v}" for k, v in sorted(TALLY.items()) if k.startswith("T2")))


# ---------------------------------------------------------------- G. corners with integer coordinates (irrational edges)

def check_integer_corners(rng) -> None:
    section("G headline, irrational edges (bounds)")
    P = 80
    kinds = {"generic": 0, "flat": 0, "degenerate": 0, "coincident": 0}
    for n in range(2, 7):
        for kind in ["generic", "flat", "degenerate", "coincident"]:
            got = 0
            while got < (6 if n <= 4 else 3):
                if kind == "generic":
                    pts = [[rng.randint(-9, 9) for _ in range(n)] for _ in range(n + 1)]
                elif kind == "flat":
                    pts = [[rng.randint(-30, 30) for _ in range(n - 1)] + [rng.randint(0, 1)] for _ in range(n + 1)]
                else:
                    pts = [[rng.randint(-9, 9) for _ in range(n - 1)] + [0] for _ in range(n + 1)]
                    if kind == "coincident":
                        pts[1] = pts[0][:]
                D = [[sum((a - b) ** 2 for a, b in zip(p, q)) for q in pts] for p in pts]
                distinct = all(D[i][j] > 0 for i in range(n + 1) for j in range(i + 1, n + 1))
                V2 = vol2(D)
                if kind in ("generic", "flat") and V2 == 0:
                    continue
                if kind == "degenerate" and not distinct:
                    continue
                got += 1
                kinds[kind] += 1
                if kind in ("degenerate", "coincident"):
                    ok(V2 == 0, f"n={n} {kind}: volume 0")
                else:
                    corollary2_check([[Fr(x) for x in row] for row in D], f"n={n} {kind} integer corners")
                lo = [[root_bounds(D[i][j], 2, P)[0] for j in range(n + 1)] for i in range(n + 1)]
                hi = [[root_bounds(D[i][j], 2, P)[1] for j in range(n + 1)] for i in range(n + 1)]
                m = n * (n + 1) // 2
                mean_lo = sum(offdiag(lo)) / m
                for t in [Fr(1, 10), Fr(1), Fr(25)]:
                    dm = [[(lo[i][j] + hi[i][j]) / 2 for j in range(n + 1)] for i in range(n + 1)]
                    dr = [[(hi[i][j] - lo[i][j]) / 2 for j in range(n + 1)] for i in range(n + 1)]
                    Dm = [[Fr(0) if i == j else D[i][j] + 2 * t * dm[i][j] + t * t for j in range(n + 1)] for i in range(n + 1)]
                    mid = gram(Dm)
                    rad = [[t * (dr[0][j] + dr[0][k] + dr[j][k]) for k in range(1, n + 1)] for j in range(1, n + 1)]
                    mb = minors_bounds(mid, rad)
                    ok(all(a > 0 for a, _ in mb), f"n={n} {kind}: X_t exists, t={t}")
                    if kind in ("generic", "flat"):
                        V2t_lo = mb[-1][0] / factorial(n) ** 2
                        ok(V2t_lo > V2 * (1 + t / mean_lo) ** (2 * n), f"n={n} {kind}: headline, t={t}")
    print(f"| G: {kinds} (degenerate and coincident: existence of X_t only; not part of Theorem 2 as stated)")


# ---------------------------------------------------------------- H. recount of result.json

def heron16(a, b, c):
    return (a + b + c) * (-a + b + c) * (a - b + c) * (a + b - c)


def cm_chain(vals, pairs, n):
    """|Cayley-Menger determinant| of the whole simplex if every corner set 0..k (k = 2..n) is a nondegenerate simplex, else 0."""
    sq = [[0] * (n + 1) for _ in range(n + 1)]
    for (i, j), v in zip(pairs, vals):
        sq[i][j] = sq[j][i] = v * v
    if heron16(vals[0], vals[1], vals[n]) <= 0:  # edges 01, 02, 12
        return 0
    last = 0
    for k in range(3, n + 1):
        cm = [[0] + [1] * (k + 1)] + [[1] + sq[i][: k + 1] for i in range(k + 1)]
        last = det_int(cm) * (-1) ** (k + 1)
        if last <= 0:
            return 0
    return last if n >= 3 else heron16(vals[0], vals[1], vals[2])


def check_recount() -> None:
    section("H recount of result.json (exact)")
    rel = Path("problems") / "simplex_edge_lengthening" / "result.json"
    candidates = [Path.cwd() / rel, Path(__file__).resolve().parent.parent.parent / rel]
    path = next((p for p in candidates if p.exists()), None)
    if not ok(path is not None, "result.json found"):
        return
    record = json.loads(path.read_text())
    total = 0
    for n, L, t, count in record["entries"]:
        pairs = list(combinations(range(n + 1), 2))
        ok(pairs[n] == (1, 2), "order of pairs")
        m = len(pairs)
        found = bad = wrong_equality = 0
        for vals in product(range(1, L + 1), repeat=m):
            old = cm_chain(vals, pairs, n)
            if not old:
                continue
            found += 1
            new = cm_chain(tuple(v + t for v in vals), pairs, n)
            S = sum(vals)
            lhs, rhs = new * S ** (2 * n), old * (S + m * t) ** (2 * n)
            bad += not (new > 0 and lhs >= rhs)
            wrong_equality += (lhs == rhs) != (len(set(vals)) == 1)
        total += found
        ok(found == count, f"n={n}, edges up to {L}: {found} simplices, record says {count}")
        ok(bad == 0, f"n={n}, edges up to {L}, t={t}: headline on all {found} simplices")
        ok(wrong_equality == 0, f"n={n}, edges up to {L}, t={t}: equality only for equal edges")
        print(f"| H: n={n} L={L} t={t}: {found} simplices, violations {bad}")
    ok(total == 64290, f"total {total} simplices (RESULT.md says 64,290)")


# ---------------------------------------------------------------- I. Theorem 3 (hyperbolic)

def hyperboloid_point(rng, N):
    while True:
        p = [Fr(rng.randint(-9, 9), 10) for _ in range(N)]
        q = sum(x * x for x in p)
        if q < Fr(9, 10):
            return [(1 + q) / (1 - q)] + [2 * x / (1 - q) for x in p]


def lor(u, v):
    return -u[0] * v[0] + sum(a * b for a, b in zip(u[1:], v[1:]))


def interval_matrix(m, entry):
    mid = [[Fr(0)] * m for _ in range(m)]
    rad = [[Fr(0)] * m for _ in range(m)]
    for i in range(m):
        for j in range(m):
            lo, hi = entry(i, j)
            mid[i][j], rad[i][j] = (lo + hi) / 2, (hi - lo) / 2
    return mid, rad


def mp_matrix(rows):
    return mp.matrix([[mp.mpf(x.numerator) / x.denominator if isinstance(x, Fr) else mp.mpf(x) for x in row] for row in rows])


def gauss_legendre(k):
    xs, ws = [], []
    for i in range(1, k + 1):
        x = math.cos(math.pi * (i - 0.25) / (k + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for j in range(2, k + 1):
                p0, p1 = p1, ((2 * j - 1) * x * p1 - (j - 1) * p0) / j
            dp = k * (x * p1 - p0) / (x * x - 1)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-15:
                break
        xs.append((x + 1) / 2)
        ws.append(1 / ((1 - x * x) * dp * dp))
    return xs, ws


def check_theorem3(rng) -> None:
    section("I Theorem 3 (bounds; part (b) numeric)")
    mp.mp.dps = 40
    P = 80
    half = series_coeffs(Fr(1, 2), 62)
    c = [Fr(0)] + [-x for x in half[1:]]  # sqrt(1-u) = 1 - sum c_k u^k
    ok(all(x > 0 for x in c[1:]) and all(c[k] == Fr(math.comb(2 * k, k), 4 ** k * (2 * k - 1)) for k in range(1, 60)), "c_k > 0 and c_k = binom(2k,k)/(4^k (2k-1))")
    ts = [(Fr(101, 100), "log 1.01"), (Fr(3, 2), "log 1.5"), (Fr(10), "log 10")]
    configs = []
    def from_ball(p):
        q = sum(x * x for x in p)
        return [(1 + q) / (1 - q)] + [2 * x / (1 - q) for x in p]

    configs.append(("independent", [from_ball(p) for p in ([Fr(0), Fr(0)], [Fr(3, 10), Fr(0)], [Fr(1, 10), Fr(2, 5)])]))
    configs.append(("independent", [from_ball(p) for p in ([Fr(-1, 2), Fr(-1, 5)], [Fr(3, 5), Fr(-1, 10)], [Fr(0), Fr(7, 10)])]))
    for m in range(2, 7):
        got = 0
        while got < 4:
            pts = [hyperboloid_point(rng, m - 1) for _ in range(m)]
            if det(pts) == 0:
                continue
            got += 1
            configs.append(("independent", pts))
    for m in range(4, 8):
        for _ in range(2):
            configs.append(("in H^2", [hyperboloid_point(rng, 2) for _ in range(m)]))
    for m in range(3, 6):
        pts = [hyperboloid_point(rng, m - 1) for _ in range(m)]
        pts[1] = pts[0][:]
        configs.append(("two equal points", pts))
    wrong_lemma4 = 0
    numeric_done = 0
    for kind, pts in configs:
        m = len(pts)
        ok(all(lor(p, p) == -1 and p[0] > 0 for p in pts), "points on the hyperboloid")
        C = [[-lor(pts[i], pts[j]) for j in range(m)] for i in range(m)]
        ok(all(C[i][j] >= 1 for i in range(m) for j in range(m)) and all(C[i][i] == 1 for i in range(m)), "cosh d_ij >= 1")
        pos, neg, zero = inertia([[-x for x in row] for row in C])
        ok(neg <= 1, f"-C has at most one negative eigenvalue ({kind}, m={m})")
        if kind == "independent":
            ok((pos, neg, zero) == (m - 1, 1, 0), f"-C has signature (m-1, 1) ({kind}, m={m})")
        wrong_lemma4 += inertia(C)[1] > 0
        for a in (1, 2, 3):
            ok(inertia([[1 / x ** a for x in row] for row in C])[1] == 0, f"Lemma 4: C^o(-{a}) positive semidefinite ({kind}, m={m})")
        distinct = all(C[i][j] > 1 for i in range(m) for j in range(i + 1, m))
        if distinct:
            mid, rad = interval_matrix(m, lambda i, j: tuple(1 / r for r in reversed(root_bounds(C[i][j], 2, P))))
            ok(all(lo > 0 for lo, _ in minors_bounds(mid, rad)), f"Lemma 4: C^o(-1/2) positive definite ({kind}, m={m})")

        def sinh_bounds(i, j):
            return (Fr(0), Fr(0)) if i == j else root_bounds(C[i][j] ** 2 - 1, 2, P)

        def p_bounds(i, j):
            lo, hi = sinh_bounds(i, j)
            return (C[i][j] - hi, C[i][j] - lo)

        # the series for P = C - S, with a two-sided bound of the tail, on one row
        K = 60
        for j in range(1, m):
            x = C[0][j]
            if x < Fr(21, 20):
                continue
            part = sum(c[k] * x ** (1 - 2 * k) for k in range(1, K + 1))
            tail = x ** (-1 - 2 * K) * (1 - sum(c[1 : K + 1]))
            lo, hi = p_bounds(0, j)
            ok(part <= hi and lo <= part + tail, "sinh d = cosh d - sum c_k cosh^(1-2k) d")
        if distinct:
            mid, rad = interval_matrix(m, p_bounds)
            ok(all(lo > 0 for lo, _ in minors_bounds(mid, rad)), f"P = C - S positive definite ({kind}, m={m})")
        for et, tname in ts:
            cht, sht = (et + 1 / et) / 2, (et - 1 / et) / 2

            def m_bounds(i, j):
                if i == j:
                    return (Fr(-1), Fr(-1))
                lo, hi = sinh_bounds(i, j)
                return (-cht * C[i][j] - sht * hi, -cht * C[i][j] - sht * lo)

            def q_bounds(i, j):
                lo, hi = p_bounds(i, j)
                return (sht * lo + (cht - 1 if i == j else 0), sht * hi + (cht - 1 if i == j else 0))

            # M = -e^t C + Q entrywise (enclosures of both sides meet and are narrow)
            good = True
            for i in range(m):
                for j in range(m):
                    a_lo, a_hi = m_bounds(i, j)
                    b_lo, b_hi = q_bounds(i, j)
                    b_lo, b_hi = b_lo - et * C[i][j], b_hi - et * C[i][j]
                    good &= a_lo <= b_hi and b_lo <= a_hi and (a_hi - a_lo) < Fr(1, 10 ** 60) and (b_hi - b_lo) < Fr(1, 10 ** 60)
            ok(good, f"M = -e^t C + Q ({kind}, m={m}, t={tname})")
            mid, rad = interval_matrix(m, q_bounds)
            ok(all(lo > 0 for lo, _ in minors_bounds(mid, rad)), f"Q positive definite ({kind}, m={m}, t={tname})")
            mid, rad = interval_matrix(m, m_bounds)
            ok(all(hi < 0 for _, hi in minors_bounds(mid, rad)), f"Theorem 3 (a): M has signature (m-1, 1) ({kind}, m={m}, t={tname})")
            # entries of M against the definition -cosh(d_ij + t)
            t = mp.log(mp.mpf(et.numerator) / et.denominator)
            good = True
            for i in range(m):
                for j in range(i + 1, m):
                    d = mp.acosh(mp.mpf(C[i][j].numerator) / C[i][j].denominator)
                    val = mp.mpf(mid[i][j].numerator) / mid[i][j].denominator
                    good &= abs(-mp.cosh(d + t) - val) <= mp.mpf(10) ** -30 * mp.cosh(d + t)
            ok(good, f"M_ij = -cosh(d_ij + t) (numeric) ({kind}, m={m}, t={tname})")
            if kind != "independent" or m > 5:
                continue
            # ---- part (b), numeric
            n = m - 1
            numeric_done += 1
            Mm = mp_matrix(mid)
            E, U = mp.eigsy(Mm)
            ok(E[0] < 0 and all(E[k] > 0 for k in range(1, m)), "numeric signature of M")
            Y = mp.matrix(m, m)
            for k in range(m):
                for i in range(m):
                    Y[k, i] = mp.sqrt(abs(E[k])) * U[i, k]
            if Y[0, 0] < 0:
                Y = -Y
            ok(all(Y[0, i] > 0 for i in range(m)), "the y_i lie on one sheet")
            J = mp.diag([-1] + [1] * n)
            ok(mp.norm(Y.T * J * Y - Mm, mp.inf) < mp.mpf(10) ** -25 * mp.norm(Mm, mp.inf), "Y^T J Y = M")
            X = mp_matrix([[pts[i][k] for i in range(m)] for k in range(m)])
            Lm = Y * X ** -1
            A = mp.exp(-t) * Lm.T * J * Lm - J
            A = (A + A.T) / 2
            ok(all(v > 0 for v in mp.eigsy(A, eigvals_only=True)), "q positive definite")
            Lc = mp.cholesky(A)
            Li = Lc ** -1
            T = Li * J * Li.T
            mu = mp.eigsy((T + T.T) / 2, eigvals_only=True)
            ok(mu[0] < 0 and all(mu[k] > 0 for k in range(1, m)), "one negative direction")
            q0, qs = 1 / abs(mu[0]), [1 / mu[k] for k in range(1, m)]
            ok(0 < q0 < 1, "q_0 < 1")
            detL = abs(mp.det(Lm))
            pred = mp.exp(t * (n + 1) / 2) * mp.sqrt(mp.fprod(1 + x for x in qs) * (1 - q0))
            ok(abs(detL - pred) < mp.mpf(10) ** -20 * pred, "|det L| = e^(t(n+1)/2) (prod(1+q_i)(1-q_0))^(1/2)")
            lower = mp.sqrt(mp.fprod(1 + x for x in qs)) * (1 - q0) ** (-mp.mpf(n) / 2)
            ok(lower > 1, "the lower bound of the Jacobian is > 1")

            def lorm(u, v):
                return (u.T * J * v)[0]

            def jac_and_metric(a):
                w = X[:, 0] + sum(((X[:, j] - X[:, 0]) * a[j - 1] for j in range(1, m)), mp.zeros(m, 1))
                out = []
                for Lmap in (mp.eye(m), Lm):
                    ww = Lmap * w
                    nn = mp.sqrt(-lorm(ww, ww))
                    tang = []
                    for j in range(1, m):
                        wj = Lmap * (X[:, j] - X[:, 0])
                        tang.append(wj / nn + ww * (lorm(ww, wj) / nn ** 3))
                    g = mp.matrix(n, n)
                    for r in range(n):
                        for s_ in range(n):
                            g[r, s_] = lorm(tang[r], tang[s_])
                    out.append((nn, mp.sqrt(mp.det(g))))
                (n0, a0), (n1, a1) = out
                return detL * (n0 / n1) ** (n + 1), a1 / a0, mp.exp(-t) * (n1 / n0) ** 2, a0

            good_formula = good_bound = good_len = True
            for _ in range(6):
                a = [mp.mpf(rng.random()) for _ in range(n)]
                tot = sum(a) + mp.mpf(rng.random()) + mp.mpf("0.01")
                a = [x / tot for x in a]
                jac, by_metric, len2, _ = jac_and_metric(a)
                good_formula &= abs(jac - by_metric) < mp.mpf(10) ** -18 * jac
                good_bound &= jac >= lower * (1 - mp.mpf(10) ** -25) and jac > 1
                good_len &= len2 <= (1 - q0) * (1 + mp.mpf(10) ** -25)
            ok(good_formula, f"Jacobian |det L|/|Lv|^(n+1) agrees with the first fundamental forms (n={n}, t={tname})")
            ok(good_bound, f"Jacobian >= (prod(1+q_i))^(1/2) (1-q_0)^(-n/2) > 1 (n={n}, t={tname})")
            ok(good_len, f"e^-t |Lv|^2 <= 1 - q_0 (n={n}, t={tname})")
            if n == 2:
                def area(Gm):
                    d = [[mp.acosh(-Gm[i, j]) if i != j else mp.mpf(0) for j in range(3)] for i in range(3)]
                    tot = mp.mpf(0)
                    for i in range(3):
                        j, k = (i + 1) % 3, (i + 2) % 3
                        tot += mp.acos((mp.cosh(d[i][j]) * mp.cosh(d[i][k]) - mp.cosh(d[j][k])) / (mp.sinh(d[i][j]) * mp.sinh(d[i][k])))
                    return mp.pi - tot
                aX, aY = area(-mp_matrix(C)), area(Mm)
                ok(aY > aX > 0, f"Theorem 3 (b): area grows ({mp.nstr(aX, 8)} -> {mp.nstr(aY, 8)}, t={tname})")
                if TALLY.get("quadratures", 0) < 6 and max(max(float(x) for x in row) for row in C) < 40:
                    xs, ws = gauss_legendre(40)
                    old_dps = mp.mp.dps
                    mp.mp.dps = 18
                    iX = iY = mp.mpf(0)
                    for u, wu in zip(xs, ws):
                        for v, wv in zip(xs, ws):
                            jac, _, _, a0 = jac_and_metric([mp.mpf(u), mp.mpf(v * (1 - u))])
                            iX += wu * wv * (1 - u) * a0
                            iY += wu * wv * (1 - u) * a0 * jac
                    mp.mp.dps = old_dps
                    tally("quadratures")
                    ok(abs(iX - aX) < mp.mpf(10) ** -7 * aX and abs(iY - aY) < mp.mpf(10) ** -7 * aY, f"integral of the Jacobian over X = area of Y (quadrature; t={tname}; {mp.nstr(iY, 10)} vs {mp.nstr(aY, 10)})")
    ok(wrong_lemma4 > 0, "WRONG VARIANT noticed: Lemma 4 with exponent +1 (C itself is not positive semidefinite)")
    # shortening instead of lengthening: three points on a line, d = (1, 1, 2), t = 1/2
    dd = [[0, 1, 2], [1, 0, 1], [2, 1, 0]]
    Mm = mp.matrix([[-mp.cosh(dd[i][j] - mp.mpf(1) / 2) if i != j else mp.mpf(-1) for j in range(3)] for i in range(3)])
    ok(mp.det(Mm) > 0, "WRONG VARIANT noticed: shortening by t breaks the signature (three points on a line)")
    ok(TALLY.get("quadratures", 0) > 0, "at least one quadrature of the Jacobian was done")
    print(f"| I: configurations {len(configs)}; part (b) checked numerically on {numeric_done} simplex/t pairs; quadratures {TALLY.get('quadratures', 0)}")


# ---------------------------------------------------------------- J. Proposition 4 (spherical)

def check_proposition4(rng) -> None:
    section("J Proposition 4 (bounds; one matrix inequality numeric)")
    mp.mp.dps = 40
    P = 80
    half = series_coeffs(Fr(1, 2), 202)
    c = [Fr(0)] + [-x for x in half[1:]]
    pyth = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41), (11, 60, 61), (28, 45, 53), (33, 56, 65), (13, 84, 85), (1, 0, 1)]
    angles = sorted({(Fr(a, h), Fr(b, h)) for a, b, h in pyth} | {(Fr(b, h), Fr(a, h)) for a, b, h in pyth if b})  # (sin, cos)
    done = 0
    for sin_r, cos_r in [(Fr(3, 5), Fr(4, 5)), (Fr(4, 5), Fr(3, 5)), (Fr(5, 13), Fr(12, 13)), (Fr(12, 13), Fr(5, 13)), (Fr(21, 29), Fr(20, 29)), (Fr(40, 41), Fr(9, 41)), (Fr(1, 1), Fr(0))]:
        if cos_r == 0:
            continue
        limit = cos_r ** 2  # t <= arcsin(cos^2 r)  <=>  sin t <= cos^2 r, for t in (0, pi/2]
        allowed = []
        for u in [Fr(1, 1000), Fr(math.floor(math.tan(math.asin(float(limit)) / 4) * 10 ** 6), 10 ** 6), Fr(math.floor(math.tan(math.asin(float(limit)) / 2) * 10 ** 9) - 1, 10 ** 9)]:
            allowed.append((2 * u / (1 + u * u), (1 - u * u) / (1 + u * u)))  # (sin t, cos t) with tan(t/2) = u
        allowed += [(s, co) for s, co in angles if 0 < s <= limit][-1:]
        ok(all(s * s + co * co == 1 and 0 < s <= limit and co > 0 for s, co in allowed), f"admissible t for cos r = {cos_r}")
        ok(limit - allowed[2][0] < Fr(1, 10 ** 7), f"one t within 10^-7 of the bound, cos r = {cos_r}")
        for k in range(1, 5):
            for m in sorted({2, 3, k + 1, k + 3, 8}):
                u = [unit_vector(rng, k) for _ in range(m)]
                x = [[cos_r] + [sin_r * v for v in ui] for ui in u]
                ok(all(sum(v * v for v in xi) == 1 for xi in x), "points on the sphere")
                W = [[sum(a * b for a, b in zip(u[i], u[j])) for j in range(m)] for i in range(m)]
                C = [[sum(a * b for a, b in zip(x[i], x[j])) for j in range(m)] for i in range(m)]
                ok(all(C[i][j] == cos_r ** 2 + sin_r ** 2 * W[i][j] for i in range(m) for j in range(m)), "C = cos^2 r J + sin^2 r W")
                if m <= 6:
                    for jpow in (2, 3, 4):
                        ok(inertia([[C[i][j] ** jpow - cos_r ** (2 * jpow) for j in range(m)] for i in range(m)])[1] == 0, f"Schur: C^o{jpow} - cos^({2 * jpow}) r J >= 0")
                # sin d = 1 - sum c_k cos^(2k) d, on one row
                K = 200
                for j in range(1, min(m, 3)):
                    xx = C[0][j]
                    lo, hi = root_bounds(1 - xx * xx, 2, P)
                    part = 1 - sum(c[k] * xx ** (2 * k) for k in range(1, K + 1))
                    tail = xx ** (2 * K + 2) * (1 - sum(c[1 : K + 1]))
                    ok(part - tail <= hi and lo <= part, "sin d = 1 - sum c_k cos^(2k) d")
                for sin_t, cos_t in allowed:
                    done += 1

                    def m_bounds(i, j):
                        if i == j:
                            return (Fr(1), Fr(1))
                        lo, hi = root_bounds(1 - C[i][j] ** 2, 2, P)
                        return (cos_t * C[i][j] - sin_t * hi, cos_t * C[i][j] - sin_t * lo)

                    mid, rad = interval_matrix(m, m_bounds)
                    ok(all(lo > 0 for lo, _ in minors_bounds(mid, rad)), f"Proposition 4: M positive definite (cos r={cos_r}, sin t={sin_t}, m={m}, rank<={k})")
                    # the distances are d_ij + t only if d_ij + t <= pi, that is cos d_ij >= -cos t
                    ok(all(C[i][j] + cos_t >= 0 for i in range(m) for j in range(m) if i != j), f"d_ij + t <= pi (cos r={cos_r}, sin t={sin_t})")
                    br_lo = cos_t * cos_r ** 2 - sin_t * root_bounds(1 - cos_r ** 4, 2, P)[1]
                    ok(br_lo >= 0 or sin_t == limit, f"the bracket cos(t + arccos(cos^2 r)) >= 0 (cos r={cos_r}, sin t={sin_t})")
                    if m <= 6:
                        br = mp.mpf(cos_t.numerator) / cos_t.denominator * mp.mpf(limit.numerator) / limit.denominator - mp.mpf(sin_t.numerator) / sin_t.denominator * mp.sqrt(1 - (mp.mpf(limit.numerator) / limit.denominator) ** 2)
                        Nm = mp_matrix(mid) - br * mp.ones(m) - (1 - mp.mpf(cos_t.numerator) / cos_t.denominator) * mp.eye(m)
                        ok(min(mp.eigsy((Nm + Nm.T) / 2, eigvals_only=True)) > -mp.mpf(10) ** -25, "M >= bracket J + (1 - cos t) I (numeric)")
    # arcsin(cos^2 r) <= pi - 2r on a grid (needed for d_ij + t <= pi; not in the written proof)
    ok(all(mp.asin(mp.cos(r) ** 2) <= mp.pi - 2 * r for r in [mp.pi / 2 * k / 2000 for k in range(0, 2000)]), "arcsin(cos^2 r) <= pi - 2r on a grid (numeric)")
    # false in general: three points on a great circle at 120 degrees, any t in (0, pi/3)
    s3_lo, s3_hi = root_bounds(Fr(3), 2, P)
    for sin_t, cos_t in [(Fr(3, 5), Fr(4, 5)), (Fr(9, 41), Fr(40, 41)), (Fr(13, 85), Fr(84, 85))]:
        cc_hi = -cos_t / 2 - sin_t * s3_lo / 2  # cos(2 pi/3 + t)
        ok(1 + 2 * cc_hi < 0, f"three points with perimeter 2 pi: no longer triangle (sin t = {sin_t})")
    # wrong variant: the bound arcsin(cos r) in place of arcsin(cos^2 r): cos r = 5/13, three points at 120 degrees on the small circle, sin t = 7/25
    cos_r, sin_r, sin_t, cos_t = Fr(5, 13), Fr(12, 13), Fr(7, 25), Fr(24, 25)
    cd = cos_r ** 2 - sin_r ** 2 / 2
    ok(cos_r ** 2 < sin_t <= cos_r, "sin t between cos^2 r and cos r")
    cc_hi = cos_t * cd - sin_t * root_bounds(1 - cd * cd, 2, P)[0]
    ok(1 + 2 * cc_hi < 0, "WRONG VARIANT noticed: Proposition 4 with arcsin(cos r) fails (M has a negative eigenvalue)")
    print(f"| J: configurations with t: {done}")


# ---------------------------------------------------------------- K. search for a counterexample (floating point, evidence only)

def f_det(a):
    a = [row[:] for row in a]
    n, d = len(a), 1.0
    for k in range(n):
        piv = max(range(k, n), key=lambda r: abs(a[r][k]))
        if a[piv][k] == 0.0:
            return 0.0
        if piv != k:
            a[k], a[piv] = a[piv], a[k]
            d = -d
        d *= a[k][k]
        for i in range(k + 1, n):
            f = a[i][k] / a[k][k]
            for j in range(k, n):
                a[i][j] -= f * a[k][j]
    return d


def f_gram(D):
    n = len(D) - 1
    return [[(D[0][j] + D[0][k] - D[j][k]) / 2 for k in range(1, n + 1)] for j in range(1, n + 1)]


def f_circ2(D):
    G = f_gram(D)
    a = float_solve(G, [G[j][j] / 2 for j in range(len(G))])
    return None if a is None else sum(a[j] * G[j][j] for j in range(len(G))) / 2


def check_search(rng) -> None:
    section("K search for a counterexample (floating point, evidence only)")
    lowest = {"1a": 9.0, "1c": 9.0, "T2": 9.0, "L3": 9.0}

    def sqdist(pts):
        return [[sum((a - b) ** 2 for a, b in zip(p, q)) for q in pts] for p in pts]

    def value(kind, pts, s, t):
        n = len(pts) - 1
        D = sqdist(pts)
        v2 = f_det(f_gram(D))
        if v2 < 1e-9 or min(D[i][j] for i in range(n + 1) for j in range(i)) < 1e-6:
            return None
        vstar = float(VSTAR2[n]) ** 0.5
        if kind == "1a":
            Ds = [[x ** s for x in row] for row in D]
            r2, r2s = f_circ2(D), f_circ2(Ds)
            return None if r2 is None or r2s is None else (r2 ** s * float(RHO2[n]) ** (1 - s)) / r2s
        if kind == "1c":
            Ds = [[x ** s for x in row] for row in D]
            return (f_det(f_gram(Ds)) ** 0.5 / factorial(n)) / ((v2 ** 0.5 / factorial(n)) ** s * vstar ** (1 - s))
        Dt = [[0.0 if i == j else (D[i][j] ** 0.5 + t) ** 2 for j in range(n + 1)] for i in range(n + 1)]
        vt = f_det(f_gram(Dt)) ** 0.5 / factorial(n)
        return vt ** (1 / n) / ((v2 ** 0.5 / factorial(n)) ** (1 / n) + t * vstar ** (1 / n))

    for n in range(2, 6):
        for kind in ("1a", "1c", "T2"):
            for s, t in [(0.03, 0.01), (0.5, 1.0), (0.97, 30.0)]:
                best_all = 9.0
                for start in range(6):
                    pts = sample_points(n, ["gauss", "flat", "needle"][start % 3], rng)
                    if len(pts[0]) != n:
                        continue
                    best = value(kind, pts, s, t)
                    if best is None:
                        continue
                    step = 0.5
                    for it in range(250):
                        new = [[x + step * rng.gauss(0, 1) for x in p] for p in pts]
                        v = value(kind, new, s, t)
                        if v is not None and v < best:
                            pts, best = new, v
                        elif it % 25 == 24:
                            step *= 0.7
                    best_all = min(best_all, best)
                lowest[kind] = min(lowest[kind], best_all)
                ok(best_all >= 1 - 1e-9, f"search: lowest ratio {best_all:.12f} for {kind}, n={n}, s={s}, t={t}")
    # Lemma 3: maximise over unit vectors; for given B the best weights are A^-1 1 / (1^T A^-1 1)
    for m in range(2, 7):
        for s in (0.03, 0.5, 0.97):
            def val(vecs):
                C = [[sum(a * b for a, b in zip(u, v)) for v in vecs] for u in vecs]
                A = [[0.0 if i == j else max(0.0, (m - 1) / m * (1 - C[i][j])) ** s for j in range(m)] for i in range(m)]
                x = float_solve(A, [1.0] * m)
                if x is None or abs(sum(x)) < 1e-9:
                    return None
                l = [v / sum(x) for v in x]
                return sum(l[i] * l[j] * A[i][j] for i in range(m) for j in range(m)) / (1 - 1 / m)

            worst = 0.0
            for start in range(4):
                def unit(v):
                    r = math.sqrt(sum(x * x for x in v))
                    return [x / r for x in v]
                vecs = [unit([rng.gauss(0, 1) for _ in range(m)]) for _ in range(m)]
                best = val(vecs)
                if best is None:
                    continue
                step = 0.5
                for it in range(200):
                    new = [unit([x + step * rng.gauss(0, 1) for x in v]) for v in vecs]
                    v = val(new)
                    if v is not None and v > best:
                        vecs, best = new, v
                    elif it % 25 == 24:
                        step *= 0.7
                worst = max(worst, best)
            lowest["L3"] = min(lowest["L3"], 2 - worst)
            ok(worst <= 1 + 1e-9, f"search: largest ratio {worst:.12f} for Lemma 3, m={m}, s={s}")
    print("| K: lowest ratio found (1 = equality): " + ", ".join(f"{k}: {v:.12f}" for k, v in lowest.items()))


# ---------------------------------------------------------------- main

def main() -> int:
    start = time.time()
    rng = random.Random(20261228)
    steps = [check_constants, lambda: check_lemma1(rng), check_lemma2, lambda: check_lemma3(rng), lambda: check_rational_simplices(rng),
             lambda: check_integer_corners(rng), check_recount, lambda: check_theorem3(rng), lambda: check_proposition4(rng), lambda: check_search(rng)]
    for step in steps:
        t0 = time.time()
        step()
        print(f"| ... {SECTION}: {time.time() - t0:.1f} s")
    print("| section: checks, failures")
    for name, (cnt, bad) in PER_SECTION.items():
        if cnt:
            print(f"|   {name}: {cnt}, {bad}")
    print(f"| time {time.time() - start:.0f} s")
    print(f"checks: {CHECKS}, failures: {len(FAILS)}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
