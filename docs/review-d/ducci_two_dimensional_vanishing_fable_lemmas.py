"""Lead reviewer's own check of problems/ducci_two_dimensional_vanishing/PROOF.md (account D, 2026-12-28).

Nothing is imported from the repository and no record is read. Whole numbers only. The pattern P, the array A
and the map D2 are typed here from the text of PROOF.md; the 3 x 3 arrays are those of Figure 5 of Breuer's paper.
Exit code 1 if a check fails or a wrong variant is not noticed.
"""

from __future__ import annotations

import random
import time
from itertools import product

checks = 0
failures: list[str] = []


def check(condition: bool, what: str) -> None:
    global checks
    checks += 1
    if not condition and len(failures) < 30:
        failures.append(what)


def d2(a: list[list[int]]) -> list[list[int]]:
    """The map on an n1 x n2 torus, from the definition."""
    n1, n2 = len(a), len(a[0])
    return [[abs(a[i][j] + a[(i + 1) % n1][(j + 1) % n2] - a[(i + 1) % n1][j] - a[i][(j + 1) % n2]) for j in range(n2)] for i in range(n1)]


def d2_cylinder(b: dict[tuple[int, int], int], rows: int) -> dict[tuple[int, int], int]:
    """The map on Z_rows x Z; b holds the non-zero entries."""
    out = {}
    for i in range(rows):
        for j in {j for (_, j) in b} | {j - 1 for (_, j) in b}:
            v = abs(b.get((i, j), 0) + b.get(((i + 1) % rows, j + 1), 0) - b.get(((i + 1) % rows, j), 0) - b.get((i, j + 1), 0))
            if v:
                out[(i, j)] = v
    return out


def project(b: dict[tuple[int, int], int], rows: int, n: int) -> list[list[int]]:
    """pi_n as the sum over the columns with the same residue (one term at most when the width is at most n)."""
    out = [[0] * n for _ in range(rows)]
    for (i, j), v in b.items():
        out[i][j % n] += v
    return out


def shift_cylinder(b: dict[tuple[int, int], int], rows: int) -> dict[tuple[int, int], int]:
    return {((i + 2) % rows, j - 2): v for (i, j), v in b.items()}  # (S B)_{i,j} = B_{i-2,j+2}


def shift_torus(a: list[list[int]]) -> list[list[int]]:
    n1, n2 = len(a), len(a[0])
    return [[a[(i - 2) % n1][(j + 2) % n2] for j in range(n2)] for i in range(n1)]


def times(c: int, a: list[list[int]]) -> list[list[int]]:
    return [[c * x for x in row] for row in a]


P = {(0, 0): 1, (0, 2): 1, (1, -1): 1, (1, 1): 1, (2, 0): 1, (2, 1): 2, (2, 2): 1, (3, -1): 1, (3, 0): 2, (3, 1): 1}
A = [[1, 2, 3], [1, 6, 5], [3, 2, 1], [5, 6, 1]]


def columns(b: dict[tuple[int, int], int]) -> tuple[int, int]:
    return min(j for _, j in b), max(j for _, j in b)


