"""Separate check of problems/magnetic_vortex_degeneracy/PROOF.md (account D, claude-fable-5-2, 2026-12-25).

Written from the definitions in PROOF.md, sections 1 to 7. It loads nothing from problems/.

    uv run python docs/review-d/magnetic_vortex_degeneracy_fable_check.py exact      # sympy, exact
    uv run python docs/review-d/magnetic_vortex_degeneracy_fable_check.py numeric    # numpy, floating point: evidence only

exact    The identities (I1) to (I8) from the vortex equations (2), (3), the equation (14) of chi and the form (5)
         with the fields (10); the form (8) as the second variation of the radial energy; (9) is not repeated (it
         was checked by hand). Lemma 9: P_3 > 0 on [0, 30], g(R)^2 >= 1, the identity (I7), and that its bracket
         has no root on [0, 30] and is negative there. Lemma 10: the value of J, by exact integration.
numeric  A vortex is computed from (2), (3) by Newton's method on a grid. On it: the inequalities of Lemmas 1 and 2,
         the barrier of Lemma 9, the form q_{n+1} at the test function of Lemma 10 against J/2, and the lowest
         eigenvalues of the blocks L_m, built from the matrix W_m of Lemma 7, for the signs that Lemmas 11 and 12
         and Theorem 1 state.
"""

import sys

import sympy as sp

FAIL = 0
DONE = 0


def claim(name, ok, note=""):
    global FAIL, DONE
    DONE += 1
    FAIL += not ok
    print(("ok   " if ok else "FAIL ") + name + (f"  [{note}]" if note else ""))


# ------------------------------------------------------------------ exact


