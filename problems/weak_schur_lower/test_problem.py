"""Tests for problems/weak_schur_lower: search rebuilds result.json and verify.py re-checks it."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.weak_schur_lower import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_bounds() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert {c["k"]: c["n"] for c in data["colourings"]} == {7: 2154, 8: 7002, 9: 22620}


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_rebuilds_result(tmp_path: Path) -> None:
    out = tmp_path / "built.json"
    assert search.main(["--out", str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_constructions_on_small_bases() -> None:
    # S(1) = 1, S(2) = 4: the constructions give WS(4) >= 66 (the exact value), WS(3) >= 18, 21.
    assert len(search.ageron_42([0])) == 66
    assert len(search.rowley_4([0, 1, 1, 0], 2)) == 18
    assert len(search.rowley_13([0], 1)) == 21


def test_checker_matches_brute_force_on_small_words() -> None:
    import random

    rng = random.Random(7)
    for _ in range(300):
        k, n = rng.randint(1, 4), rng.randint(1, 30)
        w = "".join(str(rng.randrange(k)) for _ in range(n))
        for strong in (False, True):
            brute = any(
                w[x - 1] == w[y - 1] == w[x + y - 1]
                for x in range(1, n + 1)
                for y in range(x if strong else x + 1, n + 1 - x)
            )
            assert (verify.first_violation(k, n, w, strong) is not None) == brute
