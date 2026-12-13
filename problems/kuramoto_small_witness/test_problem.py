"""Tests for problems/kuramoto_small_witness: verify.py accepts the record and rejects near misses."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from problems.kuramoto_small_witness import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) != 0, f


def test_search_float_margins_match_record() -> None:
    S = search.sym(22, range(1, 8))
    lam, tr = search.margins(22, S)
    assert lam > 0.02 and tr > 0
    assert search.smallest_m(22, len(S), Fraction(2, 3), True) == 2
    assert search.smallest_m(22, len(S), Fraction(17, 25), True) == 9


def test_small_exhaustive_has_no_two_thirds_witness_below_n22() -> None:
    assert search.exhaustive(22, Fraction(2, 3)) is None
