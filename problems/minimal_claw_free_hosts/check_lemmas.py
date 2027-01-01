"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/minimal_claw_free_hosts/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import sys
from collections.abc import Hashable, Iterator
from itertools import chain, combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.minimal_claw_free_hosts import search

Near = dict[Hashable, set[Hashable]]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def from_edges(points: list[Hashable], edges: list[tuple[Hashable, Hashable]]) -> Near:
    near: Near = {v: set() for v in points}
    for a, b in edges:
        near[a].add(b)
        near[b].add(a)
    return near


def claw(near: Near) -> bool:
    return any(b not in near[a] and c not in near[a] and c not in near[b] for x in near.values() for a, b, c in combinations(x, 3))


def without(near: Near, a: Hashable, b: Hashable) -> Near:
    return {v: x - ({b} if v == a else {a} if v == b else set()) for v, x in near.items()}


def minimal(near: Near) -> bool:
    """The definition: claw-free, no isolated vertex, and a claw appears when any edge is removed."""
    return not claw(near) and all(near.values()) and all(claw(without(near, a, b)) for a in near for b in near[a])


def short(near: Near) -> bool:
    """The form used in the proofs."""
    return all(any(near[w] - near[a] - near[b] - {a, b} for w in near[a] & near[b]) for a in near for b in near[a])


def graphs(n: int) -> Iterator[Near]:
    pairs = list(combinations(range(n), 2))
    for bits in product((0, 1), repeat=len(pairs)):
        yield from_edges(list(range(n)), [p for p, b in zip(pairs, bits, strict=True) if b])


def complement(near: Near) -> Near:
    return {v: set(near) - x - {v} for v, x in near.items()}


def section_nine(change: str = "") -> None:
    """Theorem A: the facts on the graph with 9 vertices that the proof uses."""
    edges = [(a, b) for a, x in search.NINE.items() for b in x if (a, b) != ((1, 7) if change == "edge 17 left out" else None)]
    near = from_edges(list(range(9)), edges)
    need(not claw(near), "Theorem A, claw-free")
    swap = {**{v: v for v in range(9)}, 4: 5, 5: 4, 6: 7, 7: 6}
    need(all({swap[u] for u in near[v]} == near[swap[v]] for v in near), "Theorem A, automorphism")
    need(near[0] & near[8] == {6, 7} and all(v in near[0] | near[8] | {0, 8} for v in near[6]), "Theorem A, common neighbours of 0 and 8")
    need([v for v in near if v not in near[0] | near[8] | {0, 8}] == [2], "Theorem A, vertex 2")
    apart = [(0, 1), (0, 4), (1, 3), (3, 8), (2, 8), (2, 1), (1, 2), (1, 3), (2, 3), (6, 7), (0, 2), (4, 7), (3, 4)]
    need(all(b not in near[a] for a, b in apart), "Theorem A, pairs without an edge")
    centres = {6: {0, 1, 3, 4, 8}, 4: {1, 2, 8}, 0: {6, 7}, 1: {6, 7}, 7: {3, 8}, 8: {4, 7}}
    need(all(x <= near[v] for v, x in centres.items()), "Theorem A, centres of claws")


def section_definition(change: str = "") -> None:
    """Section 1: the short form of the definition, for all graphs with at most 5 vertices; adjacent twins for some hosts."""
    for n in range(2, 6):
        for near in graphs(n):
            if not claw(near) and (all(near.values()) or change == "isolated vertices allowed"):
                need(minimal(near) == short(near), "section 1, short form")
    for text in search.HOSTS[:3]:
        near = dict(enumerate(search.from_graph6(text)))
        need(minimal(near), "a host is not minimal claw-free")
        for v in list(near)[:4]:
            double = from_edges([*near, "twin"], [(a, b) for a in near for b in near[a] if a < b] + [("twin", u) for u in near[v]])
            if change != "twins not adjacent":
                double[v].add("twin")
                double["twin"].add(v)
            need(minimal(double), "section 5, twins")


def section_triangle_free(change: str = "") -> None:
    """Theorem B: the construction for all triangle-free graphs with at most 4 vertices, with a vertex z added (and an edge if there is none)."""
    used = 0
    for n in range(1, 5):
        for base in graphs(n):
            if any(base[a] & base[b] for a in base for b in base[a]):
                continue
            near: Near = {v: set(x) for v, x in base.items()}
            if change != "no isolated vertex z":
                near["z"] = set()
            if not any(near.values()) and change != "no edge added":
                near["p"], near["q"] = {"q"}, {"p"}
            free = [s for s in subsets(list(near)) if not any(b in near[a] for a, b in combinations(s, 2))]
            tall: Near = {v: set(x) for v, x in near.items()}
            tall.update({(s, e): set(s) for s in free for e in (0, 1)})
            for s in free:
                for v in s:
                    tall[v] |= {(s, 0), (s, 1)}
                for t in free:
                    if s.isdisjoint(t):
                        tall[s, 0].add((t, 1))
                        tall[t, 1].add((s, 0))
            need(not any(tall[a] & tall[b] for a in tall for b in tall[a]), "Theorem B, triangle")
            host = complement(tall)
            need(all(host.values()) and short(host), "Theorem B, minimal")
            used += 1
    need(used >= 20, "Theorem B, too few examples")


def subsets(points: list[Hashable]) -> list[frozenset[Hashable]]:
    return [frozenset(s) for s in chain.from_iterable(combinations(points, r) for r in range(len(points) + 1))]


def section_line_graphs(change: str = "") -> None:
    """Theorem C: line graphs of graphs with all degrees at least 4, here K5, K6, K_{4,4} and two copies of K5 with some edges between them."""
    least = 4 if change != "degrees at least 3" else 3
    roots = [from_edges(list(range(n)), list(combinations(range(n), 2))) for n in (least + 1, least + 2)]
    roots.append(from_edges(list(range(2 * least)), [(a, b) for a in range(least) for b in range(least, 2 * least)]))
    twice = [(a + s, b + s) for s in (0, 5) for a, b in combinations(range(5), 2)]
    roots.append(from_edges(list(range(10)), [*twice, (0, 5), (0, 6), (1, 5)]))
    for root in roots:
        lines = [frozenset((a, b)) for a in root for b in root[a] if a < b]
        near: Near = {e: {f for f in lines if f != e and e & f} for e in lines}
        need(minimal(near), "Theorem C")


SECTIONS = {
    "Theorem A": (section_nine, ["edge 17 left out"]),
    "section 1 and twins": (section_definition, ["isolated vertices allowed", "twins not adjacent"]),
    "Theorem B": (section_triangle_free, ["no isolated vertex z", "no edge added"]),
    "Theorem C": (section_line_graphs, ["degrees at least 3"]),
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
