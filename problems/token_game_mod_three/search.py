"""Find the exceptions to "the player to move loses exactly when 3 divides T" for small piles, and write the record for verify.py.

Run from the repo root: uv run python problems/token_game_mod_three/search.py [OUT]

A position is a tuple (a_1, ..., a_n): a_i piles of i tokens. Outcomes come from the rules by dynamic programming over T; verify.py does
the same with other code, on pile lists. BOUNDS are the totals that PROOF.md, section 3, needs.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from pathlib import Path

BOUNDS = {1: 30, 2: 30, 3: 54, 4: 72, 5: 96}


def positions(total: int, n: int) -> Iterator[tuple[int, ...]]:
    if n == 1:
        yield (total,)
        return
    for count in range(total // n + 1):
        for rest in positions(total - n * count, n - 1):
            yield (*rest, count)


def lower(position: tuple[int, ...], i: int) -> tuple[int, ...]:
    """One token from a pile of i tokens"""
    out = list(position)
    out[i - 1] -= 1
    if i > 1:
        out[i - 2] += 1
    return tuple(out)


def options(position: tuple[int, ...]) -> Iterator[tuple[int, ...]]:
    sizes = [i for i, count in enumerate(position, 1) if count]
    for x, i in enumerate(sizes):
        one = lower(position, i)
        yield one
        for j in sizes[x:]:
            # the second pile is one of the piles that were there before the move
            if j > i or position[i - 1] >= 2:
                yield lower(one, j)


def exceptions(n: int, bound: int) -> list[tuple[int, ...]]:
    lost: set[tuple[int, ...]] = set()
    before: set[tuple[int, ...]] = set()
    found = []
    for total in range(bound + 1):
        now = set()
        for position in positions(total, n):
            loses = not any(x in lost or x in before for x in options(position))
            if loses:
                now.add(position)
            if sum(position[::2]) >= 3 and loses != (total % 3 == 0):
                found.append(position)
        before, lost = lost, now
    return found


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = []
    for n, bound in BOUNDS.items():
        found = exceptions(n, bound)
        largest = max((sum(i * a for i, a in enumerate(x, 1)) for x in found), default=0)
        layers = sorted({x[-1] for x in found})
        print(f"n = {n}, T <= {bound}: {len(found)} exceptions, largest total {largest}, layers {layers}")
        record.append({"n": n, "bound": bound, "largest": largest, "exceptions": [list(x) for x in found]})
    out.write_text(json.dumps(record) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
