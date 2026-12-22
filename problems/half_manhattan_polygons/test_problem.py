"""Tests for problems/half_manhattan_polygons: the programs agree on small n, reproduce the
square-lattice polygon counts with the rule off, and verify.py re-checks the record."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.half_manhattan_polygons import search, verify

HERE = Path(__file__).parent
# OEIS A002931 (square-lattice self-avoiding polygons of perimeter 2n), n = 2..14
A002931 = [1, 2, 7, 28, 124, 588, 2938, 15268, 81826, 449572, 2521270, 14385376, 83290424]


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_python_recount_matches_oeis_start() -> None:
    assert verify.count_cycles(11) == verify.OEIS[:12]


def test_record_rebuilds_from_data(tmp_path: Path) -> None:
    a = search.combine_a(38, search.load_dir(search.A_RUN, "o"))
    b = search.combine_b(36, search.load_dir(search.B_RUN, "b"))
    terms = json.loads((HERE / "result.json").read_text())["terms"]
    for t in terms[2:]:
        assert t["values"] == [a[t["n"]], b[t["n"]]]


@pytest.mark.skipif(shutil.which("g++") is None, reason="g++ not available")
def test_programs_agree_small() -> None:
    a, b = search.run_both(16, rule=1, workers=2)
    assert a == b
    assert [a[k] for k in range(2, 17)] == verify.OEIS[2:17]


@pytest.mark.skipif(shutil.which("g++") is None, reason="g++ not available")
def test_square_lattice_without_rule() -> None:
    a, b = search.run_both(14, rule=0, workers=2)
    assert [a[k] for k in range(2, 15)] == A002931
    assert [b[k] for k in range(2, 15)] == A002931


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_brute_force_matches() -> None:
    br = search.brute(11)
    assert [br[k][0] for k in range(2, 12)] == A002931[:10]
    assert [br[k][1] for k in range(2, 12)] == verify.OEIS[2:12]
