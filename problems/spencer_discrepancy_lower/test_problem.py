"""Tests for problems/spencer_discrepancy_lower: verify.py accepts the recorded reproduction and
its good controls and rejects the bad ones; the C evaluator agrees with verify.py; the tabu
search re-finds small known values."""

from __future__ import annotations

import random
from pathlib import Path

from problems.spencer_discrepancy_lower import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    good = sorted((HERE / "controls/verify/good").glob("*.json"))
    bad = sorted((HERE / "controls/verify/bad").glob("*.json"))
    assert good and bad
    for f in good:
        assert verify.main([str(f)]) == 0, f
    for f in bad:
        assert verify.main([str(f)]) != 0, f


def brute(rows: list[list[int]]) -> int:
    n = len(rows)
    best = None
    for mask in range(1 << n):
        x = [-1 if (mask >> j) & 1 else 1 for j in range(n)]
        m = max(abs(sum(a * b for a, b in zip(r, x))) for r in rows)
        best = m if best is None else min(best, m)
    return best


def test_evaluators_agree() -> None:
    exe = search.build()
    rng = random.Random(3)
    for _ in range(40):
        n = rng.randint(1, 8)
        q = rng.choice([1, 2])
        rows = [[rng.randint(-q, q) for _ in range(n)] for _ in range(n)]
        b = brute(rows)
        assert verify.disc_numerator(rows) == b
        assert search.evaluate(exe, rows) == b


def test_tabu_refinds_small_records() -> None:
    exe = search.build()
    # 4/sqrt 6 and 5/3 (page 10c). The tight n = 8 case is found by annealing (good control
    # anneal8.json) but not reliably by this tabu search, so it is not tested here.
    for n, t in ((6, 4), (9, 5)):
        rows, best = search.tabu(exe, n, 1, t, seconds=60, steps=200000, restarts=20)
        assert rows is not None and best == 0
        assert verify.disc_numerator(rows) >= t
