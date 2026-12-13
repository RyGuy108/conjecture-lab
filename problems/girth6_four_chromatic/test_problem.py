"""Tests for problems/girth6_four_chromatic: verify.py's girth and LRAT checks are sound on
small cases, agree with the search's CNF and solver, and accept/reject the controls."""

from __future__ import annotations

import itertools
import json
import shutil
import subprocess
from pathlib import Path

import networkx as nx
import pytest

from problems.girth6_four_chromatic import search, verify

HERE = Path(__file__).resolve().parent


def adjacency(n: int, edges) -> list[list[int]]:
    adj: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


@pytest.mark.parametrize(
    "graph",
    [nx.cycle_graph(k) for k in range(3, 10)]
    + [nx.petersen_graph(), nx.heawood_graph(), nx.dodecahedral_graph(), nx.tutte_graph(),
       nx.complete_bipartite_graph(3, 3), nx.LCF_graph(24, [12, 7, -7], 8)]
    + [nx.random_regular_graph(3, 20, seed=s) for s in range(20)],
)
def test_girth_check_matches_networkx(graph: nx.Graph) -> None:
    g = nx.convert_node_labels_to_integers(graph)
    assert verify.girth_at_least_6(g.number_of_nodes(), adjacency(g.number_of_nodes(), g.edges())) == (
        nx.girth(g) >= 6
    )


def brute_three_colourable(n: int, edges) -> bool:
    return any(all(c[u] != c[v] for u, v in edges) for c in itertools.product(range(3), repeat=n))


@pytest.mark.parametrize(
    "graph",
    [nx.complete_graph(4), nx.wheel_graph(6), nx.mycielski_graph(4), nx.cycle_graph(7),
     nx.petersen_graph()],
)
def test_lrat_round_trip(graph: nx.Graph, tmp_path: Path) -> None:
    """search.solve_with_lrat's proof is accepted by verify.check_lrat exactly for the
    non-3-colourable graphs (K4, the 5-wheel, the Grötzsch graph); for the others the
    solver finds a colouring."""
    g = nx.convert_node_labels_to_integers(graph)
    n, edges = g.number_of_nodes(), sorted((min(e), max(e)) for e in g.edges())
    cnf = search.canonical_cnf(n, edges)
    proof = tmp_path / "p.lrat"
    sat = search.solve_with_lrat(cnf, proof)
    if n <= 11:
        assert sat == brute_three_colourable(n, edges)
    if not sat:
        assert verify.check_lrat(cnf, proof.read_text()) is None
        # a single corrupted hint must be caught
        lines = proof.read_text().splitlines()
        bad = [ln for ln in lines if " d " not in ln]
        tok = bad[-1].split()
        tok[-2] = "1"  # replace the last hint with clause 1 (a 3-literal clause)
        bad[-1] = " ".join(tok)
        assert verify.check_lrat(cnf, "\n".join(bad) + "\n") is not None


def test_recorded_result_and_controls() -> None:
    assert verify.main([]) == 0
    base = HERE / "controls" / "verify"
    good = sorted((base / "good").glob("*.json"))
    bad = sorted((base / "bad").glob("*.json"))
    assert good and bad
    for p in good:
        assert verify.main([str(p)]) == 0, p
    for p in bad:
        assert verify.main([str(p)]) != 0, p


def test_recorded_graph_independently() -> None:
    rec = json.loads(verify.RECORDED.read_text())
    g = nx.Graph([tuple(e) for e in rec["edges"]])
    assert g.number_of_nodes() == rec["n"] and nx.girth(g) >= 6


@pytest.mark.skipif(shutil.which("gcc") is None, reason="gcc not available")
def test_sampler_runs(tmp_path: Path) -> None:
    exe = tmp_path / "sampler"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "sampler.c")], check=True)
    out = subprocess.run([str(exe), "7", "9", "5", "200", "1", "2000"], capture_output=True,
                         text=True, check=True).stdout
    stat = [ln for ln in out.splitlines() if ln.startswith("STAT")]
    assert len(stat) == 1 and "samples=200" in stat[0]
    for ln in out.splitlines():
        if ln.startswith("HARD"):
            t = list(map(int, ln.split()[2:]))
            n, edges = t[0], list(zip(t[2::2], t[3::2]))
            g = nx.Graph(edges)
            assert nx.girth(g) >= 6 and n == 63
    # every sampled graph has girth >= 6: check a few with a tiny node limit so all print
    out = subprocess.run([str(exe), "3", "21", "5", "20", "2", "0"], capture_output=True,
                         text=True, check=True).stdout
    hard = [ln for ln in out.splitlines() if ln.startswith("HARD")]
    assert len(hard) == 20
    for ln in hard:
        t = list(map(int, ln.split()[2:]))
        g = nx.Graph(list(zip(t[2::2], t[3::2])))
        assert nx.girth(g) >= 6
        assert len(t[2:]) // 2 == t[1]
