"""Independent check of PROOF.md of problems/totally_positive_sign_factors: every real square matrix is a product of
three totally positive sign equivalent matrices, and the direct sum of [[0, 1], [1, 0]] and an identity matrix is not a product of two.

Run from the repo root:
    uv run python docs/review-d/totally_positive_sign_factors_fable_check.py

Everything is computed from the definitions with fractions: a minor is a determinant (expansion along the first row,
cross-checked against elimination), "totally positive" (TP) means that all minors are >= 0, "strictly" that all are > 0.
The program

  * tests the facts (i) to (v) of section 1 on small cases;
  * builds the factorisation of section 2 step by step (Lemma 2: the columns J_k, their index sums, X, E, Y, the formula
    for Z[K|K]; elimination; Lemma 1 twice) for structured and random rational matrices of the orders 1 to 5 and of every
    rank, and multiplies the three factors back exactly;
  * tests section 3 for the orders 2, 3, 4: the reduction to signs of columns, the four equations, the facts used; a
    search through all pairs B, C of TP matrices with small whole entries, straight from the definition; for every TP
    matrix B with small whole entries the test whether the one matrix C that A = D1 B D2 C D3 allows is TP (so for
    these B no C at all exists); for order 2 also a second argument that does not use an inverse;
  * re-checks the recorded products of problems/totally_positive_sign_factors/result.json with its own code;
  * runs wrong variants, each of which must be noticed.

It imports nothing from the repository. One line is printed per check; a wrong variant that is not noticed counts as a
failure. The last line is "checks: N, failures: F" and the exit code is 1 if F > 0.
"""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction as Fr
from itertools import combinations, product

RECORD = "problems/totally_positive_sign_factors/result.json"

CHECKS = 0
FAILURES = 0
NOTICED = 0
VARIANTS = 0
TALLY: dict[str, list] = {}


def line(ok: bool, text: str) -> None:
    global CHECKS, FAILURES
    CHECKS += 1
    if not ok:
        FAILURES += 1
    print(("ok   " if ok else "FAIL ") + text)


def noticed(text: str, detected: bool) -> None:
    global NOTICED, VARIANTS
    VARIANTS += 1
    if detected:
        NOTICED += 1
    line(detected, "wrong variant " + ("noticed: " if detected else "NOT noticed: ") + text)


def tally(name: str, ok: bool, info: object = "") -> bool:
    entry = TALLY.setdefault(name, [0, 0, ""])
    entry[0] += 1
    if not ok:
        entry[1] += 1
        if not entry[2]:
            entry[2] = str(info)[:300]
    return ok


def flush(prefix: str = "") -> None:
    for name, (count, fails, info) in TALLY.items():
        line(fails == 0, f"{prefix}{name} [{count} cases" + (f", {fails} failed, first: {info}" if fails else "") + "]")
    TALLY.clear()


# ---------------------------------------------------------------- matrices with fractions


def mat(rows):
    return [[Fr(x) for x in row] for row in rows]


def ident(n):
    return [[Fr(int(i == j)) for j in range(n)] for i in range(n)]


def diag(values):
    n = len(values)
    return [[Fr(values[i]) if i == j else Fr(0) for j in range(n)] for i in range(n)]


def mul(x, y):
    return [[sum(x[i][h] * y[h][j] for h in range(len(y))) for j in range(len(y[0]))] for i in range(len(x))]


def mul_all(*ms):
    out = ms[0]
    for m in ms[1:]:
        out = mul(out, m)
    return out


def transpose(m):
    return [list(col) for col in zip(*m)]


def sign_matrix(n):
    """S = diag(1, -1, 1, ...)."""
    return diag([(-1) ** i for i in range(n)])


def det(m):
    """Determinant by expansion along the first row."""
    n = len(m)
    if n == 0:
        return 1
    if n == 1:
        return m[0][0]
    if n == 2:
        return m[0][0] * m[1][1] - m[0][1] * m[1][0]
    total = 0
    for j in range(n):
        if m[0][j] != 0:
            total += (-1) ** j * m[0][j] * det([row[:j] + row[j + 1 :] for row in m[1:]])
    return total


def eliminate(m):
    """Row echelon form with fractions: (rank, determinant if square else None)."""
    a = [[Fr(x) for x in row] for row in m]
    rows, cols = len(a), len(a[0]) if a else 0
    rank, sign, pivots = 0, 1, Fr(1)
    for c in range(cols):
        p = next((i for i in range(rank, rows) if a[i][c] != 0), None)
        if p is None:
            continue
        if p != rank:
            a[p], a[rank] = a[rank], a[p]
            sign = -sign
        pivots *= a[rank][c]
        for i in range(rank + 1, rows):
            f = a[i][c] / a[rank][c]
            if f != 0:
                a[i] = [x - f * y for x, y in zip(a[i], a[rank])]
        rank += 1
    return rank, (sign * pivots if rank == rows == cols else (Fr(0) if rows == cols else None))


def rank(m):
    return eliminate(m)[0]


def inverse(m):
    """Inverse by Gauss and Jordan; None if singular."""
    n = len(m)
    a = [[Fr(x) for x in row] + [Fr(int(i == j)) for j in range(n)] for i, row in enumerate(m)]
    for c in range(n):
        p = next((i for i in range(c, n) if a[i][c] != 0), None)
        if p is None:
            return None
        a[p], a[c] = a[c], a[p]
        a[c] = [x / a[c][c] for x in a[c]]
        for i in range(n):
            if i != c and a[i][c] != 0:
                f = a[i][c]
                a[i] = [x - f * y for x, y in zip(a[i], a[c])]
    return [row[n:] for row in a]


def sets(n, k):
    """All k-subsets of {1, ..., n} as increasing tuples (indices from 1, as in the proof)."""
    return list(combinations(range(1, n + 1), k))


