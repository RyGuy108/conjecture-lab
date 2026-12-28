"""Independently re-check products of three totally positive sign equivalent matrices.

Run from the repo root:
    uv run python problems/totally_positive_sign_factors/verify.py            # result.json
    uv run python problems/totally_positive_sign_factors/verify.py PATH       # another record, e.g. a control

An entry has a matrix "a", three matrices "p", signs "e" and a positive fraction "scale" = [u, v]. With S = diag(1, -1, 1, ...) and
E = diag(e) the script checks, with whole numbers, that all minors of the three matrices are >= 0 (each minor by the expansion over permutations)
and that v S P1 S P2 S P3 E = u A. So A is the product of S P1, S P2 and (v/u) S P3 E, which are totally positive up to signs of rows and columns.
Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations, permutations
from math import prod
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST = 5

Matrix = list[list[int]]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def square_matrix(m: object, n: int) -> bool:
    return type(m) is list and len(m) == n and all(type(row) is list and len(row) == n and all(type(x) is int for x in row) for row in m)


def determinant(m: Matrix) -> int:
    n = len(m)
    total = 0
    for p in permutations(range(n)):
        turned = sum(p[i] > p[j] for i, j in combinations(range(n), 2))
        total += (-1) ** turned * prod(m[i][p[i]] for i in range(n))
    return total


def totally_positive(m: Matrix) -> bool:
    n = len(m)
    return all(
        determinant([[m[i][j] for j in columns] for i in rows]) >= 0
        for k in range(1, n + 1)
        for rows in combinations(range(n), k)
        for columns in combinations(range(n), k)
    )


def times(x: Matrix, y: Matrix) -> Matrix:
    n = len(x)
    return [[sum(x[i][h] * y[h][j] for h in range(n)) for j in range(n)] for i in range(n)]


def check(record: object) -> str:
    need(type(record) is list and 1 <= len(record) <= 50, "the record must be a non-empty list")
    seen: list[Matrix] = []
    for at, entry in enumerate(record):
        need(type(entry) is dict and set(entry) == {"a", "p", "e", "scale"}, f"entry {at}: wrong keys")
        a, p, e, scale = (entry[key] for key in ("a", "p", "e", "scale"))
        need(type(a) is list and 2 <= len(a) <= MOST and square_matrix(a, len(a)), f"entry {at}: a is not a square matrix of whole numbers")
        n = len(a)
        need(a not in seen, f"entry {at}: this matrix occurs twice")
        seen.append(a)
        need(type(p) is list and len(p) == 3 and all(square_matrix(m, n) for m in p), f"entry {at}: p must hold three matrices of the same order")
        need(type(e) is list and len(e) == n and all(type(x) is int and abs(x) == 1 for x in e), f"entry {at}: bad signs")
        need(type(scale) is list and len(scale) == 2 and all(type(x) is int and x > 0 for x in scale), f"entry {at}: bad scale")
        need(all(totally_positive(m) for m in p), f"entry {at}: a factor has a negative minor")
        first, second, third = ([[(-1) ** i * x for x in row] for i, row in enumerate(m)] for m in p)
        product = times(times(first, second), [[x * s for x, s in zip(row, e, strict=True)] for row in third])
        need([[scale[1] * x for x in row] for row in product] == [[scale[0] * x for x in row] for row in a], f"entry {at}: the product is another matrix")
    need([[0, 1], [1, 0]] in seen, "the matrix [[0, 1], [1, 0]] is missing")
    orders = [len(a) for a in seen]
    return f"{len(seen)} recorded integer matrices of the orders {min(orders)} to {max(orders)}, among them [[0, 1], [1, 0]], are products of three totally positive sign equivalent matrices"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        line = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
