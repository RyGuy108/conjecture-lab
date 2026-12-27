"""Tests for problems/inertia_hermitian_alpha2: the record, the two programs against each other, and the lemma check."""

from __future__ import annotations

import copy
import json
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from problems.inertia_hermitian_alpha2 import search, verify

HERE = Path(__file__).resolve().parent
CONTROLS = HERE / "controls" / "verify"


@pytest.fixture(scope="module")
def record() -> dict:
    return json.loads((HERE / "result.json").read_text())


def small(record: dict, top: int) -> dict:
    return {
        "max_order": top,
        "counts": [row for row in record["counts"] if row[0] <= top],
        "graphs": [g for g in record["graphs"] if len(verify.from_graph6(g["graph"])) <= top],
        "clebsch": record["clebsch"],
        "least_order": [top + 1, 16],
    }


def rejected(record: dict) -> str:
    with pytest.raises(verify.Reject) as error:
        verify.check(record)
    return str(error.value)


def test_verify_accepts_the_record_and_prints_both_claims(capsys: pytest.CaptureFixture[str]) -> None:
    assert verify.main([]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert "CLAIM: every graph with independence number 2 on n vertices has a Hermitian weight matrix with exactly 2 eigenvalues >= 0, for 2 <= n <= 14" in lines
    assert "CLAIM: the least order of a graph with independence number 2 whose inertia bound is attained by no Hermitian weight matrix >= 15" in lines


@pytest.mark.parametrize("path", sorted((CONTROLS / "good").glob("*.json")), ids=lambda p: p.stem)
def test_good_controls_are_accepted(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "bad").glob("*.json")), ids=lambda p: p.stem)
def test_bad_controls_are_rejected(path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert verify.main([str(path)]) == 1
    assert capsys.readouterr().out.startswith("REJECTED")


def test_there_are_controls_of_both_kinds() -> None:
    assert len(list((CONTROLS / "good").glob("*.json"))) >= 2
    assert len(list((CONTROLS / "bad").glob("*.json"))) >= 20


def test_a_small_record_claims_only_its_own_range(record: dict) -> None:
    lines = verify.check(small(record, 8))
    assert any(line.endswith("for 2 <= n <= 8") for line in lines)
    assert any(line.endswith(">= 9") for line in lines)
    assert not any("14" in line for line in lines)


def test_the_full_record_without_one_graph_on_14_vertices_is_rejected(record: dict) -> None:
    doctored = copy.deepcopy(record)
    del doctored["graphs"][-1]
    assert "order 14" in rejected(doctored)
    doctored["counts"][-1][1] -= 1
    assert "order 14: 1274 graphs generated, 1273 recorded" in rejected(doctored)


def test_one_changed_weight_in_a_graph_on_14_vertices_is_rejected(record: dict) -> None:
    doctored = copy.deepcopy(record)
    doctored["graphs"][-1]["w"][0][2] += 500
    assert "not positive definite" in rejected(doctored)


def test_the_two_generators_agree_and_give_the_published_numbers() -> None:
    mine = search.mtf_lists(11)
    theirs = verify.all_lists(11)
    for n in range(2, 12):
        a = {search.canonical(t) for t in mine[n]}
        b = {search.canonical(search.complement(tuple(g))) for g in theirs[n]}
        assert a == b and len(a) == verify.PUBLISHED[n]


def test_maximal_triangle_free_by_definition() -> None:
    rng = random.Random(3)
    for _ in range(300):
        n = rng.randint(2, 7)
        adj = [0] * n
        for i in range(n):
            for j in range(i):
                if rng.random() < 0.4:
                    adj[i] |= 1 << j
                    adj[j] |= 1 << i
        triangle = any(adj[i] >> j & 1 and adj[j] >> k & 1 and adj[i] >> k & 1 for i in range(n) for j in range(n) for k in range(n))
        addable = False
        for i in range(n):
            for j in range(i):
                if not adj[i] >> j & 1 and not any(adj[i] >> k & 1 and adj[j] >> k & 1 for k in range(n)):
                    addable = True
        expected = not triangle and not addable
        assert search.is_mtf(tuple(adj)) == expected
        assert verify.triangle_free_maximal(adj) == expected
        if n >= 2:
            assert verify.alpha_two_and_edge_critical(verify.complement(adj)) == expected


def test_graph6_both_ways() -> None:
    assert search.to_graph6(search.complement((2, 1))) == "A?"
    c5 = tuple((1 << (i + 1) % 5) | (1 << (i - 1) % 5) for i in range(5))
    assert search.to_graph6(c5) == "Dhc"  # the 5-cycle 0-1-2-3-4, as networkx and nauty write it
    rng = random.Random(4)
    for _ in range(100):
        n = rng.randint(2, 16)
        adj = [0] * n
        for i in range(n):
            for j in range(i):
                if rng.random() < 0.5:
                    adj[i] |= 1 << j
                    adj[j] |= 1 << i
        text = search.to_graph6(tuple(adj))
        assert list(search.from_graph6(text)) == adj == verify.from_graph6(text)


def test_positive_definite_agrees_with_eigenvalues() -> None:
    rng = np.random.default_rng(5)
    seen = {True: 0, False: 0}
    for _ in range(200):
        n = int(rng.integers(1, 7))
        m = rng.integers(-3, 4, size=(n, n))
        a = m @ m.T + int(rng.integers(-2, 3)) * np.eye(n, dtype=int)
        expected = bool(np.linalg.eigvalsh(a)[0] > 1e-9)
        if abs(np.linalg.eigvalsh(a)[0]) < 1e-6:
            continue
        rows = [[int(x) for x in row] for row in a]
        assert search.positive_definite(rows) == expected
        assert verify.positive_definite(rows) == expected
        seen[expected] += 1
    assert min(seen.values()) > 20


def test_recorded_matrices_have_two_eigenvalues_at_least_zero_in_floats(record: dict) -> None:
    rng = random.Random(6)
    for item in rng.sample(record["graphs"], 60):
        n = len(search.from_graph6(item["graph"]))
        w = np.zeros((n, n), dtype=complex)
        for i, j, a, b in item["w"]:
            w[i, j] = complex(a, b)
            w[j, i] = complex(a, -b)
        assert int((np.linalg.eigvalsh(w) >= -1e-9).sum()) == 2


def test_both_exact_tests_agree_on_recorded_and_doctored_matrices(record: dict) -> None:
    rng = random.Random(7)
    outcomes = {True: 0, False: 0}
    for item in rng.sample(record["graphs"], 40):
        graph = search.from_graph6(item["graph"])
        for change in (0, 1, 2, 5, 40):
            w = copy.deepcopy(item["w"])
            if change and w:
                w[rng.randrange(len(w))][2] += change
            w = [entry for entry in w if entry[2:] != [0, 0]]
            mine = search.exact_ok(graph, item["z"], w)
            try:
                verify.check_matrix(list(graph), item["z"], w, "test")
                theirs = True
            except verify.Reject:
                theirs = False
            assert mine == theirs
            outcomes[mine] += 1
    assert min(outcomes.values()) > 10


def test_the_search_finds_a_matrix_for_the_5_cycle() -> None:
    c5 = tuple((1 << (i + 1) % 5) | (1 << (i - 1) % 5) for i in range(5))
    found = search.certificate(c5)  # the complement of C_5 is C_5
    assert found is not None
    verify.check_matrix(list(search.complement(c5)), found[0], found[1], "C_5")


def test_the_clebsch_graph_is_the_recorded_one(record: dict) -> None:
    assert list(search.clebsch()) == verify.clebsch()
    assert search.to_graph6(search.clebsch()) == record["clebsch"]
    assert search.is_mtf(search.clebsch())
    minus_a_vertex = tuple((row >> 1) & 0x7FFF for row in search.clebsch()[1:])
    assert search.is_mtf(minus_a_vertex)  # so G_15 is a graph of the kind the lists hold, on 15 vertices
    assert sorted(bin(row).count("1") for row in minus_a_vertex) == [4] * 5 + [5] * 10


def test_the_lemma_check_passes() -> None:
    done = subprocess.run([sys.executable, str(HERE / "check_lemmas.py")], capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout[-2000:]
    assert ", 0 failures" in done.stdout
