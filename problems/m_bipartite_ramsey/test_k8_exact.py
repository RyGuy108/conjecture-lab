"""Tests for verify_k8_exact.py: the bad controls, and that each step finds what it should.

The full search (about 4 CPU-minutes) is run by `conjecture-lab check` on the record and is not repeated here."""

from __future__ import annotations

import json
import random
from functools import cache
from itertools import combinations, permutations
from pathlib import Path

import pytest
from pysat.card import CardEnc
from pysat.solvers import Cadical153

from problems.m_bipartite_ramsey import verify_k8_exact as k8

HERE = Path(__file__).parent
CONTROLS = HERE.joinpath("controls", "verify_k8_exact")
# Good colourings of K_{8,51}, as the red rows of each column (bit a = row a), from anneal.c.
GOOD_51 = json.loads(HERE.joinpath("k8_51_samples.json").read_text())


@cache
def seven_point_classes():
    return k8.systems(51)


@pytest.mark.parametrize("path", sorted(CONTROLS.joinpath("bad").iterdir()), ids=lambda p: p.name)
def test_bad_controls_rejected(path):
    assert k8.main([str(path)]) == 1


def test_good_control_is_the_record():
    assert json.loads(CONTROLS.joinpath("good", "record.json").read_text()) == json.loads(k8.RECORDED.read_text())


def is_good(sets):
    return all(sum(1 for r in sets if set(t) <= r) <= 2 for t in k8.TRIPLES) and all(
        sum(1 for r in sets if r <= set(p)) <= 3 for p in k8.QUADS
    )


def one_move(sets):
    """Step 1 of the docstring: one move (E), (S) or (L) on the first set whose size is not 3 or 4."""
    r = next((r for r in sets if len(r) not in (3, 4)), None)
    if r is None:
        return None
    rest = list(sets)
    rest.remove(r)
    small = len(r) <= 2
    for other in rest:
        low, high = (r, other) if small else (other, r)
        if low < high and len(high) >= len(low) + 2:
            i = min(high - low)
            rest.remove(other)
            return rest + [low | {i}, high - {i}]
    if small:
        new = next(frozenset(t) for t in k8.TRIPLES if r < set(t) and sum(1 for s in sets if set(t) <= s) <= 1)
    else:
        new = frozenset(sorted(r)[:4])
    return rest + [new]


def normal(sets):
    value = sum((2 * len(r) - 7) ** 2 for r in sets)
    while (moved := one_move(sets)) is not None:
        assert is_good(moved) and len(moved) == len(sets)
        smaller = sum((2 * len(r) - 7) ** 2 for r in moved)
        assert smaller < value
        sets, value = moved, smaller
    return sets


def test_step_1_on_random_good_colourings():
    rng = random.Random(1)
    moves = 0
    for _ in range(150):
        sets = []
        for _ in range(60):
            r = frozenset(v for v in range(8) if rng.randrange(8) < rng.choice((1, 2, 4, 6, 7)))
            if is_good(sets + [r]):
                sets.append(r)
        moves += any(len(r) not in (3, 4) for r in sets)
        normal(sets)
    assert moves > 100


def triple_system(sets):
    x = {}
    for r in sets:
        if len(r) == 3:
            x[tuple(sorted(r))] = x.get(tuple(sorted(r)), 0) + 1
    return x


def without_least_point(x, k):
    """x with a point of least degree renamed k-1, and the rest of it without that point."""
    v = min(range(k), key=lambda p: sum(m for t, m in x.items() if p in t))
    name = {a: k - 1 if a == v else a - (a > v) for a in range(k)}
    x = {tuple(sorted(name[a] for a in t)): m for t, m in x.items()}
    return x, {t: m for t, m in x.items() if k - 1 not in t}


@pytest.mark.parametrize("masks", GOOD_51)
def test_no_step_loses_a_known_colouring_of_k8_51(masks, monkeypatch):
    """Follow a known good colouring of K_{8,51} through the search for n = 51: every restriction is in
    the lists, the last step reaches its triple system, and step 5 accepts it. This test found a real
    mistake (waste counted twice in `cover`) in the first version of the script."""
    sets = [frozenset(v for v in range(8) if z >> v & 1) for z in masks]
    assert len(sets) == 51 and is_good(sets)
    x8, x7 = without_least_point(triple_system(normal(sets)), 8)
    whole = [x8.get(t, 0) for t in k8.TRIPLES]
    assert k8.has_quads(whole, 51)
    counts, level = seven_point_classes()
    assert counts == [3, 20, 195, 25402]
    assert k8.canon(tuple(sorted(x7.items())), 7) in set(level)
    monkeypatch.setattr(k8, "has_quads", lambda x, n: x == whole)
    assert k8.last_point(tuple(sorted(x7.items())), 51)[1] == whole


def test_canon_is_a_class_function():
    rng = random.Random(2)
    for x in rng.sample(seven_point_classes()[1], 40):
        p = rng.sample(range(7), 7)
        copy = tuple(sorted((tuple(sorted(p[a] for a in t)), m) for t, m in x))
        assert k8.canon(copy, 7) == k8.canon(x, 7) == x


def test_classes_on_5_points_by_brute_force():
    """All multigraphs on 5 points with at least 6 edges and at most 3 on every 4 points, all renamings tried."""
    triples = list(combinations(range(5), 3))
    seen = set()

    def rec(i, ms):
        if i == len(triples):
            if sum(ms) >= 6:
                x = dict(zip(triples, ms))
                seen.add(min(tuple(x[tuple(sorted(p[a] for a in t))] for t in triples) for p in permutations(range(5))))
            return
        for m in range(4):
            new = ms + [m]
            if all(sum(z for t, z in zip(triples, new) if v not in t) <= 3 for v in range(5)):
                rec(i + 1, new)

    rec(0, [])
    assert len(seen) == 20


def by_solver(x, n):
    """has_quads from the definition, by a SAT solver: two copies of each 4-set."""
    top = 140
    clauses = []
    var = [(2 * q + 1, 2 * q + 2) for q in range(70)]
    for q, ts in enumerate(k8.INSIDE):
        room = 3 - sum(x[t] for t in ts)
        clauses += [[-v] for v in var[q][max(room, 0):]]
    groups = [([v for q in k8.AROUND[t] for v in var[q]], 2 - x[t]) for t in range(56)]
    for lits, cap in groups:
        c = CardEnc.atmost(lits, cap, top_id=top)
        clauses += c.clauses
        top = max(top, c.nv)
    clauses += CardEnc.atleast([v for pair in var for v in pair], n - sum(x), top_id=top).clauses
    with Cadical153(bootstrap_with=clauses) as solver:
        return solver.solve()


def test_step_5_against_a_sat_solver():
    rng = random.Random(3)
    answers = []
    for trial in range(20):
        x = [0] * 56
        for t in rng.sample(range(56), 56):
            if sum(x) < 16 + trial and all(sum(x[u] for u in k8.INSIDE[q]) < 3 for q in k8.AROUND[t]):
                x[t] += 1
        most = (112 - sum(x)) // 4  # no more 4-sets fit
        for more in (most - 4, most - 3, most - 2):
            mine = k8.has_quads(x, sum(x) + more)
            assert mine == by_solver(x, sum(x) + more)
            answers.append(mine)
    assert min(answers.count(True), answers.count(False)) >= 5
