"""Tests for problems/three_body_orbit_proofs: search.py records what verify.py certifies.

`conjecture-lab check` runs verify.py on every recorded orbit; these tests use the control
orbit (self-dual 1, about half a minute) and fast checks of the interval arithmetic.
"""

from __future__ import annotations

import json
import random
from fractions import Fraction
from pathlib import Path

from problems.three_body_orbit_proofs import search, verify

HERE = Path(__file__).resolve().parent


def test_verify_accepts_recorded_control_orbit() -> None:
    assert verify.main([str(HERE / "result.json"), "selfdual_1"]) == 0


def test_search_reproduces_recorded_control_orbit() -> None:
    _, orb, _ = search.attempt("selfdual_1")
    recorded = [o for o in json.loads((HERE / "result.json").read_text())["orbits"] if o["name"] == "selfdual_1"]
    assert orb == recorded[0]


def test_verify_rejects_float_input(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text('{"orbits": [{"name": "a", "x": 0.5}]}')
    assert verify.main([str(bad)]) == 1


def _contains(iv, q: Fraction) -> bool:
    return Fraction(iv[0], verify.ONE) <= q <= Fraction(iv[1], verify.ONE)


def test_interval_operations_enclose_exact_results() -> None:
    verify.configure(64)
    rng = random.Random(3)
    for _ in range(2000):
        a = Fraction(rng.randrange(-10**6, 10**6), rng.randrange(1, 10**4))
        b = Fraction(rng.randrange(-10**6, 10**6), rng.randrange(1, 10**4))
        ia, ib = verify.iv_frac(a), verify.iv_frac(b)
        assert _contains(ia, a)
        assert _contains(verify.add(ia, ib), a + b)
        assert _contains(verify.sub(ia, ib), a - b)
        assert _contains(verify.mul(ia, ib), a * b)
        assert _contains(verify.sqr(ia), a * a)
        assert _contains(verify.div_int(ia, 7), a * Fraction(1, 7))
        if b > 0:
            assert _contains(verify.recip(ib), Fraction(b.denominator, b.numerator))
            r = verify.sqrt_iv(ib)
            lo, hi = Fraction(r[0], verify.ONE), Fraction(r[1], verify.ONE)
            assert lo * lo <= b <= hi * hi


def test_inverse_bound_encloses_inverse() -> None:
    verify.configure(96)
    rng = random.Random(5)
    n = 4
    # A rotation-like dyadic matrix: orthonormalise random columns.
    cols = [[rng.randrange(-verify.ONE, verify.ONE) for _ in range(n)] for _ in range(n)]
    q = verify.orthonormal(cols)
    B = [[q[j][i] for j in range(n)] for i in range(n)]
    inv = verify.inverse_bound(B)
    Bf = [[Fraction(v, verify.ONE) for v in row] for row in B]
    # Exact inverse by Gauss-Jordan over the rationals.
    M = [row[:] + [Fraction(int(i == j)) for j in range(n)] for i, row in enumerate(Bf)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        M[c] = [v * Fraction(piv.denominator, piv.numerator) for v in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    for i in range(n):
        for j in range(n):
            assert _contains(inv[i][j], M[i][n + j])
