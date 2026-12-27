"""Independently re-check the lists of exceptions in the token game "one token from one or from two piles".

Run from the repo root:
    uv run python problems/token_game_mod_three/verify.py            # result.json
    uv run python problems/token_game_mod_three/verify.py PATH       # another record, e.g. a control

A position with a_i piles of i tokens (1 <= i <= n) and T tokens is lost for the player to move if no move leads to a lost position.
For each recorded n this script finds the outcome of every position with T <= bound from the rules and checks:
  1. all piles even: lost; one or two odd piles: won;
  2. the recorded list is the list of all positions with at least three odd piles where "lost" and "3 divides T" differ;
  3. the bound is large enough for PROOF.md, section 3, so that by the lemmas there the list is complete for all T.
The lemmas are the written proof. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST = {1: 200, 2: 200, 3: 120, 4: 100, 5: 96}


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


def find_exceptions(n: int, bound: int) -> list[list[int]]:
    """Positions are numbers in base 256: digit i - 1 is the number of piles with i tokens."""
    unit = [0] + [256**i for i in range(n)]
    step = [0] + [(unit[i - 1] if i > 1 else 0) - unit[i] for i in range(1, n + 1)]  # one token less in a pile of i
    by_total: list[list[tuple[int, tuple[int, ...]]]] = [[] for _ in range(bound + 1)]

    def fill(i: int, total: int, code: int, counts: tuple[int, ...]) -> None:
        if i > n:
            by_total[total].append((code, counts))
            return
        for a in range((bound - total) // i + 1):
            fill(i + 1, total + a * i, code + a * unit[i], (*counts, a))

    fill(1, 0, 0, ())
    lost = [set() for _ in range(bound + 1)]
    found = []
    for total in range(bound + 1):
        one = lost[total - 1] if total >= 1 else set()
        two = lost[total - 2] if total >= 2 else set()
        for code, counts in by_total[total]:
            some = [i for i in range(1, n + 1) if counts[i - 1]]
            wins = (
                any(code + step[i] in one for i in some)
                or any(code + 2 * step[i] in two for i in some if counts[i - 1] >= 2)
                or any(code + step[i] + step[j] in two for i in some for j in some if i < j)
            )
            if not wins:
                lost[total].add(code)
            odd = sum(counts[::2])
            if odd <= 2:
                need(wins == (odd > 0), f"n = {n}: {counts} contradicts Theorem 1 (i) or (ii)")
            elif wins == (total % 3 == 0):
                found.append(list(counts))
    return found


def complete(n: int, bound: int, before: int, found: list[list[int]]) -> bool:
    """Is the list complete for all T by PROOF.md, section 3? `before` is the largest total for n - 1."""
    if n <= 2:
        return not found
    base = max(before, 4 * n)
    if n % 2 == 0:
        return bound * (n - 3) >= base * n
    layers = {x[-1] for x in found}
    first = next(j for j in range(3, bound) if j not in layers and j + 1 not in layers)
    return bound >= base + 6 * (first + 1) and all(j < first for j in layers)


def check(record: object) -> list[tuple[int, int, int]]:
    need(type(record) is list and 1 <= len(record) <= 5, "the record must be a list of at most five entries")
    out, before = [], 0
    for n, entry in enumerate(record, 1):
        need(type(entry) is dict and set(entry) == {"n", "bound", "largest", "exceptions"}, "wrong keys")
        bound, largest, listed = entry["bound"], entry["largest"], entry["exceptions"]
        need(whole(entry["n"]) and entry["n"] == n, f"entry {n} must be for n = {n}")
        need(whole(bound) and 0 <= bound <= MOST[n], f"n = {n}: bound must be an integer up to {MOST[n]}")
        found = find_exceptions(n, bound)
        need(type(listed) is list and all(type(x) is list and all(whole(a) for a in x) for x in listed), f"n = {n}: bad list")
        need(sorted(listed) == sorted(found), f"n = {n}: the list of exceptions differs from the computed one")
        top = max((sum(i * a for i, a in enumerate(x, 1)) for x in found), default=0)
        need(whole(largest) and largest == top, f"n = {n}: the largest total is {top}")
        need(complete(n, bound, before, found), f"n = {n}: the bound is too small for a complete list")
        out.append((n, len(found), top))
        before = top
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rows = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for n, count, top in rows:
        print(f"CLAIM: piles at most {n}, at least three odd piles: {count} exceptions, the largest with {top} tokens")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
