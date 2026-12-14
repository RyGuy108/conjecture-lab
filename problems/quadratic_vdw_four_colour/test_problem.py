"""Tests for problems/quadratic_vdw_four_colour: the recorded values are what the SAT search
finds, and verify.py's distance set and exhaustive colouring search agree with brute force and
with the SAT solver on small cases."""

from __future__ import annotations

import itertools
import json
import math
import random

import pytest

from problems.quadratic_vdw_four_colour import search, verify


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_recorded_result_is_what_the_search_finds() -> None:
    assert json.loads(verify.RECORDED.read_text()) == search.record()


def test_definition_reproduces_table_1() -> None:
    table_1 = {(1, 1): 97, (2, 1): 49, (3, 1): 33, (2, 7): 25, (1, 7): 49, (2, 9): 29,
               (1, 9): 57, (3, 7): 41, (3, 11): 17}
    recorded = {(x["e"], x["f"]): x["W"] for x in json.loads(verify.RECORDED.read_text())["entries"]}
    assert all(recorded[k] == v for k, v in table_1.items())


@pytest.mark.parametrize("seed", range(30))
def test_distance_sets_agree(seed: int) -> None:
    rng = random.Random(seed)
    e, f, n = rng.randint(1, 5), rng.randint(-12, 12), rng.randint(1, 150)
    assert verify.distance_set(e, f, n) == search.differences(e, f, n)


def test_negative_d_contributes() -> None:
    """d = -1 gives |1 - 2| = 1 for x^2 + 2x; d >= 1 alone would miss it."""
    assert verify.in_d(1, 2, 1) and not verify.in_d(1, 2, 2) and verify.in_d(1, 2, 3)


def brute_colourable(n: int, dists: list[int], k: int) -> bool:
    return any(
        all(c[u] != c[u + g] for u in range(n) for g in dists if u + g < n)
        for c in itertools.product(range(k), repeat=n)
    )


@pytest.mark.parametrize("seed", range(60))
def test_backtracking_matches_brute_force(seed: int) -> None:
    rng = random.Random(seed)
    k = rng.choice([2, 3])
    n = rng.randint(1, 10 if k == 2 else 8)
    dists = sorted(rng.sample(range(1, 10), rng.randint(1, 4)))
    assert verify.colourable(n, dists, k)[0] == brute_colourable(n, dists, k)


@pytest.mark.parametrize("seed", range(40))
def test_backtracking_matches_sat(seed: int) -> None:
    rng = random.Random(1000 + seed)
    e, f = rng.randint(1, 3), rng.randint(1, 12)
    n = rng.randint(10, 60)
    dists = search.differences(e, f, n)
    assert verify.colourable(n, dists)[0] == (search.sat_colouring(n, dists) is not None)


@pytest.mark.parametrize("seed", range(20))
def test_sign_of_f_does_not_matter(seed: int) -> None:
    """D(e x^2 - f x) = D(e x^2 + f x) (replace d by -d), so the sweep takes f >= 0."""
    rng = random.Random(2000 + seed)
    e, f, n = rng.randint(1, 9), rng.randint(0, 14), rng.randint(1, 300)
    assert verify.distance_set(e, -f, n) == verify.distance_set(e, f, n)


@pytest.mark.parametrize("e,f,k", [(1, 2, 2), (2, 3, 2), (1, 0, 3), (2, 1, 3)])
def test_scaling(e: int, f: int, k: int) -> None:
    """W(k P; 4) = k (W(P; 4) - 1) + 1, so coprime (e, f) suffice; checked by SAT on small k."""
    base, _ = search.find_w(e, f)
    assert search.find_w(k * e, k * f)[0] == k * (base - 1) + 1


def test_sweep_pairs_are_coprime_and_new() -> None:
    table_1 = {(1, 1), (2, 1), (3, 1), (2, 7), (1, 7), (2, 9), (1, 9), (3, 7), (3, 11)}
    new = [(e, f) for e, f, src in search.POLYNOMIALS if src == search.NEW_EF]
    assert new and all(math.gcd(e, f) == 1 and f >= 1 and e + f <= 14 for e, f in new)
    assert not set(new) & table_1
