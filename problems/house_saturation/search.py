"""Build result.json for house_saturation: small exact values, extremal graphs, families.

    uv run python problems/house_saturation/search.py [OUT.json]      # a few seconds

For n = 5..9 every connected house-free graph on n vertices with at most sat(n, house) edges is
made, one edge at a time: trees first, then every way to add an edge that leaves the graph
house-free. A connected graph with a cycle keeps connected when a cycle edge goes, and house-free
graphs stay house-free, so nothing is missed. Isomorphic copies are merged when a cheap labelling
finds them; copies it misses cost time only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LARGE = Path(__file__).with_name("offci") / "extremal_large.txt"  # output of sat_cover.c, see RESULT.md
SMALL = range(5, 10)
UPPER_TO = 40
ODD_TO = 21

Adj = tuple[int, ...]  # Adj[v] is the bit set of neighbours of v


def bits(mask: int) -> list[int]:
    out = []
    while mask:
        low = mask & -mask
        out.append(low.bit_length() - 1)
        mask ^= low
    return out


def makes_house(g: Adj, u: int, v: int) -> bool:
    """Would the pair uv lie in a house of g + uv? One test for each role of uv."""
    skip = 1 << u | 1 << v
    common = g[u] & g[v]
    for s, t in ((u, v), (v, u)):
        for p in bits(g[s] & ~skip):
            # roof: s is the apex, t and p span the chord, 4-cycle t p z w
            if g[t] >> p & 1:
                for w in bits(g[t] & ~skip & ~(1 << p)):
                    if g[w] & g[p] & ~skip:
                        return True
            # side: s p is the chord with apex r, 4-cycle s p w t
            r = g[s] & g[p] & ~skip
            if r:
                for w in bits(g[p] & g[t] & ~skip):
                    if r & ~(1 << w):
                        return True
    for p in bits(g[u] & ~skip):
        for q in bits(g[p] & g[v] & ~skip):  # path u p q v
            if common & ~(1 << p) & ~(1 << q):  # chord
                return True
    # floor: p q is the chord with apex r, 4-cycle p u v q
    for p in bits(g[u] & ~skip):
        for q in bits(g[p] & g[v] & ~skip):
            if g[p] & g[q] & ~skip:
                return True
    return False


def add(g: Adj, u: int, v: int) -> Adj:
    h = list(g)
    h[u] |= 1 << v
    h[v] |= 1 << u
    return tuple(h)


def label(g: Adj) -> Adj:
    """A relabelled copy: refine by neighbour colours, split ties by picking one vertex."""
    n = len(g)
    colour = [0] * n
    count = 1
    while True:
        while True:
            key = [(colour[v], sorted(colour[w] for w in bits(g[v]))) for v in range(n)]
            names = {repr(k): i for i, k in enumerate(sorted({repr(k): k for k in key}.values()))}
            colour = [names[repr(k)] for k in key]
            if len(names) == count:
                break
            count = len(names)
        if count == n:
            break
        tied = next(c for c in range(n) if colour.count(c) > 1)
        pick = colour.index(tied)
        colour = [2 * c + 1 for c in colour]
        colour[pick] -= 1
        count = -1
    new = [0] * n
    for v in range(n):
        for w in bits(g[v]):
            new[colour[v]] |= 1 << colour[w]
    return tuple(new)


def isomorphic(g: Adj, h: Adj) -> bool:
    n = len(g)
    deg_g = [m.bit_count() for m in g]
    deg_h = [m.bit_count() for m in h]
    if sorted(deg_g) != sorted(deg_h):
        return False

    def extend(image: list[int]) -> bool:
        v = len(image)
        if v == n:
            return True
        for x in range(n):
            if x not in image and deg_g[v] == deg_h[x]:
                if all((g[v] >> i & 1) == (h[x] >> y & 1) for i, y in enumerate(image)):
                    if extend([*image, x]):
                        return True
        return False

    return extend([])


def trees(n: int) -> set[Adj]:
    level = {(0,)}
    for size in range(1, n):
        level = {label(add((*t, 0), v, size)) for t in level for v in range(size)}
    return level


def saturated(g: Adj) -> bool:
    n = len(g)
    return all(g[u] >> v & 1 or makes_house(g, u, v) for v in range(n) for u in range(v))


def smallest(n: int) -> tuple[int, list[Adj]]:
    level = trees(n)
    edges = n - 1
    while True:
        found: list[Adj] = []
        for g in level:
            if saturated(g) and not any(isomorphic(g, h) for h in found):
                found.append(g)
        print(f"n={n} edges={edges} house-free connected graphs made={len(level)} saturated={len(found)}", flush=True)
        if found:
            return edges, found
        level = {
            label(add(g, u, v))
            for g in level
            for v in range(n)
            for u in range(v)
            if not g[u] >> v & 1 and not makes_house(g, u, v)
        }
        edges += 1


def edge_list(g: Adj) -> list[list[int]]:
    return [[u, v] for v in range(len(g)) for u in range(v) if g[u] >> v & 1]


def main(out: Path) -> None:
    small = []
    for n in SMALL:
        value, graphs = smallest(n)
        small.append({"n": n, "sat": value, "extremal": sorted(edge_list(g) for g in graphs)})
    # graphs of types T, K, B (PROOF.md): partitions of (n - 3)/2 into at most three parts, plus two
    counts = []
    for m in range(2, (ODD_TO - 1) // 2):
        counts.append(sum(1 for i in range(m + 1) for j in range(i + 1) if 0 <= m - i - j <= j) + 2)
    result = {
        "upper_to": UPPER_TO,
        "odd_to": ODD_TO,
        "odd_counts": counts,
        "small_to": SMALL[-1],
        "small": small,
    }
    result["large"] = []
    for line in LARGE.read_text().splitlines():
        code, value = line.split()
        n = ord(code[0]) - 63
        if not result["large"] or result["large"][-1]["n"] != n:
            result["large"].append({"n": n, "sat": int(value), "graph6": []})
        result["large"][-1]["graph6"].append(code)
    out.write_text(json.dumps(result, separators=(",", ":")).replace('{"n"', '\n{"n"') + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else RECORDED)
