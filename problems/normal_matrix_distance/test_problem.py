"""Tests for problems/normal_matrix_distance."""

from __future__ import annotations

from pathlib import Path

import pytest

from problems.normal_matrix_distance import check_lemmas, search, verify

HERE = Path(__file__).parent


def controls(kind: str) -> list[Path]:
    return sorted((HERE / "controls" / "verify" / kind).glob("*.json"))


def test_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", controls("good"), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad"), ids=lambda p: p.stem)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_writes_an_accepted_record(tmp_path: Path) -> None:
    """The last digits may depend on the machine, so the new record is checked and not compared."""
    out = tmp_path / "result.json"
    assert search.main([str(out)]) == 0
    assert verify.main([str(out)]) == 0


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
