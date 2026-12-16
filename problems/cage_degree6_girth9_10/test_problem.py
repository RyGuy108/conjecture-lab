"""Tests for problems/cage_degree6_girth9_10: the search re-finds the graphs and verify.py re-checks them."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.cage_degree6_girth9_10 import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_bounds() -> None:
    data = json.loads((HERE / "result.json").read_text())
    best = {G["g"]: G["n"] for G in data["graphs"]}
    assert best == {9: 3960, 10: 6480}


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_search_refinds_recorded_graphs(tmp_path: Path) -> None:
    out = tmp_path / "found.json"
    assert search.main(["--out", str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())