def minor(m, a, b):
    """M[a|b] with index sets counted from 1."""
    return det([[m[i - 1][j - 1] for j in b] for i in a])


def all_minors(m):
    n = len(m)
    return {(a, b): minor(m, a, b) for k in range(1, n + 1) for a in sets(n, k) for b in sets(n, k)}


def whole(m):
    """The matrix times a positive whole number that clears all denominators (signs of minors do not change)."""
    common = 1
    for row in m:
        for x in row:
            d = Fr(x).denominator
            g, h = common, d
            while h:
                g, h = h, g % h
            common = common * d // g
    return [[int(Fr(x) * common) for x in row] for row in m]


def minor_signs_ok(m, strict=False):
    w = whole(m)
    n = len(w)
    for k in range(1, n + 1):
        for a in combinations(range(n), k):
            for b in combinations(range(n), k):
                d = det([[w[i][j] for j in b] for i in a])
                if d < 0 or (strict and d == 0):
                    return False
    return True


def is_tp(m):
    return minor_signs_ok(m)


def is_stp(m):
    return minor_signs_ok(m, strict=True)


def s(a):
    return sum(a)


def leq(b, a):
    return all(x <= y for x, y in zip(b, a))


def complement(n, a):
    return tuple(i for i in range(1, n + 1) if i not in a)


def vandermonde(nodes):
    return [[Fr(x) ** j for j in range(len(nodes))] for x in nodes]


def hilbert(n):
    return [[Fr(1, i + j + 1) for j in range(n)] for i in range(n)]


def pascal(n):
    """Lower triangular matrix of the binomial coefficients, from the recurrence."""
    b = [[Fr(0)] * n for _ in range(n)]
    for i in range(n):
        b[i][0] = Fr(1)
        for j in range(1, i + 1):
            b[i][j] = b[i - 1][j - 1] + (b[i - 1][j] if j <= i - 1 else 0)
    return b


def swap_sum(n):
    """The direct sum of [[0, 1], [1, 0]] and the identity matrix of order n - 2."""
    a = ident(n)
    a[0][0] = a[1][1] = Fr(0)
    a[0][1] = a[1][0] = Fr(1)
    return a


# ---------------------------------------------------------------- the construction of the proof


def first_columns(a):
    """J_r: indices (from 1) of the columns that are not combinations of earlier columns."""
    out: list[int] = []
    cols = transpose(a)
    for j in range(1, len(cols) + 1):
        if rank([cols[i - 1] for i in out] + [cols[j - 1]]) > len(out):
            out.append(j)
    return out


def choose_x(a, js, family):
    for x in family:
        xa = mul(x, a)
        if all(minor(xa, tuple(range(1, k + 1)), tuple(js[:k])) != 0 for k in range(1, len(js) + 1)):
            return x
    return None


def choose_e(xa, js, n):
    e = [1] * n
    for k in range(1, len(js) + 1):
        value = minor(xa, tuple(range(1, k + 1)), tuple(js[:k]))
        for j in js[: k - 1]:
            value *= e[j - 1] * (-1) ** (j + 1)
        j = js[k - 1]
        e[j - 1] = 1 if value * (-1) ** (j + 1) > 0 else -1
    return e


def z_matrix(a, x, e, y0, t):
    """Y = S Y0^(-1) S diag(t, ..., t^n) and Z = S X A E Y^(-1), with Y^(-1) from elimination, not from the formula."""
    n = len(a)
    sg = sign_matrix(n)
    y = mul_all(sg, inverse(y0), sg, diag([Fr(t) ** i for i in range(1, n + 1)]))
    return y, mul_all(sg, x, a, diag(e), inverse(y))


def leading_positive(z, r):
    return all(minor(z, tuple(range(1, k + 1)), tuple(range(1, k + 1))) > 0 for k in range(1, r + 1))


