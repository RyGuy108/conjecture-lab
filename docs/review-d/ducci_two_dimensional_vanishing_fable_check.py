"""Independent check of problems/ducci_two_dimensional_vanishing/PROOF.md (review, not a proof).

Run from the repository checkout (nothing is imported from it; result.json is read as data only):

    PYTHONDONTWRITEBYTECODE=1 uv run python docs/review-d/ducci_two_dimensional_vanishing_fable_check.py

Standard library only, whole-number arithmetic only.  Every object is computed from the definition

    D2(a)[i][j] = |a[i][j] + a[i+1][j+1] - a[i+1][j] - a[i][j+1]|      (indices cyclic)

and never from a formula printed in the proof.  The script prints the number of checks and of failures and
exits 1 on any failure.  Deliberately wrong variants are run at the end of each part; each must be noticed.
"""

from __future__ import annotations

import itertools
import json
import random
import sys
import time
from math import gcd
from pathlib import Path

CHECKS = 0
FAILS = 0
QUIET = False
SHOWN = 0
NOTICED: list[str] = []
MISSED: list[str] = []


def ck(ok: bool, label: str) -> bool:
    global CHECKS, FAILS, SHOWN
    CHECKS += 1
    if not ok:
        FAILS += 1
        if not QUIET and SHOWN < 40:
            SHOWN += 1
            print(f"  FAIL: {label}")
    return ok


def wrong_variant(name: str, run) -> None:
    """Run a deliberately wrong statement; it must produce at least one failure.  Its checks are not counted."""
    global CHECKS, FAILS, QUIET
    c0, f0, q0 = CHECKS, FAILS, QUIET
    QUIET = True
    try:
        run()
    finally:
        QUIET = q0
    seen = FAILS - f0
    CHECKS, FAILS = c0, f0
    if seen > 0:
        NOTICED.append(name)
        print(f"  wrong variant noticed ({seen} failures): {name}")
    else:
        MISSED.append(name)
        print(f"  WRONG VARIANT NOT NOTICED: {name}")
    ck(seen > 0, f"wrong variant must be noticed: {name}")


# ----------------------------------------------------------------------------------------------------------
# definitions
# ----------------------------------------------------------------------------------------------------------

def d2(a):
    """The map D2 of STATEMENT.md / Breuer's Example 2, from the definition."""
    n1, n2 = len(a), len(a[0])
    out = []
    for i in range(n1):
        r0, r1 = a[i], a[(i + 1) % n1]
        out.append([abs(r0[j] + r1[(j + 1) % n2] - r1[j] - r0[(j + 1) % n2]) for j in range(n2)])
    return out


def d2_no_abs(a):  # wrong on purpose
    n1, n2 = len(a), len(a[0])
    return [[a[i][j] + a[(i + 1) % n1][(j + 1) % n2] - a[(i + 1) % n1][j] - a[i][(j + 1) % n2] for j in range(n2)] for i in range(n1)]


def d1_breuer(a):  # Breuer's Example 1, a different operator; wrong on purpose as a stand-in for D2
    n1, n2 = len(a), len(a[0])
    return [[abs(abs(a[i][j] - a[(i + 1) % n1][(j + 1) % n2]) - abs(a[(i + 1) % n1][j] - a[i][(j + 1) % n2])) for j in range(n2)] for i in range(n1)]


def power(f, m, a):
    for _ in range(m):
        a = f(a)
    return a


def zero(a) -> bool:
    return all(x == 0 for r in a for x in r)


def zeros(n1, n2):
    return [[0] * n2 for _ in range(n1)]


def transpose(a):
    return [list(col) for col in zip(*a)]


def scale(c, a):
    return [[c * x for x in r] for r in a]


def shift(a, r, s):
    """(S a)[i][j] = a[i - r][j - s], indices cyclic."""
    n1, n2 = len(a), len(a[0])
    return [[a[(i - r) % n1][(j - s) % n2] for j in range(n2)] for i in range(n1)]


def key(a):
    return tuple(tuple(r) for r in a)


def maxi(a):
    return max(x for r in a for x in r)


def is_pow2(n: int) -> bool:
    return n >= 1 and n & (n - 1) == 0


def all_arrays(n1, n2, values):
    for t in itertools.product(values, repeat=n1 * n2):
        yield [list(t[i * n2:(i + 1) * n2]) for i in range(n1)]


def random_array(rng, n1, n2, lo, hi):
    return [[rng.randint(lo, hi) for _ in range(n2)] for _ in range(n1)]


def show(a, indent="      "):
    width = max(len(str(x)) for r in a for x in r)
    for r in a:
        print(indent + " ".join(str(x).rjust(width) for x in r))


# mod 2, rows as bit masks (bit j of row i is a[i][j] mod 2).  Validated against d2 in part F3.
def pack(a):
    return tuple(sum((x % 2) << j for j, x in enumerate(r)) for r in a)


def step2(rows, n2):
    n1 = len(rows)
    top = 1 << (n2 - 1)
    out = []
    for i in range(n1):
        s = rows[i] ^ rows[(i + 1) % n1]
        out.append(s ^ ((s >> 1) | ((s & 1) * top)))
    return tuple(out)


def single_one(n1, n2):
    a = zeros(n1, n2)
    a[0][0] = 1
    return a


# cylinder Z_r x Z: {(row, column): value}, zero elsewhere.  D2 is computed at every cell of the columns lo..hi.
def d2_cyl(cells, rows, lo, hi):
    out = {}
    for i in range(rows):
        for j in range(lo, hi + 1):
            v = abs(cells.get((i, j), 0) + cells.get(((i + 1) % rows, j + 1), 0) - cells.get(((i + 1) % rows, j), 0) - cells.get((i, j + 1), 0))
            if v:
                out[(i, j)] = v
    return out


def cyl_window(cells):
    cols = [j for (_, j), v in cells.items() if v]
    return (min(cols), max(cols)) if cols else None


