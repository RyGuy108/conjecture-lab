#!/usr/bin/env python3
"""Separate check of problems/sibuya_stirling_second_kind (Sibuya's (3.5) for Stirling numbers of the second kind).

Written by the reviewer, account D (model claude-fable-5-2), from STATEMENT.md and PROOF.md. It loads nothing from
problems/ and reads no record. Exact arithmetic only: integers, fractions, and sympy polynomials with rational
coefficients.

    uv run python docs/review-d/sibuya_stirling_second_kind_fable_check.py [N]     N = 400 by default
    uv run python docs/review-d/sibuya_stirling_second_kind_fable_check.py --self-test

Parts (each prints one line; exit 0 only if all hold):

 A  The numbers. S(n, m) three ways: by listing set partitions as restricted growth strings (n <= 10, the definition),
    as the complete homogeneous symmetric polynomial h_(n-m)(1, ..., m) (the method used for the range), and by
    inclusion and exclusion (n <= 60). The three agree. The facts PROOF.md uses: (0), S(n, n) = 1,
    S(n, n-1) = n(n-1)/2, S(n, n-2) = n(n-1)(n-2)(3n-5)/24.
 B  The statement. (1) for all 2 <= m <= n-1, n <= N, and that it is the same as "a_m is strictly decreasing" with
    a_m as a fraction; the least quotient of the two sides. The square in (3.5) is damaged in the extracted text of
    the source; of the readings (m-1)^2, m^2 and (m+1)^2 only the first is not implied by Sibuya's (3.2), which he
    proves: (1) is (3.2) with the constant times m^2/(m^2-1), the other two have a smaller constant than (3.2).
 C  Lemma 1. (3), the difference formula for F_d, (4), that Q_d is weakly decreasing in k, that Q_d(k) is the stated
    weighted mean, and (2), for d <= 40, k <= 40. Lemma 2: (5), and that (5) is (2) rewritten, as a polynomial
    identity in five symbols.
 D  Lemma 3 as an identity of rational functions: (m-1)^2 (m+1)^2 d - m^2 (d+1)(m(m-1) - 2R)
    = 2 m^2 (d+1) (R - f(m, d)).
 E  Lemma 4. (6) on numbers; (7) as an identity of rational functions in m and d; that the two brackets of (7) are
    positive for all real m >= 4 (every coefficient in t = m - 4 is positive); that f(m, d) > f(m, d+1) whenever
    f(m, d+1) > 0 (as an identity for the difference); the table of the row m = 4; and R >= f on numbers for
    4 <= m, m + d <= N, with equality only at d = 0.
 F  The end. f(2, d) and f(3, d) as printed, their signs; the twelve finite cases with both sides of (1); and for
    d >= 1 and n <= N the pairs where R > f fails are exactly (m, d) = (2, 1), ..., (2, 7), (3, 1), (3, 2).
 G  The induction of Lemma 4, run as a program: starting from R(m, 0) = f(m, 0) and the row m = 4, the lower bound
    r (m - 1 + r') / (m + r) that the proof derives is compared with f(m, d+1) on numbers, whenever f(m, d+1) > 0.
"""

import sys
from fractions import Fraction as Fr
from itertools import product
from math import comb, factorial

import sympy as sp


class Bad(Exception):
    pass


def need(cond, text):
    if not cond:
        raise Bad(text)


# ---------------------------------------------------------------- A: the numbers
def by_listing(n):
    """row n of S from the definition: restricted growth strings a_1 = 0, a_(i+1) <= 1 + max(a_1..a_i)"""
    row = [0] * (n + 2)

    def go(i, top):
        if i == n:
            row[top + 1] += 1
            return
        for a in range(top + 2):
            go(i + 1, max(top, a))

    go(1, 0)
    return row


