"""Tests for problems/gated_transversals_cubic: verify.py accepts the record and its parts can say no."""

from __future__ import annotations

import gzip
import itertools
import json
import random

import pytest

from problems.gated_transversals_cubic import search, verify
from problems.gated_transversals_cubic.verify import FREE, Bad, Builder

K4 = {(i, j): 1 for i, j in itertools.combinations(range(4), 2)}
K33 = {(i, j): 1 for i in range(3) for j in range(3, 6)}


def plain(n: int, graph: dict) -> list[list[int]]:
    return verify.expand(n, graph, {k: ("",) * c for k, c in graph.items()})


def test_verify_accepts_recorded_result(capsys: pytest.CaptureFixture[str]) -> None:
    assert verify.main([]) == 0
    assert capsys.readouterr().out.count("CLAIM: ") == 2


def test_domination_can_fail() -> None:
    kinds = {w: verify.word_profiles(w) for w in ("", "p", "t", "D", "tt")}
    for new, old in (("p", ""), ("t", ""), ("D", ""), ("D", "t"), ("t", "p"), ("tt", "t"), ("t", "D")):
        assert not verify.dominates(kinds[new], kinds[old])
    assert not verify.dominates(set(), kinds["p"]) and not verify.dominates(kinds["p"], set())


@pytest.mark.parametrize(("word", "short"), [("pp", ""), ("pt", "t"), ("tp", "t"), ("pDp", "D"), ("Dt", "tt")])
def test_lemma_2_directly(word: str, short: str) -> None:
    """Every colouring of K with the shorter string, restricted to K, extends to K with the longer string."""
    rng = random.Random(len(word) + 7 * len(short))
    checked = 0
    while checked < 12:
        n = rng.randint(2, 4)
        edges = [e for e in itertools.combinations(range(n), 2) if rng.random() < 0.6]
        if (0, 1) in edges:
            continue
        restricted = []
        for w in (word, short):
            b = Builder()
            for _ in range(n):
                b.unit("p")
            for x, y in edges:
                b.edge(x, y)
            b.join(0, 1, w)
            if min(verify.distances(b.adj, 0)) < 0:
                break
            restricted.append({tuple(label[:n]) for label in verify.labellings(b.adj)})
        else:
            assert restricted[1] <= restricted[0]
            assert restricted[1]
            checked += 1


def test_forest_colouring_check_says_no() -> None:
    record = json.loads(verify.RECORDED.read_text())
    lines = gzip.open(verify.HERE / record["colourings"], "rt").read().splitlines()
    graph = verify.read_multigraphs(verify.HERE / record["multigraphs"])[2][0]
    group = verify.canonical(2, graph)[1]
    changed = 0
    for words, line in zip(verify.instances(2, graph, group), lines, strict=False):
        adj = verify.expand(2, graph, words)
        label = [int(c) for c in line]
        assert verify.is_forest_colouring(adj, label)
        assert not verify.is_forest_colouring(adj, label[:-1])
        assert not verify.is_forest_colouring(adj, [FREE] * len(adj))
        assert not verify.is_forest_colouring(adj, [4, *label[1:]])
        for v in range(len(adj)):
            for k in range(4):
                other = [*label[:v], k, *label[v + 1 :]]
                good = verify.is_forest_colouring(adj, other)
                far = all(
                    other[x] != other[y] or other[x] == FREE or verify.distances(adj, x)[y] > verify.T[other[x]]
                    for x, y in itertools.combinations(range(len(adj)), 2)
                )
                free = [x for x in range(len(adj)) if other[x] == FREE]
                inside = sum(y in free for x in free for y in adj[x]) // 2
                sides = verify.sides(adj, other)
                forest = sides is not None and inside == len(free) - len({sides[0][x] for x in free})
                assert good == (far and forest)
                changed += not good
    assert changed > 100


def test_exhaustive_search_on_known_graphs() -> None:
    assert verify.triangle_partition_uncolourable(plain(4, K4))
    assert not verify.colourable(plain(4, K4))  # the same by the plain search, without Lemma 10
    assert not verify.triangle_partition_uncolourable(plain(6, K33))
    assert verify.colourable(plain(2, {(0, 1): 3}))
    ring = {}  # R_k, the ring of k diamonds: T(R_k) has a colouring exactly when k is even (Romaniello, Theorem 4.3)
    for k, answer in ((2, False), (3, True), (4, False)):
        ring = {}
        for i in range(k):
            a, b, c, d = range(4 * i, 4 * i + 4)
            for x, y in ((a, b), (a, c), (b, c), (b, d), (c, d), (d, (d + 1) % (4 * k))):
                ring[min(x, y), max(x, y)] = 1
        assert verify.triangle_partition_uncolourable(plain(4 * k, ring)) == answer
    with pytest.raises(Bad):
        verify.triangle_partition_uncolourable(verify.expand(2, {(0, 1): 3}, {(0, 1): ("", "", "D")}))


def test_multigraph_list_must_be_complete() -> None:
    lists = verify.read_multigraphs(verify.HERE / "multigraphs.txt")
    small = {n: lists[n] for n in (2, 4, 6)}
    verify.MAX_ORDER, old = 18, verify.MAX_ORDER
    try:
        assert {n: len(g) for n, g in verify.check_multigraphs(small).items()} == {2: 2, 4: 5, 6: 17}
        for wrong in (small[6][:-1], [*small[6][:-1], small[6][0]], [*small[6], small[6][0]]):
            with pytest.raises(Bad):
                verify.check_multigraphs({**small, 6: wrong})
    finally:
        verify.MAX_ORDER = old


def test_isomorphism() -> None:
    rng = random.Random(5)
    graphs = [verify.from_graph6(g) for g in json.loads(verify.RECORDED.read_text())["graphs"]]
    for i, g in enumerate(graphs):
        p = list(range(len(g)))
        rng.shuffle(p)
        moved: list[list[int]] = [[] for _ in g]
        for v, nbrs in enumerate(g):
            moved[p[v]] = [p[x] for x in nbrs]
        assert [verify.isomorphic(moved, h) for h in graphs] == [j == i for j in range(len(graphs))]


def test_search_finds_and_refuses() -> None:
    rng = random.Random(1)
    assert search.forest_colouring(plain(4, K4), rng) is None
    adj = plain(6, K33)
    found = search.forest_colouring(adj, rng)
    assert found is not None and verify.is_forest_colouring(adj, [int(c) for c in found])
    assert verify.from_graph6(search.graph6(adj)) == [sorted(a) for a in adj]


def test_check_lemmas_from_the_definitions() -> None:
    """PROOF.md: the statements on small cases from the definitions, and 47 wrong statements that must be noticed."""
    from problems.gated_transversals_cubic import check_lemmas

    assert check_lemmas.main([]) == 0
    assert check_lemmas.main(["--self-test"]) == 0
