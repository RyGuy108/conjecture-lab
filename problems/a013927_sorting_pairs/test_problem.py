"""Tests for problems/a013927_sorting_pairs: verify.py re-checks result.json and the controls."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.a013927_sorting_pairs import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_terms() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert {s["n"]: len(s["moves"]) for s in data["solutions"]} == {29: 551, 35: 805}


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_bound() -> None:
    # Known terms at the bound (OEIS A013927): a(3) = 5, a(5) = 15, a(8) = 40, a(23) = 345.
    assert [verify.bound(n) for n in (3, 5, 8, 23, 29, 35)] == [5, 15, 40, 345, 551, 805]


def test_phase_a_length() -> None:
    # phase A has floor(f/2) moves for each f = 2..n-1
    for n in (9, 23, 29):
        assert len(search.phase_a(n)) == sum(f // 2 for f in range(2, n))


@pytest.mark.skipif(shutil.which("gcc") is None, reason="needs gcc")
def test_search_quick_finds_n23(tmp_path: Path) -> None:
    out = tmp_path / "quick.json"
    assert search.main(["--out", str(out), "--quick"]) == 0
    assert verify.main([str(out)]) == 0
