"""Tests for problems/rado_three_colour_b11: the recorded colourings are the Theorem 1.3
construction, and verify.py's solution finder agrees with brute force."""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from problems.rado_three_colour_b11 import search, verify


def test_domain_starts_at_17() -> None:
    assert [a for a in range(12, 40) if search.in_domain(a)][:3] == [17, 18, 19]
    assert not search.in_domain(22)  # not coprime to 11


@pytest.mark.parametrize("seed", range(40))
def test_solution_finder_matches_brute_force(seed: int) -> None:
    rng = random.Random(seed)
    n, a = rng.randint(1, 90), rng.choice([12, 13, 17, 18, 23])
    colours = [rng.randrange(3) for _ in range(n)]
    brute = any(
        colours[x - 1] == colours[y - 1] == colours[z - 1]
        for x in range(1, n + 1)
        for y in range(1, n + 1)
        for z in range(1, n + 1)
        if a * x + 11 * y == 11 * z
    )
    assert (verify.monochromatic_solution(a, colours) is not None) == brute


def test_recorded_colourings_are_the_construction() -> None:
    assert json.loads(verify.RECORDED.read_text()) == search.record()


@pytest.mark.parametrize("a", [17, 18])
def test_construction_cannot_be_extended(a: int) -> None:
    """Consistent with the conjecture: N(a) gets a solution in every colour."""
    base = [int(c) for c in search.colouring(a)]
    for k in range(3):
        assert verify.monochromatic_solution(a, [*base, k]) is not None


def test_construction_needs_the_hypotheses() -> None:
    """a = 16 fails a^2 + a + 11 > 121 + 11a, and the colouring then has a solution."""
    assert verify.monochromatic_solution(16, [int(c) for c in search.colouring(16)]) is not None


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_verify_rejects_a_monochromatic_record(tmp_path: Path) -> None:
    text = list(search.colouring(17))
    text[10] = text[17] = text[0]  # 17*11 + 11*1 = 11*18
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"b": 11, "colors": 3, "colourings": [
        {"a": 17, "n": 5593, "colouring": "".join(text)}]}))
    assert verify.main([str(bad)]) == 1
