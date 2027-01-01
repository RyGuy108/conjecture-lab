"""Task H1b, part 2: normal_matrix_distance, the changed sentences of 1.1, 4.2 and the start.

Own code.  Parts A to C use numpy and FLOATING POINT: they are evidence, not proof.
Part D (the formula of Laszlo 2003) uses fractions and is exact, except for the
number c = 1 - 1/sqrt(e), which is a float and is marked so.
Nothing is imported from the repository.
"""
import math
import sys
import time
from fractions import Fraction

import numpy as np

rng = np.random.default_rng(20270101)
T0 = time.time()
checks = 0
fails = 0
TOL = 1e-9


def ok(cond, msg):
    global checks, fails
    checks += 1
    if not cond:
        fails += 1
        print("FAIL:", msg)


def cplx(n, m=None):
    m = n if m is None else m
    return rng.normal(size=(n, m)) + 1j * rng.normal(size=(n, m))


def unitary(n):
    q, r = np.linalg.qr(cplx(n))
    return q * (np.diag(r) / abs(np.diag(r)))


def sv(X):
    return np.linalg.svd(X, compute_uv=False)


def strict_upper(n, kind):
    T = np.triu(cplx(n), 1)
    if kind == "few":            # a few large singular values and many small ones
        U, s, Vh = np.linalg.svd(T)
        s = s * np.array([1.0 if k < 3 else 1e-3 for k in range(n)])
        T = np.triu(U @ np.diag(s) @ Vh, 1)
    return T / np.linalg.norm(T)


# ---------------------------------------------------------------- A
print("A. 4.2: the two terms of T_j - T = (X - 1)* T X + T (X - 1), X = V P   [floating point]")
worst_sv = 0.0
worst_tr = 0.0
literal_fail_2 = 0      # cases where s_k(term 2) > ||X-1|| ||X|| s_k(T)
literal_fail_1 = 0
cases = 0
for n in (6, 12, 25, 40):
    for kind in ("dense", "few"):
        for a in (0, 1, 2, 5):            # rank of V - 1 is at most a
            for b in (0, 1, 3, n):        # number of coordinates in K
                if a > n or b > n:
                    continue
                T = strict_upper(n, kind)
                # V = 1 on the complement of a random subspace of dimension a
                B = np.linalg.qr(cplx(n, max(a, 1)))[0][:, :a]
                V = np.eye(n, dtype=complex) + B @ (unitary(a) - np.eye(a)) @ B.conj().T if a else np.eye(n, dtype=complex)
                K = rng.choice(n, size=b, replace=False)
                P = np.eye(n, dtype=complex)
                P[K, K] = 0
                X = V @ P
                E = X - np.eye(n)
                t1 = E.conj().T @ T @ X
                t2 = T @ E
                ok(np.allclose(X.conj().T @ T @ X - T, t1 + t2, atol=1e-10), "the identity for T_j - T")
                rk = a + b
                ok(np.linalg.matrix_rank(E, tol=1e-9) <= rk, "rank(X - 1)")
                ok(np.linalg.matrix_rank(t1, tol=1e-9) <= rk and np.linalg.matrix_rank(t2, tol=1e-9) <= rk, "rank of the terms")
                nE = sv(E)[0]
                nX = sv(X)[0] if b < n else 0.0
                ok(nE <= 2 + TOL and nX <= 1 + TOL, "||X - 1|| <= 2, ||X|| <= 1")
                sT = sv(T)
                for term, which in ((t1, 1), (t2, 2)):
                    st = sv(term)
                    ok(np.all(st <= 2 * sT + TOL), "s_k(term) <= 2 s_k(T)")
                    worst_sv = max(worst_sv, float(np.max(st / np.maximum(sT, 1e-300) * (sT > 1e-12))))
                    bound = 2 * np.sum(sT[:rk])
                    ok(np.sum(st) <= bound + TOL, "trace norm <= 2 (sum of the a+b largest s_k(T))")
                    if bound > 1e-12:
                        worst_tr = max(worst_tr, float(np.sum(st) / bound))
                    lit = np.all(st <= nE * nX * sT + TOL)       # the bound as it is printed
                    if not lit:
                        if which == 1:
                            literal_fail_1 += 1
                        else:
                            literal_fail_2 += 1
                    # the bound that is right for the second term: ||X - 1|| s_k(T)
                    if which == 2:
                        ok(np.all(st <= nE * sT + TOL), "s_k(T (X - 1)) <= ||X - 1|| s_k(T)")
                    else:
                        ok(lit, "s_k((X - 1)* T X) <= ||X - 1|| ||X|| s_k(T)")
                cases += 1
