"""The constrained game on small cases: write the record for verify_constrained.py (PROOF_CONSTRAINED.md).

Run from the repo root: uv run python problems/ruin_time_least_variance/search_constrained.py [OUT]

"least" has, for every total number of units up to 20, the least variance of T for every start, found by trying every pair that can play first.
"splits" has, for some numbers m = 2, 4, 8 of sets and some sums B, the lists of positive integers with the sum mB that can be split into m sets
of sum B each, found by direct search.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from functools import cache
from itertools import combinations
from pathlib import Path

LARGEST = 20
SPLITS = ((2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (2, 8), (4, 1), (4, 2), (4, 3), (4, 4), (8, 1))
State = tuple[int, ...]


def partitions(total: int, most: int) -> Iterator[State]:
    if total == 0:
        yield ()
        return
    for first in range(min(total, most), 0, -1):
        for rest in partitions(total - first, first):
            yield (first, *rest)


@cache
def least(state: State) -> int:
    """Least variance of T; a duel of a against b has the variance ab(a^2 + b^2 - 2)/3, and the winner holds a + b"""
    if len(state) == 1:
        return 0
    values = []
    for i, j in combinations(range(len(state)), 2):
        a, b = state[i], state[j]
        others = [v for k, v in enumerate(state) if k not in (i, j)]
        values.append(a * b * (a * a + b * b - 2) // 3 + least(tuple(sorted([a + b, *others], reverse=True))))
    return min(values)


def splits(numbers: State, room: tuple[int, ...]) -> bool:
    """Can the numbers, largest first, be put into sets that have this room left?"""
    if not numbers:
        return not any(room)
    return any(
        splits(numbers[1:], tuple(sorted((r - numbers[0] * (k == here) for k, r in enumerate(room)), reverse=True)))
        for here, r in enumerate(room)
        if r >= numbers[0] and r not in room[:here]
    )


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("constrained.json")
    record = {
        "least": [{"total": n, "values": [[list(x), least(x)] for x in partitions(n, n)]} for n in range(1, LARGEST + 1)],
        "splits": [{"sets": m, "sum": b, "lists": [list(s) for s in partitions(m * b, m * b) if splits(s, (b,) * m)]} for m, b in SPLITS],
    }
    out.write_text(json.dumps(record) + "\n")
    print(f"{sum(len(r['values']) for r in record['least'])} starts; {[(r['sets'], r['sum'], len(r['lists'])) for r in record['splits']]}; {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
