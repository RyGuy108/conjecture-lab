"""Independently re-check finite neighbourhood realizations of small posets, and a digraph that has none.

Run from the repo root:
    uv run python problems/neighbourhood_realization_posets/verify.py            # result.json
    uv run python problems/neighbourhood_realization_posets/verify.py PATH       # another record, e.g. a control

A digraph G realizes a digraph H if for every vertex v of G the out-neighbours of v induce a copy of H.

"posets": for each recorded H the script checks that H is acyclic, transitive and connected, and that the recorded G realizes H, by trying all
bijections. It checks that no two recorded H with the same number of points are isomorphic, and that for each number n of points that occurs all connected
transitive acyclic digraphs with n points are there, by listing them.

"none": for each recorded H the script checks that H is acyclic and that H has no realization, finite or infinite, in this way. Suppose G realizes H.
Take a vertex v and an isomorphism f from H to N+(v), an arc j -> k of H, y = f(j) and x = f(k). There is an isomorphism g from H to N+(y). The common
out-neighbours of v and y are the f(w) with j -> w. So e(w) = g^-1(f(w)) maps the out-neighbours of j one-to-one into H, with all arcs and non-arcs
kept. Now x has the out-neighbours f(w) for k -> w, and g(u) for e(k) -> u, and those in both lists are the f(w) with j -> w and k -> w. As N+(x) is
a copy of H, both N+(k) and N+(e(k)) can be mapped into H with all arcs and non-arcs kept, so that w and e(w) have the same image and all others have
different ones. The script tries all maps. If for some arc j -> k no choice of e and the two maps works, then H has no realization.

Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from itertools import combinations, permutations, product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
Arcs = frozenset[tuple[int, int]]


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


def digraph(entry: object, most: int) -> tuple[int, Arcs]:
    need(type(entry) is dict and set(entry) == {"points", "arcs"}, "a digraph needs points and arcs")
    n, arcs = entry["points"], entry["arcs"]
    need(whole(n) and 1 <= n <= most, "number of points out of range")
    need(type(arcs) is list and all(type(a) is list and len(a) == 2 and all(whole(v) and 0 <= v < n for v in a) for a in arcs), "arcs are pairs of points")
    pairs = [tuple(a) for a in arcs]
    need(pairs == sorted(set(pairs)) and all(a != b for a, b in pairs), "arcs must be different, in order and no loops")
    return n, frozenset(pairs)


def acyclic(n: int, arcs: Arcs) -> bool:
    left = set(range(n))
    while left:
        sinks = {v for v in left if not any(a == v and b in left for a, b in arcs)}
        if not sinks:
            return False
        left -= sinks
    return True


def transitive(arcs: Arcs) -> bool:
    return all((a, d) in arcs for a, b in arcs for c, d in arcs if b == c)


def connected(n: int, arcs: Arcs) -> bool:
    reached = {0}
    while True:
        more = {b for a, b in arcs if a in reached} | {a for a, b in arcs if b in reached}
        if more <= reached:
            return len(reached) == n
        reached |= more


def isomorphic(n: int, first: Arcs, second: Arcs) -> bool:
    return any(all(((p[a], p[b]) in second) == ((a, b) in first) for a, b in permutations(range(n), 2)) for p in permutations(range(n)))


def all_connected_posets(n: int) -> list[Arcs]:
    """One from each class of isomorphic ones. Every finite acyclic digraph can be numbered so that all arcs go upwards."""
    kept: list[Arcs] = []
    pairs = list(combinations(range(n), 2))
    for bits in product((0, 1), repeat=len(pairs)):
        arcs = frozenset(p for p, b in zip(pairs, bits, strict=True) if b)
        if transitive(arcs) and connected(n, arcs) and not any(isomorphic(n, arcs, other) for other in kept):
            kept.append(arcs)
    return kept


def maps(points: list[int], arcs: Arcs, n: int, fixed: dict[int, int]) -> Iterator[dict[int, int]]:
    """All one-to-one maps of the points into 0..n-1 that extend `fixed` and keep arcs and non-arcs of the digraph."""
    free = [p for p in points if p not in fixed]
    for images in permutations([v for v in range(n) if v not in fixed.values()], len(free)):
        f = {**fixed, **dict(zip(free, images, strict=True))}
        if all(((f[a], f[b]) in arcs) == ((a, b) in arcs) for a, b in permutations(points, 2)):
            yield f


def impossible(n: int, arcs: Arcs) -> bool:
    out = {v: [w for w in range(n) if (v, w) in arcs] for v in range(n)}
    for j, k in sorted(arcs):
        works = False
        for e in maps(out[j], arcs, n, {}):
            both = [w for w in out[k] if w in out[j]]
            other = out[e[k]]
            for f in maps(out[k], arcs, n, {}):
                fixed = {e[w]: f[w] for w in both}
                used = {f[w] for w in out[k] if w not in both}
                if any(used.isdisjoint(g.values()) for g in maps(other, arcs, n, fixed)):
                    works = True
                    break
            if works:
                break
        if not works:
            return True
    return False


def check(record: object) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    need(type(record) is dict and set(record) == {"posets", "none"} and all(type(x) is list for x in record.values()), "wrong keys")
    need(len(record["posets"]) + len(record["none"]) >= 1, "nothing is recorded")
    kinds: dict[int, list[Arcs]] = {}
    for entry in record["posets"]:
        need(type(entry) is dict and set(entry) == {"poset", "realization"}, "posets: wrong keys")
        n, arcs = digraph(entry["poset"], 4)
        need(acyclic(n, arcs) and transitive(arcs) and connected(n, arcs), "posets: H is not a connected transitive acyclic digraph")
        need(not any(isomorphic(n, arcs, other) for other in kinds.get(n, [])), "posets: two are isomorphic")
        kinds.setdefault(n, []).append(arcs)
        big = entry["realization"]
        need(type(big) is list and 1 <= len(big) <= 5000 and all(type(x) is list and len(x) == n for x in big), f"posets: each vertex needs {n} out-neighbours")
        need(all(whole(w) and 0 <= w < len(big) for x in big for w in x), "posets: vertex out of range")
        need(all(len(set(x)) == n and v not in x for v, x in enumerate(big)), "posets: loop or double arc")
        sets = [set(x) for x in big]
        for v, x in enumerate(big):
            found = frozenset((a, b) for a in range(n) for b in range(n) if x[b] in sets[x[a]])
            need(found == arcs or isomorphic(n, arcs, found), f"posets: the out-neighbours of vertex {v} do not induce H")
    for n, found in kinds.items():
        need(len(found) == len(all_connected_posets(n)), f"posets: not all with {n} points are there")
    none = []
    for entry in record["none"]:
        n, arcs = digraph(entry, 7)
        need(acyclic(n, arcs), "none: H is not acyclic")
        need(impossible(n, arcs), "none: the argument does not exclude a realization")
        none.append((n, len(arcs)))
    return [(n, len(kinds[n])) for n in sorted(kinds)], none


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        posets, none = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    if posets:
        print("CLAIM: all connected transitive acyclic digraphs with n points have finite neighbourhood realizations, as (n, how many): " + ", ".join(map(str, posets)))
    if none:
        print("CLAIM: acyclic digraphs without any neighbourhood realization, as (points, arcs): " + ", ".join(map(str, none)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
