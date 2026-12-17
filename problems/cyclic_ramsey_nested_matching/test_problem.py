"""Tests for problems/cyclic_ramsey_nested_matching: search.py's CNF and verify.py agree."""

from __future__ import annotations

import itertools
import json

import pytest

from problems.cyclic_ramsey_nested_matching import search, verify


def brute_has_red_nm(n, k, red):
    """Literal definition: some 2k-subset and rotation give x_1<..<x_k<y_k<..<y_1, all red."""
    for s in itertools.combinations(range(n), 2 * k):
        for r in range(2 * k):
            v = s[r:] + s[:r]
            if all(red[v[i]][v[2 * k - 1 - i]] for i in range(k)):
                return True
    return False


def brute_has_blue(n, kind, l, red):
    for s in itertools.combinations(range(n), l):
        if kind == "K":
            if all(not red[a][b] for a, b in itertools.combinations(s, 2)):
                return True
        else:
            for r in range(l):
                v = s[r:] + s[:r]
                if all(not red[v[j]][v[j + 1]] for j in range(l - 1)):
                    return True
    return False


@pytest.mark.parametrize("kind,k,l,n", [("K", 2, 3, 6), ("MP", 2, 3, 6), ("K", 3, 3, 7), ("MP", 3, 4, 7)])
def test_verify_checks_match_definition(kind, k, l, n):
    """On random colourings, verify.py's DP/clique checks agree with the literal definition."""
    import random

    rng = random.Random(n * 100 + k * 10 + l)
    for _ in range(300):
        red = [[False] * n for _ in range(n)]
        for a, b in itertools.combinations(range(n), 2):
            red[a][b] = red[b][a] = rng.random() < 0.5
        assert (verify.max_nested_red(red) >= k) == brute_has_red_nm(n, k, red)
        if kind == "K":
            assert verify.has_blue_clique(red, l) == brute_has_blue(n, kind, l, red)
        else:
            assert (verify.longest_cyclic_blue_path(red) >= l) == brute_has_blue(n, kind, l, red)


@pytest.mark.parametrize("sb", ["none", "lex"])
@pytest.mark.parametrize("kind,k,l,n", [("K", 3, 3, 9), ("MP", 3, 4, 10), ("K", 2, 4, 8)])
def test_cnf_rebuilt_identically(kind, k, l, n, sb):
    idx = search.edge_index(n)
    text = "".join(" ".join(map(str, c)) + " 0\n" for c in search.build(n, k, kind, l, sb))
    m = text.count("\n")
    import hashlib

    h = hashlib.sha256(f"p cnf {search.nvars(n, sb)} {m}\n{text}".encode()).hexdigest()
    assert verify.cnf_digest(kind, k, l, n, sb) == (m, h)
    assert idx


@pytest.mark.parametrize("kind,k,l,n,expect", [("K", 3, 3, 8, True), ("K", 3, 3, 9, False),
                                                ("MP", 3, 4, 9, True), ("MP", 3, 4, 10, False)])
def test_search_reproduces_published_values(kind, k, l, n, expect, tmp_path):
    """R_cyc(NM_6, K_3) = 9 and R_cyc(NM_6, MP_4) = 10 (arXiv:2604.16188, Tables 28 and 20)."""
    out = tmp_path / "c.json"
    assert search.solve_sat(n, k, kind, l, out) == expect
    if expect:
        rec = json.loads(out.read_text())
        assert verify.check_colouring(rec) is None


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


@pytest.mark.parametrize("sb", ["none", "lex"])
@pytest.mark.parametrize("k,l,n", [(3, 3, 9), (2, 4, 8), (1, 3, 5), (4, 3, 11), (3, 4, 12)])
def test_dp_cnf_rebuilt_identically(k, l, n, sb):
    """search_dp.py and verify.py's own dp builder give the same DIMACS text."""
    import hashlib

    from problems.cyclic_ramsey_nested_matching import search_dp

    text = "".join(" ".join(map(str, c)) + " 0\n" for c in search_dp.build(n, k, l, sb))
    m = text.count("\n")
    h = hashlib.sha256(f"p cnf {search_dp.nvars(n, k, sb)} {m}\n{text}".encode()).hexdigest()
    assert verify.dp_digest(k, l, n, sb) == (m, h)


@pytest.mark.parametrize("k,l", [(2, 3), (3, 3), (2, 4), (4, 3)])
def test_dp_cnf_satisfiable_iff_good(k, l):
    """With the edge variables fixed, the dp CNF on kl - 1 vertices is satisfiable iff the
    colouring is good: the residue colouring, each single-edge flip of it, and random ones."""
    import random

    from pysat.solvers import Solver

    from problems.cyclic_ramsey_nested_matching import search_dp

    n = k * l - 1
    cons = {"name": "residue", "red_residues": [0, -1], "n_offset": -1,
            "k_range": [k, k], "l_range": [l, l]}
    base = verify.parse_colouring(list(verify.construction_members(cons))[0][2])
    pairs = list(itertools.combinations(range(n), 2))
    tests = []
    for flip in [None] + pairs:
        red = [row[:] for row in base]
        if flip is not None:
            a, b = flip
            red[a][b] = red[b][a] = not red[a][b]
        tests.append(red)
    rng = random.Random(10 * k + l)
    for _ in range(100):
        p = rng.random()
        red = [[False] * n for _ in range(n)]
        for a, b in pairs:
            red[a][b] = red[b][a] = rng.random() < p
        tests.append(red)
    idx = search.edge_index(n)
    seen = set()
    with Solver(name="cadical195", bootstrap_with=list(search_dp.build(n, k, l))) as s:
        for red in tests:
            good = not brute_has_red_nm(n, k, red) and not brute_has_blue(n, "K", l, red)
            seen.add(good)
            ass = [idx[(a, b)] if red[a][b] else -idx[(a, b)] for a, b in pairs]
            assert s.solve(assumptions=ass) == good
    assert seen == {True, False}


@pytest.mark.parametrize("k,l", [(1, 2), (2, 2), (2, 3), (3, 2), (2, 4), (3, 3), (4, 2)])
def test_residue_construction_by_definition(k, l):
    """The residue colouring of K_(kl-1) has no red NM_2k and no blue K_l (literal check)."""
    cons = {"name": "residue", "red_residues": [0, -1], "n_offset": -1,
            "k_range": [k, k], "l_range": [l, l]}
    [(_, _, col)] = list(verify.construction_members(cons))
    red = verify.parse_colouring(col)
    n = col["n"]
    assert red is not None and n == k * l - 1
    assert not brute_has_red_nm(n, k, red)
    assert not brute_has_blue(n, "K", l, red)
    # and on kl vertices the same rule is not even symmetric (so the offset -1 matters)
    if l >= 3:
        cons["n_offset"] = 0
        [(_, _, col0)] = list(verify.construction_members(cons))
        assert verify.parse_colouring(col0) is None


def test_controls() -> None:
    from pathlib import Path

    d = Path(verify.__file__).parent / "controls" / "verify"
    for f in sorted((d / "good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((d / "bad").glob("*.json")):
        assert verify.main([str(f)]) == 1, f
