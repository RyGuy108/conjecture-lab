"""Tests for problems/cube_no_three_in_line: constructions re-check and controls behave."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.cube_no_three_in_line import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_quadric_sizes() -> None:
    for p in (3, 5, 7):
        assert len(search.quadric_set(p)) == p * p


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_local_search_sets_recorded() -> None:
    sizes = {(w["n"], w["claim_size"]) for w in json.loads((HERE / "result.json").read_text())["witnesses"]}
    for f in (HERE / "data").glob("ls_*.txt"):
        assert (search.read_set(f)["n"], search.read_set(f)["claim_size"]) in sizes
    assert (13, 205) in sizes and (12, 179) in sizes and (8, 94) in sizes
