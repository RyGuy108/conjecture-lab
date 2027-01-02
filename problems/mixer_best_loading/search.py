"""Write result.json: for some mixers, the first step at which the load 1001 1001 ... is the only best one.

Run from the repo root: uv run python problems/mixer_best_loading/search.py [OUT]

Each load is a vector of signs with sum 0 and first sign +. All loads are moved step by step until the pattern alone is best.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

STEP_PROBABILITIES = [[1, 4], [1, 8], [1, 16], [3, 10], [1, 3], [2, 5], [1, 2]]
CELLS = [4, 6, 8, 10, 12, 14]
MOST_CELLS_OTHERWISE = 10  # for step probabilities other than 1/4
ORDER_UP_TO = 16


def first_step(n: int, top: int, bottom: int) -> int:
    pattern = [1 if i % 4 in (0, 3) else -1 for i in range(n)]
    loads = [[1 if i in plus else -1 for i in range(n)] for others in combinations(range(1, n), n // 2 - 1) for plus in [{0, *others}]]
    start = loads.index(pattern)
    step = 0
    while True:
        step += 1
        loads = [
            [(bottom - 2 * top) * y[i] + top * (y[max(i - 1, 0)] + y[min(i + 1, n - 1)]) for i in range(n)]
            for y in loads
        ]
        size = [sum(v * v for v in y) for y in loads]
        if min(s for i, s in enumerate(size) if i != start) > size[start]:
            return step


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    rows = [
        [n, top, bottom, first_step(n, top, bottom)]
        for top, bottom in STEP_PROBABILITIES
        for n in CELLS
        if n <= MOST_CELLS_OTHERWISE or [top, bottom] == [1, 4]
    ]
    out.write_text(json.dumps({"order_up_to": ORDER_UP_TO, "first": rows}) + "\n")
    print(f"wrote {out.name}: {rows}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
