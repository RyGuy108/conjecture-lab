"""Tests for problems/cube_no_four_coplanar: the search runs and verify.py re-checks results."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.cube_no_four_coplanar import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_n28_size() -> None:
    data = json.loads((HERE / "result.json").read_text())
    sizes = {w["n"]: w["claim_size"] for w in data["witnesses"]}
    assert sizes[28] >= 58


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_search_small_n_is_valid(tmp_path: Path) -> None:
    pts = search.run(5, 5, 1, 2)
    assert len(pts) >= 12
    f = tmp_path / "w.json"
    f.write_text(json.dumps({"witnesses": [{"n": 5, "claim_size": len(pts), "points": pts}]}))
    assert verify.main([str(f)]) == 0
