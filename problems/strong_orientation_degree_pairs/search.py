"""Write the graph with 14 vertices and the graphs of the Theorem (PROOF.md) for b = 2 and 4, for verify.py.

Run from the repo root: uv run python problems/strong_orientation_degree_pairs/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

FOURTEEN = {
    0: (1, 2, 3, 5), 1: (2, 3), 2: (9,), 4: (7, 11, 12, 13), 5: (6, 7, 10, 13), 6: (10, 11, 12, 13), 7: (8, 9, 11), 8: (10, 11, 12, 13),
    9: (10, 11, 12, 13), 10: (11, 12), 12: (13,),
}  # fmt: skip


def ring(b: int) -> tuple[list[int], list[tuple[int, int]]]:
    """The graph of the Theorem: the sizes of the blobs (each with its vertex v_i at the end) and the edges."""
    d = b + 2
    edges, sizes, ports = [], [], []
    start = 0
    for i in range(1, b + 1):
        p = 2 * b + 2 * i
        m = 2 * p - 1
        edges += [(start + a, start + (a + step) % m) for a in range(m) for step in range(1, p // 2 + 1)]
        extra = (p - d - b) // 2
        edges += [(start + a, start + a + p - 1) for a in range(extra)]
        free = [a for a in range(m) if a >= extra and not p - 1 <= a < p - 1 + extra]
        edges += [(start + a, start + m) for a in free[:d]]
        ports.append([start + a for a in free[d : d + b]])
        sizes.append(m + 1)
        start += m + 1
    for i in range(b):
        edges += list(zip(ports[i][b // 2 :], ports[(i + 1) % b][: b // 2], strict=True))
    return sizes, sorted((min(e), max(e)) for e in edges)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = [{"connectivity": 2, "cells": [4, 10], "edges": [(a, b) for a, x in FOURTEEN.items() for b in x]}]
    for b in (2, 4):
        cells, edges = ring(b)
        record.append({"connectivity": b, "cells": cells, "edges": edges})
    out.write_text(json.dumps(record, separators=(",", ":")) + "\n")
    print([(sum(e["cells"]), len(e["edges"])) for e in record])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
