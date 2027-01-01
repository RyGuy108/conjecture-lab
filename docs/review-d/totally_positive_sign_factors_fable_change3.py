"""Helper H1a, totally_positive_sign_factors: the changed text of PROOF.md (proofs of (iii) and (v), section 2).

Exact arithmetic only (int and fractions.Fraction).  Nothing is imported from the repository.
Indices in the printed text start at 1; here they start at 0 and the comments say so.
"""
import itertools
import random
import sys
from fractions import Fraction
from math import comb

random.seed(20270101)
FAIL = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + (" : " + detail if detail else ""))
    if not ok:
        FAIL.append(name)


def det(m):
    m = [[Fraction(x) for x in row] for row in m]
    n = len(m)
    d = Fraction(1)
    for i in range(n):
        piv = next((r for r in range(i, n) if m[r][i] != 0), None)
        if piv is None:
            return Fraction(0)
        if piv != i:
            m[i], m[piv] = m[piv], m[i]
            d = -d
        d *= m[i][i]
        for r in range(i + 1, n):
            f = m[r][i] / m[i][i]
            if f:
                for c in range(i, n):
                    m[r][c] -= f * m[i][c]
    return d


def minor(m, rows, cols):
    return det([[m[i][j] for j in cols] for i in rows]) if rows else Fraction(1)


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def identity(n):
    return [[int(i == j) for j in range(n)] for i in range(n)]


def inverse(m):
    n = len(m)
    a = [[Fraction(x) for x in row] + [Fraction(int(i == j)) for j in range(n)] for i, row in enumerate(m)]
    for i in range(n):
        piv = next(r for r in range(i, n) if a[r][i] != 0)
        a[i], a[piv] = a[piv], a[i]
        a[i] = [x / a[i][i] for x in a[i]]
        for r in range(n):
            if r != i and a[r][i]:
                a[r] = [x - a[r][i] * y for x, y in zip(a[r], a[i])]
    return [row[n:] for row in a]


def subsets(n, k):
    return list(itertools.combinations(range(n), k))


def all_minors(m):
    n = len(m)
    return {(a, b): minor(m, a, b) for k in range(1, n + 1) for a in subsets(n, k) for b in subsets(n, k)}


def is_tp(m):
    n = len(m)
    for k in range(1, n + 1):
        for a in subsets(n, k):
            for b in subsets(n, k):
                if minor(m, a, b) < 0:
                    return False
    return True


def binom_matrix(n):
    return [[comb(i, j) for j in range(n)] for i in range(n)]  # C(i-1, j-1) with indices from 1


def i_plus_n(n):
    return [[int(i == j or i == j + 1) for j in range(n)] for i in range(n)]


def one_plus(b):
    n = len(b) + 1
    return [[1 if i == j == 0 else (0 if i == 0 or j == 0 else b[i - 1][j - 1]) for j in range(n)] for i in range(n)]


def leq(b, a):
    return all(x <= y for x, y in zip(b, a))


