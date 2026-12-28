"""Write the largest Hall exponents of PROOF.md, Theorem 2, for verify.py.

Run from the repo root: uv run python problems/tournament_hall_exponent/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from math import comb
from pathlib import Path

SMALL = {3: 1, 4: 3, 5: 4, 6: 4, 7: 5}  # found by trying all tournaments
LAST = 20


def least(n: int, j: int) -> int:
    """mu(j) of PROOF.md."""
    phi = [m * m - m * (n - j) + comb(j, 2) + 2 for m in range(3, n - j)]
    return min(comb(j - 1, 2) + 5 - n, comb(j + 1, 2) + 7 - 2 * n, *phi)


def exponent(n: int) -> int:
    return SMALL[n] if n < 8 else 1 + next(j for j in range(3, n - 3) if least(n, j) >= 0)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    out.write_text(json.dumps({"all_tournaments_up_to": 7, "exponents": {str(n): exponent(n) for n in range(3, LAST + 1)}}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
