"""Counting bound for regular-block arrays: no OA(80; 5 * 2^13; 3) has five regular 16-run blocks.

    python3 regular_bound.py

Setting (STATEMENT.md, "First attack"): an OA(g * 2^m; g * 2^a; 3) split by its g-level factor
into g blocks of 2^m runs, block b regular, i.e. column c of block b is <u, v_bc> + e_bc
(u in F_2^m) with v_b1, ..., v_ba distinct nonzero vectors (points of PG(m - 1, 2)). Strength 3
holds iff for every triple {i, j, k} of two-level columns the signed line occurrences cancel:
sum over the blocks with v_bi + v_bj + v_bk = 0 of s_bi s_bj s_bk = 0 (s = (-1)^e).

Lemma. If g is odd, every pair {i, j} of two-level columns has, in at least one block b, its
"third point" v_bi + v_bj outside block b's point set A_b = {v_b1, ..., v_ba}. Hence
    C(a, 2) <= sum_b P(A_b) <= g * max{P(A) : A a set of a points of PG(m - 1, 2)},
where P(A) is the number of pairs {x, y} in A with x + y not in A.

Proof. Fix {i, j}. In block b the point v_bi + v_bj equals v_bk for at most one column k
(the v_bc are distinct), so sum over k of L_b(ijk) = [v_bi + v_bj in A_b], where L_b(ijk) is 1
if {i, j, k} is a line in block b. Cancellation of +-1 terms forces sum_b L_b(ijk) to be even
for every k, so the number of blocks with v_bi + v_bj in A_b, the sum of these over k, is
even; with g odd it is at most g - 1, so some block has v_bi + v_bj outside A_b. Summing over
pairs gives the inequality.

For m = 4, a = 13: every 2-set of PG(3, 2) is the complement of a 13-set A with P(A) = 12, and
C(13, 2) = 78 > 5 * 12 = 60. Deleting columns keeps blocks regular, so a = 14 and 15 are ruled
out as well. This script checks the counts by enumerating all subsets (no symmetry used), and
prints the largest a the inequality allows for a few (g, m). For OA(96; 3 * 2^a; 3) with
regular 32-run blocks it rules out a >= 24 (by an upper bound on P, see P_upper).
"""

from __future__ import annotations

import itertools
from math import comb


def P(A: set[int]) -> int:
    return sum(1 for x, y in itertools.combinations(sorted(A), 2) if x ^ y not in A)


def max_P(m: int, a: int) -> int:
    """max P(A) over all a-subsets of the 2^m - 1 points, by enumerating complements."""
    pts = range(1, 1 << m)
    k = (1 << m) - 1 - a
    best = -1
    for M in itertools.combinations(pts, k):
        A = set(pts) - set(M)
        best = max(best, P(A))
    return best


def lines_in(M) -> int:
    M = set(M)
    return sum(1 for x, y in itertools.combinations(sorted(M), 2) if x < y < x ^ y and x ^ y in M)


def P_upper(m: int, a: int) -> int:
    """Upper bound on P(A) for |A| = a without enumeration: with M the complement, k = |M|,
    P(A) = k (2^(m-1) - k) + 3 l(M) (l = lines inside M; each x in M lies on 2^(m-1) - 1
    lines), and l(M) <= k (k - 1) / 6 since two points lie on one line."""
    k = (1 << m) - 1 - a
    return k * ((1 << (m - 1)) - k) + 3 * (k * (k - 1) // 6)


def allowed(g: int, m: int, a: int) -> bool:
    return comb(a, 2) <= g * max_P(m, a)


def main() -> int:
    # the claim: OA(80; 5 * 2^a; 3) with regular 16-run blocks needs a <= 12
    for a in (12, 13, 14, 15):
        mp = max_P(4, a)
        print(f"g=5 m=4 a={a}: C(a,2)={comb(a, 2)}, 5*maxP={5 * mp} ({'allowed' if comb(a, 2) <= 5 * mp else 'ruled out'})")
    assert allowed(5, 4, 12) and not any(allowed(5, 4, a) for a in (13, 14, 15))
    assert max_P(4, 13) == 12 and min(P(set(range(1, 16)) - set(M)) for M in itertools.combinations(range(1, 16), 2)) == 12
    # smaller cases (each a_max is the largest a the inequality allows; larger a are ruled out)
    for g, m in ((3, 3), (5, 3), (3, 4)):
        amax = max(a for a in range(3, 1 << m) if allowed(g, m, a))
        print(f"g={g} m={m}: inequality allows a <= {amax}")
    # 96 runs, 3 * 2^a with regular 32-run blocks: the formula's bound already rules out a >= 24
    assert all(comb(a, 2) > 3 * P_upper(5, a) for a in range(24, 32))
    assert comb(23, 2) <= 3 * P_upper(5, 23)
    print("g=3 m=5: a >= 24 ruled out (P bounded by the line-count formula)")
    print("ok: no OA(80; 5*2^a; 3) with five regular 16-run blocks for a >= 13")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
