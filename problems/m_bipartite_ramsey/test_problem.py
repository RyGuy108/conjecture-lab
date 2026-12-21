"""Tests for problems/m_bipartite_ramsey: the CNF encodings and both verify scripts."""

from __future__ import annotations

import itertools
import json
from pathlib import Path

import pytest

from problems.m_bipartite_ramsey import search, verify, verify_unsat

HERE = Path(__file__).parent


def good(mat: list[list[int]], s: int, t: int) -> bool:
    m, n = len(mat), len(mat[0])
    for k, col in ((s, 1), (t, 0)):
        for R in itertools.combinations(range(m), k):
            cnt = sum(all(mat[a][b] == col for a in R) for b in range(n))
            if cnt >= k:
                return False
    return True


def double_lex(mat: list[list[int]]) -> list[list[int]]:
    for _ in range(1000):
        new = sorted(mat)
        cols = sorted(zip(*new))
        new = [list(r) for r in zip(*cols)]
        if new == mat:
            return mat
        mat = new
    raise AssertionError("did not converge")


def full_assignment(mat, s, t, enc):
    """Extend a doubly-lex good colouring to all CNF variables, following the spec."""
    m, n = len(mat), len(mat[0])
    val = {a * n + b + 1: bool(mat[a][b]) for a in range(m) for b in range(n)}
    top = [m * n]

    def fresh(v):
        top[0] += 1
        val[top[0]] = v
        return top[0]

    for k, colour, e in ((s, 1, enc[0]), (t, 0, enc[1])):
        if k > m or k > n or e != "c":
            continue
        for R in itertools.combinations(range(m), k):
            ys = [all(mat[a][b] == colour for a in R) for b in range(n)]
            for y in ys:
                fresh(y)
            if n > k - 1:
                for i in range(n - 1):
                    for j in range(k - 1):
                        fresh(sum(ys[: i + 1]) >= j + 1)

    def lexvars(u, v):
        for i in range(len(u) - 1):
            fresh(u[: i + 1] == v[: i + 1])

    for a in range(m - 1):
        lexvars(mat[a], mat[a + 1])
    cols = [list(c) for c in zip(*mat)]
    for b in range(n - 1):
        lexvars(cols[b], cols[b + 1])
    return val


@pytest.mark.parametrize("m,n,s,t,enc", [
    (3, 4, 2, 2, "dd"), (3, 4, 2, 2, "cc"), (4, 3, 2, 2, "dc"), (3, 5, 2, 3, "dc"),
    (4, 4, 2, 3, "cd"), (3, 4, 3, 2, "cc")])
def test_every_good_colouring_satisfies_cnf(m, n, s, t, enc):
    nv, cl = search.build(m, n, s, t, enc)
    nv2, nc2, text = verify_unsat.dimacs(m, n, s, t, enc)
    assert (nv, len(cl)) == (nv2, nc2) and search.dimacs(nv, cl) == text
    found = 0
    for bits in itertools.product((0, 1), repeat=m * n):
        mat = [list(bits[a * n:(a + 1) * n]) for a in range(m)]
        if not good(mat, s, t):
            continue
        found += 1
        val = full_assignment(double_lex(mat), s, t, enc)
        assert len(val) == nv
        for c in cl:
            assert any(val[abs(z)] == (z > 0) for z in c), c
    assert found > 0


def test_bad_colouring_falsifies_direct_cnf():
    # all red K_{2,2}: with direct encoding the copy clause is violated
    nv, cl = search.build(2, 2, 2, 2, "dd")
    val = {1: True, 2: True, 3: True, 4: True}
    assert any(all(abs(z) in val and val[abs(z)] != (z > 0) for z in c) for c in cl)


def test_verify_accepts_recorded_result():
    assert verify.main([]) == 0


def test_verify_unsat_accepts_recorded():
    assert verify_unsat.main([]) == 0


@pytest.mark.parametrize("stem", ["verify", "verify_unsat"])
def test_controls(stem):
    mod = {"verify": verify, "verify_unsat": verify_unsat}[stem]
    good_dir, bad_dir = HERE / "controls" / stem / "good", HERE / "controls" / stem / "bad"
    goods, bads = sorted(good_dir.glob("*.json")), sorted(bad_dir.glob("*.json"))
    assert goods and bads
    for p in goods:
        assert mod.main([str(p)]) == 0, p
    for p in bads:
        assert mod.main([str(p)]) != 0, p


def test_recorded_values_nonincreasing_in_m():
    data = json.loads((HERE / "result.json").read_text())
    rows: dict[tuple[int, int], dict[int, int]] = {}
    for v in data["values"]:
        rows.setdefault((v["s"], v["t"]), {})[v["m"]] = v["value"]
    for row in rows.values():
        ms = sorted(row)
        for a, b in zip(ms, ms[1:]):
            assert row[a] >= row[b]
