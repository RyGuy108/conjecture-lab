"""List all R(n)-fixed points for n = 1, ..., 16, for verify.py.

Run from the repo root: uv run python problems/two_periodic_distance_sets/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def good(i: int, j: int, k: int, n: int) -> bool:
    """Are there vectors with i and j ones whose sum modulo 2 has k ones?"""
    return (i + j + k) % 2 == 0 and i + j + k <= 2 * n and i <= j + k and j <= i + k and k <= i + j


def tables(n: int) -> list[list[int]]:
    """For all pairs a, b the k with (a, b, k) good, as bit masks with bit k for the number k."""
    return [[sum(1 << k for k in range(1, n + 1) if good(a, b, k, n)) if a and b else 0 for b in range(n + 1)] for a in range(n + 1)]


def far(mask: int, n: int, table: list[list[int]]) -> int:
    """T(S)."""
    near = mask
    chosen = [i for i in range(1, n + 1) if mask >> i & 1]
    for x, a in enumerate(chosen):
        for b in chosen[x:]:
            near |= table[a][b]
    return ((1 << (n + 1)) - 2) & ~near


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = []
    for n in range(1, 17):
        table = tables(n)
        everything = (1 << (n + 1)) - 2
        images = {far(mask, n, table) for mask in range(2, everything, 2)}  # fixed points are values of T
        found = [m for m in images if m and m != everything and far(far(m, n, table), n, table) == m]
        record.append(sorted([i for i in range(1, n + 1) if m >> i & 1] for m in found))
    out.write_text(json.dumps(record, separators=(",", ":")) + "\n")
    print([len(sets) for sets in record])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
