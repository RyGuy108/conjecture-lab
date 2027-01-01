"""Independently re-check graphs without a strongly connected orientation in which all degree pairs are different.

Run from the repo root:
    uv run python problems/strong_orientation_degree_pairs/verify.py            # result.json
    uv run python problems/strong_orientation_degree_pairs/verify.py PATH       # another record, e.g. a control

The degree pair of a vertex in an oriented graph is (outdegree, indegree). For each recorded graph, with its vertices divided into cells, the script
checks that the graph is simple, that for every d fewer than d vertices have degree d, and that it is b-connected (by looking for b paths without common
inner vertices between enough pairs of vertices). Then it checks that no orientation as in the title exists, by counting:

Suppose there is one. All outdegrees of vertices of degree d are different and between 1 and d - 1. If a degree d is full, that is, if there are d - 1
vertices of degree d, these outdegrees are 1, ..., d - 1 and their sum is d(d - 1)/2. Each recorded cell X contains exactly one vertex v whose degree
is not full, and for every full degree all vertices of this degree or none. Let r edges join X to the rest and let c of them leave X; as the
orientation is strongly connected, c is between 1 and r - 1. The outdegrees in X add up to the number of edges inside X plus c. This leaves at most r - 1
values for the outdegree of v. The script computes these values for all cells and tries to choose different values for vertices of the same degree.
If there is no choice, there is no orientation. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from collections import Counter, deque
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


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


def paths(near: list[set[int]], s: int, t: int, wanted: int) -> bool:
    """Are there so many paths from s to t without common inner vertices? One path more is found by a search that may undo steps."""
    before: dict[int, int] = {}  # the vertex before / after an inner vertex on its path
    after: dict[int, int] = {}
    first: set[int] = {t} if t in near[s] else set()
    last: set[int] = {s} if t in near[s] else set()
    for _ in range(wanted - len(first)):
        # states: (v, 0) = we come to v from outside its path, (v, 1) = we may leave v freely
        came: dict[tuple[int, int], tuple[int, int] | None] = {}
        queue: deque[tuple[int, int]] = deque()
        for w in near[s] - first:
            if w != t:
                came[w, 0] = None
                queue.append((w, 0))
        end = None
        while queue and end is None:
            v, free = queue.popleft()
            steps = []
            if not free and v in before:
                if before[v] != s:
                    steps.append((before[v], 1))  # undo the step into v
            else:
                if t in near[v] and v not in last:
                    end = (v, free)
                    break
                steps = [(w, 0) for w in near[v] if w not in (s, t) and after.get(v) != w]
                if free and v in before:
                    steps.append((v, 0))  # undo the passage through v itself
            for x in steps:
                if x not in came:
                    came[x] = (v, free)
                    queue.append(x)
        if end is None:
            return False
        # trace back and rebuild the set of steps
        walk = [end]
        while came[walk[-1]] is not None:
            walk.append(came[walk[-1]])  # type: ignore[arg-type]
        walk.reverse()
        arcs = {(a, b) for b, a in before.items()} | {(b, t) for b in last if b != s}
        arcs |= {(a, b) for a, b in after.items()}
        order = [s] + [v for v, _ in walk] + [t]
        for a, b in zip(order, order[1:], strict=False):
            if a == b:
                continue
            if (b, a) in arcs:
                arcs.remove((b, a))
            else:
                arcs.add((a, b))
        before = {b: a for a, b in arcs if b != t}
        after = {a: b for a, b in arcs if a != s}
        first = {b for a, b in arcs if a == s} | ({t} if t in near[s] else set())
        last = {a for a, b in arcs if b == t} | ({s} if t in near[s] else set())
        # check the paths from the definition
        seen: set[int] = set()
        starts = [b for a, b in arcs if a == s]
        for v in starts:
            while v != t:
                need(v not in seen and after[v] in near[v], "internal error in the search for paths")
                seen.add(v)
                v = after[v]
        need(len(starts) == len(set(starts)) and set(starts) <= near[s], "internal error in the search for paths")
    return sum(a == s for a in before.values()) + (t in near[s]) >= wanted


def connected(near: list[set[int]], b: int) -> bool:
    """Suppose fewer than b vertices separate the graph. One of the first b vertices, s, is not among them, and some t is on another side. So it is
    enough to look at all pairs of one of the first b vertices and another vertex."""
    n = len(near)
    return n > b and all(paths(near, s, t, b) for s in range(b) for t in range(n) if t != s)


def choose(options: list[list[int]]) -> bool:
    """Different values, one from each list? (Matching with exchange.)"""
    owner: dict[int, int] = {}

    def place(i: int, tried: set[int]) -> bool:
        for x in options[i]:
            if x not in tried:
                tried.add(x)
                if x not in owner or place(owner[x], tried):
                    owner[x] = i
                    return True
        return False

    return all(place(i, set()) for i in range(len(options)))


def check(record: object) -> list[tuple[int, int, int]]:
    need(type(record) is list and len(record) >= 1, "the record must be a non-empty list")
    out = []
    for entry in record:
        need(type(entry) is dict and set(entry) == {"connectivity", "cells", "edges"}, "wrong keys")
        b, cells, edges = entry["connectivity"], entry["cells"], entry["edges"]
        need(whole(b) and 1 <= b <= 10, "connectivity out of range")
        need(type(cells) is list and len(cells) >= 2 and all(whole(x) and x >= 1 for x in cells) and sum(cells) <= 400, "cells: a list of sizes is needed")
        n = sum(cells)
        need(type(edges) is list and all(type(e) is list and len(e) == 2 and all(map(whole, e)) and 0 <= e[0] < e[1] < n for e in edges), "bad edge")
        need(edges == sorted(edges) and len({tuple(e) for e in edges}) == len(edges), "edges must be different and in order")
        near: list[set[int]] = [set() for _ in range(n)]
        for v, w in edges:
            near[v].add(w)
            near[w].add(v)
        degree = [len(x) for x in near]
        have = Counter(degree)
        need(all(have[d] < d for d in have), "some degree d has d or more vertices")
        need(connected(near, b), f"the graph is not {b}-connected")
        full = {d for d in have if have[d] == d - 1}
        lists: dict[int, list[list[int]]] = {}
        start = 0
        for size in cells:
            cell = set(range(start, start + size))
            start += size
            special = [v for v in cell if degree[v] not in full]
            need(len(special) == 1, "a cell does not have exactly one vertex whose degree is not full")
            inside = Counter(degree[v] for v in cell if degree[v] in full)
            need(all(inside[d] == have[d] for d in inside), "a full degree is divided between cells")
            v = special[0]
            within = sum(len(near[w] & cell) for w in cell) // 2
            leaving = sum(len(near[w] - cell) for w in cell)
            rest = within - sum(d * (d - 1) // 2 for d in inside)
            values = [rest + c for c in range(1, leaving) if 1 <= rest + c < degree[v]]
            lists.setdefault(degree[v], []).append(values)
        need(not all(choose(x) for x in lists.values()), "the counting does not exclude an orientation")
        out.append((n, len(edges), b))
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rows = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(
        "CLAIM: b-connected graphs with fewer than d vertices of degree d for every d, and without a strongly connected orientation in which all degree "
        "pairs are different, as (vertices, edges, b): " + ", ".join(map(str, rows))
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
