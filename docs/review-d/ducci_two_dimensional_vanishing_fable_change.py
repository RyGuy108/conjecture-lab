"""Review J2b, part 1: ducci_two_dimensional_vanishing, the changed text around Lemma 5 and Lemma 6.

Everything is computed from the definition in STATEMENT.md,
    D2(a)[i][j] = |a[i][j] + a[i+1][j+1] - a[i+1][j] - a[i][j+1]|,
on a torus (rows mod r, columns mod n) and on a cylinder (rows mod r, columns in Z, finite support, a dict).
pi_n is the sum over residue classes of columns (the new definition before Lemma 5).
Exact integers only.  Nothing is imported from the repository.
"""

import itertools
import random
import sys

FAILS = []


def check(ok, what):
    if not ok:
        FAILS.append(what)
        print("FAIL:", what)


def d2_torus(a):
    r, n = len(a), len(a[0])
    return [[abs(a[i][j] + a[(i + 1) % r][(j + 1) % n] - a[(i + 1) % r][j] - a[i][(j + 1) % n]) for j in range(n)]
            for i in range(r)]


def d2_cyl(b, r):
    """D2 on Z_r x Z.  Columns lo-3 .. hi+3 are all computed, so the claim 'zero outside lo-1..hi' is tested, not used."""
    if not b:
        return {}
    cols = [j for _, j in b]
    out = {}
    for i in range(r):
        for j in range(min(cols) - 3, max(cols) + 4):
            v = abs(b.get((i, j), 0) + b.get(((i + 1) % r, j + 1), 0) - b.get(((i + 1) % r, j), 0) - b.get((i, j + 1), 0))
            if v:
                out[(i, j)] = v
    return out


def pi_sum(b, r, n):
    """New definition: pi_n(B)[i][c] = sum of B[i][j] over all j = c mod n."""
    a = [[0] * n for _ in range(r)]
    for (i, j), v in b.items():
        a[i][j % n] += v
    return a


def pi_window(b, r, n, lo, w):
    """Old definition for a window lo..lo+w-1 with w <= n: the single entry with the right residue, else 0."""
    a = [[0] * n for _ in range(r)]
    for i in range(r):
        for c in range(n):
            js = [j for j in range(lo, lo + w) if j % n == c]
            assert len(js) <= 1
            if js:
                a[i][c] = b.get((i, js[0]), 0)
    return a


def support(b):
    cols = [j for _, j in b]
    return (min(cols), max(cols)) if cols else None


def shift_cyl(b, r):
    """(S B)[i][j] = B[i-2][j+2]."""
    return {((i + 2) % r, j - 2): v for (i, j), v in b.items()}


def shift_torus(a):
    r, n = len(a), len(a[0])
    return [[a[(i - 2) % r][(j + 2) % n] for j in range(n)] for i in range(r)]


def random_cyl(rng, r, lo, w, tight=True):
    b = {(i, j): rng.randint(-6, 6) for i in range(r) for j in range(lo, lo + w) if rng.random() < 0.8}
    if tight:  # make both end columns of the window non-zero, so the window is the least one
        b[(rng.randrange(r), lo)] = rng.choice([-3, -1, 1, 2, 5])
        b[(rng.randrange(r), lo + w - 1)] = rng.choice([-3, -1, 1, 2, 5])
    return {k: v for k, v in b.items() if v}


def part_a(rng):
    """(a) For B zero outside a window of width w <= n the sum is the single-entry array, for every such window."""
    tests = 0
    for _ in range(1500):
        r, w, lo = rng.randint(1, 5), rng.randint(1, 6), rng.randint(-9, 9)
        b = random_cyl(rng, r, lo, w, tight=False)
        if not b:
            continue
        s_lo, s_hi = support(b)
        for n in range(s_hi - s_lo + 1, s_hi - s_lo + 5):
            want = pi_sum(b, r, n)
            # every window lo2..lo2+w2-1 that holds the support and has width w2 <= n
            for w2 in range(s_hi - s_lo + 1, n + 1):
                for lo2 in range(s_hi - w2 + 1, s_lo + 1):
                    check(pi_window(b, r, n, lo2, w2) == want, f"(a) window {lo2}, width {w2}, n {n}")
                    tests += 1
    print(f"(a) sum definition = single-entry definition for every window of width <= n: {tests} window tests")


