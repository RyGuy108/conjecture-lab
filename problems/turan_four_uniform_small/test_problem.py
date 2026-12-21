"""Tests for problems/turan_four_uniform_small: the search finds what it reports and verify.py re-checks it."""

from __future__ import annotations

import itertools
import json
import shutil
from pathlib import Path

import pytest

from problems.turan_four_uniform_small import search, verify

HERE = Path(__file__).resolve().parent

needs_gcc = pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not installed")


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@needs_gcc
@pytest.mark.parametrize(("n", "b"), [(9, 5), (10, 10), (11, 17), (12, 26)])
def test_search_reproduces_exact_small_values(n: int, b: int, tmp_path: Path) -> None:
    out = tmp_path / "t.json"
    assert search.main([str(n), "7", "4", str(b), "1", str(out)]) == 0
    assert verify.main([str(out)]) == 0


@needs_gcc
def test_search_reproduces_recorded_family() -> None:
    blocks = search.search(16, 7, 4, 107, seed=1)
    recorded = json.loads((HERE / "result.json").read_text())["upper_bounds"][0]["blocks"]
    assert blocks == recorded


def test_verify_agrees_with_bitmask_check() -> None:
    """verify.py's subset walk agrees with a bitmask check on random small families."""
    import random

    rng = random.Random(7)
    n, k, r = 10, 7, 4
    all_r = list(itertools.combinations(range(1, n + 1), r))
    for _ in range(40):
        fam = sorted(rng.sample(all_r, rng.randrange(6, 16)))
        masks = [sum(1 << v for v in b) for b in fam]
        covered = all(
            any(m & sum(1 << v for v in ks) == m for m in masks)
            for ks in itertools.combinations(range(1, n + 1), k)
        )
        entry = {"n": n, "k": k, "r": r, "claim": f"T({n},{k},{r}) <= {len(fam)}", "blocks": [list(b) for b in fam]}
        assert (verify.check_entry(entry) is None) == covered


@needs_gcc
def test_rwls_reaches_exact_value_n10(tmp_path: Path) -> None:
    """rwls.c (the search used for n = 17..20) reaches T(10,7,4) = 10 and verify.py accepts it."""
    import subprocess

    exe = tmp_path / "rwls"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "rwls.c")], check=True)
    subprocess.run([str(exe), "10", "7", "4", "1000", "5", "1", str(tmp_path / "out")], check=True,
                   capture_output=True)
    lines = (tmp_path / "out_n10_b10.txt").read_text().split("\n")
    blocks = sorted(sorted(int(x) for x in line.split()) for line in lines if line.strip())
    out = tmp_path / "t.json"
    entry = {"n": 10, "k": 7, "r": 4, "claim": f"T(10,7,4) <= {len(blocks)}", "blocks": blocks}
    out.write_text(json.dumps({"upper_bounds": [entry]}))
    assert verify.main([str(out)]) == 0


def _wsc_family(tmp_path: Path, n: int, k: int, specs: list[str], w: int, seed: int, stop: int) -> list[list[int]]:
    import subprocess
    import sys

    exe = tmp_path / "wsc"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "wsc.c")], check=True, capture_output=True)
    inst = tmp_path / "inst.txt"
    oc = str(HERE / "orbit_cover.py")
    subprocess.run([sys.executable, oc, "group", str(n), str(k), str(inst), *specs], check=True, capture_output=True)
    run = subprocess.run([str(exe), str(inst), str(w), "60", str(seed), str(stop)], check=True,
                         capture_output=True, text=True)
    line = run.stdout.strip().split("\n")[-1]
    fam = tmp_path / "fam.txt"
    subprocess.run([sys.executable, oc, "decode", str(inst), line, str(fam)], check=True, capture_output=True)
    return sorted(sorted(int(x) for x in l.split()) for l in fam.read_text().split("\n") if l.strip())


@needs_gcc
def test_orbit_cover_reproduces_sidorenko_t16_6_220(tmp_path: Path) -> None:
    """Under Z_2^3 x Z_2^3 (two blocks of 8) the search reaches Sidorenko's T(16,6,4) <= 220."""
    blocks = _wsc_family(tmp_path, 16, 6, ["x0:1", "x0:2", "x0:4", "x8:1", "x8:2", "x8:4"], 300, 1, 220)
    out = tmp_path / "t.json"
    out.write_text(json.dumps({"upper_bounds": [{"n": 16, "k": 6, "r": 4, "claim": f"T(16,6,4) <= {len(blocks)}",
                                                 "blocks": blocks}]}))
    assert len(blocks) == 220
    assert verify.main([str(out)]) == 0


@needs_gcc
def test_orbit_cover_reproduces_recorded_t17_6(tmp_path: Path) -> None:
    """Under Z_2^3 on 8 of the 17 points, seed 2 gives exactly the recorded 298-block family."""
    blocks = _wsc_family(tmp_path, 17, 6, ["x0:1", "x0:2", "x0:4"], 400, 2, 298)
    recorded = [e for e in json.loads((HERE / "result.json").read_text())["upper_bounds"]
                if (e["n"], e["k"]) == (17, 6)][0]["blocks"]
    assert blocks == recorded


def test_k7_bounds_for_n17_to_20_are_forced_by_n16() -> None:
    """Averaging over vertex deletions gives T(n-1) <= floor((n-4) T(n) / n); the recorded
    k = 7 bounds for n = 17..20 are each the least value consistent with the one before, so a
    smaller bound for any of them would give T(16,7,4) <= 106."""
    ub = {e["n"]: len(e["blocks"]) for e in json.loads((HERE / "result.json").read_text())["upper_bounds"]
          if e["k"] == 7}
    for n in range(17, 21):
        assert (n - 4) * ub[n] // n == ub[n - 1]
        assert (n - 4) * (ub[n] - 1) // n == ub[n - 1] - 1
