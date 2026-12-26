"""Tests for problems/isolation_packing_two_trees: verify.py accepts the record, search.py rebuilds its example
graphs and finds fresh certificates that verify.py accepts, census.py agrees with verify.py on random graphs, and the two programs
behind RATIO.md give the same counts."""

from __future__ import annotations

import json
import random
import re
import shutil
import subprocess
from itertools import combinations

import pytest

from problems.isolation_packing_two_trees import (
    census,
    search,
    second_checker,
    verify,
    verify_ratio,
)


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_examples_in_the_record_are_the_ones_search_builds() -> None:
    record = json.loads(search.RESULT.read_text(encoding="utf-8"))
    assert record["three_tree"] == search.from_graph6(search.THREE_TREE)
    assert record["outerplanar_double"] == search.from_expression(search.OUTERPLANAR)
    assert record["large_mop"] == search.LARGE_MOP


def test_second_checker() -> None:
    """The program of another author accepts the record and the tables in PROOF.md, and refuses changed lists."""
    assert second_checker.main([]) == 0
    bad = search.HERE / "controls" / "verify" / "bad"
    for name in (
        "a_profile_missing",
        "a_one_cost_entry_lower_by_one",
        "a_final_inequality_fails",
        "b_one_cost_entry_lower_by_one",
        "c_all_marked_linked",
    ):
        assert second_checker.main([str(bad / f"{name}.json")]) == 1, name


def test_gomez_gutierrez_graph() -> None:
    """RESULT.md: two 4-cycles x1 y1 x2 y2 and x3 y3 x4 y4 joined by x2 y3 have gamma = 3, not 2 rho = 4."""
    edges = [(x + d, y + d) for d in (0, 4) for x in (0, 1) for y in (2, 3)] + [(1, 6)]
    assert verify.parameters(8, edges)[1:] == (2, 3) == census.values(8, edges)[1:]


@pytest.mark.skipif(shutil.which("g++") is None, reason="needs g++")
def test_fresh_certificates_pass() -> None:
    lists = search.certificates({"a": (2, 1, 5), "b": (2, 1, 5)})
    assert verify.certificate_a(lists["a"]) == len(lists["a"])
    assert verify.certificate_b(lists["b"]) == len(lists["b"])


def test_census_and_verify_agree_on_random_graphs() -> None:
    rng = random.Random(3)
    for _ in range(150):
        n = rng.randint(2, 8)
        edges = [e for e in combinations(range(n), 2) if rng.random() < rng.choice([0.2, 0.35, 0.6])]
        order, back = census.decode(census.encode(n, edges))
        assert (order, sorted(back)) == (n, edges)
        assert census.values(n, edges) == verify.parameters(n, edges), (n, edges)


def test_parameters_of_known_graphs() -> None:
    path = [(i, i + 1) for i in range(5)]
    assert verify.parameters(6, path) == (2, 2, 2)  # P6: no vertex covers both end edges
    petersen = [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    assert verify.parameters(10, petersen) == (3, 1, 3)
    assert verify.parameters(3, []) == (0, 3, 3)


def test_check_lemmas_from_the_definitions() -> None:
    """PROOF.md: both sides of the lemmas and displayed formulas on small cases, and 20 wrong statements that must be noticed."""
    from problems.isolation_packing_two_trees import check_lemmas

    assert check_lemmas.main([]) == 0
    assert check_lemmas.main(["--self-test"]) == 0


def test_ratio_record() -> None:
    assert verify_ratio.main([]) == 0


@pytest.mark.skipif(shutil.which("g++") is None, reason="needs g++")
def test_ratio_two_programs_agree(tmp_path) -> None:
    """ratio_census.cpp (every MOP, from the definitions) and the tables of verify_ratio.py count the same, to order 15."""
    exe = tmp_path / "ratio_census"
    subprocess.run(["g++", "-O2", "-o", exe, search.HERE / "ratio_census.cpp"], check=True)
    lines = subprocess.run([exe, "15"], capture_output=True, text=True, check=True).stdout.splitlines()
    seen = {}
    for line in lines:
        if line.startswith("n="):
            pairs = re.findall(r"\((\d+),(\d+)\):\d+=(\d+)", line)
            seen[int(line[2:].split()[0])] = {(int(r), int(g)): int(i) for r, g, i in pairs}
    assert seen == {n: dict(table) for n, table in verify_ratio.count(15).items()}


@pytest.mark.skipif(shutil.which("g++") is None, reason="needs g++")
def test_ratio_all_triangulations_agree(tmp_path) -> None:
    """all_triangulations.cpp (every labelled triangulation, one by one) counts the same as the tables of verify_ratio.py, to order 13."""
    exe, hits = tmp_path / "all_triangulations", tmp_path / "hits.txt"
    subprocess.run(["g++", "-O2", "-std=c++17", "-o", exe, search.HERE / "all_triangulations.cpp"], check=True)
    for n, table in verify_ratio.count(13).items():
        out = subprocess.run([exe, str(n), hits], capture_output=True, text=True, check=True).stdout
        seen = {(int(r), int(g)): int(i) for r, g, i in re.findall(r"\((\d+),(\d+)\)=(\d+)", out)}
        assert seen == dict(table), n
        assert f"total={sum(seen.values())} " in out and len(hits.read_text().splitlines()) == (2 if n == 6 else 0)


def test_ratio_family_with_the_other_checker() -> None:
    """RATIO.md, section 1: the family for k = 2, 3 has the values that verify.py finds."""
    for k in (2, 3):
        names, edges, _, _ = verify_ratio.family(k)
        number = {v: i for i, v in enumerate(names)}
        for u, v in edges:
            number.setdefault(u, len(number))
            number.setdefault(v, len(number))
        plain = [(number[u], number[v]) for u, v in edges]
        assert len(number) == 7 * k - 4 and verify.is_mop(len(number), plain)
        assert verify.parameters(len(number), plain)[1:] == (k, 2 * k - 1)


def test_lean_graph_is_the_graph_of_ratio_md() -> None:
    """The graph `family m` of the frozen Lean challenge, as lean_export.lean printed it, is G_k of RATIO.md, section 1,
    with k = m + 1: the same edges as verify_ratio.family builds, and, from the definitions, the values that the
    Lean theorems state. Blocks are counted from 0 in Lean and from 1 in RATIO.md."""
    lines = dict(
        line.split(" ", 1)
        for line in verify_ratio.RECORDED.with_name("lean_family_edges.txt").read_text(encoding="utf-8").splitlines()
    )

    def renamed(name: str) -> str:
        return name if name in "byz" or name[0] == "c" else name[0] + str(int(name[1:]) + 1)

    for m in (1, 2, 3, 4):
        k = m + 1
        lean = {frozenset(map(renamed, pair.split())) for pair in lines[f"M{m}"].split(",")}
        names, edges, _, _ = verify_ratio.family(k)
        assert all(len(e) == 2 for e in lean) and lean == {frozenset(e) for e in edges}
        assert len(names) == 7 * k - 4 and len(lean) == 2 * len(names) - 3
        if k > 3:
            continue
        closed = {v: {v} for v in names}
        for u, v in map(tuple, lean):
            closed[u].add(v)
            closed[v].add(u)
        gamma = next(
            size
            for size in range(1, len(names) + 1)
            if any(all(closed[v] & set(d) for v in names) for d in combinations(names, size))
        )
        rho = max(
            size
            for size in range(1, k + 2)
            if any(all(not closed[a] & closed[b] for a, b in combinations(s, 2)) for s in combinations(names, size))
        )
        assert (gamma, rho) == (2 * k - 1, k)
