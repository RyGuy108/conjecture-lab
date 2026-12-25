"""Tests for problems/icosahedron_spin_jump: the records verify twice, the controls behave, and a sample of the interval
computation for the fields below h* (single_jump/, about ten minutes in full) gives the recorded files."""

from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from problems.icosahedron_spin_jump import check_lemmas, search, verify, verify_branch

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


BRANCH_BAD = sorted((HERE / "controls" / "verify_branch" / "bad").iterdir())
# The second checker takes about 20 s where it has to expand the polynomials, so it gets one such control here.
BRANCH_BAD_SECOND = ["matrix_entry_changed", "cancelling_indefinite_blocks", "negative_two_minus_root_five", "relation_changed",
                     "wrong_edge", "upper_end_bound_too_high", "jump_too_large", "file_cut_short"]


def test_branch_accepts_recorded_result(capsys: pytest.CaptureFixture[str]) -> None:
    assert verify_branch.main([]) == 0
    assert capsys.readouterr().out.count("CLAIM: ") == 5


@pytest.mark.parametrize("path", BRANCH_BAD, ids=lambda p: p.name.split(".")[0])
def test_branch_rejects_bad_controls(path: Path) -> None:
    assert verify_branch.main([str(path)]) == 1


@pytest.mark.skipif(shutil.which("g++") is None, reason="needs g++")
def test_second_checker_of_the_branch(tmp_path: Path) -> None:
    program = tmp_path / "check_branch"
    subprocess.run(["g++", "-O2", "-std=c++17", "-o", program, HERE / "check_branch.cpp"], check=True)
    plain = tmp_path / "branch.json"
    plain.write_bytes(gzip.decompress((HERE / "branch.json.gz").read_bytes()))
    assert subprocess.run([program, plain, HERE / "result.json"]).returncode == 0
    for name in BRANCH_BAD_SECOND:
        plain.write_bytes(gzip.decompress((HERE / "controls" / "verify_branch" / "bad" / f"{name}.json.gz").read_bytes()))
        assert subprocess.run([program, plain, HERE / "result.json"]).returncode == 1, name


def test_lemmas_against_the_definitions(capsys: pytest.CaptureFixture[str]) -> None:
    """check_lemmas.py: both sides of the formulas of PROOF.md and PROOF_LOWFIELD.md, computed from the definitions."""
    assert check_lemmas.main([]) == 0
    assert "0 failures" in capsys.readouterr().out


def test_lemma_check_notices_every_changed_formula() -> None:
    assert set(check_lemmas.CONTROLS) == set(check_lemmas.PRINTED)
    assert check_lemmas.undetected() == []


LOWFIELD = HERE / "single_jump"


def test_lowfield_records_are_the_recorded_run() -> None:
    """The T and P records are the files of the full run; X (20 MB) is not kept, only its hashes."""
    known = {name: value for value, name in (line.split() for line in (LOWFIELD / "SHA256SUMS").read_text().splitlines())}
    assert {kind: sum(name.startswith(kind) for name in known) for kind in "TPX"} == {"T": 57, "P": 47, "X": 63}
    kept = sorted(LOWFIELD.glob("records/[TP]/*.gz"))
    assert len(kept) == 57 + 47
    for path in kept:
        assert hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest() == known[f"{path.parent.name}/{path.stem}"], path


def missing() -> str:
    """What this machine lacks for the interval programs, or an empty string."""
    if shutil.which("g++") is None:
        return "needs g++"
    cpu = Path("/proc/cpuinfo")
    if not cpu.exists() or " avx " not in cpu.read_text():
        return "needs an x86 processor with AVX (the programs are compiled with -mavx)"
    return ""


@pytest.mark.skipif(bool(missing()), reason=missing() or "nothing is missing")
def test_lowfield_sample_and_negative_controls(tmp_path: Path) -> None:
    """Compiles the interval programs, runs one slab each of T, P and X, compares them with the recorded run, glues them with the
    recorded T and P, and runs five of the thirteen negative controls. About 20 s. The full run is single_jump/run.py."""
    run = [sys.executable, LOWFIELD / "run.py", "--work", tmp_path, "--sample"]
    done = subprocess.run(run, capture_output=True, text=True)
    assert done.returncode == 0 and done.stdout.endswith("GLUE OK\nSAMPLE OK\n"), done.stdout + done.stderr
    controls = [sys.executable, LOWFIELD / "controls.py", tmp_path, "--sample"]
    done = subprocess.run(controls, capture_output=True, text=True)
    assert done.returncode == 0 and "CONTROLS: 5 of 5 fail as they must: OK" in done.stdout, done.stdout + done.stderr
