"""Tests for problems/kneser_damage_number."""

from __future__ import annotations

import json
import subprocess
import sys
from itertools import combinations
from pathlib import Path

import pytest

from problems.kneser_damage_number import certificate, search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify/good").glob("*")), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify/bad").glob("*")), ids=lambda p: p.stem)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_record_is_what_search_writes() -> None:
    assert json.loads((HERE / "result.json").read_text()) == search.record()


def test_closed_families_against_all_subsets() -> None:
    """The branching search agrees with a run through all vertex sets of KG(5, 2)."""
    vertices = verify.subsets(5, 2)

    def closed(family: set[int]) -> bool:
        return all(
            any(all(f in family for f in vertices if not f & r and f & c and f != c) for c in vertices if c != r)
            for r in family
        )

    least = next(size for size in range(1, 11) if any(closed(set(s)) for s in combinations(vertices, size)))
    assert least == verify.smallest_closed_family(5, 2, 99) == 5


def test_strategy_bound_is_not_enough_for_petersen() -> None:
    assert verify.strategy_bound(5, 2) == 6
    assert verify.solve_game(5, 2) == 5


def test_signs_and_lemmas() -> None:
    for script in ("certificate.py", "check_lemmas.py"):
        run = subprocess.run([sys.executable, str(HERE / script)], capture_output=True, text=True, check=False)
        assert run.returncode == 0, run.stdout + run.stderr
        assert "FAIL" not in run.stdout


def test_a_wrong_bound_is_noticed(monkeypatch: pytest.MonkeyPatch) -> None:
    """The sign test fails for d odd, B_i, if the weaker bound (6.3) is used in place of (6.4)."""
    monkeypatch.setattr(certificate, "beta_bar_odd", certificate.beta_bar)
    assert not certificate.lemma((certificate.ODD, "2 <= i = k", "B_i"))[1]
    monkeypatch.undo()
    assert certificate.lemma((certificate.ODD, "2 <= i = k", "B_i"))[1]