def exact():
    r, n, lam, m = sp.symbols("r n lambda m", positive=True)
    U, V, chi = sp.Function("U")(r), sp.Function("V")(r), sp.Function("chi")(r)
    P = n * (1 - V) / r
    B = n * sp.diff(V, r) / r
    # (2): U'' + U'/r = P^2 U - (lambda/2)(1 - U^2) U;  (3): B' = -U^2 P, solved for V'';  (14) for chi
    U2 = -sp.diff(U, r) / r + P**2 * U - lam / 2 * (1 - U**2) * U
    V2 = sp.solve(sp.Eq(sp.diff(B, r), -(U**2) * P), sp.diff(V, r, 2))[0]
    C2 = -sp.diff(chi, r) / r + (m**2 / r**2 + U**2) * chi

    def red(expr):
        """Remove U'', V'', chi'' and higher derivatives with the three equations."""
        expr = sp.expand(expr)
        for _ in range(4):
            for f, second in ((U, U2), (V, V2), (chi, C2)):
                third = sp.diff(second, r)
                fourth = sp.diff(third, r)
                expr = expr.subs(sp.diff(f, r, 4), fourth).subs(sp.diff(f, r, 3), third).subs(sp.diff(f, r, 2), second)
            expr = expr.doit()
        return sp.simplify(expr)

    def lap(f):
        return sp.diff(f, r, 2) + sp.diff(f, r) / r

    e = sp.diff(U, r) - P * U
    alpha = (1 + r * P) * (1 + r * sp.diff(U, r) / U) / r**2 + U**2 + B
    claim("(I1)  Delta e = alpha e + (e/U) e' + (lambda - 1) U^2 U'", red(lap(e) - alpha * e - e / U * sp.diff(e, r) - (lam - 1) * U**2 * sp.diff(U, r)) == 0)
    H = (sp.diff(U, r) ** 2 - P**2 * U**2 + B**2) / 2 - lam / 8 * (1 - U**2) ** 2
    claim("(I2a) H' = (P^2 U^2 - U'^2)/r", red(sp.diff(H, r) - (P**2 * U**2 - sp.diff(U, r) ** 2) / r) == 0)
    claim("(I2b) (B - (1 - U^2)/2)' = U e", red(sp.diff(B - (1 - U**2) / 2, r) - U * e) == 0)
    claim("      P' = -B - P/r", red(sp.diff(P, r) + B + P / r) == 0)
    claim("      k' = -U^2 + k^2 + k/r for k = B/P", red(sp.diff(B / P, r) + U**2 - (B / P) ** 2 - B / P / r) == 0)
    claim("(I3)  Delta P = (U^2 + 1/r^2) P", red(lap(P) - (U**2 + 1 / r**2) * P) == 0)

    # (8) is the second variation of the radial energy, up to the derivative of eta^2
    t = sp.Symbol("t")
    xi, eta = sp.Function("xi")(r), sp.Function("eta")(r)
    a = n * V / r
    Ut, at = U + t * xi, a + t * eta
    density = ((sp.diff(Ut, r)) ** 2 + (n / r - at) ** 2 * Ut**2 + (sp.diff(at, r) + at / r) ** 2 + lam / 4 * (1 - Ut**2) ** 2) / 2
    second = sp.diff(density, t, 2).subs(t, 0)
    form8 = sp.diff(xi, r) ** 2 + (P**2 + lam / 2 * (3 * U**2 - 1)) * xi**2 + sp.diff(eta, r) ** 2 + (1 / r**2 + U**2) * eta**2 - 4 * P * U * xi * eta
    claim("(8)   is the second variation of E_r", sp.simplify(sp.expand((second - form8) * r - sp.diff(eta**2, r))) == 0)
    D1, D2 = r * sp.diff(U, r), r * B
    M1 = -lap(D1) + (P**2 + lam / 2 * (3 * U**2 - 1)) * D1 - 2 * P * U * D2
    M2 = -lap(D2) + (1 / r**2 + U**2) * D2 - 2 * P * U * D1
    claim("(I4)  M_0 D = (lambda U (1 - U^2), 2 P U^2)", red(M1 - lam * U * (1 - U**2)) == 0 and red(M2 - 2 * P * U**2) == 0)

    z = -(sp.diff(chi, r) + m * chi / r)
    claim("(I5a) z' = (m - 1) z/r - U^2 chi", red(sp.diff(z, r) - (m - 1) * z / r + U**2 * chi) == 0)
    h = chi / P
    y = [sp.diff(U, r) * h, U * chi, z, z]
    Up = sp.diff(U, r)
    W = sp.Matrix(
        [
            [m**2 / r**2 + P**2 + lam / 2 * (3 * U**2 - 1), -2 * m * P / r, -2 * P * U, 0],
            [-2 * m * P / r, m**2 / r**2 + P**2 + lam / 2 * (U**2 - 1) + U**2, 0, -2 * Up],
            [-2 * P * U, 0, (m**2 + 1) / r**2 + U**2, -2 * m / r**2],
            [0, -2 * Up, -2 * m / r**2, (m**2 + 1) / r**2 + U**2],
        ]
    )
    Ly = [-lap(y[i]) + sum(W[i, j] * y[j] for j in range(4)) for i in range(4)]
    claim("(I5b) entries 2, 3, 4 of L_m y vanish", all(red(Ly[i]) == 0 for i in (1, 2, 3)))
    F = Up**2 - P**2 * U**2
    right = r * F * (sp.diff(h, r) ** 2 + (m**2 - 1) * h**2 / r**2) - sp.diff(r * F * h * sp.diff(h, r), r)
    claim("(I6)  r y_1 (L_m y)_1 = r F [h'^2 + (m^2 - 1) h^2/r^2] - (r F h h')'", red(r * y[0] * Ly[0] - right) == 0)
    claim("      F = e (U' + P U)", sp.expand(F - e * (Up + P * U)) == 0)

    # (I8): the mean over theta of the density of (5) for the fields (10), against (11), and the rotation to W_m
    th = sp.Symbol("theta", real=True)
    Pf, Uf, Upf = sp.symbols("P U Up", real=True)  # values of P, U, U' at one r
    lam_ = sp.Symbol("lambda", positive=True)
    rr = sp.Symbol("r", positive=True)
    # the values of u_j = a_j + i b_j and of u_j' = da_j + i db_j at one r, as independent real symbols
    a, b = sp.symbols("a1:5", real=True), sp.symbols("b1:5", real=True)
    da, db = sp.symbols("da1:5", real=True), sp.symbols("db1:5", real=True)
    u = [a[j] + sp.I * b[j] for j in range(4)]
    du = [da[j] + sp.I * db[j] for j in range(4)]

    def sq(w):
        return sp.expand(w * sp.conjugate(w))

    def real(w):
        return (w + sp.conjugate(w)) / 2

    def imag(w):
        return (w - sp.conjugate(w)) / (2 * sp.I)

    for mm in (1, 2, 3):
        E = sp.exp(sp.I * mm * th)
        hh, dh = u[0] * E + sp.conjugate(u[1]) / E, du[0] * E + sp.conjugate(du[1]) / E  # xi e^{-in theta} and its r-derivative
        kk, dk = sp.I * u[3] * E + sp.I * sp.conjugate(u[2]) / E, sp.I * du[3] * E + sp.I * sp.conjugate(du[2]) / E  # c e^{-i theta}
        dens = (
            sq(dh)
            + sq(sp.diff(hh, th) + sp.I * rr * Pf * hh) / rr**2  # |D_A xi|^2, as n - nV = rP
            + sq(dk)
            + sq(sp.diff(kk, th) + sp.I * kk) / rr**2  # |grad c|^2 for c = k e^{i theta}
            + Uf**2 * sq(kk)
            + lam_ / 2 * (Uf**2 - 1) * sq(hh)
            + lam_ * Uf**2 * real(hh) ** 2
            + Uf**2 * imag(hh) ** 2
            + 4 * (real(kk) * Upf * imag(hh) - imag(kk) * Pf * Uf * real(hh))  # 4 C . Im(conj(D_A psi) xi), by (4)
        )
        mean = sp.integrate(sp.expand(sp.expand_complex(dens)), (th, 0, 2 * sp.pi)) / (2 * sp.pi)
        al, be = (lam_ + sp.Rational(1, 2)) * Uf**2 - lam_ / 2, (lam_ - 1) * Uf**2 / 2
        V0 = sp.Matrix(
            [
                [al, be, Upf - Pf * Uf, -Upf - Pf * Uf],
                [be, al, -Upf - Pf * Uf, Upf - Pf * Uf],
                [Upf - Pf * Uf, -Upf - Pf * Uf, Uf**2, 0],
                [-Upf - Pf * Uf, Upf - Pf * Uf, 0, Uf**2],
            ]
        )
        diag = [(mm + rr * Pf) ** 2, (mm - rr * Pf) ** 2, (mm - 1) ** 2, (mm + 1) ** 2]
        form11 = sum(sq(du[j]) + diag[j] * sq(u[j]) / rr**2 for j in range(4)) + sum(
            V0[i, j] * real(sp.conjugate(u[i]) * u[j]) for i in range(4) for j in range(4)
        )
        claim(f"(I8a) the mean over theta of (5) on J_m u is the density of (11), m = {mm}", sp.simplify(sp.expand(sp.expand_complex(mean - form11))) == 0)
        O = sp.Matrix([[1, 1, 0, 0], [-1, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, -1]]) / sp.sqrt(2)  # y = O u
        Wm = sp.Matrix(
            [
                [mm**2 / rr**2 + Pf**2 + lam_ / 2 * (3 * Uf**2 - 1), -2 * mm * Pf / rr, -2 * Pf * Uf, 0],
                [-2 * mm * Pf / rr, mm**2 / rr**2 + Pf**2 + lam_ / 2 * (Uf**2 - 1) + Uf**2, 0, -2 * Upf],
                [-2 * Pf * Uf, 0, (mm**2 + 1) / rr**2 + Uf**2, -2 * sp.Integer(mm) / rr**2],
                [0, -2 * Upf, -2 * sp.Integer(mm) / rr**2, (mm**2 + 1) / rr**2 + Uf**2],
            ]
        )
        zero = (O.T * Wm * O - (sp.diag(*diag) / rr**2 + V0)).applyfunc(sp.expand)
        claim(f"(I8b) the rotation to y gives W_m, m = {mm}", zero == sp.zeros(4, 4))

    # Lemma 9 and Lemma 10
    s, eps = sp.symbols("s epsilon")
    P3 = sp.Rational(1, 10**4) * (346 - sp.Rational(49, 2) * s + sp.Rational(4, 5) * s**2 - sp.Rational(1, 100) * s**3)
    rho = sp.Symbol("rho", positive=True)
    g = rho**3 * P3.subs(s, rho**2)
    bracket = 4 * s * sp.diff(P3, s, 2) + 16 * sp.diff(P3, s) + (1 + 6 * eps) * P3 - s**3 * P3**3
    left = sp.diff(g, rho, 2) + sp.diff(g, rho) / rho - (9 / rho**2 - 6 * eps - 1 + g**2) * g
    claim("(I7)  Delta g - (9/s - 6 eps - 1 + g^2) g = rho^3 [bracket]", sp.expand(left - rho**3 * bracket.subs(s, rho**2)) == 0)
    claim("Lemma 9: P_3 > 0 on [0, 30]", sp.Poly(P3, s).count_roots(0, 30) == 0 and P3.subs(s, 0) > 0)
    claim("Lemma 9: g(R)^2 = 30^3 P_3(30)^2 = 100467/100000 >= 1", 30**3 * P3.subs(s, 30) ** 2 == sp.Rational(100467, 100000))
    b60 = sp.Poly(bracket.subs(eps, sp.Rational(1, 60)), s)
    claim("Lemma 9: the bracket at eps = 1/60 has no root on [0, 30] and is negative at both ends", b60.count_roots(0, 30) == 0 and b60.eval(0) < 0 and b60.eval(30) < 0)
    claim("Lemma 9: (3 - eps s)^2/s >= 9/s - 6 eps, and 6 eps <= 1/10 for lambda >= 900", sp.expand((3 - eps * s) ** 2 - (9 - 6 * eps * s) - eps**2 * s**2) == 0)
    q = (1 - s / 40) ** 4
    J = sp.integrate((q + 2 * s * sp.diff(q, s)) ** 2 + (1 + s / 60) ** 2 * q**2 - s * q**2, (s, 0, 40)) + sp.Rational(1801, 900) * (
        sp.integrate(s**4 * P3**2 * q**2, (s, 0, 30)) + sp.integrate(s * q**2, (s, 30, 40))
    )
    claim("Lemma 10: J = -111599628004169621/343266597273600000", J == sp.Rational(-111599628004169621, 343266597273600000), f"J = {float(J):.6f}")
    # wrong versions must be noticed
    claim("control: (I3) with U^2 + 2/r^2 fails", red(lap(P) - (U**2 + 2 / r**2) * P) != 0)
    claim("control: the bracket at eps = 1/40 is not negative on [0, 30]", sp.Poly(bracket.subs(eps, sp.Rational(1, 40)), s).count_roots(0, 30) > 0 or bracket.subs({eps: sp.Rational(1, 40), s: 0}) >= 0)


