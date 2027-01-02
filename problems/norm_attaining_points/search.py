"""Write 2 x 2 matrices with the directions in which they attain their norm from l_2 to l_p, for even p, for verify.py.

Run from the repo root: uv run python problems/norm_attaining_points/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import product
from math import gcd
from pathlib import Path

MATRICES = [[[1, 0], [0, 1]], [[1, 1], [1, -1]], [[2, 1], [1, 2]], [[2, 0], [0, 1]], [[1, 2], [2, -1]]]
LARGEST = 12  # all maxima of these matrices are at small whole numbers, as verify.py proves


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    directions = [(x, y) for x, y in product(range(LARGEST + 1), range(-LARGEST, LARGEST + 1)) if gcd(x, y) == 1 and (x > 0 or y > 0)]
    lines = []
    for s in MATRICES:
        for p in (4, 6, 8):
            value = {z: Fraction(sum((row[0] * z[0] + row[1] * z[1]) ** p for row in s), (z[0] ** 2 + z[1] ** 2) ** (p // 2)) for z in directions}
            best = max(value.values())
            lines.append("  " + json.dumps({"s": s, "p": p, "directions": [list(z) for z in directions if value[z] == best]}))
    out.write_text("[\n" + ",\n".join(lines) + "\n]\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
