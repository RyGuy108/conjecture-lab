"""Independently re-check a claw-free graph that lies in no minimal claw-free graph, and hosts for small graphs.

Run from the repo root:
    uv run python problems/minimal_claw_free_hosts/verify.py            # result.json
    uv run python problems/minimal_claw_free_hosts/verify.py PATH       # another record, e.g. a control

A claw is an induced star with three leaves. A graph is minimal claw-free (m.c.f.) if it is claw-free, has no isolated vertex, and loses this property
"claw-free" whenever one edge is removed. A claw that appears when the edge ab is removed has a and b as leaves. So a claw-free graph without isolated
vertices is m.c.f. exactly if every edge ab has vertices w, x with w adjacent to a, b, x and x adjacent to neither a nor b.

"without": for each recorded graph G with an edge ab the script checks that G is claw-free and that ab has no such w, x in any claw-free graph that
contains G as an induced subgraph. For this it is enough to look at G with w and x, each of which is a vertex of G or a new one, with all possible
neighbours in G. So G is an induced subgraph of no m.c.f. graph, finite or infinite.

"hosts", "inside": for each recorded graph the script checks that the recorded map puts it as an induced subgraph into a recorded host, and that all
hosts are m.c.f. "largest" is a number N. The script lists all claw-free graphs with at most N vertices by adding one vertex after the other, keeps those
that are connected, have no two adjacent vertices with the same closed neighbourhood, have three independent vertices and are no line graphs, and checks
that all of them are among the recorded graphs. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations, permutations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
Near = list[int]  # neighbours of each vertex as a bit mask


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


def bits(mask: int) -> list[int]:
    return [v for v in range(mask.bit_length()) if mask >> v & 1]


def graph(vertices: object, edges: object, most: int) -> Near:
    need(whole(vertices) and 1 <= vertices <= most, "number of vertices out of range")
    need(type(edges) is list, "edges must be a list")
    need(all(type(e) is list and len(e) == 2 and all(map(whole, e)) and 0 <= e[0] < e[1] < vertices for e in edges), "bad edge")
    need(edges == sorted(edges) and len({tuple(e) for e in edges}) == len(edges), "edges must be different and in order")
    near = [0] * vertices
    for a, b in edges:
        near[a] |= 1 << b
        near[b] |= 1 << a
    return near


def claw_free(near: Near) -> bool:
    for mine in near:
        for a in bits(mine):
            rest = mine & ~near[a] & ~(1 << a)
            if any(rest & ~near[b] & ~(1 << b) for b in bits(rest)):
                return False
    return True


def with_vertex(near: Near, mask: int) -> Near:
    n = len(near)
    return [m | (mask >> v & 1) << n for v, m in enumerate(near)] + [mask]


def replaceable(near: Near, a: int, b: int) -> bool:
    """Are there w and x as above?"""
    apart = ~(near[a] | near[b] | 1 << a | 1 << b)
    return any(near[w] & apart for w in bits(near[a] & near[b]))


def minimal(near: Near) -> bool:
    return claw_free(near) and all(near) and all(replaceable(near, a, b) for a in range(len(near)) for b in bits(near[a]))


def excluded(near: Near, a: int, b: int) -> bool:
    if not claw_free(near) or not near[a] >> b & 1 or replaceable(near, a, b):
        return False
    n = len(near)
    options = [m for m in range(1 << n) if claw_free(with_vertex(near, m))]
    both = 1 << a | 1 << b
    for m in options:
        if m & both == both:  # w is new
            bigger = with_vertex(near, m)
            if replaceable(bigger, a, b):  # x in G
                return False
            if any(claw_free(with_vertex(bigger, t | 1 << n)) for t in options if not t & both):  # x is new
                return False
        elif not m & both and m & near[a] & near[b]:  # x is new, w in G
            return False
    return True


def independent_three(near: Near) -> bool:
    return any(not (near[a] >> b & 1 or near[a] >> c & 1 or near[b] >> c & 1) for a, b, c in combinations(range(len(near)), 3))


def connected(near: Near) -> bool:
    reached = 1
    while True:
        more = reached
        for v in bits(reached):
            more |= near[v]
        if more == reached:
            return reached == (1 << len(near)) - 1
        reached = more


def twins(near: Near) -> bool:
    return any(near[a] | 1 << a == near[b] | 1 << b for a, b in combinations(range(len(near)), 2))


def line_graph(near: Near) -> bool:
    """Krausz: the edges can be divided into complete subgraphs so that each vertex is in at most two of them."""
    n = len(near)

    def cover(left: Near, used: list[int]) -> bool:
        a = next((v for v in range(n) if left[v]), None)
        if a is None:
            return True
        b = bits(left[a])[0]
        if used[a] == 2 or used[b] == 2:
            return False
        others = [v for v in bits(left[a] & left[b]) if used[v] < 2]
        for size in range(len(others), -1, -1):
            for chosen in combinations(others, size):
                clique = [a, b, *chosen]
                mask = sum(1 << v for v in clique)
                if all(mask & ~(1 << v) & ~left[v] == 0 for v in clique):
                    less = [m & ~mask if mask >> v & 1 else m for v, m in enumerate(left)]
                    if cover(less, [u + (mask >> v & 1) for v, u in enumerate(used)]):
                        return True
        return False

    return cover(near, [0] * n)


def marks(near: Near) -> list[tuple[object, ...]]:
    """A value for each vertex that isomorphisms keep."""
    out: list[tuple[object, ...]] = [(m.bit_count(), sum((near[a] & m).bit_count() for a in bits(m))) for m in near]
    return [(out[v], tuple(sorted(out[w] for w in bits(m)))) for v, m in enumerate(near)]


def isomorphic(one: Near, two: Near) -> bool:
    first, second = marks(one), marks(two)
    n = len(one)

    def extend(images: list[int]) -> bool:
        v = len(images)
        if v == n:
            return True
        for w in range(n):
            if w not in images and first[v] == second[w] and all((one[v] >> u & 1) == (two[w] >> x & 1) for u, x in enumerate(images)):
                if extend([*images, w]):
                    return True
        return False

    return extend([])


class Classes:
    """Graphs up to isomorphism."""

    def __init__(self) -> None:
        self.table: dict[tuple[object, ...], list[Near]] = {}

    def add(self, near: Near) -> bool:
        same = self.table.setdefault((len(near), *sorted(marks(near))), [])
        if any(isomorphic(near, other) for other in same):
            return False
        same.append(near)
        return True

    def all(self) -> list[Near]:
        return [g for same in self.table.values() for g in same]


def leftover(near: Near) -> bool:
    return connected(near) and not twins(near) and independent_three(near) and not line_graph(near)


def leftovers(largest: int) -> list[Near]:
    out = Classes()
    level: list[Near] = [[0]]
    for n in range(2, largest + 1):
        after = Classes()
        for near in level:
            for mask in range(1 << (n - 1)):
                bigger = with_vertex(near, mask)
                if n < largest:
                    if claw_free(bigger):
                        after.add(bigger)
                elif mask and claw_free(bigger) and leftover(bigger):
                    out.add(bigger)
        level = after.all()
        for near in level:
            if leftover(near):
                out.add(near)
    return out.all()


def check(record: object) -> tuple[list[str], int, list[tuple[int, int]]]:
    need(type(record) is dict and set(record) == {"without", "largest", "hosts", "inside"}, "wrong keys")
    without, largest, hosts, inside = (record[k] for k in ("without", "largest", "hosts", "inside"))
    need(all(type(x) is list for x in (without, hosts, inside)) and whole(largest) and 1 <= largest <= 8, "a list is missing or largest is out of range")
    names = []
    for entry in without:
        need(type(entry) is dict and set(entry) == {"vertices", "edges", "edge"}, "without: wrong keys")
        near = graph(entry["vertices"], entry["edges"], 10)
        need(entry["edge"] in entry["edges"], "without: the edge is not in the graph")
        need(excluded(near, *entry["edge"]), "without: the graph has a claw, or the edge is not excluded")
        names.append(f"{len(near)} vertices with the edges " + " ".join(f"{a}{b}" for a, b in entry["edges"]))
    big = []
    for entry in hosts:
        need(type(entry) is dict and set(entry) == {"vertices", "edges"}, "hosts: wrong keys")
        big.append(graph(entry["vertices"], entry["edges"], 40))
        need(minimal(big[-1]), f"host {len(big) - 1} is not minimal claw-free")
    found = Classes()
    for i, entry in enumerate(inside):
        need(type(entry) is dict and set(entry) == {"vertices", "edges", "host", "map"}, "inside: wrong keys")
        near = graph(entry["vertices"], entry["edges"], largest)
        h, f = entry["host"], entry["map"]
        need(whole(h) and 0 <= h < len(big), "inside: no such host")
        need(type(f) is list and len(f) == len(near) and all(whole(x) and 0 <= x < len(big[h]) for x in f) and len(set(f)) == len(f), "inside: bad map")
        kept = all((near[a] >> b & 1) == (big[h][f[a]] >> f[b] & 1) for a, b in permutations(range(len(near)), 2))
        need(kept, f"inside: graph {i} is not induced in its host")
        need(leftover(near), f"inside: graph {i} is disconnected, has twins or no three independent vertices, or is a line graph")
        need(found.add(near), f"inside: graph {i} is there twice")
    have = {key: len(same) for key, same in found.table.items()}
    wanted = leftovers(largest)
    for near in wanted:
        need(not found.add(near), f"inside: a graph with {len(near)} vertices is missing")
    need(sum(have.values()) == len(wanted), "inside: too many graphs")
    sizes = sorted(len(g) for g in wanted)
    return names, largest, [(n, sizes.count(n)) for n in sorted(set(sizes))]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        names, largest, counts = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for name in names:
        print(f"CLAIM: claw-free, but not an induced subgraph of any minimal claw-free graph: the graph on {name}")
    print(
        f"CLAIM: every connected claw-free graph with at most {largest} vertices that has three independent vertices, no two adjacent vertices with the same "
        "closed neighbourhood, and is no line graph, is an induced subgraph of a minimal claw-free graph; there are, as (vertices, graphs): "
        + ", ".join(map(str, counts))
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
