"""Tests for problems/hypergraph_ramsey_k4e_k5: the search reproduces R(K4^-, K5; 3) >= 14,
the symmetry breaking keeps a member of every isomorphism class at small n, and verify.py
accepts the recorded result and its controls."""

from __future__ import annotations

import itertools
import json
from pathlib import Path

import pytest

from problems.hypergraph_ramsey_k4e_k5 import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify/good").glob("*.json")))
def test_good_controls(path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls/verify/bad").glob("*.json")))
def test_bad_controls(path) -> None:
    assert verify.main([str(path)]) != 0


def test_search_reproduces_n13(tmp_path) -> None:
    out = tmp_path / "w.json"
    assert search.main(["witness13", str(out)]) == 0
    assert verify.main([str(out)]) == 0


def good(n: int, red: set) -> bool:
    for q in itertools.combinations(range(n), 4):
        if sum(t in red for t in itertools.combinations(q, 3)) >= 3:
            return False
    return all(any(t in red for t in itertools.combinations(f, 3))
               for f in itertools.combinations(range(n), 5))


def has_blue_k4(n: int, red: set) -> bool:
    return any(not any(t in red for t in itertools.combinations(q, 3))
               for q in itertools.combinations(range(n), 4))


@pytest.mark.parametrize("mode", ["all", "k4fix"])
def test_symmetry_breaking_keeps_every_class_n6(mode) -> None:
    """At n = 6, every orbit (under S_6) of good colourings (with an all-blue 4-set, for
    k4fix) contains a model of the symmetry-breaking CNF, and every such model is good.
    Orbits are found by union-find over the action of all transpositions on bitmasks."""
    from pysat.solvers import Solver
    n = 6
    triples = list(itertools.combinations(range(n), 3))
    var = {t: i + 1 for i, t in enumerate(triples)}
    bit = {t: 1 << i for i, t in enumerate(triples)}

    def mask(m) -> int:
        return sum(bit[t] for t in triples if m[var[t] - 1] > 0)

    def image(x: int, p: list[int]) -> int:
        return sum(bit[tuple(sorted(p[v] for v in t))] for t in triples if x & bit[t])

    with Solver(name="cadical195", bootstrap_with=search.base_clauses(n, var)) as s:
        goods = {mask(m) for m in s.enum_models()}
    assert all(good(n, {t for t in triples if x & bit[t]}) for x in goods)
    parent = {x: x for x in goods}

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, j in itertools.combinations(range(n), 2):
        p = search.transposition(n, i, j)
        for x in goods:
            y = image(x, p)
            assert y in goods
            parent[find(x)] = find(y)
    orbits = {find(x) for x in goods
              if mode == "all" or has_blue_k4(n, {t for t in triples if x & bit[t]})}
    _, _, nv, cls = search.full_cnf(n, mode)
    hit = set()
    with Solver(name="cadical195", bootstrap_with=cls) as s:
        while s.solve():  # enumerate projections onto the triple variables only
            m = s.get_model()
            x = mask(m)
            assert x in goods
            hit.add(find(x))
            s.add_clause([-m[var[t] - 1] for t in triples])
    assert hit == orbits and len(orbits) > 1


def test_r_k4minus_k4_is_8() -> None:
    """R(K4^-, K4; 3) = 8 (used by k4fix): 4-sets with 1 or 2 red triples only is possible
    on 7 points but not on 8."""
    from pysat.solvers import Solver
    for n, expect in ((7, True), (8, False)):
        triples = list(itertools.combinations(range(n), 3))
        var = {t: i + 1 for i, t in enumerate(triples)}
        cls = []
        for q in itertools.combinations(range(n), 4):
            ts = [var[t] for t in itertools.combinations(q, 3)]
            cls += [[-a, -b, -c] for a, b, c in itertools.combinations(ts, 3)]
            cls.append(ts)
        with Solver(name="cadical195", bootstrap_with=cls) as s:
            assert s.solve() is expect


def test_result_json_has_no_floats() -> None:
    json.loads((HERE / "result.json").read_text(), parse_float=verify.no_floats)
