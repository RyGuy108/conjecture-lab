"""Find the graphs in result.json and write the record.

    uv run python problems/merging_peg_solitaire_edges/search.py [OUT]                 # result.json, some seconds
    uv run python problems/merging_peg_solitaire_edges/search.py --levels 12           # all numbers of graphs that are not solvable, by edges

A graph is not solvable only if every connected graph with one edge less on the same vertices is not solvable. So the list for e + 1 edges is made
from the list for e edges by adding an edge. Before a search the program looks up some graphs with one edge less: if one is missing, the graph is solvable.
The search runs backwards from single pegs, for all starts at once; verify.py searches forwards. networkx is used only to write the trees.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import networkx as nx

Graph = tuple[int, ...]


def neighbours(mask: int) -> list[int]:
    return [v for v in range(mask.bit_length()) if mask >> v & 1]


def good_starts(g: Graph) -> int:
    """The bit mask of all y such that from a peg everywhere but on y one peg can be reached."""
    n = len(g)
    full = (1 << n) - 1
    seen = {1 << v for v in range(n)}
    todo = list(seen)
    out = 0
    while todo:
        pegs = todo.pop()
        for y in neighbours(pegs):
            free = neighbours(g[y] & ~pegs)
            for a, x in enumerate(free):
                for z in free[:a]:
                    old = pegs ^ (1 << y) | (1 << x) | (1 << z)
                    if old not in seen:
                        seen.add(old)
                        todo.append(old)
                        holes = full & ~old
                        if holes & (holes - 1) == 0:
                            out |= holes
    return out


def standard(g: Graph) -> Graph:
    n = len(g)
    best: list[Graph] = []

    def walk(colour: list[int]) -> None:
        while True:
            seen = [(colour[v], tuple(sorted(colour[w] for w in neighbours(g[v])))) for v in range(n)]
            ranks = {s: i for i, s in enumerate(sorted(set(seen)))}
            new = [ranks[s] for s in seen]
            if len(ranks) == len(set(colour)):
                break
            colour = new
        cells = [c for c in new if new.count(c) > 1]
        if not cells:
            rows = [0] * n
            for v in range(n):
                rows[new[v]] = sum(1 << new[w] for w in neighbours(g[v]))
            best.append(tuple(rows))
            return
        cell, tried = min(cells), []
        for v in range(n):
            if new[v] == cell and not any(g[v] & ~(1 << w) == g[w] & ~(1 << v) for w in tried):
                tried.append(v)
                walk([2 * c + (c == cell and w != v) for w, c in enumerate(new)])

    walk([0] * n)
    return min(best)


def flip(g: Graph, i: int, j: int) -> Graph:
    rows = list(g)
    rows[i] ^= 1 << j
    rows[j] ^= 1 << i
    return tuple(rows)


def is_connected(g: Graph) -> bool:
    seen = 1
    while True:
        more = seen
        for v in neighbours(seen):
            more |= g[v]
        if more == seen:
            return seen == (1 << len(g)) - 1
        seen = more


def may_be_unsolvable(g: Graph, before: set[Graph], most: int = 4) -> bool:
    asked = 0
    for i in range(len(g)):
        for j in neighbours(g[i] >> (i + 1) << (i + 1)):
            h = flip(g, i, j)
            if is_connected(h):
                if standard(h) not in before:
                    return False
                asked += 1
                if asked == most:
                    return True
    return True


def levels(n: int) -> list[set[Graph]]:
    """The connected graphs on n vertices that are not solvable, by the number of edges, from n - 1 on."""
    start = set()
    for tree in nx.nonisomorphic_trees(n):
        g = tuple(sum(1 << w for w in tree[v]) for v in range(n))
        if not good_starts(g):
            start.add(standard(g))
    out = [start]
    while out[-1]:
        seen: set[Graph] = set()
        new: set[Graph] = set()
        for g in out[-1]:
            for j in range(n):
                for i in range(j):
                    if not g[i] >> j & 1:
                        h = standard(flip(g, i, j))
                        if h not in seen:
                            seen.add(h)
                            if may_be_unsolvable(h, out[-1]) and not good_starts(h):
                                new.add(h)
        out.append(new)
    return out[:-1]


def edges(g: Graph) -> list[list[int]]:
    return [[i, j] for i in range(len(g)) for j in neighbours(g[i]) if i < j]


def tail_graph(n: int) -> list[list[int]]:
    m = n - 6
    clique = [[i, j] for i in range(m) for j in range(i + 1, m)]
    return clique + [[0, m], [m, m + 1], [m + 1, m + 2], [m + 2, m + 3], [m + 3, m + 4], [m + 3, m + 5]]


def record() -> dict[str, list[dict[str, object]]]:
    least = []
    for n in range(4, 12):
        found = levels(n)
        least.append({"n": n, "k": n - 1 + len(found), "unsolvable": sorted(edges(g) for g in found[-1])})
    return {"tails": [{"n": n, "edges": tail_graph(n)} for n in range(7, 14)], "least": least}


def write(data: dict[str, list[dict[str, object]]]) -> str:
    parts = []
    for key, rows in data.items():
        parts.append(f'  "{key}": [\n' + ",\n".join("    " + json.dumps(row) for row in rows) + "\n  ]")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["--levels"]:
        n = int(args[1])
        for e, graphs in enumerate(levels(n), n - 1):
            print(f"n = {n}, {e} edges: {len(graphs)} connected graphs that are not solvable")
        return 0
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    out.write_text(write(record()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
