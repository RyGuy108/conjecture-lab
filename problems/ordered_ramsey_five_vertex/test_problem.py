"""Tests for problems/ordered_ramsey_five_vertex: the search reproduces small Table 7 values,
the two CNF builders agree, the graphs agree with the source's construction, and the verify
scripts accept the recorded results."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import shutil
import subprocess

from problems.ordered_ramsey_five_vertex import (conquer_g6, cube_g6, search, seed_flip,
                                                 struct_g6, symmetry_g6, verify, verify_unsat)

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


def test_symmetry_reversal_is_not_a_symmetry_and_refinement_is_discrete() -> None:
    out = symmetry_g6.analyse(12, log=lambda *a, **k: None)
    assert not out["reversal_fixes_g6"] and not out["reversal_fixes_cnf"]
    assert out["unused"] == [(1, 11), (1, 12)]
    assert out["connected"] and out["discrete"]


def test_struct_orbits_respect_their_group() -> None:
    n = 11
    rev = struct_g6.orbits("rev", n)
    assert all(rev[i, j] == rev[n + 1 - j, n + 1 - i] for i, j in rev)
    per = struct_g6.orbits("per3", n)
    assert all(per[i, j] == per[i + 3, j + 3] for i, j in per if j + 3 <= n)
    both = struct_g6.orbits("revper2", n)
    assert all(both[i, j] == both[n + 1 - j, n + 1 - i] for i, j in both)
    nv, clauses, var = struct_g6.build("rev", n)
    assert clauses[-1] == [var[1, 2]] and max(map(abs, sum(clauses, []))) == nv


def test_moved_unit_cnf_matches_search_cnf(tmp_path) -> None:
    a, b = tmp_path / "a.cnf", tmp_path / "b.cnf"
    nv, clauses = search.build(12, 6)
    search.write_dimacs(nv, clauses, a)
    conquer_g6.write_cnf(12, 1, 2, str(b))
    assert a.read_bytes() == b.read_bytes()
    conquer_g6.write_cnf(12, 6, 7, str(b))
    lines = b.read_text().splitlines()
    assert lines[-1] == f"{search.edge_index(12)[5, 6]} 0"
    assert lines[:-1] == a.read_text().splitlines()[:-1]


def test_check_tree_accepts_complete_trees_only() -> None:
    good = [("a", [3, 5]), ("r", [3, -5]), ("a", [-3])]
    assert conquer_g6.check_tree(good)
    assert conquer_g6.check_tree([("a", [])])
    assert not conquer_g6.check_tree(good[:2])
    assert not conquer_g6.check_tree([("a", [3, 5]), ("a", [3, -6]), ("a", [-3])])
    assert not conquer_g6.check_tree([("a", [3]), ("a", [3, 5]), ("a", [-3])])


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_lookahead_cuber_gives_a_complete_tree(tmp_path) -> None:
    exe = tmp_path / "cube_la"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "cube_la.c")], check=True)
    for row, n, depth in [(6, 12, 4), (1, 14, 6)]:
        cnf = tmp_path / f"r{row}.cnf"
        nv, clauses = search.build(n, row)
        search.write_dimacs(nv, clauses, cnf)
        out = subprocess.run([str(exe), str(cnf), str(depth), "0"], capture_output=True,
                             text=True, check=True).stdout
        cubes = conquer_g6.read_cubes_text(out)
        assert conquer_g6.check_tree(cubes)
        assert max(len(c) for _, c in cubes) <= depth
    # row 1 at n = 14 is UNSAT (R = 14): every open leaf of the tree must be refutable;
    # here the cuber's failed literals already refute most leaves.
    assert sum(k == "r" for k, _ in cubes) >= 1


def test_adapt_summary_rebuilds_the_tree(tmp_path) -> None:
    log = tmp_path / "log.jsonl"
    rows = [{"lits": [1], "result": "UNKNOWN", "seconds": 1, "lrat": None, "split": 2},
            {"lits": [1, 2], "result": "UNSAT", "seconds": 1, "lrat": "VERIFIED", "split": None},
            {"lits": [1, -2], "result": "UNKNOWN", "seconds": 1, "lrat": None, "split": 2},
            {"lits": [1, -2, 3], "result": "UNSAT", "seconds": 1, "lrat": "VERIFIED",
             "split": None}]
    log.write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = conquer_g6.summary(str(log))
    assert not out["root_refuted"] and out["refuted_measure"] == 0.5 + 0.25
    log.write_text("".join(json.dumps(r) + "\n" for r in rows) + json.dumps(
        {"lits": [1, -2, -3], "result": "UNSAT", "seconds": 1, "lrat": "VERIFIED",
         "split": None}) + "\n")
    assert conquer_g6.summary(str(log))["root_refuted"]
    rows[1]["lrat"] = "FAILED"
    log.write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert conquer_g6.summary(str(log))["refuted_measure"] == 0.25


def test_recorded_cube_run_summary() -> None:
    out = conquer_g6.summary(str(HERE / "runs" / "g6_n26_mid_unit_cube129.jsonl"))
    assert out["refuted_measure"] * 4096 == 865 and not out["root_refuted"]
    assert out["lrat_failed"] == 0 and out["sat"] == 0
