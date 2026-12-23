"""Tests for problems/hypercube_identifying_codes: the search finds what it reports and verify.py re-checks it."""

from __future__ import annotations

import itertools
import json
import random
import shutil
from pathlib import Path

import pytest

from problems.hypercube_identifying_codes import search, verify

HERE = Path(__file__).resolve().parent
CONTROLS = HERE / "controls" / "verify"

needs_gcc = pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not installed")


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "good").glob("*.json")), ids=lambda p: p.name)
def test_verify_accepts_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "bad").glob("*.json")), ids=lambda p: p.name)
def test_verify_rejects_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) != 0


def test_recorded_claims_are_below_the_2010_table() -> None:
    data = json.loads((HERE / "result.json").read_text())
    below = {(e["r"], e["n"]): len(e["words"]) for e in data["codes"] if e["relation"] == "below"}
    assert below[(4, 9)] == 13
    assert below[(5, 11)] == 16
    assert below[(2, 11)] == 96
    assert below[(2, 12)] == 176


def brute_identifying(n: int, r: int, code: set[int]) -> bool:
    """Pairwise definition, written separately from verify.py's dictionary walk."""
    def ball(x: int) -> set[int]:
        return {c for c in code if sum((x >> i) & 1 != (c >> i) & 1 for i in range(n)) <= r}
    balls = [ball(x) for x in range(2**n)]
    if any(not b for b in balls):
        return False
    return all(balls[x] != balls[y] for x, y in itertools.combinations(range(2**n), 2))


def test_verify_agrees_with_pairwise_check_on_random_codes() -> None:
    rng = random.Random(11)
    agree_true = 0
    for _ in range(120):
        n = rng.randrange(3, 7)
        r = rng.randrange(1, n)
        code = sorted(rng.sample(range(2**n), rng.randrange(1, 2**n + 1)))
        expected = brute_identifying(n, r, set(code))
        got = verify.is_identifying(n, r, code) is None
        assert got == expected
        agree_true += expected
    assert agree_true > 5


def test_small_exact_values_have_identifying_codes() -> None:
    """M_r(r+1) = 2^(r+1) - 1 (Blass-Honkala-Litsyn): F^n minus one word is r-identifying, and
    no smaller code is (checked exhaustively for r = 1, 2)."""
    for r in (1, 2):
        n = r + 1
        words = list(range(1, 2**n))
        assert verify.is_identifying(n, r, words) is None
        assert all(verify.is_identifying(n, r, list(c)) is not None
                   for c in itertools.combinations(range(2**n), 2**n - 2))


@needs_gcc
def test_recorded_linear_searches_repeat() -> None:
    searches = json.loads((HERE / "linear_searches.json").read_text())["searches"]
    small = [s for s in searches if s["tried"] < 10**6]  # the [11,6] search takes 9 s
    assert len(searches) == 3 and len(small) == 2
    for s in small:
        assert search.linear(s["n"], s["r"], s["k"])[:2] == (s["tried"], s["identifying"]) == (s["tried"], 0)


def test_linear_search_finds_16_word_codes_for_n9_and_none_for_n11() -> None:
    tried, found, first = search.linear(9, 5, 4)
    assert found == 150 and first is not None and len(first) == 16
    assert verify.is_identifying(9, 5, first) is None
    tried, found, first = search.linear(11, 5, 4)
    assert tried == 170544 and found == 0 and first is None


@needs_gcc
def test_anneal_reproduces_small_table_values(tmp_path: Path) -> None:
    # M_3(6) = 7 and M_3(7) = 8 are exact values in the 2010 table.
    for n, r, k in [(6, 3, 7), (7, 3, 8)]:
        words = search.anneal(n, r, k, 2, seed=1)
        assert words is not None and len(words) == k
        assert verify.is_identifying(n, r, words) is None


@needs_gcc
def test_orbit_search_respects_the_group_and_reproduces_small_values() -> None:
    # A code invariant under translation by 15 and 100 (a union of cosets of a 2-dim subspace):
    # 16 words reach M_3(9) <= 16 as the linear codes do.
    words = search.orbit(9, 3, 16, "t:15,100", "anneal", "1M", seed=1)
    assert words is not None and len(words) == 16
    assert verify.is_identifying(9, 3, words) is None
    assert set(words) == {w ^ 15 for w in words} == {w ^ 100 for w in words}
    # Tabu mode with no symmetry reproduces M_3(7) = 8.
    words = search.orbit(7, 3, 8, "none", "tabu", "0.05M", seed=1)
    assert words is not None and len(words) == 8 and verify.is_identifying(7, 3, words) is None


def test_orbit_search_reports_failure_below_a_lower_bound() -> None:
    # M_1(4) = 7 is exact (Blass-Honkala-Litsyn), so no 6-word 1-identifying code exists.
    if shutil.which("gcc") is None:
        pytest.skip("gcc not installed")
    assert search.orbit(4, 1, 6, "none", "anneal", "0.2M", seed=1) is None
