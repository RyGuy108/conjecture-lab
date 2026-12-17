"""Tests for problems/choice_threshold_k7n: verify.py accepts the record and rejects near misses."""

from __future__ import annotations

import json
from pathlib import Path

from problems.choice_threshold_k7n import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) != 0, f


def test_recorded_small_side_is_the_search_family() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert data["small_side"] == search.best_family()
    sizes = {}
    for t in search.minimal_hitting_sets(data["small_side"]):
        sizes[len(t)] = sizes.get(len(t), 0) + 1
    assert sizes == {4: 64, 5: 108}
    forced = {tuple(sorted(t)) for t in search.minimal_hitting_sets(data["small_side"]) if len(t) == 4}
    assert forced <= {tuple(sorted(x)) for x in data["large_side"]}
