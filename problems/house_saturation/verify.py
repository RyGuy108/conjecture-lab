"""Re-check result.json for house_saturation from the definition.

    uv run python problems/house_saturation/verify.py [PATH]            # a few seconds

The house is the 5-cycle p q r s t with the chord p r. A graph is house-saturated if no five of its
vertices carry these six edges and every pair that is not an edge would complete such a copy.
sat(n, house) is the least number of edges of a house-saturated graph on n vertices.

What is recomputed, for the bounds the record names:
  small     for n = 5..small_to: every connected house-free graph with at most `sat` edges is built
            by adding one vertex at a time; none with fewer edges is house-saturated, and those with
            exactly `sat` edges are, up to isomorphism, the recorded ones.
            (Connected is enough: a house has no bridge, so a graph with two components is never
            house-saturated. One vertex at a time is enough: a connected graph has a vertex whose
            removal leaves it connected, and house-free graphs stay house-free.)
  upper     for n = 5..upper_to: a graph with the claimed number of edges is built and tested.
  large     for n = small_to + 1, ...: each recorded graph is house-saturated with the claimed number
            of edges, none is recorded twice, and for odd n >= 9 they are the types T, K, B.
            That no other graph and no smaller number of edges occurs is NOT checked here
            (off-CI enumeration, RESULT.md).
  families  for odd n = 7..odd_to: all graphs of the types T, K and B of PROOF.md are built and
            tested, are pairwise non-isomorphic, and number odd_counts.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
Graph = list[set[int]]


class Bad(Exception):
    pass


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Bad(message)


def graph(n: int, edges: list) -> Graph:
    g: Graph = [set() for _ in range(n)]
    for e in edges:
        need(isinstance(e, list) and len(e) == 2 and all(type(x) is int for x in e), "an edge is a pair of integers")
        a, b = e
        need(0 <= a < n and 0 <= b < n and a != b and b not in g[a], "edge out of range, a loop or repeated")
        g[a].add(b)
        g[b].add(a)
    return g


def from_graph6(code: object) -> Graph:
    need(isinstance(code, str) and code != "" and all(63 <= ord(c) <= 126 for c in str(code)), "bad graph6 string")
    data = [ord(c) - 63 for c in str(code)]
    n = data[0]
    pairs = [[i, j] for j in range(n) for i in range(j)]
    need(n < 63 and len(data) == 1 + (len(pairs) + 5) // 6, "graph6 string of wrong length")
    stream = [d >> k & 1 for d in data[1:] for k in range(5, -1, -1)]
    need(not any(stream[len(pairs) :]), "graph6 string with nonzero padding")
    return graph(n, [p for p, bit in zip(pairs, stream) if bit])


def size(g: Graph) -> int:
    return sum(map(len, g)) // 2


def has_house(g: Graph) -> bool:
    """Look for p r, q joined to both, and a path r s t p that avoids q."""
    for p in range(len(g)):
        for r in g[p]:
            tops = g[p] & g[r]
            if tops:
                for s in g[r] - {p}:
                    for t in (g[s] & g[p]) - {r}:
                        if tops - {s, t}:
                            return True
    return False


def with_edge(g: Graph, a: int, b: int) -> Graph:
    h = [set(x) for x in g]
    h[a].add(b)
    h[b].add(a)
    return h


def is_saturated(g: Graph) -> bool:
    if has_house(g):
        return False
    return all(b in g[a] or has_house(with_edge(g, a, b)) for a, b in combinations(range(len(g)), 2))


def signature(g: Graph) -> list[int]:
    """Isomorphism-invariant numbers for the vertices, used to order and to compare graphs."""
    mark = [len(x) for x in g]
    for _ in range(4):
        rows = [(mark[v], tuple(sorted(mark[w] for w in g[v]))) for v in range(len(g))]
        rank = {r: i for i, r in enumerate(sorted(set(rows)))}
        mark = [rank[r] for r in rows]
    return mark


def same(g: Graph, h: Graph) -> bool:
    """Isomorphism test by matching vertices one at a time."""
    if len(g) != len(h) or size(g) != size(h):
        return False
    a, b = signature(g), signature(h)
    if sorted(a) != sorted(b):
        return False
    order = sorted(range(len(g)), key=lambda v: (a.count(a[v]), a[v], v))
    image: dict[int, int] = {}

    def go(i: int) -> bool:
        if i == len(order):
            return True
        v = order[i]
        for x in range(len(h)):
            if b[x] == a[v] and x not in image.values():
                if all((w in g[v]) == (y in h[x]) for w, y in image.items()):
                    image[v] = x
                    if go(i + 1):
                        return True
                    del image[v]
        return False

    return go(0)


def merge(graphs: list[Graph]) -> list[Graph]:
    """One graph from each isomorphism class."""
    buckets: dict[tuple, list[Graph]] = {}
    for g in graphs:
        m = signature(g)
        key = tuple(sorted((m[v], len(g[v]), tuple(sorted(m[w] for w in g[v]))) for v in range(len(g))))
        bucket = buckets.setdefault(key, [])
        if not any(same(g, h) for h in bucket):
            bucket.append(g)
    return [g for bucket in buckets.values() for g in bucket]


def house_free(n: int, most: int) -> list[Graph]:
    """All connected house-free graphs on n vertices with at most `most` edges, up to isomorphism."""
    level: list[Graph] = [[set()]]
    for k in range(1, n):
        cap = most - (n - 1 - k)  # each later vertex brings at least one edge
        grown = []
        for g in level:
            for d in range(1, min(k, cap - size(g)) + 1):
                for nbrs in combinations(range(k), d):
                    h = [set(x) for x in g] + [set(nbrs)]
                    for v in nbrs:
                        h[v].add(k)
                    if not has_house(h):
                        grown.append(h)
        level = merge(grown)
    return level


def formula(n: int) -> int:
    """The value stated for sat(n, house)."""
    return {5: 5, 8: 10}.get(n, (3 * (n - 1) + 1) // 2)


def triangles_at(g: Graph, v: int, count: int) -> Graph:
    g = [set(x) for x in g]
    for _ in range(count):
        a, b = len(g), len(g) + 1
        g += [{v, b}, {v, a}]
        g[v] |= {a, b}
    return g


def witness(n: int) -> Graph:
    if n == 5:
        return graph(5, [[i, (i + 1) % 5] if i < 4 else [0, 4] for i in range(5)])
    if n == 8:  # K_4 with a leaf at each vertex
        return graph(8, [[a, b] for a, b in combinations(range(4), 2)] + [[a, a + 4] for a in range(4)])
    if n % 2:
        return triangles_at([set()], 0, (n - 1) // 2)
    # vertex 0 joined to 1, 2, 3, 4; vertex 4 joined to 1, 2, 3; a leaf 5 at 1
    base = graph(6, [[0, 1], [0, 2], [0, 3], [0, 4], [1, 4], [2, 4], [3, 4], [1, 5]])
    return triangles_at(base, 0, (n - 6) // 2)


def families(n: int) -> list[Graph]:
    """Types T, K and B of PROOF.md for odd n >= 7."""
    out = []
    m = (n - 3) // 2
    for i in range(m + 1):
        for j in range(i + 1):
            if 0 <= m - i - j <= j:
                g = graph(3, [[0, 1], [0, 2], [1, 2]])
                out.append(triangles_at(triangles_at(triangles_at(g, 0, i), 1, j), 2, m - i - j))
    k4 = [[a, b] for a, b in combinations(range(4), 2)]
    out.append(triangles_at(graph(7, k4 + [[1, 4], [2, 5], [3, 6]]), 0, (n - 7) // 2))
    # w = 0 and y = 1 have the common neighbours 2, 3, 4 and the path 0 5 6 1
    b7 = graph(7, [[0, 2], [0, 3], [0, 4], [1, 2], [1, 3], [1, 4], [0, 5], [5, 6], [1, 6]])
    out.append(triangles_at(b7, 2, (n - 7) // 2))
    return out


def match_types(n: int, graphs: list[Graph]) -> None:
    """For odd n >= 7: the graphs are the types T, K, B, and for n = 7 one graph more (F)."""
    if n % 2 and n >= 7:
        made = families(n)
        extra = [g for g in graphs if not any(same(g, h) for h in made)]
        need(len(graphs) - len(extra) == len(made), f"n = {n}: a graph of type T, K or B is not recorded")
        need(len(extra) == (n == 7), f"n = {n}: extremal graphs that are not of type T, K or B")


def natural(record: dict, key: str) -> int:
    value = record.get(key)
    need(type(value) is int and value > 0, f"{key} must be a positive integer")
    return value


def check(record: object) -> list[str]:
    need(isinstance(record, dict), "the record must be an object")
    assert isinstance(record, dict)
    keys = {"small_to", "small", "upper_to", "odd_to", "odd_counts", "large"}
    need(set(record) == keys, "unexpected or missing keys")
    small_to, upper_to, odd_to = (natural(record, k) for k in ("small_to", "upper_to", "odd_to"))
    need(5 <= small_to <= 10 and small_to <= upper_to <= 60, "bounds outside what this script can check")
    need(7 <= odd_to <= 31 and odd_to % 2 == 1, "odd_to must be odd, from 7 to 31")

    small = record["small"]
    need(isinstance(small, list) and len(small) == small_to - 4, "small must have one entry for each n = 5..small_to")
    given = []
    for n, entry in enumerate(small, 5):
        need(isinstance(entry, dict) and set(entry) == {"n", "sat", "extremal"}, "bad entry in small")
        need(type(entry["n"]) is int and entry["n"] == n, "small entries must be in order of n")
        value = natural(entry, "sat")
        need(value == formula(n), f"n = {n}: recorded value is not the one claimed")
        need(isinstance(entry["extremal"], list) and entry["extremal"] != [], f"n = {n}: no extremal graph")
        graphs = []
        for edges in entry["extremal"]:
            need(isinstance(edges, list), "a graph is a list of edges")
            g = graph(n, edges)
            need(size(g) == value and is_saturated(g), f"n = {n}: a recorded graph is not extremal")
            need(not any(same(g, h) for h in graphs), f"n = {n}: a graph is recorded twice")
            graphs.append(g)
        given.append((n, value, graphs))

    large = record["large"]
    need(isinstance(large, list), "large must be a list")
    for n, entry in enumerate(large, small_to + 1):
        need(isinstance(entry, dict) and set(entry) == {"n", "sat", "graph6"}, "bad entry in large")
        need(type(entry["n"]) is int and entry["n"] == n, "large entries must follow small in order of n")
        need(natural(entry, "sat") == formula(n), f"n = {n}: recorded value is not the one claimed")
        need(isinstance(entry["graph6"], list) and entry["graph6"] != [], f"n = {n}: no graph")
        graphs = [from_graph6(code) for code in entry["graph6"]]
        for g in graphs:
            need(len(g) == n and size(g) == formula(n) and is_saturated(g), f"n = {n}: a recorded graph fails")
        need(len(merge(graphs)) == len(graphs), f"n = {n}: a graph is recorded twice")
        match_types(n, graphs)

    counts = record["odd_counts"]
    need(isinstance(counts, list) and len(counts) == (odd_to - 5) // 2, "odd_counts must cover n = 7, 9, ..., odd_to")
    for n, count in zip(range(7, odd_to + 1, 2), counts):
        made = families(n)
        need(type(count) is int and count == len(made), f"n = {n}: wrong number of graphs of types T, K, B")
        for g in made:
            need(len(g) == n and 2 * size(g) == 3 * (n - 1) and is_saturated(g), f"n = {n}: a family graph fails")
        need(len(merge(made)) == len(made), f"n = {n}: two family graphs are isomorphic")

    for n in range(5, upper_to + 1):
        g = witness(n)
        need(len(g) == n and size(g) == formula(n) and is_saturated(g), f"n = {n}: the construction fails")

    for n, value, graphs in given:
        found = [g for g in house_free(n, value) if is_saturated(g)]
        least = min(map(size, found), default=0)
        need(least == value, f"n = {n}: a house-saturated graph has only {least} edges")
        need(all(any(same(g, h) for h in graphs) for g in found), f"n = {n}: an extremal graph is not recorded")
        need(len(found) == len(graphs), f"n = {n}: enumeration found {len(found)} extremal graphs")
        match_types(n, graphs)

    values = ", ".join(str(v) for _, v, _ in given)
    orders = ", ".join(str(n) for n, _, _ in given)
    return [
        f"sat(n, house) = {values} for n = {orders}",
        f"sat(5, house) <= 5, sat(8, house) <= 10 and sat(n, house) <= ceil(3(n-1)/2) for every other n from 5 to {upper_to}",
        f"every graph of type T, K or B on n vertices is house-saturated with 3(n-1)/2 edges, for every odd n from 7 to {odd_to}",
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text())
        lines = check(record)
    except (Bad, OSError, ValueError, RecursionError) as error:
        print(f"REJECTED {path.name}: {error}")
        return 1
    for line in lines:
        print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
