"""Tests for problems/cube_no_three_in_line: constructions re-check and controls behave."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from problems.cube_no_three_in_line import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_quadric_sizes() -> None:
    for p in (3, 5, 7):
        assert len(search.quadric_set(p)) == p * p


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_local_search_sets_recorded() -> None:
    sizes = {(w["n"], w["claim_size"]) for w in json.loads((HERE / "result.json").read_text())["witnesses"]}
    for f in (HERE / "data").glob("ls_*.txt"):
        assert (search.read_set(f)["n"], search.read_set(f)["claim_size"]) in sizes
    assert (13, 205) in sizes and (12, 179) in sizes and (8, 94) in sizes


# Account B's tabu search (c3l_ls.c), reproductions of the arXiv:2609.25133 values.
def test_tabu_recorded_sizes() -> None:
    data = json.loads((HERE / "result.json").read_text())
    best: dict[int, int] = {}
    for w in data["witnesses"]:
        best[w["n"]] = max(best.get(w["n"], 0), w["claim_size"])
    assert best[5] >= 40 and best[6] >= 64 and best[8] >= 94
    assert best[9] >= 116 and best[10] >= 138 and best[11] >= 164
    sizes = {(w["n"], w["claim_size"]) for w in data["witnesses"]}
    for f in (HERE / "data").glob("tabu_*.txt"):
        w = search.read_set(f)
        assert (w["n"], w["claim_size"]) in sizes


def test_tabu_files_match_names() -> None:
    for f in sorted((HERE / "data").glob("tabu_*.txt")):
        w = search.read_set(f)
        assert len(w["points"]) == w["claim_size"]
        assert f.name == f"tabu_n{w['n']}_k{w['claim_size']}.txt"


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_tabu_small_n_is_valid(tmp_path: Path) -> None:
    out = tmp_path / "o.txt"
    assert search.run_tabu(["5", "1", "5", str(out), "-s", "40"]) == 0
    w = search.read_set(out)
    assert w["claim_size"] >= 36
    f = tmp_path / "w.json"
    f.write_text(json.dumps({"witnesses": [w]}))
    assert verify.main([str(f)]) == 0


def test_round4_n14_to_18_records() -> None:
    data = json.loads((HERE / "result.json").read_text())
    best: dict[int, int] = {}
    for w in data["witnesses"]:
        best[w["n"]] = max(best.get(w["n"], 0), w["claim_size"])
    for n, k in {12: 194, 13: 222, 14: 242, 15: 266, 16: 296, 17: 314, 18: 344}.items():
        assert best[n] >= k