def proj_window(cells, rows, n, l, w):
    """pi_n exactly as Lemma 5 words it, for the window l..l+w-1 (needs at most one column per residue)."""
    out = zeros(rows, n)
    for c in range(n):
        js = [j for j in range(l, l + w) if (j - c) % n == 0]
        if len(js) > 1:
            raise ValueError("window wider than n")
        if js:
            for i in range(rows):
                out[i][c] = cells.get((i, js[0]), 0)
    return out


def proj_sum(cells, rows, n):
    """Wrapping by summing each residue class of columns."""
    out = zeros(rows, n)
    for (i, j), v in cells.items():
        out[i][j % n] += v
    return out


def shift_cyl(cells, rows, r, s):
    return {((i + r) % rows, j + s): v for (i, j), v in cells.items()}


# the objects of PROOF.md section 3, typed in from PROOF.md (not from result.json)
P = {(0, 0): 1, (0, 2): 1, (1, -1): 1, (1, 1): 1, (2, 0): 1, (2, 1): 2, (2, 2): 1, (3, -1): 1, (3, 0): 2, (3, 1): 1}
A43 = [[1, 2, 3], [1, 6, 5], [3, 2, 1], [5, 6, 1]]
WINDOWS = [(-1, 2), (-2, 2), (-2, 1), (-3, 1)]


def S_cyl(cells):  # (S B)[i][j] = B[i-2][j+2]
    return shift_cyl(cells, 4, 2, -2)


def S_torus(a):  # the same formula on the torus
    return shift(a, 2, -2)


# ----------------------------------------------------------------------------------------------------------
def part_breuer():
    print("[0] D2 against Breuer's Figure 5 (five 3 x 3 arrays typed in from p. 11 of the paper)")
    fig5 = [
        [[2, 3, 5], [5, 2, 3], [3, 5, 2]],
        [[4, 1, 5], [5, 4, 1], [1, 5, 4]],
        [[2, 7, 5], [5, 2, 7], [7, 5, 2]],
        [[8, 7, 1], [1, 8, 7], [7, 1, 8]],
        [[8, 5, 13], [13, 8, 5], [5, 13, 8]],
    ]

    def run(f):
        for k in range(4):
            ck(f(fig5[k]) == fig5[k + 1], f"Figure 5, arrow {k + 1}")

    run(d2)
    wrong_variant("D2 without the absolute value does not give Breuer's Figure 5", lambda: run(d2_no_abs))
    wrong_variant("Breuer's D1 in place of D2 does not give Figure 5", lambda: run(d1_breuer))


def part_facts():
    print("[F1-F3, Lemma A] simple facts")
    rng = random.Random(11)
    # F1, F2 exhaustively on 0/1 arrays of sizes up to 3 x 3 and on entries -1..1 for up to 2 x 3
    cases = [(n1, n2, (0, 1)) for n1 in range(1, 4) for n2 in range(1, 4)] + [(n1, n2, (-1, 0, 1)) for n1 in (1, 2) for n2 in (1, 2, 3)]
    for n1, n2, vals in cases:
        for a in all_arrays(n1, n2, vals):
            b = d2(a)
            ck(all(x >= 0 for r in b for x in r), "F1 non-negative")
            ck(d2(transpose(a)) == transpose(b), "F2 transpose")
            for r in range(n1):
                for s in range(n2):
                    ck(d2(shift(a, r, s)) == shift(b, r, s), "F2 shift")
            for c in (0, 1, 2, 3, 4):
                ck(d2(scale(c, a)) == scale(c, b), "F2 scaling")
    for _ in range(1500):
        n1, n2 = rng.randint(1, 7), rng.randint(1, 7)
        a = random_array(rng, n1, n2, -40, 40)
        b = d2(a)
        ck(d2(transpose(a)) == transpose(b), "F2 transpose, random")
        r, s, c = rng.randint(-9, 9), rng.randint(-9, 9), rng.randint(0, 12)
        ck(d2(shift(a, r, s)) == shift(b, r, s), "F2 shift, random")
        ck(d2(scale(c, a)) == scale(c, b), "F2 scaling, random")

    # F3: D2 mod 2 is multiplication by (1 + X^-1)(1 + Y^-1) in F2[X, Y]/(X^n1 - 1, Y^n2 - 1)
    def f3(sign, sizes, trials):
        def product_with_L(a, n1, n2):
            # multiply sum a_ij X^i Y^j by (1 + X^sign)(1 + Y^sign), exponents reduced mod n1, n2, coefficients mod 2
            out = zeros(n1, n2)
            for i in range(n1):
                for j in range(n2):
                    if a[i][j] % 2:
                        for di in (0, sign):
                            for dj in (0, sign):
                                out[(i + di) % n1][(j + dj) % n2] ^= 1
            return out

        for n1, n2 in sizes:
            for a in all_arrays(n1, n2, (0, 1)):
                ck([[x % 2 for x in r] for r in d2(a)] == product_with_L(a, n1, n2), f"F3 product {n1} x {n2}")
        r3 = random.Random(12)
        for _ in range(trials):
            n1, n2 = r3.randint(1, 8), r3.randint(1, 8)
            a = random_array(r3, n1, n2, -30, 30)
            b = [[x % 2 for x in r] for r in d2(a)]
            ck(b == product_with_L(a, n1, n2), "F3 product, random integers")
            ck(b == [[x % 2 for x in r] for r in d2([[x % 2 for x in r] for r in a])], "F3 depends only on a mod 2")
            ck(pack(d2(a)) == step2(pack(a), n2), "bit-mask model of D2 mod 2 agrees with D2")

    f3(-1, [(n1, n2) for n1 in range(1, 5) for n2 in range(1, 5) if n1 * n2 <= 12], 2000)
    wrong_variant("(F3) with L = (1 + X)(1 + Y) in place of (1 + X^-1)(1 + Y^-1)", lambda: f3(1, [(3, 3), (3, 4)], 50))

    # Lemma A
    def lemma_a(offset):
        for n1 in range(1, 4):
            for n2 in range(1, 4):
                for a in all_arrays(n1, n2, (0, 1)):
                    da = d2(a)
                    for k in (1, 2, 3):
                        for l in (1, 2, 3):
                            big1, big2 = k * n1 + offset, l * n2
                            e = [[a[i % n1][j % n2] for j in range(big2)] for i in range(big1)]
                            ck(d2(e) == [[da[i % n1][j % n2] for j in range(big2)] for i in range(big1)], f"Lemma A {n1} x {n2}, k {k}, l {l}")
        r4 = random.Random(13)
        for _ in range(800):
            n1, n2, k, l = r4.randint(1, 6), r4.randint(1, 6), r4.randint(1, 4), r4.randint(1, 4)
            a = random_array(r4, n1, n2, -25, 25)
            big1, big2 = k * n1 + offset, l * n2
            e = [[a[i % n1][j % n2] for j in range(big2)] for i in range(big1)]
            ea, eda = e, a
            for _ in range(3):
                ea, eda = d2(ea), d2(eda)
                ck(ea == [[eda[i % n1][j % n2] for j in range(big2)] for i in range(big1)], "Lemma A, random, three steps")
                ck(set(x for r in ea for x in r) == set(x for r in eda for x in r), "Lemma A: E keeps the set of entries")

    lemma_a(0)
    wrong_variant("Lemma A with a number of rows that is not a multiple of n1", lambda: lemma_a(1))


