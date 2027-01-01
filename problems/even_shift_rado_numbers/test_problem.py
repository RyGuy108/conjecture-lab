"""Tests for problems/even_shift_rado_numbers."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.even_shift_rado_numbers import check_lemmas, search, verify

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
    """search.py with smaller ranges writes exactly the first pairs of the record (the full run takes about 6 s)."""
    out = tmp_path / "result.json"
    assert search.main([str(out), "--s", "12", "--lower", "14"]) == 0
    small, full = (
        json.loads(out.read_text()),
        json.loads((HERE / "result.json").read_text()),
    )
    assert small["pairs"] == full["pairs"][: len(small["pairs"])]
    assert verify.main([str(out)]) == 0


def test_three_computations_agree() -> None:
    """verify.py's search, check_lemmas.py's search and the SAT solver of search.py agree at N and N - 1."""
    for a, b in verify.pairs_up_to(10):
        n = check_lemmas.big_n(a, b)
        assert verify.none_avoids(a, b, n)[0]
        assert not verify.none_avoids(a, b, n - 1)[0]
        assert search.unsat_every_odd_first_one(a, b, n)
        assert not search.unsat_every_odd_first_one(a, b, n - 1)
        assert all(
            not check_lemmas.colouring_exists(a, b, n, c) for c in range(3, a + b, 2)
        )
        assert any(
            check_lemmas.colouring_exists(a, b, n - 1, c) for c in range(3, a + b, 2)
        )
        assert verify.explicit(a, b) == check_lemmas.lower_colouring(a, b, n - 1)


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
