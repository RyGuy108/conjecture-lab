"""Tests for problems/a245211_divisor_moments: search and verify agree with the definitions and
OEIS data, the C sieve matches a direct computation, and verify.py accepts the recorded result
and good controls and rejects the bad ones."""

from __future__ import annotations

import json
from pathlib import Path

from problems.a245211_divisor_moments import search, verify

HERE = Path(__file__).parent

# OEIS A245211 and A245212, n = 1..20.
A245211 = [0, 1, 1, 5, 1, 11, 1, 17, 7, 15, 1, 47, 1, 19, 17, 49, 1, 62, 1, 67]
A245212 = [1, 3, 5, 7, 9, 13, 13, 15, 20, 25, 21, 25, 25, 37, 43, 31, 33, 46, 37, 53]


def test_oeis_terms() -> None:
    q1, q2, q3, _ = verify.sieve_check(20)
    tau = [sum(1 for d in range(1, n + 1) if n % d == 0) for n in range(1, 21)]
    a = [sum(d * tau[d - 1] for d in range(1, n) if n % d == 0) for n in range(1, 21)]
    assert a == A245211
    assert [n * tau[n - 1] - a[n - 1] for n in range(1, 21)] == A245212
    assert q1 == [] and q2 == [] and q3 == []  # 21 > 20


def test_closed_form_F() -> None:
    for p in (2, 3, 5, 97):
        for e in range(0, 9):
            assert search.F_pe(p, e) == verify.bigF(p, e)


def test_c_sieve_matches_direct() -> None:
    out = search.run_sieve(1, 3000)
    q1, q2, q3, chk = verify.sieve_check(3000)
    assert f"CHK {chk}" in out and q1 == [21] and "Q1 21" in out
    assert "Q2nonpow2 0" in out and "Q3 0" in out and q2 == [] and q3 == []


def test_tree_matches_verify() -> None:
    tr = search.Tree()
    for T in range(4, 21):
        tr.run_tau(T)
    got = sorted(sorted([p, e] for p, e in c) for c in search.solutions(tr.closures))
    assert got == verify.tree_solutions(20, 64) == [[[3, 1], [7, 1]]]


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    goods = sorted((HERE / "controls/verify/good").glob("*.json"))
    bads = sorted((HERE / "controls/verify/bad").glob("*.json"))
    assert goods and bads
    for f in goods:
        assert verify.main([str(f)]) == 0, f
    for f in bads:
        assert verify.main([str(f)]) != 0, f
    json.loads((HERE / "result.json").read_text())
