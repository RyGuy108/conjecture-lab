"""Tests for problems/ramsey_c4c4k4k4: search rebuilds result.json and verify.py re-checks it."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from problems.ramsey_c4c4k4k4 import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


def test_recorded_bound() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert data["n"] == 96 and data["lower_bound"] == 97


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_rebuilds_result(tmp_path: Path) -> None:
    out = tmp_path / "built.json"
    assert search.main(["build", "--out", str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_blowup85_is_the_classical_start(tmp_path: Path) -> None:
    out = tmp_path / "b85.txt"
    subprocess.run([sys.executable, str(HERE / "data" / "blowup85.py"), str(out)], check=True)
    rows = search.read_rows(out)
    assert len(rows) == 85
    rec = tmp_path / "b85.json"
    search.write(search.record(rows), rec)
    assert verify.main([str(rec)]) == 0


def test_find_c4_and_k4_on_small_graphs() -> None:
    c4 = [{1, 3}, {0, 2}, {1, 3}, {0, 2}]
    assert verify.find_c4(c4) is not None
    path = [{1}, {0, 2}, {1, 3}, {2}]
    assert verify.find_c4(path) is None
    k4 = [{1, 2, 3}, {0, 2, 3}, {0, 1, 3}, {0, 1, 2}]
    assert verify.find_k4(k4) is not None
    k4.__setitem__(0, {1, 2})
    k4[3].discard(0)
    assert verify.find_k4(k4) is None


@pytest.mark.skipif(shutil.which("gcc") is None, reason="needs gcc")
def test_small_search_finds_a_valid_colouring(tmp_path: Path) -> None:
    rows = search.run_gsa(30, 20, 1, None)
    assert rows is not None
    rec = tmp_path / "n30.json"
    search.write(search.record(rows), rec)
    assert verify.main([str(rec)]) == 0
