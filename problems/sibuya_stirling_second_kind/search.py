"""Look for a failure of Sibuya's (3.5) for Stirling numbers of the second kind, and write the record.

Run from the repo root: uv run python problems/sibuya_stirling_second_kind/search.py [N_TO] [OUT]

S(n, m) = (m-th difference of x^n at x = 0) / m!, from a table of differences. verify.py uses the recurrence instead.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def row(n: int) -> list[int]:
    """[S(n, 0), ..., S(n, n), 0]"""
    values = [x**n for x in range(n + 1)]
    out = []
    fact = 1
    for m in range(n + 1):
        fact *= max(m, 1)
        out.append(values[0] // fact)
        values = [b - a for a, b in zip(values, values[1:])]
    return [*out, 0]


def sides(n: int, s: list[int], m: int) -> tuple[int, int]:
    return (m - 1) ** 2 * (n - m) * s[m] ** 2, m * m * (n - m + 1) * s[m - 1] * s[m + 1]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    n_to = int(args[0]) if args else 300
    out = Path(args[1]) if len(args) > 1 else Path(__file__).with_name("result.json")
    small, below = [], []
    for n in range(3, n_to + 1):
        s = row(n)
        for m in range(2, n):
            left, right = sides(n, s, m)
            if left <= right:
                print(f"(3.5) fails at n = {n}, m = {m}")
                return 1
            d = n - m
            if (m == 2 and d <= 7) or (m == 3 and d <= 5):
                small.append([n, m, str(left), str(right)])
            # R(m, d) > f(m, d) of PROOF.md, multiplied by 2 m^2 (d+1) S(n, m)
            if 2 * m * m * (d + 1) * s[m - 1] <= (m - 1) * (m**3 - d * (m * m - m - 1)) * s[m]:
                below.append([n, m])
    record = {"n_from": 3, "n_to": n_to, "small_cases": small, "ratio_bound_fails": below}
    out.write_text(json.dumps(record, indent=1) + "\n")
    print(f"no failure for 3 <= n <= {n_to}; wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
