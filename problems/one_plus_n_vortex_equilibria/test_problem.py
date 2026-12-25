"""Tests for problems/one_plus_n_vortex_equilibria: the search finds what it reports and verify.py re-checks it.

The numerical tests at the end are evidence for single steps of PROOF.md (floating point, small N), not proofs.
"""

from __future__ import annotations

import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
import sympy

from problems.one_plus_n_vortex_equilibria import check_lemmas, search, verify

HERE = Path(__file__).parent
CONTROLS = HERE / "controls" / "verify"


@pytest.mark.parametrize("path", sorted((CONTROLS / "good").glob("*.json")), ids=lambda p: p.name)
def test_good_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 0


@pytest.mark.parametrize("path", sorted((CONTROLS / "bad").glob("*.json")), ids=lambda p: p.name)
def test_bad_controls(path: Path) -> None:
    assert verify.main([str(path)]) == 1


def test_search_reproduces_the_start_of_the_record() -> None:
    recorded = json.loads((HERE / "result.json").read_text())
    fresh = search.record(8)
    assert fresh["cases"] == recorded["cases"][:6]


@pytest.mark.parametrize("n", range(3, 15))
def test_level_polynomial_is_the_full_determinant(n: int) -> None:
    """F_+ F_- against det(a^2 - T(a)) of the unfolded matrix (1.1), expanded by sympy; and Sturm counts."""
    a = sympy.symbols("a")
    before, now = sympy.Poly(0, a), sympy.Poly(1, a)
    for k in range(n + 1):
        after = sympy.Poly(a**2 + k * (n - k), a) * now - sympy.Poly(a**2 * k * (n - k + 1), a) * before
        before, now = now, after
    polys = [verify.level_polynomial(verify.folded_matrix(n, s)) for s in (1, -1)]
    product = sympy.Poly(verify.poly_mul(*polys)[::-1], a) * sympy.Poly(a**4, a)
    assert product == now
    for p in polys:
        assert sympy.Poly(p[::-1], a).count_roots(0, None) == len(verify.isolate_positive(p)) == 1


def test_isolation_on_known_polynomials() -> None:
    poly = [1]
    for x in (1, 2, 3, -5):  # zeros at endpoints and midpoints of the subdivision
        poly = verify.poly_mul(poly, [-x, 1])
    cells = [(Fraction(m, 1 << k), Fraction(m + w, 1 << k)) for m, w, k in verify.isolate_positive(poly)]
    assert len(cells) == 3
    for x in (1, 2, 3):
        assert sum(lo == x == hi or lo < x < hi for lo, hi in cells) == 1
    assert len(verify.isolate_positive([-2, 0, -1, 0, 1])) == 1  # (x^2 - 2)(x^2 + 1)
    assert verify.isolate_positive([2, 3, 1]) == []


def test_further_levels_from_78_on_are_needed_in_the_record() -> None:
    """From N = 78 lower eigenvalues also meet a^2; the record lists them and verify.py refuses to lose one."""
    recorded = json.loads((HERE / "result.json").read_text())
    extra = {c["n"]: len(c["not_on_circle"]) for c in recorded["cases"]}
    assert all((count > 0) == (n >= 78) for n, count in extra.items())
    case = recorded["cases"][78 - 3]
    lost = dict(case, not_on_circle=case["not_on_circle"][1:])
    with pytest.raises(verify.Refused, match="not in the record"):
        verify.check_case(78, lost, recorded["scale_bits"])


def test_negative_pivots() -> None:
    matrix = [[2, 1, 0], [1, -3, 4], [0, 4, 1]]
    assert verify.negative_pivots([[verify.whole(x) for x in row] for row in matrix]) == 1
    with pytest.raises(verify.Refused):
        verify.negative_pivots([[verify.whole(x) for x in row] for row in [[1, 1], [1, 1]]])


# ---- evidence for the proof for every N, in floating point --------------------------------------------------

