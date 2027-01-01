"""Tests for problems/convex_polygon_fewer_vertices."""

from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path

import pytest
from mpmath import mp, mpf, pi, sin, tan

from problems.convex_polygon_fewer_vertices import check_lemmas, search, verify

HERE = Path(__file__).parent


def controls(kind: str) -> list[Path]:
    return sorted((HERE / "controls" / "verify" / kind).glob("*.json"))


def test_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", controls("good"), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", controls("bad"), ids=lambda p: p.stem)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_writes_the_record(tmp_path: Path) -> None:
    out = tmp_path / "result.json"
    assert search.main([str(out)]) == 0
    assert json.loads(out.read_text()) == json.loads((HERE / "result.json").read_text())


def test_the_enclosures() -> None:
    """Against sin and tan with 60 digits."""
    with mp.workdps(60):

        def value(x: object) -> mpf:
            return mpf(x.numerator) / x.denominator

        assert value(verify.PI[0]) < pi < value(verify.PI[1])
        for n in [*range(4, 60), 200, 500]:
            low, high = verify.sine_squared(n)
            assert value(low) < sin(pi / n) ** 2 < value(high)
            assert value(high) - value(low) < mpf(10) ** -13
            if n >= 5:
                low, high = verify.outer(n)
                assert value(low) < tan(pi / n) * tan(2 * pi / n) / n < value(high)


def test_shortest_paths_against_all_sets() -> None:
    """least_value against the definition, for a convex 9-gon and runs of at most 3 dropped corners."""
    points = [(100, 0), (77, 64), (17, 98), (-50, 87), (-94, 34), (-94, -34), (-50, -87), (17, -98), (77, -64)]
    n, k = len(points), 3

    def double_area(corners: list[tuple[int, int]]) -> int:
        return sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(corners, corners[1:] + corners[:1], strict=True))

    for penalty in (0, 2000, 5000, 9000):
        least = None
        for size in range(n - 2):
            for chosen in combinations(range(n), size):
                if any(all((i + j) % n in chosen for j in range(k + 1)) for i in range(n)):
                    continue
                value = double_area(points) - double_area([p for i, p in enumerate(points) if i not in chosen]) - penalty * size
                least = value if least is None or value < least else least
        assert verify.least_value(points, k, penalty) == least


def test_the_first_orders_are_the_least_for_this_method() -> None:
    assert [verify.inside_step(n - 1, k) for k, n in enumerate(search.FIRST_ORDERS, 1) if k > 1] == [False] * 11


def test_check_lemmas() -> None:
    assert check_lemmas.main([]) == 0


def test_check_lemmas_notices_wrong_statements() -> None:
    assert check_lemmas.main(["--self-test"]) == 0
