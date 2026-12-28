"""Find the small graphs that PROOF.md needs and write them to result.json.

Run from the repo root: uv run python problems/line_graph_neighbourhoods/search.py [OUTPUT]

roots: for n = 7, ..., 20 and 27, ..., 30 a connected graph with n edges and a vertex of degree 1 in which no two edges have the same type, so
that its line graph has pairwise nonisomorphic neighbourhoods. The type of an edge uv is ({d(u), d(v)}, number of triangles at uv). They are
found by a random walk that moves one edge at a time.
pairs: all pairs (G, H) of graphs with at most 7 vertices and the same neighbourhoods where G is a line graph and H is not, from the list of
graphs in networkx.
"""

from __future__ import annotations

import json
import random
import sys
from itertools import combinations
from pathlib import Path

import networkx as nx
from networkx.generators.atlas import graph_atlas_g

ORDERS = [*range(7, 21), *range(27, 31)]


def degree_bound(n: int) -> int:
    """The largest degree that the induction in PROOF.md allows."""
    return 4 if n <= 11 else max(4, (n - 2) // 2) if n <= 20 else 12


def cost(vertices: int, edges: list[tuple[int, int]], bound: int) -> int:
    near: list[set[int]] = [set() for _ in range(vertices)]
    for u, v in edges:
        near[u].add(v)
        near[v].add(u)
    degree = [len(x) for x in near]
    if 0 in degree:
        return 99
    reached, waiting = {0}, [0]
    while waiting:
        for w in near[waiting.pop()] - reached:
            reached.add(w)
            waiting.append(w)
    types = set()
    for u, v in edges:
        types.add((*sorted((degree[u], degree[v])), len(near[u] & near[v])))
    return len(edges) - len(types) + 2 * (len(reached) < vertices) + (1 not in degree) + sum(max(0, d - bound) for d in degree)


def root(n: int) -> list[list[int]]:
    rng = random.Random(n)
    bound = degree_bound(n)
    least = next(v for v in range(2, n) if v * (v - 1) // 2 >= n)
    while True:
        vertices = least + rng.randrange(1, 5)
        pairs = list(combinations(range(vertices), 2))
        if len(pairs) < n:
            continue
        edges = set(rng.sample(pairs, n))
        now = cost(vertices, sorted(edges), bound)
        for _ in range(4000):
            if now == 0:
                return [list(e) for e in sorted(edges)]
            new = rng.choice(pairs)
            if new in edges:
                continue
            moved = edges - {rng.choice(sorted(edges))} | {new}
            then = cost(vertices, sorted(moved), bound)
            if then <= now or rng.getrandbits(3 * (then - now)) == 0:
                edges, now = moved, then


def is_line_graph(graph: nx.Graph) -> bool:
    for part in nx.connected_components(graph):
        if len(part) > 1:
            try:
                nx.inverse_line_graph(graph.subgraph(part).copy())
            except nx.NetworkXError:
                return False
    return True


def same_neighbourhoods(one: nx.Graph, other: nx.Graph) -> bool:
    left = [other.subgraph(other[v]) for v in other]
    for v in one:
        here = one.subgraph(one[v])
        found = next((x for x in left if nx.is_isomorphic(x, here)), None)
        if found is None:
            return False
        left.remove(found)
    return True


def pairs_up_to_seven() -> list[dict[str, object]]:
    groups: dict[tuple, tuple[list[nx.Graph], list[nx.Graph]]] = {}
    for graph in graph_atlas_g()[1:]:
        parts = [graph.subgraph(graph[v]) for v in graph]
        key = (len(graph), tuple(sorted((len(x), tuple(sorted(d for _, d in x.degree()))) for x in parts)))
        groups.setdefault(key, ([], []))[is_line_graph(graph)].append(graph)
    out = []
    for others, line_graphs in groups.values():
        for g in line_graphs:
            for h in others:
                if same_neighbourhoods(g, h):
                    out.append({"vertices": len(g), "line_graph": sorted(sorted(e) for e in g.edges()), "not_line_graph": sorted(sorted(e) for e in h.edges())})
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = {"roots": [root(n) for n in ORDERS], "pairs": pairs_up_to_seven()}
    lines = ",\n  ".join(json.dumps(x) for x in record["roots"])
    path.write_text(f'{{\n "roots": [\n  {lines}\n ],\n "pairs": {json.dumps(record["pairs"])}\n}}\n')
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
