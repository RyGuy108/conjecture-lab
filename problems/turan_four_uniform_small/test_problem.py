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
