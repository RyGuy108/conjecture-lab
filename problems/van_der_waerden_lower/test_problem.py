"""Tests for problems/van_der_waerden_lower: the search finds what it reports and verify.py re-checks it."""

from __future__ import annotations

import json
from pathlib import Path

from problems.van_der_waerden_lower import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_verify_controls() -> None:
    good = sorted((HERE / "controls/verify/good").glob("*.json"))
    bad = sorted((HERE / "controls/verify/bad").glob("*.json"))
    assert good and bad
    for path in good:
        assert verify.main([str(path)]) == 0, path
    for path in bad:
        assert verify.main([str(path)]) != 0, path


def test_rabung_reproduces_recorded_colouring(tmp_path: Path) -> None:
    out = tmp_path / "r.json"
    assert search.main(["rabung", "--out", str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())
    assert verify.main([str(out)]) == 0


def test_small_cases_against_known_values() -> None:
    # W(2,3) = 9 and W(2,4) = 35: the coset SAT route finds a colouring of {0..33}
    # (m = 11, Rabung's p for two colours) and the brute-force checker agrees.
    status, col = search.solve_cosets(11, 2, r=2, k=4, timeout=60, length=34)
    assert status == "SAT" and col is not None and len(col) == 34
    rec = {"r": 2, "k": 4, "n": 34, "colouring": col}
    assert verify.check(rec) == []
    assert verify.check({"r": 2, "k": 4, "n": 35, "colouring": col + [0]}) != []
    assert verify.check({"r": 2, "k": 4, "n": 35, "colouring": col + [1]}) != []
