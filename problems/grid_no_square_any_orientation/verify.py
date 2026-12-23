"""Independently re-check recorded square-free subsets of the n x n grid (OEIS A240443).

Run from the repo root:
    python3 problems/grid_no_square_any_orientation/verify.py         # the recorded result.json
    python3 problems/grid_no_square_any_orientation/verify.py PATH    # another input, e.g. a control

Input JSON: {"witnesses": [{"n": int, "claim_size": int, "rows": [str, ...]}, ...]} with n rows of
n characters each, 'X' for a point (x, y) of S (row x, column y) and '.' otherwise. Exit 0 only if
every witness is well formed, has exactly claim_size points, and no four points of S are the
vertices of a square in any orientation. Two independent square tests, plain ints only:

1. side test: for every ordered pair p != q of S with v = q - p, the points q + rot(v) and
   p + rot(v), rot(a, b) = (-b, a), are not both in S (this finds each square as one of its
   directed sides);
2. diagonal test: for every unordered pair {p, r} of S with d = r - p, the other two corners
   (p + r - rot(d)) / 2 and (p + r + rot(d)) / 2 are integral exactly when p + r - rot(d) has even
   coordinates, and then they are not both in S.

Before any witness is read, the side test is run on the full grid for n = 1..8 and must count
4 * n^2 (n^2 - 1) / 12 directed sides (n^2 (n^2 - 1) / 12 squares, every orientation), so it is
known to see tilted squares. Does not import anything from this folder.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def side_hits(points: set[tuple[int, int]]) -> int:
    hits = 0
    for p, q in itertools.permutations(points, 2):
        vx, vy = q[0] - p[0], q[1] - p[1]
        if (q[0] - vy, q[1] + vx) in points and (p[0] - vy, p[1] + vx) in points:
            hits += 1
    return hits


def diagonal_square(points: set[tuple[int, int]]) -> tuple | None:
    for p, r in itertools.combinations(sorted(points), 2):
        dx, dy = r[0] - p[0], r[1] - p[1]
        sx, sy = p[0] + r[0], p[1] + r[1]
        ax, ay = sx + dy, sy - dx  # p + r - rot(d), rot(d) = (-dy, dx)
        if ax % 2 or ay % 2:
            continue
        bx, by = sx - dy, sy + dx
        if (ax // 2, ay // 2) in points and (bx // 2, by // 2) in points:
            return (p, r)
    return None


def self_test() -> str | None:
    for n in range(1, 9):
        full = {(x, y) for x in range(n) for y in range(n)}
        if side_hits(full) != 4 * (n * n * (n * n - 1) // 12):
            return f"side test miscounts the squares of the full {n} x {n} grid"
    if diagonal_square({(0, 1), (1, 3), (3, 2), (2, 0)}) is None:
        return "diagonal test misses a tilted square"
    return None


def check_witness(wit: object) -> str | None:
    if not isinstance(wit, dict) or set(wit) != {"n", "claim_size", "rows"}:
        return "witness must have exactly the keys n, claim_size, rows"
    n, claim, rows = wit["n"], wit["claim_size"], wit["rows"]
    if type(n) is not int or n < 1:
        return "n is not a positive int"
    if type(claim) is not int or claim < 0:
        return "claim_size is not a nonnegative int"
    if not isinstance(rows, list) or len(rows) != n:
        return f"n = {n}: need exactly {n} rows"
    pts: set[tuple[int, int]] = set()
    for x, row in enumerate(rows):
        if not isinstance(row, str) or len(row) != n or set(row) - {"X", "."}:
            return f"n = {n}: row {x} is not {n} characters of 'X' and '.'"
        pts.update((x, y) for y, c in enumerate(row) if c == "X")
    if len(pts) != claim:
        return f"n = {n}: {len(pts)} points, claim_size {claim}"
    if side_hits(pts):
        return f"n = {n}: side test finds a square"
    sq = diagonal_square(pts)
    if sq is not None:
        return f"n = {n}: diagonal test finds a square with diagonal {sq}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    err = self_test()
    if err:
        print(f"verify.py: self-test FAIL: {err}", file=sys.stderr)
        return 1
    try:
        wits = json.loads(path.read_text(encoding="utf-8"))["witnesses"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"verify.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    if not isinstance(wits, list) or not wits:
        print("verify.py: no witnesses", file=sys.stderr)
        return 1
    for wit in wits:
        reason = check_witness(wit)
        if reason:
            print(f"verify.py: FAIL ({path.name}): {reason}", file=sys.stderr)
            return 1
    summary = ", ".join(f"a({w['n']}) >= {w['claim_size']}" for w in wits)
    print(f"verify.py: OK ({path.name}): {summary}")
    for w in wits:
        print(f"CLAIM: A240443({w['n']}) >= {w['claim_size']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
