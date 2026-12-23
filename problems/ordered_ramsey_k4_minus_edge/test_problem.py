"""Tests for problems/ordered_ramsey_k4_minus_edge: the search reproduces the small values, the
two CNF builders agree byte for byte, reflection maps witnesses as expected, and the verify
scripts accept the recorded results."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.ordered_ramsey_k4_minus_edge import search, verify, verify_unsat

HERE = Path(__file__).parent


def test_patterns_agree() -> None:
    for name in search.ORDERINGS:
        one_based = [(p + 1, q + 1) for p, q in search.pattern(name)]
        assert one_based == verify.edges_of(name)


@pytest.mark.parametrize("name,value", [("D12", 12), ("D34", 12), ("D23", 13)])
def test_search_reproduces_small_values(name, value, tmp_path) -> None:
    ok, red = search.solve(name, name, value - 1)
    assert ok
    rec = {"lower_bounds": [{"red_avoids": name, "blue_avoids": name, "n": value - 1,
                             "claim": f"R_ord({name}, {name}) >= {value}", "red_edges": red}]}
    p = tmp_path / "c.json"
    p.write_text(json.dumps(rec))
    assert verify.main([str(p)]) == 0
    assert not search.solve(name, name, value)[0]


@pytest.mark.parametrize("name,n,cube", [("D12", 9, None), ("D13", 10, None), ("D14", 9, 0),
                                          ("D14", 9, 37), ("D14", 9, 63)])
def test_two_cnf_builders_agree(name, n, cube) -> None:
    split = [[i + 1, j + 1] for i, j in search.SPLIT_D14_15] if cube is not None else []
    units = search.cube_units(cube, n) if cube is not None else []
    nvars, lines = verify_unsat.base_text(name, n)
    assert search.dimacs(name, name, n, units).encode() == verify_unsat.cube_cnf(
        nvars, lines, n, split, cube or 0)


def test_recorded_split_matches_search() -> None:
    rec = json.loads((HERE / "unsat.json").read_text())
    want = [[i + 1, j + 1] for i, j in search.SPLIT_D14_15]
    for e in rec["unsat"]:
        assert e["split_edges"] in ([], want)
    assert sum(1 for e in rec["unsat"] if e["split_edges"] == want) == 6


def test_reflection_maps_d13_witness_to_d24(tmp_path) -> None:
    rec = json.loads((HERE / "result.json").read_text())
    e = [x for x in rec["lower_bounds"] if x["red_avoids"] == x["blue_avoids"] == "D13"][0]
    n = e["n"]
    e = dict(e, red_avoids="D24", blue_avoids="D24", claim=f"R_ord(D24, D24) >= {n + 1}",
             red_edges=sorted([n + 1 - j, n + 1 - i] for i, j in e["red_edges"]))
    p = tmp_path / "r.json"
    p.write_text(json.dumps({"lower_bounds": [e]}))
    assert verify.main([str(p)]) == 0


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_verify_unsat_accepts_recorded_result() -> None:
    assert verify_unsat.main([]) == 0


@pytest.mark.parametrize("h1,h2,n,cube", [("D12", "D13", 9, None), ("D13", "D24", 9, 11),
                                          ("D14", "D23", 9, 63)])
def test_off_diagonal_builders_agree(h1, h2, n, cube) -> None:
    split = [[i + 1, j + 1] for i, j in search.SPLIT_D14_15] if cube is not None else []
    units = search.cube_units(cube, n) if cube is not None else []
    nvars, lines = verify_unsat.base_text(h1, n, h2)
    assert search.dimacs(h1, h2, n, units).encode() == verify_unsat.cube_cnf(
        nvars, lines, n, split, cube or 0)


def test_recorded_off_diagonal_values_match_search() -> None:
    lower = json.loads((HERE / "result.json").read_text())["lower_bounds"]
    upper = json.loads((HERE / "unsat.json").read_text())["unsat"]
    lo = {(e["red_avoids"], e["blue_avoids"]): e["n"] + 1 for e in lower}
    up = {(e["red_avoids"], e["blue_avoids"]): e["n"] for e in upper if "red_avoids" in e}
    for (h1, h2), v in search.OFF_DIAGONAL.items():
        assert lo[(h1, h2)] == up[(h1, h2)] == v
        m1, m2 = search.MIRROR[h1], search.MIRROR[h2]
        assert lo.get((m1, m2), lo.get((m2, m1))) == v


@pytest.mark.parametrize("h1,h2,n", [("D12", "D13", 13), ("D12", "D23", 12)])
def test_search_reproduces_off_diagonal_lower_bounds(h1, h2, n, tmp_path) -> None:
    ok, red = search.solve(h1, h2, n)
    assert ok
    rec = {"lower_bounds": [{"red_avoids": h1, "blue_avoids": h2, "n": n,
                             "claim": f"R_ord({h1}, {h2}) >= {n + 1}", "red_edges": red}]}
    p = tmp_path / "c.json"
    p.write_text(json.dumps(rec))
    assert verify.main([str(p)]) == 0