def part_lemma1():
    print("[Lemma 1] min(n1, n2) <= 2: D2^2 = 0, and D2(a) has equal columns when n2 = 2")

    def run(side_limit):
        plans = []
        for n in range(1, 7):
            plans.append((1, n, (-2, -1, 0, 1, 2)))
            plans.append((n, 1, (-2, -1, 0, 1, 2)))
        plans += [(2, 2, (-3, -2, -1, 0, 1, 2, 3)), (2, 3, (-2, -1, 0, 1, 2, 3)), (3, 2, (-2, -1, 0, 1, 2, 3)), (2, 4, (-1, 0, 1, 2)), (4, 2, (-1, 0, 1, 2))]
        plans += [(2, n, (0, 1)) for n in range(5, 9)] + [(n, 2, (0, 1)) for n in range(5, 9)]
        plans += [(1, n, (0, 1)) for n in range(7, 15)] + [(n, 1, (0, 1)) for n in range(7, 15)]
        if side_limit == 3:
            plans = [(3, 3, (0, 1)), (3, 4, (0, 1))]
        count = 0
        for n1, n2, vals in plans:
            for a in all_arrays(n1, n2, vals):
                b = d2(a)
                count += 1
                if n2 == 1 or n1 == 1:
                    ck(zero(b), f"side 1: D2(a) = 0 on {n1} x {n2}")
                if n2 == 2:
                    ck(all(r[0] == r[1] for r in b), "n2 = 2: equal columns of D2(a)")
                if n1 == 2:
                    ck(b[0] == b[1], "n1 = 2: equal rows of D2(a)")
                ck(zero(d2(b)), f"D2^2 = 0 on {n1} x {n2}")
        rng = random.Random(21)
        for _ in range(3000):
            short, long_ = rng.randint(1, side_limit), rng.randint(1, 12)
            n1, n2 = (short, long_) if rng.randint(0, 1) else (long_, short)
            a = random_array(rng, n1, n2, -10 ** 6, 10 ** 6)
            ck(zero(d2(d2(a))), f"D2^2 = 0 on random {n1} x {n2}")
        return count

    n = run(2)
    print(f"  {n} arrays by exhaustion (entries from small sets, sizes 1 x n, n x 1, 2 x n, n x 2), 3000 random")
    wrong_variant("Lemma 1 with a shortest side 3", lambda: run(3))


def part_lemma2_3():
    print("[Lemma 2, Lemma 3] the single 1 mod 2; L^n1 = 0 for n1 a power of 2")
    # Lemma 2, sizes 3..12, full orbit mod 2 until the state repeats
    orbit_info = {}

    def lemma2_full(sizes):
        for n1, n2 in sizes:
            state = pack(single_one(n1, n2))
            seen = {}
            m = 0
            while state not in seen:
                seen[state] = m
                ck(any(state), f"Lemma 2: single 1 on {n1} x {n2} is all even after {m} steps")
                if not any(state):
                    break
                state = step2(state, n2)
                m += 1
            if state in seen:
                orbit_info[(n1, n2)] = (seen[state], m - seen[state])

    good = [(n1, n2) for n1 in range(3, 13) for n2 in range(3, 13) if not is_pow2(n1) and not is_pow2(n2)]
    lemma2_full(good)
    print(f"  Lemma 2: {len(good)} sizes 3..12 with neither side a power of 2: orbit mod 2 followed to its repeat, never all even")
    print("  (pre-period, period) of the single 1 mod 2: " + ", ".join(f"{a}x{b}:{orbit_info[(a, b)]}" for a, b in good if a <= b))
    wrong_variant("Lemma 2 without its hypothesis (sizes 4 x 3, 3 x 8, 4 x 4)", lambda: lemma2_full([(4, 3), (3, 8), (4, 4)]))

    # Lemma 2 in whole numbers, without the mod 2 model: 60 integer steps from the single 1
    for n1, n2 in good:
        if n1 <= 7 and n2 <= 7:
            a = single_one(n1, n2)
            s = pack(a)
            for m in range(60):
                ck(any(x % 2 for r in a for x in r), f"Lemma 2 in integers, {n1} x {n2}, step {m}")
                ck(pack(a) == s, "integer orbit agrees mod 2 with the bit-mask orbit")
                a, s = d2(a), step2(s, n2)

    # Lemma 2 for sizes up to 24 by a linear-algebra criterion: L acts on a space of dimension n1 n2, so L is
    # nilpotent iff L^(n1 n2) = 0; L^m (single 1) is the m-th iterate mod 2.  Non-zero at m = n1 n2 means never zero.
    never, always = 0, 0
    for n1 in range(1, 25):
        for n2 in range(1, 25):
            state = pack(single_one(n1, n2))
            for _ in range(n1 * n2):
                state = step2(state, n2)
            nonzero = any(state)
            ck(nonzero == (not is_pow2(n1) and not is_pow2(n2)), f"single 1 mod 2 survives n1 n2 steps iff neither side is a power of 2: {n1} x {n2}")
            never += nonzero
            always += not nonzero
    print(f"  sizes 1..24 x 1..24: single 1 non-zero mod 2 after n1*n2 steps (so for ever) on {never} sizes, zero on {always}; matches 'neither side a power of 2' on all")

    # Lemma 3
    def lemma3(row_sizes, exhaustive):
        for n1, n2 in exhaustive:
            for a in all_arrays(n1, n2, (0, 1)):
                ck(all(x % 2 == 0 for r in power(d2, n1, a) for x in r), f"Lemma 3 on 0/1 array {n1} x {n2}")
        rng = random.Random(31)
        for _ in range(1200):
            n1, n2 = rng.choice(row_sizes), rng.randint(1, 9)
            a = random_array(rng, n1, n2, -60, 60)
            ck(all(x % 2 == 0 for r in power(d2, n1, a) for x in r), f"Lemma 3 on random {n1} x {n2}")
        for n1 in row_sizes:
            for n2 in range(1, 25):
                state = pack(single_one(n1, n2))
                for _ in range(n1):
                    state = step2(state, n2)
                ck(not any(state), f"L^n1 = 0 for {n1} x {n2}")

    ex = [(1, n) for n in range(1, 11)] + [(2, n) for n in range(1, 7)] + [(4, 1), (4, 2), (4, 3), (4, 4), (8, 1), (8, 2)]
    lemma3([1, 2, 4, 8, 16], ex)
    for n1 in (32, 64):
        for n2 in range(1, 25):
            state = pack(single_one(n1, n2))
            for _ in range(n1):
                state = step2(state, n2)
            ck(not any(state), f"L^n1 = 0 for {n1} x {n2}")
    print("  Lemma 3: all 0/1 arrays of 1 x n (n <= 10), 2 x n (n <= 6), 4 x n (n <= 4), 8 x 1, 8 x 2; 1200 random; L^n1 = 0 for n1 = 1, 2, 4, ..., 64 and n2 <= 24")
    wrong_variant("Lemma 3 with n1 = 3 or 6 (not powers of 2)", lambda: lemma3([3, 6], [(3, 3)]))


