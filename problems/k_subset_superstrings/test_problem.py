"""Tests for problems/k_subset_superstrings: search rebuilds result.json and verify.py re-checks it."""

from __future__ import annotations

import json
import random
from itertools import combinations
from math import comb
from pathlib import Path

import pytest

from problems.k_subset_superstrings import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([str(HERE / "result.json")]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_rebuilds_result(tmp_path: Path) -> None:
    out = tmp_path / "built.json"
    assert search.main(["--out", str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_beta_matches_table_and_solved_entries() -> None:
    for (n, k), (_, b) in verify.WIR_OPEN.items():
        assert verify.beta(n, k) == b == search.beta(n, k)
    # entries WIR Table 1 lists as solved: incumbent == beta
    for (n, k), v in {(8, 3): 58, (8, 4): 74, (9, 3): 90, (10, 3): 122, (11, 3): 167, (12, 3): 228}.items():
        assert verify.beta(n, k) == v


def test_beta_is_a_lower_bound_on_tiny_cases() -> None:
    """Brute force: the shortest cover for small (n, k) is at least beta."""

    def shortest(n: int, k: int) -> int:
        subsets = {frozenset(a) for a in combinations(range(n), k)}
        length = comb(n, k) + k - 1
        while True:
            # DFS over strings starting with 0..k-1 (any cover can be shortened to one with an
            # injective first window, then relabelled)
            def rec(s: list[int], have: frozenset, left: int) -> bool:
                if have == subsets:
                    return True
                if len(subsets - have) > left:
                    return False
                for a in range(n):
                    w = frozenset(s[-(k - 1):] + [a]) if k > 1 else frozenset([a])
                    gain = {w} if len(w) == k else set()
                    if rec(s + [a], have | gain, left - 1):
                        return True
                return False

            if rec(list(range(k)), frozenset({frozenset(range(k))}), length - k):
                return length
            length += 1

    # brute-force minima; (5,3) = 13 > beta = 12 (WIR's example 1234515241352 has length 13)
    for (n, k), m in {(4, 2): 8, (5, 2): 11, (5, 3): 13, (4, 3): 6}.items():
        assert shortest(n, k) == m >= verify.beta(n, k)


def test_checker_matches_brute_force_on_random_strings() -> None:
    rng = random.Random(3)
    for _ in range(200):
        n, k = rng.randint(3, 6), rng.randint(2, 3)
        s = [rng.randrange(n) for _ in range(rng.randint(k, 40))]
        sets = {frozenset(s[p : p + k]) for p in range(len(s) - k + 1)}
        brute = all(frozenset(a) in sets for a in combinations(range(n), k))
        e = {"n": n, "k": k, "cover": "".join(verify.DIGITS[x] for x in s), "length": len(s),
             "relation": "improves_table"}
        err = verify.check_entry(e)
        assert (err is None or "not covered" not in err) == brute
