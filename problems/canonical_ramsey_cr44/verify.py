"""Independent check of result.json for canonical_ramsey_cr44.

Each recorded colouring is an n x n symmetric matrix of positive integers (colours) with zeros on
the diagonal. For every 4-set of vertices the check tries all 24 orderings v1..v4 against the
definition of an orderable colouring (the colour of v_i v_j, i < j, depends only on v_i) and counts
distinct colours for a rainbow K_4. A colouring with no orderable K_4 and no rainbow K_4 on n
vertices shows CR(4,4) >= n + 1. It does not use search.py or any other code in problems/.
Usage: python3 verify.py [file.json]
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
CLAIMED_N = 36
PERMS = list(itertools.permutations(range(4)))


def parse(entry: object) -> list[list[int]] | str:
    if not isinstance(entry, dict):
        return "entry is not an object"
    n, rows = entry.get("n"), entry.get("colours")
    if type(n) is not int or n < 1:
        return "n must be a positive integer"
    if not isinstance(rows, list) or len(rows) != n:
        return f"colours must be a list of n = {n} rows"
    for i, row in enumerate(rows):
        if not isinstance(row, list) or len(row) != n:
            return f"row {i} does not have n = {n} entries"
        for j, c in enumerate(row):
            if type(c) is not int:
                return f"entry ({i}, {j}) is not an integer"
            if i == j and c != 0:
                return f"diagonal entry ({i}, {i}) is not 0"
            if i != j and c < 1:
                return f"entry ({i}, {j}) is not a positive colour"
    for i in range(n):
        for j in range(i + 1, n):
            if rows[i][j] != rows[j][i]:
                return f"matrix is not symmetric at ({i}, {j})"
    return rows


def orderable(col: list[list[int]], q: tuple[int, int, int, int]) -> bool:
    """Some ordering v1..v4 of q has col[v_i][v_j] == col[v_i][v_k] for all i < j < k."""
    for p in PERMS:
        v = [q[p[0]], q[p[1]], q[p[2]], q[p[3]]]
        ok = True
        for i in range(4):
            for j in range(i + 1, 4):
                for k in range(j + 1, 4):
                    if col[v[i]][v[j]] != col[v[i]][v[k]]:
                        ok = False
        if ok:
            return True
    return False


def rainbow(col: list[list[int]], q: tuple[int, int, int, int]) -> bool:
    return len({col[a][b] for a, b in itertools.combinations(q, 2)}) == 6


def first_bad(col: list[list[int]]) -> tuple[tuple[int, int, int, int], str] | None:
    for q in itertools.combinations(range(len(col)), 4):
        if rainbow(col, q):
            return q, "rainbow"
        if orderable(col, q):
            return q, "orderable"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        return 1
    if not isinstance(data, dict):
        print("FAIL: top level is not an object", file=sys.stderr)
        return 1
    cols = data.get("colourings")
    if not isinstance(cols, list) or not cols:
        print("FAIL: no colourings", file=sys.stderr)
        return 1
    best = 0
    for entry in cols:
        rows = parse(entry)
        if isinstance(rows, str):
            print(f"FAIL: {rows}", file=sys.stderr)
            return 1
        bad = first_bad(rows)
        if bad is not None:
            print(f"FAIL: n = {len(rows)}: {bad[1]} K_4 on vertices {bad[0]}", file=sys.stderr)
            return 1
        best = max(best, len(rows))
        name = entry.get("name", "")
        print(f"ok: {name} colouring of K_{len(rows)} has no orderable K_4 and no rainbow K_4, so CR(4,4) >= {len(rows) + 1}")
    if path.resolve() == RECORDED.resolve() and best != CLAIMED_N:
        print(f"FAIL: largest recorded colouring has n = {best}, the claim says {CLAIMED_N}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
