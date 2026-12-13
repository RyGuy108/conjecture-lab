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
