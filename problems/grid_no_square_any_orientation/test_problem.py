"""Tests for problems/grid_no_square_any_orientation: recorded sets re-check and controls behave."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.grid_no_square_any_orientation import search, verify

HERE = Path(__file__).parent
PUBLISHED = {11: 58, 12: 67, 13: 76, 14: 86, 15: 95, 16: 106}  # OEIS A240443 comments (2016)
FARMED = {17: 116, 18: 127, 19: 139, 20: 150, 21: 163, 22: 174, 23: 187, 24: 199}


def recorded() -> dict[int, dict]:
    return {w["n"]: w for w in json.loads((HERE / "result.json").read_text())["witnesses"]}


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_recorded_sizes() -> None:
    rec = recorded()
    for n, k in {**PUBLISHED, **FARMED}.items():
        assert rec[n]["claim_size"] == k


def test_square_enumeration_matches_formula() -> None:
    for n in range(1, 12):
        assert len(search.squares(n)) == n * n * (n * n - 1) // 12


def test_recorded_sets_have_no_square_by_enumeration() -> None:
    # Cross-check with the search side's square list (verify.py uses its own tests).
    for n, w in recorded().items():
        pts = {(x, y) for x in range(n) for y in range(n) if w["rows"][x][y] == "X"}
        assert not any(all(p in pts for p in s) for s in search.squares(n))


def test_result_json_is_rebuilt_from_data(tmp_path: Path) -> None:
    files = sorted((HERE / "data").glob("tabu_n*_k*.txt"))
    assert len(files) == len(PUBLISHED) + len(FARMED)
    for f in files:
        w = search.read_set(f)
        assert f.name == f"tabu_n{w['n']}_k{w['claim_size']}.txt"
        assert recorded()[w["n"]] == w


def test_symmetric_screen_small() -> None:
    if not Path(search.CADICAL).exists():
        pytest.skip("cadical not available")
    # 90-degree rotation orbits of size 4 are squares, so C4-invariant sets are small.
    assert search.symsat(6, "c4", 12, 60) == "UNSAT"
    assert search.symsat(6, "h", 15, 60) == "SAT"


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_tabu_small_n_is_valid(tmp_path: Path) -> None:
    out = tmp_path / "o.txt"
    assert search.run_tabu(["9", "38", "2", "1", str(out)]) == 0
    w = search.read_set(out)
    assert w["claim_size"] >= 40
    f = tmp_path / "w.json"
    f.write_text(json.dumps({"witnesses": [w]}))
    assert verify.main([str(f)]) == 0
