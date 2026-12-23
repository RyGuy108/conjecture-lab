"""Tests for verify_bounds.py: the recorded bounds and every control."""

from __future__ import annotations

from pathlib import Path

import pytest

from problems.m_bipartite_ramsey import verify_bounds

CONTROLS = Path(__file__).parent.joinpath("controls", "verify_bounds")


def test_recorded_bounds_accepted():
    assert verify_bounds.main([]) == 0


@pytest.mark.parametrize("path", sorted(CONTROLS.joinpath("good").iterdir()), ids=lambda p: p.name)
def test_good_controls_accepted(path):
    assert verify_bounds.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted(CONTROLS.joinpath("bad").iterdir()), ids=lambda p: p.name)
def test_bad_controls_rejected(path):
    assert verify_bounds.main([str(path)]) == 1


def test_counting_bound_is_tight_for_the_recorded_weights():
    entry = {"m": 8, "s": 3, "t": 4, "lower": 52, "upper": 57, "red_weight": [4, 19], "blue_weight": [3, 19]}
    import json

    entry["red"] = json.loads(verify_bounds.RECORDED.read_text())["bounds"][0]["red"]
    assert verify_bounds.check_bound(entry) is None
    assert "give BR <= 57" in verify_bounds.check_bound(dict(entry, upper=56))
