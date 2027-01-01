"""CV1 program 4: regular polygons (Lemma 5), the condition of Lemma 5 in Theorem 1, and the comparison of section 6.

mpmath, 40 digits (high precision, evidence): for the regular n-gon, 4 <= n <= 20, every 1 <= k <= n/2 with n - k >= 3: the largest
  area over ALL multisets of steps (r_1, ..., r_m), m = n - k, sum n (area (1/2) sum sin(r_j theta), valid with sign for every
  inscribed polygon), compared with A (1 - k eps(n)); and whether the condition A (1 - k eps(n)) >= pi/2 of Lemma 5 holds.
Exact (fractions, own enclosures of sin^2 and pi):
  - the condition of Lemma 5 for all pairs of Theorem 1 with 6 <= n <= 400 (24k <= 7n, and the ten extra pairs);
  - section 6: (k-1) eps(n-1) > k eps(n) for all 2k < n <= 3k - 2, n <= 700, and the condition of Lemma 5 for (n - 1, k - 1);
  - the remark of section 6: (k-1) eps(n-1) < k eps(n) for all n >= 3k - 1, 2k <= n <= 700.
"""

from __future__ import annotations

import sys
from fractions import Fraction as F
from functools import lru_cache

import mpmath as mp

from convex_polygon_fewer_vertices_fable_common import PI_HI, PI_LO, eps_bounds, sin_bounds

mp.mp.dps = 40
FAIL = []


def check(cond: bool, what: str) -> None:
    if not cond:
        FAIL.append(what)
        print("FAIL:", what)


def partitions(total: int, parts: int, largest: int):
    """Non-increasing lists of `parts` positive whole numbers with the given sum."""
    if parts == 0:
        if total == 0:
            yield []
        return
    for first in range(min(largest, total - (parts - 1)), 0, -1):
        if first * parts < total:
            break
        for rest in partitions(total - first, parts - 1, first):
            yield [first] + rest


