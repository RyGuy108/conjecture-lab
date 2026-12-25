"""Review of problems/one_plus_n_vortex_equilibria (PROOF.md), account D, model claude-fable-5-2, 2026-12-25.

Floating point (numpy): evidence, not proof. Nothing is loaded from problems/. Every quantity is computed from
the definitions of PROOF.md section 1 (the potential V_kappa on the circle, the matrix T(a) of (1.1)), and the
statements of the proof are then compared with them:

  1. Lemma 1 and Lemma 2: for random points and random a, R_a(P)(z_i) = 2i z_i P'(z_i) dE_a/dtheta_i, with the
     derivative of E_a taken by central differences of its definition.
  2. Lemma 3 and Lemma 4: for each sector, only the eigenvector of the largest eigenvalue has all N zeros on the
     circle; the largest eigenvalue overall is in the sector (-1)^N; the points at 1 and -1 are as stated.
  3. Lemma 5: in each sector a^2 - kappa c(a) has one sign change on a grid, at some a_0 <= kappa N, and
     kappa c'(a_0) < 2 a_0.
  4. Theorem 1': the zero sets found in step 3 are critical points of V_kappa (gradient from the definition by
     central differences), with |S| = a_0/kappa, Hessian kernel of dimension 1 and index 0 (A) and 1 (B); the
     regular N-gon has index 2; a_2 < a_1; A has the least value of V_kappa.
  5. Completeness, as a search: Newton's method on grad V_kappa = 0 from random starts (one angle fixed) finds no critical point
     outside the three classes.
  6. Proposition 3: for a few a, E_a has an index 0 and an index 1 critical point and random starts find no third.

Usage:  uv run python docs/review-d/one_plus_n_vortex_equilibria_fable_check.py [NMAX]     (default 9)
"""

from __future__ import annotations

import sys

import numpy as np

rng = np.random.default_rng(20261225)
FAIL: list[str] = []
COUNT = 0


def test(ok: bool, what: str) -> None:
    global COUNT
    COUNT += 1
    if not ok:
        FAIL.append(what)


