"""Independent check of result.json for a013927_sorting_pairs (OEIS A013927).

Each solution is n and a list of boundaries b (1 <= b <= n-1); move k exchanges one card of pile
b with one card of pile b+1. The checker plays the moves on piles {1,1}, {2,2}, ..., {n,n},
choosing at each boundary to send the smallest card of the left pile right and the largest card
of the right pile left (any exchange of two cards is a legal move, so the choice only has to be
consistent), rejects an exchange of two equal cards, and checks that the piles end as {n,n}, ...,
{1,1}. A solution with exactly ceil(n(2n-1)/3) moves meets Winkler's lower bound, so it proves
a(n) = ceil(n(2n-1)/3). Integer arithmetic only; it does not use search.py.
Usage: python3 verify.py [file.json]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
CLAIMED = {29: 551, 35: 805}


def bound(n: int) -> int:
    """Winkler's lower bound ceil(n(2n-1)/3)."""
    return -((-n * (2 * n - 1)) // 3)


def check(entry: object) -> str | None:
    """Return None if entry is a solution at the bound, else the reason it is not."""
    if not isinstance(entry, dict):
        return "entry is not an object"
    n, moves = entry.get("n"), entry.get("moves")
    if type(n) is not int or not 2 <= n <= 200:
        return f"bad n={n!r}"
    if not isinstance(moves, list) or any(type(b) is not int for b in moves):
        return "moves must be a list of integers"
    if len(moves) != bound(n):
        return f"{len(moves)} moves, but the bound for n={n} is {bound(n)}"
    piles = [[i, i] for i in range(1, n + 1)]  # piles[i-1] is pile i
    for k, b in enumerate(moves):
        if not 1 <= b <= n - 1:
            return f"move {k}: boundary {b} out of range"
        left, right = piles[b - 1], piles[b]
        x, y = min(left), max(right)
        if x == y:
            return f"move {k}: exchanges two equal cards"
        left.remove(x)
        right.remove(y)
        left.append(y)
        right.append(x)
    for i in range(1, n + 1):
        if sorted(piles[i - 1]) != [n + 1 - i, n + 1 - i]:
            return f"pile {i} ends as {sorted(piles[i - 1])}, not two cards {n + 1 - i}"
    return None


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"FAIL: cannot read {path}: {e}")
        return 1
    sols = data.get("solutions") if isinstance(data, dict) else None
    if not isinstance(sols, list) or not sols:
        print("FAIL: no solutions")
        return 1
    found = {}
    for entry in sols:
        why = check(entry)
        if why is not None:
            print(f"FAIL: {why}")
            return 1
        found[entry["n"]] = len(entry["moves"])
        print(f"ok: a({entry['n']}) = {len(entry['moves'])} (solution at the bound)")
    if path == RECORDED and found != CLAIMED:
        print(f"FAIL: recorded solutions {found} differ from the claim {CLAIMED}")
        return 1
    print("PASS")
    for n, m in found.items():
        print(f"CLAIM: A013927: a solution of {m} moves for n = {n}, so a({n}) <= {m}, "
              f"and a({n}) = {m} given Winkler's lower bound")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
