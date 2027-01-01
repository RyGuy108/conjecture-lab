"""Compute the differences of PROOF_TOP_PAIR.md, Theorem 2, and write the record for verify_top_pair.py.

Run from the repo root: uv run python problems/ruin_time_least_variance/search_top_pair.py [OUT]

A state is the list of the positive fortunes in decreasing order. The richest player beats the second richest in every round until one player
has everything; the record gives the differences of the pairs that play, in increasing order.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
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


def differences(state: State) -> State:
    """The unit number s of the other players, highest units first, has some height m; it is won at the difference x_1 + s - m."""
    heights = sorted((m for fortune in state[1:] for m in range(1, fortune + 1)), reverse=True)
    return tuple(sorted(state[0] + s - m for s, m in enumerate(heights)))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("top_pair.json")
    record = [{"total": n, "differences": [[list(x), list(differences(x))] for x in partitions(n, n)]} for n in range(1, LARGEST + 1)]
    out.write_text(json.dumps(record) + "\n")
    print(f"{sum(len(r['differences']) for r in record)} states with at most {LARGEST} units; {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
