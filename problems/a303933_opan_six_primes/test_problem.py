"""Tests for problems/a303933_opan_six_primes: the C enumerator reproduces the small recorded
counts and verify.py re-checks the record independently."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from problems.a303933_opan_six_primes import search, verify, witnesses

HERE = Path(__file__).parent
A6_LOWER_BOUND = 59580612918660


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_values() -> None:
    r = json.loads((HERE / "result.json").read_text())
    assert r["six_prime_exponent_cap"]["6"]["count"] == 403420620395
    assert r["a6_lower_bound"] == A6_LOWER_BOUND
    capped = r["six_prime_v3_capped"]
    assert r["a6_lower_bound"] == r["six_prime_v3_at_most_9"] + capped["total"] + r["explicit_v3_witnesses"]["beyond_counted_slices"]
    assert r["six_prime_v3_at_most_9"] == sum(s["count"] for s in r["six_prime_by_v3"].values())
    assert all(u["caphit"] == 0 for u in r["uncapped"].values())
    assert r["a6_lower_bound_minus_liddy"] == r["a6_lower_bound"] - r["published"]["A303933_6_unverified_Liddy_2018"]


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


@pytest.mark.skipif(
    shutil.which("gcc") is None or not Path("/usr/lib/x86_64-linux-gnu/libgmp.so.10").exists(),
    reason="gcc or libgmp.so.10 not available",
)
def test_capped_v3_slices_match_python_recount(tmp_path: Path) -> None:
    """The round-10 run mode (E1MIN = E1MAX = e, cap on the exponents) against verify.py's own
    brute-force count, for four and five primes: 3^e || N, every exponent <= cap."""
    exe = search.build(tmp_path)["opan2"]
    primes = verify.odd_primes(40000)
    for k, cap, es in ((4, 8, range(1, 9)), (5, 2, range(1, 3))):
        tot = 0
        for e in es:
            p = subprocess.run([str(exe), str(k), str(cap), "0", "26", "/dev/null"], capture_output=True, text=True,
                               env={**os.environ, "E1MIN": str(e), "E1MAX": str(e)})
            m = re.search(r"count_small=(\d+).*caphit=(\d+).*big_intervals=(\d+)", p.stdout)
            assert m and m.group(2) == "0" and m.group(3) == "0", p.stdout
            got = int(m.group(1))
            assert got == verify.recount(k, cap, None, primes, v3=e), (k, cap, e)
            tot += got
        assert tot == verify.recount(k, cap, None, primes)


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