# ---------------------------------------------------------------- (iii)
def part_iii(nmax=7):
    ok_in = ok_fact = ok_wrong = ok_tp = ok_pos = ok_cb = ok_c = ok_tri = True
    ok_first_factor = True
    n_minors = n_case3 = n_case3_full = need_shift = iff = 0
    for n in range(1, nmax + 1):
        bn, e, prev = binom_matrix(n), i_plus_n(n), one_plus(binom_matrix(n - 1))
        ok_fact &= mul(prev, e) == bn
        if n >= 3:
            ok_wrong &= mul(e, prev) != bn
        ok_tri &= all(bn[i][i] == 1 and all(bn[i][j] == 0 for j in range(i + 1, n)) for i in range(n))
        mb, me, mp = all_minors(bn), all_minors(e), all_minors(prev)
        for (c, b), val in me.items():
            want = int(all(ci in (bi, bi + 1) for ci, bi in zip(c, b)))
            ok_in &= val == want
        for (a, b), val in mb.items():
            n_minors += 1
            ok_tp &= val >= 0
            k = len(a)
            total = sum(mp[(a, c)] * me[(c, b)] for c in subsets(n, k))
            ok_cb &= total == val
            ok_cb &= all(mp[(a, c)] * me[(c, b)] >= 0 for c in subsets(n, k))
            iff += (val > 0) == leq(b, a)
            if not leq(b, a):
                continue
            ok_pos &= val > 0
            # the positive term of the text; the smallest index is 0 here and 1 in the text
            if a[0] == 0 or b[0] > 0:
                if a[0] == 0:
                    ok_c &= b[0] == 0
                else:
                    ok_c &= a[0] > 0
                c = b
            else:
                m = 0
                while m < k and b[m] == m:
                    m += 1
                n_case3 += 1
                n_case3_full += m == k
                c = tuple(range(1, m + 1)) + b[m:]
                ok_c &= all(a[i] >= i + 1 for i in range(k))  # a_i >= i + 1 in the text's numbering
                need_shift += mp[(a, b)] == 0
            ok_c &= all(c[i] < c[i + 1] for i in range(k - 1)) and c[-1] <= n - 1
            ok_c &= all(ci in (bi, bi + 1) for ci, bi in zip(c, b)) and leq(c, a)
            ok_c &= me[(c, b)] == 1 and mp[(a, c)] > 0
            # the first factor is a minor of B_(n-1) of the kind in (iii), or 1
            if a[0] == 0:
                aa, cc = tuple(x - 1 for x in a[1:]), tuple(x - 1 for x in c[1:])
            else:
                aa, cc = tuple(x - 1 for x in a), tuple(x - 1 for x in c)
            ok_first_factor &= mp[(a, c)] == minor(binom_matrix(n - 1), aa, cc) and leq(cc, aa)
    check("iii-1 minors of I + N: 1 if c_i in {b_i, b_i + 1} for all i, else 0 (n <= %d)" % nmax, ok_in)
    check("iii-2 B_n = (1 + B_(n-1))(I + N), entries C(i-1, j-1) (n <= %d)" % nmax, ok_fact)
    check("iii-3 control: the other order (I + N)(1 + B_(n-1)) is not B_n for n >= 3", ok_wrong)
    check("iii-4 B_n lower triangular with diagonal 1", ok_tri)
    check("iii-5 all minors of B_n are >= 0", ok_tp, "%d minors" % n_minors)
    check("iii-6 Cauchy-Binet: B_n[a|b] = sum over c, no term negative", ok_cb)
    check("iii-7 B_n[a|b] > 0 for all b <= a", ok_pos)
    check("iii-8 the c of the text: increasing, c_i in {b_i, b_i+1}, c <= a, both factors positive", ok_c,
          "third case %d times, %d of them with m = length of b" % (n_case3, n_case3_full))
    check("iii-9 the first factor is the stated minor of B_(n-1) (or the empty minor 1)", ok_first_factor)
    check("iii-10 control: in the third case c = b would give a first factor 0", need_shift == n_case3 > 0)
    print("     observation, not claimed in the text: B_n[a|b] > 0 exactly if b <= a in %d of %d minors" % (iff, n_minors))


