"""Tests for problems/icosahedron_spin_jump: the record verifies twice, the controls behave."""

from __future__ import annotations

import gzip
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from problems.icosahedron_spin_jump import search, verify

HERE = Path(__file__).parent
BAD = sorted((HERE / "controls" / "verify" / "bad").iterdir())


def test_verify_accepts_recorded_result(capsys: pytest.CaptureFixture[str]) -> None:
    assert verify.main([]) == 0
    assert capsys.readouterr().out.count("CLAIM: ") == 5


@pytest.mark.parametrize("path", BAD, ids=lambda p: p.name.split(".")[0])
def test_verify_rejects_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.skipif(shutil.which("g++") is None, reason="needs g++")
def test_second_checker(tmp_path: Path) -> None:
    program = tmp_path / "check2"
    subprocess.run(["g++", "-O2", "-std=c++17", "-o", program, HERE / "check2.cpp"], check=True)
    assert subprocess.run([program, HERE / "result.json"]).returncode == 0
    for path in BAD:
        plain = tmp_path / path.stem
        plain.write_bytes(gzip.decompress(path.read_bytes()))
        assert subprocess.run([program, plain]).returncode == 1, path.name


def test_search_finds_the_two_families() -> None:
    record = json.loads((HERE / "result.json").read_text())
    assert [list(e) for e in search.EDGES] == record["edges"]
    energy, magnetization = search.minimize(2.93, starts=60, sweeps=1500)
    assert abs(magnetization[energy.argmin()] - 4.705) < 0.01
    energy, magnetization = search.minimize(2.95, starts=60, sweeps=1500)
    assert abs(magnetization[energy.argmin()] - search.decagon(2.95)[1]) < 1e-4
