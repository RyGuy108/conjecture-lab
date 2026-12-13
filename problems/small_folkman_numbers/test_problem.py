"""Tests for problems/small_folkman_numbers: constructions re-check and verify.py's controls behave."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.small_folkman_numbers import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_g8_construction_matches_record(tmp_path: Path) -> None:
    n, triples = search.g8_triples()
    assert n == 63 and len(triples) == 84
    assert search.is_ok(n, search.adjacency(n, triples), "C4")
    out = tmp_path / "g8.json"
    search.write_witness(out, n, triples, "C4")
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_sat_agrees_on_controls() -> None:
    n, triples = search.g8_triples()
    assert search.two_colouring(n, triples) is None
    # G8 minus a vertex is 2-colourable (arXiv:2605.16542 says every vertex-deleted subgraph fails)
    rest = [t for t in triples if 0 not in t]
    col = search.two_colouring(n, rest)
    assert col is not None and all(len({col[x] for x in t}) == 2 for t in rest)


@pytest.mark.parametrize(
    ("n", "lines", "c4_free", "j4_free"),
    [
        (7, [(0, 1, 2), (0, 3, 4), (1, 3, 5)], False, False),  # Berge triangle: extra triangle 0-1-3
        (8, [(0, 1, 2), (1, 3, 4), (3, 5, 6), (5, 0, 7)], False, True),  # Berge 4-cycle 0-1-3-5
        (9, [(0, 1, 2), (2, 3, 4), (4, 5, 6), (6, 7, 8)], True, True),  # a linear path
    ],
)
def test_forbidden_checks_agree_with_verify(n: int, lines: list, c4_free: bool, j4_free: bool) -> None:
    adj = search.adjacency(n, lines)
    vadj = [{w for w in range(n) if (adj[v] >> w) & 1} for v in range(n)]
    assert search.is_ok(n, adj, "C4") is c4_free
    assert search.is_ok(n, adj, "J4") is j4_free
    assert (verify.contains_forbidden(n, vadj, "C4") is None) is c4_free
    assert (verify.contains_forbidden(n, vadj, "J4") is None) is j4_free
