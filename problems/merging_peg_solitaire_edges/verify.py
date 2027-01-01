"""Check merging peg solitaire on small graphs from the rules of the game.

Run from the repo root:
    uv run python problems/merging_peg_solitaire_edges/verify.py            # result.json
    uv run python problems/merging_peg_solitaire_edges/verify.py PATH       # another record, e.g. a control

Rules: every vertex of a connected graph but one holds a peg. If y is empty and x, z are two neighbours of y with pegs, the pegs on x and z may be
replaced by one peg on y. The graph is solvable if for some first empty vertex one can end with one peg. The record has two lists.

  tails: for each n the graph X_n, a clique on n - 6 vertices with a tail of 6 vertices, as a list of edges. The script checks that it has this
     form, that it is connected, counts its edges, and searches all positions that can be reached from every start: none has one peg.
  least: for each n the least k such that every connected graph with n vertices and k edges is solvable, and the graphs with k - 1 edges that are
     not solvable, up to isomorphism. The script finds all connected graphs on n vertices that are not solvable, from nothing: play on a spanning
     subgraph is also play on the graph, so taking away an edge from a graph that is not solvable, without losing the connection, gives
     another one. So all of them come from the trees that are not solvable by adding one edge at a time. The script builds all trees, adds edges,
     and keeps what is not solvable by a full search, until nothing is left.

Integers and bit masks only. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
Graph = tuple[int, ...]  # Graph[v] is the bit mask of the neighbours of v


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def bits(mask: int) -> list[int]:
    out = []
    while mask:
        low = mask & -mask
        out.append(low.bit_length() - 1)
        mask ^= low
    return out


def read_graph(n: int, edges: object) -> Graph:
    need(type(edges) is list, "a graph must be a list of edges")
    near = [0] * n
    for edge in edges:
        need(type(edge) is list and len(edge) == 2 and all(type(v) is int for v in edge), f"{edge}: an edge is a list of two integers")
        i, j = edge
        need(0 <= i < j < n, f"{edge}: an edge must be [i, j] with 0 <= i < j < {n}")
        need(not near[i] >> j & 1, f"{edge} is given twice")
        near[i] |= 1 << j
        near[j] |= 1 << i
    return tuple(near)


def size(g: Graph) -> int:
    return sum(row.bit_count() for row in g) // 2


def connected(g: Graph) -> bool:
    seen, last = 1, 1
    while last:
        new = 0
        for v in bits(last):
            new |= g[v]
        last = new & ~seen
        seen |= last
    return seen == (1 << len(g)) - 1


def solvable(g: Graph) -> bool:
    """Search every position that can be reached from every start. A position seen before, also from another start, is not searched again."""
    full = (1 << len(g)) - 1
    seen: set[int] = set()
    for start in sorted(range(len(g)), key=lambda v: -g[v].bit_count()):
        todo = [full ^ (1 << start)]
        while todo:
            pegs = todo.pop()
            if pegs & (pegs - 1) == 0:
                return True
            holes = full & ~pegs
            while holes:
                hole = holes & -holes
                holes ^= hole
                here = g[hole.bit_length() - 1] & pegs
                while here:
                    x = here & -here
                    here ^= x
                    rest = here
                    while rest:
                        z = rest & -rest
                        rest ^= z
                        new = pegs ^ x ^ z | hole
                        if new not in seen:
                            seen.add(new)
                            todo.append(new)
    return False


def standard(g: Graph) -> Graph:
    """The same graph with its vertices in a standard order: isomorphic graphs give the same result, by colour refinement and branching."""
    n = len(g)
    near = [bits(row) for row in g]
    best: list[Graph] = []

    def walk(colour: list[int]) -> None:
        kinds = len(set(colour))
        while kinds < n:
            seen = [(colour[v], sorted([colour[w] for w in near[v]])) for v in range(n)]
            order = sorted(range(n), key=seen.__getitem__)
            rank, new = 0, [0] * n
            for a, b in zip(order, order[1:], strict=False):
                rank += seen[a] != seen[b]
                new[b] = rank
            colour = new
            if rank + 1 == kinds:
                break
            kinds = rank + 1
        if kinds == n:
            rows = [0] * n
            for v in range(n):
                for w in near[v]:
                    rows[colour[v]] |= 1 << colour[w]
            best[:] = [min([*best, tuple(rows)])]
            return
        cell = min(c for c in colour if colour.count(c) > 1)
        tried: list[int] = []
        for v in range(n):
            # two vertices with the same other neighbours can be exchanged, so one of them is enough
            if colour[v] == cell and not any(g[v] & ~(1 << w) == g[w] & ~(1 << v) for w in tried):
                tried.append(v)
                walk([c + (c > cell or (c == cell and w != v)) for w, c in enumerate(colour)])

    walk([0] * n)
    return best[0]


def with_edge(g: Graph, i: int, j: int) -> Graph:
    rows = list(g)
    rows[i] |= 1 << j
    rows[j] |= 1 << i
    return tuple(rows)


def trees(n: int) -> set[Graph]:
    """All trees on n vertices up to isomorphism: every tree with n > 1 vertices has a leaf."""
    found: set[Graph] = {(0,)}
    for m in range(1, n):
        found = {standard(with_edge((*g, 0), v, m)) for g in found for v in range(m)}
    return found


def unsolvable(n: int) -> list[set[Graph]]:
    """The connected graphs on n vertices that are not solvable, with n - 1, n, n + 1, ... edges, up to isomorphism; the last set is empty."""
    levels = [{g for g in trees(n) if not solvable(g)}]
    while levels[-1]:
        seen: set[Graph] = set()
        new: set[Graph] = set()
        for g in levels[-1]:
            for j in range(n):
                for i in range(j):
                    if not g[i] >> j & 1:
                        h = standard(with_edge(g, i, j))
                        if h not in seen:
                            seen.add(h)
                            if not solvable(h):
                                new.add(h)
        levels.append(new)
    return levels


def check_tail(entry: object) -> int:
    need(type(entry) is dict and set(entry) == {"n", "edges"}, "a tail entry must have the keys n and edges")
    n = entry["n"]
    need(type(n) is int and 7 <= n <= 13, "n must be an integer from 7 to 13")
    g = read_graph(n, entry["edges"])
    m = n - 6
    clique = [[i, j] for j in range(m) for i in range(j)]
    tail = [[0, m], [m, m + 1], [m + 1, m + 2], [m + 2, m + 3], [m + 3, m + 4], [m + 3, m + 5]]
    need(sorted(entry["edges"]) == sorted(clique + tail), f"n = {n}: this is not X_n")
    need(connected(g), f"n = {n}: not connected")
    need(size(g) == (n - 6) * (n - 7) // 2 + 6, f"n = {n}: wrong number of edges")
    need(not solvable(g), f"n = {n}: solvable")
    return n


def check_least(entry: object) -> tuple[int, int]:
    need(type(entry) is dict and set(entry) == {"n", "k", "unsolvable"}, "a least entry must have the keys n, k and unsolvable")
    n, k, given = entry["n"], entry["k"], entry["unsolvable"]
    need(type(n) is int and 4 <= n <= 11, "n must be an integer from 4 to 11")
    need(type(k) is int and type(given) is list, "k must be an integer and unsolvable a list")
    graphs = [read_graph(n, edges) for edges in given]
    need(all(size(g) == k - 1 for g in graphs), f"n = {n}: a graph does not have k - 1 = {k - 1} edges")
    levels = unsolvable(n)
    true = n - 1 + len(levels) - 1
    need(k == true, f"n = {n}: the least k is not {k}")
    names = [standard(g) for g in graphs]
    need(len(set(names)) == len(names), f"n = {n}: two of the graphs are isomorphic")
    need(set(names) == levels[-2], f"n = {n}: these are not the graphs with {k - 1} edges that are not solvable")
    return n, k


def check(record: object) -> tuple[list[int], list[tuple[int, int]]]:
    need(type(record) is dict and set(record) == {"tails", "least"}, "the record must have the keys tails and least")
    need(all(type(part) is list for part in record.values()), "both parts must be lists")
    need(any(record.values()), "the record is empty")
    tails = [check_tail(entry) for entry in record["tails"]]
    need(len(set(tails)) == len(tails), "an n is given twice in tails")
    least = [check_least(entry) for entry in record["least"]]
    need(len({n for n, _ in least}) == len(least), "an n is given twice in least")
    return tails, least


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        tails, least = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"ok: X_n for n in {tails}; the least k as (n, k): {least}")
    if tails == list(range(7, 14)):
        print(
            "CLAIM: for n = 7, ..., 13 the graph X_n (a clique on n - 6 vertices, a path v0 w1 w2 w3 w4 with v0 in the clique, two leaves at w4) "
            "is connected, has C(n-6,2) + 6 edges and is not solvable"
        )
    if [n for n, _ in least] == list(range(4, 12)):
        print(
            f"CLAIM: the least k >= n - 1 such that every connected graph with n vertices and k edges is solvable is "
            f"{', '.join(str(k) for _, k in least)} for n = 4, ..., 11"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
