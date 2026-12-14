"""Tests for problems/q8_c4_free_extremal: the record is what the search finds, its sizes are the
known values, and verify.py's square test agrees with a brute-force 4-cycle search."""

from __future__ import annotations

import itertools
import json
import random
import shutil

import pytest

from problems.q8_c4_free_extremal import search, verify


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_recorded_sizes() -> None:
    data = json.loads(verify.RECORDED.read_text())
    assert {e["n"]: e["size"] for e in data["entries"]} == {3: 9, 4: 24, 5: 56, 6: 132, 7: 304, 8: 682}


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_recorded_result_is_what_the_search_finds() -> None:
    assert json.loads(verify.RECORDED.read_text())["entries"] == search.record()["entries"]


def has_4_cycle_brute(edges: list[tuple[int, int]]) -> bool:
    """Any 4 distinct vertices a, b, c, d with a-b-c-d-a all edges (no hypercube structure used)."""
    adj: dict[int, set[int]] = {}
    for u, v in edges:
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)
    for a, c in itertools.combinations(adj, 2):
        if len(adj[a] & adj[c]) >= 2:
            return True
    return False


@pytest.mark.parametrize("seed", range(80))
def test_square_check_matches_brute_force(seed: int) -> None:
    rng = random.Random(seed)
    n = rng.choice([2, 3, 4, 5])
    all_edges = [(x, x | 1 << i) for x in range(1 << n) for i in range(n) if not x >> i & 1]
    k = rng.randint(0, len(all_edges))
    chosen = rng.sample(all_edges, k)
    entry = {"n": n, "size": k, "edges": [list(e) for e in chosen]}
    assert (verify.check_entry(entry) is None) == (not has_4_cycle_brute(chosen))


def test_every_added_edge_makes_a_square() -> None:
    """The recorded 682-edge set is maximal: adding any missing edge of Q_8 creates a 4-cycle."""
    data = json.loads(verify.RECORDED.read_text())
    entry = next(e for e in data["entries"] if e["n"] == 8)
    present = {tuple(e) for e in entry["edges"]}
    for x in range(256):
        for i in range(8):
            if not x >> i & 1 and (x, x | 1 << i) not in present:
                bigger = {"n": 8, "size": 683, "edges": entry["edges"] + [[x, x | 1 << i]]}
                assert verify.check_entry(bigger) is not None


def test_682_witness_is_odd_square() -> None:
    """Every square of Q_8 keeps 1 or 3 of its edges, as for the odd-square sets of
    arXiv:2603.29127 (whose largest size is 682)."""
    data = json.loads(verify.RECORDED.read_text())
    entry = next(e for e in data["entries"] if e["n"] == 8)
    present = {tuple(e) for e in entry["edges"]}
    for x in range(256):
        for i, j in itertools.combinations(range(8), 2):
            if x >> i & 1 or x >> j & 1:
                continue
            a, b = x | 1 << i, x | 1 << j
            kept = sum(e in present for e in [(x, a), (x, b), (a, a | b), (b, a | b)])
            assert kept in (1, 3)
