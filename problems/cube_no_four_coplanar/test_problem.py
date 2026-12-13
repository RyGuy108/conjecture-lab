"""Tests for problems/cube_no_four_coplanar: the search runs and verify.py re-checks results."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.cube_no_four_coplanar import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_n28_size() -> None:
    data = json.loads((HERE / "result.json").read_text())
    sizes = {w["n"]: w["claim_size"] for w in data["witnesses"]}
    assert sizes[28] >= 59


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_search_small_n_is_valid(tmp_path: Path) -> None:
    pts = search.run(5, 5, 1, 2)
    assert len(pts) >= 12
    f = tmp_path / "w.json"
    f.write_text(json.dumps({"witnesses": [{"n": 5, "claim_size": len(pts), "points": pts}]}))
    assert verify.main([str(f)]) == 0


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_nbhd_counts_match_brute_force(tmp_path: Path) -> None:
    """nbhd.c on a 10-point set in {0..4}^3 (counts cross-checked by plain Python brute force)."""
    import subprocess

    exe = tmp_path / "nbhd"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "nbhd.c")], check=True)
    inp = tmp_path / "s.txt"
    inp.write_text("5 10 1 2 0 1 0 0 3 0 0 2 2 2 0 0 3 4 2 1 0 3 1 1 1 4 4 1 2 3 4 1\n")
    r = subprocess.run([str(exe), str(inp), "3", str(tmp_path / "o.txt")], capture_output=True, text=True)
    assert r.returncode == 0
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith("dfs d=")]
    assert [ln.rsplit("=", 1)[1] for ln in lines] == ["1", "135", "2750"]
    pts = [[int(v) for v in ln.split()] for ln in (tmp_path / "o.txt").read_text().splitlines()[1:]]
    f = tmp_path / "w.json"
    f.write_text(json.dumps({"witnesses": [{"n": 5, "claim_size": 11, "points": pts}]}))
    assert verify.main([str(f)]) == 0
