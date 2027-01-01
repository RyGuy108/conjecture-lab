"""Write an order of the steps k = 2, 3, ... for the curve with the Fourier coefficients 5^(-|l|), for verify.py.

Run from the repo root: uv run python problems/curve_to_ellipse_steps/search.py [OUT]

The order is that of PROOF.md, section 4, with densities F that fall from 1 to 0 linearly in log t, over a length of 1.3. The record also
holds a place where the natural order 2, 3, 4, ... makes a coefficient large.
"""

from __future__ import annotations

import json
import sys
from math import floor, log, log10
from pathlib import Path

BASE = 5
LENGTH = 1.3
BLOCKS = 4
PARTS = 50


def block(start: int) -> list[int]:
    """The set S of section 4, step 2, for the density that is 1 up to `start`."""
    out, integral, k = [], 0.0, 2
    while True:
        cell = [1 - log(max(1.0, (k - 1 + (i + 0.5) / PARTS) / start)) / LENGTH for i in range(PARTS)]
        if cell[0] <= 0:
            return out
        before = floor(integral + 1e-9)
        integral += sum(max(0.0, x) for x in cell) / PARTS
        if floor(integral + 1e-9) > before:
            out.append(k)
        k += 1


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    order: list[int] = []
    ends = []
    for _ in range(BLOCKS):
        order += sorted(set(block(max(order, default=1) + 1)) - set(order), reverse=True)
        ends.append(len(order))
    top = 2 * max(order)
    size = [-l * log10(BASE) for l in range(top + 1)]
    worst = []
    for n, k in enumerate(order):
        left = [l for l in range(2, top + 1) if l not in order[: n + 1]]
        for l in left:
            size[l] += log10(abs(1 - l * l / k**2))
        worst.append(max(size[l] for l in left))
    marks = [[n, floor(-max(worst[n - 1 :]))] for n in ends]
    l = max(order)
    value, best = -l * log10(BASE), (-1e9, 0)
    for k in range(2, l):
        value += log10(l * l / k**2 - 1)
        best = max(best, (value, k))
    record = {"base": BASE, "order": order, "marks": marks, "natural": [l, best[1], floor(best[0])]}
    print(f"{len(order)} steps, largest {max(order)}; marks {marks}; natural order {record['natural']}")
    out.write_text(json.dumps(record) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