# ------------------------------------------------------------------ numeric


def numeric():
    import numpy as np

    def grid(R, N, c=4.0):
        """N + 1 points from 0 to R, finer near 0 (the core of the vortex has size about n / sqrt(lambda))."""
        x = np.linspace(0.0, 1.0, N + 1)
        return R * np.sinh(c * x) / np.sinh(c)

    def vortex_from(n, lam, R, N, start=None):
        """U, V on the grid, from (2), (3) by Newton's method with three-point differences.
        (3) reads V'' - V'/r + U^2 (1 - V) = 0. Boundary values 0 at r = 0 and 1 at r = R."""
        r = grid(R, N)
        ri = r[1:-1]
        hm, hp = ri - r[:-2], r[2:] - ri
        d1 = (-hp / (hm * (hm + hp)), (hp - hm) / (hm * hp), hm / (hp * (hm + hp)))  # weights of f' at r_i
        d2 = (2 / (hm * (hm + hp)), -2 / (hm * hp), 2 / (hp * (hm + hp)))  # weights of f''
        if start is None:
            U = np.tanh(ri * np.sqrt(lam) / (2 * n)) ** n
            V = ri**2 / (ri**2 + 4.0 * n)
        else:
            U, V = start[0][1:-1].copy(), start[1][1:-1].copy()
        M = N - 1
        idx = np.arange(M)

        def pad(x):
            return np.concatenate(([0.0], x, [1.0]))

        def apply(w, f):
            return w[0] * f[:-2] + w[1] * f[1:-1] + w[2] * f[2:]

        def residual(U, V):
            Uf, Vf = pad(U), pad(V)
            P = n * (1 - V) / ri
            F1 = apply(d2, Uf) + apply(d1, Uf) / ri - P**2 * U + lam / 2 * (1 - U**2) * U
            F2 = apply(d2, Vf) - apply(d1, Vf) / ri + U**2 * (1 - V)
            return np.concatenate((F1, F2))

        # U_t = F1, V_t = F2 is a gradient flow of the radial energy; implicit Euler steps with a growing time
        # step become Newton's method near the solution and do not stall far from it
        F = residual(U, V)
        dt = 0.05
        for _ in range(400):
            P = n * (1 - V) / ri
            Jm = np.zeros((2 * M, 2 * M))
            a1 = [d2[k] + d1[k] / ri for k in range(3)]
            a2 = [d2[k] - d1[k] / ri for k in range(3)]
            Jm[idx, idx] = a1[1] - P**2 + lam / 2 * (1 - 3 * U**2) - 1 / dt
            Jm[idx[1:], idx[:-1]] = a1[0][1:]
            Jm[idx[:-1], idx[1:]] = a1[2][:-1]
            Jm[idx, M + idx] = 2 * P * U * n / ri
            Jm[M + idx, M + idx] = a2[1] - U**2 - 1 / dt
            Jm[M + idx[1:], M + idx[:-1]] = a2[0][1:]
            Jm[M + idx[:-1], M + idx[1:]] = a2[2][:-1]
            Jm[M + idx, idx] = 2 * U * (1 - V)
            step = np.linalg.solve(Jm, -F)
            Fn = residual(U + step[:M], V + step[M:])
            if np.abs(Fn).max() <= 2 * np.abs(F).max() or dt < 1e-6:
                U, V, F = U + step[:M], V + step[M:], Fn
                dt = min(dt * 3, 1e14)
                if np.abs(step).max() < 1e-13:
                    break
            else:
                dt /= 4
        assert np.abs(F).max() < 1e-6, f"Newton's method did not converge: residual {np.abs(F).max():.1e}"
        return r, pad(U), pad(V)

    def vortex(n, lam, R, N):
        """The vortex at lambda, reached from lambda = 1 in steps of a factor 1.5 at most."""
        now = 1.0
        r, U, V = vortex_from(n, now, R, N)
        while now < lam:
            now = min(lam, now * 1.5)
            r, U, V = vortex_from(n, now, R, N, (U, V))
        return r, U, V

    def lowest(n, lam, m, r, U, V, count=3):
        """Lowest eigenvalues of the form q_m in the variables y of Lemma 7: int (|y'|^2 + <W_m y, y>) r dr, with
        piecewise linear functions on the grid, y = 0 at the last point. The matrix W_m is taken at the middle of
        each interval; the mass matrix is lumped. The box is finite, so the continuum at 1 shows as eigenvalues
        just above 1."""
        K = len(r) - 1  # nodes 0 .. K-1 are free
        A = np.zeros((4 * K, 4 * K))
        mass = np.zeros(K)
        Up_mid = np.diff(U) / np.diff(r)
        for k in range(K):
            h, rm = r[k + 1] - r[k], (r[k] + r[k + 1]) / 2
            Um, Vm = (U[k] + U[k + 1]) / 2, (V[k] + V[k + 1]) / 2
            P = n * (1 - Vm) / rm
            W = np.array(
                [
                    [m**2 / rm**2 + P**2 + lam / 2 * (3 * Um**2 - 1), -2 * m * P / rm, -2 * P * Um, 0.0],
                    [-2 * m * P / rm, m**2 / rm**2 + P**2 + lam / 2 * (Um**2 - 1) + Um**2, 0.0, -2 * Up_mid[k]],
                    [-2 * P * Um, 0.0, (m**2 + 1) / rm**2 + Um**2, -2 * m / rm**2],
                    [0.0, -2 * Up_mid[k], -2 * m / rm**2, (m**2 + 1) / rm**2 + Um**2],
                ]
            )
            nodes = [k, k + 1]
            for a_, na in enumerate(nodes):
                if na < K:
                    mass[na] += rm * h / 2
                for b_, nb in enumerate(nodes):
                    if na >= K or nb >= K:
                        continue
                    stiff = (1 if a_ == b_ else -1) * rm / h
                    for i in range(4):
                        A[i * K + na, i * K + nb] += stiff
                        for j in range(4):
                            A[i * K + na, j * K + nb] += W[i, j] * rm * h / 4
        scale = 1 / np.sqrt(np.tile(mass, 4))
        return np.linalg.eigvalsh(A * scale[:, None] * scale[None, :])[:count]

    # 1. the profile: Lemmas 1 and 2
    for n, lam, R, N in [(3, 1.0, 16.0, 800), (3, 4.0, 16.0, 800), (4, 9.0, 16.0, 800), (3, 900.0, 14.0, 1200), (4, 1600.0, 14.0, 1200)]:
        r, U, V = vortex(n, lam, R, N)
        ri, Ui, Vi = r[1:-1], U[1:-1], V[1:-1]
        Up, Vp = np.gradient(U, r)[1:-1], np.gradient(V, r)[1:-1]
        P, B = n * (1 - Vi) / ri, n * Vp / ri
        e = Up - P * Ui
        tol = 2e-4 if lam < 100 else 2e-3
        tag = f"n = {n}, lambda = {lam:g}"
        claim(f"Lemma 1: 0 < U, V < 1, U' > 0, V' > 0, B decreasing ({tag})", (Ui > 0).all() and (Ui <= 1).all() and (Ui[ri < 1 / np.sqrt(lam)] < 1).all() and (Vi > 0).all() and (Vi < 1).all() and (Up > -tol).all() and (Vp > -tol).all() and (np.diff(B) < tol).all())
        if lam == 1.0:
            claim(f"Lemma 2(i): e = 0 at lambda = 1 ({tag})", np.abs(e).max() < 2e-3, f"max |e| = {np.abs(e).max():.1e}")
            claim(f"Lemma 4, step 1: B = (1 - U^2)/2 at lambda = 1 ({tag})", np.abs(B - (1 - Ui**2) / 2).max() < 2e-3)
        else:
            claim(f"Lemma 2(i): e < 0 for lambda > 1 ({tag})", (e < tol).all() and e.min() < -1e-3, f"min e = {e.min():.3f}")
        claim(f"Lemma 2(ii): B(0) <= sqrt(lambda)/2 and nV <= sqrt(lambda) r^2/4 ({tag})", B[0] <= np.sqrt(lam) / 2 + tol and (n * Vi <= np.sqrt(lam) * ri**2 / 4 + tol).all(), f"B(0) = {B[0]:.4f}")
        claim(f"Lemma 2(iii): (1 - U^2)/2 <= B <= P ({tag})", ((1 - Ui**2) / 2 <= B + tol).all() and (B <= P + tol).all())
        far = ri >= np.sqrt(8 * n)
        if far.any():
            claim(f"Lemma 2(iv): U^2 >= 1/2 and P <= (n/R_0) e^(-(r - R_0)/2) for r >= R_0 ({tag})", (Ui[far] ** 2 >= 0.5).all() and (P[far] <= n / np.sqrt(8 * n) * np.exp(-(ri[far] - np.sqrt(8 * n)) / 2) + tol).all())
        if lam >= 900:
            # Lemma 9 and Lemma 10 in the scaled variable rho = r sqrt(lambda/2), s = rho^2
            s = ri**2 * lam / 2
            inside = s <= 30
            g = s[inside] ** 1.5 * 1e-4 * (346 - 24.5 * s[inside] + 0.8 * s[inside] ** 2 - 0.01 * s[inside] ** 3)
            claim(f"Lemma 9: U <= g for s <= 30 ({tag})", (Ui[inside] <= g + 1e-9).all(), f"max U/g = {(Ui[inside] / g).max():.3f}")
            rho = np.sqrt(s)
            b = np.where(s <= 40, rho * np.clip(1 - s / 40, 0, None) ** 4, 0.0)
            bp = np.gradient(b, ri)
            dens = bp**2 + (1 + n * Vi) ** 2 * b**2 / ri**2 + ((lam + 0.5) * Ui**2 - lam / 2) * b**2
            qval = float(np.trapezoid(dens * ri, ri))
            Jval = -111599628004169621 / 343266597273600000
            claim(f"Lemma 10: q_(n+1)[u] <= J/2 < 0 ({tag})", qval <= Jval / 2 + 1e-3, f"q = {qval:.4f}, J/2 = {Jval / 2:.4f}")
    # 2. the blocks L_m: signs of the lowest eigenvalue
    n = 3
    r, U, V = vortex(n, 1.0, 14.0, 500)
    for m in range(1, n + 3):
        low = lowest(n, 1.0, m, r, U, V)[0]
        if m <= n:
            claim(f"Lemma 12: at lambda = 1 the block of mode {m} has lowest eigenvalue 0 (n = 3)", abs(low) < 2e-2, f"{low:.4f}")
        else:
            claim(f"Lemma 12: at lambda = 1 the block of mode {m} is positive (n = 3)", low > 0.3, f"{low:.4f}")
    r, U, V = vortex(n, 2.0, 14.0, 500)
    for m in range(1, n + 2):
        low = lowest(n, 2.0, m, r, U, V)
        if m == 1:
            claim("Lemma 11(a): at lambda = 2 the block of mode 1 has lowest eigenvalue 0 (n = 3)", abs(low[0]) < 2e-2, f"{low[0]:.4f}")
        elif m <= n:
            claim(f"Lemma 11(b): at lambda = 2 the block of mode {m} has a negative eigenvalue (n = 3)", low[0] < -1e-2, f"{low[0]:.4f}")
        else:
            claim(f"at lambda = 2 the block of mode {m} is still positive (n = 3; not a statement of the proof)", low[0] > 0, f"{low[0]:.4f}")
    values = []
    for lam, R, N in [(40.0, 12.0, 500), (120.0, 12.0, 500), (900.0, 12.0, 500)]:
        r, U, V = vortex(n, lam, R, N)
        values.append((lam, float(lowest(n, lam, n + 1, r, U, V)[0])))
    claim("Theorem 1(b): the lowest eigenvalue of mode n + 1 changes sign between lambda = 1 and 900 (n = 3)", values[-1][1] < 0, ", ".join(f"{a:g}: {b:.3f}" for a, b in values))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("exact", "numeric"):
        print(__doc__)
        sys.exit(2)
    exact() if mode == "exact" else numeric()
    print(f"{DONE} statements, {FAIL} failures")
    sys.exit(1 if FAIL else 0)