# ---------------------------------------------------------------- (v)
def examine_tp(m, stats):
    """m is TP (checked by the caller).  Returns a list of failed statements of the proof of (v)."""
    n = len(m)
    bad = []
    d = det(m)
    for i in range(n):
        if m[i][i] != 0:
            continue
        stats["zero diagonal"] += 1
        left = all(m[i][q] == 0 for q in range(i))
        right = all(m[i][q] == 0 for q in range(i + 1, n))
        above = all(m[p][i] == 0 for p in range(i))
        below = all(m[p][i] == 0 for p in range(i + 1, n))
        for p in range(i):
            for q in range(i):
                if minor(m, (p, i), (q, i)) != -m[p][i] * m[i][q]:
                    bad.append("minor formula above")
        for p in range(i + 1, n):
            for q in range(i + 1, n):
                if minor(m, (i, p), (i, q)) != -m[i][q] * m[p][i]:
                    bad.append("minor formula below")
        if not (left or above):
            bad.append("row i left or column i above is 0")
        if not (right or below):
            bad.append("row i right or column i below is 0")
        if d != 0:
            bad.append("zero diagonal entry but invertible")
        if left and below and not right:
            stats["case block lower left"] += 1
            r = next(q for q in range(i + 1, n) if m[i][q] != 0)
            for p in range(i + 1, n):
                for q in range(i):
                    if minor(m, (i, p), (q, r)) != -m[i][r] * m[p][q]:
                        bad.append("minor formula block")
            if any(m[p][q] != 0 for p in range(i, n) for q in range(i + 1)):
                bad.append("block of zeros in rows i..n, columns 1..i")
        if above and right and not below:
            stats["case block upper right"] += 1
            if any(m[p][q] != 0 for p in range(i + 1) for q in range(i, n)):
                bad.append("transposed block of zeros")
        if (left and right) or (above and below):
            stats["zero row or column"] += 1
    if d != 0:
        stats["invertible"] += 1
        if any(m[i][i] <= 0 for i in range(n)):
            bad.append("diagonal entry of an invertible TP matrix not positive")
        if any(minor(m, tuple(range(k)), tuple(range(k))) <= 0 for k in range(1, n + 1)):
            bad.append("leading principal minor not positive")
        if n >= 2:
            c = [[Fraction(m[i][j]) - Fraction(m[i][0]) * m[0][j] / m[0][0] for j in range(1, n)] for i in range(1, n)]
            for k in range(1, n):
                for a in subsets(n - 1, k):
                    for b in subsets(n - 1, k):
                        big = minor(m, (0,) + tuple(x + 1 for x in a), (0,) + tuple(x + 1 for x in b))
                        if minor(c, a, b) != big / m[0][0] or minor(c, a, b) < 0:
                            bad.append("Schur complement minors")
            if det(c) == 0:
                bad.append("Schur complement singular")
        # the stronger statement that was printed before: all principal minors
        if all(minor(m, a, a) > 0 for k in range(1, n + 1) for a in subsets(n, k)):
            stats["all principal minors positive"] += 1
    return bad


def tp_fast_int(m, n):
    for a in subsets(n, 2):
        for b in subsets(n, 2):
            if m[a[0]][b[0]] * m[a[1]][b[1]] - m[a[0]][b[1]] * m[a[1]][b[0]] < 0:
                return False
    return is_tp(m) if n > 2 else True


def random_tp(n):
    m = identity(n)
    for _ in range(random.randint(2, 3 * n)):
        kind = random.randrange(3)
        e = identity(n)
        if kind == 0:
            i = random.randrange(1, n)
            e[i][i - 1] = Fraction(random.randint(0, 3), random.randint(1, 2))
        elif kind == 1:
            i = random.randrange(1, n)
            e[i - 1][i] = Fraction(random.randint(0, 3), random.randint(1, 2))
        else:
            for i in range(n):
                e[i][i] = Fraction(random.choice((0, 1, 1, 1, 2, 3)), random.randint(1, 2))
        m = mul(m, e) if random.random() < 0.5 else mul(e, m)
    return m


def part_v():
    stats = {k: 0 for k in ("TP matrices", "zero diagonal", "zero row or column", "case block lower left",
                            "case block upper right", "invertible", "all principal minors positive")}
    bad = []
    for n, top in ((2, 4), (3, 2), (4, 1)):
        for entries in itertools.product(range(top + 1), repeat=n * n):
            m = [list(entries[i * n:(i + 1) * n]) for i in range(n)]
            if not tp_fast_int(m, n):
                continue
            stats["TP matrices"] += 1
            bad += examine_tp(m, stats)
    exhaustive = stats["TP matrices"]
    for n in (3, 4, 5, 6):
        for _ in range({3: 150, 4: 150, 5: 80, 6: 25}[n]):
            m = random_tp(n)
            if not is_tp(m):
                bad.append("a product of TP matrices that is not TP")
                continue
            stats["TP matrices"] += 1
            bad += examine_tp(m, stats)
    check("v-1 all TP matrices with entries 0..4 (n=2), 0..2 (n=3), 0..1 (n=4), and random products, n <= 6",
          not bad, "%d exhaustive, %d random; first failures: %s" % (exhaustive, stats["TP matrices"] - exhaustive, bad[:3]))
    print("     cases met:", stats)
    check("v-2 every case of the zero pattern occurs", all(stats[k] > 0 for k in stats))
    check("v-3 observation: the older, stronger (v) (all principal minors) also held on every invertible sample",
          stats["invertible"] == stats["all principal minors positive"])
    # control: without total positivity the statement is false
    m = [[0, 1], [1, 0]]
    check("v-4 control: [[0,1],[1,0]] is invertible with zero diagonal and is not TP", det(m) != 0 and not is_tp(m))


