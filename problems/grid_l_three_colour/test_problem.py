"""Tests for problems/grid_l_three_colour: verify.py re-checks the recorded colouring, accepts
the good controls and rejects the bad ones, agrees with brute force on random grids; the
search reproduces small cases; verify_sym.py agrees with the symmetric SAT encoding."""

from __future__ import annotations

import itertools
import json
import random
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

from problems.grid_l_three_colour import encode, search, verify, verify_sym

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify_sym" / "good").glob("*.json")))
def test_sym_good_controls(path: Path) -> None:
    assert verify_sym.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify_sym" / "bad").glob("*.json")))
def test_sym_bad_controls(path: Path) -> None:
    assert verify_sym.main([str(path)]) == 1


def brute_l_free(rows: list[str]) -> bool:
    n = len(rows)
    pts = [(i, j) for i in range(n) for j in range(n)]
    for (a, b), (c, d), (e, f) in itertools.permutations(pts, 3):
        # (a,b) top-left, (c,d) top-right, (e,f) bottom-right
        t = d - b
        if t >= 1 and c == a and e == a + t and f == d and rows[a][b] == rows[c][d] == rows[e][f]:
            return False
    return True


def test_verify_matches_brute_force() -> None:
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(1, 6)
        rows = ["".join(rng.choice("012") for _ in range(n)) for _ in range(n)]
        rec = {"n": n, "lower_bound": n + 1, "colouring": rows}
        assert (verify.check_record(rec) is None) == brute_l_free(rows)


def test_transpose_maps_conventions() -> None:
    # the published grid is L-free for {(x,y),(x+d,y),(x+d,y+d)}; its transpose for ours
    good = json.loads((HERE / "controls" / "verify" / "good" / "published20_transposed.json").read_text())
    bad = json.loads((HERE / "controls" / "verify" / "bad" / "published20_untransposed.json").read_text())
    assert ["".join(r[i] for r in bad["colouring"]) for i in range(20)] == good["colouring"]


@pytest.mark.skipif(shutil.which("gcc") is None, reason="needs gcc")
def test_search_finds_small_colourings() -> None:
    with tempfile.TemporaryDirectory() as d:
        exe = search.build(Path(d))
        for n in (5, 10, 14):
            found, best, rows = search.run(exe, n, 1, 20)
            assert found and best == 0
            assert verify.check_record({"n": n, "lower_bound": n + 1, "colouring": rows}) is None


@pytest.mark.skipif(shutil.which("cadical") is None, reason="needs CaDiCaL")
def test_symmetric_encoding_agrees_with_verify_sym() -> None:
    for n in (6, 9, 11):
        nv, cls = encode.encode(n, "anti")
        with tempfile.NamedTemporaryFile("w", suffix=".cnf", delete=False) as f:
            f.write(f"p cnf {nv} {len(cls)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cls))
        out = subprocess.run(["cadical", "-q", f.name], capture_output=True, text=True).stdout
        Path(f.name).unlink()
        assert ("s SATISFIABLE" in out) == verify_sym.symmetric_colouring_exists(n)


def test_verify_sym_accepts_recorded_claim() -> None:
    # exhaustive search at n = 12 (about 20 s)
    assert verify_sym.main([str(HERE / "symmetric.json")]) == 0