def ldu(z, r):
    """r steps of elimination without exchanges. Returns L, D, U and the block that remains."""
    n = len(z)
    w = [row[:] for row in z]
    lower, upper, d = ident(n), ident(n), [Fr(0)] * n
    for k in range(r):
        d[k] = w[k][k]
        if d[k] == 0:
            return None
        for i in range(k + 1, n):
            lower[i][k] = w[i][k] / d[k]
            upper[k][i] = w[k][i] / d[k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                w[i][j] -= lower[i][k] * d[k] * upper[k][j]
    rest = [row[r:] for row in w[r:]]
    return lower, d, upper, rest


def lemma1(low, name, deep=True):
    """L = L1 L2^(-1) as in Lemma 1; returns (L1, L2). Checks are tallied under the given name."""
    n = len(low)
    b = pascal(n)
    for exponent in range(0, 80):
        t = Fr(2) ** exponent
        l2 = [[t ** (i - j) * b[i][j] for j in range(n)] for i in range(n)]
        l1 = mul(low, l2)
        w = whole(l1)
        good = True
        for k in range(1, n + 1):
            for a in combinations(range(n), k):
                for c in combinations(range(n), k):
                    d = det([[w[i][j] for j in c] for i in a])
                    if (d <= 0) if leq(c, a) else (d != 0):
                        good = False
                        break
                if not good:
                    break
            if not good:
                break
        if good:
            break
    else:
        tally(f"{name}: a power of 2 up to 2^79 serves as t", False, low)
        return None
    tally(f"{name}: a power of 2 up to 2^79 serves as t", True)
    g = diag([t**i for i in range(1, n + 1)])
    tally(f"{name}: L2 = G B G^(-1), diagonal 1, lower triangular", l2 == mul_all(g, b, inverse(g)) and all(l2[i][i] == 1 and all(l2[i][j] == 0 for j in range(i + 1, n)) for i in range(n)))
    tally(f"{name}: L1 is lower triangular with diagonal 1, L2 and L1 are TP", all(l1[i][i] == 1 and all(l1[i][j] == 0 for j in range(i + 1, n)) for i in range(n)) and is_tp(l2) and is_tp(l1))
    tally(f"{name}: L1 L2^(-1) = L", mul(l1, inverse(l2)) == low)
    if deep:
        mb, ml, m2, m1 = all_minors(b), all_minors(low), all_minors(l2), all_minors(l1)
        tally(f"{name}: L2[c|b] = t^(s(c)-s(b)) B[c|b]", all(m2[c, bb] == t ** (s(c) - s(bb)) * mb[c, bb] for (c, bb) in m2))
        tally(f"{name}: L[a|c] = 0 unless c <= a, L[a|a] = 1, s(c) < s(a) for c <= a, c != a", all((leq(c, a) or v == 0) and (a != c or v == 1) and (not leq(c, a) or a == c or s(c) < s(a)) for (a, c), v in ml.items()))
        tally(f"{name}: L1[a|b] = sum of L[a|c] t^(s(c)-s(b)) B[c|b]", all(m1[a, bb] == sum(ml[a, c] * t ** (s(c) - s(bb)) * mb[c, bb] for c in sets(n, len(a))) for (a, bb) in m1))
    return l1, l2


def construct(a, x_family, y0, label, deep=True):
    """The whole of sections 1 and 2 for one matrix of rank >= 1. Returns the three TP matrices and E, or None."""
    n = len(a)
    r = rank(a)
    sg = sign_matrix(n)
    js = first_columns(a)
    ok = tally("Lemma 2: r columns are not combinations of earlier ones and J_k has rank k", len(js) == r and all(rank(transpose([transpose(a)[j - 1] for j in js[:k]])) == k for k in range(1, r + 1)), a)
    cols = transpose(a)
    independent = {k: [jj for jj in sets(n, k) if rank([cols[j - 1] for j in jj]) == k] for k in range(1, r + 1)}
    tally("Lemma 2: j_m <= i_m for independent columns i_1 < ... < i_k", all(leq(tuple(js[:k]), jj) for k in independent for jj in independent[k]), a)
    tally("Lemma 2 (1): s(J) > s(J_k) unless J = J_k", all(s(jj) > s(js[:k]) or jj == tuple(js[:k]) for k in independent for jj in independent[k]), a)
    x = choose_x(a, js, x_family)
    if not tally("Lemma 2, X: a strictly TP matrix of the family has (XA)[K|J_k] != 0 for all k", x is not None, a):
        return None
    xa = mul(x, a)
    mx, ma = all_minors(x), all_minors(a)
    tally("Lemma 2, X: (XA)[K|J_k] = sum of X[K|I] A[I|J_k]", all(minor(xa, tuple(range(1, k + 1)), tuple(js[:k])) == sum(mx[tuple(range(1, k + 1)), i] * ma[i, tuple(js[:k])] for i in sets(n, k)) for k in range(1, r + 1)), a)
    tally("Lemma 2, X: some A[I|J_k] is not 0", all(any(ma[i, tuple(js[:k])] != 0 for i in sets(n, k)) for k in range(1, r + 1)), a)
    e = choose_e(xa, js, n)

    def lead(k):
        value = minor(xa, tuple(range(1, k + 1)), tuple(js[:k]))
        for j in js[:k]:
            value *= e[j - 1] * (-1) ** (j + 1)
        return value

    tally("Lemma 2, E: (XA)[K|J_k] times the product of e_j (-1)^(j+1) is positive for all k", all(lead(k) > 0 for k in range(1, r + 1)) and all(abs(v) == 1 for v in e), a)
    for exponent in range(0, 80):
        t = Fr(2) ** exponent
        y, z = z_matrix(a, x, e, y0, t)
        if leading_positive(z, r):
            break
    else:
        tally("Lemma 2, Y: a power of 2 up to 2^79 serves as t", False, a)
        return None
    tally("Lemma 2, Y: a power of 2 up to 2^79 serves as t", True)
    tally("Lemma 2, Y: Y is TP and invertible", is_tp(y) and inverse(y) is not None, a)
    tally("Lemma 2, Y: Y^(-1) = S diag(t^(-1), ..., t^(-n)) Y0 S", inverse(y) == mul_all(sg, diag([t ** (-i) for i in range(1, n + 1)]), y0, sg), a)
    my0 = all_minors(y0)
    mxa = all_minors(xa)
    formula_ok = dependent_ok = dominant_ok = True
    for k in range(1, r + 1):
        kk = tuple(range(1, k + 1))
        terms = {}
        for jj in sets(n, k):
            term = mxa[kk, jj] * t ** (-s(jj)) * my0[jj, kk]
            for j in jj:
                term *= e[j - 1] * (-1) ** (j + 1)
            terms[jj] = term
        formula_ok &= minor(z, kk, kk) == sum(terms.values())
        dependent_ok &= all(terms[jj] == 0 for jj in terms if jj not in independent[k])
        jk = tuple(js[:k])
        dominant_ok &= terms[jk] > 0 and all(s(jj) > s(jk) for jj in terms if terms[jj] != 0 and jj != jk)
    tally("Lemma 2, Y: Z[K|K] = sum of (XA)[K|J] prod(e_j (-1)^(j+1)) t^(-s(J)) Y0[J|K]", formula_ok, a)
    tally("Lemma 2, Y: the terms of dependent columns are 0", dependent_ok, a)
    tally("Lemma 2, Y: the term of J_k is positive and has the least s(J) among the terms that are not 0", dominant_ok, a)
    tally("Lemma 2: Z[K|K] > 0 for k = 1, ..., r", leading_positive(z, r), a)
    tally("section 2: Z has rank r", rank(z) == r, a)
    step = ldu(z, r)
    if not tally("section 2: r steps of elimination are possible", step is not None, a):
        return None
    low, d, up, rest = step
    tally("section 2: after r steps the remaining block is 0", all(v == 0 for row in rest for v in row), a)
    tally("section 2: Z = L D U, d_1, ..., d_r > 0, the other d_i are 0", mul_all(low, diag(d), up) == z and all(v > 0 for v in d[:r]) and all(v == 0 for v in d[r:]), a)
    one = lemma1(low, "Lemma 1", deep)
    two = lemma1(transpose(up), "Lemma 1", deep)
    if one is None or two is None:
        return None
    l1, l2 = one
    u4, u3 = transpose(two[0]), transpose(two[1])
    tally("section 2: U = U3^(-1) U4 with TP upper triangular U3, U4", mul(inverse(u3), u4) == up and is_tp(u3) and is_tp(u4), a)
    x_inv, l2_inv, u3_inv = inverse(x), inverse(l2), inverse(u3)
    tally("(ii) S M^(-1) S is TP for M = X, L2, U3", is_tp(mul_all(sg, x_inv, sg)) and is_tp(mul_all(sg, l2_inv, sg)) and is_tp(mul_all(sg, u3_inv, sg)), a)
    tally("section 2: A = X^(-1) S Z Y E and S D S = D", mul_all(x_inv, sg, z, y, diag(e)) == a and mul_all(sg, diag(d), sg) == diag(d), a)
    p1 = mul_all(sg, x_inv, sg, l1)
    p2 = mul_all(sg, l2_inv, sg, diag(d), sg, u3_inv, sg)
    p3 = mul(u4, y)
    tally("section 2: P1, P2, P3 are TP (all minors >= 0)", is_tp(p1) and is_tp(p2) and is_tp(p3), a)
    tally("section 2: (S P1)(S P2)(S P3 E) = A exactly", mul_all(sg, p1, sg, p2, sg, p3, diag(e)) == a, a)
    tally("section 2: P1 and P3 are invertible and P2 has the rank of A", rank(p1) == n and rank(p3) == n and rank(p2) == r, a)
    tally("(v) the principal minors of the invertible TP matrices P1, P3, Y, X are positive", all(minor(m, c, c) > 0 for m in (p1, p3, y, x) for k in range(1, n + 1) for c in sets(n, k)), a)
    return p1, p2, p3, e, x, y, z, t, js


def test_matrices(n, rng):
    """Structured and random rational matrices of order n and of every rank from 1 to n."""
    out = []
    eye = ident(n)
    out.append(eye)
    out.append([[-v for v in row] for row in eye])
    out.append([row[::-1] for row in eye])
    out.append([[Fr(1)] * n for _ in range(n)])
    out.append([[Fr((-1) ** (i + j) * (i * n + j + 1)) for j in range(n)] for i in range(n)])
    out.append([[Fr(int(i == 0 and j == n - 1)) for j in range(n)] for i in range(n)])
    out.append([[Fr(int(i == n - 1 and j == 0)) for j in range(n)] for i in range(n)])
    out.append([[Fr(-int(i == n - 1 and j == n - 1)) for j in range(n)] for i in range(n)])
    if n >= 2:
        out.append(swap_sum(n))
        out.append([[-v for v in row] for row in swap_sum(n)])
        out.append([[Fr(int(j == (i + 1) % n)) for j in range(n)] for i in range(n)])
        out.append([[Fr(int(j == i + 1)) for j in range(n)] for i in range(n)])
        out.append([[Fr(int(j == i - 1)) for j in range(n)] for i in range(n)])
        out.append(diag([(-1) ** (i + 1) for i in range(n)]))
        out.append([[Fr(0)] + [Fr(i + j) for j in range(1, n)] for i in range(n)])
    if n == 2:
        out.append(mat([[1, 1], [1, -1]]))
        out.append(mat([[0, 0], [-1, 1]]))
    if n == 3:
        out.append(mat([[0, 1, 0], [0, 0, 1], [1, 0, 0]]))
        out.append(mat([[1, -2, 3], [-4, 5, -6], [7, -8, 9]]))
    if n == 4:
        out.append(mat([[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]]))
        out.append(mat([[0, 0, 0, -1], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0]]))
    for r in range(1, n + 1):
        made = 0
        while made < 3:
            left = [[Fr(rng.randint(-6, 6), rng.randint(1, 3)) for _ in range(r)] for _ in range(n)]
            right = [[Fr(rng.randint(-6, 6), rng.randint(1, 3)) for _ in range(n)] for _ in range(r)]
            if made == 2:
                for row in right:
                    for j in range(rng.randint(0, n - r)):
                        row[j] = Fr(0)
            m = mul(left, right)
            if rank(m) == r:
                out.append(m)
                made += 1
    for _ in range(4):
        m = [[Fr(rng.choice([0, 0, 0, 1, -1, 2, -3])) for _ in range(n)] for _ in range(n)]
        if rank(m) >= 1:
            out.append(m)
    return out


