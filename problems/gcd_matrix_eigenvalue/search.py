"""Write the sums of the entries of some gcd matrices for verify.py.

Run from the repo root: uv run python problems/gcd_matrix_eigenvalue/search.py [OUT]

s_n - s_(n-1) is twice the sum of gcd(i, n) over i <= n, minus n; that sum is the sum of d phi(n/d) over the divisors d of n.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

LAST = 20000
SHOWN = [1, 2, 3, 10, 100, 503, 1000, 2000, 5000, 10000, 20000]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    phi = list(range(LAST + 1))
    for p in range(2, LAST + 1):
        if phi[p] == p:
            for m in range(p, LAST + 1, p):
                phi[m] -= phi[m] // p
    row = [0] * (LAST + 1)
    for d in range(1, LAST + 1):
        for k in range(1, LAST // d + 1):
            row[d * k] += d * phi[k]
    total, sums = 0, {}
    for n in range(1, LAST + 1):
        total += 2 * row[n] - n
        if n in SHOWN:
            sums[str(n)] = total
    out.write_text(json.dumps({"last": LAST, "sums": sums}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
