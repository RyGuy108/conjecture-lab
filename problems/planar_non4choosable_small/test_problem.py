"""Tests for problems/planar_non4choosable_small: verify.py accepts the 63-vertex graph and rejects near misses."""

from __future__ import annotations

import json
from pathlib import Path

from problems.planar_non4choosable_small import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    good = sorted((HERE / "controls/verify/good").glob("*.json"))
    bad = sorted((HERE / "controls/verify/bad").glob("*.json"))
    assert good and bad
    for f in good:
        assert verify.main([str(f)]) == 0, f
    for f in bad:
        assert verify.main([str(f)]) != 0, f


def test_search_rebuilds_recorded_graph() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert data["n"] == 63
    assert len(data["faces"]) == 2 * 63 - 4
    assert search.assemble() == data