def lemma5() -> None:
    rows = []
    bad_when_condition = 0
    for n in range(4, 21):
        theta = 2 * mp.pi / n
        A = n * mp.sin(theta) / 2
        eps = mp.mpf(4) / n * mp.sin(mp.pi / n) ** 2
        for k in range(1, n // 2 + 1):
            m = n - k
            if m < 3:
                continue
            best = max(sum(mp.sin(r * theta) for r in steps) / 2 for steps in partitions(n, m, n))
            formula = A * (1 - k * eps)
            cond = formula >= mp.pi / 2
            equal = abs(best - formula) < mp.mpf(10) ** -30
            check(best >= formula - mp.mpf(10) ** -30, f"regular {n}-gon, k = {k}: the balanced choice is not reached")
            if cond and not equal:
                bad_when_condition += 1
                check(False, f"Lemma 5 fails at n = {n}, k = {k}")
            if not cond:
                rows.append((n, k, equal))
    print("mpmath: Lemma 5 for 4 <= n <= 20, 1 <= k <= n/2, n - k >= 3, over all multisets of steps: no failure where its condition holds")
    print("  pairs where the condition A (1 - k eps) >= pi/2 fails (Lemma 5 says nothing); 'True' = the formula is still the largest area:")
    print("   ", ", ".join(f"({n},{k}):{e}" for n, k, e in rows))


@lru_cache(maxsize=None)
def sin_of(n_num: int, n_den: int):
    """Enclosure of sin(num pi/den) for 0 <= num/den <= 0.47."""
    return sin_bounds(PI_LO * n_num / n_den, PI_HI * n_num / n_den)


def lemma5_condition(n: int, k: int) -> bool:
    """Certified: (n/2) sin(2 pi/n) (1 - k eps(n)) >= pi/2, for n >= 5."""
    s_lo = sin_of(2, n)[0]
    e_hi = eps_bounds(n)[1]
    return F(n, 2) * s_lo * (1 - k * e_hi) >= PI_HI / 2


def exact_part() -> None:
    N = [4, 6, 10, 13, 17, 20, 24, 27, 30, 34, 37, 41]
    pairs = 0
    for n in range(6, 401):
        for k in range(1, n):
            in_range = 24 * k <= 7 * n or (k <= 12 and n >= N[k - 1])
            if not in_range:
                continue
            check(3 * k <= n, f"k <= n/3 fails at ({n}, {k})")
            check(lemma5_condition(n, k), f"condition of Lemma 5 fails at ({n}, {k})")
            pairs += 1
    check(lemma5_condition(5, 1), "condition of Lemma 5 at (5, 1)")
    print(f"exact: condition of Lemma 5 for the {pairs} pairs of Theorem 1 with 6 <= n <= 400, and for (5, 1)")
    # (4, 1): every triangle of vertices of a parallelogram is half of it; eps(4) = 1/2
    lo, hi = eps_bounds(4)
    check(lo <= F(1, 2) <= hi and hi - lo < F(1, 10**40), "eps(4) = 1/2")
    # formula at (5, 2) is 1/sqrt 5 and at (6, 2) is 2/3
    lo, hi = eps_bounds(5)
    check((1 - 2 * hi) ** 2 <= F(1, 5) <= (1 - 2 * lo) ** 2, "1 - 2 eps(5) = 1/sqrt 5")
    lo, hi = eps_bounds(6)
    check(1 - 2 * hi <= F(2, 3) <= 1 - 2 * lo, "1 - 2 eps(6) = 2/3")
    # section 6
    a_pairs = 0
    least = None
    for n in range(7, 701):
        now, before = eps_bounds(n), eps_bounds(n - 1)
        for k in range(3, n):
            if not (2 * k < n <= 3 * k - 2):
                continue
            gap_lo = (k - 1) * before[0] - k * now[1]
            check(gap_lo > 0, f"section 6: (k-1) eps(n-1) > k eps(n) fails at ({n}, {k})")
            check(k - 1 <= F(n - 2, 2) and n - k >= 3, "k - 1 <= (N-1)/2")
            if n - 1 >= 7:
                check(lemma5_condition(n - 1, k - 1), f"condition of Lemma 5 for the regular {n - 1}-gon, k - 1 = {k - 1}")
            rel = gap_lo / (k * now[1])
            if least is None or rel < least[0]:
                least = (rel, n, k)
            a_pairs += 1
    print(f"exact: section 6, (k-1) eps(n-1) > k eps(n) and Lemma 5's condition for the {a_pairs} pairs with 2k < n <= 3k - 2, n <= 700")
    print(f"  least relative gap {float(least[0]):.3e} at (n, k) = ({least[1]}, {least[2]})")
    # N = 6: area sqrt 3 > pi/2
    check(F(3) > (PI_HI / 2) ** 2, "sqrt 3 > pi/2")
    other = 0
    for n in range(5, 701):
        now, before = eps_bounds(n), eps_bounds(n - 1)
        for k in range(2, n // 2 + 1):
            if n >= 3 * k - 1:
                check((k - 1) * before[1] < k * now[0], f"remark of section 6 fails at ({n}, {k})")
                other += 1
    print(f"exact: remark of section 6, (k-1) eps(n-1) < k eps(n) for the {other} pairs with n >= 3k - 1, 2k <= n <= 700")
    # the two elementary inequalities used in section 6
    for n in range(7, 2000):
        check((3 * n - 2) * (n - 1) ** 2 * 2 >= F(987, 100) * n * (2 * n - 1), "(3n-2)(n-1)^2 >= (pi^2/2) n (2n-1), with pi^2 < 9.87")
    check(PI_HI**2 < F(987, 100), "pi^2 < 9.87")
    check((n - 1) ** 2 * (n + 2) == n**3 - 3 * n + 2 and (n + 1) * (n - 1) ** 3 == n**4 - 2 * n**3 + 2 * n - 1, "two polynomial identities")


if __name__ == "__main__":
    lemma5()
    exact_part()
    print("FAIL" if FAIL else "OK")
    sys.exit(1 if FAIL else 0)
