"""Write least odd dominating sets by the formulas of PROOF.md, and the graphs of its section 5, for verify.py.

Run from the repo root: uv run python problems/odd_domination_cycle_powers/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from math import gcd
from pathlib import Path

Edge = tuple[int, int]
LAST = 16  # largest order for the cycle powers
LAST_PAIR = 13  # largest order for the pairs of a graph and its complement
LAST_K = 5  # largest k for the periods


def two(n: int) -> int:
    """The exponent of 2 in n."""
    return (n & -n).bit_length() - 1


def even_one(k: int) -> int:
    return k if k % 2 == 0 else k + 1


def least(n: int, k: int) -> int:
    """Theorem A, for n >= 2k + 2."""
    if n % 2:
        return n // max(gcd(n, k), gcd(n, k + 1))
    even = even_one(k)
    return n // gcd(n, even) if two(n) <= two(even) else n // 2


def has_connected(n: int, k: int) -> bool:
    """Theorem C, for n >= 2k + 3; G(2k + 2, k) is a matching, where only one edge with a single vertex chosen would do."""
    if n == 2 * k + 2:
        return False
    return not (n % 8 == 0 and n >= 16 and k in (n // 2 - 2, n // 2 - 3) and (n, k) != (24, 9))


def comb(m: int, x: int, y: int, c: int, r: int) -> tuple[int, list[Edge]]:
    """The cycle on m vertices with the edge xy replaced by a path with r new vertices, each with a leaf, all of them joined to c."""
    edges = [(i, (i + 1) % m) for i in range(m)]
    if r:
        edges.remove((x, y))
        spine = [m + 2 * i for i in range(r)]
        path = [x, *spine, y]
        edges += zip(path, path[1:], strict=False)
        for s in spine:
            edges += [(s, s + 1), (s, c), (s + 1, c)]
    return m + 2 * r, edges


def odd_order(h: int) -> tuple[int, list[Edge]]:
    """A graph of odd order h >= 5 where only the whole vertex set is odd dominating, also in the complement."""
    return comb(5, 2, 3, 0, (h - 5) // 2) if h % 4 == 1 else comb(7, 5, 6, 3, (h - 7) // 2)


def with_twin(h: int, edges: list[Edge]) -> tuple[int, list[Edge]]:
    """Add a vertex joined to 0 and to all neighbours of 0."""
    return h + 1, [*edges, (0, h), *((v + w, h) for v, w in edges if 0 in (v, w))]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    powers = [
        {"n": n, "k": k, "least": least(n, k), "connected": has_connected(n, k)}
        for n in range(4, LAST + 1) for k in range(1, (n - 2) // 2 + 1)
    ]
    pairs = []
    for n in range(5, LAST_PAIR + 1):
        order, edges = odd_order(n) if n % 2 else with_twin(*odd_order(n - 1))
        sizes = (n, n) if n % 2 else (n - 1, n - 2)
        pairs.append({"n": order, "edges": sorted([min(e), max(e)] for e in edges), "least": sizes[0], "least_complement": sizes[1]})
    record = {"powers": powers, "pairs": pairs, "periods": [2 * k * (k + 1) for k in range(1, LAST_K + 1)]}
    print(f"{len(powers)} cycle powers, {len(pairs)} pairs, {LAST_K} periods")
    out.write_text(json.dumps(record) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
