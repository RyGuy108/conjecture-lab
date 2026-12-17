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


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_burnside_matches_published_free_counts_small() -> None:
    from problems.tiling_site_animals import burnside

    assert burnside.main(["--nmax", "11"]) == 0


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_burnside_catches_a_wrong_fixed_count(tmp_path: Path) -> None:
    import subprocess

    from problems.tiling_site_animals import burnside

    exe = tmp_path / "symmetric_animals"
    subprocess.run(["gcc", "-O2", "-w", "-o", str(exe), str(HERE / "symmetric_animals.c")], check=True)
    fixed = [3, 6, 21, 73, 273, 1049]  # A378416 a(1..6)
    assert burnside.free_counts("dice", 6, fixed, exe) == burnside.FREE["A343398"][:6]
    bad = fixed[:5] + [fixed[5] + 12]
    assert burnside.free_counts("dice", 6, bad, exe) != burnside.FREE["A343398"][:6]
