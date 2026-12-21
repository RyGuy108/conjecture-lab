"""Find T-, O- or I-symmetric spherical t-designs with a well-conditioned residual, then certify.

Run from the repo root:
    uv run python problems/symmetric_spherical_designs/search_harmonic.py G t [STARTS] [SEED] [OUT_DIR]
    (OUT_DIR defaults to this problem's certificates/)

Why this exists: search.py's Levenberg-Marquardt works on the invariant products
g1^a g2^b h^c. At high degree those products are nearly linearly dependent on the sphere
(powers of a function with a narrow range), so the Jacobian in that basis has condition
number about 1e17 at t = 42 and double-precision LM cannot locate the solution well enough
for the 80-digit Newton step in search.certify to converge.

Here the residual is the vector of Weyl sums sum_{x in X} Y_lm(x) for the orthonormal real
spherical harmonics, l = 1..t, over all |G| k points (Sloan-Womersley: X is a t-design iff
all vanish). The span is the same, so the solutions are the same, but this basis is
orthonormal: at the 924-point 42-design the Jacobian's condition number is about 400.
Harmonics are evaluated as polynomials in (x, y, z) with the stable normalized Legendre
recurrence, so the Jacobian in stereographic (u, v) comes from complex-step
differentiation, exact to rounding. LM from Gaussian random starts, a few Gauss-Newton
polishing steps, then search.certify (80-digit Newton in search.py's own system, Krawczyk
test with mpmath.iv). Writes certificates/<G><t>.json; verify.py re-checks it independently.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent


def _load(name: str, path: Path):
    """import a file under a private module name, without touching sys.path: other
    problems import their own top-level `search`, which a sys.path entry here would shadow."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S = _load("_symmetric_spherical_designs_search", HERE / "search.py")


def harmonics(P: np.ndarray, t: int) -> np.ndarray:
    """(n, (t+1)^2 - 1): orthonormal real spherical harmonics l = 1..t (mean of Y^2 is 1)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    n = len(z)
    C, Sn = [np.ones(n, P.dtype)], [np.zeros(n, P.dtype)]
    for _ in range(t):  # Re and Im of (x + i y)^m, as real recurrences
        c, s = C[-1], Sn[-1]
        C.append(x * c - y * s)
        Sn.append(x * s + y * c)
    Q = {}
    qmm = np.ones(n, P.dtype)
    for m in range(t + 1):
        if m == 1:
            qmm = np.sqrt(3.0) * np.ones(n, P.dtype)
        elif m >= 2:
            qmm = qmm * np.sqrt((2 * m + 1) / (2 * m))
        q2, q1 = None, qmm
        Q[(m, m)] = q1
        if m + 1 <= t:
            q2, q1 = q1, np.sqrt(2 * m + 3) * z * q1
            Q[(m + 1, m)] = q1
            for l in range(m + 2, t + 1):
                a = np.sqrt((4 * l * l - 1) / (l * l - m * m))
                b = np.sqrt(((l - 1) ** 2 - m * m) * (2 * l + 1) / ((l * l - m * m) * (2 * l - 3)))
                q2, q1 = q1, a * z * q1 - b * q2
                Q[(l, m)] = q1
    out = []
    for l in range(1, t + 1):
        out.append(Q[(l, 0)])
        for m in range(1, l + 1):
            out.append(Q[(l, m)] * C[m])
            out.append(Q[(l, m)] * Sn[m])
    return np.stack(out, 1)


def _points(U, V):
    d = 1 + U * U + V * V
    return np.stack([2 * U / d, 2 * V / d, (1 - U * U - V * V) / d], 1)


def _orbit_sums(X, t: int, M: np.ndarray) -> np.ndarray:
    P = _points(X[0::2], X[1::2])
    return sum(harmonics(P @ g.T, t) for g in M).T  # (harmonics, k)


def residual(X: np.ndarray, t: int, M: np.ndarray, h: float = 1e-30, fixed=None):
    """Weyl sums r and their Jacobian w.r.t. the 2k stereographic coordinates.
    fixed: points always in the design (for I, the 12 icosahedron vertices); no unknowns."""
    r = _orbit_sums(X.astype(float), t, M).sum(1)
    if fixed is not None and len(fixed):
        r = r + harmonics(np.asarray(fixed, float), t).sum(0)
    J = np.zeros((len(r), len(X)))
    for c in range(2):
        Xc = X.astype(complex)
        Xc[c::2] += 1j * h
        J[:, c::2] = _orbit_sums(Xc, t, M).imag / h
    return r, J


def lm(X: np.ndarray, t: int, M: np.ndarray, maxit: int = 3000, fixed=None):
    lam = 1e-1
    r, J = residual(X, t, M, fixed=fixed)
    f = r @ r
    for _ in range(maxit):
        A, g = J.T @ J, J.T @ r
        dX = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
        rn, Jn = residual(X + dX, t, M, fixed=fixed)
        fn = rn @ rn
        if fn < f:
            X, r, J, f = X + dX, rn, Jn, fn
            lam = max(lam / 3, 1e-12)
        else:
            lam *= 4
        if f < 1e-22 or lam > 1e10:
            break
    for _ in range(6 if f < 1e-18 else 0):  # Gauss-Newton polish, only near a solution
        r, J = residual(X, t, M, fixed=fixed)
        X = X + np.linalg.lstsq(J, -r, rcond=None)[0]
    r, J = residual(X, t, M, fixed=fixed)
    return X, float(r @ r), J


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    G, t = args[0], int(args[1])
    starts = int(args[2]) if len(args) > 2 else 8
    rng = np.random.default_rng(int(args[3]) if len(args) > 3 else 0)
    out_dir = Path(args[4]) if len(args) > 4 else HERE / "certificates"
    E = S.exps(G, t)
    if len(E) % 2 or G not in ("T", "O", "I"):
        print(f"{G} t = {t}: no square system")
        return 1
    k = len(E) // 2
    M = S.matrices(G)
    fixed = S.fixed_points(G)  # the 12 icosahedron vertices for I, none for T and O
    for trial in range(starts):
        X, f, J = lm(S.to_uv(G, rng.normal(size=(k, 3))), t, M, fixed=fixed)
        md = S.min_distance(G, X)
        s = np.linalg.svd(J, compute_uv=False)
        print(
            f"{G} t = {t}, N = {len(M) * k + len(fixed)}, start {trial}: residual {f:.1e}, "
            f"condition {s[0] / s[2 * k - 1]:.0f}, min distance {md:.4f}",
            flush=True,
        )
        if f > 1e-20 or md < 0.01:
            continue
        cert = S.certify(G, t, X, E, k, S.targets(G, t))
        if cert:
            cert["search_krawczyk"] += "; start from search_harmonic.py"
            out_dir.mkdir(exist_ok=True)
            out = out_dir / f"{G}{t:02d}.json"
            out.write_text(json.dumps(cert) + "\n")
            print(f"{G} t = {t}: certified, written {out.name}")
            return 0
        print(f"{G} t = {t}: Krawczyk test failed at this solution")
    print(f"{G} t = {t}: no certified design in {starts} starts")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
