"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/orientation_distance_paths/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import sys
from itertools import combinations, permutations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.orientation_distance_paths import search

Edge = tuple[int, int]
Orientation = frozenset[Edge]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def distance_graph(n: int, edges: list[Edge]) -> tuple[dict[Orientation, set[Orientation]], list[tuple[int, ...]]]:
    """D_o(G) from the definition, with each class named by its least orientation, and the automorphisms of G."""
    plain = {frozenset(e) for e in edges}
    group = [g for g in permutations(range(n)) if all(frozenset(g[v] for v in e) in plain for e in plain)]
    name: dict[Orientation, Orientation] = {}
    for flips in product((False, True), repeat=len(edges)):
        x = frozenset((b, a) if flip else (a, b) for (a, b), flip in zip(edges, flips, strict=True))
        if x not in name:
            copies = {frozenset((g[a], g[b]) for a, b in x) for g in group}
            least = min(copies, key=sorted)
            name.update(dict.fromkeys(copies, least))
    near: dict[Orientation, set[Orientation]] = {v: set() for v in name.values()}
    for x, v in name.items():
        for a, b in x:
            w = name[x - {(a, b)} | {(b, a)}]
            if w != v:
                near[v].add(w)
                near[w].add(v)
    return near, group


def bipartite(near: dict[Orientation, set[Orientation]]) -> bool:
    side: dict[Orientation, int] = {}
    for start in near:
        if start in side:
            continue
        side[start], stack = 0, [start]
        while stack:
            v = stack.pop()
            for w in near[v]:
                if w not in side:
                    side[w] = 1 - side[v]
                    stack.append(w)
                elif side[w] == side[v]:
                    return False
    return True


def section_paths(change: str = "") -> None:
    """Sections 1 to 3: the list of neighbours, the colouring, and the graph on nine points."""
    for vertices in (4, 6, 8):
        edges = [(i, i + 1) for i in range(vertices - 1)]
        near, group = distance_graph(vertices, edges)
        need(len(group) == 2, "the path has two automorphisms")

        def string(x: Orientation, edges: list[Edge] = edges) -> str:
            text = "".join("1" if e in x else "0" for e in edges)
            return text if text[len(edges) // 2] == "0" else search.other_end(text)

        names = {v: string(v) for v in near}
        need(len(set(names.values())) == len(near) == 2 ** (vertices - 2), "one name for each class")
        for v, xs in near.items():
            x, j = names[v], vertices // 2 - 1
            want = {x[:i] + "10"[int(x[i])] + x[i + 1 :] for i in range(vertices - 1) if i != j}
            turned = search.other_end(x)
            if any(search.signs(x)) or change == "loops":
                want.add(turned[:j] + "0" + turned[j + 1 :])
            need({names[w] for w in xs} == want, "section 1, neighbours")
            colour = search.colour if change != "parity only" else lambda y: search.colour(y) % 2
            need(all(colour(names[w]) != colour(x) for w in xs), "section 2, colouring")
    points = list(product((-1, 0, 1), repeat=2))
    square = [(p, q) for p, q in combinations(points, 2) if abs(p[0] - q[0]) + abs(p[1] - q[1]) == 1]
    opposite = [(p, q) for p, q in combinations(points, 2) if p[0] == -q[0] and p[1] == -q[1]]
    joined = square + ([] if change == "no opposite edges" else opposite)
    need(len(square) == 12 and len(opposite) == 4, "section 3, number of edges")
    for colours in product(range(3), repeat=9):
        f = dict(zip(points, colours, strict=True))
        need(any(f[p] == f[q] for p, q in joined), "section 3, three colours")


def section_b(change: str = "") -> None:
    """Section 4 on all connected graphs with at most 5 vertices and at most 7 edges, up to repetitions."""
    seen = 0
    for n in range(2, 6):
        pairs = list(combinations(range(n), 2))
        shapes = set()
        for size in range(n - 1, min(len(pairs), 7) + 1):
            for edges in combinations(pairs, size):
                shape = min(tuple(sorted(tuple(sorted((g[a], g[b]))) for a, b in edges)) for g in permutations(range(n)))
                if shape != edges or shape in shapes:
                    continue
                reached = {0}
                for _ in range(n):
                    reached |= {v for e in edges for v in e if set(e) & reached}
                if len(reached) < n:
                    continue
                shapes.add(shape)
                seen += 1
                near, group = distance_graph(n, list(edges))
                sets = []
                for g in group:
                    odd = {sum((g[a], g[b]) not in x for a, b in x) % 2 for x in near}
                    need(len(odd) == 1, "section 4, c does not depend on D")
                    sets.append(odd.pop())
                alone = any(all(frozenset((g[a], g[b]) for a, b in x) == x for g in group) for x in near)
                if alone or (change == "always"):
                    need(bipartite(near), "Theorem B")
                if not any(sets):
                    need(bipartite(near), "general form")
                need(not alone or not any(sets), "an orientation without copies makes c = 0")
    need(seen == 26, "number of graphs")


SECTIONS = {"sections 1 to 3": (section_paths, ["loops", "parity only", "no opposite edges"]), "section 4": (section_b, ["always"])}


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