# ---------------------------------------------------------------- section 2
def rand_unit_lower(n):
    return [[1 if i == j else (Fraction(random.randint(-3, 3), random.randint(1, 3)) if j < i else 0) for j in range(n)]
            for i in range(n)]


def transpose(m):
    return [list(r) for r in zip(*m)]


def diag(v):
    return [[v[i] if i == j else 0 for j in range(len(v))] for i in range(len(v))]


def part_section2():
    ok = ok_b = True
    cnt = 0
    for n in (2, 3, 4, 5):
        for _ in range(40):
            s = diag([(-1) ** i for i in range(n)])
            while True:
                x = [[Fraction(random.randint(-4, 4)) for _ in range(n)] for _ in range(n)]
                y = [[Fraction(random.randint(-4, 4)) for _ in range(n)] for _ in range(n)]
                if det(x) != 0 and det(y) != 0:
                    break
            l1, l2 = rand_unit_lower(n), rand_unit_lower(n)
            u3, u4 = transpose(rand_unit_lower(n)), transpose(rand_unit_lower(n))
            r = random.randint(1, n)
            d = diag([Fraction(random.randint(1, 5)) if i < r else 0 for i in range(n)])
            e = diag([random.choice((1, -1)) for _ in range(n)])
            z = mul(mul(mul(mul(l1, inverse(l2)), d), inverse(u3)), u4)
            xi = inverse(x)
            a = mul(mul(mul(mul(xi, s), z), y), e)  # A = X^(-1) S Z Y E, so Z = S X A E Y^(-1)
            ok &= mul(mul(mul(mul(s, x), a), e), inverse(y)) == z
            p1 = mul(mul(mul(s, xi), s), l1)
            p2 = mul(mul(mul(mul(s, inverse(l2)), s), d), mul(mul(s, inverse(u3)), s))
            p3 = mul(u4, y)
            b1, b2, b3 = mul(mul(xi, s), l1), mul(mul(inverse(l2), d), inverse(u3)), mul(mul(u4, y), e)
            ok_b &= b1 == mul(s, p1) and b2 == mul(mul(s, p2), s) and b3 == mul(p3, e)
            ok &= mul(mul(b1, b2), b3) == a
            ok &= mul(mul(mul(s, p1), mul(s, p2)), mul(mul(s, p3), e)) == a
            cnt += 1
    check("2-1 the three brackets are S P_1, S P_2 S and P_3 E", ok_b, "%d random cases, n = 2..5" % cnt)
    check("2-2 A = X^(-1) S Z Y E = product of the brackets = (S P_1)(S P_2)(S P_3 E)", ok)
    # Y = S Y_0^(-1) S diag(t, ..., t^n) is TP for a strictly TP Y_0 (uses (i) and (ii))
    ok_y = True
    for n in (2, 3, 4):
        y0 = [[comb(i + j, i) for j in range(n)] for i in range(n)]
        ok_y &= all(v > 0 for v in all_minors(y0).values())
        s = diag([(-1) ** i for i in range(n)])
        for t in (Fraction(1, 3), Fraction(2), Fraction(7)):
            y = mul(mul(mul(s, inverse(y0)), s), diag([t ** (i + 1) for i in range(n)]))
            ok_y &= is_tp(y)
            ok_y &= mul(y, mul(mul(mul(s, diag([t ** -(i + 1) for i in range(n)])), y0), s)) == identity(n)
    check("2-3 Y = S Y_0^(-1) S diag(t, .., t^n) is TP and Y^(-1) = S diag(t^-1, ..) Y_0 S", ok_y)


part_iii()
part_v()
part_section2()
print("FAIL" if FAIL else "OK")
sys.exit(1 if FAIL else 0)
