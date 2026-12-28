"""Independently re-check the recorded table of pc(n), the number of concave partitions of n.

Run from the repo root:
    uv run python problems/concave_partition_growth_constant/verify.py           # result.json
    uv run python problems/concave_partition_growth_constant/verify.py PATH      # another record, e.g. a control

A partition lambda of n is concave (Snellman and Paulsen, J. Integer Seq. 7 (2004), Definition 1) when the monomial
ideal I(lambda), spanned by the lattice points (x, y) >= 0 outside the Ferrers set F(lambda) = {(x, y) : x < lambda_{y+1}},
is integrally closed. By the theorem quoted on p. 3 of that paper (the integral closure of a monomial ideal consists of the
lattice points of the convex hull of its exponents), this holds exactly when no point of F(lambda) lies in conv(I(lambda)).

The record holds pc(0), ..., pc(n_max). This script computes the table in two ways that share no code:
  1. for n <= brute_max, by listing every partition of n and testing the definition directly;
  2. for every n <= n_max, by counting finite multisets of primitive vectors (u, v), u, v >= 1, by their colength
     n(k) = sum over edges e, flattest first, of u_e * h_e + (u_e v_e + u_e + v_e - 1) / 2, where h_e is the sum of v
     over the edges before e (PROOF.md, Lemma 1, a column count).
Both must agree with each other where both run, and with the record everywhere. Only integers are used.
Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from math import gcd
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST_N = 150
MOST_BRUTE = 32


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


# ---- 1. the definition ------------------------------------------------------------------------------------------


def partitions(n: int, largest: int):
    if n == 0:
        yield []
        return
    for first in range(min(n, largest), 0, -1):
        for rest in partitions(n - first, first):
            yield [first, *rest]


def concave(lam: list[int]) -> bool:
    """No point of F(lambda) lies in conv(I(lambda)) = conv(minimal generators) + quadrant."""
    rows = [*lam, 0]
    gens = [(rows[0], 0)] + [(rows[y], y) for y in range(1, len(rows)) if rows[y] < rows[y - 1]]
    for y, width in enumerate(lam):
        for x in range(width):
            # (x, y) is in conv(I) iff some generator, or some point of a segment between two generators,
            # lies weakly to its lower left. Segment from (a1, b1) to (a2, b2) with a1 > a2, b1 < b2:
            # points (a1 - t (a1 - a2), b1 + t (b2 - b1)), 0 <= t <= 1. Need a1 - t(a1-a2) <= x and b1 + t(b2-b1) <= y,
            # i.e. t >= (a1 - x)/(a1 - a2) and t <= (y - b1)/(b2 - b1); compared by cross-multiplying.
            for a, b in gens:
                if a <= x and b <= y:
                    return False
            for i in range(len(gens)):
                a1, b1 = gens[i]
                for a2, b2 in gens[i + 1 :]:
                    da, db = a1 - a2, b2 - b1
                    lo_num, hi_num = max(0, a1 - x), y - b1  # lo = lo_num / da, hi = hi_num / db
                    if hi_num < 0 or lo_num > da:
                        continue
                    if lo_num * db <= min(hi_num, db) * da:
                        return False
    return True


def by_definition(top: int) -> list[int]:
    return [sum(1 for lam in partitions(n, n) if concave(lam)) for n in range(top + 1)]


# ---- 2. multisets of primitive vectors, by columns ---------------------------------------------------------------


def by_vectors(top: int) -> list[int]:
    vectors = []
    for u in range(1, top + 1):
        for v in range(1, top + 1):
            if gcd(u, v) == 1:
                a = (u * v + u + v - 1) // 2
                if a <= top:
                    vectors.append((v, u, a))
    exact = sorted(vectors, key=lambda e: _Slope(e[0], e[1]))
    # f[h][m]: multisets of the vectors seen so far with total height h and colength m.
    f = [[0] * (top + 1) for _ in range(top + 1)]
    f[0][0] = 1
    for v, u, a in exact:  # flattest first; a repeated vector is again "steeper or equal" to what came before
        for h in range(top + 1 - v):
            cost = u * h + a
            if cost > top:
                break
            src, dst = f[h], f[h + v]
            for m in range(top + 1 - cost):
                if src[m]:
                    dst[m + cost] += src[m]
    return [sum(f[h][m] for h in range(top + 1)) for m in range(top + 1)]


class _Slope:
    """Exact order of fractions v/u."""

    __slots__ = ("v", "u")

    def __init__(self, v: int, u: int) -> None:
        self.v, self.u = v, u

    def __lt__(self, other: "_Slope") -> bool:
        return self.v * other.u < other.v * self.u


# ---- the record --------------------------------------------------------------------------------------------------


def check(record: object) -> tuple[int, int, int]:
    need(type(record) is dict and set(record) == {"n_max", "brute_max", "pc"}, "the record must have exactly the keys n_max, brute_max, pc")
    n_max, brute_max, table = record["n_max"], record["brute_max"], record["pc"]
    need(whole(n_max) and 1 <= n_max <= MOST_N, f"n_max must be an integer from 1 to {MOST_N}")
    need(whole(brute_max) and 1 <= brute_max <= min(n_max, MOST_BRUTE), f"brute_max must be an integer from 1 to min(n_max, {MOST_BRUTE})")
    need(type(table) is list and len(table) == n_max + 1, "pc must list pc(0), ..., pc(n_max)")
    need(all(whole(x) and x >= 1 for x in table), "every pc(n) must be a positive integer")
    direct = by_definition(brute_max)
    counted = by_vectors(n_max)
    need(direct == counted[: brute_max + 1], "the two computations disagree")
    for n in range(n_max + 1):
        need(table[n] == counted[n], f"pc({n}) is {counted[n]}, not {table[n]}")
    return n_max, table[n_max], brute_max


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        n_max, value, brute_max = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"pc(n) for 0 <= n <= {n_max} as recorded; the definition itself checked for n <= {brute_max}")
    print(f"CLAIM: pc({n_max}) = {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