def part_b(rng):
    """(b) Lemma 5 for n >= w + 1, and the failure at n = w."""
    tests = 0
    for _ in range(4000):
        r, w, lo = rng.randint(1, 5), rng.randint(1, 7), rng.randint(-9, 9)
        b = random_cyl(rng, r, lo, w)
        db = d2_cyl(b, r)
        if db:
            s = support(db)
            check(lo - 1 <= s[0] and s[1] <= lo + w - 1, "D2(B) is not zero outside l-1..l+w-1")
        for n in range(w + 1, w + 5):
            check(d2_torus(pi_sum(b, r, n)) == pi_sum(db, r, n), f"Lemma 5, r {r}, w {w}, n {n}")
            tests += 1
    print(f"(b) Lemma 5, D2(pi_n B) = pi_n(D2 B), random arrays, r <= 5, w <= 7, n = w+1..w+4: {tests} tests")
    # exhaustive: r = 2, 3; w <= 3; entries in -1..1
    tests = 0
    for r in (2, 3):
        for w in (1, 2, 3):
            cells = [(i, j) for i in range(r) for j in range(w)]
            for vals in itertools.product((-1, 0, 1), repeat=len(cells)):
                b = {c: v for c, v in zip(cells, vals) if v}
                db = d2_cyl(b, r)
                for n in (w + 1, w + 2):
                    check(d2_torus(pi_sum(b, r, n)) == pi_sum(db, r, n), f"Lemma 5 exhaustive, r {r}, w {w}, n {n}")
                    tests += 1
    print(f"(b) Lemma 5, all arrays with entries in -1..1, r = 2, 3, w <= 3, n = w+1, w+2: {tests} tests")
    # n = w, with the least window (both end columns non-zero)
    bad = total = 0
    first = None
    for _ in range(4000):
        r, w, lo = rng.randint(2, 5), rng.randint(1, 7), rng.randint(-9, 9)
        b = random_cyl(rng, r, lo, w)
        s = support(b)
        w_true = s[1] - s[0] + 1
        n = w_true
        total += 1
        if d2_torus(pi_sum(b, r, n)) != pi_sum(d2_cyl(b, r), r, n):
            bad += 1
            if first is None or len(b) < len(first[0]):
                first = (b, r, n)
    check(bad > 0, "n = w: no failure found, so the bound n >= w + 1 would not be needed")
    print(f"(b) n = w (least window): the identity fails on {bad} of {total} random arrays with r >= 2")
    # a smallest explicit counterexample at n = w
    b = {(0, 0): 1}
    r, n = 2, 1
    left, right = d2_torus(pi_sum(b, r, n)), pi_sum(d2_cyl(b, r), r, n)
    check(left != right, "the explicit example at n = w = 1 is not a counterexample")
    print(f"    example: r = 2, B = one 1 at (0, 0), w = 1, n = 1: D2(pi_1 B) = {left}, pi_1(D2 B) = {right}")
    b = {(0, 0): 1, (0, 1): 1}
    r, n = 2, 2
    left, right = d2_torus(pi_sum(b, r, n)), pi_sum(d2_cyl(b, r), r, n)
    check(left != right, "the explicit example at n = w = 2 is not a counterexample")
    print(f"    example: r = 2, B = 1 at (0, 0) and (0, 1), w = 2, n = 2: D2(pi_2 B) = {left}, pi_2(D2 B) = {right}")
    # In general (wide arrays) D2 does not commute with pi_n: count
    bad = total = 0
    for _ in range(2000):
        r, w, lo = rng.randint(2, 5), rng.randint(4, 9), rng.randint(-9, 9)
        b = random_cyl(rng, r, lo, w)
        n = rng.randint(2, w - 1)
        total += 1
        bad += d2_torus(pi_sum(b, r, n)) != pi_sum(d2_cyl(b, r), r, n)
    check(bad > 0, "wide arrays: D2 commuted with pi_n every time")
    print(f"(b) n < w (several terms in a sum): the identity fails on {bad} of {total} random arrays")


