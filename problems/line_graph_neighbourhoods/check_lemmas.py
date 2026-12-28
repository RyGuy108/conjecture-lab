"""Test the steps of PROOF.md on small cases, from the definitions, with networkx.

Run from the repo root: uv run python problems/line_graph_neighbourhoods/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

import networkx as nx
from networkx.generators.atlas import graph_atlas_g


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def invariant(g: nx.Graph) -> tuple:
    return len(g), tuple(sorted(d for _, d in g.degree())), sum(nx.triangles(g).values())


def isomorphic(g: nx.Graph, h: nx.Graph) -> bool:
    return invariant(g) == invariant(h) and nx.is_isomorphic(g, h)


def neighbourhoods(g: nx.Graph) -> list[nx.Graph]:
    return [g.subgraph(g[v]).copy() for v in g]


def all_different(parts: list[nx.Graph]) -> bool:
    keys: dict[tuple, list[nx.Graph]] = {}
    for x in parts:
        keys.setdefault(invariant(x), []).append(x)
    return not any(nx.is_isomorphic(x, y) for bucket in keys.values() for x, y in combinations(bucket, 2))


def same_neighbourhoods(g: nx.Graph, h: nx.Graph) -> bool:
    left = neighbourhoods(h)
    for x in neighbourhoods(g):
        found = next((i for i, y in enumerate(left) if isomorphic(x, y)), None)
        if found is None:
            return False
        del left[found]
    return not left


def is_line_graph(g: nx.Graph) -> bool:
    """With the algorithm of networkx, applied to each component."""
    for part in nx.connected_components(g):
        if len(part) > 1:
            try:
                nx.inverse_line_graph(nx.convert_node_labels_to_integers(g.subgraph(part)))
            except nx.NetworkXError:
                return False
    return True


def cliques(r: int, s: int, t: int) -> nx.Graph:
    """K_r and K_s with t independent edges between them."""
    g = nx.disjoint_union(nx.complete_graph(r), nx.complete_graph(s))
    g.add_edges_from((i, r + i) for i in range(t))
    return g


def small_graphs(largest: int) -> list[nx.Graph]:
    return [g for g in graph_atlas_g()[1:] if len(g) <= largest]


# --- section 1 ---


def section_types(change: str = "") -> None:
    """Lemma 1: neighbourhoods in line graphs. Lemma 2: odd triangles."""
    for root in small_graphs(6):
        line = nx.line_graph(root)
        for u, v in line:
            t = len(set(root[u]) & set(root[v]))
            r, s = sorted((root.degree(u) - 1, root.degree(v) - 1))
            need(isomorphic(line.subgraph(line[(u, v)]), cliques(r, s, t if change != "triangles ignored" else 0)), "Lemma 1, the neighbourhood of an edge")
        kinds = {(*sorted((root.degree(u), root.degree(v))), len(set(root[u]) & set(root[v]))) for u, v in root.edges()}
        need((len(kinds) == root.number_of_edges()) == all_different(neighbourhoods(line)), "Lemma 1, different types give different neighbourhoods")
    listed = [(r, s, t) for s in range(6) for r in range(s + 1) for t in range(r + 1)]
    for a, b in combinations(listed, 2):
        equal = isomorphic(cliques(*a), cliques(*b))
        need(equal == ({a, b} == {(0, 2, 0), (1, 1, 1)} and change != "no exception"), "Lemma 1, different numbers give different graphs")
    seen = 0
    for g in small_graphs(7):
        for a, b in g.edges():
            common = sorted(set(g[a]) & set(g[b]))
            for c, d in combinations(common, 2):
                odd = [any(sum(g.has_edge(x, y) for y in triangle) % 2 == 1 for x in set(g) - set(triangle)) for triangle in ((a, b, c), (a, b, d))]
                if not g.has_edge(c, d) and (all(odd) or change == "one odd triangle" and any(odd)):
                    seen += 1
                    need(not is_line_graph(g), "Lemma 2, odd triangles")
    need(seen > 500, "Lemma 2, too few cases")


# --- section 2 ---


def section_exchange(change: str = "") -> None:
    """Theorem A: the two graphs built from any connected root with a leaf."""
    seen = 0
    for shape in small_graphs(5):
        if not nx.is_connected(shape) or len(shape) < 2:
            continue
        for x in shape:
            root = nx.Graph(shape.edges())
            root.add_edge(x, "y")
            line = nx.Graph(nx.line_graph(root))
            u = next(e for e in line if "y" in e)
            h, g = line.copy(), line.copy()
            h.add_edges_from([(u, "a"), (u, "b"), ("a", "b"), ("a", "d"), ("b", "d"), ("d", "e"), ("d", "g"), ("e", "g")])
            g.add_edges_from([(u, "g"), (u, "c"), ("g", "c"), ("c", "a"), ("c", "b"), ("a", "b"), ("a", "e"), ("b", "e")])
            if change == "diamond at u in G":
                g = line.copy()
                g.add_edges_from([(u, "a"), (u, "b"), ("a", "b"), ("a", "c"), ("b", "c"), ("c", "e"), ("c", "g"), ("e", "g")])
            need(len(g) == len(h) == root.number_of_edges() + 5 and set(g) - {"c"} == set(h) - {"d"}, "Theorem A, order")
            need(same_neighbourhoods(g, h), "Theorem A, the neighbourhoods agree")
            need(nx.is_connected(g) and nx.is_connected(h), "Theorem A, connected")
            need(is_line_graph(g) and not is_line_graph(h), "Theorem A, G is a line graph and H is not")
            seen += 1
    need(seen == 1 * 2 + 2 * 3 + 6 * 4 + 21 * 5, "Theorem A, number of roots")


# --- section 3 ---


def block(k: int) -> nx.Graph:
    x = [f"x{i}" for i in range(1, k + 1)]
    g = nx.Graph(combinations([*x, "w"], 2))
    g.add_edges_from(("r", v) for v in [*x, "w"])
    g.add_edges_from(("q", v) for v in [*x, "y"])
    g.add_edge("y", "w")
    g.add_edges_from((f"l{j}", f"x{i}") for j in range(1, k + 1) for i in range(1, j + 1))
    return g


TAILS = {0: "", 1: "l1-z", 2: "x1-f f-z", 3: "x1-f f-g g-z", 4: "x1-f f-z f-g g-u", 5: "x1-f f-z f-g g-h h-u", 6: "x1-f f-z f-g f-h g-h g-u"}


def size(k: int) -> int:
    return k * k + 3 * k + 3


def construction(n: int, roots: dict[int, nx.Graph], change: str = "") -> nx.Graph:
    if n not in roots:
        k = next(k for k in range(3, n) if n < size(k + 1))
        m, g = n - size(k), block(k)
        if m <= 6:
            g.add_edges_from(e.split("-") for e in TAILS[m].split())
        else:
            part = construction(m, roots, change)
            need(max(d for _, d in part.degree()) <= k, "Theorem B, the degrees of the smaller graph")
            z = min(v for v in part if part.degree(v) == 1)
            f = next(iter(part[z]))
            part = part.copy()
            part.remove_node(z)
            g = nx.compose(g, nx.relabel_nodes(part, {v: ("part", v) for v in part}))
            g.add_edge("x1" if change != "merged at the leaf" else "l1", ("part", f))
        roots[n] = nx.convert_node_labels_to_integers(g)
    return roots[n]


def section_distinct(change: str = "") -> None:
    """Lemma 3 for k = 2 to 7, Lemma 4 (tails), and Theorem B for n = 7 to 90, on the line graphs themselves."""
    for k in range(2, 8):
        g = block(k)
        if change == "y not joined to w":
            g.remove_edge("y", "w")
            g.add_edge("y", "r")
        need(g.number_of_edges() == size(k), "Lemma 3, number of edges")
        want = {f"x{i}": 2 * k + 3 - i for i in range(1, k + 1)} | {"w": k + 2, "r": k + 1, "q": k + 1, "y": 2} | {f"l{j}": j for j in range(1, k + 1)}
        need(all_different(neighbourhoods(nx.line_graph(g))), "Lemma 3, the neighbourhoods are different")
        need(dict(g.degree()) == want, "Lemma 3, degrees")
        need(all(max(g.degree(u), g.degree(v)) >= k + 1 for u, v in g.edges()) and nx.is_connected(g), "Lemma 3, every edge has an end of degree at least k + 1")
        for m, tail in TAILS.items():
            if k >= (4 if m == 6 else 3):
                h = g.copy()
                h.add_edges_from(e.split("-") for e in tail.split())
                need(h.number_of_edges() == size(k) + m and nx.is_connected(h) and min(d for _, d in h.degree()) == 1, "Lemma 4, shape")
                need(max(d for _, d in h.degree()) <= 2 * k + 3, "Lemma 4, degrees")
                need(all_different(neighbourhoods(nx.line_graph(h))), "Lemma 4, the neighbourhoods are different")
    recorded = json.loads(Path(__file__).with_name("result.json").read_text())["roots"]
    roots = {len(edges): nx.Graph(edges) for edges in recorded}
    for n in range(7, 91):
        g = construction(n, roots, change)
        need(g.number_of_edges() == n and nx.is_connected(g) and min(d for _, d in g.degree()) == 1, "Theorem B, shape")
        need(all_different(neighbourhoods(nx.line_graph(g))), "Theorem B, the neighbourhoods are different")


# --- section 4 ---


def forbidden(g: nx.Graph) -> set[tuple[int, int, int]]:
    """The members of f among the neighbourhoods, as (r, s, t)."""
    out = set()
    for x in neighbourhoods(g):
        for r, s in ((2, len(x) - 2), (len(x) - 2, 2)):
            for t in range(min(r, s) + 1) if min(r, s) >= 0 else ():
                kind = (*sorted((r, s)), t)
                if kind not in ((0, 2, 0), (1, 2, 1), (2, 2, 2)) and isomorphic(x, cliques(*kind)):
                    out.add(kind)
    return out


def leaves_at(root: nx.Graph, vertex: str, degree: int) -> None:
    for i in range(degree - (root.degree(vertex) if vertex in root else 0)):
        root.add_edge(vertex, f"{vertex} leaf {i}")


def line(root: nx.Graph) -> nx.Graph:
    return nx.Graph(nx.line_graph(root))


def leaf_edges(g: nx.Graph, vertex: str) -> list[tuple[str, str]]:
    return sorted(e for e in g if vertex in e and any(end.startswith(f"{vertex} leaf") for end in e))


def case_a(s: int) -> tuple[nx.Graph, nx.Graph]:
    root = nx.Graph(("O", m) for m in ("m1", "m2", "m3"))
    for m in ("m1", "m2", "m3"):
        leaves_at(root, m, s + 1)
    h = line(root)
    p1, p2, p3 = (leaf_edges(h, m)[0] for m in ("m1", "m2", "m3"))
    g = h.copy()
    h.add_edges_from([("a", "b"), ("a", p1), ("b", p1), ("a", p2), ("b", p2), ("e", "g"), ("e", p3), ("g", p3)])
    g.add_edges_from([("a", "b"), ("a", p1), ("b", p1), ("a", "e"), ("b", "e"), ("g", p2), ("g", p3), (p2, p3)])
    return g, h


def frame(edges: str, s: int) -> nx.Graph:
    root = nx.Graph(e.split("-") for e in edges.split())
    for i in range(1, 7):
        root.add_edges_from([("O", f"c{i}"), (f"c{i}", f"B{i}")])
        leaves_at(root, f"c{i}", 4)
        leaves_at(root, f"B{i}", s + 1)
    return root


def add_core(h: nx.Graph, one: str, other: str, t: int) -> None:
    p, q = leaf_edges(h, one), leaf_edges(h, other)
    if t == 1:
        h.add_edges_from([(p[0], q[0]), (p[0], q[1]), (q[0], p[1])])
    else:
        h.add_edges_from((p[i], q[j]) for i in range(3) for j in range(3) if i != j)


def case_b(s: int) -> tuple[nx.Graph, nx.Graph]:
    h = line(frame("q-r q-B1 r-B1 B2-B3 B3-B4 B2-B4", s))
    add_core(h, "B5", "B6", 1)
    return line(frame("p-B1 p-B2 B1-B2 p-z q-B3 q-B4 B3-B4 r-B5 r-B6 B5-B6", s)), h


def case_c(s: int) -> tuple[nx.Graph, nx.Graph]:
    h = line(frame("B1-B2 B1-B3 B1-B4 B2-B3 B2-B4 B3-B4", s))
    add_core(h, "B5", "B6", 2)
    return line(frame("p-B1 p-B2 p-B3 B1-B2 B1-B3 B2-B3 q-B4 q-B5 q-B6 B4-B5 B4-B6 B5-B6", s)), h


def small_case(s: int, t: int) -> tuple[nx.Graph, nx.Graph]:
    two = nx.Graph()
    for b in ("B5", "B6"):
        leaves_at(two, b, s + 1)
    h = line(two)
    add_core(h, "B5", "B6", t)
    h = nx.disjoint_union(h, nx.line_graph(nx.Graph([(0, 1), (0, 2), (1, 2), (2, 3)]) if t == 1 else nx.complete_graph(4)))
    root = nx.Graph(e.split("-") for e in ("p-q p-B q-B p-z" if t == 1 else "p-q p-B q-B p-z q-z z-B").split())
    leaves_at(root, "B", s + 1)
    return nx.disjoint_union(nx.line_graph(root), nx.line_graph(root)), h


def section_types_alone(change: str = "") -> None:
    """Theorem C: every construction for small s, and the list of roots in part (d)."""
    cases = [((*sorted((2, s)), 0), 3 * s + 7, True, case_a(s)) for s in range(1, 6)]
    cases += [((2, s, 1), 6 * s + 22, True, case_b(s)) for s in (range(3, 6) if change != "connected for P_4" else range(2, 3))]
    cases += [((2, s, 1), 2 * s + 6, False, small_case(s, 1)) for s in range(2, 7)]
    cases += [((2, s, 2), 6 * s + 18, True, case_c(s)) for s in range(3, 6)]
    cases += [((2, s, 2), 2 * s + 8, False, small_case(s, 2)) for s in range(3, 7)]
    for tau, order, connected, (g, h) in cases:
        if change == "no core":
            h = h.copy()
            h.remove_edge(*next(iter(h.edges())))
        need(len(g) == len(h) == order, f"Theorem C, order for {tau}")
        need(same_neighbourhoods(g, h), f"Theorem C, the neighbourhoods agree for {tau}")
        need(forbidden(g) == {tau}, f"Theorem C, no other member of f for {tau}")
        need(is_line_graph(g) and not is_line_graph(h), f"Theorem C, G is a line graph and H is not for {tau}")
        need(not connected or nx.is_connected(g) and nx.is_connected(h), f"Theorem C, connected for {tau}")
    # part (d): connected roots with at most 8 edges, by adding one edge at a time
    level = [nx.Graph([(0, 1)])]
    found = []
    for _ in range(7):
        buckets: dict[tuple, list[nx.Graph]] = {}
        for root in level:
            n = len(root)
            for u, v in [*nx.non_edges(root), *((x, n) for x in root)]:
                new = root.copy()
                new.add_edge(u, v)
                bucket = buckets.setdefault((*invariant(new), tuple(sorted(tuple(sorted(new.degree(y) for y in new[x])) for x in new))), [])
                if not any(nx.is_isomorphic(new, x) for x in bucket):
                    bucket.append(new)
        level = [x for bucket in buckets.values() for x in bucket]
        for root in level:
            if forbidden(nx.line_graph(root)) == {(2, 2, 1)}:
                found.append((root.number_of_edges(), tuple(sorted(d for _, d in root.degree()))))
    want = [(5, (1, 1, 2, 3, 3)), (6, (1, 1, 1, 3, 3, 3)), (6, (1, 2, 3, 3, 3)), (7, (1, 1, 3, 3, 3, 3))]
    need(sorted(found) == want, "Theorem C (d), the four roots")


SECTIONS = {
    "Lemmas 1 and 2": (section_types, ["triangles ignored", "no exception", "one odd triangle"]),
    "Theorem A": (section_exchange, ["diamond at u in G"]),
    "Lemmas 3 and 4, Theorem B": (section_distinct, ["y not joined to w", "merged at the leaf"]),
    "Theorem C": (section_types_alone, ["connected for P_4", "no core"]),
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
