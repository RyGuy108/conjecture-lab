"""Independently re-check, for all n up to a recorded number, a lower bound for the sum of the entries of the gcd matrix.

Run from the repo root:
    uv run python problems/gcd_matrix_eigenvalue/verify.py            # result.json
    uv run python problems/gcd_matrix_eigenvalue/verify.py PATH       # another record, e.g. a control

s_n is the sum of gcd(i, j) over i, j = 1, ..., n. The script checks s_n / n > (6/pi^2) n log n for n = 1, ..., last, with whole numbers. The left side is
the value of the quadratic form of the matrix (gcd(i, j)) at the unit vector with equal entries, so the largest eigenvalue is also larger than the right side.
  - gcd(i, j) is the sum of phi(d) over the common divisors d. So s_n is the sum of phi(d) floor(n/d)^2, and s_n - s_(n-1) is the sum of
    phi(d) (2n/d - 1) over the divisors d of n. phi comes from "the sum of phi(d) over d | n is n". For small n, s_n is also computed from the definition.
  - pi^2/6 is larger than the sum of 1/k^2 for k <= K plus 1/(K + 1). So s_n Z > n^2 L is enough, where Z is this sum, rounded down, and L >= log n.
  - log n - log(n-1) = 2 (z + z^3/3 + z^5/5 + ...) with z = 1/(2n - 1), which is less than 2 (z + z^3/(3 (1 - z^2))) = 2z + 2 z^3 / (3 (1 - z^2)).
The recorded sums must be right. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from math import gcd
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST, SMALL, TERMS = 50000, 60, 2000
ONE = 10**30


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


def check(record: object) -> int:
    need(type(record) is dict and set(record) == {"last", "sums"}, "wrong keys")
    last, sums = record["last"], record["sums"]
    need(whole(last) and 1 <= last <= MOST, f"last must be a whole number from 1 to {MOST}")
    need(type(sums) is dict and len(sums) > 0 and all(whole(s) for s in sums.values()), "the sums must be whole numbers")
    need(set(sums) <= {str(n) for n in range(1, last + 1)}, f"the sums must be for orders from 1 to {last}")
    phi = list(range(last + 1))
    growth = [0] * (last + 1)
    for d in range(1, last + 1):
        for quotient in range(1, last // d + 1):
            growth[d * quotient] += phi[d] * (2 * quotient - 1)
            if quotient > 1:
                phi[d * quotient] -= phi[d]
    z = sum(ONE // (k * k) for k in range(1, TERMS + 1)) + ONE // (TERMS + 1)
    total, logarithm = 0, 0
    for n in range(1, last + 1):
        total += growth[n]
        if n > 1:
            m = 2 * n - 1
            # 2z + 2z^3 / (3 (1 - z^2)) with z = 1/m is 2/m + 2 / (3 m (m^2 - 1)); both terms are rounded up.
            logarithm += 2 * ONE // m + 1 + 2 * ONE // (3 * m * (m * m - 1)) + 1
        if n <= SMALL:
            need(total == sum(gcd(i, j) for i in range(1, n + 1) for j in range(1, n + 1)), f"the sum for n = {n} is computed wrongly")
        need(sums.get(str(n), total) == total, f"the recorded sum for n = {n} is wrong")
        need(total * z > n * n * logarithm, f"the inequality could not be shown for n = {n}")
    return last


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        last = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: for n = 1, ..., {last} the sum of the entries of the gcd matrix of order n is larger than (6/pi^2) n^2 log n, so its largest eigenvalue is larger than (6/pi^2) n log n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
