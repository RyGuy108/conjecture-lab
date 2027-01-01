"""Reviewer's own check of problems/mixer_best_loading (PROOF.md at commit 3b255375). Imports nothing from problems/.

Run:  python mixer_best_loading_fable_own.py            (all checks, then the wrong variants)
      python mixer_best_loading_fable_own.py --quick    (smaller ranges)
      python mixer_best_loading_fable_own.py --big      (Theorem 1 also for n = 26)

Model, from the source (3.1): n cells in a row; in one step a particle goes one cell left with probability q, one cell right with
probability q, stays with probability 1 - 2q; a move over an end leaves it where it is.  q = a/b.  Everything about distances is done
with integers (all concentrations multiplied by b^N).  The order of the source is decided exactly in Z[2cos(2 pi/4n)].
Floating point is used only to cross-check the exact parts against the cosine formulas, and says so.
"""

from __future__ import annotations

import math
import sys
import time
from fractions import Fraction
from itertools import combinations, product

import numpy as np
import sympy

CHECKS = 0
QUICK = "--quick" in sys.argv


class Failed(Exception):
    pass


def need(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        raise Failed(msg)


# ---------------------------------------------------------------- the chain, from the definition

def move(rows, a, b, loop=False):
    """One step for every row of an integer array (loads x cells); result is b times the true vector.  Push form: the content of
    cell i is sent to its neighbours."""
    n = rows.shape[1]
    new = (b - 2 * a) * rows
    for i in range(n):
        left = i - 1 if i > 0 else (n - 1 if loop else 0)
        right = i + 1 if i < n - 1 else (0 if loop else n - 1)
        new[:, left] += a * rows[:, i]
        new[:, right] += a * rows[:, i]
    return new


def source_matrix(n, q):
    """(3.1) of the source: p on the diagonal, q beside it, p + q in the two corners."""
    p = 1 - 2 * q
    m = [[Fraction(0)] * n for _ in range(n)]
    for i in range(n):
        m[i][i] = p
        if i:
            m[i][i - 1] = q
        if i < n - 1:
            m[i][i + 1] = q
    m[0][0] += q
    m[n - 1][n - 1] += q
    return m


def sign_loads(n, ones=None, dtype=np.int64):
    """Sign vectors (+1 where the load has a one) of all half loads whose first cell is +."""
    ones = n // 2 if ones is None else ones
    v = np.arange(1 << (n - 1), dtype=np.uint32)
    v = v[np.bitwise_count(v) == ones - 1]
    out = np.empty((len(v), n), dtype=dtype)
    out[:, 0] = 1
    for j in range(1, n):
        out[:, j] = 2 * ((v >> np.uint32(j - 1)) & 1).astype(dtype) - 1
    return out


def pattern_signs(n):
    return np.array([1 if i % 4 in (0, 3) else -1 for i in range(n)], dtype=np.int64)


def as_exact(arr, a, b, steps, n):
    """int64 if b^steps squared times n stays far below 2^62, else Python integers."""
    if 2 * steps * math.log2(b) + math.log2(4 * n) < 60:
        return arr.astype(np.int64)
    return arr.astype(object)


def squared_sizes(signs, a, b, steps, loop=False):
    """List over N = 1..steps of the integer vector  b^(2N) * |P^N y|^2, one entry per load."""
    rows = as_exact(signs, a, b, steps, signs.shape[1])
    out = []
    for _ in range(steps):
        rows = move(rows, a, b, loop)
        out.append((rows * rows).sum(axis=1))
    return out


# ---------------------------------------------------------------- section A: the model is the one of the source

def check_model():
    for n in range(2, 9):
        for q in (Fraction(1, 4), Fraction(1, 7), Fraction(1, 2)):
            a, b = q.numerator, q.denominator
            m = source_matrix(n, q)
            need(all(m[i][j] == m[j][i] for i in range(n) for j in range(n)), "P symmetric")
            need(all(sum(r) == 1 for r in m), "rows of P sum to 1")
            unit = np.eye(n, dtype=object)
            moved = move(unit, a, b)
            need(all(Fraction(int(moved[i, j]), b) == m[i][j] for i in range(n) for j in range(n)), f"move != (3.1), n={n}")
    # eigenvectors (floating point): P u_k = l_k u_k, l_k = 1 - 2q + 2q cos(k pi/n)
    for n in range(2, 13):
        for q in (0.25, 0.4, 0.05):
            P = np.array([[float(v) for v in r] for r in source_matrix(n, Fraction(q).limit_denominator(100))])
            for k in range(n):
                u = np.cos(math.pi * k * (2 * np.arange(n) + 1) / (2 * n))
                need(np.abs(P @ u - (1 - 2 * q + 2 * q * math.cos(math.pi * k / n)) * u).max() < 1e-12, "eigenvector")


# ---------------------------------------------------------------- section B: the order of the source, exactly

def real_cyclotomic(d):
    """Minimal polynomial Psi of w = 2cos(2 pi/d), d >= 3, as a list of integers, constant term first.
    From Phi_d(t) = t^h Psi(t + 1/t): Psi(w) = a_h + sum_j a_(h+j) C_j(w), C_j(t + 1/t) = t^j + t^-j."""
    t = sympy.Symbol("t")
    coeffs = [int(c) for c in reversed(sympy.Poly(sympy.cyclotomic_poly(d, t), t).all_coeffs())]
    h = (len(coeffs) - 1) // 2
    need(len(coeffs) == 2 * h + 1 and coeffs == coeffs[::-1], "Phi_d palindromic")
    C = [[2], [0, 1]]
    for j in range(2, h + 1):
        nxt = [0] + C[-1]
        for i, c in enumerate(C[-2]):
            nxt[i] -= c
        C.append(nxt)
    psi = [0] * (h + 1)
    psi[0] += coeffs[h]
    for j in range(1, h + 1):
        for i, c in enumerate(C[j]):
            psi[i] += coeffs[h + j] * c
    need(psi[-1] == 1, "Psi monic")
    return psi


def cos_table(d):
    """C_m(w) = 2cos(2 pi m/d) reduced modulo Psi_d, for m = 0..d-1, as integer vectors of length deg Psi_d."""
    psi = real_cyclotomic(d)
    h = len(psi) - 1

    def times_w(v):
        s = [0] + v
        top = s.pop()
        return [s[i] - top * psi[i] for i in range(h)]

    one = [1] + [0] * (h - 1)
    table = [[2 * c for c in one], times_w(one)]
    for m in range(2, d + 2):
        w = times_w(table[-1])
        table.append([w[i] - table[-2][i] for i in range(h)])
    # w really is 2cos(2 pi/d): the recurrence closes after d steps, and C_(d/2) = -2.  A wrong Psi would not pass both.
    need(table[d] == table[0] and table[d + 1] == table[1], f"C_d = C_0 modulo Psi_{d}")
    need(d % 2 or table[d // 2] == [-2] + [0] * (h - 1), "C_(d/2) = -2")
    w = 2 * math.cos(2 * math.pi / d)
    need(abs(sum(c * w**i for i, c in enumerate(psi))) < 1e-7, "Psi(w) = 0 numerically")
    x = sympy.Symbol("x")
    need(sympy.Poly(sum(c * x**i for i, c in enumerate(psi)), x).is_irreducible, f"Psi_{d} irreducible")
    for m in (1, 3, d // 3, d - 1):
        need(abs(sum(c * w**i for i, c in enumerate(table[m])) - 2 * math.cos(2 * math.pi * m / d)) < 1e-7, "C_m numerically")
    return np.array(table[:d], dtype=np.int64)


def first_nonzero_mode(n, signs=None, target=None):
    """For every half load (first cell +) the least k >= 1 with <x, u_k> != 0, exactly.  <x, u_k> = <y, u_k>/2 for k >= 1.
    Only k <= n/2 is looked at; the result is n/2 + 1 if all of these vanish."""
    d = 4 * n
    table = cos_table(d)
    signs = sign_loads(n, dtype=np.int8) if signs is None else signs
    first = np.full(len(signs), n // 2 + 1, dtype=np.int64)
    alive = np.arange(len(signs))
    for k in range(1, n // 2 + 1):
        twice_u = table[[(k * (2 * i + 1)) % d for i in range(n)]]  # cells x degree
        nonzero = np.concatenate([(signs[alive[lo:lo + 200000]].astype(np.int64) @ twice_u != 0).any(axis=1)
                                  for lo in range(0, len(alive), 200000)]) if len(alive) else np.zeros(0, bool)
        first[alive[nonzero]] = k
        alive = alive[~nonzero]
    return signs, first


def check_source_order(top):
    """Theorem 1 for even n <= top: the loads orthogonal to u_1..u_(n/2-1) are exactly the pattern (and its complement)."""
    seconds = {}
    for n in range(2, top + 1, 2):
        signs, first = first_nonzero_mode(n)
        need(len(signs) == math.comb(n, n // 2) // 2, "number of half loads")
        best = np.flatnonzero(first == first.max())
        need(first.max() == n // 2, f"n={n}: the largest first mode is not n/2")
        need(len(best) == 1 and (signs[best[0]] == pattern_signs(n)).all(), f"n={n}: best in the source's order is not only the pattern")
        rest = np.delete(first, best[0])
        seconds[n] = int(rest.max()) if len(rest) else None
        need(len(rest) == 0 or rest.max() < n // 2, "another load reaches n/2")
        if n <= 12:  # floating-point cross-check of the exact first mode against the cosines
            for row, f in zip(signs, first):
                for k in range(1, n // 2 + 1):
                    val = float(np.dot(row, np.cos(math.pi * k * (2 * np.arange(n) + 1) / (2 * n))))
                    if k <= f:  # zero before the first mode, not zero at it
                        need((abs(val) < 1e-9) == (k < f), f"n={n}: float and exact disagree")
    return seconds


# ---------------------------------------------------------------- section C: Lemma 6, identities (4), (5)

def all_signs(n, lo, hi):
    v = np.arange(lo, hi, dtype=np.int64)
    return 2 * ((v[:, None] >> np.arange(n)) & 1) - 1


def row_matrix(n):
    A = np.zeros((n, n), dtype=object)
    for i in range(n):
        A[i, max(i - 1, 0)] += 1
        A[i, min(i + 1, n - 1)] += 1
    return A


def lemma6_parts(y):
    """From the definitions of the proof: even extension Y on the circle of 2n places, x_j, R_0, R_1, R_2, z_j."""
    Y = np.concatenate([y, y[:, ::-1]], axis=1)
    x = Y + np.roll(Y, -1, 1) + np.roll(Y, -2, 1) + np.roll(Y, -3, 1)
    R = [(x * np.roll(x, -h, 1)).sum(axis=1) for h in range(3)]
    z = x + np.roll(x, -2, 1)
    return Y, x, R, z


def check_lemma6(top, bound=4, exception=True, factor=32, mirror=True):
    least = {}
    for n in range(2, top + 1):
        A = row_matrix(n)
        two = 2 * np.eye(n, dtype=object)
        Q = (A @ A @ A @ (two + A) @ (two + A)).astype(np.int64)  # 32 c^3 (1+c)^2 at c = A/2
        ystar = pattern_signs(n)
        lowest = None
        for lo in range(0, 1 << n, 1 << 16):
            y = all_signs(n, lo, min(lo + (1 << 16), 1 << n))
            if mirror:
                Y, x, R, z = lemma6_parts(y)
            else:  # wrong variant: periodic instead of mirrored extension
                Y = np.concatenate([y, y], axis=1)
                x = Y + np.roll(Y, -1, 1) + np.roll(Y, -2, 1) + np.roll(Y, -3, 1)
                R = [(x * np.roll(x, -h, 1)).sum(axis=1) for h in range(3)]
                z = x + np.roll(x, -2, 1)
            lhs = R[0] + 2 * R[1] + R[2]
            need((x * np.roll(x, -1, 1) >= 0).all(), f"n={n}: some x_j x_(j+1) < 0")
            need((2 * (R[0] + R[2]) == (z * z).sum(axis=1)).all(), f"n={n}: (5)")
            need((z % 2 == 0).all(), "z_j even")
            # identity (4) in exact form: 32 sum_k e_k f(c_k) = y^T [32 f(A/2)] y, f(c) = c^3 (1+c)^2
            quad = ((y @ Q) * y).sum(axis=1)
            need((lhs * 32 == factor * quad).all(), f"n={n}: (4) with factor {factor}")
            is_star = (y == ystar).all(axis=1) | (y == -ystar).all(axis=1) if n % 2 == 0 else np.zeros(len(y), bool)
            # the step "all z_j = 0 forces x = 0 and y = +-y*"
            allzero = (z == 0).all(axis=1)
            need(((x[allzero] == 0).all()), f"n={n}: z = 0 but x != 0")
            need((allzero == is_star).all(), f"n={n}: z = 0 exactly for +-y*")
            need((lhs[is_star] == 0).all(), "lhs = 0 on y*")
            others = lhs if not exception else lhs[~is_star]
            need((others >= bound).all(), f"n={n}: R_0 + 2R_1 + R_2 < {bound} for some sign vector")
            need(((R[0] + R[2])[~is_star] >= 4).all(), f"n={n}: R_0 + R_2 < 4")
            if (~is_star).any():
                m = int(lhs[~is_star].min())
                lowest = m if lowest is None else min(lowest, m)
            if n <= 12:  # floating point: the sum over modes as printed in Lemma 6
                i = np.arange(n)
                total = np.zeros(len(y))
                for k in range(n):
                    u = np.cos(math.pi * k * (2 * i + 1) / (2 * n))
                    c = math.cos(math.pi * k / n)
                    total += (y @ u) ** 2 / (u @ u) * c**3 * (1 + c) ** 2
                need(np.abs(factor * total - lhs).max() < 1e-7, f"n={n}: (4) against the cosines")
        least[n] = lowest
    return least


def check_quadratic_form(top):
    """(4) as an identity of quadratic forms in y (not only for signs): E^T T^T (2 + 2(S + S^-1) + S^2 + S^-2) T E = 2 A^3 (2 + A)^2."""
    for n in range(2, top + 1):
        m = 2 * n
        E = np.zeros((m, n), dtype=object)
        for j in range(n):
            E[j, j] = 1
            E[m - 1 - j, j] = 1
        S = np.zeros((m, m), dtype=object)
        for j in range(m):
            S[j, (j + 1) % m] = 1  # (S Y)_j = Y_(j+1)
        eye = np.eye(m, dtype=object)
        T = (eye + S) @ (eye + S @ S)
        M = 2 * eye + 2 * (S + S.T) + S @ S + (S @ S).T
        left = E.T @ T.T @ M @ T @ E
        A = row_matrix(n)
        two = 2 * np.eye(n, dtype=object)
        need((left == 2 * (A @ A @ A @ (two + A) @ (two + A))).all(), f"n={n}: quadratic forms of (4)")
        need((S @ E == E @ A - S.T @ E).all(), f"n={n}: the extension of Ay is (S + S^-1) Y")


# ---------------------------------------------------------------- section D: distances after N steps (Theorem 2)

CLAIMED_FIRST = {  # (n, a, b): first step at which the patterns are the only best half loads (claims.toml, first_steps)
    (4, 1, 4): 2, (6, 1, 4): 3, (8, 1, 4): 3, (10, 1, 4): 3, (12, 1, 4): 3, (14, 1, 4): 3,
    (4, 1, 8): 5, (6, 1, 8): 6, (8, 1, 8): 6, (10, 1, 8): 7,
    (4, 1, 16): 10, (6, 1, 16): 12, (8, 1, 16): 13, (10, 1, 16): 14,
    (4, 3, 10): 2, (6, 3, 10): 2, (8, 3, 10): 2, (10, 3, 10): 2,
    (4, 1, 3): 2, (6, 1, 3): 2, (8, 1, 3): 2, (10, 1, 3): 2,
    (4, 2, 5): 1, (6, 2, 5): 1, (8, 2, 5): 1, (10, 2, 5): 1,
    (4, 1, 2): 1, (6, 1, 2): 1, (8, 1, 2): 1, (10, 1, 2): 1,
}


def bound_c(n, a, b):
    """Least integer N >= 1 + (3n)^(1/3) (1-2q)/q, exactly: ((N-1) a)^3 >= 3n (b-2a)^3."""
    N = 1
    while ((N - 1) * a) ** 3 < 3 * n * (b - 2 * a) ** 3:
        N += 1
    return N


def theorem2(n, a, b, extra=3, claimed=None, b_at_third=False, a_unique_at_third=False):
    """All half loads of n cells, q = a/b.  Returns the first step from which the patterns are the only best loads."""
    q = Fraction(a, b)
    signs = sign_loads(n)
    star = int(np.flatnonzero((signs == pattern_signs(n)).all(axis=1))[0])
    alt = np.array([(-1) ** i for i in range(n)], dtype=np.int64)
    steps = (bound_c(n, a, b) if 3 * a < b else 2) + extra
    if claimed is not None:
        steps = max(steps, claimed + extra)
    sizes = squared_sizes(signs, a, b, steps)
    best_flags, only_flags = [], []
    for N, size in enumerate(sizes, start=1):
        own = size[star]
        need(int(own) == n * (b - 2 * a) ** (2 * N), f"(2) at n={n}, q={q}, N={N}")
        low = size.min()
        winners = np.flatnonzero(size == low)
        best_flags.append(bool(own == low))
        only_flags.append(bool(own == low and len(winners) == 1))
        if N == 1:
            s = np.zeros_like(signs)  # s = Ay from the definition of A
            for i in range(n):
                s[:, i] = signs[:, max(i - 1, 0)] + signs[:, min(i + 1, n - 1)]
            rows = move(signs.copy(), a, b)
            need((rows * rows == (b - 2 * a + a * signs * s) ** 2).all(), "(6)")
            if 3 * a < b and n >= 4 or (b_at_third and 3 * a == b):  # (b)
                need(len(winners) == 1 and (signs[winners[0]] == alt).all(), f"(b): n={n}, q={q}: the alternating load is not the only best after one step")
                need(int(low) == 2 * (b - 2 * a) ** 2 + (n - 2) * (b - 4 * a) ** 2, "(b): value")
        if 3 * a > b or (a_unique_at_third and 3 * a == b):  # (a), q > 1/3
            need(only_flags[-1], f"(a): n={n}, q={q}, N={N}: patterns not the only best")
        if 3 * a == b:  # (a), q = 1/3
            need(best_flags[-1], f"(a): q=1/3, N={N}: patterns not best")
            need(N == 1 or only_flags[-1], f"(a): q=1/3, N={N}: patterns not the only best")
            need(N > 1 or n == 2 or not only_flags[-1], "q=1/3, N=1: expected a tie for n >= 4")
        if 3 * a < b:
            if N >= bound_c(n, a, b):  # (c)
                need(only_flags[-1], f"(c): n={n}, q={q}, N={N}")
            # (7): V_N(y) >= (1-2q)^(2N) C(2N,3) a'^3/32, a' = 2q/(1-2q); times b^(2N):
            rhs = Fraction((b - 2 * a) ** (2 * N) * math.comb(2 * N, 3) * (2 * a) ** 3, 32 * (b - 2 * a) ** 3)
            others = np.delete(size, star)
            need(len(others) == 0 or min(int(v) for v in others) >= rhs, f"(7): n={n}, q={q}, N={N}")
    # (d): once best, always best; once the only best, always the only best (within the steps computed)
    for flags in (best_flags, only_flags):
        need(all(flags[i + 1] for i in range(len(flags) - 1) if flags[i]), f"(d): n={n}, q={q}")
    first = only_flags.index(True) + 1 if True in only_flags else None
    if claimed is not None:
        need(first == claimed, f"first step for n={n}, q={q}: computed {first}, claimed {claimed}")
    return first


def check_lemma5_and_1():
    for n in (2, 3, 4, 5, 6, 7, 8):
        for q in (Fraction(1, 20), Fraction(1, 4), Fraction(1, 3), Fraction(2, 5), Fraction(1, 2)):
            a, b = q.numerator, q.denominator
            P = np.array([[float(v) for v in r] for r in source_matrix(n, q)])
            for bits in product((0, 1), repeat=n):
                h = sum(bits)
                if h in (0, n):
                    continue
                y = np.array([[n * v - h for v in bits]], dtype=object)  # n (x - h/n): sum 0
                E = Fraction(int((y * y).sum()))
                V, rows = [], y
                for N in range(1, 6):
                    rows = move(rows, a, b)
                    V.append(Fraction(int((rows * rows).sum()), b ** (2 * N)))
                for M in range(1, 6):
                    for N in range(M, 6):
                        need((V[N - 1] / E) ** M >= (V[M - 1] / E) ** N, "Lemma 5")
                if n <= 6:  # (1), floating point
                    yf = np.array([float(v) for v in y[0]])
                    for N in (1, 3):
                        tot = 0.0
                        for k in range(1, n):
                            u = np.cos(math.pi * k * (2 * np.arange(n) + 1) / (2 * n))
                            lk = 1 - 2 * float(q) + 2 * float(q) * math.cos(math.pi * k / n)
                            tot += (yf @ u) ** 2 / (u @ u) * lk ** (2 * N)
                        need(abs(tot - float(V[N - 1])) < 1e-9 * max(1.0, tot), "(1)")


# ---------------------------------------------------------------- sections E, F: Theorems 3 and 4

def theorem3(n, a, b, steps=5, unique_at_half=False):
    h = n // 3
    rows0 = np.array([[3 * (i in c) - 1 for i in range(n)] for c in combinations(range(n), h)], dtype=object)  # 3x - 1
    target = np.array([2 if i % 3 == 1 else -1 for i in range(n)], dtype=object)
    star = int(np.flatnonzero((rows0 == target).all(axis=1))[0])
    rows = rows0
    for N in range(1, steps + 1):
        rows = move(rows, a, b)
        size = (rows * rows).sum(axis=1)  # 9 b^(2N) V_N
        need(int(size[star]) == 2 * n * (b - 3 * a) ** (2 * N), f"Theorem 3 value, n={n}")
        need(size[star] == size.min(), f"Theorem 3: 010 010 ... not best, n={n}, q={a}/{b}, N={N}")
        if 2 * a < b or unique_at_half:
            need((size == size.min()).sum() == 1, f"Theorem 3: not the only best, n={n}, q={a}/{b}, N={N}")
    return int((size == size.min()).sum())


def theorem4(n, a, b, steps=5, second_for_small_q=False):
    signs = sign_loads(n)
    sizes = squared_sizes(signs, a, b, steps, loop=True)
    alt = np.array([(-1) ** i for i in range(n)], dtype=np.int64)
    pairs = np.array([1 if i % 4 in (2, 3) else -1 for i in range(n)], dtype=np.int64)  # 0011 0011 ...
    for N, size in enumerate(sizes, start=1):
        if 3 * a <= b and not second_for_small_q:
            i = int(np.flatnonzero((signs == alt).all(axis=1))[0])
            need(int(size[i]) == n * (b - 4 * a) ** (2 * N) and size[i] == size.min(), f"Theorem 4, q <= 1/3, n={n}, q={a}/{b}, N={N}")
        if (3 * a >= b or second_for_small_q) and n % 4 == 0:
            i = int(np.flatnonzero((signs == -pairs).all(axis=1) | (signs == pairs).all(axis=1))[0])
            need(int(size[i]) == n * (b - 2 * a) ** (2 * N) and size[i] == size.min(), f"Theorem 4, q >= 1/3, n={n}, q={a}/{b}, N={N}")


# ---------------------------------------------------------------- section G: the source's order outside its range of p

def order_against_speed(n, a, b, steps=200):
    """Pairs of half loads (x, x') that the source's order ranks x strictly better (larger first mode), while x is strictly
    farther from the uniform mixture after every one of the last 20 of the steps."""
    signs, first = first_nonzero_mode(n)
    sizes = squared_sizes(signs.astype(object), a, b, steps)[-20:]
    bad = first[:, None] > first[None, :]
    for s in sizes:
        bad &= (s[:, None] > s[None, :]).astype(bool)
    count = int(bad.sum())
    example = None
    if count:
        i, j = np.argwhere(bad)[0]
        example = ("".join("1" if v > 0 else "0" for v in signs[i]), int(first[i]),
                   "".join("1" if v > 0 else "0" for v in signs[j]), int(first[j]))
    return count, example


def best_loads(n, a, b, N):
    """The best half loads (first cell 1) after N steps, as strings."""
    signs = sign_loads(n)
    size = squared_sizes(signs, a, b, N)[-1]
    return ["".join("1" if v > 0 else "0" for v in signs[i]) for i in np.flatnonzero(size == size.min())]


# ---------------------------------------------------------------- run

def must_fail(name, fn):
    global CHECKS
    try:
        fn()
    except Failed as e:
        CHECKS += 1
        print(f"  wrong variant noticed: {name}  [{str(e)[:70]}]")
        return
    raise Failed(f"WRONG VARIANT NOT NOTICED: {name}")


def wrong_pattern_order():
    n = 8
    signs, first = first_nonzero_mode(n)
    wrong = np.array([1, 1, -1, -1, 1, 1, -1, -1])
    i = int(np.flatnonzero((signs == wrong).all(axis=1))[0])
    need(first[i] == n // 2, "1100 1100 is not orthogonal to u_1..u_3")


def main():
    t0 = time.time()
    top_order = 16 if QUICK else (26 if "--big" in sys.argv else 24)
    top_lemma = 14 if QUICK else 22
    check_model()
    print(f"A  model = (3.1) of the source, eigenvectors: ok   [{time.time() - t0:.1f}s]")

    seconds = check_source_order(top_order)
    print(f"B  Theorem 1, exact, every even n <= {top_order}: only the pattern (and complement) has first mode n/2.")
    print(f"   largest first mode among the other half loads, by n: {seconds}   [{time.time() - t0:.1f}s]")

    least = check_lemma6(top_lemma)
    check_quadratic_form(40)
    print(f"C  Lemma 6, (4), (5), R_1 >= 0, every sign vector, n = 2..{top_lemma} (odd n too); (4) as quadratic forms n <= 40.")
    print(f"   least R_0+2R_1+R_2 over sign vectors other than +-y*, by n: {least}   [{time.time() - t0:.1f}s]")

    check_lemma5_and_1()
    firsts = {}
    for (n, a, b), claimed in CLAIMED_FIRST.items():
        firsts[(n, a, b)] = theorem2(n, a, b, claimed=claimed)
    extra = {}
    grid = [(1, 20), (1, 5), (33, 100), (1, 3), (17, 50), (7, 20), (9, 20), (1, 2), (1, 4), (3, 10), (2, 5)]
    for n in (2, 4, 6, 8, 10) + (() if QUICK else (12,)):
        for a, b in grid:
            if (n, a, b) not in firsts:
                extra[(n, f"{a}/{b}")] = theorem2(n, a, b)
    for n in (16, 18) + (() if QUICK else (20, 22)):
        extra[(n, "1/4")] = theorem2(n, 1, 4, extra=1)
    for n in (12, 14):
        for a, b in ((1, 8), (1, 3), (2, 5)):
            extra[(n, f"{a}/{b}")] = theorem2(n, a, b, extra=1)
    need([bound_c(n, 1, 4) for n in (4, 6, 8, 10, 12, 14)] == [6, 7, 7, 8, 8, 8], "bound (c) at q = 1/4")
    print(f"D  Theorem 2 (a)-(d), (2), (6), (7), Lemma 5, (1): all half loads; the 30 claimed first steps agree.")
    print(f"   first steps outside the claim (not claimed by the folder): {extra}   [{time.time() - t0:.1f}s]")

    for n, N in ((4, 1), (6, 2), (14, 2), (16, 2), (16, 3), (18, 3)):
        print(f"   q = 1/4, n = {n}: best half loads after {N} steps: {best_loads(n, 1, 4, N)}")
    need(best_loads(6, 1, 4, 3) == ["100110"] and best_loads(10, 1, 4, 3) == ["1001100110"], "pattern at step 3")

    ties = {}
    for n in (3, 6, 9, 12) + (() if QUICK else (15,)):
        for a, b in ((1, 20), (1, 4), (1, 3), (2, 5), (49, 100), (1, 2)):
            ties[(n, f"{a}/{b}")] = theorem3(n, a, b)
    print(f"E  Theorem 3: all loads with n/3 ones, n = 3..15; number of best loads at q = 1/2, by n: "
          f"{ {n: v for (n, q), v in ties.items() if q == '1/2'} }   [{time.time() - t0:.1f}s]")

    for n in (4, 6, 8, 10, 12) + (() if QUICK else (14, 16)):
        for a, b in ((1, 20), (1, 4), (3, 10), (1, 3), (7, 20), (2, 5), (1, 2)):
            theorem4(n, a, b)
    print(f"F  Theorem 4: all half loads on the loop, n = 4..16   [{time.time() - t0:.1f}s]")

    for n, a, b in ((6, 1, 4), (8, 1, 4), (10, 1, 4), (12, 1, 4), (8, 1, 8), (8, 2, 5), (8, 1, 2), (10, 1, 2), (12, 3, 10), (12, 2, 5), (12, 9, 20), (12, 1, 2)):
        count, example = order_against_speed(n, a, b)
        print(f"G  n={n}, q={a}/{b}: pairs ranked by the source's order against the distances at steps 181..200: {count}"
              + (f"; e.g. {example[0]} (first mode {example[1]}) is ranked above {example[2]} (first mode {example[3]}) but is farther" if example else ""))
        if 4 * a <= b:
            need(count == 0, "inside the source's range the order should agree with the distances for large N")

    print("H  wrong variants, each must be noticed:")
    must_fail("1100 1100 is best in the source's order (n = 8)", wrong_pattern_order)
    must_fail("Lemma 6 with 3/8 instead of 1/8 (lhs >= 12)", lambda: check_lemma6(8, bound=12))
    must_fail("Lemma 6 without the exception of y*", lambda: check_lemma6(8, exception=False))
    must_fail("(4) with factor 16", lambda: check_lemma6(6, factor=16))
    must_fail("Lemma 6 with a periodic extension", lambda: check_lemma6(7, mirror=False))
    must_fail("first step 2 for n = 6, q = 1/4", lambda: theorem2(6, 1, 4, claimed=2))
    must_fail("first step 4 for n = 6, q = 1/4", lambda: theorem2(6, 1, 4, claimed=4))
    must_fail("(b) also at q = 1/3", lambda: theorem2(6, 1, 3, b_at_third=True))
    must_fail("(a): only best at N = 1 for q = 1/3", lambda: theorem2(8, 1, 3, a_unique_at_third=True))
    must_fail("Theorem 3: only best at q = 1/2", lambda: theorem3(3, 1, 2, unique_at_half=True))
    must_fail("Theorem 4: 0011 best on the loop at q = 1/4", lambda: theorem4(8, 1, 4, second_for_small_q=True))
    print(f"\nALL OK: {CHECKS} checks, {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Failed as e:
        print(f"FAILED after {CHECKS} checks: {e}")
        raise SystemExit(1)
