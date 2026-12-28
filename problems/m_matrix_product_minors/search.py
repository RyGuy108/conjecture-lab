"""Write pairs of M-matrices for verify.py whose product has as few positive principal minors of order 2 as PROOF.md allows.

Run from the repo root: uv run python problems/m_matrix_product_minors/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

LAST = 12
SMALL = [
    ([[1, 0, 0, 0], [-1, 1, -5, 0], [-1, 0, 1, 0], [-1, -1, 0, 1]], [[1, -4, -4, -4], [0, 1, -5, 0], [0, 0, 1, -1], [0, 0, 0, 1]]),
    (
        [[1, 0, 0, 0, 0], [-1, 1, -6, 0, 0], [-1, 0, 1, 0, 0], [-1, -2, 0, 1, 0], [-1, -2, -2, 0, 1]],
        [[1, -8, -8, -8, -8], [0, 1, -7, 0, 0], [0, 0, 1, -4, -2], [0, 0, 0, 1, 0], [0, 0, 0, 0, 1]],
    ),
]


def family(n: int) -> tuple[list[list[int]], list[list[int]]]:
    """Section 3 of PROOF.md; the last n-3 columns of B are multiplied by 4, which makes all entries whole and keeps the signs of the minors."""
    s, t, big = n - 3, n * n, 2 * n**3
    a = [[int(i == j) for j in range(n)] for i in range(n)]
    b = [[int(i == j) for j in range(n)] for i in range(n)]
    for i in range(1, n):
        a[i][0] = -big
        b[0][i] = -big * (4 if i >= 3 else 1)
    a[1][2] = b[1][2] = -t
    for k in range(s):
        a[3 + k][1], a[3 + k][2], b[2][3 + k] = -1, -k, -4 * (s - k)
    return a, b


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    pairs = SMALL + [family(n) for n in range(6, LAST + 1)]
    out.write_text("[\n" + ",\n".join("  " + json.dumps({"a": a, "b": b}) for a, b in pairs) + "\n]\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
