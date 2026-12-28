"""Independently re-check pairs of M-matrices A, B of order n for which only n principal minors of order 2 of AB are positive.

Run from the repo root:
    uv run python problems/m_matrix_product_minors/verify.py            # result.json
    uv run python problems/m_matrix_product_minors/verify.py PATH       # another record, e.g. a control

The record is a list of pairs of matrices of whole numbers, of the orders 4, 5, 6, ... one after the other. For each pair the script checks with
fractions that both matrices have entries <= 0 off the diagonal and an inverse with entries >= 0, which is the definition of a nonsingular
M-matrix, computes AB and counts the pairs i < j for which the minor of the rows and columns i, j is positive, zero and negative. Exactly n must
be positive and none zero. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST = 20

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


def inverse(m: Matrix) -> list[list[Fraction]]:
    n = len(m)
    rows = [[Fraction(x) for x in row] + [Fraction(int(i == j)) for j in range(n)] for i, row in enumerate(m)]
    for i in range(n):
        at = next((j for j in range(i, n) if rows[j][i] != 0), None)
        if at is None:
            raise Refused("a matrix is singular")
        rows[i], rows[at] = rows[at], rows[i]
        pivot = rows[i][i]
        rows[i] = [Fraction(x, pivot) for x in rows[i]]
        for j in range(n):
            if j != i and rows[j][i]:
                factor = rows[j][i]
                rows[j] = [x - factor * y for x, y in zip(rows[j], rows[i], strict=True)]
    return [row[n:] for row in rows]


def is_m_matrix(m: Matrix) -> bool:
    n = len(m)
    return all(m[i][j] <= 0 for i in range(n) for j in range(n) if i != j) and all(x >= 0 for row in inverse(m) for x in row)


def check(record: object) -> str:
    need(type(record) is list and 1 <= len(record) <= MOST - 3, "the record must be a non-empty list")
    for n, entry in enumerate(record, start=4):
        need(type(entry) is dict and set(entry) == {"a", "b"}, f"order {n}: wrong keys")
        a, b = entry["a"], entry["b"]
        need(square_matrix(a, n) and square_matrix(b, n), f"order {n}: not two square matrices of whole numbers of this order")
        need(is_m_matrix(a) and is_m_matrix(b), f"order {n}: not two M-matrices")
        c = [[sum(a[i][h] * b[h][j] for h in range(n)) for j in range(n)] for i in range(n)]
        minors = [c[i][i] * c[j][j] - c[i][j] * c[j][i] for i in range(n) for j in range(i + 1, n)]
        need(0 not in minors, f"order {n}: a minor is zero")
        positive = sum(x > 0 for x in minors)
        need(positive == n, f"order {n}: {positive} minors are positive")
    return f"for every n from 4 to {len(record) + 3} there are nonsingular M-matrices A and B of order n for which exactly n principal minors of order 2 of AB are positive and the other n(n-3)/2 are negative"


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
