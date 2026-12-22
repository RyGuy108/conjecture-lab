"""Tests for problems/octahedron_ramsey_k222: verify.py and verify_unsat.py accept the records,
reject near misses, and agree with brute force on small cases."""

from __future__ import annotations

import json
import random
from itertools import combinations
from pathlib import Path

import pytest

from problems.octahedron_ramsey_k222 import search, verify, verify_unsat

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_bound() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert data["n"] == 29 and data["lower_bound"] == 30


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_rebuilds_result_colouring(tmp_path: Path) -> None:
    out = tmp_path / "paley.json"
    assert search.main(["paley", "--out", str(out)]) == 0
    assert json.loads(out.read_text())["red"] == json.loads((HERE / "result.json").read_text())["red"]


def brute_has_octahedron(adj: list[set[int]]) -> bool:
    n = len(adj)
    for six in combinations(range(n), 6):
        for parts in verify_unsat.splits(six):
            if all(v in adj[u] for u, v in verify_unsat.cross_edges(parts)):
                return True
    return False


def test_finder_matches_brute_force() -> None:
    rng = random.Random(7)
    hits = 0
    for _ in range(80):
        n = rng.randint(6, 9)
        p = rng.choice([0.5, 0.7, 0.85])
        adj = [set() for _ in range(n)]
        for u, v in combinations(range(n), 2):
            if rng.random() < p:
                adj[u].add(v)
                adj[v].add(u)
        c = verify.find_octahedron(adj)
        assert (c is not None) == brute_has_octahedron(adj)
        if c is not None:
            hits += 1
            assert verify.check_copy(adj, c)
    assert 10 < hits < 80


def test_octahedron_itself() -> None:
    adj = [{j for j in range(6) if j != i and j != i ^ 1} for i in range(6)]
    assert verify.find_octahedron(adj) is not None
    adj[0].discard(2)
    adj[2].discard(0)
    assert verify.find_octahedron(adj) is None


def test_splits_are_the_15_matchings() -> None:
    ms = {frozenset(frozenset(p) for p in parts) for parts in verify_unsat.splits(tuple(range(6)))}
    assert len(ms) == 15


def test_unsat_self_test_and_small_instance() -> None:
    assert verify_unsat.self_test() is None
    nv, cl = verify_unsat.build_prime(29, 1, 30)
    text = verify_unsat.canonical(nv, cl)
    rec = json.loads((HERE / "unsat.json").read_text())["instances"]["cyclic29x1"]
    assert verify_unsat.check_instance("cyclic29x1", rec, text) is None


def test_lrat_checker_rejects_near_misses() -> None:
    cnf = "p cnf 2 4\n1 2 0\n-1 2 0\n1 -2 0\n-1 -2 0\n"
    good = "5 2 0 1 2 0\n6 0 5 3 4 0\n"
    assert verify_unsat.lrat_check(cnf, good) is None
    assert verify_unsat.lrat_check(cnf, "5 2 0 1 2 0\n") is not None  # no empty clause
    assert verify_unsat.lrat_check(cnf, "5 2 0 1 0\n6 0 5 3 4 0\n") is not None  # bad hints
    assert verify_unsat.lrat_check(cnf, "5 2 0 1 2 0\n6 0 5 3 0\n") is not None


@pytest.mark.parametrize("name", ["lrat_not_checked.json", "missing_instance.json"])
def test_unsat_structure_rejects(name: str) -> None:
    data = json.loads((HERE / "controls" / "verify_unsat" / "bad" / name).read_text())
    assert verify_unsat.check_structure(data) is not None


def test_unsat_structure_accepts_record() -> None:
    assert verify_unsat.check_structure(json.loads((HERE / "unsat.json").read_text())) is None
