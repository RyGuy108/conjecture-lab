"""Independently re-check the record on two-colourings with fractional defect (arXiv:1702.01442, Conjectures 1 and 3(b)).

Run from the repo root:
    uv run python problems/fractional_defect_two_colours/verify.py            # result.json
    uv run python problems/fractional_defect_two_colours/verify.py PATH       # another record, e.g. a control

The defect of a vertex v is the sum over its neighbours w of min(r(v), r(w)) + min(1 - r(v), 1 - r(w)). Checked with integers and Fractions:
  1. Outerplanar graphs. For every triangulation of a convex polygon with 3 <= n <= polygon_n_to vertices, the colouring of PROOF.md
     has every defect below 2. An outerplanar graph on n >= 3 vertices is a subgraph of such a triangulation, and the defects
     in a subgraph are no larger. For n <= 2 every defect is at most 1.
  2. Rook's graphs. Each recorded board (integers over a common denominator, entries between 0 and the denominator) has every defect
     below (m + n)/2 - 1, and the boards are one for each pair of odd 3 <= m <= n <= board_to except (3, 3).
The theorems for all graphs and all boards are the written proof; this script does not prove them. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"polygon_n_to", "polygons", "board_to", "boards"}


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


def triangulations(points: tuple[int, ...]) -> Iterator[list[tuple[int, int]]]:
    """Diagonals and sides of all triangulations of the polygon with these corners, without its side (first, last)."""
    if len(points) == 2:
        yield []
        return
    first, last = points[0], points[-1]
    for t in range(1, len(points) - 1):
        for left in triangulations(points[: t + 1]):
            for right in triangulations(points[t:]):
                yield [*left, *right, (first, points[t]), (points[t], last)]


def largest_defect(near: list[list[int]], r: list[Fraction]) -> Fraction:
    return max(sum(min(r[v], r[w]) + min(1 - r[v], 1 - r[w]) for w in near[v]) for v in range(len(r)))


def layered_colouring(near: list[list[int]]) -> list[Fraction]:
    """The colouring in the proof of Theorem 1."""
    n = len(near)
    layer = [0] + [n] * (n - 1)
    for _ in range(n):
        for v in range(1, n):
            layer[v] = 1 + min(layer[w] for w in near[v])
    keys = [(min([v] + [w for w in near[v] if layer[w] > layer[v]]), v) for v in range(n)]
    top = max(len(x) for x in near)
    small = {}
    value = Fraction(1, 4 * top)
    for _, v in sorted(keys, reverse=True):
        small[v] = value
        value *= Fraction(1, 2 * top + 2)
    return [1 - small[v] if layer[v] % 2 else small[v] for v in range(n)]


def check_polygons(n_to: int) -> int:
    count = 0
    for n in range(3, n_to + 1):
        for edges in triangulations(tuple(range(n))):
            near: list[list[int]] = [[] for _ in range(n)]
            for v, w in [*edges, (0, n - 1)]:
                near[v].append(w)
                near[w].append(v)
            need(largest_defect(near, layered_colouring(near)) < 2, f"a defect of 2 or more for the edges {edges}")
            count += 1
    return count


def check_board(board: object, m: int, n: int) -> None:
    need(type(board) is dict and set(board) == {"m", "n", "denominator", "rows"}, "wrong keys in a board")
    q, rows = board["denominator"], board["rows"]
    need(whole(board["m"]) and board["m"] == m and whole(board["n"]) and board["n"] == n, f"expected the board {m} x {n}")
    need(whole(q) and q > 0, "the denominator must be a positive integer")
    need(type(rows) is list and len(rows) == m and all(type(x) is list and len(x) == n for x in rows), f"{m} x {n}: wrong shape")
    need(all(whole(x) and 0 <= x <= q for row in rows for x in row), f"{m} x {n}: an entry is not an integer from 0 to {q}")
    for i in range(m):
        for j in range(n):
            x = rows[i][j]
            others = [rows[i][t] for t in range(n) if t != j] + [rows[t][j] for t in range(m) if t != i]
            defect = sum(min(x, y) + min(q - x, q - y) for y in others)
            need(2 * defect < q * (m + n - 2), f"{m} x {n}: the defect of cell ({i}, {j}) is too large")


def check(record: object) -> tuple[int, int]:
    need(type(record) is dict and set(record) == KEYS, "wrong keys")
    n_to, to = record["polygon_n_to"], record["board_to"]
    need(whole(n_to) and 3 <= n_to <= 10, "polygon_n_to must be an integer from 3 to 10")
    need(whole(to) and 5 <= to <= 25 and to % 2 == 1, "board_to must be an odd integer from 5 to 25")
    sizes = [(m, n) for m in range(3, to + 1, 2) for n in range(m, to + 1, 2) if (m, n) != (3, 3)]
    need(type(record["boards"]) is list and len(record["boards"]) == len(sizes), "wrong number of boards")
    for board, (m, n) in zip(record["boards"], sizes):
        check_board(board, m, n)
    need(whole(record["polygons"]) and check_polygons(n_to) == record["polygons"], "wrong number of triangulations")
    return n_to, to


def statements(n_to: int, to: int) -> list[str]:
    return [
        f"D(G,2) < 2 for every outerplanar graph G whose number of vertices is at most {n_to}",
        f"D(K_m [] K_n, 2) < (m+n)/2 - 1 for all odd m, n with (m,n) different from (3,3) and 3 <= m <= n <= {to}",
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        found = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for line in statements(*found):
        print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
