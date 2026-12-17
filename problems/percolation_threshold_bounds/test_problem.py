"""Tests for problems/percolation_threshold_bounds: the substitution search and verify.py."""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

import pytest

from problems.percolation_threshold_bounds import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_bound() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert Fraction(*data["bound"]) == Fraction("0.64614")
    assert [(s["G"], s["Gp"], s["L"]) for s in data["stages"]] == [("LG", "H", 4), ("H", "S", 4)]


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_calibration_2x2_brackets_wierman_1995() -> None:
    # 2x2 tiles, H at 0.586668 against S: holds at 0.6795, fails at 0.6794 (Wierman 1995: 0.679492)
    st = search.Stage("H", "S", 2, (1, 1))
    assert st.check(Fraction("0.586668"), Fraction("0.6795"))[0]
    assert not st.check(Fraction("0.586668"), Fraction("0.6794"))[0]


def test_search_rebuilds_2x2_control(tmp_path: Path) -> None:
    out = tmp_path / "chain.json"
    assert search.main(["chain", "2", "0.50001", "0.59", "0.69", str(out)]) == 0
    assert verify.main([str(out)]) == 0
    assert not search.Stage("H", "S", 2, (1, 1)).check(Fraction("0.59"), Fraction("0.68"))[0]


def test_partition_counts_4x4_match_preprint() -> None:
    # hexagon:2611.00065v1 reports 12061 partitions for H and 8051 for S (stage 2)
    st = search.Stage("H", "S", 4, (1, 1))
    assert (len(st.cG), len(st.cH)) == (12061, 8051)
    assert (len(set(st.orbG.values())), len(set(st.orbH.values()))) == (1625, 1105)
