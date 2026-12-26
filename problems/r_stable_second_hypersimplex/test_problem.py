"""Tests for problems/r_stable_second_hypersimplex: the search, the controls and the lemma check."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.r_stable_second_hypersimplex import check_lemmas, search, verify

HERE = Path(__file__).parent


def controls(kind: str) -> list[Path]:
    return sorted((HERE / "controls" / "verify" / kind).glob("*.json"))


def test_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", controls("good"), ids=lambda p: p.name)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad"), ids=lambda p: p.name)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_gives_the_recorded_rows() -> None:
    record = json.loads((HERE / "result.json").read_text())
    for row in record["rows"]:
        assert search.h_star(row["n"], row["r"]) == row["h_star"]


def test_transfer_matrix_gives_the_recorded_rows() -> None:
    for row in json.loads((HERE / "result.json").read_text())["rows"]:
        for i, value in enumerate(row["h_star"]):
            assert search.balanced(row["n"], row["r"], i) == value


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
