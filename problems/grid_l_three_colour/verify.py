"""Independently re-check the claimed result: an L-free 3-colouring of the n x n grid.

Run from the repo root:
    uv run python problems/grid_l_three_colour/verify.py            # the recorded result
    uv run python problems/grid_l_three_colour/verify.py PATH       # another input, e.g. a control

The input is JSON: {"n": n, "lower_bound": n + 1, "colouring": [row_0, ..., row_{n-1}]}, each row
a string of n characters from "012" (row index i, column index j). An L is
{(i, j), (i, j + t), (i + t, j + t)} with t >= 1 inside {0, ..., n-1}^2. Exit 0 only if every
check passes: then the colouring has no monochromatic L, so R_3(L) >= n + 1.

The check is a plain triple loop over (i, j, t) in integers. It does not import search.py,
lsw.c's output parser, or any other code in this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def check_record(rec: object) -> str | None:
    """Return None if rec is a valid L-free colouring record, else a reason."""
    if not isinstance(rec, dict):
        return "record is not an object"
    n = rec.get("n")
    if type(n) is not int or n < 1:
        return "n must be a positive int"
    if rec.get("lower_bound") != n + 1 or type(rec.get("lower_bound")) is not int:
        return "lower_bound must be the int n + 1"
    rows = rec.get("colouring")
    if not isinstance(rows, list) or len(rows) != n:
        return "colouring must be a list of n rows"
    grid: list[list[int]] = []
    for r in rows:
        if not isinstance(r, str) or len(r) != n or any(ch not in "012" for ch in r):
            return "each row must be a string of n characters from 012"
        grid.append([ord(ch) - ord("0") for ch in r])
    for i in range(n):
        for j in range(n):
            for t in range(1, n):
                if i + t >= n or j + t >= n:
                    break
                a = grid[i][j]
                if a == grid[i][j + t] and a == grid[i + t][j + t]:
                    return f"monochromatic L at (i, j, t) = ({i}, {j}, {t}), colour {a}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rec = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"verify.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    reason = check_record(rec)
    if reason is not None:
        print(f"verify.py: {path.name}: FAIL: {reason}", file=sys.stderr)
        return 1
    print(f"verify.py: {path.name}: OK, L-free 3-colouring of the {rec['n']} x {rec['n']} grid, "
          f"so R_3(L) >= {rec['lower_bound']}")
    print(f"CLAIM: R_3(L) >= {rec['lower_bound']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
