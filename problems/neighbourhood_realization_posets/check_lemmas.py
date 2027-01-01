"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/neighbourhood_realization_posets/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import sys
from collections.abc import Hashable, Sequence
from itertools import combinations, permutations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.neighbourhood_realization_posets import search
from problems.neighbourhood_realization_posets.search import STAR, Out


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def steps(m: int, *jumps: int) -> Out:
    """The digraph on Z_m with arcs from v to v + s for each s in jumps."""
    return {v: tuple((v + s) % m for s in jumps) for v in range(m)}


# realizations of: one point; one arc; two points; two points with both arcs; a path of two arcs
PARTS: dict[str, Out] = {
    "point": search.TRIANGLE,
    "arc": steps(5, 1, 2),
    "two points": {(a, b): (((a + 1) % 3, b), (a, (b + 1) % 3)) for a in range(3) for b in range(3)},
    "both arcs": steps(3, 1, 2),
    "path": steps(9, 1, 2, 5),
}


def induced(graph: Out, v: Hashable) -> frozenset[tuple[int, int]]:
    x = graph[v]
    return frozenset((a, b) for a in range(len(x)) for b in range(len(x)) if a != b and x[b] in graph[x[a]])


def same(n: int, first: frozenset[tuple[int, int]], second: frozenset[tuple[int, int]]) -> bool:
    return any({(p[a], p[b]) for a, b in first} == second for p in permutations(range(n)))


def starred(graph: Out) -> dict[Hashable, Sequence[Hashable]]:
    """The digraph with one more vertex that no arc enters, with the out-neighbours of some old one."""
    return {STAR: graph[max(graph)], **graph}


def changed_product(less: set[tuple[int, int]], parts: Sequence[Out], change: str) -> dict[Hashable, list[Hashable]]:
    """The digraph G in the proof of Theorem 1, or a wrong one; written here apart from search.py."""
    n = len(parts)
    big = [starred(g) if change != "old vertex for the star" else dict(g) for g in parts]
    mark = [STAR if change != "old vertex for the star" else next(iter(g)) for g in parts]
    out: dict[Hashable, list[Hashable]] = {}
    for y in product(*big):
        out[y] = []
        for p in range(n):
            for u in big[p][y[p]]:
                lower = [(q, p) in less if change != "star above" else (p, q) in less for q in range(n)]
                if change == "nothing starred":
                    lower = [False] * n
                out[y].append(tuple(u if q == p else mark[q] if lower[q] else y[q] for q in range(n)))
    return out


def section_product(change: str = "") -> None:
    """Theorem 1: the digraph G realizes P[H_p], with the arcs exactly as in the proof; and no two opposite arcs if the parts have none."""
    for name, graph in PARTS.items():
        shapes = {v: induced(graph, v) for v in graph}
        first = next(iter(shapes.values()))
        d = len(next(iter(graph.values())))
        need(all(len(set(x)) == d and v not in x for v, x in graph.items()) and all(same(d, first, s) for s in shapes.values()), f"part {name}")
    cases = [(n, less, (choice,) * n) for n in (3, 4) for less in search.posets(n) for choice in ("point",)]
    cases += [(n, less, choice) for n in (1, 2) for less in search.posets(n) for choice in product(PARTS, repeat=n)]
    cases += [(3, less, choice) for less in search.posets(3) for choice in product(("point", "arc", "both arcs"), repeat=3)]
    for n, less, choice in cases:
        parts = [PARTS[c] for c in choice]
        graph = changed_product(less, parts, change)
        sets = {y: set(x) for y, x in graph.items()}
        big = [starred(g) for g in parts]
        for y, x in graph.items():
            need(y not in sets[y] and len(sets[y]) == len(x), f"Theorem 1, loop or double arc, {choice}")
            labels = [(p, u) for p in range(n) for u in big[p][y[p]]]
            for (p, u), first_end in zip(labels, x, strict=True):
                for (q, w), second_end in zip(labels, x, strict=True):
                    wanted = (p, q) in less or (p == q and w in big[p][u])
                    need((second_end in sets[first_end]) == wanted, f"Theorem 1, {choice}, order {sorted(less)}")
            if "both arcs" not in choice:
                need(all(y not in sets[z] for z in x), f"Theorem 1, opposite arcs, {choice}")


def section_height_one(change: str = "") -> None:
    """The corollary: digraphs without two arcs in a row are transitive."""
    for n in range(1, 5):
        pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
        for size in range(len(pairs) + 1):
            for arcs in combinations(pairs, size):
                row = sum(b == c for _, b in arcs for c, _ in arcs)
                if row <= (change == "one path of two arcs"):
                    need(all((a, d) in arcs for a, b in arcs for c, d in arcs if b == c), "height 1 but not transitive")


def section_none(change: str = "") -> None:
    """Facts (i) and (ii) for Theorem 2. The two variants on (i) and (ii) leave out the comparison with the list of pairs, which would stop them first."""
    arcs = set(search.WITHOUT)
    if change == "arc k -> c left out":
        arcs.remove((1, 5))
    if change == "arc j -> b left out":
        arcs.remove((0, 4))
    if change == "(i) without the arc k' -> b":
        arcs.remove((2, 4))
    if change == "(ii) with all arcs turned":
        arcs = {(b, a) for a, b in arcs}
    apart = [set(p) for p in combinations(range(6), 2) if p not in arcs and p[::-1] not in arcs]
    need(change.startswith("(i") or sorted(map(sorted, apart)) == [[0, 5], [1, 2], [2, 3], [3, 4], [3, 5], [4, 5]], "Theorem 2, list of pairs without arc")
    triples = [t for t in combinations(range(6), 3) if all(set(p) in apart for p in combinations(t, 2))]
    need(triples == [(3, 4, 5)], "Theorem 2, (i)")
    points = (1, 2, 3, 4)
    count = 0
    for images in permutations(range(6), 4):
        f = dict(zip(points, images, strict=True))
        if all(((f[a], f[b]) in arcs) == ((a, b) in search.WITHOUT) for a, b in permutations(points, 2)):
            count += 1
            need(f[1] == 1, "Theorem 2, (ii)")
    need(count >= 1 and (0, 5) not in arcs, "Theorem 2, copies")


SECTIONS = {
    "Theorem 1": (section_product, ["old vertex for the star", "star above", "nothing starred"]),
    "corollary": (section_height_one, ["one path of two arcs"]),
    "Theorem 2": (section_none, ["arc k -> c left out", "arc j -> b left out", "(i) without the arc k' -> b", "(ii) with all arcs turned"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
