"""Tests for problems/choice_threshold_k7n: verify.py accepts the record and rejects near misses."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from problems.choice_threshold_k7n import search, verify, verify_exact

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) == 1, f


def test_recorded_small_side_is_the_search_family() -> None:
    data = json.loads((HERE / "result.json").read_text())
    assert data["small_side"] == search.best_family()
    sizes = {}
    for t in search.minimal_hitting_sets(data["small_side"]):
        sizes[len(t)] = sizes.get(len(t), 0) + 1
    assert sizes == {4: 64, 5: 108}
    forced = {tuple(sorted(t)) for t in search.minimal_hitting_sets(data["small_side"]) if len(t) == 4}
    assert forced <= {tuple(sorted(x)) for x in data["large_side"]}


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify_exact/good").glob("*.json")), ids=lambda p: p.stem)
def test_exact_good_controls(path: Path) -> None:
    assert verify_exact.main([str(path)]) == 0


def test_exact_labelled_count_by_brute_force() -> None:
    """All families of five 3-lists, by listing every vector and testing every pair of colours."""
    types = [s for s in range(32) if verify_exact.size(s) >= 2]
    checker = verify_exact.Checker(5, 3)
    found = 0

    def rec(i: int, row: list[int], room: list[int]) -> None:
        nonlocal found
        if i == len(types):
            found += checker.admissible(checker.supports(bytes(row)))
            return
        while min(room) >= 0:
            rec(i + 1, row, room)
            row = [*row, types[i]]
            room = [r - (types[i] >> v & 1) for v, r in enumerate(room)]

    rec(0, [], [3] * 5)
    assert found == verify_exact.count_labelled(5, 3) == 8013


def test_exact_bounds_are_below_a_greedy_cover() -> None:
    """On classes for t_3(4), neither bound exceeds the size of a cover found greedily."""
    _, _, _, rows = verify_exact.read(HERE / "classes.json.gz")
    checker = verify_exact.Checker(7, 4)
    for row in rows[:: len(rows) // 12]:
        _, minimal = checker.explicit(row)
        bound, forced, rest, _ = checker.bound_b(minimal)
        a = checker.scaled_bound_a(checker.supports(row), 10**9)
        assert a == sum(4 ** (7 - len(t)) for t in minimal)
        left, used = set(rest), len(forced)
        while left:
            tally: dict = {}
            for t in left:
                for c in verify_exact.combinations(sorted(t), 4):
                    tally[c] = tally.get(c, 0) + 1
            best = set(max(tally, key=tally.__getitem__))
            left = {t for t in left if not best <= t}
            used += 1
        assert max(bound, -(-a // 64)) <= used


def test_exact_extremal_class_is_the_recorded_assignment() -> None:
    _, _, _, rows = verify_exact.read(HERE / "classes.json.gz")
    small = json.loads((HERE / "result.json").read_text())["small_side"]
    colours = sorted({c for x in small for c in x})
    masks = [sum(1 << i for i, x in enumerate(small) if c in x) for c in colours]
    row = bytes(s for s in masks if s.bit_count() >= 2)
    checker = verify_exact.Checker(7, 4)
    assert checker.canonical(row)[0] == checker.canonical(rows[0])[0]
