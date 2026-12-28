"""Independently re-check the finite part of PROOF.md on neighbourhoods in line graphs.

Run from the repo root:
    uv run python problems/line_graph_neighbourhoods/verify.py            # result.json
    uv run python problems/line_graph_neighbourhoods/verify.py PATH       # another record, e.g. a control

The script makes its own list of all graphs with at most 7 vertices up to isomorphism. It shows that the list is complete by counting: the sum of
n!/(number of automorphisms) over the graphs with n vertices must be 2^(n(n-1)/2). It tests line graphs from the definition, by looking for a
different 2-element set for each vertex such that two of the sets meet exactly if the vertices are adjacent. Then it checks that
  1. the roots in the record are connected graphs with n edges, one for each n = 7, ..., 20, 27, ..., 30, with a vertex of degree 1 and with the bound
     on the degrees that the induction in PROOF.md needs, and that their line graphs have pairwise nonisomorphic neighbourhoods;
  2. no line graph with 2 to 6 vertices has pairwise nonisomorphic neighbourhoods;
  3. the pairs in the record are, up to isomorphism, all pairs of a line graph G and a graph H that is not one, with at most 7 vertices and the
     same neighbourhoods.
Nothing is imported from this folder. A graph is a tuple of bit masks, one for each vertex, for the set of its neighbours.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from functools import cache
from itertools import combinations
from math import factorial
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
ORDERS = [*range(7, 21), *range(27, 31)]
LARGEST = 7
Graph = tuple[int, ...]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def members(mask: int) -> list[int]:
    return [i for i in range(mask.bit_length()) if mask >> i & 1]


@cache
def colours(g: Graph) -> tuple[tuple, tuple[int, ...]]:
    """An invariant of the graph and a colour for each vertex that every isomorphism respects, by repeated counting of neighbours."""
    now = [0] * len(g)
    history = []
    while True:
        signs = [(now[v], tuple(sorted(now[w] for w in members(g[v])))) for v in range(len(g))]
        kinds = sorted(set(signs))
        history.append(tuple(sorted(signs)))
        new = [kinds.index(s) for s in signs]
        if len(kinds) == len(set(now)):
            return tuple(history), tuple(new)
        now = new


def isomorphisms(g: Graph, h: Graph) -> Iterator[tuple[int, ...]]:
    """All isomorphisms from g to h, found one vertex at a time."""
    if colours(g)[0] != colours(h)[0]:
        return
    from_g, to_h = colours(g)[1], colours(h)[1]

    def extend(image: list[int]) -> Iterator[tuple[int, ...]]:
        v = len(image)
        if v == len(g):
            yield tuple(image)
            return
        for w in range(len(h)):
            if to_h[w] == from_g[v] and w not in image and all((g[v] >> u & 1) == (h[w] >> image[u] & 1) for u in range(v)):
                yield from extend([*image, w])

    yield from extend([])


def isomorphic(g: Graph, h: Graph) -> bool:
    return next(isomorphisms(g, h), None) is not None


def induced(g: Graph, mask: int) -> Graph:
    chosen = members(mask)
    return tuple(sum(1 << i for i, w in enumerate(chosen) if g[v] >> w & 1) for v in chosen)


class Kinds:
    """Numbers for the isomorphism classes of the graphs that are asked for."""

    def __init__(self) -> None:
        self.seen: dict[Graph, int] = {}
        self.examples: dict[tuple, list[tuple[Graph, int]]] = {}
        self.count = 0

    def number(self, g: Graph) -> int:
        if g not in self.seen:
            bucket = self.examples.setdefault(colours(g)[0], [])
            for h, k in bucket:
                if isomorphic(g, h):
                    self.seen[g] = k
                    break
            else:
                self.count += 1
                self.seen[g] = self.count
                bucket.append((g, self.count))
        return self.seen[g]


def neighbourhoods(g: Graph, kinds: Kinds) -> tuple[int, ...]:
    return tuple(sorted(kinds.number(induced(g, mask)) for mask in g))


@cache
def all_graphs(n: int) -> tuple[Graph, ...]:
    """All graphs with n vertices up to isomorphism, by adding a vertex in all ways, with the count as a proof that none is missing."""
    if n == 1:
        return ((0,),)
    buckets: dict[tuple, list[Graph]] = {}
    for g in all_graphs(n - 1):
        for mask in range(1 << (n - 1)):
            new = (*(g[v] | (mask >> v & 1) << (n - 1) for v in range(n - 1)), mask)
            bucket = buckets.setdefault(colours(new)[0], [])
            if not any(isomorphic(new, h) for h in bucket):
                bucket.append(new)
    found = tuple(g for bucket in buckets.values() for g in bucket)
    labelled = sum(factorial(n) // sum(1 for _ in isomorphisms(g, g)) for g in found)
    need(labelled == 1 << (n * (n - 1) // 2), f"the list of graphs with {n} vertices is not complete")
    return found


def is_line_graph(g: Graph) -> bool:
    """Is there a different 2-element set for each vertex such that two of them meet exactly if the vertices are adjacent?"""

    def extend(sets: list[tuple[int, int]], used: int) -> bool:
        v = len(sets)
        if v == len(g):
            return True
        for pair in [*combinations(range(used), 2), *((a, used) for a in range(used)), (used, used + 1)]:
            if all(len({*pair, *other}) == (3 if g[v] >> u & 1 else 4) for u, other in enumerate(sets)) and extend([*sets, pair], max(used, pair[1] + 1)):
                return True
        return False

    return extend([], 0)


def read_edges(value: object, what: str, vertices: int) -> list[tuple[int, int]]:
    need(type(value) is list and len(value) <= 40, f"{what}: a list of edges is wanted")
    out = []
    for e in value:
        need(type(e) is list and len(e) == 2 and all(type(x) is int and 0 <= x < vertices for x in e) and e[0] < e[1], f"{what}: an edge is a pair of vertices u < v")
        out.append((e[0], e[1]))
    need(len(set(out)) == len(out), f"{what}: an edge is given twice")
    return out


def from_edges(vertices: int, edges: list[tuple[int, int]]) -> Graph:
    out = [0] * vertices
    for u, v in edges:
        out[u] |= 1 << v
        out[v] |= 1 << u
    return tuple(out)


def line_graph(edges: list[tuple[int, int]]) -> Graph:
    return tuple(sum(1 << j for j, f in enumerate(edges) if f != e and set(e) & set(f)) for e in edges)


def check_roots(roots: object) -> None:
    need(type(roots) is list and len(roots) == len(ORDERS), "one root for each n = 7, ..., 20, 27, ..., 30 is wanted")
    for n, value in zip(ORDERS, roots, strict=True):
        edges = read_edges(value, f"root {n}", 31)
        need(len(edges) == n, f"root {n}: wrong number of edges")
        vertices = max(v for _, v in edges) + 1
        g = from_edges(vertices, edges)
        reached = 1
        for _ in range(vertices):
            for v in members(reached):
                reached |= g[v]
        need(reached == (1 << vertices) - 1, f"root {n}: not connected")
        degrees = [mask.bit_count() for mask in g]
        need(min(degrees) == 1, f"root {n}: no vertex of degree 1")
        need(max(degrees) <= (4 if n <= 11 else max(4, (n - 2) // 2) if n <= 20 else 12), f"root {n}: a degree is too large")
        parts = [induced(line, mask) for line in [line_graph(edges)] for mask in line]
        need(not any(isomorphic(x, y) for x, y in combinations(parts, 2)), f"root {n}: two neighbourhoods are isomorphic")


def check_pairs(pairs: object) -> int:
    need(type(pairs) is list and len(pairs) <= 20, "pairs must be a list")
    claimed = []
    for number, value in enumerate(pairs):
        need(type(value) is dict and set(value) == {"vertices", "line_graph", "not_line_graph"}, f"pair {number}: wrong keys")
        vertices = value["vertices"]
        need(type(vertices) is int and 1 <= vertices <= LARGEST, f"pair {number}: wrong number of vertices")
        claimed.append(tuple(from_edges(vertices, read_edges(value[key], f"pair {number}", vertices)) for key in ("line_graph", "not_line_graph")))
    kinds = Kinds()
    for n in range(1, LARGEST + 1):
        groups: dict[tuple[int, ...], tuple[list[Graph], list[Graph]]] = {}
        for g in all_graphs(n):
            listing = neighbourhoods(g, kinds)
            line = is_line_graph(g)
            need(not (line and 2 <= n <= 6 and len(set(listing)) == n), f"a line graph with {n} vertices has pairwise nonisomorphic neighbourhoods")
            groups.setdefault(listing, ([], []))[line].append(g)
        found = [(g, h) for others, lines in groups.values() for g in lines for h in others]
        given = [(g, h) for g, h in claimed if len(g) == n]
        need(len(found) == len(given), f"{len(found)} pairs with {n} vertices were found, and the record has {len(given)}")
        for g, h in found:
            need(sum(isomorphic(g, a) and isomorphic(h, b) for a, b in given) == 1, f"a pair with {n} vertices is not in the record")
    return len(claimed)


def check(record: object) -> tuple[int, int]:
    need(type(record) is dict and set(record) == {"roots", "pairs"}, "wrong keys")
    check_roots(record["roots"])
    number = check_pairs(record["pairs"])
    return number, min((p["vertices"] for p in record["pairs"]), default=0)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        number, least = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print("CLAIM: for each n = 7, ..., 20, 27, ..., 30 there is a connected line graph with n vertices and pairwise nonisomorphic neighbourhoods")
    print("CLAIM: there is no line graph with 2 to 6 vertices and pairwise nonisomorphic neighbourhoods")
    print(f"CLAIM: up to isomorphism, the number of pairs of a line graph and a graph that is not a line graph with at most {LARGEST} vertices and the same neighbourhoods is {number}, with least number of vertices {least}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
