"""Tests for problems/generalized_schur_four_colour: verify.py re-checks the recorded colourings,
accepts the good controls, rejects the bad ones, agrees with brute force, and the SAT search
reproduces small known values."""

from __future__ import annotations

import itertools
import json
import random
from pathlib import Path

import pytest

from problems.generalized_schur_four_colour import search, verify, verify_upper

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def brute_good(col: list[int], t: list[int]) -> bool:
    n = len(col)
    for c in range(4):
        cls = [i + 1 for i in range(n) if col[i] == c]
        for xs in itertools.combinations_with_replacement(cls, t[c] - 1):
            if sum(xs) <= n and col[sum(xs) - 1] == c:
                return False
    return True


def test_verify_matches_brute_force() -> None:
    rng = random.Random(11)
    for _ in range(400):
        n = rng.randint(1, 18)
        t = [rng.randint(3, 5) for _ in range(4)]
        col = [rng.randrange(4) for _ in range(n)]
        rec = {"t": t, "n": n, "colouring": col, "lower_bound": n + 1}
        assert (verify.check_record(rec) is None) == brute_good(col, t)


def test_search_reproduces_small_values() -> None:
    # A found colouring passes verify.py (the full reproductions of 77 and 107 are in RESULT.md).
    res, col = search.solve_sat(30, (3, 3, 3, 4))
    assert res and verify.check_record({"t": [3, 3, 3, 4], "n": 30, "colouring": col,
                                        "lower_bound": 31}) is None


def test_symmetry_breaking_keeps_satisfiability() -> None:
    for n in (20, 44):
        a, _ = search.solve_sat(n, (3, 3, 3, 3), symbreak=True)
        b, _ = search.solve_sat(n, (3, 3, 3, 3), symbreak=False)
        assert a == b


def test_cnf_has_no_unit_clauses() -> None:
    # A unit clause shifts CaDiCaL's clause ids and breaks LRAT checking (search.py).
    assert all(len(cl) >= 2 for cl in search.clauses(40, (3, 3, 3, 5)))


def test_verify_upper_accepts_recorded_runs() -> None:
    assert verify_upper.main([str(HERE / "upper_bounds.json")]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify_upper" / "good").glob("*.json")))
def test_upper_good_controls(path: Path) -> None:
    assert verify_upper.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify_upper" / "bad").glob("*.json")))
def test_upper_bad_controls(path: Path) -> None:
    assert verify_upper.main([str(path)]) == 1


@pytest.mark.parametrize("t", [(3, 3, 3, 3), (3, 3, 4, 4), (3, 4, 4, 4), (3, 3, 3, 6), (5, 3, 4, 3)])
def test_search_cnf_matches_independent_rebuild(t) -> None:
    data, count = search.cnf_bytes(23, t)
    text, count2 = verify_upper.build_cnf(list(t), 23)
    assert count == count2 and data.decode() == text


def test_upper_bound_runs_agree_with_lower_bounds() -> None:
    lows = {tuple(r["t"]): r["lower_bound"]
            for r in json.loads((HERE / "result.json").read_text())["records"]}
    for run in json.loads((HERE / "upper_bounds.json").read_text())["runs"]:
        assert lows[tuple(run["t"])] == run["n"]  # exact value S(4; t) = n


@pytest.mark.parametrize("t,aux", [((3, 3, 3, 6), 6), ((3, 3, 4, 5), 5), ((5, 3, 6, 3), 5)])
def test_aux_cnf_matches_independent_rebuild(t, aux) -> None:
    data, count = search.cnf_bytes(19, t, aux=aux)
    text, count2 = verify_upper.build_cnf(list(t), 19, aux)
    assert count == count2 and data.decode() == text


@pytest.mark.parametrize("n", [30, 44, 45])
def test_aux_encoding_agrees_with_direct(n) -> None:
    # (3,3,3,6) has good colourings far beyond 45; (3,3,3,3) has none at 45 (Schur S(4) = 44).
    for t in [(3, 3, 3, 6), (3, 3, 3, 3)]:
        a, _ = search.solve_sat(n, t, aux=0)
        b, col = search.solve_sat(n, t, aux=5)
        assert a == b
        if b:
            assert verify.check_record({"t": list(t), "n": n, "colouring": col,
                                        "lower_bound": n + 1}) is None


def test_no_repeated_literals() -> None:
    for t, aux in [((3, 3, 3, 6), 6), ((3, 3, 4, 5), 5)]:
        assert all(len(set(cl)) == len(cl) >= 2 for cl in search.clauses_aux(25, t, aux))