print(f"  {cases} cases, orders 6 to 40: largest s_k(term)/s_k(T) = {worst_sv:.4f} (<= 2),"
      f" largest trace norm / bound = {worst_tr:.4f} (<= 1)")
print(f"  the printed bound ||X-1|| ||X|| s_k(T): fails for term 1 in {literal_fail_1} cases,"
      f" for term 2 = T(X - 1) in {literal_fail_2} cases (all of them have P = 0, so X = 0)")
ok(literal_fail_1 == 0, "literal bound, term 1")

# ---------------------------------------------------------------- B
print("B. von Neumann's trace inequality |tr(X* Y)| <= sum s_i(X) s_i(Y)   [floating point]")
worst = 0.0
cnt = 0
for n in (2, 3, 5, 8, 16, 30):
    for trial in range(200):
        X = cplx(n)
        Y = cplx(n)
        mode = trial % 5
        if mode == 1:            # low rank
            r = max(1, n // 3)
            Y = cplx(n, r) @ cplx(r, n)
        if mode == 2:            # aligned: equality is reached
            U, s, Vh = np.linalg.svd(X)
            Y = U @ np.diag(np.sort(rng.random(n))[::-1]) @ Vh
        if mode == 3:            # not normal, nilpotent
            X = np.triu(X, 1)
            Y = np.triu(Y, 1)
        if mode == 4:            # a phase, so that the trace is not real
            Y = np.exp(1j * rng.random() * 6.28) * X
        lhs = abs(np.trace(X.conj().T @ Y))
        rhs = float(np.sum(sv(X) * sv(Y)))
        ok(lhs <= rhs * (1 + 1e-10) + 1e-12, "von Neumann")
        worst = max(worst, lhs / rhs)
        cnt += 1
print(f"  {cnt} pairs, orders 2 to 30: largest ratio {worst:.12f}")

# the use in 4.2: <Y_h, Q> <= h (s_1(Q) + ... + s_{n_h}(Q)), Y_h = h sum a_j b_j*
worst = 0.0
cnt = 0
for n in (4, 9, 20):
    for nh in range(1, n):
        for trial in range(20):
            h = float(rng.random() + 0.1)
            A = np.linalg.qr(cplx(n, nh))[0]
            Bm = np.linalg.qr(cplx(n, nh))[0]
            Yh = h * A @ Bm.conj().T
            sY = sv(Yh)
            ok(np.allclose(sY[:nh], h) and np.allclose(sY[nh:], 0, atol=1e-10), "singular values of Y_h")
            if trial % 3 == 0:
                Q = cplx(n)
            elif trial % 3 == 1:   # Q in the direction of Y_h plus noise: near equality
                Q = Yh + 0.05 * cplx(n)
            else:                  # a block diagonal part of a matrix, as Pi_h gives
                Q = cplx(n)
                half = n // 2
                Q[:half, half:] = 0
                Q[half:, :half] = 0
            inner = float(np.real(np.trace(Q.conj().T @ Yh)))      # <Y_h, Q> = Re tr(Q* Y_h)
            bound = h * float(np.sum(sv(Q)[:nh]))
            ok(inner <= bound + 1e-9, "<Y_h, Q> <= h (sum of n_h singular values)")
            worst = max(worst, inner / bound)
            # Cauchy-Schwarz as used next
            ok(np.sum(sv(Q)[:nh]) ** 2 <= nh * np.sum(sv(Q)[:nh] ** 2) + 1e-9, "Cauchy-Schwarz")
            cnt += 1
print(f"  {cnt} cases of <Y_h, Q> <= h (s_1(Q) + ... + s_(n_h)(Q)): largest ratio {worst:.6f}")

# ---------------------------------------------------------------- C
print("C. 1.1: the least distance for a fixed U, and that it is attained   [floating point]")
cnt = 0
for n in (2, 3, 6):
    for _ in range(40):
        A = cplx(n)
        U = unitary(n)
        Bm = U.conj().T @ A @ U
        M = np.diag(np.diag(Bm))
        N = U @ M @ U.conj().T
        ok(np.allclose(N @ N.conj().T, N.conj().T @ N, atol=1e-9), "N is normal")
        d2 = np.linalg.norm(A - N) ** 2
        ok(abs(d2 - (np.linalg.norm(A) ** 2 - np.linalg.norm(np.diag(Bm)) ** 2)) < 1e-8, "distance for M = diag(U*AU)")
        M2 = M + np.diag(cplx(n, 1)[:, 0]) * 0.1
        ok(np.linalg.norm(A - U @ M2 @ U.conj().T) ** 2 >= d2 - 1e-9, "another diagonal M is not nearer")
        cnt += 1
# order 2: the maximum over U is reached (a grid over the unitary group up to phases) and gives dep^2/2
for _ in range(10):
    A = cplx(2)
    ev = np.linalg.eigvals(A)
    dep2 = np.linalg.norm(A) ** 2 - np.sum(abs(ev) ** 2)
    best = 0.0
    for th in np.linspace(0, math.pi / 2, 181):
        for ph in np.linspace(0, 2 * math.pi, 361):
            U = np.array([[math.cos(th), -math.sin(th) * np.exp(-1j * ph)],
                          [math.sin(th) * np.exp(1j * ph), math.cos(th)]])
            best = max(best, float(np.sum(abs(np.diag(U.conj().T @ A @ U)) ** 2)))
    dist2 = np.linalg.norm(A) ** 2 - best
    ok(dist2 >= dep2 / 2 - 1e-9 and dist2 <= dep2 / 2 + 2e-3 * max(1.0, dep2), "order 2: dist^2 = dep^2/2")
    cnt += 1
print(f"  {cnt} cases")

# ---------------------------------------------------------------- D
print("D. Laszlo 2003: x_n^(k) = 1/(n + k - 2(n - k) s), s = sum_{i<=k} 1/(n - i + 1)   [fractions]")
c_float = 1 - 1 / math.sqrt(math.e)          # float, used only for the range k <= [c n]


def x(n, k):
    s = sum(Fraction(1, n - i + 1) for i in range(1, k + 1))
    return 1 / (n + k - 2 * (n - k) * s)


for n in range(3, 400):
    ok(math.floor(c_float * n) >= 1, "k = 1 is allowed for n >= 3")
    ok(x(n, 1) == Fraction(n, n * (n - 1) + 2), "x_n^(1) = n/(n(n-1)+2)")
    ok(x(n, 1) > Fraction(1, n), "x_n^(1) > 1/n")
    ok(x(n, 1) < Fraction(2, n), "x_n^(1) < 2/n: of the order 1/n")
ok(math.floor(c_float * 2) == 0, "k = 1 is not allowed for n = 2")
ok(Fraction(2, 2 * 1 + 2) == Fraction(1, 2), "the formula at n = 2 would give 1/2 = 1/n")
table = {3: [Fraction(3, 8)], 4: [Fraction(2, 7)], 5: [Fraction(5, 22), Fraction(10, 43)],
         6: [Fraction(3, 16), Fraction(15, 76)], 7: [Fraction(7, 44), Fraction(21, 124)],
         8: [Fraction(4, 29), Fraction(14, 95), Fraction(84, 559)],
         9: [Fraction(9, 74), Fraction(36, 277), Fraction(42, 313)]}
for n, row in table.items():
    for k, val in enumerate(row, start=1):
        ok(x(n, k) == val, f"table of p. 227, n={n}, k={k}")
vals = []
for n in (100, 1000, 5000):
    k = math.floor(c_float * n)
    vals.append(float(n * x(n, k)))
ok(all(1.26 < v < 1.29 for v in vals), "n x_n^([cn]) is about 1.27")
print(f"  x_n^(1) = n/(n(n-1)+2) > 1/n for 3 <= n < 400; the table of p. 227 for n = 3..9;"
      f" n x_n^([cn]) at n = 100, 1000, 5000: {vals[0]:.4f}, {vals[1]:.4f}, {vals[2]:.4f}")

print(f"{checks} checks, {fails} failures, {time.time() - T0:.1f} s")
print("OK" if fails == 0 else "FAIL")
sys.exit(0 if fails == 0 else 1)
