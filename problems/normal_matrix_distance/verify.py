"""Check an upper bound for the constant c of PROOF.md, Theorem 1, with whole numbers.

Run from the repo root:
    uv run python problems/normal_matrix_distance/verify.py            # result.json
    uv run python problems/normal_matrix_distance/verify.py PATH       # another record, e.g. a control

The record names positive integers w_0, ..., w_(n-1), not all equal, and with them the n x n matrix A with the entries A_(i,i+1) = w_i (indices mod n) and 0
elsewhere. A^n is w_0 ... w_(n-1) times the identity, so every eigenvalue has |lambda|^2 = P^(1/n) with P the product of the w_i^2, and
dep(A)^2 = S - n P^(1/n) with S the sum of the w_i^2.

It also holds integers y_i and a symmetric integer matrix G, all over the common denominator s. The script checks that
  1. G is positive definite, and s (sum w_i x_i x_(i+1))^2 + m^T G m, with m the vector of all x_i x_j, i <= j, has no coefficient larger than that of
     (sum y_i x_i^2)(sum x_i^2). So (sum w_i x_i x_(i+1))^2 <= (sum y_i x_i^2)(sum x_i^2)/s for all real x_i >= 0;
  2. S - Y >= (1 - b)(S - n P^(1/n)), where Y = (sum y_i)/s and b is the recorded bound.
For an orthonormal basis u of C^n, |<Au,u>| <= sum w_i |u_i||u_(i+1)|, so by 1 the sum of |<Au,u>|^2 over the basis is at most Y, and dist(A)^2 >= S - Y.
By 2, dist(A)^2 >= (1 - b) dep(A)^2, so the c of Theorem 1 is at most b (PROOF.md, Proposition 2). Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement
from math import prod
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"weights", "bound", "scale", "y", "gram"}
LARGEST = 10**9


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def integers(x: object, length: int, name: str) -> list[int]:
    need(type(x) is list and len(x) == length and all(type(v) is int and abs(v) <= LARGEST for v in x), f"{name}: {length} integers are needed")
    return x


def positive_definite(matrix: list[list[int]]) -> bool:
    """All leading principal minors are positive; fraction-free elimination, every division is exact."""
    a, before = [row[:] for row in matrix], 1
    for k in range(len(a)):
        if a[k][k] <= 0:
            return False
        for i in range(k + 1, len(a)):
            for j in range(k + 1, len(a)):
                a[i][j] = (a[i][j] * a[k][k] - a[i][k] * a[k][j]) // before
        before = a[k][k]
    return True


def check(record: object) -> Fraction:
    need(type(record) is dict and set(record) == KEYS, "wrong keys")
    w = record["weights"]
    need(type(w) is list and 3 <= len(w) <= 7, "3 to 7 weights are needed")
    n = len(w)
    integers(w, n, "weights")
    need(min(w) >= 1 and len(set(w)) > 1, "the weights must be positive and not all equal, or A is normal")
    p, q = integers(record["bound"], 2, "bound")
    need(0 < p < q, "the bound must lie between 0 and 1")
    s = record["scale"]
    need(type(s) is int and 1 <= s <= LARGEST, "the scale must be a positive integer")
    y = integers(record["y"], n, "y")

    monomials = list(combinations_with_replacement(range(n), 2))
    size = len(monomials)
    g = record["gram"]
    need(type(g) is list and len(g) == size, f"gram: {size} rows are needed")
    for row in g:
        integers(row, size, "a row of gram")
    need(all(g[a][b] == g[b][a] for a in range(size) for b in range(a)), "gram is not symmetric")
    need(positive_definite(g), "gram is not positive definite")

    # Coefficients of (sum y_i x_i^2)(sum x_j^2) - s (sum w_i x_i x_(i+1))^2 - m^T G m; a monomial is the sorted list of its four indices.
    left: Counter[tuple[int, ...]] = Counter()
    for i in range(n):
        for j in range(n):
            left[tuple(sorted((i, i, j, j)))] += y[i]
            left[tuple(sorted((i, (i + 1) % n, j, (j + 1) % n)))] -= s * w[i] * w[j]
    for a, first in enumerate(monomials):
        for b, second in enumerate(monomials):
            left[tuple(sorted(first + second))] -= g[a][b]
    for monomial, value in left.items():
        need(value >= 0, f"negative coefficient at the monomial {monomial}")

    bound, total = Fraction(p, q), sum(v * v for v in w)
    # 2. says (1 - b) n P^(1/n) >= Y - b S; both sides are raised to the power n if the right side is positive.
    right = Fraction(sum(y), s) - bound * total
    need(right <= 0 or ((1 - bound) * n) ** n * prod(v * v for v in w) >= right**n, "the numbers y do not give this bound")
    return bound


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        bound = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: the largest c for which Theorem 1 holds <= {bound}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
