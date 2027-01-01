"""Independently re-check, for all small graphs, when a product has a symmetry of prime order without fixed vertices.

Run from the repo root:
    uv run python problems/product_prime_automorphisms/verify.py            # result.json
    uv run python problems/product_prime_automorphisms/verify.py PATH       # another record, e.g. a control

For a graph let "two", "one" and "three" say whether it has an automorphism f with f^2 = 1 and no fixed vertex, one with f^2 = 1 and exactly one fixed
vertex, and one with f^3 = 1 and no fixed vertex. The record lists graphs with these three values, and a number "largest". The script checks

- that all graphs with n vertices are there, up to isomorphism, for each n with 2 <= n <= largest / 2 (by adding one vertex after the other),
- the three values of each graph, by search through all such f,
- for all pairs G, H of the list whose Cartesian product has at most "largest" vertices, and for the Cartesian and the strong product P of G and H:
  P has the property "two" exactly if G or H has it, "three" exactly if G or H has it, and "one" exactly if both have it.

Graphs may be disconnected. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import permutations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
Near = list[int]  # neighbours of each vertex as a bit mask
NAMES = {"two": (2, 0), "one": (2, 1), "three": (3, 0)}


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


def marks(near: Near) -> list[tuple[object, ...]]:
    """A value for each vertex that isomorphisms keep."""
    n = len(near)
    out: list[tuple[object, ...]] = [(x.bit_count(),) for x in near]
    for _ in range(2):
        rank = {m: i for i, m in enumerate(sorted(set(out)))}
        out = [(rank[out[v]], *sorted(rank[out[w]] for w in range(n) if near[v] >> w & 1)) for v in range(n)]
    return [(near[v].bit_count(), *out[v]) for v in range(n)]


def isomorphic(one: Near, two: Near) -> bool:
    first, second = marks(one), marks(two)

    def extend(f: list[int]) -> bool:
        v = len(f)
        return v == len(one) or any(
            extend([*f, w])
            for w in range(len(two))
            if w not in f and first[v] == second[w] and all((one[v] >> u & 1) == (two[w] >> x & 1) for u, x in enumerate(f))
        )

    return sorted(first) == sorted(second) and extend([])


def symmetry(near: Near, p: int, fixed: int) -> bool:
    """Is there an automorphism f with f^p = 1 and exactly so many fixed vertices?"""
    n = len(near)
    if fixed > n or (n - fixed) % p:
        return False
    kind = marks(near)
    f = [-1] * n

    def fits(v: int, w: int) -> bool:
        return all(f[u] < 0 or (near[v] >> u & 1) == (near[w] >> f[u] & 1) for u in range(n))

    def extend(left: int) -> bool:
        v = next((u for u in range(n) if f[u] < 0), None)
        if v is None:
            return left == 0
        if left and fits(v, v):
            f[v] = v
            if extend(left - 1):
                return True
            f[v] = -1
        others = [w for w in range(v + 1, n) if f[w] < 0 and kind[w] == kind[v]]
        for rest in permutations(others, p - 1):
            cycle = (v, *rest)
            done = []
            for a, b in zip(cycle, (*rest, v), strict=True):
                if not fits(a, b):
                    break
                f[a] = b
                done.append(a)
            if len(done) == p and extend(left):
                return True
            for a in done:
                f[a] = -1
        return False

    return extend(fixed)


def product(one: Near, two: Near, strong: bool) -> Near:
    n, m = len(one), len(two)
    out = []
    for a in range(n):
        for b in range(m):
            mask = 0
            for c in range(n):
                for d in range(m):
                    left, right = one[a] >> c & 1, two[b] >> d & 1
                    if (a == c and right) or (b == d and left) or (strong and left and right):
                        mask |= 1 << (c * m + d)
            out.append(mask)
    return out


def all_graphs(n: int) -> list[Near]:
    level: list[Near] = [[0]]
    for k in range(1, n):
        table: dict[tuple[object, ...], list[Near]] = {}
        for near in level:
            for mask in range(1 << k):
                bigger = [x | (mask >> v & 1) << k for v, x in enumerate(near)] + [mask]
                same = table.setdefault(tuple(sorted(marks(bigger))), [])
                if not any(isomorphic(bigger, other) for other in same):
                    same.append(bigger)
        level = [g for same in table.values() for g in same]
    return level


def check(record: object) -> tuple[int, list[tuple[int, int]], int]:
    need(type(record) is dict and set(record) == {"largest", "graphs"}, "wrong keys")
    largest, entries = record["largest"], record["graphs"]
    need(whole(largest) and 4 <= largest <= 12, "largest out of range")
    need(type(entries) is list, "graphs must be a list")
    found: dict[int, list[tuple[Near, dict[str, bool]]]] = {n: [] for n in range(2, largest // 2 + 1)}
    for entry in entries:
        need(type(entry) is dict and set(entry) == {"vertices", "edges", *NAMES}, "a graph has wrong keys")
        n, edges = entry["vertices"], entry["edges"]
        need(whole(n) and n in found, "number of vertices out of range")
        need(type(edges) is list and all(type(e) is list and len(e) == 2 and all(map(whole, e)) and 0 <= e[0] < e[1] < n for e in edges), "bad edge")
        need(edges == sorted(edges) and len({tuple(e) for e in edges}) == len(edges), "edges must be different and in order")
        near = [0] * n
        for a, b in edges:
            near[a] |= 1 << b
            near[b] |= 1 << a
        need(not any(isomorphic(near, other) for other, _ in found[n]), "two graphs are isomorphic")
        for name, (p, fixed) in NAMES.items():
            need(type(entry[name]) is bool and entry[name] == symmetry(near, p, fixed), f"the value {name} is wrong for the edges {edges}")
        found[n].append((near, {name: entry[name] for name in NAMES}))
    for n, graphs in found.items():
        need(len(graphs) == len(all_graphs(n)), f"not all graphs with {n} vertices are there")
    everything = [g for graphs in found.values() for g in graphs]
    pairs = 0
    for i, (one, left) in enumerate(everything):
        for two, right in everything[i:]:
            if len(one) * len(two) > largest:
                continue
            pairs += 1
            for strong in (False, True):
                big = product(one, two, strong)
                for name, (p, fixed) in NAMES.items():
                    wanted = left[name] and right[name] if name == "one" else left[name] or right[name]
                    need(symmetry(big, p, fixed) == wanted, f"the statement on {name} fails for a product")
    return largest, [(n, len(found[n])) for n in found], pairs


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        largest, _, pairs = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(
        f"CLAIM: for all {pairs} pairs of graphs G, H with at least 2 vertices each and at most {largest} vertices in the product, connected or not, and for "
        "the Cartesian and the strong product: the product has an automorphism of order 2 (of order 3) without fixed vertices if and only if G or H has one, "
        "and an automorphism f with f^2 = 1 and exactly one fixed vertex if and only if both have one"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