def main() -> int:
    start = time.time()
    rng = random.Random(20261228)

    # The map is Breuer's: his Figure 5.
    figure = [
        [[2, 3, 5], [5, 2, 3], [3, 5, 2]], [[4, 1, 5], [5, 4, 1], [1, 5, 4]], [[2, 7, 5], [5, 2, 7], [7, 5, 2]],
        [[8, 7, 1], [1, 8, 7], [7, 1, 8]], [[8, 5, 13], [13, 8, 5], [5, 13, 8]],
    ]
    for x, y in zip(figure, figure[1:]):
        check(d2(x) == y, "Figure 5 of the source")

    # Lemma 4
    orbit = [P]
    for _ in range(4):
        orbit.append(d2_cylinder(orbit[-1], 4))
    check([columns(b) for b in orbit[:4]] == [(-1, 2), (-2, 2), (-2, 1), (-3, 1)], "Lemma 4: the columns")
    check(orbit[4] == {k: 4 * v for k, v in shift_cylinder(P, 4).items()}, "Lemma 4: D2^4(P) = 4 S(P)")
    wrong = 0
    for key in P:  # each entry of P raised by one: the identity must fail
        q = dict(P)
        q[key] += 1
        b = q
        for _ in range(4):
            b = d2_cylinder(b, 4)
        wrong += b != {k: 4 * v for k, v in shift_cylinder(q, 4).items()}
    check(wrong == len(P), f"wrong variants of P noticed: {wrong} of {len(P)}")

    # Lemma 6, directly on the torus, n = 4, ..., 300; and the projection of each step
    for n in range(4, 301):
        a = project(P, 4, n)
        check(any(any(row) for row in a) and sum(map(sum, a)) == sum(P.values()), f"P_{n}")
        b = a
        for step in range(1, 5):
            b = d2(b)
            if n >= 6:
                check(b == project(orbit[step], 4, n), f"n = {n}: step {step} is the projection")
        check(b == times(4, shift_torus(a)), f"Lemma 6 at n = {n}")
        if n <= 40:
            for k in range(2, 6):
                for _ in range(4):
                    b = d2(b)
                target = a
                for _ in range(k):
                    target = shift_torus(target)
                check(b == times(4**k, target), f"D2^(4k)(P_{n}) for k = {k}")
    a = project(P, 4, 3)
    b = a
    for _ in range(4):
        b = d2(b)
    check(b != times(4, shift_torus(a)), "the wrong variant n = 3 of Lemma 6 is noticed")

    # Lemma 7
    b = A
    for k in range(1, 11):
        for _ in range(3):
            b = d2(b)
        check(b == times(2**k, A), f"Lemma 7: D2^(3k)(A), k = {k}")
    b = A
    for _ in range(3):
        b = d2(b)
    check(b != times(3, A), "the wrong variant D2^3(A) = 3 A is noticed")

    # Lemma 5: every cylinder array with entries 0, 1, 2 in a window of width w, rows r, at n = w + 1 and n = w + 2;
    # at n = w it must fail for some array
    for r, w in ((1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 2), (4, 2), (2, 4)):
        fails_at_w = 0
        cells = [(i, j) for i in range(r) for j in range(w)]
        for values in product(range(3), repeat=len(cells)):
            b = {c: v for c, v in zip(cells, values) if v}
            if not b:
                continue
            for n in (w + 1, w + 2):
                check(d2(project(b, r, n)) == project(d2_cylinder(b, r), r, n), f"Lemma 5: r = {r}, w = {w}, n = {n}")
            fails_at_w += d2(project(b, r, w)) != project(d2_cylinder(b, r), r, w)
        if r >= 2 and w >= 2:
            check(fails_at_w > 0, f"the wrong variant n = w of Lemma 5 is noticed for r = {r}, w = {w}")

    # Lemma 1 and (F2), (F3), Lemma A on small arrays
    for n1, n2 in ((1, 1), (1, 4), (2, 2), (2, 3), (3, 2), (2, 5), (6, 2), (7, 1)):
        for _ in range(400):
            a = [[rng.randint(-9, 9) for _ in range(n2)] for _ in range(n1)]
            check(not any(map(any, d2(d2(a)))), f"Lemma 1 on {n1} x {n2}")
    for n1, n2 in ((3, 3), (3, 4), (4, 5), (5, 3)):
        for _ in range(300):
            a = [[rng.randint(-9, 9) for _ in range(n2)] for _ in range(n1)]
            t = [list(col) for col in zip(*a)]
            check([list(col) for col in zip(*d2(a))] == d2(t), "(F2): transposition")
            check(d2(times(3, a)) == times(3, d2(a)), "(F2): a factor")
            check([[x % 2 for x in row] for row in d2(a)] == [[x % 2 for x in row] for row in d2([[x % 2 for x in row] for row in a])], "(F3)")
            big = [[a[i % n1][j % n2] for j in range(2 * n2)] for i in range(3 * n1)]
            check(d2(big) == [[d2(a)[i % n1][j % n2] for j in range(2 * n2)] for i in range(3 * n1)], "Lemma A")

    # Lemma 2 and Lemma 3 for all sizes up to 16 x 16. Mod 2 a row is a number with n2 binary digits, and
    # D2 mod 2 of the rows (a_i) is c_i + rot(c_i) with c_i = a_i + a_(i+1); this is tested against d2 first.
    def step_mod_2(rows: list[int], n2: int) -> list[int]:
        n1, full = len(rows), (1 << n2) - 1
        out = []
        for i in range(n1):
            c = rows[i] ^ rows[(i + 1) % n1]
            out.append(c ^ (((c >> 1) | (c << (n2 - 1))) & full))  # digit j of the result is c_j + c_(j+1)
        return out

    for n1, n2 in ((3, 4), (5, 6), (4, 7), (1, 3), (6, 1)):
        for _ in range(200):
            a = [[rng.randint(0, 1) for _ in range(n2)] for _ in range(n1)]
            packed = step_mod_2([sum(a[i][j] << j for j in range(n2)) for i in range(n1)], n2)
            check(packed == [sum((d2(a)[i][j] % 2) << j for j in range(n2)) for i in range(n1)], "the packed step mod 2")
    power = lambda n: n & (n - 1) == 0
    for n1 in range(1, 17):
        for n2 in range(1, 17):
            rows = [1] + [0] * (n1 - 1)
            seen = set()
            while any(rows) and tuple(rows) not in seen:
                seen.add(tuple(rows))
                rows = step_mod_2(rows, n2)
            if not power(n1) and not power(n2):
                check(any(rows), f"Lemma 2 on {n1} x {n2}")
            else:
                check(not any(rows), f"mod 2 the single 1 vanishes on {n1} x {n2}")
            if power(n1) and n1 * n2 <= 80:
                for _ in range(20):
                    b = [[rng.randint(0, 50) for _ in range(n2)] for _ in range(n1)]
                    for _ in range(n1):
                        b = d2(b)
                    check(all(x % 2 == 0 for row in b for x in row), f"Lemma 3 on {n1} x {n2}")

    # Theorem 2: from every 0/1 array of size 4 x 3 and 2 x 6, and random ones of other sizes with a side 4 or 8,
    # the sequence reaches 0 or passes 10^6 without a repeated array; on 3 x 5 a non-zero cycle is found
    def fate(a: list[list[int]]) -> str:
        seen = set()
        while True:
            key = tuple(map(tuple, a))
            if not any(map(any, a)):
                return "zero"
            if key in seen:
                return "cycle"
            if max(map(max, a)) > 10**6:
                return "large"
            seen.add(key)
            a = d2(a)

    tally = {"zero": 0, "large": 0, "cycle": 0}
    for n1, n2 in ((4, 3), (2, 6)):
        for values in product(range(2), repeat=n1 * n2):
            a = [list(values[i * n2:(i + 1) * n2]) for i in range(n1)]
            result = fate(a)
            tally[result] += 1
            check(result != "cycle", f"Theorem 2: a cycle on {n1} x {n2}")
    for n1, n2 in ((4, 4), (4, 5), (4, 6), (8, 3), (3, 8), (5, 4), (4, 7), (8, 5)):
        for _ in range(300):
            a = [[rng.randint(0, 9) for _ in range(n2)] for _ in range(n1)]
            result = fate(a)
            tally[result] += 1
            check(result != "cycle", f"Theorem 2: a cycle on {n1} x {n2}")
    cycles = sum(fate([[rng.randint(0, 3) for _ in range(5)] for _ in range(3)]) == "cycle" for _ in range(200))
    check(cycles > 0, "3 x 5: some sequence ends in a non-zero cycle")
    print(f"Theorem 2, sides 2, 4 and 8: {tally['zero']} sequences reach 0, {tally['large']} pass 10^6, {tally['cycle']} repeat a non-zero array")
    print(f"3 x 5: {cycles} of 200 random sequences end in a non-zero cycle")

    for line in failures:
        print("FAILED:", line)
    print(f"checks {checks}, failures {len(failures)}, {round(time.time() - start)} s")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
