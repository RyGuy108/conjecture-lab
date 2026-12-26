"""Test every displayed formula of PROOF.md against Stirling numbers computed from their definition. Not a proof.

    python3 check_lemmas.py

The numbers S(n, m) come from counting set partitions one by one (n <= 9) and from inclusion and exclusion over
surjections (n <= TOP), never from the recurrence, which is itself one of the statements tested. A failed statement is
printed and the exit code is 1.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from math import comb, factorial

TOP = 72
tests: Counter = Counter()
failures: Counter = Counter()


def test(ok: bool, name: str, *where: int) -> None:
    tests[name] += 1
    if not ok:
        failures[name] += 1
        if failures[name] < 4:
            print("FAIL", name, where)


def partitions(n: int) -> Counter:
    """Set partitions of {1..n}, listed as actual blocks and counted by number of blocks."""
    found: Counter = Counter()

    def place(x: int, blocks: list[list[int]]) -> None:
        if x > n:
            found[len(blocks)] += 1
            return
        for i in range(len(blocks)):
            blocks[i].append(x)
            place(x + 1, blocks)
            blocks[i].pop()
        blocks.append([x])
        place(x + 1, blocks)
        blocks.pop()

    place(1, [])
    return found


@cache
def S(n: int, m: int) -> int:
    """Surjections from n points onto m points, divided by m!."""
    if m < 0 or m > n:
        return 0
    onto = sum((-1) ** j * comb(m, j) * (m - j) ** n for j in range(m + 1))
    count, rest = divmod(onto, factorial(m))
    assert rest == 0
    return count


def H(d: int, k: int) -> int:
    return S(k + d, k) if k >= 1 else (0 if d >= 1 else 1)


def R(m: int, d: int) -> Q:
    return Q(S(m + d, m - 1), S(m + d, m))


def f(m: int, d: int) -> Q:
    return Q((m - 1) * (m**3 - d * (m * m - m - 1)), 2 * m * m * (d + 1))


def sides(n: int, m: int) -> tuple[int, int]:
    return (m - 1) ** 2 * (n - m) * S(n, m) ** 2, m * m * (n - m + 1) * S(n, m - 1) * S(n, m + 1)


def ratio(n: int, m: int) -> Q:
    """Sibuya's a_m, as printed."""
    return Q((m - 1) ** 2, n - m + 1) * Q(S(n, m), S(n, m - 1))


