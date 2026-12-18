"""Tests for problems/a402762_unimodular_pm1: both programs agree on small n and verify.py re-checks the record."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.a402762_unimodular_pm1 import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_new_term_recorded() -> None:
    terms = json.loads((HERE / "result.json").read_text())["terms"]
    assert terms[30] == {"n": 31, "values": [120151336, 120151336]}


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_programs_agree_small() -> None:
    assert search.main(["--run", "17"]) == 0


def test_exact_recount_matches_oeis_start() -> None:
    assert verify.recount(8) == verify.OEIS[:9]


def test_exact_test_on_known_cases() -> None:
    cheb = verify.chebyshev(4)
    # f = 1 + z vanishes at z = -1, so it fails.
    assert not verify.nonnegative_on_interval(verify.g_poly([1, 1], cheb))
    # f = 1 + z - z^2: |f|^2 - 1 = 2 - 2 cos 2t >= 0 with double zeros at t = 0, pi (tangent case).
    assert verify.nonnegative_on_interval(verify.g_poly([1, 1, -1], cheb))