def table(N):
    """S[n][m] = h_(n-m)(1..m): column m from column m-1 by h_k(1..m) = h_k(1..m-1) + m h_(k-1)(1..m)"""
    h = [[0] * (N + 1) for _ in range(N + 1)]  # h[m][k]
    for k in range(N + 1):
        h[1][k] = 1
    for m in range(2, N + 1):
        h[m][0] = 1
        for k in range(1, N + 1 - m):
            h[m][k] = h[m - 1][k] + m * h[m][k - 1]
    S = [[0] * (N + 3) for _ in range(N + 2)]
    for n in range(1, N + 1):
        for m in range(1, n + 1):
            S[n][m] = h[m][n - m]
    return S


def by_sieve(n, m):
    t = sum((-1) ** (m - j) * comb(m, j) * j**n for j in range(m + 1))
    need(t % factorial(m) == 0, "inclusion and exclusion: not divisible")
    return t // factorial(m)


def part_a(S, N):
    for n in range(1, 11):
        row = by_listing(n)
        need(all(row[m] == S[n][m] for m in range(0, n + 2)), f"A: listing differs from h at n = {n}")
    for n in range(1, min(N, 60) + 1):
        need(all(by_sieve(n, m) == S[n][m] for m in range(1, n + 1)), f"A: sieve differs from h at n = {n}")
    for n in range(1, N):
        for m in range(1, n + 2):
            need(S[n + 1][m] == m * S[n][m] + S[n][m - 1], f"A: (0) fails at {n}, {m}")
    for n in range(1, N + 1):
        need(S[n][n] == 1 and S[n][0] == 0 and S[n][n + 1] == 0, "A: ends")
        need(all(S[n][m] > 0 for m in range(1, n + 1)), "A: positive")
        if n >= 2:
            need(S[n][n - 1] == n * (n - 1) // 2, "A: S(n, n-1)")
        if n >= 3:
            need(24 * S[n][n - 2] == n * (n - 1) * (n - 2) * (3 * n - 5), "A: S(n, n-2)")
    return f"A  numbers: listing (n <= 10), h (n <= {N}), sieve (n <= {min(N, 60)}) agree; (0) and the closed forms hold"


# ---------------------------------------------------------------- B: the statement
def part_b(S, N, shift=0):
    """shift != 0 alters the constant (m-1)^2 to (m-1)^2 - shift, for the self-test"""
    count = 0
    least = None
    for n in range(3, N + 1):
        a = [None, None] + [Fr((m - 1) ** 2 * S[n][m], (n - m + 1) * S[n][m - 1]) for m in range(2, n + 1)]
        for m in range(2, n):
            lhs = ((m - 1) ** 2 - shift) * (n - m) * S[n][m] ** 2
            rhs = m * m * (n - m + 1) * S[n][m - 1] * S[n][m + 1]
            need(lhs > rhs, f"B: (1) fails at n = {n}, m = {m}")
            if not shift:
                need(a[m] > a[m + 1], f"B: a_m is not decreasing at n = {n}, m = {m}")
                # the two forms are the same statement: a_m - a_(m+1) = (lhs - rhs) / positive
                need(a[m] - a[m + 1] == Fr(lhs - rhs, (n - m + 1) * (n - m) * S[n][m - 1] * S[n][m]), "B: the two forms")
            q = Fr(lhs, rhs)
            if least is None or q < least[0]:
                least = (q, n, m)
            count += 1
    m, d = sp.symbols("m d", positive=True)
    # (3.2): (m-1) d S^2 > (m+1)(d+1) S- S+ ; (1): (m-1)^2 d S^2 > m^2 (d+1) S- S+ ; other reading: m^2 d S^2 > (m+1)^2 (d+1) S- S+
    # constants c with S^2 > c S- S+ : c32 = (m+1)(d+1)/((m-1) d), c1 = m^2 (d+1)/((m-1)^2 d), c' = (m+1)^2 (d+1)/(m^2 d)
    c32 = (m + 1) * (d + 1) / ((m - 1) * d)
    c1 = m**2 * (d + 1) / ((m - 1) ** 2 * d)
    cp = (m + 1) ** 2 * (d + 1) / (m**2 * d)
    need(sp.simplify(c1 / c32 - m**2 / (m**2 - 1)) == 0, "B: (1) against (3.2)")
    need(sp.simplify(c32 / cp - m**2 / (m**2 - 1)) == 0, "B: (3.2) against the reading m^2")
    cq = (m + 2) ** 2 * (d + 1) / ((m + 1) ** 2 * d)  # the reading (m+1)^2
    need(sp.simplify((c32 - cq) * (m - 1) * (m + 1) ** 2 * d - (3 * m + 5) * (d + 1)) == 0, "B: (3.2) against the reading (m+1)^2")
    # Lieb's sequence, with m in place of (m-1)^2: constant (m+1)(d+1)/(m d), below c32
    need(sp.simplify(c32 / ((m + 1) * (d + 1) / (m * d)) - m / (m - 1)) == 0, "B: (3.2) against Lieb's sequence")
    return (
        f"B  (1) holds for all {count} pairs 2 <= m < n <= {N}; least quotient of the sides {float(least[0]):.6f} at (n, m) = {least[1:]};"
        " constants: (1) = (3.2) times m^2/(m^2-1); the readings m^2 and (m+1)^2 of the damaged square are weaker than (3.2)"
    )


# ---------------------------------------------------------------- C: Lemmas 1 and 2
def part_c(S, N):
    D = K = min(40, (N - 2) // 2)

    def H(d, k):
        return S[k + d][k] if k >= 1 else (1 if d == 0 else 0)

    def F(d, k):
        return H(d, k + 1) * H(1, k) if k >= 1 else 0

    def Q(d, k):
        return Fr(F(d, k), H(d + 1, k))

    for d in range(0, D + 1):
        for k in range(1, K + 1):
            if d >= 1:
                need(H(d, k) - H(d, k - 1) == k * H(d - 1, k), "C: (3)")
                need(F(d, k) - F(d, k - 1) == (k + 1) * H(d - 1, k + 1) * H(1, k) + k * H(d, k), "C: difference of F")
                need(H(d + 1, k) - H(d + 1, k - 1) == k * H(d, k), "C: difference of H")
                quo = Fr(F(d, k) - F(d, k - 1), H(d + 1, k) - H(d + 1, k - 1))
                need(quo == (1 + Fr(1, k)) * Q(d - 1, k) + 1, "C: (4)")
                w = [j * H(d, j) for j in range(1, k + 1)]
                q = [Fr(F(d, j) - F(d, j - 1), H(d + 1, j) - H(d + 1, j - 1)) for j in range(1, k + 1)]
                need(Q(d, k) == sum(a * b for a, b in zip(w, q)) / sum(w), "C: Q as a weighted mean")
            else:
                need(Q(0, k) == 1, "C: Q_0")
            if k >= 2:
                need(Q(d, k - 1) >= Q(d, k), f"C: Q_{d} is not weakly decreasing at k = {k}")
    count = 0
    for n in range(2, N):
        for m in range(2, n + 1):
            need((m - 1) * S[n][m] * S[n + 1][m] >= (m + 1) * S[n + 1][m + 1] * S[n][m - 1], f"C: (2) at {n}, {m}")
            need(m * (m - 1) * S[n][m] ** 2 >= (m + 1) ** 2 * S[n][m + 1] * S[n][m - 1] + 2 * S[n][m] * S[n][m - 1], f"C: (5) at {n}, {m}")
            d = n - m
            need(Q(d, m - 1) == Fr(S[n][m] * (m - 1) * m, 2 * S[n][m - 1]) if d <= D and m <= K else True, "C: Q_d(m-1)")
            need(Q(d, m) == Fr(S[n + 1][m + 1] * m * (m + 1), 2 * S[n + 1][m]) if d <= D and m <= K else True, "C: Q_d(m)")
            count += 1
    m, a, b, c = sp.symbols("m a b c")  # a = S(n,m-1), b = S(n,m), c = S(n,m+1)
    two = (m - 1) * b * (m * b + a) - (m + 1) * ((m + 1) * c + b) * a
    five = m * (m - 1) * b**2 - (m + 1) ** 2 * c * a - 2 * b * a
    need(sp.expand(two - five) == 0, "C: (5) is (2) with (0) put in")
    return f"C  Lemma 1: (3), (4), the mean and the monotony of Q_d for d, k <= {D}; (2) and (5) for all {count} pairs 2 <= m <= n < {N}; (5) = (2) as polynomials"


# ---------------------------------------------------------------- f and R
def f_num(m, d, scale=Fr(1)):
    return scale * Fr((m - 1) * (m**3 - d * (m * m - m - 1)), 2 * m * m * (d + 1))


def f_sym(m, d):
    return (m - 1) * (m**3 - d * (m**2 - m - 1)) / (2 * m**2 * (d + 1))


def part_d():
    m, d, R = sp.symbols("m d R")
    lhs = (m - 1) ** 2 * (m + 1) ** 2 * d - m**2 * (d + 1) * (m * (m - 1) - 2 * R)
    need(sp.simplify(lhs - 2 * m**2 * (d + 1) * (R - f_sym(m, d))) == 0, "D: Lemma 3")
    need(sp.expand((m - 1) * (m + 1) ** 2 - (m**3 + m**2 - m - 1)) == 0, "D: (m-1)(m+1)^2")
    return "D  Lemma 3: the condition is 2 m^2 (d+1) (R - f) > 0, as an identity"


def part_e(S, N, scale=Fr(1)):
    def R(m, d):
        return Fr(S[m + d][m - 1], S[m + d][m])

    m, d = sp.symbols("m d")
    r, rp, f1 = f_sym(m, d), f_sym(m - 1, d + 1), f_sym(m, d + 1)
    b1 = m**5 * (m - 3) + 2 * m**4 + 3 * m**3 - 4 * m**2 - m + 1
    b2 = m**2 * (m - 1) * (m - 3) - 1
    seven = (d * b1 + m**3 * b2) / (4 * m**4 * (m - 1) * (d + 2))
    need(sp.simplify(r * (m - 1 + rp) - f1 * (m + r) - seven) == 0, "E: (7)")
    t = sp.symbols("t")
    for name, b in (("first", b1), ("second", b2)):
        co = sp.Poly(sp.expand(b.subs(m, t + 4)), t).all_coeffs()
        need(all(c > 0 for c in co), f"E: the {name} bracket of (7) has a coefficient <= 0 in t = m - 4")
    # f(m, d) - f(m, d+1) = (m-1) m (m^2 - 1) ... : as an identity, the difference is (m-1)(m^3 + m^2 - m - 1)/(2 m^2 (d+1)(d+2))
    need(sp.simplify(r - f1 - (m - 1) * (m**3 + m**2 - m - 1) / (2 * m**2 * (d + 1) * (d + 2))) == 0, "E: f decreases in d")
    need(sp.simplify(f_sym(m, 0) - m * (m - 1) / 2) == 0, "E: f(m, 0)")
    # RESULT.md, dead ends: Gy's bound S(n,m) > S(n,m+1)(2m-n)(m+1)/(2(n-m)), for R(m, d), is below f by (m + 2d - d/m^2)/(2(d+1))
    need(sp.simplify(f_sym(m, d) - (m - 2 - d) * m / (2 * (d + 1)) - (m + 2 * d - d / m**2) / (2 * (d + 1))) == 0, "E: Gy's bound against f")
    rows = {1: (Fr(25, 10), Fr(159, 64)), 2: (Fr(90, 65), Fr(21, 16)), 3: (Fr(301, 350), Fr(93, 128)), 4: (Fr(966, 1701), Fr(3, 8)), 5: (Fr(3025, 7770), Fr(9, 64))}
    for dd, (x, y) in rows.items():
        need(R(4, dd) == x and f_num(4, dd) == y and x > y, f"E: the row m = 4 at d = {dd}")
    need(f_num(4, 5) > 0 > f_num(4, 6) and all(f_num(4, dd) < 0 for dd in range(6, N)), "E: sign of f(4, d)")
    count = 0
    for mm in range(3, N):
        for dd in range(0, N - mm):
            if mm + dd + 1 <= N:
                x, y = R(mm, dd), R(mm - 1, dd + 1)
                need(R(mm, dd + 1) == x * (mm - 1 + y) / (mm + x), "E: (6)")
            if mm >= 4:
                fv = f_num(mm, dd, scale)
                if dd == 0:
                    need(R(mm, 0) == f_num(mm, 0) == Fr(mm * (mm - 1), 2), "E: d = 0")
                else:
                    need(R(mm, dd) > fv, f"E: Lemma 4 fails at m = {mm}, d = {dd}")
                count += 1
    return f"E  Lemma 4: (6); (7) as an identity; both brackets positive for m >= 4; the row m = 4; R >= f at all {count} pairs m >= 4, m + d <= {N}"


def part_f(S, N):
    def R(m, d):
        return Fr(S[m + d][m - 1], S[m + d][m])

    d = sp.symbols("d")
    need(sp.simplify(f_sym(sp.Integer(2), d) - (8 - d) / (8 * (d + 1))) == 0, "F: f(2, d)")
    need(sp.simplify(f_sym(sp.Integer(3), d) - (27 - 5 * d) / (9 * (d + 1))) == 0, "F: f(3, d)")
    need(all(f_num(2, x) <= 0 for x in range(8, N)) and f_num(2, 7) > 0, "F: sign of f(2, d)")
    need(all(f_num(3, x) < 0 for x in range(6, N)) and f_num(3, 5) > 0, "F: sign of f(3, d)")
    left2, right2 = [9, 98, 675, 3844, 19845, 96774, 455175], [8, 72, 400, 1800, 7224, 27048, 96800]
    left3, right3 = [144, 5000, 97200, 1449616, 18663120], [126, 4050, 72540, 992250, 11665458]
    cases = []
    for m, ds in ((2, range(1, 8)), (3, range(1, 6))):
        for x in ds:
            n = m + x
            lhs = (m - 1) ** 2 * x * S[n][m] ** 2
            rhs = m * m * (x + 1) * S[n][m - 1] * S[n][m + 1]
            need(lhs > rhs, f"F: finite case m = {m}, d = {x}")
            want = (left2[x - 1], right2[x - 1]) if m == 2 else (left3[x - 1], right3[x - 1])
            need((lhs, rhs) == want, f"F: the printed table at m = {m}, d = {x}")
            cases.append((n, m, lhs, rhs))
    fails = [(m, x) for m in range(2, N) for x in range(1, N - m + 1) if not R(m, x) > f_num(m, x)]
    need(fails == [(2, x) for x in range(1, 8)] + [(3, 1), (3, 2)], f"F: R > f fails at {fails}")
    for n in range(3, N + 1):
        need(Fr((n - 2) ** 2 * S[n][n - 1] ** 2, (n - 1) ** 2 * 2 * S[n][n - 2] * S[n][n]) == Fr(3 * n * (n - 2), (n - 1) * (3 * n - 5)), "F: the quotient at m = n-1")
    return f"F  the end: f(2, d), f(3, d); the 12 finite cases, least margin {min(a - b for _, _, a, b in cases)}; R > f fails for d >= 1 exactly at (2,1..7), (3,1), (3,2); quotient at m = n-1", cases


def part_g(S, N, scale=Fr(1)):
    """the induction step of Lemma 4 on numbers: from R(m, d) >= r and R(m-1, d+1) >= r' to R(m, d+1) > f(m, d+1)"""

    def R(m, d):
        return Fr(S[m + d][m - 1], S[m + d][m])

    count = 0
    for m in range(5, N):
        for d in range(0, N - m):
            f1 = f_num(m, d + 1, scale)
            if f1 <= 0:
                continue
            r, rp = f_num(m, d, scale), f_num(m - 1, d + 1, scale)
            need(r > f1 > 0, "G: r > f(m, d+1) > 0")
            x, y = R(m, d), R(m - 1, d + 1)
            need(x >= r and y >= rp and m - 1 + y > 0, "G: the hypotheses")
            mid = r * (m - 1 + y) / (m + r)
            low = r * (m - 1 + rp) / (m + r)
            need(R(m, d + 1) >= mid >= low > f1, f"G: the chain fails at m = {m}, d = {d}")
            count += 1
    return f"G  the induction step of Lemma 4 on numbers: the chain R(m, d+1) >= r(m-1+R')/(m+r) >= r(m-1+r')/(m+r) > f(m, d+1) at all {count} pairs with f(m, d+1) > 0, m + d < {N}"


def check(N, log=print):
    S = table(N + 1)
    log(part_a(S, N + 1))
    log(part_b(S, N))
    log(part_c(S, N))
    log(part_d())
    log(part_e(S, N))
    text, _ = part_f(S, N)
    log(text)
    log(part_g(S, N))


def self_test():
    """each wrong input must be refused"""
    N = 60
    S = table(N + 1)
    tests = []

    def refused(name, fn):
        try:
            fn()
        except Bad as e:
            tests.append((name, True, str(e)))
        else:
            tests.append((name, False, "accepted"))

    def changed(n, m, by):
        T = [row[:] for row in S]
        T[n][m] += by
        return T

    refused("S(30, 12) raised by 1: the sieve or (0) notices", lambda: part_a(changed(30, 12, 1), N + 1))
    refused("S(9, 4) raised by 1: the listing differs", lambda: part_a(changed(9, 4, 1), N + 1))
    refused("constant (m-1)^2 lowered by 1 in (1)", lambda: part_b(S, N, shift=1))
    refused("S(50, 49) lowered by 3 percent: (1) fails near m = n-1", lambda: part_b(changed(50, 49, -37), N))
    refused("S(20, 10) raised by one part in 1000: Q_d is no longer monotone or (4) fails", lambda: part_c(changed(20, 10, S[20][10] // 1000), N))
    refused("f one percent too large in Lemma 4", lambda: part_e(S, N, scale=Fr(101, 100)))
    refused("f one percent too large in the induction step", lambda: part_g(S, N, scale=Fr(101, 100)))
    refused("S(5, 2) raised by 1: a finite case or the table changes", lambda: part_f(changed(5, 2, 1), N))
    # controls: the unchanged input passes each part
    for name, fn in (("a", lambda: part_a(S, N + 1)), ("b", lambda: part_b(S, N)), ("c", lambda: part_c(S, N)), ("e", lambda: part_e(S, N)), ("f", lambda: part_f(S, N)), ("g", lambda: part_g(S, N))):
        try:
            fn()
            tests.append((f"control: part {name} unchanged", True, "passes"))
        except Bad as e:
            tests.append((f"control: part {name} unchanged", False, str(e)))
    for name, ok, why in tests:
        print(("  as expected: " if ok else "  WRONG: ") + name + " -> " + why)
    good = sum(ok for _, ok, _ in tests)
    print(f"SELF-TEST: {good} of {len(tests)} as expected")
    return good == len(tests)


def main():
    if "--self-test" in sys.argv:
        return 0 if self_test() else 1
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    N = int(args[0]) if args else 400
    try:
        check(N)
    except Bad as e:
        print("FAILED:", e)
        return 1
    print(f"OK: every part holds for n <= {N}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