# ---------------------------------------------------------------- whole TP matrices in a box


def box(n, top, entrywise_only=False):
    """All invertible n x n matrices with entries in 0..top that are TP (or only entrywise >= 0), as lists of whole numbers.

    The matrices are built row by row; a row is kept only if no minor that contains it is negative."""
    rows = [list(v) for v in product(range(top + 1), repeat=n)]
    column_sets = {k: list(combinations(range(n), k)) for k in range(2, n + 1)}
    out = []

    def fits(current):
        if entrywise_only:
            return True
        last = current[-1]
        for size in range(2, len(current) + 1):
            for earlier in combinations(range(len(current) - 1), size - 1):
                for cols in column_sets[size]:
                    if det([[current[i][j] for j in cols] for i in earlier] + [[last[j] for j in cols]]) < 0:
                        return False
        return True

    def grow(current):
        if len(current) == n:
            if det(current) != 0:
                out.append([row[:] for row in current])
            return
        for row in rows:
            current.append(row)
            if fits(current):
                grow(current)
            current.pop()

    grow([])
    return out


def slow_tp(m):
    """All minors >= 0, each one computed on its own (a second route, to test the enumeration)."""
    n = len(m)
    return all(det([[m[i][j] for j in b] for i in a]) >= 0 for k in range(1, n + 1) for a in combinations(range(n), k) for b in combinations(range(n), k))


