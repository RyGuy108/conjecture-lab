"""Find and certify T-symmetric spherical t-designs on S^2 at the smallest known sizes.

Run from the repo root:
    uv run python problems/tetrahedral_spherical_designs/search.py T [TRIALS] [SEED]

Method (see STATEMENT.md): the design is k generic orbits of the chiral tetrahedral group T
(N = 12k). By Sobolev's theorem it suffices that sum_i q(p_i) = k * mean_{S^2}(q) for the
T-invariant products q = f3^b f4^c f6^e with 1 <= 3b+4c+6e <= t; for even t in 8..16 there are
exactly 2k of them, a square system in the stereographic coordinates (u_i, v_i).
1. numpy: start from random (u, v) (alternately: k points spread by repulsion over their
   orbits), then Levenberg-Marquardt on the square system.
2. mpmath (80 digits): Newton refinement; centre rounded to a dyadic with denominator 2^300.
3. mpmath.iv (400 bits): Krawczyk test on the box of half-width 2^-90 in (u, v).
Writes certificates/T<t>.json if the test passes. verify.py re-checks it by another method.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import prod
from pathlib import Path

import numpy as np
from mpmath import iv, mp

HERE = Path(__file__).parent
GROUP = [
    (perm, s)
    for perm in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
    for s in [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
]
DEN_LOG2 = 300


def exps(t: int) -> list[tuple[int, int, int]]:
    return sorted(
        (b, c, e)
        for e in range(2)
        for c in range(t // 4 + 1)
        for b in range(t // 3 + 1)
        if 1 <= 3 * b + 4 * c + 6 * e <= t
    )


def _pmul(p: dict, q: dict) -> dict:
    r: dict = {}
    for a, ca in p.items():
        for b, cb in q.items():
            key = (a[0] + b[0], a[1] + b[1], a[2] + b[2])
            r[key] = r.get(key, 0) + ca * cb
    return r


def means(t: int) -> list[Fraction]:
    f3 = {(1, 1, 1): 1}
    f4 = {(4, 0, 0): 1, (0, 4, 0): 1, (0, 0, 4): 1}
    f6 = _pmul(
        _pmul({(2, 0, 0): 1, (0, 2, 0): -1}, {(0, 2, 0): 1, (0, 0, 2): -1}),
        {(0, 0, 2): 1, (2, 0, 0): -1},
    )

    def df(n: int) -> int:
        return prod(range(n, 0, -2)) if n > 0 else 1

    out = []
    for b, c, e in exps(t):
        p = {(0, 0, 0): 1}
        for _ in range(b):
            p = _pmul(p, f3)
        for _ in range(c):
            p = _pmul(p, f4)
        if e:
            p = _pmul(p, f6)
        out.append(
            sum(
                (
                    co
                    * Fraction(df(a - 1) * df(b2 - 1) * df(c2 - 1), df(a + b2 + c2 + 1))
                    for (a, b2, c2), co in p.items()
                    if a % 2 == 0 and b2 % 2 == 0 and c2 % 2 == 0
                ),
                Fraction(0),
            )
        )
    return out


def system(ctx, X, E, k):
    """residual sums and Jacobian w.r.t. (u_i, v_i), in the arithmetic of ctx (numpy-free)."""
    m = len(E)
    R = [ctx.mpf(0)] * m
    J = [[ctx.mpf(0)] * (2 * k) for _ in range(m)]
    for i in range(k):
        U, V = X[2 * i], X[2 * i + 1]
        d = 1 + U * U + V * V
        x, y, z = 2 * U / d, 2 * V / d, (1 - U * U - V * V) / d
        xu, yu, zu = (
            2 / d - 4 * U * U / d**2,
            -4 * U * V / d**2,
            -2 * U / d - 2 * U * (1 - U * U - V * V) / d**2,
        )
        xv, yv, zv = (
            -4 * U * V / d**2,
            2 / d - 4 * V * V / d**2,
            -2 * V / d - 2 * V * (1 - U * U - V * V) / d**2,
        )
        A, B, C = x * x - y * y, y * y - z * z, z * z - x * x
        f3, f4, f6 = x * y * z, x**4 + y**4 + z**4, A * B * C
        g3 = (y * z, x * z, x * y)
        g4 = (4 * x**3, 4 * y**3, 4 * z**3)
        g6 = (2 * x * B * (C - A), 2 * y * C * (A - B), 2 * z * A * (B - C))
        for j, (b, c, e) in enumerate(E):
            P3 = f3**b if b else ctx.mpf(1)
            P4 = f4**c if c else ctx.mpf(1)
            P6 = f6 if e else ctx.mpf(1)
            R[j] += P3 * P4 * P6
            g = [ctx.mpf(0)] * 3
            if b:
                w = b * (f3 ** (b - 1) if b > 1 else 1) * P4 * P6
                g = [g[r] + w * g3[r] for r in range(3)]
            if c:
                w = c * P3 * (f4 ** (c - 1) if c > 1 else 1) * P6
                g = [g[r] + w * g4[r] for r in range(3)]
            if e:
                w = P3 * P4
                g = [g[r] + w * g6[r] for r in range(3)]
            J[j][2 * i] += g[0] * xu + g[1] * yu + g[2] * zu
            J[j][2 * i + 1] += g[0] * xv + g[1] * yv + g[2] * zv
    return R, J


class Float:
    mpf = float


def orbit(P: np.ndarray) -> np.ndarray:
    return np.array(
        [
            [s[0] * p[perm[0]], s[1] * p[perm[1]], s[2] * p[perm[2]]]
            for p in P
            for perm, s in GROUP
        ]
    )


def spread(k: int, rng: np.random.Generator, iters: int = 400) -> np.ndarray:
    P = rng.normal(size=(k, 3))
    P /= np.linalg.norm(P, axis=1)[:, None]
    for it in range(iters):
        Q = orbit(P)
        F = np.zeros((k, 3))
        for i in range(k):
            d = P[i] - Q
            r = np.linalg.norm(d, axis=1)
            r[12 * i] = np.inf
            F[i] = (d / r[:, None] ** 3).sum(0)
        F -= (F * P).sum(1)[:, None] * P
        P = P + (0.3 / (np.abs(F).max() + 1e-12)) * (0.02 if it < 300 else 0.005) * F
        P /= np.linalg.norm(P, axis=1)[:, None]
    return P


def to_uv(P: np.ndarray) -> list[float]:
    X = []
    for p in P:
        q = max(orbit(np.array([p])), key=lambda w: w[2])
        X += [q[0] / (1 + q[2]), q[1] / (1 + q[2])]
    return X


def lm(E, k, mu, X, maxit=3000):
    def rj(X):
        R, J = system(Float, X, E, k)
        return np.array(R) - k * mu, np.array(J)

    X = np.array(X)
    lam = 1e-2
    r, J = rj(X)
    f = r @ r
    for _ in range(maxit):
        A, g = J.T @ J, J.T @ r
        dX = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
        rn, Jn = rj(X + dX)
        fn = rn @ rn
        if fn < f:
            X, r, J, f = X + dX, rn, Jn, fn
            lam = max(lam / 3, 1e-15)
        else:
            lam *= 4
        if f < 1e-28 or lam > 1e12:
            break
    return X, f


def certify(t: int, X0, E, k, mu) -> dict | None:
    mp.dps = 80
    X = [mp.mpf(float(v)) for v in X0]
    for _ in range(40):
        R, J = system(mp, X, E, k)
        R = [
            R[j] - k * mp.mpf(mu[j].numerator) / mu[j].denominator
            for j in range(len(E))
        ]
        dX = mp.lu_solve(mp.matrix(J), mp.matrix(R))
        X = [X[i] - dX[i] for i in range(2 * k)]
        if max(abs(v) for v in R) < mp.mpf(10) ** -70:
            break
    S = 1 << DEN_LOG2
    nums = [int(mp.nint(v * S)) for v in X]
    iv.prec = 400

    def I(fr: Fraction):
        return iv.mpf(fr.numerator) / iv.mpf(fr.denominator)

    r = Fraction(1, 1 << 90)
    cen = [Fraction(n, S) for n in nums]
    Xm = [I(c) for c in cen]
    Xb = [iv.mpf([I(c - r).a, I(c + r).b]) for c in cen]
    Rm, _ = system(iv, Xm, E, k)
    Rm = [Rm[j] - k * I(mu[j]) for j in range(len(E))]
    _, Jb = system(iv, Xb, E, k)
    _, Jc = system(mp, [mp.mpf(c.numerator) / c.denominator for c in cen], E, k)
    Y = mp.inverse(mp.matrix(Jc))
    n = 2 * k
    Yi = [[iv.mpf(Y[a, b]) for b in range(n)] for a in range(n)]
    for a in range(n):
        ka = Xm[a] - sum((Yi[a][b] * Rm[b] for b in range(n)), iv.mpf(0))
        for b in range(n):
            yj = sum((Yi[a][c] * Jb[c][b] for c in range(n)), iv.mpf(0))
            ka += ((1 if a == b else 0) - yj) * (Xb[b] - Xm[b])
        if not (ka.a > Xb[a].a and ka.b < Xb[a].b):
            return None
    return {
        "t": t,
        "k": k,
        "N": 12 * k,
        "group": "T (chiral tetrahedral rotation group, order 12)",
        "den_log2": DEN_LOG2,
        "uv_num": nums,
        "search_krawczyk": "mpmath.iv 400 bits, box 2^-90 in (u, v)",
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    t = int(args[0])
    trials = int(args[1]) if len(args) > 1 else 20
    rng = np.random.default_rng(int(args[2]) if len(args) > 2 else 1)
    E = exps(t)
    if len(E) % 2:
        print(f"t = {t}: {len(E)} equations, odd; no square T-system")
        return 1
    k = len(E) // 2
    mu = means(t)
    muf = np.array([float(v) for v in mu])
    for trial in range(trials):
        # even trials: plain Gaussian start in (u, v); odd trials: orbits spread by repulsion
        X0 = rng.normal(size=2 * k) * 0.9 if trial % 2 == 0 else to_uv(spread(k, rng))
        X, f = lm(E, k, muf, X0)
        P = orbit(
            np.array(
                [
                    [
                        2 * X[2 * i],
                        2 * X[2 * i + 1],
                        1 - X[2 * i] ** 2 - X[2 * i + 1] ** 2,
                    ]
                    / (1 + X[2 * i] ** 2 + X[2 * i + 1] ** 2)
                    for i in range(k)
                ]
            )
        )
        D = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))
        np.fill_diagonal(D, 9)
        print(
            f"t = {t}, N = {12 * k}, trial {trial}: residual {f:.1e}, min distance {D.min():.4f}",
            flush=True,
        )
        if f < 1e-20 and D.min() > 0.01:
            try:
                cert = certify(t, X, E, k, mu)
            except ZeroDivisionError:
                cert = None
            if cert:
                cert["min_distance_approx"] = round(float(D.min()), 6)
                (HERE / "certificates" / f"T{t:02d}.json").write_text(
                    json.dumps(cert) + "\n"
                )
                print(f"t = {t}: certified, written certificates/T{t:02d}.json")
                return 0
    print(f"t = {t}: no certified design in {trials} trials")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
