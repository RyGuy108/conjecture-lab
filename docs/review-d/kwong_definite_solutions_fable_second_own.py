#!/usr/bin/env python3
"""Reviewer's own checks for problems/kwong_definite_solutions (account D, model claude-fable-5-2).

Written from STATEMENT.md and PROOF.md only.  Imports nothing from problems/.  Exact arithmetic (fractions, whole numbers,
sympy polynomials) throughout.  Prints a count of checks; exits 1 if any check fails.

    uv run --no-sync python kwong_definite_solutions_fable_own.py            # about 1 minute
    uv run --no-sync python kwong_definite_solutions_fable_own.py --more     # also ASMs of order 7, more orders in part G

Parts
  A  alternating sign matrices of order <= 6 from the definition; A_n(x); the printed A_3, A_4, A_5
  B  formula (2): W_n(x) from derivatives of f against the sum over ASMs, at rational points, also for c < 1 and x = 0
  C  section 1: the matrix equation solved as a linear system for a non-diagonal A, against the entrywise formula
  D  t_3 = 8 and t_4 = 4 from the definition, as polynomial certificates (positive coefficients after a_i = u + v_1 + ... + v_i)
  E  the zeros s_n, n <= 14, to 8 decimals from the matrices M_n(t) alone (no ASMs); strict decrease
  F  t_n for n = 5..8 from the kernel matrix: thresholds for clustered nodes, and random nodes at t just below t_n
  G  (P_n) sampled: W_k(x) > 0 for k <= n on a grid of x at t just below 2 + s_n, for n <= 10 and n = 15, 16, 20;
     for n = 15, 16, 20 also the kernel matrix itself: threshold for merged nodes, random nodes just below 2 + s_n
  H  wrong variants that must fail
"""
from __future__ import annotations

import itertools
import random
import sys
import time
from fractions import Fraction as Fr
from math import comb, factorial

MORE = "--more" in sys.argv
CHECKS = 0
FAILED: list[str] = []
T0 = time.time()


def ok(cond: bool, label: str) -> bool:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILED.append(label)
        print("  FAIL:", label)
    return bool(cond)


def must_fail(cond: bool, label: str) -> None:
    """A deliberately wrong variant: the test must notice it."""
    ok(not cond, "wrong variant not noticed: " + label)


def stamp(name: str) -> None:
    print(f"[{time.time() - T0:6.1f} s] {name}: {CHECKS} checks so far, {len(FAILED)} failed")


# ----------------------------------------------------------------------------- exact linear algebra
def det(m: list[list[Fr]]) -> Fr:
    m = [row[:] for row in m]
    n, d = len(m), Fr(1)
    for k in range(n):
        p = next((i for i in range(k, n) if m[i][k] != 0), None)
        if p is None:
            return Fr(0)
        if p != k:
            m[k], m[p], d = m[p], m[k], -d
        d *= m[k][k]
        inv = 1 / m[k][k]
        for i in range(k + 1, n):
            if m[i][k] != 0:
                f = m[i][k] * inv
                m[i] = [a - f * b for a, b in zip(m[i], m[k])]
    return d


def pivots(m: list[list[Fr]]) -> list[Fr]:
    """Pivots of elimination without row exchanges: the quotients of consecutive leading principal minors. Stops at a pivot <= 0."""
    m = [row[:] for row in m]
    n, out = len(m), []
    for k in range(n):
        out.append(m[k][k])
        if m[k][k] <= 0:
            return out
        inv = 1 / m[k][k]
        for i in range(k + 1, n):
            if m[i][k] != 0:
                f = m[i][k] * inv
                m[i] = [a - f * b for a, b in zip(m[i], m[k])]
    return out


def is_pd(m: list[list[Fr]]) -> bool:
    """Symmetric matrix positive definite: all leading principal minors positive."""
    p = pivots(m)
    return len(p) == len(m) and p[-1] > 0


def solve(a: list[list[Fr]], b: list[Fr]) -> list[Fr]:
    n = len(a)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for k in range(n):
        p = next(i for i in range(k, n) if m[i][k] != 0)
        m[k], m[p] = m[p], m[k]
        inv = 1 / m[k][k]
        m[k] = [x * inv for x in m[k]]
        for i in range(n):
            if i != k and m[i][k] != 0:
                f = m[i][k]
                m[i] = [x - f * y for x, y in zip(m[i], m[k])]
    return [m[i][n] for i in range(n)]


def matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def transpose(a):
    return [list(r) for r in zip(*a)]


# ----------------------------------------------------------------------------- the function f and its derivatives
def derivs(c: Fr, ex: Fr, m: int) -> list[Fr]:
    """f^(j)(x), j = 0..m, for f = 1/(cosh x + c) at the point with e^x = ex, from (cosh x + c) f = 1 and Leibniz's rule."""
    ch, sh = (ex + 1 / ex) / 2, (ex - 1 / ex) / 2
    f = [1 / (ch + c)]
    for k in range(1, m + 1):
        s = sum(comb(k, j) * (ch if j % 2 == 0 else sh) * f[k - j] for j in range(1, k + 1))
        f.append(-s / (ch + c))
    return f


def w_dets(c: Fr, ex: Fr, n: int) -> list[Fr]:
    """W_1(x), ..., W_n(x) of PROOF.md (2): W_k = (-1)^(k(k-1)/2) det[f^(i+j)(x)], 0 <= i, j < k."""
    f = derivs(c, ex, 2 * n - 2)
    return [(-1) ** (k * (k - 1) // 2) * det([[f[i + j] for j in range(k)] for i in range(k)]) for k in range(1, n + 1)]


def m_matrix(c: Fr, n: int) -> list[list[Fr]]:
    """M_n(t) = [(-1)^j f^(i+j)(0)], t = 2c (PROOF.md, section 3)."""
    f = derivs(c, Fr(1), 2 * n - 2)
    return [[(-1) ** j * f[i + j] for j in range(n)] for i in range(n)]


def kernel(nodes: list[Fr], t: Fr) -> list[list[Fr]]:
    """[1/(a_i^2 + a_j^2 + t a_i a_j)]: the solution X for A = diag(a) and B = the matrix of ones."""
    return [[1 / (x * x + y * y + t * x * y) for y in nodes] for x in nodes]


# ----------------------------------------------------------------------------- part A: alternating sign matrices
def asm_rows(n: int) -> list[tuple[int, ...]]:
    out = []

    def go(row: list[int], last: int) -> None:
        if len(row) == n:
            if last == 1:
                out.append(tuple(row))
            return
        go(row + [0], last)
        go(row + [1 if last != 1 else -1], 1 if last != 1 else -1)

    go([], -1)  # "last = -1" before the row: the first entry different from 0 must be 1
    return out


def asm_table(n: int) -> dict[tuple[int, int], int]:
    """The number of ASMs of order n with given (d, mu), from the definitions in PROOF.md, section 4."""
    rows = asm_rows(n)
    table: dict[tuple[int, int], int] = {}
    mat: list[tuple[int, ...]] = []

    def finish() -> None:
        mu = eq = ne = 0
        col = [0] * n
        for row in mat:
            h = 0
            for j, e in enumerate(row):
                if e == 0:
                    if h == col[j]:
                        eq += 1
                    else:
                        ne += 1
                elif e == -1:
                    mu += 1
                h += e
                col[j] += e
        assert (eq - ne) % 2 == 0 and eq + ne == n * (n - 1) - 2 * mu
        key = ((eq - ne) // 2, mu)
        table[key] = table.get(key, 0) + 1

    def go(col: tuple[int, ...]) -> None:
        if len(mat) == n:
            if all(x == 1 for x in col):
                finish()
            return
        for row in rows:
            new = tuple(x + e for x, e in zip(col, row))
            if all(x in (0, 1) for x in new):
                mat.append(row)
                go(new)
                mat.pop()

    go((0,) * n)
    return table


def cheb(k: int, z: Fr) -> Fr:
    """T_k(z), so cosh(k y) = T_k(cosh y)."""
    a, b = Fr(1), z
    if k == 0:
        return a
    for _ in range(k - 1):
        a, b = b, 2 * z * b - a
    return b


def e_sum(table: dict[tuple[int, int], int], chy: Fr, t: Fr) -> Fr:
    """E_n = sum over ASMs of cosh(y d(M)) (2 cosh y - t)^mu(M); equal to the sum with e^(y d) when the table is even in d."""
    return sum(cnt * cheb(abs(d), chy) * (2 * chy - t) ** mu for (d, mu), cnt in table.items())


def a_poly(table: dict[tuple[int, int], int]) -> list[int]:
    """Coefficients of A_n(x) = sum of x^mu(M)."""
    top = max(mu for _, mu in table)
    return [sum(cnt for (_, mu), cnt in table.items() if mu == k) for k in range(top + 1)]


def part_a() -> dict[int, dict[tuple[int, int], int]]:
    tables = {}
    robbins = {1: 1, 2: 2, 3: 7, 4: 42, 5: 429, 6: 7436, 7: 218348}
    for n in range(1, (7 if MORE else 6) + 1):
        tab = asm_table(n)
        tables[n] = tab
        ok(sum(tab.values()) == robbins[n], f"A: number of ASMs of order {n}")
        ok(sum(cnt for (d, mu), cnt in tab.items() if mu == 0) == factorial(n), f"A: A_{n}(0) = n!")
        ok(all(tab.get((-d, mu), 0) == cnt for (d, mu), cnt in tab.items()), f"A: the table of order {n} is even in d")
        ok(all(abs(d) + mu <= n * (n - 1) // 2 for d, mu in tab), f"A: |d| + mu <= n(n-1)/2, order {n}")
    ok(a_poly(tables[2]) == [2], "A: E_2 has no entry -1")
    ok(tables[2] == {(1, 0): 1, (-1, 0): 1}, "A: E_2 = 2 cosh y")
    ok(a_poly(tables[3]) == [6, 1], "A: A_3(-s) = 6 - s")
    ok(a_poly(tables[4]) == [24, 16, 2], "A: A_4(-s) = 24 - 16 s + 2 s^2")
    # A_5(-s) = (s - 2)(s^3 - 12 s^2 + 70 s - 60) = s^4 - 14 s^3 + 94 s^2 - 200 s + 120
    a5 = a_poly(tables[5])
    ok([a5[k] * (-1) ** k for k in range(5)] == [120, -200, 94, -14, 1], "A: A_5(-s) = (s-2)(s^3 - 12 s^2 + 70 s - 60)")
    must_fail(a_poly(tables[4]) == [24, 16, 3], "A_4 with another coefficient")
    stamp("A (ASMs)")
    return tables


# ----------------------------------------------------------------------------- part B: formula (2)
def rhs_2(table, n: int, c: Fr, ex: Fr, power_shift: int = 0) -> Fr:
    ch = (ex + 1 / ex) / 2
    chy = (c * ch + 1) / (ch + c)
    sf = 1
    for k in range(n):
        sf *= factorial(k)
    return Fr(sf * sf, 2 ** (n * (n - 1) // 2)) * (ch + c) ** (-(n * (n + 1) // 2) + power_shift) * e_sum(table, chy, 2 * c)


def part_b(tables) -> None:
    rng = random.Random(20270101)
    points = [(Fr(3, 2), Fr(1)), (Fr(4), Fr(1)), (Fr(1), Fr(7, 3)), (Fr(1, 3), Fr(5, 2)), (Fr(-1, 2), Fr(3)), (Fr(0), Fr(2))]
    points += [(Fr(rng.randint(101, 900), 100), Fr(rng.randint(101, 4000), 100)) for _ in range(4)]
    for n, tab in tables.items():
        for c, ex in points:
            w = w_dets(c, ex, n)[-1]
            ok(w == rhs_2(tab, n, c, ex), f"B: (2) for n = {n}, c = {c}, e^x = {ex}")
        # x = 0: det M_n(t) = W_n(0) = const * A_n(2 - t) / (1 + c)^(n(n+1)/2)
        c = Fr(7, 4)
        sf = 1
        for k in range(n):
            sf *= factorial(k)
        a_val = sum(cf * (2 - 2 * c) ** k for k, cf in enumerate(a_poly(tab)))
        ok(det(m_matrix(c, n)) == Fr(sf * sf, 2 ** (n * (n - 1) // 2)) * a_val / (1 + c) ** (n * (n + 1) // 2), f"B: det M_{n}(t) against A_{n}(2 - t)")
        # c = 1: (4.1)
        w = w_dets(Fr(1), Fr(5, 3), n)[-1]
        ch = (Fr(5, 3) + Fr(3, 5)) / 2
        ok(w == Fr(sf * sf * factorial(n), 2 ** (n * (n - 1) // 2)) / (1 + ch) ** (n * (n + 1) // 2), f"B: (4.1) for n = {n}")
    # the derivatives themselves against a second method: Taylor coefficients of 1/(cosh(x0 + h) + c) by power series division
    c, ex = Fr(9, 4), Fr(3)
    ch, sh = (ex + 1 / ex) / 2, (ex - 1 / ex) / 2
    m = 10
    den = [ch + c] + [(ch if k % 2 == 0 else sh) / factorial(k) for k in range(1, m + 1)]  # cosh(x0 + h) + c in powers of h
    quo = [1 / den[0]]
    for k in range(1, m + 1):
        quo.append(-sum(den[j] * quo[k - j] for j in range(1, k + 1)) / den[0])
    ok([q * factorial(k) for k, q in enumerate(quo)] == derivs(c, ex, m), "B: derivatives of f by series division")
    must_fail(w_dets(Fr(3, 2), Fr(2), 4)[-1] == rhs_2(tables[4], 4, Fr(3, 2), Fr(2), power_shift=1), "(2) with the power n(n+1)/2 - 1")
    must_fail(w_dets(Fr(3, 2), Fr(2), 4)[-1] == -rhs_2(tables[4], 4, Fr(3, 2), Fr(2)), "(2) with the other sign")
    stamp("B (formula (2))")


# ----------------------------------------------------------------------------- part C: the matrix equation itself
def part_c() -> None:
    rng = random.Random(7)
    n = 3
    ident = [[Fr(int(i == j)) for j in range(n)] for i in range(n)]
    skew = [[Fr(0), Fr(1, 2), Fr(-1, 3)], [Fr(-1, 2), Fr(0), Fr(2, 5)], [Fr(1, 3), Fr(-2, 5), Fr(0)]]
    # Cayley transform: q = (I - S)(I + S)^(-1) is orthogonal with rational entries
    plus = [[ident[i][j] + skew[i][j] for j in range(n)] for i in range(n)]
    minus = [[ident[i][j] - skew[i][j] for j in range(n)] for i in range(n)]
    inv_plus = transpose([solve(plus, [ident[i][j] for i in range(n)]) for j in range(n)])
    q = matmul(minus, inv_plus)
    ok(matmul(q, transpose(q)) == ident, "C: the matrix Q is orthogonal")

    def solution(eig: list[Fr], b: list[list[Fr]], t: Fr) -> tuple[list[list[Fr]], list[list[Fr]]]:
        a = matmul(matmul(q, [[eig[i] if i == j else Fr(0) for j in range(n)] for i in range(n)]), transpose(q))
        a2 = matmul(a, a)
        system, rhs = [], []
        for i in range(n):
            for j in range(n):
                row = []
                for k in range(n):
                    for l in range(n):
                        # coefficient of X_kl in (A^2 X + X A^2 + t A X A)_ij
                        row.append((a2[i][k] if l == j else 0) + (a2[l][j] if k == i else 0) + t * a[i][k] * a[l][j])
                system.append(row)
                rhs.append(b[i][j])
        x = solve(system, rhs)
        return a, [[x[i * n + j] for j in range(n)] for i in range(n)]

    def psd(m: list[list[Fr]]) -> bool:
        idx = range(len(m))
        return all(det([[m[i][j] for j in s] for i in s]) >= 0 for r in range(1, len(m) + 1) for s in itertools.combinations(idx, r))

    for trial in range(6):
        eig = [Fr(rng.randint(1, 40), rng.randint(1, 9)) for _ in range(n)]
        g = [[Fr(rng.randint(-5, 5)) for _ in range(rng.choice((1, 2, 3)))] for _ in range(n)]
        b = matmul(g, transpose(g))
        t = [Fr(8), Fr(-3, 2), Fr(2), Fr(8), Fr(5), Fr(8)][trial]
        a, x = solution(eig, b, t)
        a2 = matmul(a, a)
        lhs = [[sum(a2[i][k] * x[k][j] + x[i][k] * a2[k][j] for k in range(n)) + t * sum(a[i][k] * x[k][l] * a[l][j] for k in range(n) for l in range(n)) for j in range(n)] for i in range(n)]
        ok(lhs == b, f"C: X solves the equation, trial {trial}")
        xe, be = matmul(matmul(transpose(q), x), q), matmul(matmul(transpose(q), b), q)
        ok(all(xe[i][j] == be[i][j] / (eig[i] ** 2 + eig[j] ** 2 + t * eig[i] * eig[j]) for i in range(n) for j in range(n)), f"C: entrywise formula, trial {trial}")
        ok(psd(x), f"C: X is positive semidefinite for t = {t} <= 8, trial {trial}")
    # above t_3 = 8: nearly equal eigenvalues and B = Q (ones) Q^T
    eig = [Fr(100), Fr(101), Fr(102)]
    b = matmul(matmul(q, [[Fr(1)] * n for _ in range(n)]), transpose(q))
    for t, expect in ((Fr(8), True), (Fr(801, 100), False), (Fr(9), False)):
        _, x = solution(eig, b, t)
        ok(psd(x) == expect, f"C: nearly equal eigenvalues, t = {t}: X positive semidefinite is {expect}")
    stamp("C (matrix equation)")


# ----------------------------------------------------------------------------- part D: t_3 = 8 and t_4 = 4 as certificates
def part_d() -> None:
    import sympy as sp
    from sympy.combinatorics.permutations import Permutation

    def quotient(n: int, t):
        """det[1/d_ij] * (product of all d_ij) / (product of (a_i - a_j)^2, i < j), d_ij = a_i^2 + a_j^2 + t a_i a_j."""
        xs = sp.symbols(f"a0:{n}")
        d = [[sp.Poly(xs[i] ** 2 + xs[j] ** 2 + t * xs[i] * xs[j], *xs) for j in range(n)] for i in range(n)]
        num = sp.Poly(0, *xs)
        for perm in itertools.permutations(range(n)):
            term = sp.Poly(Permutation(list(perm)).signature(), *xs)
            for i in range(n):
                for j in range(n):
                    if perm[i] != j:
                        term = term * d[i][j]
            num = num + term
        van = sp.Poly(1, *xs)
        for i in range(n):
            for j in range(i + 1, n):
                van = van * sp.Poly(xs[j] - xs[i], *xs) ** 2
        quo, rem = sp.div(num, van)
        assert rem.is_zero
        return quo, xs

    def shifted(quo, xs):
        """The polynomial in u, v_1, ..., v_(n-1) after a_i = u + v_1 + ... + v_i: ordered distinct nodes are u > 0, all v_i > 0."""
        n = len(xs)
        u = sp.Symbol("u")
        vs = sp.symbols(f"v1:{n}")
        sub, acc = {xs[0]: u}, u
        for i in range(1, n):
            acc = acc + vs[i - 1]
            sub[xs[i]] = acc
        return sp.Poly(sp.expand(quo.as_expr().subs(sub)), u, *vs)

    def certificate(n: int, t) -> tuple[bool, bool]:
        """(all coefficients >= 0 and some monomial has every v_i: so the determinant is > 0 for distinct nodes; a monomial without any v)."""
        p = shifted(*quotient(n, t))
        terms = p.terms()
        nonneg = all(cf >= 0 for _, cf in terms)
        return nonneg and len(terms) > 0, any(sum(mono[1:]) == 0 for mono, _ in terms)

    # n = 3 at t = 8: also the proof by the inequality of the means
    quo, xs = quotient(3, 8)
    terms = quo.terms()
    neg = [(m, cf) for m, cf in terms if cf < 0]
    pos = [(m, cf) for m, cf in terms if cf > 0]
    ok(neg == [((2, 2, 2), -2166)], "D: n = 3, t = 8: the only negative term is -2166 (abc)^2")
    ok(sum(cf for _, cf in pos) == 2166 and all(sum(cf * m[i] for m, cf in pos) == 2 * 2166 for i in range(3)), "D: n = 3, t = 8: weighted mean of the positive monomials is (abc)^2")
    for n, t, order in ((3, 8, 3), (4, 4, 4), (3, 4, 3), (3, 2, 3), (4, 2, 4)):
        good, merged = certificate(order, t)
        ok(good, f"D: order {order}, t = {t}: all coefficients >= 0 after the shift, so the determinant is positive for distinct nodes")
        if (order, t) in ((3, 8), (4, 4)):
            ok(not merged, f"D: order {order}, t = {t}: no monomial without v, the determinant quotient is 0 when all nodes are equal")
        else:
            ok(merged, f"D: order {order}, t = {t}: positive also in the limit of equal nodes")
    for order, t in ((3, sp.Rational(801, 100)), (4, sp.Rational(401, 100))):
        p = shifted(*quotient(order, t))
        pure = [cf for mono, cf in p.terms() if sum(mono[1:]) == 0]
        ok(len(pure) == 1 and pure[0] < 0, f"D: order {order}, t = {t}: the value at equal nodes is negative, so t_{order} < {t}")
        must_fail(certificate(order, t)[0], f"certificate for order {order} at t = {t}")
    # explicit nodes
    ok(is_pd(kernel([Fr(1), Fr(1001, 1000), Fr(1002, 1000)], Fr(8))), "D: three nodes 1, 1.001, 1.002 at t = 8")
    ok(not is_pd(kernel([Fr(1), Fr(1001, 1000), Fr(1002, 1000)], Fr(8001, 1000))), "D: the same nodes at t = 8.001")
    ok(is_pd(kernel([Fr(1), Fr(1001, 1000), Fr(1002, 1000), Fr(1003, 1000)], Fr(4))), "D: four nodes at t = 4")
    ok(not is_pd(kernel([Fr(1), Fr(1001, 1000), Fr(1002, 1000), Fr(1003, 1000)], Fr(4001, 1000))), "D: four nodes at t = 4.001")
    stamp("D (t_3 = 8, t_4 = 4 from the definition)")


# ----------------------------------------------------------------------------- part E: the zeros s_n, n <= 14
# the numbers of RESULT.md / result.json: s_n lies in (z - 1, z] * 10^-8
CLAIMED = {3: 600000000, 4: 200000000, 5: 102048507, 6: 62120330, 7: 41771665, 8: 29972483, 9: 22520693, 10: 17517233,
           11: 13998365, 12: 11431832, 13: 9503985, 14: 8020233}
UNIT = Fr(1, 10**8)


def part_e(tables) -> None:
    for n, z in CLAIMED.items():
        up, lo = z * UNIT, (z - 1) * UNIT
        # By (1) of section 3, M_n(t) positive definite at one t gives it for all smaller t; M_n(2) is positive definite.
        ok(is_pd(m_matrix(1 + lo / 2, n)), f"E: M_{n}(2 + lo) is positive definite, so no zero of det M_n up to lo")
        ok(det(m_matrix(1 + up / 2, n)) <= 0, f"E: det M_{n}(2 + up) <= 0")
        if n > 3:
            ok(up < (CLAIMED[n - 1] - 1) * UNIT, f"E: up_{n} < lo_{n - 1}")
        if n in tables:
            a = a_poly(tables[n])
            val = lambda s: sum(cf * (-s) ** k for k, cf in enumerate(a))
            ok(val(lo) > 0 and val(up) <= 0, f"E: A_{n}(-s) changes sign in (lo, up]")
    ok(is_pd(m_matrix(Fr(1), 14)), "E: M_14(2) is positive definite")
    # t_3 and t_4 exactly: M_n(t) is singular and positive semidefinite at t_n
    ok(det(m_matrix(Fr(4), 3)) == 0 and is_pd(m_matrix(Fr(4), 2)), "E: M_3(8) is singular")
    ok(det(m_matrix(Fr(2), 4)) == 0 and is_pd(m_matrix(Fr(2), 3)), "E: M_4(4) is singular, M_3(4) positive definite")
    # (4.1) beyond the orders with ASMs: for t = 2, W_k(x) = (0! ... (k-1)!)^2 k! 2^(-k(k-1)/2) (1 + cosh x)^(-k(k+1)/2), k <= 20.
    # (Section 7 uses this as (7.4) for every k; it is also the recursion of the Meixner-Pollaczek polynomials.)
    ex = Fr(7, 4)
    ch = (ex + 1 / ex) / 2
    ws = w_dets(Fr(1), ex, 20)
    sf, good = 1, True
    for k in range(1, 21):
        sf *= factorial(k - 1)
        good &= ws[k - 1] == Fr(sf * sf * factorial(k), 2 ** (k * (k - 1) // 2)) / (1 + ch) ** (k * (k + 1) // 2)
    ok(good, "E: (4.1) for k <= 20 at e^x = 7/4")
    # the remark of section 4: M_n splits into the parts with even and with odd indices, and (2.16) of Kwong and Dever
    def parts(c: Fr, n: int) -> tuple[Fr, Fr]:
        m = m_matrix(c, n)
        ev, od = list(range(0, n, 2)), list(range(1, n, 2))
        return det([[m[i][j] for j in ev] for i in ev]), det([[m[i][j] for j in od] for i in od])
    kd = lambda t: t**6 - 24 * t**5 + 243 * t**4 - 1320 * t**3 + 4002 * t**2 - 6352 * t + 4096
    cs = [Fr(3, 2), Fr(5, 3), Fr(7, 2), Fr(1, 4), Fr(9)]
    for n in (8, 9):
        ok(all(det(m_matrix(c, n)) == parts(c, n)[0] * parts(c, n)[1] for c in cs[:2]), f"E: det M_{n} is the product of its even and odd parts")
    found = [p for p in range(0, 30) if len({parts(c, 8)[1] * (1 + c) ** p / kd(2 * c) for c in cs}) == 1]
    ok(len(found) == 1, f"E: the odd part of order 4 (shared by n = 8 and 9) is a constant times (2.16) / (1 + c)^p, p = {found}")
    ok(parts(Fr(3, 2), 8)[1] == parts(Fr(3, 2), 9)[1] and parts(Fr(3, 2), 8)[0] != parts(Fr(3, 2), 9)[0], "E: from n = 8 to 9 only the even part changes")
    must_fail(is_pd(m_matrix(1 + (CLAIMED[9] + 2) * UNIT / 2, 9)), "M_9 positive definite a little above the zero")
    must_fail(det(m_matrix(1 + (CLAIMED[9] - 3) * UNIT / 2, 9)) <= 0, "zero of order 9 smaller by 3 units")
    stamp("E (zeros for n <= 14)")


# ----------------------------------------------------------------------------- part F: t_n from the kernel matrices, n = 5..8
def threshold(nodes: list[Fr], lo: Fr, hi: Fr, steps: int = 34) -> tuple[Fr, Fr]:
    """The largest t for which the kernel matrix of these nodes is positive definite lies in the interval returned (bisection; the
    set of such t is an interval by section 2)."""
    assert is_pd(kernel(nodes, lo)) and not is_pd(kernel(nodes, hi))
    for _ in range(steps):
        mid = (lo + hi) / 2
        if is_pd(kernel(nodes, mid)):
            lo = mid
        else:
            hi = mid
    return lo, hi


def part_f() -> None:
    rng = random.Random(11)
    print("  n   claimed t_n      threshold for nodes 1 + i/40   1 + i/400    1 + i/4000   (all must be above t_n and decrease to it)")
    for n in range(3, 9):
        lo_t, up_t = 2 + (CLAIMED[n] - 1) * UNIT, 2 + CLAIMED[n] * UNIT
        ths = []
        for spacing in (40, 400, 4000):
            nodes = [1 + Fr(i, spacing) for i in range(n)]
            ths.append(threshold(nodes, Fr(2), Fr(20)))
        print(f"  {n}   {float(up_t):.8f}   " + "   ".join(f"{float(a):.8f}" for a, _ in ths))
        ok(all(a >= lo_t for a, _ in ths), f"F: n = {n}: every threshold is >= the claimed t_n")
        ok(ths[0][0] > ths[1][1] and ths[1][0] > ths[2][1], f"F: n = {n}: the thresholds decrease as the nodes merge")
        ok(ths[2][1] - up_t < Fr(1, 10**5), f"F: n = {n}: the threshold for spacing 1/4000 is within 10^-5 of the claimed t_n")
        # random nodes at t just below the claimed t_n (for n = 3, 4 at t_n itself)
        t = Fr(8) if n == 3 else Fr(4) if n == 4 else lo_t
        bad = 0
        for trial in range(120):
            kind = trial % 4
            if kind == 0:
                nodes = sorted({Fr(rng.randint(1, 10**6), 10**3) for _ in range(n)})
            elif kind == 1:
                base = Fr(rng.randint(1, 1000))
                nodes = sorted({base + Fr(rng.randint(1, 10**4), 10**6) for _ in range(n)})
            elif kind == 2:
                nodes = sorted({Fr(2) ** rng.randint(-20, 20) * Fr(rng.randint(90, 110), 100) for _ in range(n)})
            else:
                half = [Fr(1) + Fr(rng.randint(1, 100), 10**5) for _ in range(n // 2)]
                nodes = sorted(set(half + [Fr(3) + Fr(rng.randint(1, 100), 10**5) for _ in range(n - n // 2)]))
            if len(nodes) < n:
                continue
            if not is_pd(kernel(nodes, t)):
                bad += 1
        ok(bad == 0, f"F: n = {n}: the kernel matrix is positive definite at t = {float(t):.8f} for all random node sets tried")
        ok(not is_pd(kernel([1 + Fr(i, 4000) for i in range(n)], up_t + Fr(1, 10**4))), f"F: n = {n}: not positive definite at t_n + 10^-4 for merged nodes")
    must_fail(is_pd(kernel([1 + Fr(i, 4000) for i in range(5)], Fr(30205, 10000))), "n = 5 with t = 3.0205 + called good")
    stamp("F (t_n from the kernel)")


# ----------------------------------------------------------------------------- part G: (P_n) on a grid
def first_zero(n: int, digits: int = 10) -> tuple[Fr, Fr]:
    """s_n in (lo, hi], from the matrices M_n alone, by bisection to 10^-digits."""
    lo, hi = Fr(0), Fr(6)
    assert is_pd(m_matrix(1 + lo / 2, n)) and not is_pd(m_matrix(1 + hi / 2 + Fr(1, 100), n))
    hi = hi + Fr(1, 50)
    while hi - lo > Fr(1, 10**digits):
        mid = (lo + hi) / 2
        # keep the fractions short
        mid = Fr(round(mid * 10 ** (digits + 2)), 10 ** (digits + 2))
        if is_pd(m_matrix(1 + mid / 2, n)):
            lo = mid
        else:
            hi = mid
    return lo, hi


def part_g() -> None:
    grid = [Fr(1), Fr(1001, 1000), Fr(11, 10), Fr(3, 2), Fr(2), Fr(3), Fr(5), Fr(12), Fr(40), Fr(1000)]
    orders = list(range(3, 11)) + [15, 16, 20] + ([12, 14, 25, 30] if MORE else [])
    print("  n    s_n (from M_n)     r_n = pi / arccosh(1 + s_n / 2)    (floats, for the eye only)")
    import math

    for n in orders:
        if n in CLAIMED:
            lo = (CLAIMED[n] - 1) * UNIT
            hi = CLAIMED[n] * UNIT
        else:
            lo, hi = first_zero(n)
        print(f"  {n:2d}   {float(hi):.10f}       {math.pi / math.acosh(1 + float(hi) / 2):.4f}")
        c = 1 + lo / 2
        worst = min(min(w_dets(c, ex, n)) for ex in grid)
        ok(worst > 0, f"G: n = {n}: W_k(x) > 0 for k <= n on the grid at t = 2 + lo")
        c = 1 + hi / 2 + Fr(1, 10**6)
        at_zero = w_dets(c, Fr(1), n)
        far = w_dets(c, Fr(3), n)
        ok(at_zero[-1] < 0 and min(at_zero[:-1]) > 0 and min(far) > 0, f"G: n = {n}: just above 2 + s_n only W_n fails, at x = 0 and not at e^x = 3")
        if n >= 15:
            # the kernel matrix itself at these orders (the definition, with A = diag and B = ones)
            rng = random.Random(n)
            t_lo, t_hi = 2 + lo, 2 + hi
            th = threshold([1 + Fr(i, 20000) for i in range(n)], Fr(2), Fr(3), steps=30)
            print(f"       threshold of the kernel matrix for the nodes 1 + i/20000: {float(th[0]):.9f}   (2 + s_n = {float(t_hi):.9f})")
            ok(th[0] >= t_lo and th[1] - t_hi < Fr(1, 10**5), f"G: n = {n}: the threshold for merged nodes is above 2 + s_n and within 10^-5 of it")
            bad = 0
            for trial in range(12):
                if trial % 3 == 0:
                    nodes = sorted({Fr(rng.randint(1, 10**6), 10**3) for _ in range(n)})
                elif trial % 3 == 1:
                    nodes = sorted({7 + Fr(rng.randint(1, 10**5), 10**7) for _ in range(n)})
                else:
                    nodes = sorted({Fr(2) ** rng.randint(-8, 8) * Fr(rng.randint(900, 1100), 1000) for _ in range(n)})
                if len(nodes) == n and not is_pd(kernel(nodes, t_lo)):
                    bad += 1
            ok(bad == 0, f"G: n = {n}: the kernel matrix is positive definite at t = 2 + lo for the random node sets tried")
    must_fail(min(w_dets(1 + Fr(CLAIMED[6] + 1000, 10**8) / 2, Fr(1), 6)) > 0, "W_6(0) > 0 at t = 2 + s_6 + 10^-5")
    stamp("G ((P_n) on a grid)")


def main() -> int:
    tables = part_a()
    part_b(tables)
    part_c()
    part_d()
    part_e(tables)
    part_f()
    part_g()
    print(f"{CHECKS} checks, {len(FAILED)} failed")
    for label in FAILED:
        print("FAILED:", label)
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main())
