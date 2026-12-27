"""Tests for problems/house_saturation_even: the record, the two programs against each other, and the lemma check."""

from __future__ import annotations

import json
import random
import subprocess
import sys
from itertools import combinations, permutations
from pathlib import Path

import pytest

from problems.house_saturation_even import search, verify

HERE = Path(__file__).resolve().parent
HOUSE = [(0, 1), (1, 2), (0, 2), (0, 4), (4, 3), (3, 2)]  # triangle 0 1 2 and path 0 4 3 2


def house_by_definition(n: int, pairs: set[tuple[int, int]]) -> bool:
    """Some five vertices, in some order, carry the six edges of the house."""
    for five in combinations(range(n), 5):
        for order in permutations(five):
            if all((min(order[a], order[b]), max(order[a], order[b])) in pairs for a, b in HOUSE):
                return True
    return False


def random_pairs(rng: random.Random, n: int) -> set[tuple[int, int]]:
    p = rng.choice([0.3, 0.45, 0.6])
    return {(a, b) for a, b in combinations(range(n), 2) if rng.random() < p}


def test_both_house_tests_agree_with_the_definition() -> None:
    rng = random.Random(20261227)
    seen = {True: 0, False: 0}
    for _ in range(300):
        n = rng.randint(5, 7)
        pairs = random_pairs(rng, n)
        expected = house_by_definition(n, pairs)
        seen[expected] += 1
        assert verify.has_house(verify.graph(n, [list(e) for e in pairs])) == expected
        assert search.has_house(search.from_edges(n, sorted(pairs))) == expected
    assert min(seen.values()) >= 50


def test_both_saturation_tests_agree() -> None:
    rng = random.Random(7)
    for _ in range(300):
        n = rng.randint(5, 9)
        pairs = random_pairs(rng, n)
        g = search.from_edges(n, sorted(pairs))
        assert search.saturated(g) == verify.is_saturated(verify.graph(n, [list(e) for e in pairs]))
    for n in (6, 8, 10, 12):
        for _, g in search.families(n):
            assert search.saturated(g) and verify.is_saturated(verify.graph(n, search.edge_list(g)))


@pytest.mark.parametrize(("n", "most", "count", "saturated"), [(6, 8, 45, 3), (7, 9, 150, 5), (8, 11, 737, 7)])
def test_both_enumerations_agree(n: int, most: int, count: int, saturated: int) -> None:
    ours = search.house_free(n, most)
    theirs = verify.house_free(n, most)
    assert len(ours) == len(theirs) == count
    assert sum(search.saturated(g) for g in ours) == sum(verify.is_saturated(g) for g in theirs) == saturated


def test_record_is_what_search_finds() -> None:
    record = json.loads((HERE / "result.json").read_text())
    for row in record["small"]:
        found = [g for g in search.saturated_graphs(row["n"], 1) if search.excess(g) == 1]
        assert sorted(search.name_of(g) for g in found) == sorted(item["name"] for item in row["graphs"])
        for item in row["graphs"]:
            g = search.from_edges(row["n"], [tuple(e) for e in item["edges"]])
            assert any(search.isomorphic(g, h) for h in found)
    assert record["family_counts"] == [len(search.families(n)) for n in range(6, record["families_to"] + 1, 2)]
    odd = json.loads((HERE.parent / "house_saturation" / "result.json").read_text())
    for row in record["listed"][1:]:
        assert [r["graph6"] for r in odd["large"] if r["n"] == row["n"]] == [row["graph6"]]


def test_graph6_round_trip() -> None:
    for n in (6, 8, 10):
        for _, g in search.families(n):
            code = search.to_graph6(g)
            assert search.from_graph6(code) == g
            assert [sorted(nb) for nb in verify.from_graph6(code)] == [search.bits(m) for m in g]


def test_pendant_triangles_and_strip() -> None:
    g = search.member("R", 2, 1)
    assert len(search.pendant_triangles(g)) == 3
    assert search.isomorphic(search.strip(g), search.base("R"))
    assert not search.pendant_triangles(search.N1) and not search.pendant_triangles(search.N2)


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")), ids=lambda p: p.stem)
def test_verify_rejects_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_lemma_check_passes() -> None:
    done = subprocess.run([sys.executable, "check_lemmas.py"], cwd=HERE, capture_output=True, text=True)
    assert done.returncode == 0, done.stdout[-3000:]
    assert " 0 failures" in done.stdout
    assert "Lemma 2: G' is house-saturated iff h is eligible" in done.stdout