def part_c(rng):
    """(c) Lemma 4 and Lemma 6 with P typed in from PROOF.md; pi_n commutes with S and with 4 x."""
    p = {(0, 0): 1, (0, 2): 1,
         (1, -1): 1, (1, 1): 1,
         (2, 0): 1, (2, 1): 2, (2, 2): 1,
         (3, -1): 1, (3, 0): 2, (3, 1): 1}
    iterates = [p]
    for _ in range(4):
        iterates.append(d2_cyl(iterates[-1], 4))
    windows = [support(q) for q in iterates[:4]]
    check(windows == [(-1, 2), (-2, 2), (-2, 1), (-3, 1)], f"Lemma 4 windows are {windows}")
    check(iterates[4] == {k: 4 * v for k, v in shift_cyl(p, 4).items()}, "Lemma 4: D2^4(P) != 4 S(P) on the cylinder")
    print(f"(c) Lemma 4: D2^4(P) = 4 S(P) on the cylinder; least windows of P..D2^3(P): {windows}")

    # pi_n commutes with S and with multiplication by 4, also when sums have several terms
    tests = 0
    for _ in range(2000):
        w, lo, n = rng.randint(1, 12), rng.randint(-9, 9), rng.randint(1, 9)
        b = random_cyl(rng, 4, lo, w)
        check(pi_sum(shift_cyl(b, 4), 4, n) == shift_torus(pi_sum(b, 4, n)), f"pi_{n} S != S pi_{n}")
        check(pi_sum({k: 4 * v for k, v in b.items()}, 4, n) == [[4 * x for x in row] for row in pi_sum(b, 4, n)], "pi(4B)")
        tests += 1
    print(f"(c) pi_n(S B) = S(pi_n B) and pi_n(4B) = 4 pi_n(B): {tests} random arrays, 4 rows, widths 1..12, n = 1..9")

    # Lemma 6, directly on the torus, n = 4..200, and the chain pi_n(D2^k P) = D2^k(P_n)
    chain_fail = {}
    for n in range(4, 201):
        pn = pi_sum(p, 4, n)
        check(all(x >= 0 for row in pn for x in row) and any(x for row in pn for x in row), f"P_{n} sign")
        a = pn
        for k in range(1, 5):
            a = d2_torus(a)
            if a != pi_sum(iterates[k], 4, n):
                chain_fail.setdefault(n, []).append(k)
        check(a == [[4 * x for x in row] for row in shift_torus(pn)], f"Lemma 6: D2^4(P_n) != 4 S(P_n), n = {n}")
    check(all(n < 6 for n in chain_fail), f"the chain D2^k(P_n) = pi_n(D2^k P) fails for some n >= 6: {chain_fail}")
    print("(c) Lemma 6: D2^4(P_n) = 4 S(P_n) directly on the torus for n = 4..200")
    print(f"(c) chain D2^k(P_n) = pi_n(D2^k(P)), k = 1..4: true for every n = 6..200; steps k that fail for smaller n: {chain_fail}")
    # D2^{4k}(P_n) = 4^k S^k(P_n)
    for n in (4, 5, 6, 7, 11):
        pn = pi_sum(p, 4, n)
        a, s = pn, pn
        for k in range(1, 6):
            for _ in range(4):
                a = d2_torus(a)
            s = shift_torus(s)
            check(a == [[4 ** k * x for x in row] for row in s], f"D2^(4k)(P_n), n {n}, k {k}")
            check(max(max(row) for row in a) == 4 ** k * 2, f"largest entry, n {n}, k {k}")
    print("(c) D2^(4k)(P_n) = 4^k S^k(P_n) and largest entry 2 * 4^k for n in 4, 5, 6, 7, 11 and k = 1..5")
    # Lemma 7
    a3 = [[1, 2, 3], [1, 6, 5], [3, 2, 1], [5, 6, 1]]
    check(d2_torus(d2_torus(d2_torus(a3))) == [[2 * x for x in row] for row in a3], "Lemma 7")
    print("(c) Lemma 7: D2^3(A) = 2A for the 4 x 3 array")


def part_d(rng):
    """(d) 'D2 is not a bounded operator': what a program can say."""
    # Figure 5 of the source (3 x 3): the five printed arrays
    fig = [[[2, 3, 5], [5, 2, 3], [3, 5, 2]], [[4, 1, 5], [5, 4, 1], [1, 5, 4]], [[2, 7, 5], [5, 2, 7], [7, 5, 2]],
           [[8, 7, 1], [1, 8, 7], [7, 1, 8]], [[8, 5, 13], [13, 8, 5], [5, 13, 8]]]
    a = fig[0]
    ok = True
    for nxt in fig[1:]:
        a = d2_torus(a)
        ok = ok and a == nxt
    check(ok, "Figure 5 of the source is not a D2-sequence")
    big = a
    for _ in range(200):
        big = d2_torus(big)
    print(f"(d) Figure 5 of Breuer (3 x 3) is a D2-sequence; after 204 steps the largest entry has {len(str(max(max(r) for r in big)))} digits (evidence of growth, not a proof)")
    # on sizes with a side <= 2 every sequence vanishes in two steps, so there D2 is bounded in the sense of the source
    tests = 0
    for _ in range(2000):
        n1, n2 = rng.randint(1, 2), rng.randint(1, 7)
        if rng.random() < 0.5:
            n1, n2 = n2, n1
        a = [[rng.randint(-50, 50) for _ in range(n2)] for _ in range(n1)]
        check(not any(x for row in d2_torus(d2_torus(a)) for x in row), f"D2^2 != 0 on {n1} x {n2}")
        tests += 1
    print(f"(d) D2^2 = 0 on {tests} random arrays with a side <= 2: on these sizes D2 IS bounded (Definition 14 of the source is per size)")


def main():
    rng = random.Random(20261231)
    part_a(rng)
    part_b(rng)
    part_c(rng)
    part_d(rng)
    print("FAIL" if FAILS else "OK")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
