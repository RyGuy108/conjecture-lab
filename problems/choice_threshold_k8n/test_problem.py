"""Tests for problems/choice_threshold_k8n: verify.py accepts the record and rejects near misses."""

from __future__ import annotations

import json
from pathlib import Path

from problems.choice_threshold_k8n import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) != 0, f


def test_recorded_small_side_is_the_canonical_family() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert data["small_side"] == search.canonical()
    assert data["n"] == len(data["large_side"]) == search.TARGET


def test_search_and_verify_weight_formulas_agree() -> None:
    for (trip, j), _ in zip(search.configs_c(), range(200)):
        assert search.weight_c(trip, j) == verify.type_c_weight(trip, j) * 36
