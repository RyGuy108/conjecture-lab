"""Tests for problems/a063880_primitive_omega: the search finds planted solutions and reproduces
the small recorded runs; verify.py re-checks the record and its controls."""

from __future__ import annotations

import json
import random
from fractions import Fraction
from pathlib import Path

import pytest

from problems.a063880_primitive_omega import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_quick() -> None:
    assert search.main(["--quick"]) == 0


def test_search_finds_planted_targets() -> None:
    rng = random.Random(20261221)
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    for _ in range(30):
        k = rng.choice([2, 3, 4])
        ps = sorted(rng.sample(primes, k))
        n0 = {p: rng.choice([2, 3, 4, 5, 6, 9]) for p in ps}
        target = Fraction(1)
        for p, e in n0.items():
            target *= Fraction(*search.f(p, e))
        two = [n0[2]] if 2 in n0 else []
        s = search.Search(k, two, 2 not in n0, target)
        s.run()
        assert n0 in s.solutions


def test_recorded_runs_match_search() -> None:
    r = json.loads((HERE / "result.json").read_text())
    k2 = next(x for x in r["other_runs"] if x["k"] == 2)
    assert k2["solutions"] == [{"2": 2, "3": 3}]
    again = search.run_class(4, list(range(2, 8)), True)
    rec = next(x for x in r["large_runs"] if x["odd"])
    assert again["solutions"] == [] and rec["solutions"] == []
    covered = sorted(a for x in r["large_runs"] for a in x["two_exponents"])
    assert covered == list(range(2, r["claim"]["k4_two_exponent_max"] + 1))
