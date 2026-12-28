"""Write the least numbers of k-linked pairs for small n, with point sets that reach them, for verify.py.

Run from the repo root: uv run python problems/monotone_linked_pairs/search.py [OUT]

The point sets are the ones of the source, section 2: k falling runs, as equal in size as possible, each one above and to the right of the one before.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

LAST = 7


def runs(n: int, k: int) -> list[int]:
    return [(n + i - 1) // k for i in range(1, k + 1)]


def heights(n: int, k: int) -> list[int]:
    out: list[int] = []
    for size in runs(n, k):
        out += range(len(out) + size - 1, len(out) - 1, -1)
    return out


def formula(n: int, k: int) -> int:
    """t(n, k) of the source."""
    return sum((s - k + 1) * (s - k) // 2 for s in runs(n, k)) if n > k * k else 0


def linked(p: list[int], k: int) -> list[set[int]]:
    """For each point the points on its left that are k-linked to it."""
    n = len(p)
    out: list[set[int]] = [set() for _ in p]
    for sign in (1, -1):
        for y in range(n):
            longest = [0] * n
            longest[y] = 1
            for x in range(y + 1, n):
                before = [longest[z] for z in range(y, x) if longest[z] and sign * (p[x] - p[z]) > 0]
                if before and sign * (p[x] - p[y]) > 0:
                    longest[x] = 1 + max(before)
                    if longest[x] > k:
                        out[x].add(y)
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = []
    for n in range(2, LAST + 1):
        for k in range(1, min(3, n - 1) + 1):
            p = heights(n, k)
            found = sum(map(len, linked(p, k)))
            if found != formula(n, k):
                raise SystemExit(f"n = {n}, k = {k}: {found} linked pairs, not {formula(n, k)}")
            print(f"n = {n}, k = {k}: {found}")
            record.append({"n": n, "k": k, "pairs": found, "heights": p})
    out.write_text(json.dumps(record) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
