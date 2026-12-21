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


def _build_port(tmp_path: Path) -> Path:
    import shutil
    import subprocess

    if shutil.which("gcc") is None:
        pytest.skip("gcc not available")
    exe = tmp_path / "a063880_fast"
    r = subprocess.run(
        ["gcc", "-O2", "-o", str(exe), str(HERE / "search_fast.c"), "-l:libgmp.so.10"],
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        pytest.skip(f"search_fast.c does not build here (needs libgmp.so.10): {r.stderr[:200]}")
    return exe


def _port(exe: Path, args: list[str]) -> dict:
    import subprocess

    out = subprocess.run([str(exe), *args], capture_output=True, text=True, check=True).stdout
    return {k: v for k, v in json.loads(out).items() if k not in ("seconds", "program")}


def test_port_matches_search_py(tmp_path: Path) -> None:
    """search_fast.c walks the same tree as search.py: every counter agrees."""
    exe = _build_port(tmp_path)
    for k, odd, a0, a1 in [(2, True, 2, 40), (3, True, 2, 12), (4, True, 2, 6), (4, False, 8, 8), (5, False, 2, 2)]:
        args = ["--k", str(k), "--amin", str(a0), "--amax", str(a1)] + (["--odd"] if odd else [])
        want = {k2: v for k2, v in search.run_class(k, list(range(a0, a1 + 1)), odd).items() if k2 != "seconds"}
        assert _port(exe, args) == want


def test_port_finds_planted_targets(tmp_path: Path) -> None:
    exe = _build_port(tmp_path)
    rng = random.Random(77)
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    for _ in range(15):
        k = rng.choice([2, 3, 4])
        ps = sorted(rng.sample(primes, k))
        n0 = {p: rng.choice([2, 3, 4, 5, 6, 9]) for p in ps}
        target = Fraction(1)
        for p, e in n0.items():
            target *= Fraction(*search.f(p, e))
        cls = ["--amin", str(n0[2]), "--amax", str(n0[2])] if 2 in n0 else ["--odd"]
        got = _port(exe, ["--k", str(k), "--target", f"{target.numerator}/{target.denominator}", *cls])
        assert {str(p): e for p, e in n0.items()} in got["solutions"]
