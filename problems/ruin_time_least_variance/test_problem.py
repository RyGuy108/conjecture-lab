"""Tests for problems/ruin_time_least_variance."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.ruin_time_least_variance import check_convex, check_lemmas, search, search_convex, verify, verify_convex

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


def test_search_writes_the_record(tmp_path: Path) -> None:
    out = tmp_path / "result.json"
    assert search.main([str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0


def test_convex_record() -> None:
    assert verify_convex.main([]) == 0


@pytest.mark.parametrize("path", controls("good", "verify_convex"), ids=lambda p: p.stem)
def test_convex_good_controls(path: Path) -> None:
    assert verify_convex.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad", "verify_convex"), ids=lambda p: p.stem)
def test_convex_bad_controls(path: Path) -> None:
    assert verify_convex.main([str(path)]) == 1


def test_search_convex_writes_the_record(tmp_path: Path) -> None:
    out = tmp_path / "convex.json"
    assert search_convex.main([str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "convex.json").read_text())


def test_check_convex() -> None:
    assert check_convex.main([]) == 0


def test_check_convex_notices_wrong_statements() -> None:
    assert check_convex.main(["--self-test"]) == 0
