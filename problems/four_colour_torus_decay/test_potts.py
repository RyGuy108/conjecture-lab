"""Tests for verify_potts.py and small checks of steps in PROOF_POTTS.md."""

from __future__ import annotations

import itertools
import random
from fractions import Fraction
from pathlib import Path

import pytest

from problems.four_colour_torus_decay import verify_potts

HERE = Path(__file__).parent
CONTROLS = HERE / "controls" / "verify_potts"


def brute(q: int, sites: list, edges: list[tuple]) -> list[int]:
    """Coefficients of the sum over all q-colourings of w^(equal pairs), from the definition."""
    index = {x: i for i, x in enumerate(sites)}
    pairs = [(index[a], index[b]) for a, b in edges]
    poly = [0] * (len(pairs) + 1)
    for s in itertools.product(range(q), repeat=len(sites)):
        poly[sum(s[a] == s[b] for a, b in pairs)] += 1
    return poly


def torus(n: int, m: int) -> tuple[list, list]:
    """C_n x C_m with one edge from x to x + e_1 and one to x + e_2, so sides of length 2 have double edges."""
    sites = list(itertools.product(range(n), range(m)))
    edges = [(x, ((x[0] + 1) % n, x[1])) for x in sites] + [(x, (x[0], (x[1] + 1) % m)) for x in sites]
    return sites, edges


@pytest.mark.parametrize("path", sorted((CONTROLS / "good").iterdir()), ids=lambda p: p.name)
def test_good_controls(path: Path) -> None:
    assert verify_potts.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "bad").iterdir()), ids=lambda p: p.name)
def test_bad_controls(path: Path) -> None:
    assert verify_potts.main([str(path)]) == 1


@pytest.mark.parametrize(("q", "n", "m"), [(3, 2, 2), (3, 2, 5), (3, 4, 2), (4, 2, 3), (4, 4, 2), (5, 2, 3), (2, 4, 4)])
def test_torus_polynomials_against_the_definition(q: int, n: int, m: int) -> None:
    assert verify_potts.coefficients(q, m, True, (n,))[n] == brute(q, *torus(n, m))


def test_strip_polynomials_against_the_definition() -> None:
    sites, edges = torus(4, 3)
    path = [e for e in edges if not (e[0][1] == 2 and e[1][1] == 0)]
    assert len(path) == len(edges) - 4
    assert verify_potts.coefficients(2, 3, False, (4,))[4] == brute(2, sites, path)


def test_torus_polynomials_are_symmetric_and_values_agree() -> None:
    poly = verify_potts.coefficients(3, 4, True, (6,))[6]
    assert poly == verify_potts.coefficients(3, 6, True, (4,))[4]
    assert verify_potts.closed_walks(3, 6, True, (4,), None, 7)[4] == poly[0]
    assert verify_potts.closed_walks(3, 6, True, (4,), 1, 7)[4] == sum(c << i for i, c in enumerate(poly))


def test_zero_weight_counts_proper_colourings() -> None:
    assert verify_potts.closed_walks(4, 3, True, (4,), None, 8)[4] == 16488


def test_cells_reject_a_false_inequality_and_accept_a_true_one() -> None:
    a, b = [1, 2, 1], [1, 1]  # (1+w)^2 and 1+w
    assert verify_potts.on_interval([(a, 1)], [(b, 2)], Fraction(99, 100), Fraction(0), "x") > 1
    with pytest.raises(verify_potts.Rejected):
        verify_potts.on_interval([(b, 2)], [(a, 1)], Fraction(101, 100), Fraction(0), "x")
    with pytest.raises(verify_potts.Rejected):  # true at 0 only
        verify_potts.on_interval([([1], 1)], [(b, 1)], Fraction(1), Fraction(0), "x")


def test_every_even_cycle_is_two_choosable() -> None:
    """PROOF_POTTS.md 5.2. All sets of (colour of the first site, colour of the last site) that lists of two of
    four colours can give along a path; two more sites give nothing more, so all even lengths are covered."""
    lists = [frozenset(p) for p in itertools.combinations(range(4), 2)]

    def longer(states: set) -> set:
        return {
            (b, frozenset((x, z) for x, y in reached for z in b if z != y)) for _, reached in states for b in lists
        }

    states = {(a, frozenset((x, x) for x in a)) for a in lists}
    seen: set = set()
    for _ in range(12):
        states = longer(states)  # an even number of sites
        assert all(any(x != y for x, y in reached) for _, reached in states)
        if states == seen:
            return
        seen = states
        states = longer(states)
    raise AssertionError("no fixed point")


