"""Compute the least variance of the time to ruin from the formula of PROOF.md, and write the record for verify.py.

Run from the repo root: uv run python problems/ruin_time_least_variance/search.py [OUT]

A state is the list of the positive fortunes in decreasing order. For each state with N units in all, the formula is the sum over M >= 1 of
M * C_M, where C_M is the largest value of N^2 - sum x_i^2 - 2M sum (i - 1) x_i over the partitions x of N that majorize the state.
verify.py uses neither the formula nor this file: it goes back to the game.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from itertools import accumulate, zip_longest
from pathlib import Path

LARGEST = 16
State = tuple[int, ...]


def partitions(total: int, most: int) -> Iterator[State]:
    if total == 0:
        yield ()
        return
    for first in range(min(total, most), 0, -1):
        for rest in partitions(total - first, first):
            yield (first, *rest)


def majorizes(x: State, a: State) -> bool:
    n = sum(x)
    return all(s >= t for s, t in zip_longest(accumulate(x), accumulate(a), fillvalue=n))


def least_variance(state: State, pool: list[State]) -> int:
    n = sum(state)
    above = [(n * n - sum(p * p for p in x), 2 * sum(i * p for i, p in enumerate(x))) for x in pool if majorizes(x, state)]
    return sum(m * max(s - m * t for s, t in above) for m in range(1, n + 1))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = []
    for n in range(1, LARGEST + 1):
        pool = list(partitions(n, n))
        record.append({"total": n, "least": [[list(x), least_variance(x, pool)] for x in pool]})
    out.write_text(json.dumps(record) + "\n")
    print(f"{sum(len(r['least']) for r in record)} states with at most {LARGEST} units; {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
