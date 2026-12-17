"""Tests for problems/tiling_site_animals: both programs agree on small n and verify.py re-checks the record."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from problems.tiling_site_animals import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_new_terms_recorded() -> None:
    import json

    data = json.loads((HERE / "result.json").read_text())["sequences"]
    assert len(data["A378416"]["terms"]) == 20
    assert len(data["A379178"]["terms"]) == 16


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
@pytest.mark.parametrize(("lat", "n"), [("dice", "11"), ("kisrhombille", "8")])
def test_programs_agree_small(lat: str, n: str) -> None:
    assert search.main(["--run", lat, n]) == 0


def test_python_recount_matches_oeis_start() -> None:
    assert verify.count_animals("dice", 5) == verify.OEIS["A378416"][:5]
    assert verify.count_animals("kisrhombille", 4) == verify.OEIS["A379178"][:4]
