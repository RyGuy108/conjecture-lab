"""Tests for problems/naw_fcc_walks: both programs agree on small n and verify.py re-checks the record."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.naw_fcc_walks import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_new_terms_recorded() -> None:
    terms = json.loads((HERE / "result.json").read_text())["terms"]
    assert len(terms) == 17


@pytest.mark.parametrize(
    "path", sorted((HERE / "controls" / "verify" / "good").glob("*.json"))
)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize(
    "path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json"))
)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_programs_agree_small() -> None:
    assert search.main(["--run", "11"]) == 0


def test_python_recount_matches_oeis_start() -> None:
    assert verify.count_walks(6) == verify.OEIS[:7]
