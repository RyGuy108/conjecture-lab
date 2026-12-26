"""Tests for problems/sibuya_stirling_second_kind: the search finds what it reports, verify.py re-checks it, and the lemmas hold."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.sibuya_stirling_second_kind import check_lemmas, search, verify

HERE = Path(__file__).parent
CONTROLS = HERE / "controls" / "verify"


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "good").glob("*.json")), ids=lambda p: p.name)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "bad").glob("*.json")), ids=lambda p: p.name)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_reproduces_the_record(tmp_path: Path) -> None:
    out = tmp_path / "again.json"
    assert search.main(["120", str(out)]) == 0
    again, recorded = json.loads(out.read_text()), json.loads((HERE / "result.json").read_text())
    assert again.pop("n_to") == 120 and recorded.pop("n_to") == 300
    assert again == recorded


def test_stirling_numbers_from_set_partitions() -> None:
    """The definition, the inclusion-exclusion sum and the table of differences agree."""
    for n in range(1, 9):
        listed = check_lemmas.partitions(n)
        assert search.row(n) == [listed[m] for m in range(n + 1)] + [0]
        assert [check_lemmas.S(n, m) for m in range(n + 2)] == search.row(n)


def test_check_lemmas() -> None:
    assert check_lemmas.main() == 0


def test_check_lemmas_sees_a_wrong_bound(monkeypatch: pytest.MonkeyPatch) -> None:
    """A slightly larger f is no lower bound for R, and the script says so."""
    good = check_lemmas.f
    monkeypatch.setattr(check_lemmas, "f", lambda m, d: good(m, d) * 101 / 100)
    check_lemmas.tests.clear()
    check_lemmas.failures.clear()
    assert check_lemmas.main() == 1
    check_lemmas.tests.clear()
    check_lemmas.failures.clear()
