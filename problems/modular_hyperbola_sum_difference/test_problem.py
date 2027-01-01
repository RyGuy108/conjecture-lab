"""Tests for problems/modular_hyperbola_sum_difference."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.modular_hyperbola_sum_difference import check_lemmas, search, verify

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


def test_search_writes_the_record(tmp_path: Path) -> None:
    out = tmp_path / "result.json"
    assert search.main([str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_three_computations_agree() -> None:
    table = search.table(400)
    for n in range(2, 401):
        assert table[n] == verify.sizes(n) == check_lemmas.sizes(n)


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
