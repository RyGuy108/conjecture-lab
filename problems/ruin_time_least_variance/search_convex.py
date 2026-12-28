"""Compute the differences g_i of PROOF_CONVEX.md, Theorem 2, and write the record for verify_convex.py.

Run from the repo root: uv run python problems/ruin_time_least_variance/search_convex.py [OUT]

A state is the list of the positive fortunes in decreasing order. The richer player of a closest pair wins every round until one player has
everything; the record gives the differences of the pairs that play, in increasing order.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from functools import cache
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


@cache
def differences(state: State) -> State:
    if len(state) == 1:
        return ()
    g, k = min((state[k] - state[k + 1], k) for k in range(len(state) - 1))
    hands = list(state)
    hands[k] += 1
    hands[k + 1] -= 1
    return tuple(sorted((g, *differences(tuple(sorted((h for h in hands if h), reverse=True))))))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("convex.json")
    record = [{"total": n, "differences": [[list(x), list(differences(x))] for x in partitions(n, n)]} for n in range(1, LARGEST + 1)]
    out.write_text(json.dumps(record) + "\n")
    print(f"{sum(len(r['differences']) for r in record)} states with at most {LARGEST} units; {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
