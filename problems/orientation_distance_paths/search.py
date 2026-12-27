"""Write colourings of the orientation distance graphs of paths, and small subgraphs that need as many colours, for verify.py.

Run from the repo root: uv run python problems/orientation_distance_paths/search.py [OUT]

An orientation of the path v_1 ... v_m is a string of m - 1 digits: digit i is 1 if edge i goes from v_i to v_(i+1). The colouring is the
one of PROOF.md, section 2, and the subgraph on nine orientations is the one of section 3.
"""

from __future__ import annotations

import json
import sys
from itertools import product
from pathlib import Path

LAST = 14  # vertices of the longest path


def other_end(x: str) -> str:
    """The same orientation, read from the other end of the path."""
    return "".join("10"[int(c)] for c in reversed(x))


def signs(x: str) -> list[int]:
    """s_1, ..., s_j of PROOF.md, for the reading in which the middle edge has digit 0."""
    j = len(x) // 2
    if x[j] == "1":
        x = other_end(x)
    return [int(x[i]) + int(x[-1 - i]) - 1 for i in range(j)]


def colour(x: str) -> int:
    s = signs(x)
    first = next((v for v in s if v), 1)
    return sum(s) % 2 + (2 if first < 0 else 0)


def lift(s: tuple[int, ...], edges: int) -> str:
    """The orientation in which edge i from the left and edge i from the right have the digits 00, 01 or 11 for s_i = -1, 0 or 1."""
    pairs = [*s, *[0] * (edges // 2 - len(s))]
    left = "".join("0" if v < 1 else "1" for v in pairs)
    right = "".join("0" if v < 0 else "1" for v in pairs)
    return left + "0" + right[::-1]


def entry(vertices: int) -> dict[str, object]:
    edges = vertices - 1
    classes = sorted({min(x, other_end(x)) for x in map("".join, product("01", repeat=edges))})
    colours = [colour(x) for x in classes]
    if vertices == 2:
        hard = ["0"]
    elif vertices == 4:
        colours = [{0: 0, 1: 1, 2: 1, 3: 2}[c] if any(signs(x)) else 0 for x, c in zip(classes, colours, strict=True)]
        hard = [lift((v,), edges) for v in (-1, 0, 1)]
    else:
        hard = [lift(s, edges) for s in product((-1, 0, 1), repeat=2)]
    names = {c: i for i, c in enumerate(sorted(set(colours)))}
    return {"vertices": vertices, "colours": len(names), "colouring": "".join(str(names[c]) for c in colours), "hard": hard}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = [entry(vertices) for vertices in range(2, LAST + 1, 2)]
    for x in record:
        print(f"path on {x['vertices']} vertices: {len(x['colouring'])} orientations, {x['colours']} colours")
    out.write_text(json.dumps(record) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
