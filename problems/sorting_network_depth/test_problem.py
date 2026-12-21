"""Tests for problems/sorting_network_depth: verify.py and its good/bad controls."""

from __future__ import annotations

import random
from pathlib import Path

import pytest

from problems.sorting_network_depth import verify

HERE = Path(__file__).resolve().parent
CONTROLS = HERE / "controls" / "verify"


@pytest.mark.parametrize("path", sorted((CONTROLS / "good").glob("*.json")), ids=lambda p: p.name)
def test_verify_accepts_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "bad").glob("*.json")), ids=lambda p: p.name)
def test_verify_rejects_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) != 0


def _brute_is_sorting_network(n: int, layers: list[list[tuple[int, int]]]) -> bool:
    for mask in range(1 << n):
        bits = [(mask >> i) & 1 for i in range(n)]
        for layer in layers:
            for a, b in layer:
                if bits[a] > bits[b]:
                    bits[a], bits[b] = bits[b], bits[a]
        if any(bits[i] > bits[i + 1] for i in range(n - 1)):
            return False
    return True


def test_bit_parallel_zero_one_matches_brute_force() -> None:
    # Check both known small sorting networks (insertion sort on n=4,5,6) and random broken networks.
    for n in (4, 5, 6):
        layers = []
        for i in range(n):
            for j in range(i + 1, n):
                layers.append([(i, j)])
        ok, _ = verify.verify_zero_one_principle(n, layers)
        assert ok is True
        assert _brute_is_sorting_network(n, layers) is True
        # Drop the last comparator on adjacent channels (n-2, n-1): breaks sorting.
        ok_bad, _ = verify.verify_zero_one_principle(n, layers[:-1])
        assert ok_bad is False
        assert _brute_is_sorting_network(n, layers[:-1]) is False

    rng = random.Random(17)
    for _ in range(30):
        n = rng.randint(4, 7)
        layers = [[(rng.randrange(n - 1), 0)] for _ in range(rng.randint(2, 12))]
        clean_layers = []
        for _ in range(rng.randint(2, 10)):
            a = rng.randrange(n - 1)
            b = rng.randrange(a + 1, n)
            clean_layers.append([(a, b)])
        ok, _ = verify.verify_zero_one_principle(n, clean_layers)
        assert ok == _brute_is_sorting_network(n, clean_layers)
