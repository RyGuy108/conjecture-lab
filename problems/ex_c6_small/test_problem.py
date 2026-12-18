"""Tests for problems/ex_c6_small: verify.py re-checks the recorded witnesses, and the search
programs reach known exact values ex(n, C6) on small n."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.ex_c6_small import search, verify

HERE = Path(__file__).parent

# Exact values from the Afzaly-McKay table (n <= 37 exact).
KNOWN = {9: 20, 13: 30, 16: 37, 20: 48}


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_bounds() -> None:
    data = json.loads((HERE / "result.json").read_text())
    got = {g["n"]: g["edge_count"] for g in data["graphs"]}
    assert got == {37: 95, 38: 98, 39: 101, 40: 105, 41: 108}


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_checkers_agree_on_hexagon_plus_chords() -> None:
    hexagon = [[i, (i + 1) % 6] for i in range(6)]
    assert not search.is_c6_free(6, hexagon)
    assert search.is_c6_free(6, hexagon[:-1])
    k5 = [[i, j] for i in range(5) for j in range(i + 1, 5)]
    assert search.is_c6_free(6, k5 + [[0, 5]])
    assert not search.is_c6_free(6, k5 + [[0, 5], [1, 5]])


def test_recorded_graphs_pass_search_checker() -> None:
    data = json.loads((HERE / "result.json").read_text())
    for g in data["graphs"]:
        assert search.is_c6_free(g["n"], g["edges"])


@pytest.mark.parametrize("n", sorted(KNOWN))
def test_lns_reaches_known_small_values(n: int) -> None:
    edges = search.run_lns(n, 5, seed=1)
    assert search.is_c6_free(n, edges)
    assert len(edges) == KNOWN[n]
