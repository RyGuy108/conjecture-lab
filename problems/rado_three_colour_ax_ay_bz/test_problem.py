"""Tests for problems/rado_three_colour_ax_ay_bz: encoding, colourings, checker and records."""

from __future__ import annotations

import itertools
import json
import subprocess
import sys
from pathlib import Path

import pytest

from problems.rado_three_colour_ax_ay_bz import search, verify

HERE = Path(__file__).parent


def brute_solutions(a: int, b: int, n: int) -> set[tuple[int, int, int]]:
    return {(x, y, z) for x, y, z in itertools.product(range(1, n + 1), repeat=3)
            if a * x + a * y == b * z and x <= y}


@pytest.mark.parametrize("a,b,n", [(3, 4, 40), (3, 5, 30), (5, 7, 60), (5, 9, 45)])
def test_solutions_match_brute_force(a: int, b: int, n: int) -> None:
    assert set(search.solutions(a, b, n)) == brute_solutions(a, b, n)


@pytest.mark.parametrize("a,b", [(3, 4), (3, 5), (5, 6), (5, 7), (5, 8), (5, 9), (7, 9)])
def test_lower_colouring_has_no_monochromatic_solution(a: int, b: int) -> None:
    entry = search.lower(a, b)
    col = search.colouring(a, b, [0] + [int(c) for c in entry["d"]])
    for x, y, z in search.solutions(a, b, len(col) - 1):
        assert not (col[x] == col[y] == col[z])
    assert verify.check_lower(entry) is None


def test_colouring_cannot_be_extended() -> None:
    """Sanity check of the bit-parallel counter: at n = a^3 b every colour of n clashes."""
    a, b = 5, 7
    entry = search.lower(a, b)
    col = search.colouring(a, b, [0] + [int(c) for c in entry["d"]])
    for c in range(3):
        assert search.monochromatic_count(a, b, col + [c]) > 0


def test_subset_cnf_is_part_of_full_instance() -> None:
    a, b = 5, 7
    n = a**3 * b
    full = {tuple(-search.var(i, c) for i in sorted(set(sol)))
            for sol in search.solutions(a, b, n) for c in range(3)}
    full |= {(search.var(i, 0), search.var(i, 1), search.var(i, 2)) for i in range(1, n + 1)}
    clauses = list(search.subset_clauses(a, b, search.subset(a, b)))
    assert clauses[-1] == (search.var(n, 0),)
    assert set(clauses[:-1]) <= full


def test_small_full_instance_matches_the_conjecture() -> None:
    """R3(5, 7) = 875 on the full instance (SAT at 874, UNSAT at 875)."""
    from pysat.solvers import Solver
    a, b = 5, 7
    for n, expect in ((874, True), (875, False)):
        cls = [[search.var(i, 0), search.var(i, 1), search.var(i, 2)] for i in range(1, n + 1)]
        cls += [[-search.var(i, c) for i in sorted(set(sol))]
                for sol in search.solutions(a, b, n) for c in range(3)]
        with Solver(name="cadical195", bootstrap_with=cls) as s:
            assert s.solve() is expect


def test_upper_run_and_checker(tmp_path: Path) -> None:
    entry = search.upper(5, 7, tmp_path, log=lambda m: None)
    assert entry["result"] == "UNSAT" and entry["lrat_checked"]
    verify.check_upper(entry)
    cnf, proof = tmp_path / "subset_5_7.cnf", tmp_path / "subset_5_7.lrat"
    checker = HERE / "check_lrat.py"

    def run(p: Path) -> int:
        return subprocess.run([sys.executable, str(checker), str(cnf), str(p)],
                              capture_output=True, check=False).returncode

    assert run(proof) == 0
    lines = proof.read_text().splitlines()
    # drop the first hint of the first addition step that has at least two hints
    for k, line in enumerate(lines):
        t = line.split()
        if t[1] != "d":
            z = t.index("0", 1)
            if len(t) - z > 3:
                lines[k] = " ".join(t[:z + 1] + t[z + 2:])
                break
    bad = tmp_path / "bad.lrat"
    bad.write_text("\n".join(lines) + "\n")
    assert run(bad) != 0
    # without the step that adds the empty clause, nothing is refuted
    trunc = tmp_path / "trunc.lrat"
    trunc.write_text("".join(l + "\n" for l in proof.read_text().splitlines()
                             if l.split()[1] != "0"))
    assert run(trunc) != 0


def test_controls() -> None:
    for p in sorted((HERE / "controls" / "verify" / "good").glob("*.json")):
        assert verify.main([str(p)]) == 0, p
    for p in sorted((HERE / "controls" / "verify" / "bad").glob("*.json")):
        assert verify.main([str(p)]) != 0, p


def test_recorded_lower_bounds() -> None:
    data = json.loads((HERE / "lower_bounds.json").read_text())
    assert {(r["a"], r["b"]) for r in data["runs"]} >= {(15, 26), (15, 28), (15, 29)}
    assert verify.main([str(HERE / "lower_bounds.json")]) == 0
