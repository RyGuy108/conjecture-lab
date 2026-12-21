"""Tests for problems/ordered_ramsey_five_vertex: the search reproduces small Table 7 values,
the two CNF builders agree, the graphs agree with the source's construction, and the verify
scripts accept the recorded results."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.ordered_ramsey_five_vertex import cube_g6, search, seed_flip, verify, verify_unsat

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


def test_cube_variables_match_cnf_numbering() -> None:
    idx = search.edge_index(26)
    assert all(cube_g6.var(i, j) == v for (i, j), v in idx.items())
    assert cube_g6.cube_units(5, 4) == [2, -3, 4, -5]


@pytest.mark.parametrize("t", [1, 13, 25])
def test_seed_flip_seed_fails_only_on_twin_copies(t) -> None:
    """The twin seed is all-true after flipping, and it breaks only 5-subsets holding both
    the vertex t and its twin t + 1 (the recorded K_25 colouring has no monochromatic G6)."""
    import itertools

    rec = json.loads((HERE / "result.json").read_text())["lower_bounds"][1]
    assert rec["row"] == 6 and rec["n"] == 25
    seed = seed_flip.seed_assignment({tuple(e) for e in rec["red_edges"]}, t)
    flip = {v for v, val in seed.items() if not val}
    nv, clauses = search.build(26, 6)
    subsets = list(itertools.combinations(range(26), 5))
    bad = [k // 2 for k, c in enumerate(clauses[:-1])
           if all((-x if abs(x) in flip else x) < 0 for x in c)]
    assert bad, "the twin pair must create some monochromatic copies"
    assert all(t - 1 in subsets[b] and t in subsets[b] for b in bad)
    assert 1 not in flip
