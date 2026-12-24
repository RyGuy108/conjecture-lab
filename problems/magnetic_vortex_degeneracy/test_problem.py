"""Tests for problems/magnetic_vortex_degeneracy: search.py and verify.py agree, and verify.py can fail."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
import sympy as sp

from problems.magnetic_vortex_degeneracy import search, verify

HERE = Path(__file__).resolve().parent
CONTROLS = HERE / "controls" / "verify"


def test_search_rebuilds_the_record() -> None:
    assert search.build_record() == json.loads(verify.RECORDED.read_text())


def test_verify_accepts_recorded_result(capsys: pytest.CaptureFixture[str]) -> None:
    assert verify.main([]) == 0
    assert capsys.readouterr().out.count("CLAIM: ") == 3


@pytest.mark.parametrize("path", sorted((CONTROLS / "good").iterdir()), ids=lambda p: p.stem)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "bad").iterdir()), ids=lambda p: p.stem)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_sturm_count_against_sympy() -> None:
    s = sp.symbols("s")
    for roots in ((1, 2, 3), (1, 1, 2), (-1, 5, 29), (0, 31), (sp.Rational(1, 2), sp.Rational(1, 3), 12, 12, 12)):
        poly = sp.Poly(sp.prod([s - x for x in roots]) * (s**2 + 1), s)
        coeffs = [Fraction(int(c.p), int(c.q)) for c in reversed(poly.all_coeffs())]
        a, b = Fraction(1, 7), Fraction(30)
        assert verify.sturm_roots(coeffs, a, b) == poly.count_roots(sp.Rational(1, 7), 30)


@pytest.mark.parametrize("name, wrong", [
    ("P", lambda: -verify.B + verify.ri * verify.P),
    ("B", lambda: verify.U * verify.U * verify.P),
    ("X", lambda: verify.RULES["X"] + verify.U),
])
def test_identities_fail_for_a_wrong_equation(monkeypatch: pytest.MonkeyPatch, name: str, wrong) -> None:
    monkeypatch.setitem(verify.RULES, name, wrong())
    with pytest.raises(verify.Bad):
        verify.check_identities()


def test_barrier_identity_is_not_vacuous() -> None:
    assert verify.barrier_identity(3).zero()
    assert not (verify.barrier_identity(3) + verify.var("r")).zero()


NUMERICS = """
import numpy as np
from problems.magnetic_vortex_degeneracy import search
r, d = search.chebyshev(70, 12.0)
b = r**2 / (r**2 + 12)
y = np.concatenate([(r**2 / (r**2 + 9)) ** 1.5, np.where(r > 0, 3 * b / np.maximum(r, 1e-9), 0)])
y[len(r) - 1], y[-1] = 1, 3 / r[-1]
low = {}
for lam in (1.0, 4.0, 20.0, 120.0):
    y = search.profile(3, lam, r, d, y)
    low[lam] = search.lowest(3, 4, lam, r, y, d, cells=60)[0]
raise SystemExit(0 if low[1.0] > 0.9 and low[120.0] < -4 else 1)
"""


def test_numerics_run() -> None:
    """The floating-point side on one small case: mode 4 of the 3-vortex is positive at 1 and negative at 120.
    In a process of its own with one BLAS thread: with several, a busy machine makes it 100 times slower."""
    env = os.environ | {"OPENBLAS_NUM_THREADS": "1"}
    root = HERE.parent.parent
    assert subprocess.run([sys.executable, "-c", NUMERICS], cwd=root, env=env, timeout=300).returncode == 0
