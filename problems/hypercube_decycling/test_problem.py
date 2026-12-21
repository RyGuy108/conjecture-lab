"""Tests for problems/hypercube_decycling: the search finds what it reports and verify.py re-checks it."""

from __future__ import annotations

import itertools
import json
import random
import shutil
from pathlib import Path

import pytest

from problems.hypercube_decycling import search, verify

HERE = Path(__file__).resolve().parent
EXACT = {5: 14, 6: 28, 7: 56, 8: 112}  # Beineke-Vandell, as tabulated by Bau-Beineke and Zou
PIKE = {9: 236, 10: 472, 11: 952, 12: 1904, 13: 3840}

needs_gcc = pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not installed")


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_recorded_bounds_are_as_documented() -> None:
    data = json.loads((HERE / "result.json").read_text())["upper_bounds"]
    got = {e["n"]: (1 << e["n"]) - len(e["forest"]) for e in data}
    for n, v in EXACT.items():
        assert got[n] == v
    # n = 9, 10, 11, 13 match Pike's bound; n = 12 is 16 short of it (linear code only)
    assert got[9] == 236 and got[10] == 472 and got[11] == 952 and got[13] == 3840
    assert got[12] == 1920
    assert all(got[n] >= PIKE[n] for n in PIKE)


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) != 0


def peel_is_forest(n: int, verts: set[int]) -> bool:
    """A different acyclicity test: repeatedly delete vertices of degree <= 1."""
    s = set(verts)
    changed = True
    while changed:
        changed = False
        for v in list(s):
            if sum(1 for b in range(n) if (v ^ (1 << b)) in s) <= 1:
                s.discard(v)
                changed = True
    return not s


def test_verify_agrees_with_leaf_peeling() -> None:
    rng = random.Random(3)
    for _ in range(300):
        n = rng.randrange(2, 6)
        k = rng.randrange(1, (1 << n) + 1)
        verts = sorted(rng.sample(range(1 << n), k))
        e = search.entry(n, verts)
        assert (verify.check_entry(e) is None) == peel_is_forest(n, set(verts))


def test_lift_of_quotient_forest_is_forest() -> None:
    """Forests of Cay(F_2^3, {1,2,4,7}) (the folded 4-cube) lift to forests of Q_4."""
    gens = [1, 2, 4, 7]
    for k in range(1, 9):
        for sub in itertools.combinations(range(8), k):
            s = set(sub)
            quotient_ok = peel_is_forest_cayley(3, gens, s)
            lifted = search.lift(4, 3, gens, list(sub))
            assert len(lifted) == 2 * k
            if quotient_ok:
                assert peel_is_forest(4, set(lifted))


def peel_is_forest_cayley(m: int, gens: list[int], verts: set[int]) -> bool:
    s = set(verts)
    changed = True
    while changed:
        changed = False
        for v in list(s):
            if sum(1 for g in gens if (v ^ g) in s) <= 1:
                s.discard(v)
                changed = True
    return not s


@needs_gcc
@pytest.mark.parametrize("n", sorted(EXACT))
def test_search_reaches_exact_small_values(n: int, tmp_path: Path) -> None:
    out = tmp_path / "f.json"
    assert search.main([str(n), "2", "1", str(out)]) == 0
    assert verify.main([str(out)]) == 0
    forest = json.loads(out.read_text())["upper_bounds"][0]["forest"]
    assert (1 << n) - len(forest) == EXACT[n]
