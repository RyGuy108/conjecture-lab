"""Tests for problems/ordered_ramsey_alt_paths: the search reproduces small published values,
the two encodings agree, and the verify scripts accept the recorded results."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from problems.ordered_ramsey_alt_paths import search, verify, verify_unsat

HERE = Path(__file__).parent

# R_ord(K_a, P_b^alt) from Table 15 of arXiv:2604.16188 (small entries only).
PUBLISHED = {(3, 3): 5, (3, 4): 8, (3, 5): 10, (3, 6): 13, (4, 3): 7, (4, 4): 11}


@pytest.mark.parametrize("ab", sorted(PUBLISHED))
@pytest.mark.parametrize("enc", ["dp", "direct"])
def test_search_reproduces_published_values(ab, enc, tmp_path) -> None:
    a, b = ab
    r = PUBLISHED[ab]
    ok, red, _, _ = search.solve(r - 1, a, b, enc)
    assert ok
    rec = {"lower_bounds": [{"a": a, "b": b, "n": r - 1,
                             "claim": f"R_ord(K_{a},P_{b}^alt) >= {r}",
                             "red_edges": sorted([i + 1, j + 1] for i, j in red)}]}
    p = tmp_path / "c.json"
    p.write_text(json.dumps(rec))
    assert verify.main([str(p)]) == 0
    assert not search.solve(r, a, b, enc)[0]


def test_alt_path_shape() -> None:
    assert search.alt_path_edges(4) == [(0, 3), (1, 3), (1, 2)]
    assert sorted(search.alt_path_edges(7)) == sorted(
        (p - 1, q - 1) for p, q in verify.path_edges_1based(7))


@pytest.mark.parametrize("nab", [(9, 3, 5), (12, 4, 6), (10, 3, 6), (11, 4, 4)])
def test_two_cnf_builders_agree(nab, tmp_path) -> None:
    n, a, b = nab
    p = tmp_path / "f.cnf"
    search.write_dimacs(search.build(n, a, b, "dp"), p)
    assert p.read_bytes() == verify_unsat.dimacs(n, a, b)[2]


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_verify_unsat_accepts_recorded_result() -> None:
    if not (HERE / "unsat.json").exists():
        pytest.skip("no unsat.json recorded")
    assert verify_unsat.main([]) == 0
