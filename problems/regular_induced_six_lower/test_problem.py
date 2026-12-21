"""Tests for problems/regular_induced_six_lower: the searches reproduce what RESULT.md reports
and verify.py re-checks the recorded witnesses and refutations."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from problems.regular_induced_six_lower import search, verify

HERE = Path(__file__).resolve().parent
needs_gcc = pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not installed")
needs_cadical = pytest.mark.skipif(shutil.which("cadical") is None, reason="cadical not installed")


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_graph6_round_trip_and_c5c5() -> None:
    adj = search.c5c5()
    bits = [adj[i][j] for j in range(1, 25) for i in range(j)]
    g6 = search.to_graph6(25, bits)
    assert search.from_graph6(g6) == adj
    n, rows = verify.decode(g6)
    assert n == 25 and rows == verify.lex_c5c5()[1]
    assert all(sum(r) == 12 for r in adj)
    assert verify.check_r6(n, rows) is None  # C_5[C_5] itself is in R_6(25)


def test_groups_are_groups_of_the_right_order() -> None:
    for order, groups in search.GROUPS.items():
        for _, make in groups:
            els, mul = make()
            assert len(els) == order == len(set(els))
            assert all(mul(a, b) in set(els) for a in els for b in els)


def test_cnf_clauses_forbid_regular_sets() -> None:
    """Every clause of the C_5[C_5] + 1 CNF is falsified exactly by assignments creating a
    regular 6-set: check on random assignments against a direct count."""
    import itertools
    import random
    import tempfile

    base = search.c5c5()
    with tempfile.TemporaryDirectory() as tmp:
        cnf = Path(tmp) / "x.cnf"
        var, _ = search.write_cnf(base, 26, cnf)
        clauses = [list(map(int, line.split()[:-1])) for line in cnf.read_text().split("\n")[1:] if line]
    rng = random.Random(3)
    for _ in range(5):
        nbr = {i for i in range(25) if rng.random() < 0.5}
        val = {var[(i, 25)]: i in nbr for i in range(25)}
        violated = sum(all(val[abs(x)] != (x > 0) for x in c) for c in clauses)
        rows = verify.lex_c5c5()[1] + [0]
        for i in nbr:
            rows[i] |= 1 << 25
            rows[25] |= 1 << i
        direct = sum(verify.regular(rows, S + (25,)) for S in itertools.combinations(range(25), 5))
        assert violated == direct


@needs_gcc
def test_cayley_screen_calibration() -> None:
    """Circulants: order 17 has 6 connection sets in R_6, order 18 has none (RESULT.md)."""
    assert len(search.cayley_screen(17, "6")[0][2]) == 6
    assert len(search.cayley_screen(18, "6")[0][2]) == 0


@needs_gcc
@needs_cadical
def test_c5c5_plus_two_is_sat_plus_three_unsat(tmp_path: Path) -> None:
    base = search.c5c5()
    search.write_cnf(base, 27, tmp_path / "a.cnf")
    search.write_cnf(base, 28, tmp_path / "b.cnf")
    assert search.solve(tmp_path / "a.cnf") == "SAT"
    assert search.solve(tmp_path / "b.cnf") == "UNSAT"


@needs_cadical
def test_recorded_c5c5_proof_regenerates(tmp_path: Path) -> None:
    """CaDiCaL's LRAT proof for C_5[C_5] + 3 passes verify.py's checker when regenerated."""
    import gzip
    import json

    search.write_cnf(search.c5c5(), 28, tmp_path / "b.cnf")
    subprocess.run(["cadical", "-q", "--lrat=true", "--binary=false", str(tmp_path / "b.cnf"),
                    str(tmp_path / "p.lrat")], capture_output=True)
    with open(tmp_path / "p.lrat", "rb") as f, gzip.open(tmp_path / "p.lrat.gz", "wb") as g:
        g.write(f.read())
    (tmp_path / "r.json").write_text(json.dumps(
        {"refutations": [{"base": {"kind": "c5c5"}, "n": 28, "lrat": "p.lrat.gz"}]}))
    assert verify.main([str(tmp_path / "r.json")]) == 0
