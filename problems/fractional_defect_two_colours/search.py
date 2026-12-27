"""Write the record for verify.py: boards from the induction of PROOF.md, section 2, and the count of triangulations.

Run from the repo root: uv run python problems/fractional_defect_two_colours/search.py [POLYGON_N_TO] [BOARD_TO] [OUT]

The 3 x 5 board was found on 2026-12-26 by integer programming followed by a local search; here it is only the starting point.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import comb, lcm
from pathlib import Path

HALF = Fraction(1, 2)
Matrix = list[list[Fraction]]
BASE: Matrix = [[Fraction(x, 69) for x in row] for row in ([1, 69, 1, 4, 69], [69, 1, 69, 11, 28], [0, 0, 0, 69, 69])]


def transpose(matrix: Matrix) -> Matrix:
    return [list(column) for column in zip(*matrix)]


def defects(matrix: Matrix) -> list[Fraction]:
    columns = transpose(matrix)
    # a cell is counted once in its row and once in its column, with overlap 1 each time
    return [
        sum(1 - abs(x - y) for y in row) + sum(1 - abs(x - y) for y in columns[j]) - 2
        for row in matrix
        for j, x in enumerate(row)
    ]


def has_property(matrix: Matrix) -> bool:
    """P(m, n) of PROOF.md"""
    m, n = len(matrix), len(matrix[0])
    rows = [abs(sum(row) - n * HALF) for row in matrix]
    columns = [abs(sum(column) - m * HALF) for column in transpose(matrix)]
    return (
        max(defects(matrix)) < (m + n) * HALF - 1
        and max(rows + columns) < 3 * HALF
        and sum(x < HALF for x in rows) >= (m + 1) // 2
        and sum(x < HALF for x in columns) >= (n + 1) // 2
    )


def two_more_columns(matrix: Matrix) -> Matrix:
    """Lemma 5"""
    m, n = len(matrix), len(matrix[0])
    chosen = [i for i in range(m) if abs(sum(matrix[i]) - n * HALF) < HALF][: (m + 1) // 2]
    e = Fraction(1, 4)
    while True:
        out = [[*row, Fraction(i in chosen), Fraction(i not in chosen)] for i, row in enumerate(matrix)]
        out[chosen[0]][n:] = [1 - e, e]
        if has_property(out):
            return out
        e /= 4


def boards(to: int) -> list[dict[str, object]]:
    out = []
    start = BASE  # 3 x 5
    for m in range(3, to + 1, 2):
        matrix = start
        for n in range(max(m, 5), to + 1, 2):
            while len(matrix[0]) < n:
                matrix = two_more_columns(matrix)
            q = lcm(*(x.denominator for row in matrix for x in row))
            out.append({"m": m, "n": n, "denominator": q, "rows": [[int(x * q) for x in row] for row in matrix]})
        start = transpose(two_more_columns(transpose(start)))
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    n_to = int(args[0]) if args else 10
    to = int(args[1]) if len(args) > 1 else 11
    out = Path(args[2]) if len(args) > 2 else Path(__file__).with_name("result.json")
    count = sum(comb(2 * n - 4, n - 2) // (n - 1) for n in range(3, n_to + 1))  # Catalan numbers
    record = {"polygon_n_to": n_to, "polygons": count, "board_to": to, "boards": boards(to)}
    out.write_text(json.dumps(record) + "\n")
    print(f"wrote {out}: {count} triangulations, {len(record['boards'])} boards")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
