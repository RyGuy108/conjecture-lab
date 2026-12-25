"""Tests for problems/attacking_robber_small: the game solver, the guard lemma and the generator."""

from __future__ import annotations

import random
from itertools import combinations

from problems.attacking_robber_small import verify


def graph(n: int, edges: list[tuple[int, int]]) -> list[int]:
    adj = [0] * n
    for i, j in edges:
        adj[i] |= 1 << j
        adj[j] |= 1 << i
    return adj


def cycle(n: int) -> list[tuple[int, int]]:
    return [(i, (i + 1) % n) for i in range(n)]


PETERSEN = graph(
    10,
    cycle(5)
    + [(i, i + 5) for i in range(5)]
    + [(5 + i, 5 + (i + 2) % 5) for i in range(5)],
)
CUBE = graph(8, [(i, i ^ 1 << b) for i in range(8) for b in range(3) if i < i ^ 1 << b])


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_known_values() -> None:
    # arXiv:1308.2843, Section 1: cc of cycles; arXiv:2612.35905: P_4, the cube, the Petersen graph
    assert [verify.number_of_cops(graph(n, cycle(n)), True) for n in range(3, 10)] == [
        1,
        2,
        2,
        2,
        3,
        3,
        3,
    ]
    path = graph(4, [(0, 1), (1, 2), (2, 3)])
    assert (verify.number_of_cops(path, True), verify.number_of_cops(path, False)) == (
        2,
        1,
    )
    assert (verify.number_of_cops(CUBE, True), verify.number_of_cops(CUBE, False)) == (
        2,
        2,
    )
    assert (
        verify.number_of_cops(PETERSEN, True),
        verify.number_of_cops(PETERSEN, False),
    ) == (3, 3)


def test_the_fourteen_vertex_graph_of_the_source() -> None:
    """Construction 3.2 of arXiv:2612.35905: a 6-cycle, mid-vertices 6..11 on its edges, opposite ones joined, two centres."""
    edges = cycle(6)
    for e in range(6):
        edges += [(6 + e, e), (6 + e, (e + 1) % 6), (6 + e, 12 + e % 2)]
    edges += [(6 + e, 9 + e) for e in range(3)]
    g2 = graph(14, edges)
    assert (verify.number_of_cops(g2, True), verify.number_of_cops(g2, False)) == (4, 2)


def test_all_graphs_on_five_vertices_need_at_most_two_cops() -> None:
    pairs = list(combinations(range(5), 2))
    for bits in range(1 << 10):
        g = graph(5, [p for i, p in enumerate(pairs) if bits >> i & 1])
        if verify.connected(g):
            assert verify.cops_win(g, 2, True)


def test_guard_lemma_against_the_exact_game() -> None:
    """Lemma 2 as proved: three cops who start on the set D win. Every such D on sparse random graphs."""
    rng = random.Random(7)
    checked = 0
    for _ in range(80):
        n = rng.randrange(8, 12)
        edges = {
            (rng.randrange(max(0, v - rng.choice([1, 2, 20])), v), v)
            for v in range(1, n)
        }
        edges |= {
            tuple(sorted(rng.sample(range(n), 2))) for _ in range(rng.randrange(8))
        }
        g = graph(n, sorted(edges))
        triples = list(verify.guard_lemma_triples(g))
        if triples:
            win = verify.winning_positions(g, 3, True)
            assert all(win[d] == (1 << n) - 1 for d in triples)
            checked += len(triples)
    assert checked > 1000


def test_generator_misses_no_cubic_graph_of_order_twelve() -> None:
    """A walk through the cubic graphs on 12 vertices by edge switches, not using the generator: every graph met
    to which the guard lemma does not apply must be among the survivors, and both cubic survivors are met."""
    listed = [g for g in verify.survivors(12) if all(verify.POP[x] == 3 for x in g)]
    classes: list[list[int]] = []
    for g in listed:
        if not any(verify.isomorphic(g, h) for h in classes):
            classes.append(g)
    assert len(classes) == 2
    met = set()
    rng = random.Random(3)
    edges = [tuple(sorted(e)) for e in cycle(12)] + [(i, i + 6) for i in range(6)]
    for _ in range(12000):
        (a, b), (c, d) = rng.sample(edges, 2)
        if rng.random() * 2 < 1:
            c, d = d, c
        new = [tuple(sorted((a, c))), tuple(sorted((b, d)))]
        if len({a, b, c, d}) < 4 or any(e in edges for e in new):
            continue
        edges = [e for e in edges if e not in ((a, b), tuple(sorted((c, d))))] + new
        g = graph(12, edges)
        if verify.connected(g) and not verify.guard_lemma_applies(g):
            where = [i for i, h in enumerate(classes) if verify.isomorphic(g, h)]
            assert len(where) == 1
            met.add(where[0])
    assert met == {0, 1}


def test_nineteen_vertices_for_five_cops() -> None:
    """The hypotheses of Lemma 3.1 of arXiv:2612.35905 for the 4-regular graph of PROOF.md, Section 6, and domination number 5."""
    rows = [
        [1, 4, 7, 18], [0, 2, 9, 12], [1, 3, 6, 14], [2, 4, 8, 11], [0, 3, 5, 15], [4, 6, 13, 17], [2, 5, 7, 10],
        [0, 6, 8, 16], [3, 7, 9, 13], [1, 8, 10, 17], [6, 9, 11, 15], [3, 10, 12, 18], [1, 11, 13, 16], [5, 8, 12, 14],
        [2, 13, 15, 18], [4, 10, 14, 16], [7, 12, 15, 17], [5, 9, 16, 18], [0, 11, 14, 17],
    ]  # fmt: skip
    assert all(i in rows[j] for i in range(19) for j in rows[i])
    assert all(len(row) == 4 for row in rows)
    for i, j in combinations(range(19), 2):
        assert len(set(rows[i]) & set(rows[j])) <= (
            0 if j in rows[i] else 1
        )  # no triangle, no 4-cycle
    balls = [1 << i | sum(1 << j for j in row) for i, row in enumerate(rows)]
    full = (1 << 19) - 1
    assert not any(a | b | c | d == full for a, b, c, d in combinations(balls, 4))
    assert balls[0] | balls[1] | balls[3] | balls[5] | balls[15] == full


def test_order13_list() -> None:
    """Three graphs of the off-CI list, and that no two of the listed graphs are isomorphic."""
    import json
    from pathlib import Path

    data = json.loads(
        Path(verify.__file__).with_name("order13.json").read_text(encoding="utf-8")
    )
    graphs = [verify.parse_graph6(g) for g, _, _ in data["graphs_cc_c"]]
    assert len(graphs) == data["count"] and all(verify.connected(g) for g in graphs)
    assert not any(verify.isomorphic(a, b) for a, b in combinations(graphs, 2))
    wide = [g for g, (_, cc, c) in zip(graphs, data["graphs_cc_c"]) if cc - c >= 2]
    assert len(wide) == data["count_gap_two"] == 1
    assert verify.isomorphic(wide[0], verify.parse_graph6("L?ABEagE`gH``c"))
    for g in graphs[::9]:
        assert verify.number_of_cops(g, True) == 4


def test_check_lemmas_from_the_definitions() -> None:
    """PROOF.md: the statements on small cases with a separate solver and generator, and 9 wrong statements that must be noticed."""
    from problems.attacking_robber_small import check_lemmas

    assert check_lemmas.main(["check_lemmas.py"]) == 0
    assert check_lemmas.main(["check_lemmas.py", "--self-test"]) == 0
