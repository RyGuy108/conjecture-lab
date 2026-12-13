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


def test_lp_ascent_tools() -> None:
    import numpy as np

    from problems.ring_loading_beta import lp_ascent as la

    # lp_max on a tiny case: max t <= u1 + v1, t <= v2 with u1 + v1 <= 1, x in [0, 0.5]^4.
    g = np.array([[1.0, 0, 1, 0], [0, 0, 0, 1.0]])
    t, x = la.lp_max(g, np.zeros(4), np.full(4, 0.5))
    assert abs(t - 0.5) < 1e-9 and (g @ x).min() >= 0.5 - 1e-9
    lib = la.load_lib()
    base = [(a / 16, b / 16) for a, b in la.MAKS23_M14]
    # Local ascent climbs from the 9/10-scaled certificate (alpha 81/80) back to 9/8.
    m, x0, lo, hi = la.neighbourhood([(0.9 * a, 0.9 * b) for a, b in base], (), 0.1)
    ev = la.Evaluator(lib, m)
    assert abs(ev(x0).min() - 1.0125) < 1e-9
    assert la.dive(ev, m, lo, hi, [], x0)[0] > 1.125 - 1e-9
    # Branch and bound: no point above 9/8 within radius 0.02 of the certificate.
    m, x0, lo, hi = la.neighbourhood(base, (), 0.02, 0.0)
    best, _, _, done, _ = la.bnb(la.Evaluator(lib, m), m, x0, lo, hi, 60)
    assert done and abs(best - 1.125) < 1e-9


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