def descent(a, rounds, tag):
    """The descent of Theorem 2 as an explicit procedure, for n1 = len(a) a power of 2.

    a_0 = a and a_(r+1) = D2^n1(a_r) / 2.  Checked at each round: D2^n1(a_r) has only even entries (Lemma 3);
    D2(z / 2) = D2(z) / 2 for z = D2^n1(a_r) (the step taken from (F2)); the true iterate D2^((r+1) n1)(a)
    equals 2^(r+1) a_(r+1); no non-zero array occurs twice among the iterates.  Returns ('vanishes', steps)
    or ('grows', largest entry after rounds * n1 steps), and in the second case the largest entry is at least 2^rounds.
    """
    n1 = len(a)
    u, ar = a, a
    seen = {key(a)}
    for r in range(rounds):
        z = power(d2, n1, ar)
        for _ in range(n1):
            u = d2(u)
            k = key(u)
            if not zero(u):
                ck(k not in seen, f"{tag}: a non-zero array repeats")
            seen.add(k)
        if not ck(all(x % 2 == 0 for row in z for x in row), f"{tag}: D2^n1 has an odd entry"):
            return ("odd", r)
        h = [[x // 2 for x in row] for row in z]
        ck(scale(2, d2(h)) == d2(z), f"{tag}: D2(z/2) = D2(z)/2")
        ck(u == scale(2 ** (r + 1), h), f"{tag}: D2^((r+1) n1)(a) = 2^(r+1) a_(r+1)")
        ar = h
        if zero(h):
            return ("vanishes", (r + 1) * n1)
    ck(maxi(u) >= 2 ** rounds, f"{tag}: non-zero after {rounds} rounds but largest entry below 2^{rounds}")
    return ("grows", maxi(u))


def part_theorem2():
    print("[Theorem 2] the descent, followed step by step")
    tally = {}

    def record(size, outcome):
        t = tally.setdefault(size, [0, 0, 0])
        t[0 if outcome[0] == "vanishes" else 1 if outcome[0] == "grows" else 2] += 1

    # all 0/1 arrays
    # every size with n1 * n2 <= 12 and a side that is a power of 2 (through the transposition when n1 is not one)
    for n1 in range(1, 13):
        for n2 in range(1, 13):
            if n1 * n2 > 12 or not (is_pow2(n1) or is_pow2(n2)):
                continue
            for a in all_arrays(n1, n2, (0, 1)):
                if is_pow2(n1):
                    out = descent(a, 6, f"{n1} x {n2}")
                else:
                    out = descent(transpose(a), 6, f"{n1} x {n2} transposed")
                record(("sizes with n1*n2 <= 12 and a power-of-2 side", "", "all 0/1"), out)
    for n1, n2, rounds in [(4, 4, 6)]:
        for a in all_arrays(n1, n2, (0, 1)):
            record((n1, n2, "all 0/1"), descent(a, rounds, f"{n1} x {n2}"))
    for n1, n2, vals in [(4, 3, (0, 1, 2)), (2, 4, (0, 1, 2, 3)), (4, 2, (0, 1, 2, 3))]:
        for a in all_arrays(n1, n2, vals):
            record((n1, n2, f"all arrays with entries in {vals}"), descent(a, 6, f"{n1} x {n2}"))
    # 3 x 4 through the transposition the proof uses
    for a in all_arrays(3, 4, (0, 1)):
        t = transpose(a)
        ck(transpose(d2(a)) == d2(t), "transposition before the descent")
        record((3, 4, "all 0/1, transposed"), descent(t, 8, "3 x 4 transposed"))
    rng = random.Random(41)
    for n1, n2, trials, rounds in [(4, 3, 1500, 10), (4, 4, 1500, 10), (4, 5, 1500, 10), (4, 6, 1000, 10), (4, 7, 600, 10), (8, 3, 500, 6), (8, 5, 300, 6), (2, 9, 300, 6), (16, 3, 60, 4)]:
        for _ in range(trials):
            record((n1, n2, "random -9..9"), descent(random_array(rng, n1, n2, -9, 9), rounds, f"{n1} x {n2} random"))
    for size, (v, g, o) in tally.items():
        print(f"  {size[0]} x {size[1]} ({size[2]}): {v} vanish, {g} non-zero after all rounds with every entry divisible by 2^rounds, {o} odd")
    # the explicit unbounded arrays follow the same descent
    for n in (4, 5, 6, 7):
        out = descent(proj_sum(P, 4, n), 8, f"P_{n}")
        ck(out[0] == "grows", f"P_{n} grows under the descent")
    ck(descent(A43, 9, "A")[0] == "grows", "the 4 x 3 array A grows under the descent")

    # the descent word for word on a real cycle: 3 x 5 has non-zero cycles; 8 * (cycle) is a cycle with even entries
    rng = random.Random(42)
    cycle = None
    while cycle is None:
        a = random_array(rng, 3, 5, 0, 3)
        seen, seq = {}, []
        for m in range(6000):
            k = key(a)
            if k in seen:
                cycle = seq[seen[k]:]
                break
            seen[k] = m
            seq.append(a)
            a = d2(a)
        if cycle is not None and zero(cycle[0]):
            cycle = None
    p = len(cycle)
    g = 0
    for z in cycle:
        for row in z:
            for x in row:
                g = gcd(g, x)
    v2 = 0
    while g % (2 ** (v2 + 1)) == 0:
        v2 += 1
    big = [scale(8, z) for z in cycle]
    halvings = 0
    current = big
    while True:
        ck(all(d2(current[t]) == current[(t + 1) % p] for t in range(p)), "3 x 5: the arrays form a cycle")
        ck(not any(zero(z) for z in current), "3 x 5: no zero array in the cycle")
        if any(x % 2 for z in current for row in z for x in row):
            break
        m_before = max(maxi(z) for z in current)
        halved = [[[x // 2 for x in row] for row in z] for z in current]
        for t in range(p):
            ck(scale(2, d2(halved[t])) == d2(current[t]), "3 x 5: D2(z/2) = D2(z)/2")
        ck(2 * max(maxi(z) for z in halved) == m_before, "3 x 5: the largest entry halves")
        current = halved
        halvings += 1
    ck(halvings == 3 + v2, "3 x 5: the descent stops after exactly 3 + v2(gcd) halvings")
    # at the stop, z_t = D2^3(z_(t-3)) has an odd entry: the conclusion of Lemma 3 fails for n1 = 3, as it may
    odd_images = sum(1 for t in range(p) if any(x % 2 for row in power(d2, 3, current[t]) for x in row))
    ck(odd_images > 0, "3 x 5: some D2^3(z) in the reduced cycle has an odd entry")
    print(f"  3 x 5 cycle of period {p}, largest entry {max(maxi(z) for z in cycle)}, gcd {g}: 8 * cycle halves {halvings} times, then {odd_images} of {p} arrays D2^3(z) have an odd entry")

    def on_3x5():
        r5 = random.Random(43)
        for _ in range(40):
            start = power(d2, 400, random_array(r5, 3, 5, 0, 3))
            descent(start, 4, "3 x 5")

    wrong_variant("Theorem 2 / the descent on 3 x 5 (no side a power of 2)", on_3x5)


def part_lemma4():
    print("[Lemma 4] the cylinder pattern P")
    lo, hi = -14, 14

    def run(pattern, col_move, factor, windows, verbose):
        cur = dict(pattern)
        for k in range(4):
            win = cyl_window(cur)
            ck(win == windows[k], f"window of D2^{k}(P) is {win}, stated {windows[k]}")
            if verbose:
                print(f"    D2^{k}(P): columns {win[0]}..{win[1]} (width {win[1] - win[0] + 1})")
                for i in range(4):
                    print("      row " + str(i) + ": " + " ".join(str(cur.get((i, j), 0)).rjust(2) for j in range(-4, 3)) + "   (columns -4..2)")
            nxt = d2_cyl(cur, 4, lo, hi)
            # the support statement of the proof of Lemma 4, checked on a range that is wider than needed
            ck(all(win[0] - 1 <= j <= win[1] for (_, j) in nxt), "D2(B) is zero outside l-1..h")
            cur = nxt
        target = {((i + 2) % 4, j + col_move): factor * v for (i, j), v in pattern.items()}
        ck(cur == target, "D2^4(P) = 4 S(P) on the cylinder")
        if verbose:
            win = cyl_window(cur)
            print(f"    D2^4(P): columns {win[0]}..{win[1]}")
            for i in range(4):
                print("      row " + str(i) + ": " + " ".join(str(cur.get((i, j), 0)).rjust(2) for j in range(-4, 3)) + "   (columns -4..2)")
        return cur

    run(P, -2, 4, WINDOWS, True)
    ck([b - a + 1 for a, b in WINDOWS] == [4, 5, 4, 5], "widths 4, 5, 4, 5")
    # D2^(4k)(P) = 4^k S^k(P) on the cylinder, by plain iteration
    cur = dict(P)
    for k in range(1, 6):
        for _ in range(4):
            cur = d2_cyl(cur, 4, -40, 40)
        ck(cur == {((i + 2 * k) % 4, j - 2 * k): 4 ** k * v for (i, j), v in P.items()}, f"D2^{4 * k}(P) = 4^{k} S^{k}(P) on the cylinder")
    wrong_variant("Lemma 4 with the columns moved by +2 in place of -2", lambda: run(P, 2, 4, WINDOWS, False))
    wrong_variant("Lemma 4 with the factor 2 in place of 4", lambda: run(P, -2, 2, WINDOWS, False))
    changed = dict(P)
    changed[(2, 1)] = 1
    wrong_variant("Lemma 4 with one entry of P changed (row 2, column 1: 2 -> 1)", lambda: run(changed, -2, 4, WINDOWS, False))
    wrong_variant("Lemma 4 with the window of D2^2(P) stated as -2..2", lambda: run(P, -2, 4, [(-1, 2), (-2, 2), (-2, 2), (-3, 1)], False))


def part_lemma5():
    print("[Lemma 5] projection, by exhaustion on small cylinder arrays")
    stats = {"n=w+1": 0, "n>w+1": 0}

    def one(cells, rows, l, w, n):
        db = d2_cyl(cells, rows, l - 4, l + w + 3)
        ck(all(l - 1 <= j <= l + w - 1 for (_, j) in db), "D2(B) is zero outside l-1..l+w-1")
        if n >= w + 1:
            left = proj_window(cells, rows, n, l, w)          # pi_n(B) as Lemma 5 defines it
            right = proj_window(db, rows, n, l - 1, w + 1)    # pi_n(D2(B)) 'defined in the same way' on l-1..l+w-1
            ck(left == proj_sum(cells, rows, n), "pi_n(B) by the window equals the sum over residue classes")
            ck(right == proj_sum(db, rows, n), "pi_n(D2(B)) by the window equals the sum over residue classes")
        else:
            left, right = proj_sum(cells, rows, n), proj_sum(db, rows, n)
        ck(d2(left) == right, f"D2(pi_n(B)) = pi_n(D2(B)), rows {rows}, l {l}, w {w}, n {n}")
        # S and pi_n commute (used in Lemma 6), for the shift by rows +2 and columns -2
        ck(proj_sum(shift_cyl(cells, rows, 2, -2), rows, n) == shift(proj_sum(cells, rows, n), 2, -2), "pi_n(S B) = S pi_n(B)")

    def run(extra):  # extra = offsets of n above w; Lemma 5 needs n >= w + 1
        for rows, w, vals in [(1, 1, (0, 1, 2, -1)), (1, 2, (0, 1, 2, -1)), (1, 3, (0, 1, 2, -1)), (1, 4, (0, 1, 2)), (2, 1, (0, 1, 2, -1)), (2, 2, (0, 1, 2, -1)), (2, 3, (0, 1, 2)), (2, 4, (0, 1)), (3, 1, (0, 1, 2, -1)), (3, 2, (0, 1, 2)), (3, 3, (0, 1)), (4, 1, (0, 1, 2)), (4, 2, (0, 1, 2)), (4, 3, (0, 1)), (5, 2, (0, 1))]:
            for t in itertools.product(vals, repeat=rows * w):
                for l in (-3, 0):
                    cells = {(i, l + c): t[i * w + c] for i in range(rows) for c in range(w) if t[i * w + c]}
                    for e in extra:
                        n = w + e
                        if n < 1:
                            continue
                        one(cells, rows, l, w, n)
                        if e == 1:
                            stats["n=w+1"] += 1
                        elif e > 1:
                            stats["n>w+1"] += 1
        rng = random.Random(51)
        for _ in range(4000):
            rows, w, l = rng.randint(1, 6), rng.randint(1, 8), rng.randint(-9, 9)
            cells = {}
            for i in range(rows):
                for c in range(w):
                    v = rng.randint(-7, 7)
                    if v and rng.randint(0, 3):
                        cells[(i, l + c)] = v
            for e in extra:
                if w + e >= 1:
                    one(cells, rows, l, w, w + e)

    run((1, 2, 3, 5))
    print(f"  exhaustive cases: {stats['n=w+1']} with n = w + 1, {stats['n>w+1']} with n > w + 1 (rows 1..5, widths 1..4, entries from small sets); 4000 random arrays for each n")
    wrong_variant("Lemma 5 with n = w", lambda: run((0,)))
    wrong_variant("Lemma 5 with n = w - 1", lambda: run((-1,)))


def part_lemma6_7():
    print("[Lemma 6] P_n on the torus, n = 4..200, computed directly; and through Lemma 5 for n >= 6")
    cyl_iter = [dict(P)]
    for _ in range(4):
        cyl_iter.append(d2_cyl(cyl_iter[-1], 4, -14, 14))

    def run(n_values, col_move, factor, verbose):
        for n in n_values:
            pn = proj_window(P, 4, n, -1, 4)          # pi_n(P) by the wording of Lemma 5 (n >= 4 gives distinct residues)
            ck(pn == proj_sum(P, 4, n), f"P_{n} by the window equals the wrapped pattern")
            ck(all(x >= 0 for r in pn for x in r) and not zero(pn), f"P_{n} non-negative and not zero")
            it = [pn]
            for _ in range(4):
                it.append(d2(it[-1]))
            ck(it[4] == scale(factor, shift(pn, 2, col_move)), f"D2^4(P_{n}) = 4 S(P_{n}) directly on the torus")
            ck(proj_sum(S_cyl(P), 4, n) == S_torus(pn), f"pi_{n}(S(P)) = S(pi_{n}(P))")
            ck(cyl_window(S_cyl(P)) == (-3, 0), "the window of S(P) is that of P moved by -2")
            ck(proj_window(S_cyl(P), 4, n, -3, 4) == S_torus(pn), f"pi_{n}(S(P)) = S(pi_{n}(P)), window form")
            ck(proj_sum(scale_cyl(4, S_cyl(P)), 4, n) == scale(4, S_torus(pn)), f"pi_{n}(4 S(P)) = 4 S(P_{n})")
            chain = [proj_sum(cyl_iter[k], 4, n) == it[k] for k in range(5)]
            if n >= 6:
                ck(all(chain), f"n = {n}: pi_n(D2^k(P)) = D2^k(P_n) for k = 0..4 (Lemma 5 four times)")
                for k in range(1, 5):
                    lo_k = WINDOWS[k - 1][0] - 1  # window that Lemma 5 gives for D2^k(P): one column more on the left
                    hi_k = WINDOWS[k - 1][1]
                    ck(proj_window(cyl_iter[k], 4, n, lo_k, hi_k - lo_k + 1) == it[k], f"n = {n}, k = {k}: window form of pi_n")
            elif verbose:
                print(f"    n = {n}: direct computation on the torus (Lemma 5 does not cover all four steps here; "
                      f"pi_n(D2^k(P)) = D2^k(P_n) holds for k = {[k for k in range(5) if chain[k]]}, fails for k = {[k for k in range(5) if not chain[k]]})")
                for k in range(5):
                    print(f"      D2^{k}(P_{n}):")
                    show(it[k], "        ")
                print(f"      4 S(P_{n}):")
                show(scale(4, S_torus(pn)), "        ")

    def scale_cyl(c, cells):
        return {k: c * v for k, v in cells.items()}

    run(range(4, 201), -2, 4, True)
    for n in range(4, 17):
        pn = proj_sum(P, 4, n)
        cur = pn
        for k in range(1, 6):
            cur = power(d2, 4, cur)
            ck(cur == scale(4 ** k, shift(pn, 2 * k, -2 * k)), f"D2^{4 * k}(P_{n}) = 4^{k} S^{k}(P_{n})")
            ck(maxi(cur) == 4 ** k * maxi(pn), "largest entry is 4^k times that of P_n")
    wrong_variant("Lemma 6 with S moving columns by +2", lambda: run(range(4, 30), 2, 4, False))
    wrong_variant("Lemma 6 with the factor 2", lambda: run(range(4, 30), -2, 2, False))

    def n3():
        p3 = proj_sum(P, 4, 3)
        ck(power(d2, 4, p3) == scale(4, shift(p3, 2, -2)), "D2^4 = 4 S for P wrapped onto 3 columns")

    wrong_variant("Lemma 6 extended to n = 3 (P wrapped onto 3 columns, where it overlaps)", n3)

    print("[Lemma 7] the 4 x 3 array A")

    def lemma7(a, factor, verbose):
        it = [a]
        for _ in range(3):
            it.append(d2(it[-1]))
        if verbose:
            for k in range(4):
                print(f"    D2^{k}(A):")
                show(it[k])
        ck(it[3] == scale(factor, a), "D2^3(A) = 2 A")
        cur = a
        for k in range(1, 9):
            cur = power(d2, 3, cur)
            ck(cur == scale(factor ** k, a), f"D2^{3 * k}(A) = 2^{k} A")

    lemma7(A43, 2, True)
    wrong_variant("Lemma 7 with the factor 3", lambda: lemma7(A43, 3, False))
    a_bad = [list(r) for r in A43]
    a_bad[3][2] = 2
    wrong_variant("Lemma 7 with one entry of A changed (last entry 1 -> 2)", lambda: lemma7(a_bad, 2, False))


def witness(n1, n2):
    """The unbounded start that the proofs of Theorem 3 and Theorem 1 name, with its identity (steps, factor, shift)."""
    if n1 % 4 == 0:
        if n2 >= 4:
            base, steps, factor, sh = proj_window(P, 4, n2, -1, 4), 4, 4, (2, -2)
        else:
            base, steps, factor, sh = A43, 3, 2, (0, 0)
        w = [[base[i % 4][j] for j in range(n2)] for i in range(n1)]  # Lemma A with k = n1 / 4, l = 1
        return w, steps, factor, sh
    wt, steps, factor, sh = witness(n2, n1)
    return transpose(wt), steps, factor, (sh[1], sh[0])


def part_theorems():
    print("[Theorem 3] the lifted arrays, every size 3..24 x 3..24 with 4 dividing a side")
    count = 0
    for n1 in range(3, 25):
        for n2 in range(3, 25):
            if n1 % 4 and n2 % 4:
                continue
            w, steps, factor, sh = witness(n1, n2)
            ck(len(w) == n1 and len(w[0]) == n2 and not zero(w) and all(x >= 0 for r in w for x in r), f"start on {n1} x {n2}")
            cur = w
            for k in range(1, 4):
                cur = power(d2, steps, cur)
                ck(cur == scale(factor ** k, shift(w, k * sh[0], k * sh[1])), f"{n1} x {n2}: D2^{steps * k}(W) = {factor}^{k} * shift^{k}(W)")
                ck(maxi(cur) == factor ** k * maxi(w), f"{n1} x {n2}: largest entry grows by {factor}^{k}")
            count += 1
    print(f"  {count} sizes: D2^s(W) = c * (a cyclic shift of W) with (s, c) = (4, 4) or (3, 2), three rounds each")

    print("[Theorem 1] every size 1..16 x 1..16")
    rng = random.Random(61)
    table = []
    for n1 in range(1, 17):
        line = []
        for n2 in range(1, 17):
            if min(n1, n2) <= 2:
                # always vanish: all 0/1 arrays when there are at most 2^14 of them, and random integer arrays
                if n1 * n2 <= 14:
                    for a in all_arrays(n1, n2, (0, 1)):
                        ck(zero(d2(d2(a))), f"{n1} x {n2}: a 0/1 array does not vanish in two steps")
                for _ in range(60):
                    ck(zero(d2(d2(random_array(rng, n1, n2, -99, 99)))), f"{n1} x {n2}: a random array does not vanish in two steps")
                line.append("V")
            elif not is_pow2(n1) and not is_pow2(n2):
                # the single 1 never vanishes: its orbit mod 2 never reaches zero (n1 n2 steps decide, see part Lemma 2)
                state = pack(single_one(n1, n2))
                ok = True
                for _ in range(n1 * n2):
                    ok = ok and any(state)
                    state = step2(state, n2)
                ck(ok and any(state), f"{n1} x {n2}: the single 1 vanishes mod 2")
                line.append("N")
            else:
                ck(n1 % 4 == 0 or n2 % 4 == 0, f"{n1} x {n2}: a power of 2 that is at least 3 is a multiple of 4")
                w, steps, factor, sh = witness(n1, n2)
                ck(power(d2, steps, w) == scale(factor, shift(w, sh[0], sh[1])) and not zero(w), f"{n1} x {n2}: the unbounded start")
                line.append("U")
        table.append(line)
    print("  V = all vanish (min side <= 2, checked on arrays), N = single 1 never vanishes (mod 2), U = explicit start with D2^s(W) = c shift(W), c >= 2")
    print("      n2: " + " ".join(str(n).rjust(2) for n in range(1, 17)))
    for n1, line in enumerate(table, start=1):
        print(f"  n1={n1:2d}: " + " ".join(x.rjust(2) for x in line))
    for n1, line in enumerate(table, start=1):
        for n2, x in enumerate(line, start=1):
            ck((x == "V") == (min(n1, n2) <= 2), "table agrees with 'vanish iff min(n1, n2) <= 2'")

    # cycles shown
    print("  3 x 3, single 1: the cycle mod 2 (pre-period 0 or more, then period):")
    state, seen, seq = pack(single_one(3, 3)), {}, []
    while state not in seen:
        seen[state] = len(seq)
        seq.append(state)
        state = step2(state, 3)
    pre = seen[state]
    print(f"    pre-period {pre}, period {len(seq) - pre}; states (rows as bits, column 0 first): " + " -> ".join("/".join("".join(str((r >> j) & 1) for j in range(3)) for r in s) for s in seq[pre:]))
    for n1, n2 in [(3, 3), (3, 5), (5, 5), (3, 6), (3, 7), (5, 7), (6, 6)]:
        a, seen, m, found = single_one(n1, n2), {}, 0, None
        while m <= 4000:
            k = key(a)
            if k in seen:
                found = (seen[k], m - seen[k])
                break
            seen[k] = m
            a = d2(a)
            m += 1
        if found:
            cyc = power(d2, found[0], single_one(n1, n2))
            ck(power(d2, found[1], cyc) == cyc and not zero(cyc), f"{n1} x {n2}: integer cycle of the single 1")
            print(f"    {n1} x {n2}, single 1 in whole numbers: non-zero cycle, pre-period {found[0]}, period {found[1]}, largest entry {maxi(cyc)}")
        else:
            print(f"    {n1} x {n2}, single 1 in whole numbers: no repeat in 4000 steps, largest entry then has {len(str(maxi(a)))} digits (not decided here; mod 2 it never vanishes)")
    for n1, n2 in [(4, 3), (4, 4), (3, 4), (8, 3)]:
        w, steps, factor, sh = witness(n1, n2)
        print(f"    {n1} x {n2}: start W below; D2^{steps}(W) = {factor} * W shifted by rows {sh[0]:+d}, columns {sh[1]:+d}; the cycle up to this factor:")
        cur = w
        for k in range(steps + 1):
            print(f"      D2^{k}(W):")
            show(cur, "        ")
            cur = d2(cur)

    def wrong_classification():
        # 'all sequences vanish when n1 or n2 equals 4' (the suggestion in the source), tested on the starts above
        for n in range(3, 13):
            w, steps, factor, sh = witness(4, n)
            cur = w
            for _ in range(200):
                cur = d2(cur)
            ck(zero(cur), f"4 x {n}: the start vanishes within 200 steps")

    wrong_variant("'all D2-sequences vanish when a side equals 4' on the explicit 4 x n starts, n = 3..12", wrong_classification)

    # how rare the non-vanishing starts are among 0/1 arrays on 4 x 4 (information; decided by Theorem 2's descent)
    grow = 0
    first = None
    for a in all_arrays(4, 4, (0, 1)):
        cur = power(d2, 8, a)
        if not zero(cur):
            cur = power(d2, 16, cur)
            if not zero(cur):
                grow += 1
                first = first or a
    print(f"  4 x 4: {grow} of 65536 0/1 arrays are non-zero after 24 steps (each then has all entries divisible by 2^6)")
    if first:
        print("    first such array:")
        show(first, "      ")


def part_record():
    print("[record] problems/ducci_two_dimensional_vanishing/result.json, read as data")
    path = Path("problems/ducci_two_dimensional_vanishing/result.json")
    if not ck(path.is_file(), "result.json not found (run from the repository root)"):
        return

    def no_float(text):
        raise ValueError("float in record: " + text)

    rec = json.loads(path.read_text(encoding="utf-8"), parse_float=no_float, parse_constant=no_float)
    ck({(i, j): v for i, j, v in rec["pattern"]} == P and len(rec["pattern"]) == len(P), "recorded pattern is the P of PROOF.md")
    ck(rec["three"]["array"] == A43 and rec["three"]["steps"] == 3 and rec["three"]["factor"] == 2, "recorded 4 x 3 array is the A of Lemma 7")
    ck([tuple(w) for w in rec["windows"]] == WINDOWS, "recorded windows are those of Lemma 4")
    ck((rec["steps"], rec["factor"], rec["row_shift"], rec["col_shift"]) == (4, 4, 2, -2), "steps 4, factor 4, rows +2, columns -2")
    ck((rec["n_from"], rec["n_to"]) == (4, 120), "n from 4 to 120")
    ck(len(rec["short"]) == 12, "12 recorded arrays with a short side")
    for a in rec["short"]:
        ck(min(len(a), len(a[0])) <= 2 and zero(d2(d2(a))), "recorded short array vanishes in two steps")
    print(f"  pattern, windows, 4 x 3 array and {len(rec['short'])} short arrays agree with PROOF.md and vanish as stated")


def main() -> int:
    t0 = time.perf_counter_ns()
    for part in (part_breuer, part_facts, part_lemma1, part_lemma2_3, part_theorem2, part_lemma4, part_lemma5, part_lemma6_7, part_theorems, part_record):
        t1 = time.perf_counter_ns()
        part()
        print(f"  ... {(time.perf_counter_ns() - t1) // 10 ** 6} ms, checks so far {CHECKS}, failures so far {FAILS}")
    ms = (time.perf_counter_ns() - t0) // 10 ** 6
    print(f"wrong variants noticed: {len(NOTICED)} of {len(NOTICED) + len(MISSED)}")
    print(f"run time {ms} ms")
    print(f"TOTAL checks: {CHECKS}, failures: {FAILS}")
    return 1 if FAILS or MISSED else 0


if __name__ == "__main__":
    raise SystemExit(main())
