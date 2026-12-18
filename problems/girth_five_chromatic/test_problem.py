"""Tests for problems/girth_five_chromatic: verify.py's girth check is sound on small LPS graphs,
its generator set matches the LPS definition, the search agrees with it, and the controls behave."""

from __future__ import annotations

import json
from pathlib import Path

import networkx as nx
import pytest

from problems.girth_five_chromatic import search, verify

HERE = Path(__file__).resolve().parent

# small (p, q) with p, q = 1 mod 4 and (p/q) = 1, so X^{p,q} is a Cayley graph of PSL(2,q)
SMALL = [(5, 29), (13, 17), (17, 13), (13, 29), (29, 13)]


def lps_graph(p: int, q: int) -> nx.Graph:
    gens = [verify.normal(m, q) for m in verify.generators(p, q)]
    ident = verify.normal((1, 0, 0, 1), q)
    g = nx.Graph()
    seen = {ident}
    todo = [ident]
    while todo:
        x = todo.pop()
        for s in gens:
            y = verify.times(x, s, q)
            g.add_edge(x, y)
            if y not in seen:
                seen.add(y)
                todo.append(y)
    return g


@pytest.mark.parametrize("p,q", SMALL)
def test_lps_graph_shape(p: int, q: int) -> None:
    g = lps_graph(p, q)
    assert g.number_of_nodes() == q * (q * q - 1) // 2
    assert all(d == p + 1 for _, d in g.degree())
    assert not nx.is_bipartite(g)


@pytest.mark.parametrize("p,q", SMALL)
def test_girth_check_matches_networkx(p: int, q: int) -> None:
    true_girth = nx.girth(lps_graph(p, q))
    for g in range(3, true_girth + 3):
        found = verify.shortest_cycle_below(p, q, g)
        assert (found is None) == (true_girth >= g)
        if found is not None:
            assert found == true_girth


@pytest.mark.parametrize("p,q", SMALL)
def test_search_full_bfs_agrees(p: int, q: int) -> None:
    n, girth = search.bfs(p, q)
    assert n == q * (q * q - 1) // 2
    assert girth == nx.girth(lps_graph(p, q))


def test_generators_are_lps() -> None:
    for p in (5, 13, 17, 29, 37, 41):
        q = 113 if p != 13 else 101
        mats = verify.generators(p, q)
        assert len(mats) == p + 1
        for a, b, c, d in mats:
            assert (a * d - b * c - p) % q == 0  # determinant p


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "good").glob("*.json")))
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((HERE / "controls" / "verify" / "bad").glob("*.json")))
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_recorded_bounds() -> None:
    ws = json.loads((HERE / "result.json").read_text())["witnesses"]
    assert {(w["g"], w["order"]) for w in ws} == {(6, 721392), (7, 6004380)}
