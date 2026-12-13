"""Tests for problems/ring_loading_beta: the C evaluator used by search.py agrees with verify.py,
the published certificates evaluate to 9/8, and verify.py accepts the recorded result."""

from __future__ import annotations

import random
from fractions import Fraction
from pathlib import Path

from problems.ring_loading_beta import search, verify

HERE = Path(__file__).parent


def test_verify_accepts_recorded_result() -> None:
    assert verify.main([]) == 0


def test_controls() -> None:
    for f in sorted((HERE / "controls/verify/good").glob("*.json")):
        assert verify.main([str(f)]) == 0, f
    for f in sorted((HERE / "controls/verify/bad").glob("*.json")):
        assert verify.main([str(f)]) != 0, f


def test_c_evaluator_matches_brute_force() -> None:
    exe = search.build()
    rng = random.Random(7)
    for _ in range(60):
        n = rng.choice([4, 8, 16])
        m = rng.randint(1, 10)
        pairs = []
        for _ in range(m):
            s = rng.randint(0, n)
            u = rng.randint(0, s)
            pairs.append((u, s - u))
        a, c = search.evaluate(exe, n, pairs)
        u = [p[0] for p in pairs]
        v = [p[1] for p in pairs]
        assert a == verify.alpha_numerator(u, v, m), pairs
        assert c >= 1


def test_published_certificates_are_nine_eighths() -> None:
    exe = search.build()
    for cert in (search.MAKS23_M14, search.NGUYEN_M15):
        a, _ = search.evaluate(exe, 16, cert)
        assert Fraction(a, 16) == Fraction(9, 8)


def test_mobius_rotation_and_reversal_invariance() -> None:
    """alpha is unchanged by moving the last pair to the front with u and v swapped (the Mobius
    rotation used by extra/motif_search.py) and by reversing the order of the pairs."""
    rng = random.Random(11)
    for _ in range(40):
        m = rng.randint(1, 9)
        u, v = [], []
        for _ in range(m):
            a = rng.randint(0, 16)
            u.append(a)
            v.append(rng.randint(0, 16 - a))
        base = verify.alpha_numerator(u, v, m)
        ur, vr = [v[-1]] + u[:-1], [u[-1]] + v[:-1]
        assert verify.alpha_numerator(ur, vr, m) == base
        assert verify.alpha_numerator(u[::-1], v[::-1], m) == base
        assert verify.alpha_numerator(v, u, m) == base