def one_factor_hits(n, left, a, every_sign):
    """Number of B in left for which C = D2 B^(-1) D1 A D3 is TP for some sign matrices, i.e. A = D1 B D2 C D3.

    every_sign: all D1, D2, D3 are tried. Otherwise D1 A D3 is replaced by A H with one sign matrix H (the step of
    section 3 that is checked for all D1, D3 elsewhere in this program), and D2 is tried only when no row of
    B^(-1) A H has entries of both signs, because such a row excludes every D2."""
    hits = 0
    signs = [list(v) for v in product((1, -1), repeat=n)]
    aw = whole(a)
    for b in left:
        inv = whole(inverse(b))
        hit = False
        if every_sign:
            for d1 in signs:
                for d3 in signs:
                    m = [[sum(inv[i][h] * d1[h] * aw[h][j] for h in range(n)) * d3[j] for j in range(n)] for i in range(n)]
                    for d2 in signs:
                        if all(d2[i] * m[i][j] >= 0 for i in range(n) for j in range(n)) and slow_tp([[d2[i] * v for v in m[i]] for i in range(n)]):
                            hit = True
        else:
            base = [[sum(inv[i][h] * aw[h][j] for h in range(n)) for j in range(n)] for i in range(n)]
            for hs in signs:
                d2 = []
                for row in base:
                    plus = any(v * e > 0 for v, e in zip(row, hs))
                    minus = any(v * e < 0 for v, e in zip(row, hs))
                    if plus and minus:
                        break
                    d2.append(-1 if minus else 1)
                else:
                    if slow_tp([[d2[i] * base[i][j] * hs[j] for j in range(n)] for i in range(n)]):
                        hit = True
        hits += hit
    return hits


def two_factor_hits(n, left, right, support):
    """Number of (B, D2, C) with B in left, C in right, D2 a sign matrix with first entry 1, and B D2 C zero exactly outside the support."""
    hits = 0
    signs = [(1,) + rest for rest in product((1, -1), repeat=n - 1)]
    cells = [(i, j) for i in range(n) for j in range(n) if (i, j) not in support] + sorted(support)
    for d in signs:
        scaled = [[[d[h] * c[h][j] for h in range(n)] for j in range(n)] for c in right]
        for b in left:
            for cols in scaled:
                for i, j in cells:
                    value = sum(x * y for x, y in zip(b[i], cols[j]))
                    if (value != 0) != ((i, j) in support):
                        break
                else:
                    hits += 1
    return hits


# ---------------------------------------------------------------- the parts of the program


def facts(rng):
    for n in range(1, 5):
        sg = sign_matrix(n)
        for _ in range(6):
            m = [[Fr(rng.randint(-5, 5), rng.randint(1, 3)) for _ in range(n)] for _ in range(n)]
            k = [[Fr(rng.randint(-5, 5), rng.randint(1, 3)) for _ in range(n)] for _ in range(n)]
            mm, mk = all_minors(m), all_minors(k)
            tally("section 1: the two determinants agree (expansion and elimination)", det(m) == eliminate(m)[1], m)
            tally("section 1: the minors of S M S are (-1)^(s(a)+s(b)) M[a|b]", all(v == (-1) ** (s(a) + s(b)) * mm[a, b] for (a, b), v in all_minors(mul_all(sg, m, sg)).items()), m)
            tally("(i) Cauchy and Binet: (MN)[a|b] = sum of M[a|c] N[c|b]", all(v == sum(mm[a, c] * mk[c, b] for c in sets(n, len(a))) for (a, b), v in all_minors(mul(m, k)).items()), m)
            inv = inverse(m)
            if inv is not None:
                dm = det(m)
                tally("(ii) Jacobi: M^(-1)[a|b] = (-1)^(s(a)+s(b)) M[b'|a'] / det M", all(v == (-1) ** (s(a) + s(b)) * (mm[complement(n, b), complement(n, a)] if len(a) < n else 1) / dm for (a, b), v in all_minors(inv).items()), m)
    flush()
    for n in range(1, 7):
        b = pascal(n)
        mb = all_minors(b)
        line(all((v > 0) == leq(c, a) and v >= 0 for (a, c), v in mb.items()) and all(b[i][i] == 1 for i in range(n)), f"(iii) order {n}: the matrix B of the binomial coefficients has diagonal 1 and B[a|b] > 0 exactly for b <= a, else 0")
    for n in range(2, 7):
        smaller = [[Fr(1)] + [Fr(0)] * (n - 1)] + [[Fr(0)] + row for row in pascal(n - 1)]
        step = [[Fr(int(i == j or i == j + 1)) for j in range(n)] for i in range(n)]
        line(mul(smaller, step) == pascal(n), f"(iii) order {n}: B_n = (1 + B_(n-1)) (I + N) with N the matrix of ones below the diagonal (the step of the reviewer's proof of (iii) by induction)")
    for n in range(1, 6):
        line(is_stp(vandermonde(range(1, n + 1))) and is_stp(hilbert(n)) and inverse(hilbert(n)) is not None, f"(iv) order {n}: the matrices (i^(j-1)) and (1/(i+j-1)) are strictly TP and invertible")


