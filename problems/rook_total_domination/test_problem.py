"""Tests for problems/rook_total_domination."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.rook_total_domination import check_lemmas, lean_definitions_check, search, verify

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
    assert search.main(["20", str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0


def test_lean_definitions_agree_with_the_source() -> None:
    """The definitions of the Lean challenge, written out in Python, give what the source prints."""
    assert lean_definitions_check.main([]) == 0


@pytest.mark.parametrize("mutant", ["closed", "king", "ceil"])
def test_lean_definitions_check_notices_wrong_definitions(mutant: str) -> None:
    assert lean_definitions_check.main([f"--mutant={mutant}"]) == 1
