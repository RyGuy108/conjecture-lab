"""Tests for problems/a399762_mesirov_sweet: both programs agree on small n and verify.py re-checks the record."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.a399762_mesirov_sweet import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_new_terms_recorded() -> None:
    terms = json.loads((HERE / "result.json").read_text())["terms"]
    assert terms[22]["n"] == 23
    assert all(v["min"] == 10758 and v["sumsq"] == 22663994150072096 for v in terms[22]["values"])
    assert len(terms[22]["values"]) == 2


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_programs_agree_small() -> None:
    assert search.main(["--run", "14"]) == 0


def test_euclid_recount_small() -> None:
    assert [verify.recount(n)["min"] for n in range(1, 9)] == verify.OEIS_MIN[:8]
    assert [verify.recount(n)["sumsq"] for n in range(1, 9)] == verify.OEIS_SUMSQ[:8]
