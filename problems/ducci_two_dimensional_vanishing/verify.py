"""Independently re-check the recorded two-dimensional Ducci identities, in exact integers.

Run from the repo root:
    uv run python problems/ducci_two_dimensional_vanishing/verify.py            # result.json
    uv run python problems/ducci_two_dimensional_vanishing/verify.py PATH       # another record, e.g. a control

D2 maps an n1 x n2 integer array a, indices read cyclically, to
    D2(a)[i][j] = |a[i][j] + a[i+1][j+1] - a[i+1][j] - a[i][j+1]|.
This script checks, from the record:
  1. the pattern P on the cylinder Z_4 x Z (rows mod 4, columns not wrapped): the column windows of
     P, D2(P), ..., D2^(steps-1)(P) are the recorded ones, and D2^steps(P) = factor * P shifted by
     (row_shift, col_shift), i.e. D2^steps(P)[i][j] = factor * P[i - row_shift][j - col_shift];
  2. for every n from n_from to n_to, the same identity for the 4 x n array P_n that wraps P onto n columns,
     computed directly on the torus (not through the projection lemma of PROOF.md);
  3. the 4 x 3 array A with D2^3(A) = 2 A;
  4. every recorded array with min(n1, n2) <= 2 has D2^2 = 0.
A factor of at least 2 with a non-zero array makes the D2-sequence unbounded: D2^(k*steps) = factor^k * (a shift).
Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"pattern", "steps", "factor", "row_shift", "col_shift", "windows", "n_from", "n_to", "three", "short"}
MOST_N = 200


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


def torus_step(a: list[list[int]]) -> list[list[int]]:
    rows, cols = len(a), len(a[0])
    out = []
    for i in range(rows):
        down = (i + 1) % rows
        line = []
        for j in range(cols):
            right = (j + 1) % cols
            line.append(abs(a[i][j] + a[down][right] - a[down][j] - a[i][right]))
        out.append(line)
    return out


def cylinder_step(cells: dict[tuple[int, int], int]) -> dict[tuple[int, int], int]:
    """D2 on Z_4 x Z for an array with finite support, kept as {(row, column): non-zero value}."""
    if not cells:
        return {}
    low = min(j for _, j in cells) - 1
    high = max(j for _, j in cells)
    out = {}
    for i in range(4):
        for j in range(low, high + 1):
            v = abs(
                cells.get((i, j), 0)
                + cells.get(((i + 1) % 4, j + 1), 0)
                - cells.get(((i + 1) % 4, j), 0)
                - cells.get((i, j + 1), 0)
            )
            if v:
                out[(i, j)] = v
    return out


def is_array(a: object) -> bool:
    return (
        type(a) is list
        and len(a) >= 1
        and all(type(r) is list and len(r) == len(a[0]) >= 1 and all(whole(x) for x in r) for r in a)
    )


def check(record: object) -> tuple[int, int, int, int, int, int]:
    need(type(record) is dict and set(record) == KEYS, f"the record must have exactly the keys {sorted(KEYS)}")
    for key in ("steps", "factor", "row_shift", "col_shift", "n_from", "n_to"):
        need(whole(record[key]), f"{key} must be an integer")
    steps, factor, rs, cs = record["steps"], record["factor"], record["row_shift"], record["col_shift"]
    need(1 <= steps <= 12, "steps must be between 1 and 12")
    need(factor >= 2, "the factor must be at least 2 for an unbounded sequence")
    pattern = record["pattern"]
    need(type(pattern) is list and pattern, "the pattern must be a non-empty list")
    cells: dict[tuple[int, int], int] = {}
    for cell in pattern:
        need(type(cell) is list and len(cell) == 3 and all(whole(x) for x in cell), "a pattern cell is [row, column, value]")
        i, j, v = cell
        need(0 <= i < 4 and v != 0 and (i, j) not in cells, "pattern rows are 0..3, values non-zero, cells distinct")
        cells[(i, j)] = v
    # 1. the cylinder
    windows = record["windows"]
    need(type(windows) is list and len(windows) == steps, "one column window for each of the first `steps` iterates")
    current = dict(cells)
    for w in windows:
        need(type(w) is list and len(w) == 2 and all(whole(x) for x in w), "a window is [first column, last column]")
        cols = [j for _, j in current]
        need(bool(cols) and [min(cols), max(cols)] == w, f"window {w} differs from the columns {min(cols, default=None)}..{max(cols, default=None)}")
        current = cylinder_step(current)
    target = {((i + rs) % 4, j + cs): factor * v for (i, j), v in cells.items()}
    need(current == target, "on the cylinder, D2^steps(P) is not factor times the shifted pattern")
    # 2. the tori
    n_from, n_to = record["n_from"], record["n_to"]
    need(n_from == 4 and n_from <= n_to <= MOST_N, f"n_from must be 4 and n_to at most {MOST_N}")
    for n in range(n_from, n_to + 1):
        need(len({j % n for _, j in cells}) == len({j for _, j in cells}), f"n = {n}: the pattern does not fit")
        a = [[0] * n for _ in range(4)]
        for (i, j), v in cells.items():
            a[i][j % n] += v
        b = a
        for _ in range(steps):
            b = torus_step(b)
        want = [[factor * a[(i - rs) % 4][(j - cs) % n] for j in range(n)] for i in range(4)]
        need(b == want, f"n = {n}: D2^steps(P_n) is not factor times the shifted P_n")
    # 3. the 4 x 3 array
    three = record["three"]
    need(type(three) is dict and set(three) == {"array", "steps", "factor"}, "three needs array, steps, factor")
    a3 = three["array"]
    need(is_array(a3) and len(a3) == 4 and len(a3[0]) == 3, "three.array must be a 4 x 3 integer array")
    need(any(x for r in a3 for x in r), "three.array must not be zero")
    need(whole(three["steps"]) and 1 <= three["steps"] <= 12, "three.steps must be between 1 and 12")
    need(whole(three["factor"]) and three["factor"] >= 2, "three.factor must be at least 2")
    b = a3
    for _ in range(three["steps"]):
        b = torus_step(b)
    need(b == [[three["factor"] * x for x in r] for r in a3], "D2^steps(A) is not factor times A for the 4 x 3 array")
    # 4. min(n1, n2) <= 2
    short = record["short"]
    need(type(short) is list and short, "short must be a non-empty list of arrays")
    for a in short:
        need(is_array(a) and min(len(a), len(a[0])) <= 2, "every array in short must have a side of length at most 2")
        need(torus_step(torus_step(a)) == [[0] * len(a[0]) for _ in a], f"D2^2 is not zero on {a}")
    return steps, factor, rs, cs, n_to, len(short)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        steps, factor, rs, cs, n_to, count = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: the recorded 4-row pattern P on Z_4 x Z satisfies D2^{steps}(P) = {factor} S(P), S shifting rows by {rs:+d} and columns by {cs:+d}")
    print(f"CLAIM: unbounded D2-sequences on 4 x n integer arrays, by explicit arrays a with D2^k(a) a shift of c a and c >= 2, for every n from 3 to {n_to}")
    print(f"checked: {count} recorded arrays with a side of length at most 2 vanish after two steps")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
