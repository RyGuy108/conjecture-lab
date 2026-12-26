"""Tests for problems/boxes_by_cubes."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from problems.boxes_by_cubes import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify/good").glob("*")), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify/bad").glob("*")), ids=lambda p: p.stem)
def test_bad_controls(path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert verify.main([str(path)]) == 1
    assert "CLAIM" not in capsys.readouterr().out


def test_check_lemmas() -> None:
    subprocess.run([sys.executable, HERE / "check_lemmas.py"], check=True)


def test_search_finds_a_recorded_strip() -> None:
    assert search.strip(7, 13) == {"h": 7, "y": 13, "states": 73, "generators": [30, 42], "ci": True}
