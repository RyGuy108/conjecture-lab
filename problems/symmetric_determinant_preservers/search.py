"""Write the record for verify.py: the numbers of maps on small spaces, and the example of a map that is not additive.

Run from the repo root: uv run python problems/symmetric_determinant_preservers/search.py [OUT]

The numbers are those of the maps a P A P^T with a^n det(P)^2 = 1: two pairs (a, P), (b, R) give the same map exactly if R = xP and a = x^2 b.
"""

from __future__ import annotations

import json
import sys
from math import prod
from pathlib import Path

CASES = [(2, 2), (3, 2), (4, 2), (3, 3)]
# Over the field with 4 elements 0, 1, 2 = w, 3 = w^2 = w + 1: k = w and P = diag(w^2, 1, 1), so k det P = 1.
EXAMPLE = {"k": 2, "p": [[3, 0, 0], [0, 1, 0], [0, 0, 1]]}


def number(q: int, n: int) -> int:
    group = prod(q**n - q**i for i in range(n))
    squares = q - 1 if q % 2 == 0 else (q - 1) // 2
    if n % 2 == 0:
        # det(P)^2 = a^(-n) has the solutions det P = +-a^(-n/2).
        pairs = (q - 1) * (group // (q - 1)) * (1 if q % 2 == 0 else 2)
    else:
        # a must be a square, a = b^2, and det P = +-b^(-n).
        pairs = squares * (group // (q - 1)) * (1 if q % 2 == 0 else 2)
    return pairs // (q - 1)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    counts = [[q, n, number(q, n)] for q, n in CASES]
    out.write_text(json.dumps({"counts": counts, "example": EXAMPLE}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
