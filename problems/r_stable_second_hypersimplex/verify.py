"""Check the h*-vectors of the r-stable second hypersimplices for all r >= 1 and 2r + 1 <= n <= n_max, from the definition.

Run from the repo root:
    uv run python problems/r_stable_second_hypersimplex/verify.py            # result.json, about 20 seconds
    uv run python problems/r_stable_second_hypersimplex/verify.py PATH       # another record, e.g. a control

For each pair (n, r) this counts the points of Z^n in the dilates mP by their inequalities (x >= 0, sum 2m, at most m in each
window of r consecutive coordinates), turns the counts into the h*-vector, and compares it with the record. Then it counts, by
going through all of them, the sets of 2i elements of Z_n with at most i elements in each window of r + 1 (PROOF.md, Theorem A) and
compares again, and it tests the inequalities of Theorem B. Exact integers only; nothing is imported from this folder.

mP has no interior lattice point for 2m < n (all n coordinates would be >= 1), so by Ehrhart-Macdonald reciprocity h*_i = 0 for i > n/2.
For n <= 9 the program does not use this: it takes the counts up to m = n - 1, the dimension, and sees the zeros.
"""

from __future__ import annotations

import json
import sys
from math import comb
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LIMIT = 13  # larger records would take too long
DIGIT = 64  # bits for one coefficient; every count here is below 2^64


def lattice_points(n: int, r: int, m: int) -> int:
    """The points x of Z^n with x >= 0, sum 2m and at most m in each window of r cyclically consecutive coordinates."""
    if m == 0:
        return 1

    def starts(length: int, room: int) -> list[tuple[int, ...]]:
        if length == 0:
            return [()]
        return [(a, *rest) for a in range(room + 1) for rest in starts(length - 1, room - a)]

    # The last r - 1 coordinates are the state; a table entry is a number whose digits in base 2^DIGIT count by the sum so far.
    states = starts(r - 1, m)
    moves = {s: [((*s, a)[1:], a) for a in range(m - sum(s) + 1)] for s in states}
    total = 0
    for first in states:
        table = {first: 1}
        for _ in range(n):
            following: dict[tuple[int, ...], int] = {}
            for state, number in table.items():
                for target, a in moves[state]:
                    following[target] = following.get(target, 0) + (number << (DIGIT * a))
            table = following
        total += table.get(first, 0) >> (DIGIT * 2 * m) & ((1 << DIGIT) - 1)
    return total


def h_star(n: int, r: int) -> list[int]:
    top = n - 1 if n <= 9 else n // 2
    counts = [lattice_points(n, r, m) for m in range(top + 1)]
    values = [
        sum((-1) ** j * comb(n, j) * counts[i - j] for j in range(i + 1))
        for i in range(top + 1)
    ]
    while values[-1] == 0:
        values.pop()
    return values


def balanced_sets(n: int, r: int) -> list[int]:
    """For each i the number of sets of 2i elements of Z_n with at most i elements in each window of r + 1."""
    windows = [sum(1 << (j + t) % n for t in range(r + 1)) for j in range(n)]
    values = [0] * (n // 2 + 1)
    for chosen in range(1 << n):
        size = chosen.bit_count()
        if size % 2 == 0 and all(2 * (chosen & w).bit_count() <= size for w in windows):
            values[size // 2] += 1
    while values[-1] == 0:
        values.pop()
    return values


def whole(value: object) -> bool:
    return type(value) is int


def check(record: object) -> str | None:
    if not isinstance(record, dict) or set(record) != {"n_max", "rows"}:
        return "the record needs exactly n_max and rows"
    top, rows = record["n_max"], record["rows"]
    if not whole(top) or not 3 <= top <= LIMIT or not isinstance(rows, list):
        return f"n_max must be an integer from 3 to {LIMIT}, and rows a list"
    pairs = [(n, r) for n in range(3, top + 1) for r in range(1, (n - 1) // 2 + 1)]
    if len(rows) != len(pairs):
        return f"{len(pairs)} rows expected, {len(rows)} found"
    for (n, r), row in zip(pairs, rows, strict=True):
        if not isinstance(row, dict) or set(row) != {"n", "r", "h_star"}:
            return "a row needs exactly n, r and h_star"
        if not (whole(row["n"]) and whole(row["r"]) and (row["n"], row["r"]) == (n, r)):
            return f"the row for n = {n}, r = {r} is missing or out of order"
        values = row["h_star"]
        if not isinstance(values, list) or not all(whole(x) for x in values):
            return f"n = {n}, r = {r}: h_star must be a list of integers"
    # The record is well formed; now the computation, small cases first.
    for (n, r), row in zip(pairs, rows, strict=True):
        values = row["h_star"]
        if values != balanced_sets(n, r):
            return f"n = {n}, r = {r}: the record differs from the number of sets in Theorem A"
        if values != h_star(n, r):
            return f"n = {n}, r = {r}: the record differs from the h*-vector computed from the lattice points"
        if min(values) <= 0:
            return f"n = {n}, r = {r}: an internal zero"
        if any(values[i - 1] * values[i + 1] > values[i] ** 2 for i in range(1, len(values) - 1)):
            return f"n = {n}, r = {r}: not log-concave"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        print(f"FAIL {path}: {error}")
        return 1
    problem = check(record)
    if problem:
        print(f"FAIL {path}: {problem}")
        return 1
    print(
        "CLAIM: the h*-polynomial of the r-stable second hypersimplex of Z^n is log-concave without internal zeros, and h*_i is the number of sets of 2i elements of Z_n "
        f"with at most i elements in each window of r + 1 consecutive elements, for all r >= 1 and 2r + 1 <= n <= {record['n_max']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