def boxes():
    found, large = {}, {}
    for n, top, big in ((2, 6, 12), (3, 2, 3), (4, 1, 2)):
        tp = box(n, top)
        found[n] = tp
        large[n] = box(n, big)
        sg = sign_matrix(n)
        every = [[list(v[i * n : (i + 1) * n]) for i in range(n)] for v in product(range(top + 1), repeat=n * n)]
        line(sorted(tp) == sorted(m for m in every if det(m) != 0 and slow_tp(m)), f"order {n}: the enumeration row by row gives the same {len(tp)} invertible TP matrices with entries in 0..{top} as the test of every matrix")
        ok_ii = ok_v = ok_prod = True
        for m in large[n]:
            ok_v &= all(det([[m[i][j] for j in c] for i in c]) > 0 for k in range(1, n + 1) for c in combinations(range(n), k))
        sample = tp if len(tp) <= 400 else tp[:: len(tp) // 400]
        for m in sample:
            ok_ii &= is_tp(mul_all(sg, inverse(m), sg))
        for m in sample[:60]:
            for k in sample[:60]:
                ok_prod &= is_tp(mul(mat(m), mat(k)))
        line(len(large[n]) > len(tp) > 0 and ok_v, f"(v) order {n}: all principal minors are positive for each of the {len(large[n])} invertible TP matrices with entries in 0..{big}")
        line(ok_ii, f"(ii) order {n}: S M^(-1) S is TP for {len(sample)} invertible TP matrices with entries in 0..{top}")
        line(ok_prod, f"(i) order {n}: products of pairs of these matrices are TP ({min(len(sample), 60) ** 2} pairs)")
    return found, large


def construction(rng):
    built = {}
    for n in range(1, 6):
        zero = [[Fr(0)] * n for _ in range(n)]
        sg = sign_matrix(n)
        line(is_tp(zero) and mul_all(sg, zero, sg, zero, sg, zero, ident(n)) == zero, f"order {n}: the zero matrix is TP and is (S 0)(S 0)(S 0 I)")
        family = [vandermonde(range(1, n + 1))] + [vandermonde(range(q + 1, q + n + 1)) for q in range(1, 6)] + [hilbert(n)]
        family += [vandermonde(sorted(rng.sample(range(1, 40), n))) for _ in range(20)]
        for at, a in enumerate(test_matrices(n, rng)):
            y0 = hilbert(n) if at % 2 else transpose(vandermonde(range(1, n + 1)))
            tally("(iv) the X family and Y0 are strictly TP", is_stp(y0) and (at > 0 or all(is_stp(x) for x in family)))
            out = construct(a, family if at % 3 else family[::-1], y0, f"order {n} matrix {at}", deep=(n <= 4 or at % 4 == 0))
            if at == (8 if n >= 2 else 0):
                built[n] = (a, out, y0)
        flush(f"order {n}: ")
    return built


def section3(found, large, rng):
    for n in (2, 3, 4):
        a = swap_sum(n)
        sg = sign_matrix(n)
        tp = found[n]
        signs = [diag(v) for v in product((1, -1), repeat=n)]
        ok = True
        for d1 in signs:
            for d3 in signs:
                f = mul_all(inverse(a), sg, d1, a, d3)
                ok &= all((abs(f[i][j]) == 1) if i == j else (f[i][j] == 0) for i in range(n) for j in range(n)) and mul(a, f) == mul_all(sg, d1, a, d3)
                h = mul_all(inverse(a), d1, a, d3)
                ok &= all((abs(h[i][j]) == 1) if i == j else (h[i][j] == 0) for i in range(n) for j in range(n)) and mul(a, h) == mul_all(d1, a, d3)
        line(ok and det(a) == -1, f"section 3, order {n}: det A = -1, and S D1 A D3 and D1 A D3 are A with its columns multiplied by signs, for all {len(signs) ** 2} pairs D1, D3")
        sample = tp if len(tp) <= 150 else tp[:: len(tp) // 150]
        primes = [mul_all(sg, inverse(m), sg) for m in sample]
        eq_ok = fact_ok = True
        for bp in primes:
            fact_ok &= is_tp(bp) and bp[0][0] > 0 and bp[1][1] > 0 and bp[0][0] * bp[1][1] - bp[0][1] * bp[1][0] > 0 and all(v >= 0 for row in bp for v in row)
        for c in sample:
            fact_ok &= c[0][0] > 0 and c[1][1] > 0 and c[0][0] * c[1][1] - c[0][1] * c[1][0] >= 0
        for _ in range(200):
            bp, c = rng.choice(primes), mat(rng.choice(sample))
            f, g = [rng.choice((1, -1)) for _ in range(n)], [rng.choice((1, -1)) for _ in range(n)]
            lhs, rhs = mul_all(bp, a, diag(f)), mul(diag(g), c)
            eq_ok &= all(lhs[i][0] == f[0] * bp[i][1] and lhs[i][1] == f[1] * bp[i][0] and rhs[i][0] == g[i] * c[i][0] and rhs[i][1] == g[i] * c[i][1] for i in (0, 1))
        line(eq_ok, f"section 3, order {n}: the rows 1, 2 and columns 1, 2 of B'(A F) = diag(g) C read g_i c_i1 = f_1 b'_i2, g_i c_i2 = f_2 b'_i1 (200 random cases)")
        line(fact_ok, f"section 3, order {n}: B' = S B^(-1) S is TP with b'_11, b'_22 > 0 and B'[12|12] > 0; c_11, c_22 > 0 and C[12|12] >= 0 ({len(sample)} matrices)")
        logic = True
        small_b, small_c = primes[:40], sample[:40]
        for bp in small_b:
            for c in small_c:
                for f1, f2, g1, g2 in product((1, -1), repeat=4):
                    e1 = g1 * c[0][0] == f1 * bp[0][1]
                    e2 = g2 * c[1][1] == f2 * bp[1][0]
                    e3 = g1 * c[0][1] == f2 * bp[0][0]
                    e4 = g2 * c[1][0] == f1 * bp[1][1]
                    if e1 and e2 and e3 and not (f1 == g1 == f2 == g2):
                        logic = False
                    if e1 and e2 and e3 and e4:
                        logic = False
        line(logic, f"section 3, order {n}: the first three equations force equal signs and the four never hold together ({len(small_b) * len(small_c) * 16} cases)")
        support = {(i, j) for i in range(n) for j in range(n) if a[i][j] != 0}
        top = {2: 6, 3: 2, 4: 1}[n]
        hits = two_factor_hits(n, tp, tp, support)
        line(hits == 0, f"section 3, order {n}: no B D2 C with B, C TP with entries in 0..{top} has the zero pattern of A ({len(tp)}^2 pairs, {2 ** (n - 1)} sign matrices D2): {hits} found")
        big = {2: 12, 3: 3, 4: 2}[n]
        hits = one_factor_hits(n, tp, a, True)
        line(hits == 0, f"section 3, order {n}: for none of the {len(tp)} invertible TP matrices B with entries in 0..{top} and no sign matrices D1, D2, D3 ({8 ** n} triples) is D2 B^(-1) D1 A D3 TP: {hits} found")
        hits = one_factor_hits(n, large[n], a, False)
        line(hits == 0, f"section 3, order {n}: for none of the {len(large[n])} invertible TP matrices B with entries in 0..{big} and no sign matrices D2, H is D2 B^(-1) A H TP: {hits} found")
        noticed(f"order {n}: the same test for the identity matrix instead of A must find a TP matrix D2 B^(-1) D1 D3", one_factor_hits(n, tp, ident(n), True) > 0 and one_factor_hits(n, large[n], ident(n), False) > 0)
        eye_support = {(i, i) for i in range(n)}
        noticed(f"order {n}: the same search for the identity matrix instead of A must find products of two", two_factor_hits(n, tp, tp, eye_support) > 0)
        loose = box(n, 1, entrywise_only=True)
        noticed(f"order {n}: with 'TP' weakened to 'entries >= 0' for B the search must find A = B D2 C", two_factor_hits(n, loose, tp, support) > 0 and one_factor_hits(n, loose, a, False) > 0)
    two = found[2]
    line(all(b[0][0] * b[1][1] > b[0][1] * b[1][0] >= 0 and b[0][0] > 0 for b in two) and all(b[0][0] * c[0][0] + b[0][1] * c[1][0] > 0 for b in two[::7] for c in two[::7]), f"section 3, order 2, second argument: for invertible TP B, C the entry (1,1) of B C is positive, and b11 b22 > b12 b21 >= 0, so (b11 c11)(b22 c22) = (b12 c21)(b21 c12) is impossible ({len(two)} matrices)")
    ok = True
    for b in two[::5]:
        for c in two[::5]:
            v = [[b[i][0] * c[0][j] - b[i][1] * c[1][j] for j in range(2)] for i in range(2)]
            ok &= not (v[0][0] == 0 and v[1][1] == 0)
    line(ok, "section 3, order 2, second argument: B diag(1, -1) C never has a zero diagonal")


def recorded():
    try:
        with open(RECORD, encoding="utf-8") as handle:
            data = json.load(handle)
    except OSError as error:
        line(False, f"recorded data: {RECORD} cannot be read from here ({error}); run from the repo root")
        return

    def good(entry):
        a, p, e, scale = mat(entry["a"]), [mat(m) for m in entry["p"]], entry["e"], entry["scale"]
        n = len(a)
        sg = sign_matrix(n)
        if not (len(p) == 3 and all(is_tp(m) for m in p) and all(abs(v) == 1 for v in e) and scale[0] > 0 and scale[1] > 0):
            return False
        return [[scale[1] * v for v in row] for row in mul_all(sg, p[0], sg, p[1], sg, p[2], diag(e))] == [[scale[0] * v for v in row] for row in a]

    for at, entry in enumerate(data):
        line(good(entry), f"recorded data, entry {at} (order {len(entry['a'])}): three TP matrices and v (S P1)(S P2)(S P3 E) = u A")
    line(any(entry["a"] == [[0, 1], [1, 0]] for entry in data) and len(data) == 8, "recorded data: 8 entries, among them [[0, 1], [1, 0]]")
    changed = json.loads(json.dumps(data[0]))
    changed["p"][1][0][1] += 1
    noticed("recorded entry 0 with one entry of P2 raised by 1", not good(changed))
    changed = json.loads(json.dumps(data[0]))
    changed["p"] = [[[0, 1], [1, 0]], [[1, 0], [0, 1]], [[1, 0], [0, 1]]]
    changed["e"], changed["scale"] = [-1, 1], [1, 1]
    sg = sign_matrix(2)
    right_product = mul_all(sg, mat(changed["p"][0]), sg, mat(changed["p"][1]), sg, mat(changed["p"][2]), diag(changed["e"])) == mat(changed["a"])
    noticed("a record whose product is right but whose first factor [[0, 1], [1, 0]] has the minor -1", right_product and not good(changed))


def wrong_variants(built, rng):
    # (ii) without the signs, (v) without invertibility, (iii) with a zero minor, (1) without independence.
    x = vandermonde(range(1, 4))
    noticed("(ii) without S: the inverse of a strictly TP matrix of order 3 is claimed TP", not is_tp(inverse(x)))
    singular = mat([[0, 1], [0, 0]])
    noticed("(v) without 'invertible': the TP matrix [[0, 1], [0, 0]] is claimed to have positive principal minors", is_tp(singular) and not all(minor(singular, c, c) > 0 for k in (1, 2) for c in sets(2, k)))
    ones = [[Fr(int(j <= i)) for j in range(3)] for i in range(3)]
    low = mat([[1, 0, 0], [0, 1, 0], [1, 0, 1]])
    fails_always = True
    for exponent in range(0, 40):
        t = Fr(2) ** exponent
        l1 = mul(low, [[t ** (i - j) * ones[i][j] for j in range(3)] for i in range(3)])
        fails_always &= not is_tp(l1)
    noticed("Lemma 1 with the triangular matrix of ones (TP, but B[23|12] = 0) in place of B: L1 is claimed TP for L = I + E_31 and some t = 2^0..2^39", is_tp(ones) and minor(ones, (2, 3), (1, 2)) == 0 and fails_always)
    low = mat([[1, 0], [-5, 1]])
    noticed("Lemma 1 with t = 1 instead of a large t, for L = [[1, 0], [-5, 1]]", not is_tp(mul(low, pascal(2))))
    a = mat([[0, 1], [0, 0]])
    noticed("(1) for dependent columns: J = {1} is claimed to have a larger index sum than J_1 = {2} for A = [[0, 1], [0, 0]]", first_columns(a) == [2] and not s((1,)) > s((2,)))

    # Lemma 2: a factor with zero minors in place of a strictly TP one.
    a = mat([[0, 0], [1, 0]])
    never = True
    for exponent in range(0, 30):
        _, z = z_matrix(a, ident(2), [1, 1], hilbert(2), Fr(2) ** exponent)
        _, z2 = z_matrix(a, ident(2), [-1, 1], hilbert(2), Fr(2) ** exponent)
        never &= z[0][0] <= 0 and z2[0][0] <= 0
    noticed("Lemma 2 with X = I (TP with zero minors) for A = [[0, 0], [1, 0]]: Z[1|1] > 0 is claimed for some E and t", never)
    a = mat([[0, 1], [0, 0]])
    x = vandermonde([1, 2])
    never = True
    for e in ([1, 1], [1, -1], [-1, 1], [-1, -1]):
        for exponent in range(0, 30):
            _, z = z_matrix(a, x, e, ident(2), Fr(2) ** exponent)
            never &= z[0][0] <= 0
    noticed("Lemma 2 with Y0 = I (TP with zero minors) for A = [[0, 1], [0, 0]]: Z[1|1] > 0 is claimed for some E and t", never)

    # Lemma 2: the choices in another order.
    for n in (2, 3):
        a = ident(n)
        x = vandermonde(range(1, n + 1))
        never = True
        for exponent in range(0, 40):
            _, z = z_matrix(a, x, [1] * n, hilbert(n), Fr(2) ** exponent)
            never &= not leading_positive(z, n)
        noticed(f"Lemma 2 with E = I fixed before X, for A = I of order {n}: positive leading minors of Z are claimed for some t", never)
    a = mat([[-1, 2], [3, 1]])
    x = vandermonde([1, 2])
    js = first_columns(a)
    e_from_a = choose_e(a, js, 2)
    e_from_xa = choose_e(mul(x, a), js, 2)
    never = True
    for exponent in range(4, 40):
        _, z = z_matrix(a, x, e_from_a, hilbert(2), Fr(2) ** exponent)
        never &= not leading_positive(z, 2)
    _, z = z_matrix(a, x, e_from_xa, hilbert(2), Fr(2) ** 10)
    noticed("Lemma 2 with E chosen from the minors of A before X, for A = [[-1, 2], [3, 1]]: positive leading minors of Z are claimed for large t", e_from_a != e_from_xa and never and leading_positive(z, 2))
    a = swap_sum(2)
    y0 = transpose(vandermonde([1, 2]))
    e = choose_e(mul(x, a), first_columns(a), 2)
    _, z_one = z_matrix(a, x, e, y0, Fr(1))
    _, z_big = z_matrix(a, x, e, y0, Fr(2) ** 10)
    noticed("Lemma 2 with t = 1 fixed before X and E, for A = [[0, 1], [1, 0]]", not leading_positive(z_one, 2) and leading_positive(z_big, 2))

    # A changed sign pattern, with the objects of the construction for the matrix of the theorem.
    for n in (2, 3, 4):
        a, out, y0 = built[n]
        if out is None or a != swap_sum(n):
            noticed(f"order {n}: the construction for the matrix of the theorem is not at hand", False)
            continue
        p1, p2, p3, e, x, y, z, t, js = out
        sg = sign_matrix(n)
        noticed(f"order {n}: (P1)(S P2)(S P3 E) = A, the first S left out", mul_all(p1, sg, p2, sg, p3, diag(e)) != a)
        noticed(f"order {n}: (S P1)(P2)(S P3 E) = A, the second S left out", mul_all(sg, p1, p2, sg, p3, diag(e)) != a)
        flipped = e[:]
        flipped[js[0] - 1] = -flipped[js[0] - 1]
        noticed(f"order {n}: (S P1)(S P2)(S P3 E') = A with one sign of E changed", mul_all(sg, p1, sg, p2, sg, p3, diag(flipped)) != a)
        never = True
        for exponent in range(0, 12):
            _, z_flipped = z_matrix(a, x, flipped, y0, t * 2**exponent)
            never &= not leading_positive(z_flipped, n)
        noticed(f"order {n}: Lemma 2 with one sign of E changed: positive leading minors of Z are claimed for t, 2t, ..., 2^11 t", never)
        noticed(f"order {n}: the factor S P1 itself (signs not removed) is claimed TP", not is_tp(mul(sg, p1)))
        noticed(f"order {n}: L2^(-1) D U3^(-1) = S P2 S (without the conjugations by S) is claimed TP", not is_tp(mul_all(sg, p2, sg)))
        zero_minor = [row[:] for row in p2]
        zero_minor[0] = [Fr(0)] * n
        noticed(f"order {n}: P2 with its first row replaced by zeros (TP, zero minors) still gives A", is_tp(zero_minor) and mul_all(sg, p1, sg, zero_minor, sg, p3, diag(e)) != a)


def main() -> int:
    rng = random.Random(20261228)
    facts(rng)
    found, large = boxes()
    built = construction(rng)
    section3(found, large, rng)
    recorded()
    wrong_variants(built, rng)
    line(NOTICED == VARIANTS, f"wrong variants noticed: {NOTICED} of {VARIANTS}")
    print(f"checks: {CHECKS}, failures: {FAILURES}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
