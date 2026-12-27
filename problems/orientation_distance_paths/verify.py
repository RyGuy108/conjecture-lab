"""Independently re-check chromatic numbers of the orientation distance graphs of paths with an even number of vertices.

Run from the repo root:
    uv run python problems/orientation_distance_paths/verify.py            # result.json
    uv run python problems/orientation_distance_paths/verify.py PATH       # another record, e.g. a control

The graph D_o(P) has one vertex for each orientation of the path P, where isomorphic orientations count as one. Two vertices are joined if
reversing one edge of the one orientation gives an orientation isomorphic to the other. An orientation is a string of digits, 1 for an edge
that points away from the end where the reading starts; read from the other end it is reversed and every digit changes.
For each path this script builds the graph from these rules and checks that
  1. the recorded colouring, given for the orientations in sorted order (each by the smaller of its two strings), is proper;
  2. the subgraph on the recorded orientations "hard" has no proper colouring with one colour less, by trying all of them.
So the number of colours is the chromatic number. For longer paths this is the written proof. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LONGEST = 16


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


def smaller_reading(x: int, edges: int) -> int:
    """x holds the digits, first edge in the highest place."""
    turned = 0
    for i in range(edges):
        turned = 2 * turned + 1 - (x >> i & 1)
    return min(x, turned)


def distance_graph(edges: int) -> dict[int, set[int]]:
    name = [smaller_reading(x, edges) for x in range(2**edges)]
    near: dict[int, set[int]] = {v: set() for v in name}
    for x, v in enumerate(name):
        for i in range(edges):
            w = name[x ^ 1 << i]
            if w != v:
                near[v].add(w)
                near[w].add(v)
    return near


def colourable(near: dict[int, set[int]], vertices: list[int], colours: int) -> bool:
    given: dict[int, int] = {}

    def extend(i: int) -> bool:
        if i == len(vertices):
            return True
        v = vertices[i]
        for c in range(colours):
            if all(given.get(w) != c for w in near[v]):
                given[v] = c
                if extend(i + 1):
                    return True
                del given[v]
        return False

    return extend(0)


def check(record: object) -> list[tuple[int, int]]:
    need(type(record) is list and 1 <= len(record) <= LONGEST // 2, "the record must be a non-empty list")
    out = []
    for k, entry in enumerate(record, 1):
        need(type(entry) is dict and set(entry) == {"vertices", "colours", "colouring", "hard"}, "wrong keys")
        vertices, colours, colouring, hard = (entry[key] for key in ("vertices", "colours", "colouring", "hard"))
        need(whole(vertices) and vertices == 2 * k, f"entry {k} must be for the path on {2 * k} vertices")
        need(whole(colours) and 1 <= colours <= 9, f"{vertices} vertices: bad number of colours")
        near = distance_graph(vertices - 1)
        order = sorted(near)
        need(type(colouring) is str and len(colouring) == len(order), f"{vertices} vertices: the colouring needs {len(order)} digits")
        need(all(c in "0123456789"[:colours] for c in colouring), f"{vertices} vertices: a colour is out of range")
        given = dict(zip(order, colouring, strict=True))
        need(all(given[v] != given[w] for v in near for w in near[v]), f"{vertices} vertices: the colouring is not proper")
        need(type(hard) is list and all(type(x) is str and len(x) == vertices - 1 and set(x) <= {"0", "1"} for x in hard), "hard: bad strings")
        chosen = [smaller_reading(int(x, 2), vertices - 1) for x in hard]
        need(1 <= len(chosen) <= 20 and len(set(chosen)) == len(chosen), "hard: 1 to 20 different orientations are needed")
        need(not colourable(near, chosen, colours - 1), f"{vertices} vertices: the orientations in hard need fewer than {colours} colours")
        out.append((vertices, colours))
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rows = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print("CLAIM: the orientation distance graphs of the paths on " + ", ".join(str(v) for v, _ in rows) + " vertices have chromatic numbers " + ", ".join(str(c) for _, c in rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
