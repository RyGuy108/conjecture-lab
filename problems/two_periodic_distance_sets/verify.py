"""Independently re-check the sets of distances in an n-cube that come back after two steps, for small n.

Run from the repo root:
    uv run python problems/two_periodic_distance_sets/verify.py            # result.json
    uv run python problems/two_periodic_distance_sets/verify.py PATH       # another record, e.g. a control

For a set S of numbers from 1 to n join two 0-1 vectors of length n if the number of places in which they differ is in S. The numbers of places in which
two vectors differ that are at distance more than 2 in this graph form a set T(S). S is an R(n)-fixed point if T(T(S)) = S and S is neither empty nor
the set of all numbers from 1 to n. The record gives, for each n from 1 to a limit, all R(n)-fixed points. The script computes T(S) for all sets S:
vectors with i and with j ones add up, modulo 2, to one with i + j - 2h ones, for each h with 0 <= h <= i, j and i + j - h <= n. (h is the number of common
ones.) Then it lists all fixed points and compares. It also counts the even numbers in them. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def whole(x: object) -> bool:
    return type(x) is int


def fixed_points(n: int) -> list[list[int]]:
    """Bit i - 1 of a mask stands for the number i."""
    everything = (1 << n) - 1
    sums = [[0] * n for _ in range(n)]
    for i in range(1, n + 1):
        for j in range(1, n + 1):
            for h in range(min(i, j) + 1):
                if i + j - h <= n and i + j > 2 * h:
                    sums[i - 1][j - 1] |= 1 << (i + j - 2 * h - 1)
    near = [0] * (1 << n)  # distances of pairs at distance 1 or 2
    for top in range(n):
        line = [0] * (1 << top)  # what `top` gives with each set of smaller numbers
        for mask in range(1, 1 << top):
            low = mask & -mask
            line[mask] = line[mask ^ low] | sums[top][low.bit_length() - 1]
        first = 1 << top
        for mask in range(1 << top):
            near[first | mask] = near[mask] | first | sums[top][top] | line[mask]
    out = []
    for mask in range(1, everything):
        if everything & ~near[everything & ~near[mask]] == mask:
            out.append([i for i in range(1, n + 1) if mask >> (i - 1) & 1])
    return sorted(out)


def check(record: object) -> list[int]:
    need(type(record) is list and 1 <= len(record) <= 16, "a list with one entry for each n from 1 on, at most 16, is needed")
    counts = []
    for n, sets in enumerate(record, 1):
        need(type(sets) is list and all(type(s) is list and s and all(whole(i) and 1 <= i <= n for i in s) for s in sets), f"n = {n}: bad set")
        need(all(s == sorted(set(s)) for s in sets), f"n = {n}: the numbers of a set must be different and in order")
        need(sets == fixed_points(n), f"n = {n}: these are not all fixed points, in order")
        need(not any(i % 2 == 0 for s in sets for i in s), f"n = {n}: an even number")
        counts.append(len(sets))
    return counts


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        counts = check(json.loads(path.read_text()))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: for n = 1, ..., {len(counts)} the numbers of R(n)-fixed points are " + ", ".join(map(str, counts)) + ", and none of them contains an even number")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