def brentq(f, lo, hi, xtol=1e-13):
    """Bisection (f changes sign on [lo, hi])."""
    flo = f(lo)
    while hi - lo > xtol:
        mid = (lo + hi) / 2
        fm = f(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2


class Solution:
    def __init__(self, x, fun):
        self.x, self.fun = x, fun


def newton(g, t0, steps=60):
    """Newton's method for g(t) = 0 with a numerical Jacobian and step halving; returns the last point and g there."""
    t = np.array(t0, dtype=float)
    val = g(t)
    for _ in range(steps):
        n = len(t)
        J = np.zeros((n, n))
        for i in range(n):
            e = np.zeros(n)
            e[i] = 1e-5
            J[:, i] = (g(t + e) - g(t - e)) / 2e-5
        try:
            step = np.linalg.solve(J, -val)
        except np.linalg.LinAlgError:
            break
        lam = 1.0
        while lam > 1e-4:
            new = t + lam * step
            nv = g(new)
            if np.all(np.isfinite(nv)) and np.abs(nv).max() < np.abs(val).max():
                break
            lam /= 2
        else:
            break
        t, val = new, nv
        if np.abs(val).max() < 1e-11:
            break
    return Solution(t, val)


def L(theta):
    z = np.exp(1j * theta)
    i, j = np.triu_indices(len(theta), 1)
    return -np.sum(np.log(np.abs(z[i] - z[j])))


def V(theta, kappa):
    return L(theta) - kappa / 2 * abs(np.sum(np.exp(1j * theta))) ** 2


def E(theta, a):
    return L(theta) - a * np.sum(np.cos(theta))


def grad(f, theta, h=1e-6):
    g = np.zeros(len(theta))
    for i in range(len(theta)):
        e = np.zeros(len(theta))
        e[i] = h
        g[i] = (f(theta + e) - f(theta - e)) / (2 * h)
    return g


def hess(f, theta, h=1e-4):
    n = len(theta)
    H = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            ei = np.zeros(n)
            ej = np.zeros(n)
            ei[i] = h
            ej[j] = h
            H[i, j] = H[j, i] = (f(theta + ei + ej) - f(theta + ei - ej) - f(theta - ei + ej) + f(theta - ei - ej)) / (4 * h * h)
    return H


def hess_L(theta):
    """Second derivatives of L, worked out by the reviewer from L = -sum log(2 |sin(t_ij/2)|); compared with
    central differences of the definition in lemma_1."""
    n = len(theta)
    H = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                H[i, j] = -1 / (4 * np.sin((theta[i] - theta[j]) / 2) ** 2)
        H[i, i] = -H[i].sum()
    return H


def hess_E(theta, a):
    return hess_L(theta) + a * np.diag(np.cos(theta))


def hess_V(theta, kappa):
    z = np.exp(1j * theta)
    S = z.sum()
    return hess_L(theta) - kappa * (np.real(np.outer(z, z.conj())) - np.diag(np.real(z * np.conj(S))))


def T(a, N):
    M = np.zeros((N + 1, N + 1))
    for k in range(N + 1):
        if k >= 1:
            M[k, k - 1] = -a * (N - k + 1)
        M[k, k] = -k * (N - k)
        if k < N:
            M[k, k + 1] = -a * (k + 1)
    return M


def sector_basis(N, s):
    """Columns e_k + s e_(N-k), k <= N/2 (without the middle one when it would vanish): a basis of the sector."""
    cols = []
    for k in range(N // 2 + 1):
        v = np.zeros(N + 1)
        v[k] += 1
        v[N - k] += s
        if np.any(v):
            cols.append(v)
    return np.array(cols).T


def eig_by_sector(a, N):
    """Eigenpairs of T(a), sector by sector (the two sectors are nearly degenerate for small a, so T is first
    restricted to each): list of (value, vector normalised to p_N = 1, sector), largest value first."""
    out = []
    for s in (1, -1):
        B = sector_basis(N, s)
        TB = T(a, N) @ B
        coords, residual = np.linalg.lstsq(B, TB, rcond=None)[:2]
        test(np.allclose(B @ coords, TB, atol=1e-9 * max(1.0, np.abs(TB).max())), "T(a) maps each sector to itself")
        w, v = np.linalg.eig(coords)
        test(np.allclose(w.imag, 0, atol=1e-9), "real eigenvalues")
        for idx in range(len(w)):
            p = (B @ v[:, idx]).real
            out.append((w[idx].real, p / p[N], s))
    out.sort(key=lambda e: -e[0])
    return out


def top(a, N, s):
    return next(e for e in eig_by_sector(a, N) if e[2] == s)


def zeros_on_circle(p):
    r = np.roots(p[::-1])
    return int(np.sum(np.abs(np.abs(r) - 1) < 1e-7)), r


def index_and_kernel(H):
    w = np.linalg.eigvalsh(H)
    return int(np.sum(w < -1e-9)), int(np.sum(np.abs(w) <= 1e-9))


def same_class(t1, t2):
    """Equal up to rotation and relabelling: compare the cyclic gap sequences, with reflection."""
    def gaps(t):
        s = np.sort(np.mod(t, 2 * np.pi))
        return np.append(np.diff(s), s[0] + 2 * np.pi - s[-1])
    g1, g2 = gaps(t1), gaps(t2)
    for g in (g2, g2[::-1]):
        for k in range(len(g)):
            if np.allclose(g1, np.roll(g, k), atol=1e-5):
                return True
    return False


def lemma_1(N):
    for _ in range(200):
        theta = np.sort(rng.uniform(0, 2 * np.pi, N))
        a = rng.uniform(0, 3)
        z = np.exp(1j * theta)
        P = np.poly(z)  # highest power first
        dP, ddP = np.polyder(P), np.polyder(P, 2)
        lhs = z * z * np.polyval(ddP, z) + (a * z * z - (N - 1) * z - a) * np.polyval(dP, z)
        rhs = 2j * z * np.polyval(dP, z) * grad(lambda t: E(t, a), theta)
        test(np.allclose(lhs, rhs, atol=1e-5 * max(1, np.abs(lhs).max())), f"Lemma 1, N = {N}")
        kappa = rng.uniform(0.5, 3)
        scale = max(1.0, np.abs(hess_L(theta)).max())
        gaps = np.diff(np.append(theta, theta[0] + 2 * np.pi))
        if gaps.min() > 0.2:  # central differences with step 1e-4 are no test when two points nearly touch
            test(np.allclose(hess(lambda t: E(t, a), theta), hess_E(theta, a), atol=2e-5 * scale), f"second derivatives of E_a, N = {N}")
            test(np.allclose(hess(lambda t: V(t, kappa), theta), hess_V(theta, kappa), atol=2e-5 * scale), f"second derivatives of V_kappa, (8.1), N = {N}")
        # Lemma 2, the coefficient form: R_a(P) - a N z P has the coefficients T(a) p
        p = P[::-1].real if np.allclose(P.imag, 0) else P[::-1]
        full = np.polyadd(np.polyadd(np.polymul([1, 0, 0], ddP), np.polymul([a, -(N - 1), -a], dP)), -a * N * np.polymul([1, 0], P))
        full = np.concatenate([np.zeros(N + 2 - len(full)), full])
        test(abs(full[0]) < 1e-9 and np.allclose(full[1:][::-1], T(a, N) @ p, atol=1e-8), f"Lemma 2 coefficients, N = {N}")


def lemmas_3_4(N):
    for a in (0.05, 0.4, 1.0, 2.5, 0.9 * N):
        es = eig_by_sector(a, N)
        if a**N > 1e-6:  # below that the two largest eigenvalues differ by less than the rounding error
            test(es[0][2] == (-1) ** N, f"Lemma 4: the largest eigenvalue is in the sector (-1)^N, N = {N}, a = {a}")
        for s in (1, -1):
            sec = [e for e in es if e[2] == s]
            test(len(sec) == ((N // 2 + 1) if (N % 2 == 0 and s == 1) else (N // 2 if N % 2 == 0 else (N + 1) // 2)), f"dimension of the sector, N = {N}")
            for rank, (_, p, _) in enumerate(sec):
                n_on, r = zeros_on_circle(p)
                distinct = len(set(np.round(r, 6))) == N
                test((n_on == N and distinct) == (rank == 0), f"Lemma 3: all zeros on the circle exactly for the largest, N = {N}, a = {a}, s = {s}, rank {rank}")
            p = sec[0][1]
            at1, atm1 = abs(np.polyval(p[::-1], 1)) < 1e-7, abs(np.polyval(p[::-1], -1)) < 1e-7
            if s == (-1) ** N:
                test((not atm1) and (at1 == (N % 2 == 1)), f"Lemma 4: P_1 at 1 and -1, N = {N}, a = {a}")
            else:
                test(atm1 and (at1 == (N % 2 == 0)), f"Lemma 4: P_2 at 1 and -1, N = {N}, a = {a}")


def theorem(N, kappa):
    found = {}
    for s in (1, -1):
        f = lambda a: a * a - kappa * top(a, N, s)[0]
        grid = np.linspace(1e-3, kappa * N + 1.0, 400)
        vals = np.array([f(a) for a in grid])
        changes = np.nonzero(np.sign(vals[:-1]) != np.sign(vals[1:]))[0]
        test(len(changes) == 1 and vals[0] < 0 and vals[-1] > 0, f"Lemma 5: one sign change, from - to +, N = {N}, kappa = {kappa}, s = {s}")
        a0 = brentq(f, grid[changes[0]], grid[changes[0] + 1], xtol=1e-13)
        test(a0 <= kappa * N, f"Lemma 5: a_0 <= kappa N, N = {N}")
        dc = (top(a0 + 1e-5, N, s)[0] - top(a0 - 1e-5, N, s)[0]) / 2e-5
        test(kappa * dc < 2 * a0, f"(5.1), N = {N}, kappa = {kappa}, s = {s}")
        c, p, _ = top(a0, N, s)
        n_on, r = zeros_on_circle(p)
        theta = np.angle(r)
        test(n_on == N, f"zeros on the circle at a_0, N = {N}")
        test(abs(np.sum(r) - c / a0) < 1e-7 and abs(abs(np.sum(r)) - a0 / kappa) < 1e-7, f"(3.3) and |S| = a_0/kappa, N = {N}, kappa = {kappa}")
        g = grad(lambda t: V(t, kappa), theta)
        test(np.abs(g).max() < 1e-6, f"critical for V_kappa, N = {N}, kappa = {kappa}, s = {s}")
        idx, ker = index_and_kernel(hess_V(theta, kappa))
        want = 0 if s == (-1) ** N else 1
        test(idx == want and ker == 1, f"index {want} and kernel of dimension 1, N = {N}, kappa = {kappa}, s = {s}: got {idx}, {ker}")
        # the Hessian of E_a at the same points (Lemma 6, Lemma 7): invertible, same index
        idx_e, ker_e = index_and_kernel(hess_E(theta, a0))
        test(idx_e == want and ker_e == 0, f"Lemma 6, 7: Hess E_a invertible with index {want}, N = {N}")
        found[s] = (a0, theta)
    a1, tA = found[(-1) ** N]
    a2, tB = found[-((-1) ** N)]
    test(0 < a2 < a1 < kappa * N, f"0 < a_2 < a_1 < kappa N, N = {N}, kappa = {kappa}")
    gon = 2 * np.pi * np.arange(N) / N
    idx, ker = index_and_kernel(hess_V(gon, kappa))
    test(np.abs(grad(lambda t: V(t, kappa), gon)).max() < 1e-6 and idx == 2 and ker == 1, f"the N-gon: critical, index 2, N = {N}, kappa = {kappa}")
    test(V(tA, kappa) < V(tB, kappa) and V(tA, kappa) < V(gon, kappa), f"A has the least value, N = {N}, kappa = {kappa}")
    return a1, a2, tA, tB, gon


def search(N, kappa, classes, starts):
    """Random starts; solve grad V_kappa = 0 with theta_1 fixed at 0; every solution found must be in a known class."""
    f = lambda t: V(np.concatenate([[0.0], t]), kappa)
    other = 0
    hits = [0] * len(classes)
    for _ in range(starts):
        t0 = np.sort(rng.uniform(0, 2 * np.pi, N - 1))
        sol = newton(lambda t: grad(f, t, 1e-6), t0)
        theta = np.concatenate([[0.0], sol.x])
        z = np.exp(1j * theta)
        i, j = np.triu_indices(N, 1)
        if np.abs(sol.fun).max() > 1e-7 or np.abs(z[i] - z[j]).min() < 1e-3:
            continue
        for k, c in enumerate(classes):
            if same_class(theta, c):
                hits[k] += 1
                break
        else:
            other += 1
    test(other == 0, f"search: a critical point of V_kappa outside the three classes, N = {N}, kappa = {kappa}")
    return hits, other


def proposition_3(N, a, starts):
    crit = []
    for _ in range(starts):
        t0 = np.sort(rng.uniform(0, 2 * np.pi, N))
        sol = newton(lambda t: grad(lambda u: E(u, a), t, 1e-6), t0)
        z = np.exp(1j * sol.x)
        i, j = np.triu_indices(N, 1)
        if np.abs(sol.fun).max() > 1e-7 or np.abs(z[i] - z[j]).min() < 1e-3:
            continue
        if all(np.abs(z[:, None] - k[None, :]).min(axis=1).max() > 1e-4 for k, _ in crit):
            crit.append((z, index_and_kernel(hess_E(sol.x, a))))
    kinds = sorted(c[1] for c in crit)
    test(kinds == [(0, 0), (1, 0)], f"Proposition 3: exactly an index 0 and an index 1 point found, N = {N}, a = {a}: {kinds}")


def main() -> int:
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    for N in range(3, nmax + 1):
        lemma_1(N)
        lemmas_3_4(N)
        for kappa in (1.0, (N - 1) / N + 0.02, 2.5):
            a1, a2, tA, tB, gon = theorem(N, kappa)
            if N <= 7:
                hits, other = search(N, kappa, [gon, tA, tB], 60)
                print(f"N = {N}, kappa = {kappa:.4f}: a_1 = {a1:.10f}, a_2 = {a2:.10f}; search hits N-gon/A/B/other = {hits}/{other}")
            else:
                print(f"N = {N}, kappa = {kappa:.4f}: a_1 = {a1:.10f}, a_2 = {a2:.10f}")
        if N <= 6:
            for a in (1.0, 1.7, 3.0):  # for small a the two points differ by about a^N, below the solver's tolerance
                proposition_3(N, a, 40)
    print(f"{COUNT} comparisons, {len(FAIL)} failures")
    for f in FAIL[:20]:
        print("FAIL", f)
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
