"""Tests for problems/udg_five_chromatic_disks: the search finds what it reports and verify.py re-checks it."""

from __future__ import annotations

import json
from pathlib import Path

from problems.udg_five_chromatic_disks import search, verify

HERE = Path(__file__).parent


def test_heule_candidate_sizes() -> None:
    # arXiv:1805.12181: V151 has 151 points and V1939 has 1939.
    _, nb, nc = search.candidate_set()
    assert (nb, nc) == (151, 1939)


def test_rotations_are_unit() -> None:
    for z in (search.T1, search.T3, search.T3H, search.T4):
        assert search.is_unit(z, search.ORIGIN)
    assert not search.is_unit(search.cadd(search.ONE, search.ONE), search.ORIGIN)


def test_sign_is_exact() -> None:
    # sqrt(15) - sqrt(3) sqrt(5) = 0; 1 - sqrt(3) < 0; 99 sqrt(11) - 328 > 0 (99^2*11 = 107811 > 328^2 = 107584)
    assert verify.sign([0, 0, 0, 0, 0, 0, 0, 0]) == 0
    assert verify.sign([1, -1, 0, 0, 0, 0, 0, 0]) == -1
    assert verify.sign([-328, 0, 0, 0, 99, 0, 0, 0]) == 1


def test_lrat_checker_rejects_a_bad_step() -> None:
    clauses = [[1, 2], [-1, 2], [1, -2], [-1, -2]]
    good = b"5 1 0 1 3 0\n6 0 5 2 4 0\n"
    assert verify.check_lrat(clauses, good)
    assert not _accepts(clauses, b"5 1 0 1 0\n6 0 5 2 4 0\n")  # hints do not conflict
    assert not _accepts(clauses, b"5 1 0 1 3 0\n")  # no empty clause


def _accepts(clauses, data):
    try:
        return verify.check_lrat(clauses, data)
    except verify.Bad:
        return False


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_recorded_counts_match_claim() -> None:
    rec = json.loads((HERE / "result.json").read_text())
    assert rec["claimed"] == {"vertices": len(rec["points"]), "edges": len(rec["edges"])}


def test_controls() -> None:
    for path in sorted((HERE / "controls" / "verify" / "good").glob("*.json")):
        assert verify.main([str(path)]) == 0, path
    for path in sorted((HERE / "controls" / "verify" / "bad").glob("*.json")):
        assert verify.main([str(path)]) != 0, path