def fill_ring(size: int, outside: dict, inside: dict, q: int) -> dict:
    """Colours for the ring of [1,size]^2, by the rule in PROOF_POTTS.md 5.2."""
    top = [(1, y) for y in range(1, size)] + [(x, size) for x in range(1, size)]
    ring = top + [(size + 1 - x, size + 1 - y) for x, y in top]
    fixed = {**outside, **inside}

    def near(x: tuple[int, int]) -> list[tuple[int, int]]:
        return [(x[0] + 1, x[1]), (x[0] - 1, x[1]), (x[0], x[1] + 1), (x[0], x[1] - 1)]

    lists = [sorted(set(range(q)) - {fixed[y] for y in near(x) if y in fixed})[:2] for x in ring]
    assert all(len(a) == 2 for a in lists)
    n = len(ring)
    turn = next((i for i in range(n) if lists[i] != lists[i - 1]), None)
    if turn is None:
        return {x: lists[0][i % 2] for i, x in enumerate(ring)}
    colours = {ring[turn]: next(c for c in lists[turn] if c not in lists[turn - 1])}
    for i in range(turn + 1, turn + n):
        before = colours[ring[(i - 1) % n]]
        colours[ring[i % n]] = next(c for c in lists[i % n] if c != before)
    return colours


@pytest.mark.parametrize("q", [4, 5])
def test_the_ring_can_always_be_filled(q: int) -> None:
    """Any outer colours (also ones with equal neighbours) and any inner colours, improper ones included."""
    rng = random.Random(20261224)
    for trial in range(4000):
        size = 5 + trial % 4
        span = range(1, size + 1)
        palette = range(q) if trial % 3 else rng.sample(range(q), 2)
        outer = [(0, i) for i in span] + [(size + 1, i) for i in span] + [(i, 0) for i in span] + [(i, size + 1) for i in span]
        outside = {x: rng.choice(palette) for x in outer}
        inside = {(x, y): rng.choice(palette) for x in range(2, size) for y in range(2, size)}
        ring = fill_ring(size, outside, inside, q)
        assert len(ring) == 4 * (size - 1)
        everything = {**outside, **inside, **ring}
        for x, y in ring:
            for z in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                assert everything[z] != ring[x, y]


def test_reflection_with_half_weights() -> None:
    """PROOF_POTTS.md 5.3 with cells of 3 x 3 sites (N' = 2), two colours, w = 1/4 (so w^(1/2) = 1/2) and arbitrary
    positive cell weights, in exact fractions: the reflected torus reads the same by rows and by columns, equals
    the definition, and bounds the free box as in (5.4)."""
    q, half = 2, Fraction(1, 2)

    def factor(cell: tuple[tuple[int, ...], ...]) -> int:
        value = 7
        for x in itertools.chain(*cell):
            value = (value * 31 + x + 1) % 101
        return 1 + value

    cells = {}
    for flat in itertools.product(range(q), repeat=9):
        cell = (flat[:3], flat[3:6], flat[6:])
        halves = 0
        for i in range(3):
            for j in range(2):
                halves += (cell[i][j] == cell[i][j + 1]) * (1 if i != 1 else 2)
                halves += (cell[j][i] == cell[j + 1][i]) * (1 if i != 1 else 2)
        cells[cell] = half**halves * factor(cell)

    def strip(length: int, columns: bool, mirrored: bool) -> dict:
        """length 4: rows on C_4; length 5: rows on a path of 5 sites, no cell mirrored."""
        matrix: dict = {}
        states = list(itertools.product(range(q), repeat=length))
        for a, b, c in itertools.product(states, repeat=3):
            product = Fraction(1)
            for j in range(2):
                part = tuple((s[2 * j], s[2 * j + 1], s[(2 * j + 2) % length]) for s in (a, b, c))
                if mirrored and j == 1:
                    part = tuple(row[::-1] for row in part)
                product *= cells[tuple(zip(*part, strict=True)) if columns else part]
            matrix[a, c] = matrix.get((a, c), 0) + product
        return matrix

    by_rows = sum(x * x for x in strip(4, False, True).values())
    by_columns = sum(x * x for x in strip(4, True, True).values())
    assert by_rows == by_columns

    # the 4 x 4 torus from the definition, full weight w on every edge
    total = Fraction(0)
    _, edges = torus(4, 4)
    for flat in itertools.product(range(q), repeat=16):
        s = {(i, j): flat[4 * i + j] for i in range(4) for j in range(4)}
        product = half ** (2 * sum(s[x] == s[y] for x, y in edges))
        for i, j in itertools.product(range(2), repeat=2):
            rows = range(2 * i, 2 * i + 3) if i == 0 else range(4, 1, -1)
            cols = range(2 * j, 2 * j + 3) if j == 0 else range(4, 1, -1)
            product *= factor(tuple(tuple(s[x % 4, y % 4] for y in cols) for x in rows))
        total += product
    assert total == by_rows

    # K = 2, L = 4: the enlarged free sum W' is <1, G^2 1>
    box = strip(5, False, False)
    left: dict = {}
    right: dict = {}
    for (a, c), x in box.items():
        right[a] = right.get(a, 0) + x
        left[c] = left.get(c, 0) + x
    enlarged = sum(left[a] * right[a] for a in left)
    assert 0 < enlarged <= q ** (2 * 4 + 1) * by_rows
