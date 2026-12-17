"""Tests for problems/ordered_ramsey_five_vertex: the search reproduces small Table 7 values,
the two CNF builders agree, the graphs agree with the source's construction, and the verify
scripts accept the recorded results."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.ordered_ramsey_five_vertex import search, verify, verify_unsat

HERE = Path(__file__).parent


def test_patterns_match_source_construction() -> None:
    for row in search.PATTERNS:
        assert sorted(search.PATTERNS[row]) == verify.pattern(row) == verify_unsat.pattern(row)


@pytest.mark.parametrize("row,value", [(1, 14), (7, 13)])
def test_search_reproduces_table_values(row, value, tmp_path) -> None:
    ok, red = search.solve(value - 1, row)
    assert ok
    rec = {"lower_bounds": [{"row": row, "n": value - 1,
                             "claim": f"R_ord(G{row}) >= {value}", "red_edges": red}]}
    p = tmp_path / "c.json"
    p.write_text(json.dumps(rec))
    assert verify.main([str(p)]) == 0
    assert not search.solve(value, row)[0]


@pytest.mark.parametrize("row,n", [(1, 9), (5, 11), (6, 12), (7, 8)])
def test_two_cnf_builders_agree(row, n, tmp_path) -> None:
    p = tmp_path / "f.cnf"
    nv, clauses = search.build(n, row)
    search.write_dimacs(nv, clauses, p)
    assert p.read_bytes() == verify_unsat.dimacs(n, row)[2]


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_verify_unsat_accepts_recorded_result() -> None:
    assert verify_unsat.main([]) == 0