def sector_top(n: int, s: int, a: float) -> tuple[float, np.ndarray]:
    """Largest eigenvalue of T(a) in sector s, and p from the symmetric form of the unfolded matrix."""
    k = np.arange(n + 1)
    off = -a * np.sqrt((k[:-1] + 1.0) * (n - k[:-1]))
    j = np.diag(-1.0 * k * (n - k)) + np.diag(off, 1) + np.diag(off, -1)
    basis = [np.eye(n + 1)[i] + s * np.eye(n + 1)[n - i] for i in range(n // 2 + 1)]
    q = np.array([b / np.linalg.norm(b) for b in basis if np.linalg.norm(b) > 0]).T
    values, vectors = np.linalg.eigh(q.T @ j @ q)
    binom = np.array([float(sympy.binomial(n, i)) for i in k])
    p = np.sqrt(binom) * (q @ vectors[:, -1])
    return values[-1], p / p[-1]


def hessians(theta: np.ndarray, a: float, kappa: float) -> tuple[np.ndarray, np.ndarray]:
    """Hess E_a and Hess V_kappa."""
    d = theta[:, None] - theta[None, :] + np.eye(len(theta))
    w = 0.25 / np.sin(d / 2) ** 2
    np.fill_diagonal(w, 0.0)
    log_gas = np.diag(w.sum(1)) - w
    c, s = np.cos(theta), np.sin(theta)
    field = log_gas + a * np.diag(c)
    return field, field - kappa * (np.outer(s, s) + np.outer(c, c))


@pytest.mark.parametrize("n", range(3, 13))
@pytest.mark.parametrize("margin", [0.001, 0.05, 2.0])
def test_steps_of_theorem_1_prime(n: int, margin: float) -> None:
    kappa = (n - 1) / n + margin
    for s, index in (((-1) ** n, 0), (-((-1) ** n), 1)):
        def gap(a: float) -> float:
            return a * a - kappa * sector_top(n, s, a)[0]

        grid = np.concatenate([np.geomspace(1e-4, 0.5, 60), np.linspace(0.51, kappa * n + 0.5, 100)])
        signs = np.sign([gap(a) for a in grid])
        assert signs[0] == -1 and signs[-1] == 1 and np.sum(signs[1:] != signs[:-1]) == 1  # Lemma 5
        lo, hi = grid[np.sum(signs == -1) - 1], grid[np.sum(signs == -1)]
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if gap(mid) < 0 else (lo, mid)
        a = (lo + hi) / 2
        h = 1e-5
        slope = (sector_top(n, s, a + h)[0] - sector_top(n, s, a - h)[0]) / (2 * h)
        assert kappa * slope < 2 * a  # (5.1)
        p = sector_top(n, s, a)[1]
        roots = np.roots(p[::-1])
        assert np.max(np.abs(np.abs(roots) - 1)) < 1e-5  # Lemma 3
        theta = np.angle(roots)
        d = theta[:, None] - theta[None, :] + np.eye(n)
        cot = 1 / np.tan(d / 2)
        np.fill_diagonal(cot, 0.0)
        total = np.exp(1j * theta).sum()
        assert np.max(np.abs(-cot.sum(1) / 2 + kappa * np.imag(np.exp(1j * theta) * np.conj(total)))) < 1e-3
        assert abs(total - a / kappa) < 1e-4
        field, full = hessians(theta, a, kappa)
        assert np.sum(np.linalg.eigvalsh(field) < 0) == index  # Lemma 7
        values = np.linalg.eigvalsh(full)
        assert np.argmin(np.abs(values)) == index and np.min(np.abs(np.delete(values, index))) > 1e-7
        solve = np.linalg.solve(field, np.array([np.cos(theta), np.sin(theta)]).T)
        assert abs(np.cos(theta) @ solve[:, 0] - 1 / kappa) < 1e-3
        assert abs(np.sin(theta) @ solve[:, 1] - (slope / a - 1 / kappa)) < 1e-3  # s^T K^-1 s = M'(a)


@pytest.mark.parametrize("n", [3, 4, 5])
@pytest.mark.parametrize("eps", [1e-3, -1e-3])
def test_small_circulation(n: int, eps: float) -> None:
    """Corollary 2: Newton on (9.2) from starts near the three recorded classes, then from random starts, meets
    exactly three classes with separated weak vortices.

    The first starts are needed: with random starts alone one class was missed once on a CI machine."""
    rng = np.random.default_rng(n)
    cases = json.loads((HERE / "result.json").read_text())["cases"][n - 3]["classes"]
    near = [np.angle(np.roots(sector_top(n, c["sector"], c["a"] / 2**40)[1][::-1])) for c in cases[:2]]
    near.append(2 * np.pi * np.arange(n) / n)

    def residual(z: np.ndarray) -> np.ndarray:
        d = z[:, None] - z[None, :] + np.eye(n)
        inverse = 1 / np.conj(d)
        np.fill_diagonal(inverse, 0.0)
        return 1 / np.conj(z) + eps * inverse.sum(1) - z + eps / (1 + n * eps) * z.sum()

    found = set()
    for trial in range(160):
        theta = rng.random(n) * 2 * np.pi * (1.0 if trial % 2 else rng.random())
        if trial < 3:
            theta = near[trial] + 1e-3 * (rng.random(n) - 0.5)
        x = np.concatenate([np.cos(theta), np.sin(theta)])
        for _ in range(50):
            z = x[:n] + 1j * x[n:]
            value = residual(z)
            value = np.concatenate([value.real, value.imag])
            if np.max(np.abs(value)) < 1e-12:
                break
            jac = np.empty((2 * n, 2 * n))
            for i in range(2 * n):
                dx = np.zeros(2 * n)
                dx[i] = 1e-6
                y = [(x + t * dx)[:n] + 1j * (x + t * dx)[n:] for t in (1, -1)]
                diff = (residual(y[0]) - residual(y[1])) / 2e-6
                jac[:, i] = np.concatenate([diff.real, diff.imag])
            step = np.linalg.lstsq(jac, value, rcond=1e-9)[0]
            gaps = np.abs(z[:, None] - z[None, :]) + 9 * np.eye(n)
            x = x - step * min(1.0, 0.3 * gaps.min() / np.max(np.abs(step)))
        z = x[:n] + 1j * x[n:]
        gaps = np.abs(z[:, None] - z[None, :]) + 9 * np.eye(n)
        if np.max(np.abs(residual(z))) < 1e-10 and gaps.min() > 0.2:
            found.add(round(abs(z.sum()), 2))
    assert len(found) == 3
    for got, c in zip(sorted(found, reverse=True), cases):
        assert abs(got - c["a"] / 2**40) < 0.05


def test_check_lemmas() -> None:
    """Both sides of the formulas of PROOF.md on small cases. The script also changes one coefficient in each formula that it
    marks with c, and exits with 1 if such a change passes."""
    script = HERE / "check_lemmas.py"
    done = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout + done.stderr
    assert " 0 failures" in done.stdout and " 0 of them not noticed" in done.stdout


def test_check_lemmas_reports_a_misprint(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(check_lemmas, "wrong_run", True)
    check_lemmas.failures.clear()
    check_lemmas.polynomial_equation()
    for name in ("Lemma 1 (3.1)", "Lemma 2 (3.2) at critical points of E_a", "(3.3) sum z_j = c/a"):
        assert check_lemmas.failures[name], name
