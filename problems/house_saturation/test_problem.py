"""Tests for problems/house_saturation."""

from __future__ import annotations

import random
import subprocess
import sys
from itertools import combinations, permutations
from pathlib import Path

import pytest

from problems.house_saturation import search, verify

HERE = Path(__file__).parent
WITNESS = verify.witness
HOUSE = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4), (0, 2)]  # 5-cycle 0 1 2 3 4 with the chord 0 2


def brute_house(g: verify.Graph) -> bool:
    return any(
        all(p[b] in g[p[a]] for a, b in HOUSE)
        for five in combinations(range(len(g)), 5)
        for p in permutations(five)
    )


def random_graph(rng: random.Random, n: int) -> verify.Graph:
    chance = rng.choice([25, 40, 55])
    return verify.graph(n, [[a, b] for a, b in combinations(range(n), 2) if rng.randrange(100) < chance])


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify/good").glob("*")), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify/bad").glob("*")), ids=lambda p: p.stem)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) != 0


def test_house_tests_agree_with_all_placements() -> None:
    rng = random.Random(1)
    seen = set()
    for _ in range(150):
        g = random_graph(rng, rng.choice([5, 6]))
        has = brute_house(g)
        seen.add(has)
        assert verify.has_house(g) == has
        if not has:
            masks = tuple(sum(1 << w for w in x) for x in g)
            for a, b in combinations(range(len(g)), 2):
                if b not in g[a]:
                    assert search.makes_house(masks, a, b) == brute_house(verify.with_edge(g, a, b))
    assert seen == {True, False}


def test_the_two_enumerations_agree() -> None:
    """Edge by edge (search.py) and vertex by vertex (verify.py) give the same numbers of graphs."""
    level = search.trees(7)
    counts = {6: len(level)}
    for edges in range(7, 10):
        level = {
            search.label(search.add(g, u, v))
            for g in level
            for v in range(7)
            for u in range(v)
            if not g[u] >> v & 1 and not search.makes_house(g, u, v)
        }
        classes: list = []
        for g in level:
            if not any(search.isomorphic(g, h) for h in classes):
                classes.append(g)
        counts[edges] = len(classes)
    other = [verify.size(g) for g in verify.house_free(7, 9)]
    assert counts == {e: other.count(e) for e in range(6, 10)}


def test_enumeration_finds_a_value_that_is_too_large(monkeypatch: pytest.MonkeyPatch) -> None:
    """With 11 recorded for n = 8 (true for the general formula), only the enumeration can object."""
    pool = [[*map(sorted, e)] for e in ([[0, 1], [0, 2], [0, 3], [0, 4], [1, 4], [2, 4], [3, 4], [1, 5]],)]
    pool[0] += [[0, 6], [0, 7], [6, 7]]
    record = {"small_to": 8, "upper_to": 8, "odd_to": 7, "odd_counts": [4], "large": []}
    small = []
    for n in range(5, 8):
        value, graphs = search.smallest(n)
        small.append({"n": n, "sat": value, "extremal": [search.edge_list(g) for g in graphs]})
    record["small"] = [*small, {"n": 8, "sat": 11, "extremal": pool}]
    true_formula = verify.formula
    monkeypatch.setattr(verify, "formula", lambda n: 11 if n == 8 else true_formula(n))
    monkeypatch.setattr(verify, "witness", lambda n: verify.graph(8, pool[0]) if n == 8 else WITNESS(n))
    with pytest.raises(verify.Bad, match="only 10 edges"):
        verify.check(record)


def test_order_15_list_is_the_families_without_leaves() -> None:
    """offci/extremal_15_mindeg2.txt: all found with minimum degree at least 2 and at most 21 edges (off-CI)."""
    lines = (HERE / "offci/extremal_15_mindeg2.txt").read_text().split("\n")[:-1]
    graphs = [verify.from_graph6(line.split()[0]) for line in lines]
    assert all(verify.size(g) == 21 and verify.is_saturated(g) for g in graphs)
    made = [g for g in verify.families(15) if min(map(len, g)) >= 2]
    assert len(made) == len(graphs) == 8
    assert all(any(verify.same(g, h) for h in made) for g in graphs)


def test_lemma_4_5_is_reached_and_holds_on_its_graph() -> None:
    """No graph of the complete lists or the random runs meets the hypothesis of PROOF.md 4.5; this one does."""
    path = HERE / "offci/lemma_4_5_graph.txt"
    g = verify.from_graph6(path.read_text().split()[0])
    assert len(g) == 14 and verify.size(g) == 24 and verify.is_saturated(g)
    done = subprocess.run([sys.executable, "check_lemmas.py", str(path)], cwd=HERE, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout
    assert "12 4.5 two different P pairs" in done.stdout and "1 graphs, 0 failures" in done.stdout
