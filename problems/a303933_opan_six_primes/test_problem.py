"""Tests for problems/a303933_opan_six_primes: the C enumerator reproduces the small recorded
counts and verify.py re-checks the record independently."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.a303933_opan_six_primes import search, verify, witnesses

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_values() -> None:
    r = json.loads((HERE / "result.json").read_text())
    assert r["six_prime_exponent_cap"]["6"]["count"] == 403420620395
    assert r["a6_lower_bound"] == 57331229374219
    assert r["a6_lower_bound"] == r["six_prime_v3_at_most_9"] + r["explicit_v3_witnesses"]["beyond_counted_slices"]
    assert r["six_prime_v3_at_most_9"] == sum(s["count"] for s in r["six_prime_by_v3"].values())
    assert all(u["caphit"] == 0 for u in r["uncapped"].values())
    assert r["a6_lower_bound"] < r["published"]["A303933_6_unverified_Liddy_2018"]


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.skipif(
    shutil.which("gcc") is None or not Path("/usr/lib/x86_64-linux-gnu/libgmp.so.10").exists(),
    reason="gcc or libgmp.so.10 not available",
)
def test_enumerator_reproduces_small_counts() -> None:
    assert search.main(["--quick"]) == 0


def test_greedy_witness_with_3_to_the_51() -> None:
    full = witnesses.greedy({5: 5, 17: 7}, (0, 0))
    assert full == {3: 51, 5: 5, 17: 7, 251: 1, 570407: 1, 3235871116301: 1}
    fac = sorted(full.items())
    assert verify.is_opan(fac)
    lower = dict(full)
    lower[3] = 50  # one less power of 3 is deficient: e = 51 is forced for this R
    n = s = 1
    for p, e in lower.items():
        n *= p**e
        s *= verify.sig_pow(p, e)
    assert s < 2 * n
