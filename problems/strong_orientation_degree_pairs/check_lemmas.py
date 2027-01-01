"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/strong_orientation_degree_pairs/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.strong_orientation_degree_pairs import search

Edges = list[tuple[int, int]]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def reach(n: int, arcs: Edges, start: int) -> set[int]:
    out: list[list[int]] = [[] for _ in range(n)]
    for a, b in arcs:
        out[a].append(b)
    seen, stack = {start}, [start]
    while stack:
        for w in out[stack.pop()]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return seen


def strong(n: int, arcs: Edges) -> bool:
    return len(reach(n, arcs, 0)) == n == len(reach(n, [(b, a) for a, b in arcs], 0))


def section_count(change: str = "") -> None:
    """Section 1: the sum of the outdegrees in a set X, for all orientations of random graphs with 4 and 5 vertices."""
    rng = random.Random(1)
    used = 0
    for _ in range(60):
        n = rng.choice((4, 5))
        edges = [e for e in combinations(range(n), 2) if rng.random() < 0.75]
        for turn in product((0, 1), repeat=len(edges)):
            arcs = [(b, a) if t else (a, b) for (a, b), t in zip(edges, turn, strict=True)]
            if change != "not strongly connected" and not strong(n, arcs):
                continue
            used += 1
            degree = Counter(v for e in edges for v in e)
            out = Counter(a for a, _ in arcs)
            need(all(1 <= out[v] < degree[v] for v in range(n)), "section 1, outdegrees")
            for size in range(1, n):
                for x in combinations(range(n), size):
                    inside = sum(a in x and b in x for a, b in edges)
                    border = sum((a in x) != (b in x) for a, b in edges)
                    need(1 <= sum(out[v] for v in x) - inside <= border - 1, "section 1, edges that leave X")
    need(used > 200, "section 1, too few examples")


def outdegrees(n: int, edges: Edges, change: str) -> bool:
    """Are there outdegrees, different for equal degrees, so that for every set of vertices but the whole one some edge leaves it and some edge enters it?
    Strongly connected orientations have this property. All sets are tried, not only the cells of the proof."""
    near = [0] * n
    for a, b in edges:
        near[a] |= 1 << b
        near[b] |= 1 << a
    degree = [x.bit_count() for x in near]
    inside = [0] * (1 << n)
    for x in range(1, 1 << n):
        v = x.bit_length() - 1
        inside[x] = inside[x ^ 1 << v] + (near[v] & x).bit_count()
    most = [sum(degree[v] for v in range(n) if x >> v & 1) - inside[x] for x in range(1 << n)]  # all edges with an end in x
    whole = (1 << n) - 1
    order = sorted(range(n), key=lambda v: degree[v])
    sets = {0: 0}

    def extend(i: int, sums: dict[int, int], used: frozenset[tuple[int, int]]) -> bool:
        if i == n:
            return True
        v = order[i]
        for value in range(1, degree[v]):
            if (degree[v], value) in used and change != "equal pairs allowed":
                continue
            more = {x | 1 << v: s + value for x, s in sums.items()}
            if all(inside[x] < s < most[x] or (x == whole and s == len(edges)) for x, s in more.items()):
                if extend(i + 1, sums | more, used | {(degree[v], value)}):
                    return True
        return False

    return extend(0, sets, frozenset())


def section_fourteen(change: str = "") -> None:
    """The graph with 14 vertices: degrees, and no fitting outdegrees at all, without use of the cells."""
    edges = [(a, b) for a, x in search.FOURTEEN.items() for b in x]
    if change == "edge 29 moved to 28":
        edges = [e if e != (2, 9) else (2, 8) for e in edges]
    degree = Counter(v for e in edges for v in e)
    need(Counter(degree.values()) == {2: 1, 3: 2, 4: 2, 5: 4, 6: 5} and degree[0] == degree[4] == 4, "14 vertices, degrees")
    need(len(edges) == 33 and [e for e in edges if e[0] < 4 <= e[1]] == [(0, 5), (2, 9)], "14 vertices, edges between the parts")
    need(sum(e[1] < 4 for e in edges) == 5 and sum(e[0] >= 4 for e in edges) == 26, "14 vertices, edges in the parts")
    need(not outdegrees(14, edges, change), "14 vertices, outdegrees")


def section_ring(change: str = "") -> None:
    """The Theorem: the construction for b = 2, 4, 6, 8."""
    for b in (2, 4, 6, 8):
        d = b + 2
        cells, edges = search.ring(b)
        n = sum(cells)
        need(len(set(edges)) == len(edges) and all(0 <= x < y < n for x, y in edges), "the Theorem, simple graph")
        degree = Counter(v for e in edges for v in e)
        have = Counter(degree.values())
        need(all(have[x] < x for x in have) and have[d] == b, "the Theorem, numbers of vertices of each degree")
        start = 0
        of = {}
        for i, size in enumerate(cells, 1):
            p = 2 * b + 2 * i
            cell = range(start, start + size)
            of.update(dict.fromkeys(cell, i))
            start += size
            count = Counter(degree[v] for v in cell)
            wanted = {d: 1, p: p - 1, p + 1: p if change != "one vertex fewer" else p - 1}
            need(count == wanted and have[p] == p - 1 and have[p + 1] == p, "the Theorem, degrees in a blob")
            circle = [e for e in edges if e[0] in cell and e[1] < start - 1 and (e[1] - e[0]) in (*range(1, p // 2 + 1), *range(2 * p - 1 - p // 2, 2 * p - 1))]
            need(set(Counter(v for e in circle for v in e).values()) == {p}, "the Theorem, circulant")
        links = [e for e in edges if of[e[0]] != of[e[1]]]
        need(len({v for e in links for v in e}) == 2 * len(links) == b * b, "the Theorem, ring edges are disjoint")
        between = Counter(tuple(sorted((of[x], of[y]))) for x, y in links)
        need(all(between[tuple(sorted((i, i % b + 1)))] == (b // 2 if b > 2 else 2) for i in range(1, b + 1)), "the Theorem, ring edges")


SECTIONS = {
    "section 1": (section_count, ["not strongly connected"]),
    "14 vertices": (section_fourteen, ["edge 29 moved to 28", "equal pairs allowed"]),
    "the Theorem": (section_ring, ["one vertex fewer"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
