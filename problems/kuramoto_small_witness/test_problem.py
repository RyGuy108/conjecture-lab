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


def test_knapsack_bound_rules_out_six_to_eight_classes_at_17_25() -> None:
    for k in (6, 7, 8):
        assert 1 - search.beta(k) / k < 0.676 < 0.68
    assert max(1 - search.beta(k) / k for k in range(5, 200) if k != 4) < Fraction(11, 16)


def test_cayley_exact_none_below_44_at_two_thirds() -> None:
    for N in range(4, 44):
        Dmax = -int(-(1 - Fraction(2, 3)) * (N - 1) // 1) - 1
        for ns in search.groups(N):
            for chi, data in search.chis(ns):
                if (N / data[1]) * search.beta(data[1]) <= Dmax + 1e-9:
                    assert search.cay_exact(data, Dmax) is None


def test_cayley_greedy_finds_n195() -> None:
    best = search.cay_greedy(search.cay_setup([195], (15,)), restarts=20)
    assert best is not None and best[0] == 62
