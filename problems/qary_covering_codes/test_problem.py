"""Tests for problems/qary_covering_codes: the recorded codes are what search.py builds, and
verify.py's bit-parallel covering count agrees with the search's breadth-first count and
with brute force."""

from __future__ import annotations

import itertools
import json
import random

import pytest

from problems.qary_covering_codes import search, verify


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_recorded_result_is_what_the_search_builds() -> None:
    assert json.loads(verify.RECORDED.read_text()) == search.record()


def brute_uncovered(q: int, n: int, R: int, code: list[list[int]]) -> int:
    return sum(
        1
        for x in itertools.product(range(q), repeat=n)
        if all(sum(a != b for a, b in zip(x, c)) > R for c in code)
    )


@pytest.mark.parametrize("seed", range(40))
def test_three_counts_agree(seed: int) -> None:
    rng = random.Random(seed)
    q = rng.choice([2, 3, 6, 7])
    n = rng.randint(1, 4 if q > 3 else 6)
    R = rng.randint(0, n)
    code = [[rng.randrange(q) for _ in range(n)] for _ in range(rng.randint(1, 6))]
    b = brute_uncovered(q, n, R, code)
    assert verify.uncovered(q, n, R, code) == b
    assert search.uncovered_bfs(q, n, R, [tuple(w) for w in code]) == b


def test_one_word_removed_leaves_holes() -> None:
    e = next(e for e in search.record()["codes"] if (e["q"], e["n"], e["R"]) == (7, 7, 3))
    assert verify.uncovered(7, 7, 3, e["code"][1:]) > 0
    assert verify.uncovered(7, 7, 3, e["code"]) == 0
