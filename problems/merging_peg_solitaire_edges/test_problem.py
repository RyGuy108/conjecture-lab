"""Tests for problems/merging_peg_solitaire_edges."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.merging_peg_solitaire_edges import check_lemmas, search, verify, verify_programs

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


@pytest.mark.parametrize("path", controls("good", "verify_programs"), ids=lambda p: p.stem)
def test_programs_good_controls(path: Path) -> None:
    assert verify_programs.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad", "verify_programs"), ids=lambda p: p.stem)
def test_programs_bad_controls(path: Path) -> None:
    assert verify_programs.main([str(path)]) == 1


def test_recorded_programs_have_the_right_form() -> None:
    # `conjecture-lab check` runs verify_programs.py on the whole record
    verify_programs.check_form(json.loads((HERE / "programs.json").read_text()))


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
