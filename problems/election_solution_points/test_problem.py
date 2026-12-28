"""Tests for problems/election_solution_points."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.election_solution_points import check_lemmas, search, verify, verify_plane

HERE = Path(__file__).parent


def controls(kind: str, script: str = "verify") -> list[Path]:
    return sorted((HERE / "controls" / script / kind).glob("*.json"))


def test_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", controls("good"), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad"), ids=lambda p: p.stem)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_recorded_plane_example() -> None:
    assert verify_plane.main([]) == 0


@pytest.mark.parametrize("path", controls("good", "verify_plane"), ids=lambda p: p.stem)
def test_good_controls_plane(path: Path) -> None:
    assert verify_plane.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad", "verify_plane"), ids=lambda p: p.stem)
def test_bad_controls_plane(path: Path) -> None:
    assert verify_plane.main([str(path)]) == 1


def test_search_writes_a_record_that_verifies(tmp_path: Path) -> None:
    out = tmp_path / "result.json"
    assert search.main([str(out)]) == 0
    assert verify.main([str(out)]) == 0
    recorded = json.loads((HERE / "result.json").read_text())
    assert json.loads(out.read_text())["voters"] == recorded["voters"]
    assert verify_plane.main([str(tmp_path / "plane_example.json")]) == 0


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
