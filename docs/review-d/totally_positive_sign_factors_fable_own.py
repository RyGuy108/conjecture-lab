"""Reviewer's check of problems/totally_positive_sign_factors/PROOF.md, written from the text of the proof.

Run from the repo root:
    uv run python docs/review-d/totally_positive_sign_factors_fable_own.py

Nothing is imported from the problem folder and no file is read. All numbers are fractions.
A matrix is TP here if all its minors are >= 0, as in the source and in PROOF.md. Every minor is computed from the entries.
The program follows the proof step by step: the facts (ii), (iii), (v), Lemma 1, the inequality (1), Lemma 2 with its three choices
X, E, Y in this order, the three factors of section 2 multiplied back, and section 3 on samples: for the matrix of the theorem and
a given factor B and given signs the second factor is determined, and it must never be TP. Wrong variants have to fail.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction
from itertools import combinations, product
from math import comb

CHECKS = 0
FAILURES = 0
Matrix = list[list[Fraction]]


def report(what: str, good: bool) -> None:
    global CHECKS, FAILURES
    CHECKS += 1
    FAILURES += not good
    print(("ok   " if good else "FAIL ") + what)


def mat(rows) -> Matrix:
    return [[Fraction(x) for x in row] for row in rows]


def times(*ms: Matrix) -> Matrix:
    out = ms[0]
    for m in ms[1:]:
        out = [[sum(out[i][h] * m[h][j] for h in range(len(m))) for j in range(len(m[0]))] for i in range(len(out))]
    return out


def identity(n: int) -> Matrix:
    return [[Fraction(i == j) for j in range(n)] for i in range(n)]


def diag(values) -> Matrix:
    values = list(values)
    return [[Fraction(values[i]) if i == j else Fraction(0) for j in range(len(values))] for i in range(len(values))]


def sign_matrix(n: int) -> Matrix:
    return diag((-1) ** i for i in range(n))


def transpose(m: Matrix) -> Matrix:
    return [list(row) for row in zip(*m)]


def det(m: Matrix) -> Fraction:
    m = [row[:] for row in m]
    n, out = len(m), Fraction(1)
    for c in range(n):
        pivot = next((r for r in range(c, n) if m[r][c] != 0), None)
        if pivot is None:
            return Fraction(0)
        if pivot != c:
            m[c], m[pivot] = m[pivot], m[c]
            out = -out
        out *= m[c][c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            if f:
                m[r] = [a - f * b for a, b in zip(m[r], m[c])]
    return out


def inverse(m: Matrix) -> Matrix:
    n = len(m)
    wide = [row[:] + identity(n)[i] for i, row in enumerate(m)]
    for c in range(n):
        pivot = next(r for r in range(c, n) if wide[r][c] != 0)
        wide[c], wide[pivot] = wide[pivot], wide[c]
        wide[c] = [a / wide[c][c] for a in wide[c]]
        for r in range(n):
            if r != c and wide[r][c]:
                f = wide[r][c]
                wide[r] = [a - f * b for a, b in zip(wide[r], wide[c])]
    return [row[n:] for row in wide]


def minor(m: Matrix, rows, columns) -> Fraction:
    return det([[m[i][j] for j in columns] for i in rows])


def all_minors(m: Matrix):
    n = len(m)
    for k in range(1, n + 1):
        for rows in combinations(range(n), k):
            for columns in combinations(range(n), k):
                yield rows, columns, minor(m, rows, columns)


def is_tp(m: Matrix) -> bool:
    return all(value >= 0 for _, _, value in all_minors(m))


def below(b, a) -> bool:
    return all(x <= y for x, y in zip(b, a))


def pascal_lower(n: int) -> Matrix:
    return mat([[comb(i, j) for j in range(n)] for i in range(n)])


def pascal_full(n: int) -> Matrix:
    """Entries C(i + j, i): strictly TP (tested below)."""
    return mat([[comb(i + j, i) for j in range(n)] for i in range(n)])


def rank_of_columns(a: Matrix, columns) -> int:
    rows = [[a[i][j] for j in columns] for i in range(len(a))]
    out = 0
    for c in range(len(columns)):
        pivot = next((r for r in range(out, len(rows)) if rows[r][c] != 0), None)
        if pivot is None:
            continue
        rows[out], rows[pivot] = rows[pivot], rows[out]
        for r in range(len(rows)):
            if r != out and rows[r][c]:
                f = rows[r][c] / rows[out][c]
                rows[r] = [x - f * y for x, y in zip(rows[r], rows[out])]
        out += 1
    return out


def random_tp(n: int, rng: random.Random) -> Matrix:
    """An invertible TP matrix: a product of bidiagonal matrices with entries >= 0 and a positive diagonal."""
    out = diag(rng.randint(1, 3) for _ in range(n))
    for _ in range(2 * n):
        step = identity(n)
        i = rng.randrange(n - 1) if n > 1 else 0
        if n > 1:
            if rng.random() < 0.5:
                step[i + 1][i] = Fraction(rng.randint(0, 3))
            else:
                step[i][i + 1] = Fraction(rng.randint(0, 3))
        out = times(out, step)
    return out


# ---------------------------------------------------------------- Lemma 1


def lemma_1(low: Matrix, start: Fraction | None = None, tries: int = 14):
    """L = L_1 L_2^(-1) as in the proof: L_2 = G B G^(-1), L_1 = L L_2, with t = 1, 2, 8, 128, ... (t -> 2 t^2) until the minors
    of L_1 are as stated. The entries of L can be very large, because L comes from a matrix Z that contains powers of another t."""
    n = len(low)
    t = Fraction(1) if start is None else start
    for _ in range(tries):
        g = diag(t ** (i + 1) for i in range(n))
        l2 = times(g, pascal_lower(n), inverse(g))
        l1 = times(low, l2)
        if all((value > 0) if below(columns, rows) else (value == 0) for rows, columns, value in all_minors(l1)):
            return l1, l2
        if start is not None:
            return None
        t = 2 * t * t
    return None


# ---------------------------------------------------------------- Lemma 2 and section 2


def first_columns(a: Matrix) -> list[int]:
    out: list[int] = []
    for j in range(len(a)):
        if rank_of_columns(a, out + [j]) > len(out):
            out.append(j)
    return out


def construct(a: Matrix, rng: random.Random, choose_signs: bool = True):
    """The three factors of section 2. Returns None if a step of the proof cannot be carried out."""
    n = len(a)
    s = sign_matrix(n)
    js = first_columns(a)
    r = len(js)
    if r == 0:
        return None
    x = None
    for attempt in range(40):
        # P for the first try, then P D P with a random positive diagonal matrix D: strictly TP by the formula of Cauchy and Binet
        candidate = pascal_full(n) if attempt == 0 else times(pascal_full(n), diag(Fraction(rng.randint(1, 9), rng.randint(1, 9)) for _ in range(n)), pascal_full(n))
        xa = times(candidate, a)
        if all(minor(xa, range(k), js[:k]) != 0 for k in range(1, r + 1)):
            x = candidate
            break
    if x is None:
        return None
    e = [1] * n
    if choose_signs:
        for k in range(1, r + 1):
            value = minor(xa, range(k), js[:k])
            for j in js[:k]:
                value *= e[j] * (-1) ** j  # (-1)^(j+1) with j counted from 1
            if value < 0:
                e[js[k - 1]] = -1
    y0 = pascal_full(n)
    t = Fraction(1)
    for _ in range(80):
        y = times(s, inverse(y0), s, diag(t ** (i + 1) for i in range(n)))
        z = times(s, x, a, diag(e), inverse(y))
        if all(minor(z, range(k), range(k)) > 0 for k in range(1, r + 1)):
            break
        t *= 2
    else:
        return None
    # Z = L D U by elimination
    low, upper, work = identity(n), identity(n), [row[:] for row in z]
    d = [Fraction(0)] * n
    for k in range(r):
        d[k] = work[k][k]
        for i in range(k + 1, n):
            low[i][k] = work[i][k] / d[k]
            upper[k][i] = work[k][i] / d[k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                work[i][j] -= low[i][k] * d[k] * upper[k][j]
    rest_is_zero = all(work[i][j] == 0 for i in range(r, n) for j in range(r, n))
    if not rest_is_zero or times(low, diag(d), upper) != z or any(v <= 0 for v in d[:r]):
        return None
    pair_l = lemma_1(low)
    pair_u = lemma_1(transpose(upper))
    if pair_l is None or pair_u is None:
        return None
    l1, l2 = pair_l
    u4, u3 = transpose(pair_u[0]), transpose(pair_u[1])
    p1 = times(s, inverse(x), s, l1)
    p2 = times(s, inverse(l2), s, diag(d), s, inverse(u3), s)
    p3 = times(u4, y)
    return {"x": x, "e": e, "y": y, "z": z, "p": (p1, p2, p3), "js": js}


def good_factors(a: Matrix, built) -> bool:
    n = len(a)
    s = sign_matrix(n)
    p1, p2, p3 = built["p"]
    back = times(s, p1, s, p2, s, p3, diag(built["e"]))
    return back == a and is_tp(p1) and is_tp(p2) and is_tp(p3)


def random_matrix(n: int, r: int, rng: random.Random) -> Matrix:
    while True:
        left = mat([[rng.randint(-3, 3) for _ in range(r)] for _ in range(n)])
        right = mat([[rng.randint(-3, 3) for _ in range(n)] for _ in range(r)])
        a = times(left, right)
        if rank_of_columns(a, list(range(n))) == r:
            return a


def direct_sum(n: int) -> Matrix:
    a = identity(n)
    a[0][0], a[0][1], a[1][0], a[1][1] = Fraction(0), Fraction(1), Fraction(1), Fraction(0)
    return a


# ---------------------------------------------------------------- the checks


def facts(rng: random.Random) -> None:
    s_minor = True
    for n in (2, 3, 4):
        m = mat([[rng.randint(-4, 4) for _ in range(n)] for _ in range(n)])
        sms = times(sign_matrix(n), m, sign_matrix(n))
        s_minor &= all(value == (-1) ** (sum(rows) + sum(columns)) * minor(m, rows, columns) for rows, columns, value in all_minors(sms))
    report("section 1: the minors of S M S are (-1)^(s(a)+s(b)) M[a|b]", s_minor)
    good = all((value > 0) if below(columns, rows) else (value == 0) for n in range(1, 7) for rows, columns, value in all_minors(pascal_lower(n)))
    report("(iii): the lower triangular matrix of the binomial coefficients has B[a|b] > 0 for b <= a and 0 otherwise, orders 1 to 6", good)
    report("(iv): the matrix with the entries C(i+j, i) is strictly TP, orders 1 to 6", all(value > 0 for n in range(1, 7) for _, _, value in all_minors(pascal_full(n))))
    two = five = True
    not_tp = 0
    for _ in range(300):
        n = rng.randint(2, 4)
        m = random_tp(n, rng)
        two &= is_tp(m) and is_tp(times(sign_matrix(n), inverse(m), sign_matrix(n)))
        five &= all(minor(m, c, c) > 0 for k in range(1, n + 1) for c in combinations(range(n), k))
        not_tp += not is_tp(inverse(m))
    report("(ii): S M^(-1) S is TP for 300 invertible TP matrices of the orders 2 to 4", two)
    report("(v): their principal minors are positive", five)
    report(f"  wrong variant of (ii): M^(-1) itself is not TP for {not_tp} of them", not_tp > 0)
    singular = mat([[0, 1], [0, 1]])
    report("  (v) needs 'invertible': [[0, 1], [0, 1]] is TP with a principal minor 0", is_tp(singular) and singular[0][0] == 0)


def lemma_1_checks(rng: random.Random) -> None:
    good = True
    small_t_fails = 0
    count = 0
    for n in (1, 2, 3, 4, 5):
        for _ in range(60 if n < 5 else 12):
            low = identity(n)
            for i in range(n):
                for j in range(i):
                    low[i][j] = Fraction(rng.randint(-5, 5))
            pair = lemma_1(low)
            count += 1
            good &= pair is not None and times(pair[0], inverse(pair[1])) == low and is_tp(pair[0]) and is_tp(pair[1])
            good &= pair is not None and all(pair[k][i][i] == 1 for k in range(2) for i in range(n))
            small_t_fails += lemma_1(low, start=Fraction(1, 1000)) is None
    report(f"Lemma 1: L = L_1 L_2^(-1) with TP unit lower triangular L_1, L_2, for {count} matrices L of the orders 1 to 5", good)
    report(f"  wrong variant: with t = 1/1000 the matrix L_1 is not as stated in {small_t_fails} of them", small_t_fails > 0)


def inequality_1(rng: random.Random) -> None:
    good = True
    count = 0
    for _ in range(300):
        n = rng.randint(2, 5)
        a = random_matrix(n, rng.randint(1, n), rng)
        js = first_columns(a)
        for k in range(1, len(js) + 1):
            for cols in combinations(range(n), k):
                if rank_of_columns(a, list(cols)) == k:
                    count += 1
                    good &= below(js[:k], cols) and (sum(cols) > sum(js[:k]) or list(cols) == js[:k])
    report(f"(1): j_m <= i_m, and s(J) > s(J_k) unless J = J_k, for {count} sets of independent columns", good)


def three_factors(rng: random.Random) -> None:
    named = {
        "[[0, 1], [1, 0]]": mat([[0, 1], [1, 0]]),
        "-I of order 2": mat([[-1, 0], [0, -1]]),
        "-I of order 3": diag([-1, -1, -1]),
        "the cyclic permutation of order 3": mat([[0, 1, 0], [0, 0, 1], [1, 0, 0]]),
        "the reversal of order 4": mat([[0, 0, 0, 1], [0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0]]),
        "a matrix whose first column is 0": mat([[0, 2, -1], [0, 1, 1], [0, 3, 0]]),
        "a matrix of rank 1 with a zero row": mat([[0, 0, 0], [1, -2, 3], [-2, 4, -6]]),
        "a Hadamard matrix of order 4": mat([[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]]),
        "the direct sum of the theorem, order 4": direct_sum(4),
        "a matrix of order 1": mat([[-7]]),
    }
    good = True
    for name, a in named.items():
        built = construct(a, rng)
        good &= built is not None and good_factors(a, built)
    report(f"section 2: A = (S P_1)(S P_2)(S P_3 E) with TP factors, multiplied back with fractions, for {len(named)} named matrices", good)
    good, count, z_good = True, 0, True
    for n, number in ((2, 60), (3, 60), (4, 40), (5, 6)):
        for index in range(number):
            a = random_matrix(n, 1 + index % n, rng)
            built = construct(a, rng)
            count += 1
            good &= built is not None and good_factors(a, built)
            if built is not None:
                r = len(built["js"])
                x, y = built["x"], built["y"]
                z_good &= all(value > 0 for _, _, value in all_minors(x)) and is_tp(y) and det(y) != 0
                z_good &= all(minor(built["z"], range(k), range(k)) > 0 for k in range(1, r + 1))
    report(f"section 2: the same for {count} random matrices of the orders 2 to 5 and of every rank from 1", good)
    report("Lemma 2: X is strictly TP, Y is TP and invertible, and Z[K|K] > 0 for k = 1, ..., r, in all of them", z_good)
    zero = mat([[0, 0], [0, 0]])
    report("section 2: the matrix 0 is TP", is_tp(zero))
    failed = 0
    for _ in range(40):
        a = random_matrix(3, 3, rng)
        failed += construct(a, rng, choose_signs=False) is None
    report(f"  wrong variant: with E = I the minors Z[K|K] cannot be made positive for {failed} of 40 matrices of order 3", failed > 0)


def source_example() -> None:
    f1, f2, f3 = mat([[1, -1], [0, 1]]), mat([[1, 0], [1, 1]]), mat([[1, 1], [0, -1]])

    def sign_equivalent(m: Matrix) -> bool:
        return any(is_tp(times(diag(d1), m, diag(d2))) for d1 in product((1, -1), repeat=2) for d2 in product((1, -1), repeat=2))

    good = times(f1, f2, f3) == mat([[0, 1], [1, 0]]) and all(sign_equivalent(m) for m in (f1, f2, f3))
    report("Example 3.3 of the source: its three factors are TP up to signs and their product is [[0, 1], [1, 0]]", good)


def two_factors(rng: random.Random) -> None:
    """A = D_1 B D_2 C D_3 gives C = D_2 B^(-1) D_1 A D_3. For the matrix of the theorem this C must never be TP."""
    for n, number in ((2, 400), (3, 120), (4, 12)):
        a = direct_sum(n)
        signs = [diag(d) for d in product((1, -1), repeat=n)]
        never, with_identity, equations = True, 0, True
        s = sign_matrix(n)
        for _ in range(number):
            b = random_tp(n, rng)
            b_inverse = inverse(b)
            b_dash = times(s, b_inverse, s)
            for d1 in signs:
                for d3 in signs:
                    middle = times(b_inverse, d1, a, d3)
                    f = [times(s, d1, a, d3)[1][0], times(s, d1, a, d3)[0][1]]  # the signs f_1, f_2 of the columns 1 and 2
                    equations &= all(middle[i][0] == (-1) ** i * f[0] * b_dash[i][1] and middle[i][1] == (-1) ** i * f[1] * b_dash[i][0] for i in range(2))
                    for d2 in signs:
                        c = times(d2, middle)
                        if c[0][0] >= 0 and c[1][1] >= 0 and is_tp(c):
                            never = False
            c = times(s, b_inverse, s)  # for A = I, D_1 = I, D_2 = D_3 = S
            with_identity += is_tp(c) and times(b, s, c, s) == identity(n)
        report(f"section 3, order {n}: for {number} invertible TP matrices B and all signs, the second factor is never TP", never)
        report(f"  the equations g_i c_i1 = f_1 b'_i2 and g_i c_i2 = f_2 b'_i1 hold, order {n}", equations)
        report(f"  the test can succeed: for A = I a TP second factor is found for all {number} of them, order {n}", with_identity == number)


def main() -> int:
    rng = random.Random(20261228)
    facts(rng)
    lemma_1_checks(rng)
    inequality_1(rng)
    three_factors(rng)
    source_example()
    two_factors(rng)
    print(f"checks: {CHECKS}, failures: {FAILURES}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
