"""Tests for problems/choice_threshold_k9n: the verify scripts accept the record and reject near misses."""

from __future__ import annotations

import gzip
import json
from pathlib import Path

from problems.choice_threshold_k9n import search, verify, verify_dp, verify_extremal, verify_types

HERE = Path(__file__).parent


def _files(kind: str, script: str) -> list[Path]:
    return sorted(p for p in (HERE / "controls" / script / kind).glob("*") if p.is_file())


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_verify_types_accepts_recorded_result() -> None:
    assert verify_types.main([]) == 0


def test_verify_dp_accepts_recorded_result() -> None:
    assert verify_dp.main([]) == 0


def test_verify_extremal_accepts_recorded_result() -> None:
    assert verify_extremal.main([]) == 0


def test_controls() -> None:
    for script, module in (("verify", verify), ("verify_types", verify_types),
                           ("verify_dp", verify_dp), ("verify_extremal", verify_extremal)):
        for f in _files("good", script):
            assert module.main([str(f)]) == 0, f
        for f in _files("bad", script):
            assert module.main([str(f)]) != 0, f


def test_recorded_small_side_is_the_canonical_family() -> None:
    data = json.loads((HERE / "result.json").read_text())
    with gzip.open(HERE / "assignment.json.gz", "rt") as f:
        assignment = json.load(f)
    assert data["small_side"] == assignment["small_side"] == search.canonical()
    assert data["n"] == assignment["n"] == len(assignment["large_side"]) == search.TARGET


def test_search_and_verify_weight_formulas_agree() -> None:
    for (trip, j), _ in zip(search.configs_c(), range(200)):
        assert search.weight_c(trip, j) == verify.type_c_weight(trip, j) * 49