def main() -> int:
    for n in range(1, 10):
        listed = partitions(n)
        for m in range(1, n + 1):
            test(S(n, m) == listed[m], "S(n, m) counts set partitions", n, m)
    for n in range(1, TOP):
        test(S(n, n) == 1 and S(n, n - 1) == n * (n - 1) // 2, "S(n, n), S(n, n-1)", n)
        for m in range(1, n + 2):
            test(S(n + 1, m) == m * S(n, m) + S(n, m - 1), "(0) recurrence", n, m)
        for m in range(2, n + 1):
            test((m - 1) * S(n, m) * S(n + 1, m) >= (m + 1) * S(n + 1, m + 1) * S(n, m - 1), "(2) Lemma 1", n, m)
            gy = m * (m - 1) * S(n, m) ** 2
            test(gy >= (m + 1) ** 2 * S(n, m + 1) * S(n, m - 1) + 2 * S(n, m) * S(n, m - 1), "(5) Lemma 2", n, m)
            slack2 = (m - 1) * S(n, m) * S(n + 1, m) - (m + 1) * S(n + 1, m + 1) * S(n, m - 1)
            slack5 = gy - (m + 1) ** 2 * S(n, m + 1) * S(n, m - 1) - 2 * S(n, m) * S(n, m - 1)
            test(slack2 == slack5, "(2) and (5) have the same difference of sides", n, m)
        for m in range(2, n):
            left, right = sides(n, m)
            test(left > right, "(1) Theorem", n, m)
            test((left > right) == (ratio(n, m) > ratio(n, m + 1)), "(1) says a_m > a_(m+1)", n, m)
            known = Q((m + 1) * (n - m + 1), (m - 1) * (n - m)) * S(n, m - 1) * S(n, m + 1)
            test(S(n, m) ** 2 > known, "remark: Sibuya's (3.2)", n, m)
        if n >= 3:
            left, right = sides(n, n - 1)
            test(S(n, n - 2) == n * (n - 1) * (n - 2) * (3 * n - 5) // 24, "remark: S(n, n-2)", n)
            test(Q(left, right) == Q(3 * n * (n - 2), (n - 1) * (3 * n - 5)), "remark: quotient at m = n-1", n)

    # Lemma 1, from the definitions of H, F, Q
    half = TOP // 2
    for d in range(0, half):
        def F(k: int, d: int = d) -> int:
            return H(d, k + 1) * H(1, k) if k else 0

        old = None
        for k in range(1, half):
            test(H(1, k) == k * (k + 1) // 2 and H(0, k) == 1, "H_0 and H_1", k)
            q = Q(F(k), H(d + 1, k))
            test(old is None or q <= old, "Q_d is weakly decreasing", d, k)
            old = q
            test(H(d + 1, k) - H(d + 1, k - 1) == k * H(d, k), "(3)", d + 1, k)
            if d >= 1:
                step = Q(F(k) - F(k - 1), H(d + 1, k) - H(d + 1, k - 1))
                before = Q(H(d - 1, k + 1) * H(1, k), H(d, k))
                test(step == (1 + Q(1, k)) * before + 1, "(4)", d, k)

    # Lemmas 3 and 4
    failing = []
    for m in range(2, TOP // 2):
        test(R(m, 0) == f(m, 0) == Q(m * (m - 1), 2), "R(m, 0) = f(m, 0)", m)
        for d in range(0, TOP // 2):
            if m >= 3:
                right = R(m, d) * (m - 1 + R(m - 1, d + 1)) / (m + R(m, d))
                test(R(m, d + 1) == right, "(6)", m, d)
            if d == 0:
                continue
            n = m + d
            use = (m - 1) ** 2 * (m + 1) ** 2 * d - m * m * (d + 1) * (m * (m - 1) - 2 * R(m, d))
            test(use == 2 * m * m * (d + 1) * (R(m, d) - f(m, d)), "Lemma 3, the condition is R > f", m, d)
            top = Q(S(n, m - 1) * S(n, m + 1), S(n, m) ** 2)
            test(top <= (m * (m - 1) - 2 * R(m, d)) / (m + 1) ** 2, "Lemma 3, bound from (5)", m, d)
            if m >= 4:
                test(R(m, d) > f(m, d), "Lemma 4", m, d)
                if f(m, d + 1) > 0:
                    test(f(m, d) > f(m, d + 1), "f decreases while positive", m, d)
            elif not R(m, d) > f(m, d):
                failing.append((m, d))
    test(failing == [(2, d) for d in range(1, 8)] + [(3, 1), (3, 2)], "remark: where R > f fails")
    for d in range(0, 200):
        test(f(4, d) == Q(3 * (64 - 11 * d), 32 * (d + 1)) and (d < 6 or f(4, d) < 0), "f(4, d)", d)
        test(f(2, d) == Q(8 - d, 8 * (d + 1)) and (d < 8 or f(2, d) <= 0), "f(2, d)", d)
        test(f(3, d) == Q(27 - 5 * d, 9 * (d + 1)) and (d < 6 or f(3, d) < 0), "f(3, d)", d)

    # (7): multiplied by 4 m^4 (m-1)^2 (d+1)(d+2) both sides are polynomials of degree <= 10 in m and <= 2 in d, so
    # equality on this grid of 20 x 10 points, where that factor is not zero, proves the identity.
    for m in range(4, 24):
        for d in range(0, 10):
            r, s, t = f(m, d), f(m - 1, d + 1), f(m, d + 1)
            one = m**5 * (m - 3) + 2 * m**4 + 3 * m**3 - 4 * m * m - m + 1
            two = m * m * (m - 1) * (m - 3) - 1
            left = r * (m - 1 + s) - t * (m + r)
            test(left == Q(d * one + m**3 * two, 4 * m**4 * (m - 1) * (d + 2)), "(7)", m, d)
            test(one > 0 and two > 0, "(7) brackets positive", m)

    # Tables
    table = {1: ((25, 10), (159, 64)), 2: ((90, 65), (21, 16)), 3: ((301, 350), (93, 128)),
             4: ((966, 1701), (3, 8)), 5: ((3025, 7770), (9, 64))}
    for d, ((a, b), g) in table.items():
        test((a, b) == (S(4 + d, 3), S(4 + d, 4)) and Q(*g) == f(4, d) and Q(a, b) > Q(*g), "table m = 4", d)
    rows = {2: ([9, 98, 675, 3844, 19845, 96774, 455175], [8, 72, 400, 1800, 7224, 27048, 96800]),
            3: ([144, 5000, 97200, 1449616, 18663120], [126, 4050, 72540, 992250, 11665458])}
    for m, (lefts, rights) in rows.items():
        for i, pair in enumerate(zip(lefts, rights, strict=True)):
            test(pair == sides(m + 1 + i, m) and pair[0] > pair[1], "tables m = 2, 3", m + 1 + i, m)

    for name, count in tests.items():
        print(f"{'FAIL' if failures[name] else 'ok':4} {count:6}  {name}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
