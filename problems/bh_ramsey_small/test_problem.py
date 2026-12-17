"""Tests for problems/bh_ramsey_small: the search finds what it reports and verify.py re-checks it."""

from __future__ import annotations

from pathlib import Path

import pytest

from problems.bh_ramsey_small import search, verify

CONTROLS = Path(__file__).parent / "controls" / "verify"


@pytest.mark.parametrize(
    ("h", "k", "value"),
    [(2, 1, 3), (2, 2, 8), (2, 3, 15), (3, 1, 3), (3, 2, 7), (3, 3, 10), (3, 4, 17), (4, 2, 5), (4, 3, 10), (4, 4, 13)],
)
def test_search_and_verify_agree_on_small_values(h: int, k: int, value: int) -> None:
    found, part = search.br(h, k)
    assert found == value
    assert verify.check_partition(part, value - 1, k, h) is None
    assert verify.splits(h, value - 1, k)
    assert not verify.splits(h, value, k)


def test_is_bh() -> None:
    assert verify.is_bh([1, 2, 5, 7], 2)
    assert not verify.is_bh([1, 2, 4], 3)  # 1+1+4 = 2+2+2
    assert verify.is_bh([1, 2, 5, 15], 3)
    assert not verify.is_bh([1, 2, 2], 2)


@pytest.mark.parametrize("path", sorted((CONTROLS / "good").glob("*.json")), ids=lambda p: p.name)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "bad").glob("*.json")), ids=lambda p: p.name)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) != 0


def test_gen_cnf_counts() -> None:
    from problems.bh_ramsey_small import gen_cnf

    nv, clauses = gen_cnf.cnf(3, 10, 3)
    assert nv == 60
    assert all(clause and all(0 < abs(v) <= nv for v in clause) for clause in clauses)
