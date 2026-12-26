"""Tests for problems/pframe_circle_ngon: the record, the controls, the lemma check, and the direct minimisation."""

from __future__ import annotations

from pathlib import Path

import pytest

from problems.pframe_circle_ngon import check_lemmas, search, verify

HERE = Path(__file__).parent


def controls(kind: str) -> list[Path]:
    return sorted((HERE / "controls" / "verify" / kind).glob("*.json"))


def test_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", controls("good"), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad"), ids=lambda p: p.stem)
def test_bad_controls(path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert verify.main([str(path)]) == 1
    assert "CLAIM" not in capsys.readouterr().out


def test_search_gives_the_recorded_cuts() -> None:
    import json

    cuts = json.loads((HERE / "result.json").read_text())["cuts"]
    for n in (6, 8, 9, 20, 81):
        assert search.cut_points(n) == cuts[str(n)]


def test_direct_minimisation() -> None:
    assert (
        abs(search.best_found(5, 3.0, starts=60)[0] - search.equally_spaced(5, 3.0))
        < 1e-9
    )
    assert (
        search.best_found(6, 3.8, starts=60)[0] < search.equally_spaced(6, 3.8) - 0.01
    )


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
