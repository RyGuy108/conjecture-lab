"""House-saturated graphs with few edges: enumeration, pendant triangles, and the four families.

    uv run python problems/house_saturation_even/search.py        # writes result.json, about 20 s

The house is the 5-cycle with one chord. A graph is house-saturated if it has no house and every
non-edge, when added, makes one. x(G) = 2e - 3(n - 1); for even n the graphs with x = 1 have
(3n - 2)/2 edges, which is sat(n, house) for n = 6 and every even n >= 10.

A graph is a tuple of adjacency bitmasks. `saturated_graphs(n, x_max)` lists, up to isomorphism, all
house-saturated graphs on n vertices with x <= x_max. It builds every connected house-free graph by
adding one vertex at a time: a house-saturated graph is connected, a connected graph has a vertex
whose removal leaves it connected, a subgraph of a house-free graph is house-free, and each added
vertex brings at least one edge, which bounds the edges of the smaller graphs.

The record holds the lists with x = 1 for n = 6, 8, 10 (complete, from this enumeration; n = 10 in
graph6), the lists for n = 12 and 14 (copied from problems/house_saturation/result.json, where they
come from an off-CI enumeration with nauty's geng), and the numbers of graphs of the families of
PROOF.md. verify.py repeats the enumeration for n = 6 and 8 only; check_lemmas.py repeats n = 10.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

Adj = tuple[int, ...]

HERE = Path(__file__).resolve().parent
ODD_RECORD = HERE.parent / "house_saturation" / "result.json"
SMALL_TO = 8
LISTED_FROM_HERE = 10
FAMILIES_TO = 16


def bits(mask: int) -> list[int]:
    out = []
    while mask:
        low = mask & -mask
        out.append(low.bit_length() - 1)
        mask ^= low
    return out


def edges(g: Adj) -> int:
    return sum(m.bit_count() for m in g) // 2


def excess(g: Adj) -> int:
    """x(G) = 2e - 3(n - 1)."""
    return 2 * edges(g) - 3 * (len(g) - 1)


def house_at(g: Adj | list[int], v: int) -> bool:
    """Is there a house through v? Every 5-cycle v a b c d is tried, with its five chords."""
    for a in bits(g[v]):
        for b in bits(g[a] & ~(1 << v)):
            for c in bits(g[b] & ~(1 << v | 1 << a)):
                for d in bits(g[c] & g[v] & ~(1 << a | 1 << b)):
                    if g[v] >> b & 1 or g[v] >> c & 1 or g[a] >> c & 1 or g[a] >> d & 1 or g[b] >> d & 1:
                        return True
    return False


def has_house(g: Adj) -> bool:
    return any(house_at(g, v) for v in range(len(g)))


def add_edge(g: Adj, u: int, v: int) -> list[int]:
    h = list(g)
    h[u] |= 1 << v
    h[v] |= 1 << u
    return h


def saturated(g: Adj) -> bool:
    if has_house(g):
        return False
    n = len(g)
    return all(g[u] >> v & 1 or house_at(add_edge(g, u, v), u) for u in range(n) for v in range(u + 1, n))


def keys(g: Adj) -> list[tuple]:
    """For each vertex an invariant of it: degree, triangles, vertices at distance 2, the same for its neighbours."""
    n = len(g)
    deg = [m.bit_count() for m in g]
    tri = [sum((g[v] & g[w]).bit_count() for w in bits(g[v])) for v in range(n)]
    out = []
    for v in range(n):
        ball = 0
        for w in bits(g[v]):
            ball |= g[w]
        far = (ball & ~g[v] & ~(1 << v)).bit_count()
        out.append((deg[v], tri[v], far, tuple(sorted((deg[w], tri[w]) for w in bits(g[v])))))
    return out


def isomorphic(g: Adj, h: Adj, kg: list[tuple] | None = None, kh: list[tuple] | None = None) -> bool:
    n = len(g)
    if n != len(h):
        return False
    kg = keys(g) if kg is None else kg
    kh = keys(h) if kh is None else kh
    if sorted(kg) != sorted(kh):
        return False
    cand = [[w for w in range(n) if kh[w] == kg[v]] for v in range(n)]
    order = sorted(range(n), key=lambda v: len(cand[v]))
    image: dict[int, int] = {}
    used = [False] * n

    def place(i: int) -> bool:
        if i == n:
            return True
        v = order[i]
        for w in cand[v]:
            if used[w] or any((g[v] >> x & 1) != (h[w] >> y & 1) for x, y in image.items()):
                continue
            image[v] = w
            used[w] = True
            if place(i + 1):
                return True
            del image[v]
            used[w] = False
        return False

    return place(0)


class Store:
    """Graphs up to isomorphism."""

    def __init__(self) -> None:
        self.buckets: dict[tuple, list[tuple[Adj, list[tuple]]]] = defaultdict(list)

    def add(self, g: Adj) -> bool:
        k = keys(g)
        bucket = self.buckets[tuple(sorted(k))]
        if any(isomorphic(g, h, k, kh) for h, kh in bucket):
            return False
        bucket.append((g, k))
        return True

    def graphs(self) -> list[Adj]:
        return [g for bucket in self.buckets.values() for g, _ in bucket]


def house_free(n: int, most: int) -> list[Adj]:
    """All connected house-free graphs on n vertices with at most `most` edges, up to isomorphism."""
    level: list[Adj] = [(0,)]
    for k in range(1, n):
        cap = most - (n - k - 1)
        store = Store()
        for g in level:
            room = cap - edges(g)
            for r in range(1, min(k, room) + 1):
                for nbrs in combinations(range(k), r):
                    mask = sum(1 << s for s in nbrs)
                    h = tuple(m | (1 << k if mask >> i & 1 else 0) for i, m in enumerate(g)) + (mask,)
                    if not house_at(h, k):
                        store.add(h)
        level = store.graphs()
    return level


def saturated_graphs(n: int, x_max: int) -> list[Adj]:
    """All house-saturated graphs on n >= 5 vertices with x <= x_max, up to isomorphism."""
    most = (3 * (n - 1) + x_max) // 2
    return [g for g in house_free(n, most) if saturated(g)]


# ---- pendant triangles ----


def pendant_triangles(g: Adj) -> list[tuple[int, int, int]]:
    """All (h, s, t) with s < t adjacent, of degree 2, and both adjacent to h."""
    out = []
    for h in range(len(g)):
        for s, t in combinations(bits(g[h]), 2):
            if g[s] == (1 << h | 1 << t) and g[t] == (1 << h | 1 << s):
                out.append((h, s, t))
    return out


def eligible(g: Adj, h: int) -> bool:
    """Every vertex is within distance 2 of h, and every edge at h lies in a triangle or a 4-cycle."""
    ball = g[h] | 1 << h
    for w in bits(g[h]):
        ball |= g[w]
    if ball != (1 << len(g)) - 1:
        return False
    for y in bits(g[h]):
        if g[h] & g[y]:
            continue
        if not any(g[a] & g[h] & ~(1 << y) for a in bits(g[y] & ~(1 << h))):
            return False
    return True


def add_triangle(g: Adj, h: int) -> Adj:
    n = len(g)
    out = list(g) + [1 << h | 1 << (n + 1), 1 << h | 1 << n]
    out[h] |= 1 << n | 1 << (n + 1)
    return tuple(out)


def remove(g: Adj, gone: tuple[int, ...]) -> Adj:
    keep = [v for v in range(len(g)) if v not in gone]
    return tuple(sum(1 << i for i, w in enumerate(keep) if g[v] >> w & 1) for v in keep)


def strip(g: Adj) -> Adj:
    """Take pendant triangles away until none is left."""
    while True:
        found = pendant_triangles(g)
        if not found:
            return g
        _, s, t = found[0]
        g = remove(g, (s, t))


# ---- the base graphs and the families of PROOF.md ----


def from_edges(n: int, pairs: list[tuple[int, int]]) -> Adj:
    g = [0] * n
    for a, b in pairs:
        g[a] |= 1 << b
        g[b] |= 1 << a
    return tuple(g)


# name: (number of vertices, edges, the two vertices that carry the triangles)
BASES: dict[str, tuple[int, list[tuple[int, int]], tuple[int, int]]] = {
    # h=0, g=1, r1..r3 = 2..4, l=5
    "D": (6, [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4), (2, 5)], (0, 1)),
    # z1..z4 = 0..3, l1=4, l2=5
    "Q": (6, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (0, 4), (1, 5)], (2, 3)),
    # p=0, q=1, c1=2, c2=3, y1=4, y2=5
    "R": (6, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 4), (4, 5), (5, 3)], (0, 1)),
    # w=0, y=1, h1..h4 = 2..5, x1=6, x2=7
    "B'": (8, [(0, 2), (0, 3), (0, 4), (0, 5), (1, 2), (1, 3), (1, 4), (1, 5), (0, 6), (6, 7), (7, 1)], (2, 2)),
}
# The two primitive graphs on 8 vertices with x = 1 that have no eligible vertex (PROOF.md, Section 6).
N1 = from_edges(8, [(0, 1), (0, 2), (0, 3), (0, 4), (0, 7), (1, 5), (2, 7), (3, 7), (4, 7), (5, 6), (6, 7)])
N2 = from_edges(8, [(0, 1), (0, 2), (0, 3), (0, 5), (0, 7), (1, 4), (2, 5), (2, 7), (3, 6), (4, 6), (5, 7)])


def base(name: str) -> Adj:
    n, pairs, _ = BASES[name]
    return from_edges(n, pairs)


def member(name: str, i: int, j: int) -> Adj:
    """The base graph with i pendant triangles at its first hub and j at its second."""
    g = base(name)
    first, second = BASES[name][2]
    for _ in range(i):
        g = add_triangle(g, first)
    for _ in range(j):
        g = add_triangle(g, second)
    return g


def families(n: int) -> list[tuple[str, Adj]]:
    """The graphs D(i,j), Q(i,j), R(i,j) with i >= j >= 0 and B'(i) on n vertices, with their names."""
    out = []
    if n >= 6 and n % 2 == 0:
        total = (n - 6) // 2
        for name in ("D", "Q", "R"):
            for j in range(total // 2 + 1):
                out.append((f"{name}({total - j},{j})", member(name, total - j, j)))
        if n >= 8:
            out.append((f"B'({(n - 8) // 2})", member("B'", (n - 8) // 2, 0)))
    return out


def name_of(g: Adj) -> str:
    for name, h in families(len(g)) + [("N1", N1), ("N2", N2)]:
        if isomorphic(g, h):
            return name
    return ""


def edge_list(g: Adj) -> list[list[int]]:
    return [[u, v] for u in range(len(g)) for v in bits(g[u]) if u < v]


def to_graph6(g: Adj) -> str:
    n = len(g)
    stream = [g[i] >> j & 1 for j in range(1, n) for i in range(j)]
    stream += [0] * (-len(stream) % 6)
    return chr(n + 63) + "".join(
        chr(63 + sum(bit << (5 - s) for s, bit in enumerate(stream[k:k + 6]))) for k in range(0, len(stream), 6)
    )


def from_graph6(code: str) -> Adj:
    n = ord(code[0]) - 63
    stream = [(ord(ch) - 63) >> s & 1 for ch in code[1:] for s in (5, 4, 3, 2, 1, 0)]
    g = [0] * n
    k = 0
    for j in range(1, n):
        for i in range(j):
            if stream[k]:
                g[i] |= 1 << j
                g[j] |= 1 << i
            k += 1
    return tuple(g)


def main(out: Path) -> None:
    small = []
    listed = []
    for n in range(6, LISTED_FROM_HERE + 1, 2):
        graphs = saturated_graphs(n, 1)
        fewer = [g for g in graphs if excess(g) < 1]
        exact = sorted(((name_of(g), g) for g in graphs if excess(g) == 1), key=lambda item: item[0])
        print(f"n = {n}: {len(exact)} house-saturated graphs with {(3 * n - 2) // 2} edges: "
              f"{', '.join(name or '?' for name, _ in exact)}; {len(fewer)} with fewer edges")
        if n <= SMALL_TO:
            small.append({
                "n": n,
                "edges": (3 * n - 2) // 2,
                "fewer": len(fewer),
                "graphs": [{"name": name, "edges": edge_list(g)} for name, g in exact],
            })
        else:
            assert not fewer
            listed.append({"n": n, "edges": (3 * n - 2) // 2, "graph6": sorted(to_graph6(g) for _, g in exact)})
    odd = json.loads(ODD_RECORD.read_text())
    listed += [{"n": row["n"], "edges": row["sat"], "graph6": row["graph6"]}
               for row in odd["large"] if row["n"] in (12, 14)]
    for row in listed:
        ours = [g for _, g in families(row["n"])]
        theirs = [from_graph6(code) for code in row["graph6"]]
        same = len(ours) == len(theirs) and all(any(isomorphic(g, h) for h in theirs) for g in ours)
        print(f"n = {row['n']}: the {len(theirs)} recorded graphs are the {len(ours)} graphs of the families: {same}")
    record = {
        "small_to": SMALL_TO,
        "small": small,
        "listed": listed,
        "families_to": FAMILIES_TO,
        "family_counts": [len(families(n)) for n in range(6, FAMILIES_TO + 1, 2)],
    }
    out.write_text(json.dumps(record, indent=1) + "\n")
    print(f"wrote {out.name}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "result.json")
