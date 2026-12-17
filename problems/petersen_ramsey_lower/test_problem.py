"""Tests for problems/petersen_ramsey_lower: search rebuilds result.json and verify.py re-checks it."""

from __future__ import annotations

import json
import random
import shutil
from pathlib import Path

import networkx as nx
import pytest

from problems.petersen_ramsey_lower import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_bound() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert data["n"] == 21 and data["lower_bound"] == 22


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_rebuilds_result(tmp_path: Path) -> None:
    out = tmp_path / "built.json"
    assert search.main(["build", "--out", str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_finds_petersen_itself() -> None:
    p = nx.petersen_graph()
    adj = [set(p[i]) for i in range(10)]
    c = verify.find_petersen(adj)
    assert c is not None and verify.check_copy(adj, c)
    p.remove_edge(0, 1)
    assert verify.find_petersen([set(p[i]) for i in range(10)]) is None


def test_checker_matches_networkx_on_small_graphs() -> None:
    rng = random.Random(11)
    pet = nx.petersen_graph()
    hits = 0
    for _ in range(60):
        n = rng.randint(10, 12)
        p = rng.choice([5, 6, 7, 8])
        g = nx.Graph()
        g.add_nodes_from(range(n))
        g.add_edges_from((i, j) for i in range(n) for j in range(i + 1, n) if rng.randrange(10) < p)
        expect = any(True for _ in nx.algorithms.isomorphism.GraphMatcher(g, pet).subgraph_monomorphisms_iter())
        got = verify.find_petersen([set(g[i]) for i in range(n)]) is not None
        assert got == expect
        hits += expect
    assert 5 < hits < 55


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_c_checker_matches_verify() -> None:
    rows = json.loads((HERE / "result.json").read_text())["red"]
    assert search.c_check(rows) == (0, 0)
    bad = json.loads((HERE / "controls/verify/bad/sachs21_flip_0_1.json").read_text())["red"]
    assert search.c_check(bad) == (1, 0)
    assert search.extend(rows) is False
