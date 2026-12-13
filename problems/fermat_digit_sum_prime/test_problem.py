"""Tests for problems/fermat_digit_sum_prime: search values match OEIS A108301 and verify.py
accepts the recorded result and its good controls and rejects the bad ones."""

from __future__ import annotations

from pathlib import Path

from problems.fermat_digit_sum_prime import search, verify

HERE = Path(__file__).parent

# OEIS A108301, n = 0..20 (b-file values).
OEIS = [3, 5, 8, 14, 26, 59, 89, 167, 377, 734, 1376, 2741, 5624, 11120, 22166, 44222,
        88262, 176180, 353042, 707648, 1419974]


def test_python_engine_matches_oeis() -> None:
    assert [search.digit_sum_fermat(n)[1] for n in range(len(OEIS))] == OEIS


def test_gmp_engine_matches_python_engine() -> None:
    exe = search.build_helper()
    if exe is None:
        return
    for n in range(0, 21):
        assert search.digit_sum_gmp(exe, n) == search.digit_sum_fermat(n)


def test_smallest_factor() -> None:
    assert search.smallest_factor(2741) == 2741
    assert search.smallest_factor(377) == 13
    assert search.smallest_factor(363621635) == 5


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) != 0, f
