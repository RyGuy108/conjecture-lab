"""Write strictly convex polygons with integer corners whose T_n/P^2 is close to the bound of PROOF.md, for verify.py.

Run from the repo root: uv run python problems/polygon_squared_distances/search.py [OUT]

n = 3: a nearly equilateral triangle. n >= 4: the limit triangle of PROOF.md, with n - 3 corners on a flat arc just outside its base.
"""

from __future__ import annotations

import json
import sys
from math import isqrt
from pathlib import Path

N_TO = 24
UNIT = 10**18
SPREAD = 10**12  # distance of neighbours on the arc
SAG = 10**11  # depth of the arc below the base


def polygon(n: int) -> list[list[int]]:
    """Counterclockwise corners. Base 2n(n-1) UNIT and perimeter 4n^2 UNIT in the limit, so the height is 2n UNIT sqrt(n)."""
    half = n * (n - 1) * UNIT
    height = isqrt(4 * n**3 * UNIT**2)
    extra = n - 3
    arc = [[SPREAD * (2 * i - extra + 1), (2 * i - extra + 1) ** 2 - SAG] for i in range(extra)]
    return [[-half, 0], *arc, [half, 0], [0, height]]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = {"margin_exponent": 7, "polygons": [polygon(n) for n in range(3, N_TO + 1)]}
    out.write_text(json.dumps(record) + "\n")
    print(f"wrote {N_TO - 2} polygons")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
