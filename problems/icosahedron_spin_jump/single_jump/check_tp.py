"""Second check of the records T and P in ball arithmetic (python-flint, Arb, 100 bits), by separate code.

    uv run --with python-flint python check_tp.py T|P all|slab,slab,... [n [offset]]     n: every n-th patch only

Reads the boxes and alpha patches in records/, nothing else. Approximate polynomials and the matrix J come from numpy; then
every hypothesis of Lemmas L5, L6, L7 and Proposition P is verified in balls. Polynomials in t0..t3 are univariate arb_poly
by Kronecker substitution. All of P takes about 35 minutes, all of T about two hours on one core. Not run in CI.
"""

import itertools
import sys
import time

import numpy as np
from flint import arb, arb_mat, arb_poly, ctx
from recs import S, pslab, tslab

ctx.prec = 100
phi = (1 + arb(5).sqrt()) / 2
nr = (phi * phi + 1).sqrt()
Nr = []
for c in range(3):
    for s in (-1, 1):
        for t in (-1, 1):
            v = [arb(0), arb(s), t * phi]
            Nr.append([v[(i - c) % 3] / nr for i in range(3)])
Nf = np.array([[float(x.mid()) for x in r] for r in Nr])
A = (abs(Nf @ Nf.T + 5**-0.5) < 1e-9) * 1
NB = [np.flatnonzero(A[v]).tolist() for v in range(12)]
up = lambda x: float(abs(x).upper()) * (1 + 1e-15) + 1e-300 if not isinstance(x, float) else x
F_ = lambda x: arb(float(x))


def newton(K, h, u, w, al, X):
    m = Nf @ np.array([u, w, 1.0])
    n = 49 + K
    X = X.copy()
    X[-1] = 0
    for it in range(40):
        s = X[:36].reshape(3, 12)
        L = X[36:48]
        nu = X[48 : 48 + K]
        J = np.zeros((n, n))
        g = np.zeros(n)
        for j in range(3):
            b = slice(12 * j, 12 * j + 12)
            J[b, b] = A + np.diag(L)
            J[b, 36:48] = J[36:48, b] = np.diag(s[j])
            g[b] = J[b, b] @ s[j]
            if j < K:
                g[b] += nu[j] * m
                J[b, 48 + j] = J[48 + j, b] = m
                g[48 + j] = m @ s[j]
        g[24:36] -= h
        g[36:48] = 0.5 * ((s * s).sum(0) - 1)
        J[0:12, -1] = J[-1, 0:12] = s[1]
        J[12:24, -1] = J[-1, 12:24] = -s[0]
        if K == 3:
            g[50] -= al
        if abs(g).max() < 1e-13:
            break
        X -= np.linalg.solve(J, g)
    assert abs(g).max() < 1e-11
    return X


def start(h, u, w):
    e = np.array([u, w, 1.0])
    l = np.linalg.norm(e)
    e /= l
    f = np.cross([0, 1.0, 0], e)
    f /= np.linalg.norm(f)
    g = np.cross(e, f)
    X = np.r_[Nf @ f, Nf @ g, Nf @ e, np.full(12, 5**0.5), 0, 0, 0]
    for x in np.linspace(0, h, int(h / 0.12) + 2):
        X = newton(2, x, u, w, 0, X)
    return X


class Prob:
    """q variables, X of degree d; K multipliers m.x,m.y,(m.z)"""

    def __init__(S, q, d, K, box, hat, al=None):
        S.q, S.d, S.K, S.n = q, d, K, 49 + K
        S.b = 3 * d + 1 if K == 2 else 2 * d + 1
        S.pw = [S.b**i for i in range(q)]
        S.mon = [k for k in itertools.product(range(d + 1), repeat=q) if sum(k) <= d]
        S.mon.sort(key=sum)
        S.ex = [sum(a * b for a, b in zip(k, S.pw)) for k in S.mon]
        S.len = max(S.ex) + 1
        hc, hr, uc, ur, wc, wr = box
        lin = lambda c, g: S.lin(c, g)
        S.h = lin(F_(hc), {0: F_(hr)})
        S.m = [
            lin(Nr[v][0] * F_(uc) + Nr[v][1] * F_(wc) + Nr[v][2], {1: Nr[v][0] * F_(ur), 2: Nr[v][1] * F_(wr)})
            for v in range(12)
        ]
        S.mf = [(Nf[v, 0] * uc + Nf[v, 1] * wc + Nf[v, 2], Nf[v, 0] * ur, Nf[v, 1] * wr) for v in range(12)]
        S.hf = (hc, hr)
        S.hat = hat
        S.al = None
        if K == 3:
            a, g, r = al
            S.al = lin(F_(a), {0: F_(g[0]), 1: F_(g[1]), 2: F_(g[2]), 3: F_(r)})
            S.alf = (a, *g, r)

    def lin(S, c, g):
        l = [arb(0)] * (max(S.pw[i] for i in g) + 1 if g else 1)
        l[0] = c
        for i, x in g.items():
            l[S.pw[i]] = x
        return arb_poly(l)

    def poly(S, co):
        l = [0.0] * S.len
        for e, c in zip(S.ex, co):
            l[e] = float(c)
        return arb_poly(l)

    def G(S, X):
        x = [X[12 * j : 12 * j + 12] for j in range(3)]
        L = X[36:48]
        nu = X[48 : 48 + S.K]
        om = X[-1]
        xh, yh = S.hat
        R = []
        for j in range(3):
            for v in range(12):
                r = L[v] * x[j][v]
                for t in NB[v]:
                    r = r + x[j][t]
                if j < S.K:
                    r = r + nu[j] * S.m[v]
                if j == 0:
                    r = r + om * F_(yh[v])
                if j == 1:
                    r = r - om * F_(xh[v])
                if j == 2:
                    r = r - S.h
                R.append(r)
        for v in range(12):
            R.append((x[0][v] * x[0][v] + x[1][v] * x[1][v] + x[2][v] * x[2][v] - 1) * arb(0.5))
        for j in range(S.K):
            R.append(sum((S.m[v] * x[j][v] for v in range(12)), arb_poly([0])) - (S.al if j == 2 else 0))
        R.append(sum((x[0][v] * F_(yh[v]) - x[1][v] * F_(xh[v]) for v in range(12)), arb_poly([0])))
        return R

    def D(S, Xc):
        """list over monomials of dense object matrices is too slow: returns arb_mat n x (n*nmon) of the Jacobian coefficients"""
        n = S.n
        nm = len(S.mon)
        M = [[0.0] * (n * nm) for _ in range(n)]
        ix = {k: i for i, k in enumerate(S.mon)}
        one = [ix[tuple(int(i == j) for i in range(S.q))] for j in range(S.q)]
        for v in range(12):
            for j in range(3):
                i = 12 * j + v
                for t in NB[v]:
                    M[i][12 * j + t] = 1.0
                for k in range(nm):
                    M[i][n * k + i] = float(Xc[36 + v][k])
                    M[i][n * k + 36 + v] = M[36 + v][n * k + i] = float(Xc[i][k])
                if j < S.K:
                    for k, c in ((0, S.m[v].coeffs()[0]), (one[1], S.m[v][S.pw[1]]), (one[2], S.m[v][S.pw[2]])):
                        M[i][n * k + 48 + j] = M[48 + j][n * k + i] = c
            M[v][n - 1] = M[n - 1][v] = float(S.hat[1][v])
            M[12 + v][n - 1] = M[n - 1][12 + v] = -float(S.hat[0][v])
        return arb_mat([[arb(c) if isinstance(c, float) else c for c in r] for r in M])


def tables(q, d, cache={}):
    if (q, d) not in cache:
        mon = [k for k in itertools.product(range(d + 1), repeat=q) if sum(k) <= d]
        mon.sort(key=sum)
        ix = {k: i for i, k in enumerate(mon)}
        T = [
            (i, j, ix[tuple(map(sum, zip(a, b)))])
            for i, a in enumerate(mon)
            for j, b in enumerate(mon)
            if sum(a) + sum(b) <= d
        ]
        cache[q, d] = (np.array(T).T, ix)
    return cache[q, d]


def refine(S, X0):
    """floating-point polynomial Newton: coefficients n x nmon"""
    (I, J_, O), ix = tables(S.q, S.d)
    nm = len(S.mon)
    X = np.zeros((S.n, nm))
    X[:, 0] = X0
    one = [ix[tuple(int(i == j) for i in range(S.q))] for j in range(S.q)]

    def mul(a, b):
        r = np.zeros(nm)
        np.add.at(r, O, a[I] * b[J_])
        return r

    h = np.zeros(nm)
    h[0], h[one[0]] = S.hf
    m = np.zeros((12, nm))
    for v in range(12):
        m[v, 0], m[v, one[1]], m[v, one[2]] = S.mf[v]
    if S.K == 3:
        al = np.zeros(nm)
        al[0] = S.alf[0]
        for i in range(4):
            al[one[i]] = S.alf[i + 1]
    xh, yh = S.hat
    n = S.n
    J = np.zeros((n, n))
    for v in range(12):
        for j in range(3):
            i = 12 * j + v
            J[i, 12 * j : 12 * j + 12] += A[v]
            J[i, i] += X0[36 + v]
            J[i, 36 + v] = J[36 + v, i] = X0[i]
            if j < S.K:
                J[i, 48 + j] = J[48 + j, i] = m[v, 0]
        J[v, -1] = J[-1, v] = yh[v]
        J[12 + v, -1] = J[-1, 12 + v] = -xh[v]
    Ji = np.linalg.inv(J)
    for it in range(S.d + 3):
        G = np.zeros((n, nm))
        for j in range(3):
            G[12 * j : 12 * j + 12] = A @ X[12 * j : 12 * j + 12]
            for v in range(12):
                i = 12 * j + v
                G[i] += mul(X[36 + v], X[i])
                G[36 + v] += 0.5 * mul(X[i], X[i])
                if j < S.K:
                    G[i] += mul(m[v], X[48 + j])
                    G[48 + j] += mul(m[v], X[i])
        G[24:36] -= h
        G[36:48, 0] -= 0.5
        G[0:12] += np.outer(yh, X[-1])
        G[12:24] -= np.outer(xh, X[-1])
        G[-1] = yh @ X[0:12] - xh @ X[12:24]
        if S.K == 3:
            G[50] -= al
        X = X - Ji @ G
    return X, Ji


def absum(M, n, nm):
    """sum_k |M_k|_ij as upper bounds, M an arb_mat n x (n nm)"""
    a = np.array([up(x) for x in M.entries()]).reshape(n, nm, n)
    return a.sum(1) * (1 + 1e-13)


def perron(B):
    w = np.ones(len(B))
    for _ in range(12):
        w = B @ w + 0.01 * w.max()
        w /= w.max()
    return np.maximum(w, 1e-6)


def validate(S, X0):
    X, J = refine(S, X0)
    n = S.n
    nm = len(S.mon)
    P = [S.poly(c) for c in X]
    G = S.G(P)
    Ja = arb_mat([[arb(float(c)) for c in r] for r in J])
    Dm = S.D(X)
    L = max(g.length() for g in G)
    co = [g.coeffs() for g in G]
    nz = [k for k in range(L) if any(k < len(c) and not (c[k] == 0) for c in co)]
    JG = Ja * arb_mat([[c[k] if k < len(c) else arb(0) for k in nz] for c in co])
    y = np.array([up(x) for x in JG.entries()]).reshape(n, -1).sum(1) * (1 + 1e-13)
    E = Ja * Dm
    for i in range(n):
        E[i, i] = E[i, i] - 1
    B = absum(E, n, nm)
    w = perron(B)
    f = 1 + 1e-12
    Z1 = ((B @ w) / w).max() * f
    wx, wy, wz, wl = w[:12], w[12:24], w[24:36], w[36:48]
    q2 = np.r_[wx * wl, wy * wl, wz * wl, 0.5 * (wx**2 + wy**2 + wz**2), np.zeros(1 + S.K)]
    Z2 = ((abs(J) @ q2) / w).max() * f
    Y = (y / w).max() * f
    if not Z1 < 1:
        return None
    r = 2 * Y / (1 - Z1) * 1.0001 + 1e-40
    while not (Y + Z1 * r + Z2 * r * r) * f <= r:
        r *= 1.5
        if r > 1:
            return None
    if not (Z1 + 2 * Z2 * r) * f < 1:
        return None
    return dict(X=X, J=J, P=P, G=G, D=Dm, w=w, r=r, Z1=Z1, Z2=Z2, E=E)


def drop(S, V, i0):
    """Hessian without row and column i0 invertible for every X within r"""
    n = S.n
    nm = len(S.mon)
    k = [i for i in range(n) if i != i0]
    Db = np.array([[float(V["D"][i, j].mid()) for j in k] for i in k])
    J = np.linalg.inv(Db)
    Ja = arb_mat([[arb(float(c)) for c in r] for r in J])
    E = Ja * arb_mat([[V["D"][i, n * m + j] for m in range(nm) for j in k] for i in k])
    for i in range(n - 1):
        E[i, i] = E[i, i] - 1
    B = absum(E, n - 1, nm)
    w = V["w"]
    R = np.zeros((n, n))
    for v in range(12):
        for j in range(3):
            i = 12 * j + v
            R[i, i] = w[36 + v] * V["r"]
            R[i, 36 + v] = R[36 + v, i] = w[i] * V["r"]
    B = B + abs(J) @ R[np.ix_(k, k)] * (1 + 1e-12)
    w = perron(B)
    return ((B @ w) / w).max() * (1 + 1e-12) < 1


def positive(S, X, r, mp):
    """A+L+tau(mm+xx+yy)>0 on the patch: X float or arb coefficient lists as polys"""
    tau = arb(0.4)
    C0 = np.empty((12, 12), object)
    s = 0.0
    f = np.zeros((12, 12))
    for i in range(12):
        for j in range(i + 1):
            p = (X[i] * X[j] + X[12 + i] * X[12 + j] + mp[i] * mp[j]) * tau
            if i == j:
                p = p + X[36 + i]
            if A[i, j]:
                p = p + 1
            c = p.coeffs()
            C0[i, j] = C0[j, i] = c[0]
            f[i, j] = f[j, i] = sum(up(x) for x in c[1:] if not x == 0)
    s = np.linalg.norm(f) * (1 + 1e-12) + r * (
        1 + 0.4 * (48 + 24 * r)
    )  # |sum_k t^k C_k|_2 <= Frobenius norm of the l1 norms
    M = [[C0[i, j] - (arb(s) if i == j else 0) for j in range(12)] for i in range(12)]
    for i in range(12):  # LDL^T in balls
        if not M[i][i] > 0:
            return False
        for a in range(i + 1, 12):
            q = M[a][i] / M[i][i]
            for b in range(i + 1, 12):
                M[a][b] = M[a][b] - q * M[i][b]
    return True


def gaugeok(S, V):
    p = arb_poly([0])
    e = 0.0
    for v in range(12):
        p = p + V["P"][v] * F_(S.hat[0][v]) + V["P"][12 + v] * F_(S.hat[1][v])
        e += 2 * V["r"] * (abs(S.hat[0][v]) + abs(S.hat[1][v]))
    c = p.coeffs()
    return bool(c[0] > arb(e + sum(up(x) for x in c[1:] if not x == 0)))


def Tpatch(box, g, Aq, X0):
    X0 = newton(3, box[0], box[2], box[4], Aq[0], X0)
    S = Prob(4, 3, 3, box, (X0[:12].copy(), X0[12:24].copy()), (Aq[0], g, Aq[1]))
    V = validate(S, X0)
    if V is None:
        return "newton", X0
    if not gaugeok(S, V):
        return "gauge", X0
    if not positive(S, V["P"], V["r"], S.m):
        return "psd", X0
    if not drop(S, V, 50):
        return "J2", X0
    # sign of the (n3,n3) entry of the inverse Hessian at t=0
    n = S.n
    w = V["w"]
    z = (
        ((np.array([[up(V["E"][i, j]) for j in range(n)] for i in range(n)]) @ w) / w).max()
        + 2 * V["Z2"] * V["r"]
        + 1e-12
    )
    z *= 1 + 1e-12
    if not (z < 1 and V["J"][50, 50] + w[50] * z / (1 - z) * (abs(V["J"][:, 50]) / w).max() * (1 + 1e-12) < 0):
        return "sign", X0
    return "ok", X0


def Tsplit(box, g, Aq, X0, depth=0):
    """Tpatch; where the coarser norms of this checker are not enough, the patch is cut into 8 (halving u, w, alpha), and
    all parts must pass."""
    r, X = Tpatch(box, g, Aq, X0)
    if r == "ok" or depth == 2:
        return (r if depth == 0 else r + " after split"), X
    hc, hr, uc, ur, wc, wr = box
    A0, q = Aq
    for a in (-1, 1):
        for b in (-1, 1):
            for c in (-1, 1):
                al = (A0 + a * g[1] / 2 + b * g[2] / 2 + c * q / 2, q / 2 + 2.0**-31)
                Y = X
                for x in np.linspace(0, 1, 4)[1:]:
                    Y = newton(3, hc, uc + a * ur / 2 * x, wc + b * wr / 2 * x, A0 + (al[0] - A0) * x, Y)
                r2, _ = Tsplit(
                    (hc, hr, uc + a * ur / 2, ur / 2, wc + b * wr / 2, wr / 2),
                    (g[0], g[1] / 2, g[2] / 2),
                    al,
                    Y,
                    depth + 1,
                )
                if not r2.startswith("ok"):
                    return r2, X
    return "ok after split", X


def runT(k, step, off):
    C, Al = tslab(k)
    cnt = {}
    t = time.time()
    for a, (c, al) in enumerate(zip(C, Al)):
        X = None
        for i, q in enumerate(al):
            if (i + a) % step != off:
                continue
            if X is None:
                X = start(c[0], c[2], c[4])
                a0 = (Nf @ np.array([c[2], c[4], 1.0])) @ X[24:36]
                X = np.r_[X[:50], 0, 0]
                b = a0
            for x in np.linspace(b, q[0], int(abs(q[0] - b) / 0.1) + 2)[1:]:
                X = newton(3, c[0], c[2], c[4], x, X)
            b = q[0]
            r, X = Tsplit(tuple(c[:6]), c[6:9], q, X)
            cnt[r] = cnt.get(r, 0) + 1
            if not r.startswith("ok"):
                print("T slab", k, "column", c, "patch", q, r, flush=True)
    s = f"T slab {k} every {step} offset {off}: {cnt} {time.time() - t:.1f} s"
    print(s, flush=True)
    return set(cnt) <= {"ok", "ok after split"}


# ---- P
def mono(S, p, deg):
    """coefficients of a Kronecker polynomial in q=3 variables as float mids + total radius"""
    c = p.coeffs()
    out = {}
    rad = 0.0
    for k, x in enumerate(c):
        if x == 0:
            continue
        e = (k % S.b, k // S.b % S.b, k // S.b**2)
        m = float(x.mid())
        out[e] = m
        rad += up(x - arb(m))
    return out, rad


def energy(S, V):
    P = V["P"]
    E = arb_poly([0])
    for u in range(12):
        for v in NB[u]:
            if u < v:
                for j in range(3):
                    E = E + P[12 * j + u] * P[12 * j + v]
        E = E - S.h * P[24 + u]
    for i in range(36, S.n):
        E = E + P[i] * V["G"][i]
    w = V["w"]
    n = S.n
    r = V["r"]
    D = absum(V["D"], n, len(S.mon))
    c3 = (0.5 * w[36:48] * (w[:12] ** 2 + w[12:24] ** 2 + w[24:36] ** 2)).sum()
    return E, (0.5 * (w @ D @ w) * r * r + 2 * c3 * r**3) * (1 + 1e-12)


def fam3(hc, hr, VAL={}):
    """4-theta state on the slab: own Newton for (c,s,mu) in arb polynomials of t0 (degree 6)"""
    Jt = [[0, 1, 2, 2], [1, 2, 0, 2], [2, 0, 2, 1], [2, 2, 1, 0]]
    Kt = [[0, -1, -1, 1], [-1, -1, 0, -1], [-1, 0, -1, -1], [1, -1, -1, 0]]
    jt, kt = np.array(Jt, float), np.array(Kt, float)
    x = np.r_[-0.7946545, -0.1875925, 0.1875925, 0.7946545]
    x = np.r_[x, np.sqrt(1 - x * x), np.full(4, 5**0.5)]

    def Jac(x):
        J = np.zeros((12, 12))
        J[:4, :4] = jt + np.diag(x[8:])
        J[4:8, 4:8] = kt + np.diag(x[8:])
        J[:4, 8:] = J[8:, :4] = np.diag(x[:4])
        J[4:8, 8:] = J[8:, 4:8] = np.diag(x[4:8])
        return J

    for h in np.linspace(0, hc, int(hc / 0.1) + 2):
        for _ in range(9):
            x = x - np.linalg.solve(
                Jac(x),
                np.r_[
                    jt @ x[:4] + x[8:] * x[:4] - h, kt @ x[4:8] + x[8:] * x[4:8], 0.5 * (x[:4] ** 2 + x[4:8] ** 2 - 1)
                ],
            )
    Ji = np.linalg.inv(Jac(x))
    X = [arb_poly([float(c)]) for c in x]
    h = arb_poly([F_(hc), F_(hr)])

    def G(X):
        r = [sum((X[j] * Jt[i][j] for j in range(4)), X[8 + i] * X[i] - h) for i in range(4)] + [
            sum((X[4 + j] * Kt[i][j] for j in range(4)), X[8 + i] * X[4 + i]) for i in range(4)
        ]
        return r + [(X[i] * X[i] + X[4 + i] * X[4 + i] - 1) * arb(0.5) for i in range(4)]

    co = lambda p, k: p[k] if k < p.length() else arb(0)
    for it in range(10):
        g = G(X)
        X = [
            arb_poly(
                [
                    float((co(X[i], k) - sum((F_(Ji[i, j]) * co(g[j], k) for j in range(12)), arb(0))).mid())
                    for k in range(7)
                ]
            )
            for i in range(12)
        ]
    g = G(X)
    y = max(
        sum(up(sum((F_(Ji[i, j]) * co(g[j], k) for j in range(12)), arb(0))) for k in range(13)) for i in range(12)
    )
    B = np.zeros((12, 12))
    xm = np.array([[float(co(X[i], k).mid()) for i in range(12)] for k in range(7)])
    for k in range(7):
        J = Jac(xm[k])
        if k:
            J[:4, :4] -= jt
            J[4:8, 4:8] -= kt
        B += abs(Ji @ J - (np.eye(12) if k == 0 else 0)) + 1e-13
    Z1 = B.sum(1).max() * (1 + 1e-12)
    Z2 = abs(Ji).sum(1).max() * (1 + 1e-12)
    assert Z1 < 1
    r = 2 * y / (1 - Z1) + 1e-40
    assert (y + Z1 * r + Z2 * r * r) * (1 + 1e-12) <= r and Z1 + 2 * Z2 * r < 1
    E = (
        sum(
            (X[i] * X[j] * Jt[i][j] + X[4 + i] * X[4 + j] * Kt[i][j] for i in range(4) for j in range(4)),
            arb_poly([0]),
        )
        * arb(0.5)
        - sum((h * X[i] for i in range(4)), arb_poly([0]))
        + sum((X[8 + i] * g[8 + i] for i in range(4)), arb_poly([0]))
    )
    err = (0.5 * sum(up(c) for p in X for c in p.coeffs()) * 3 + 30) * 3 * r * r
    return X, r, E * 3, 3 * err


def deriv(c, j):
    o = {}
    for k, x in c.items():
        if k[j]:
            l = list(k)
            l[j] -= 1
            o[tuple(l)] = x * k[j]
    return o


def grid(c, T, lo0, n):
    """values at the centres of n^3 cells, sum |dc/dt_j| rho_j and an allowance for rounding"""
    ks = np.array(list(c))
    v = np.array(list(c.values()))
    a = lo0 + (1 - lo0) * (np.arange(n) + 0.5) / n
    b = T * (2 * np.arange(n) + 1 - n) / n
    pw = [t[:, None] ** np.arange(ks.max() + 1) for t in (a, b, b)]
    t = np.zeros((n, n, n))
    m = [p[:, ks[:, i]] for i, p in enumerate(pw)]
    t = np.einsum("ak,bk,ck,k->abc", m[0], m[1], m[2], v, optimize=["einsum_path", (0, 3), (0, 1, 2)])
    rho = ((1 - lo0) / 2 / n, T / n, T / n)
    L = 0.0
    for j in range(3):
        L += rho[j] * sum(abs(x) * T ** (k[1] + k[2]) for k, x in deriv(c, j).items())
    return t, (L + 1e-12 * abs(v).sum()) * (1 + 1e-9)


def Ppatch(row, F3, ax, mode):
    box = tuple(row[:6])
    H = row[6] == 1
    X0 = start(box[0], box[2], box[4])
    X3, r3, E3, e3 = F3
    if H:
        sg = np.array([float(X3[4 + ax["lay"][v]][0].mid()) for v in range(12)])
        xh = sg * ax["cf"]
        yh = sg * ax["sf"]
        z = ((X0[:12] + 1j * X0[12:24]) * np.conj(xh + 1j * yh)).sum()
        z = np.conj(z) / abs(z)
        c = (X0[:12] + 1j * X0[12:24]) * z
        X0[:12], X0[12:24] = c.real, c.imag
        c = (X0[48] + 1j * X0[49]) * z
        X0[48], X0[49] = c.real, c.imag
    else:
        xh, yh = X0[:12].copy(), X0[12:24].copy()
    X0 = np.r_[X0[:50], 0.0]
    S = Prob(3, 6, 2, box, (xh, yh))
    V = validate(S, X0)
    if V is None:
        return "newton"
    if not gaugeok(S, V):
        return "gauge"
    if not positive(S, V["P"], V["r"], S.m):
        return "psd"
    X = V["X"]
    low = [abs(X[i, 0]) - abs(X[i, 1:]).sum() - V["r"] for v in range(8) for i in (v, 12 + v)]
    if not max(low) > 1e-9:
        return "collinear"
    a = sum((S.m[v] * V["P"][24 + v] for v in range(12)), arb_poly([0]))
    c, rad = mono(S, a, 7)
    g = [c.get(k, 0.0) for k in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))]
    dev = sum(abs(x) for k, x in c.items() if sum(k) > 1) + rad + 12 * V["r"]
    if not abs(g[0] - row[7]) + sum(abs(x - y) for x, y in zip(g[1:], row[8:11])) + dev <= row[11] + 0.1:
        return "alpha record"  # glue.py has a margin of .245
    E, e = energy(S, V)
    c, rad = mono(S, E - E3, 18)
    err = (e + e3 + rad) * (1 + 1e-9)
    T = 2 / 3 * (1 + 1e-15)
    lo0 = -1.0
    if mode == "z":
        if not max([abs(x) for k, x in c.items() if k[0] < 6] + [0]) < 1e-9:
            return "low order"
        c = {(k[0] - 6, k[1], k[2]): x for k, x in c.items() if k[0] >= 6}
        lo0 = 0.0
    if not H:
        for n in (8, 16):
            t, L = grid(c, T, lo0, n)
            if t.min() - L - err > 0:
                return "ok"
        return "positivity"
    fac = max(
        [n * (n - 1) * T ** (n - 2) for n in range(2, 60)] + [max(n * T ** (n - 1) for n in range(1, 60)) ** 2]
    ) * (1 + 1e-9)
    du = deriv(c, 1)
    dw = deriv(c, 2)
    for n in (6, 12, 20):
        (a_, la), (b_, lb), (c_, lc) = (grid(deriv(p, j), T, lo0, n) for p, j in ((du, 1), (du, 2), (dw, 2)))
        a_ = a_ - la - fac * err
        c_ = c_ - lc - fac * err
        b_ = abs(b_) + lb + fac * err
        if a_.min() > 0 and c_.min() > 0 and (a_ * c_ * (1 - 1e-12) - b_ * b_ * (1 + 1e-12)).min() > 0:
            break
    else:
        return "hessian"
    ur, wr = box[3] / 1.5, box[5] / 1.5
    if box[2] - ur <= ax["u3f"] and box[2] + ur >= ax["u3f"] and box[4] - wr <= 0:
        rp = 0.99 * (1 - V["Z1"]) / (2 * V["Z2"])
        t1 = (ax["u3"] - F_(box[2])) / F_(box[3])
        t2 = -F_(box[4]) / F_(box[5])
        assert abs(t1) <= 1 and abs(t2) <= 1
        for i in range(51):
            s = [arb(0)] * 7
            for k, m in enumerate(S.mon):
                s[m[0]] += F_(X[i, k]) * t1 ** m[1] * t2 ** m[2]
            if i < 48:
                l = ax["lay"][i % 12]
                q = X3[[4 + l, 4 + l, l, 8 + l][i // 12]]
                f = [ax["c"][i % 12], ax["s"][i % 12], arb(1), arb(1)][i // 12]
                for k in range(q.length()):
                    s[k] -= q[k] * f
            if not sum(up(x) for x in s) + (r3 if i < 48 else 0) <= rp * V["w"][i] * (1 - 1e-9):
                return "axis"
        return "ok-axis"
    return "ok"


def axis():
    u3 = 1 / (phi * phi)
    l = (1 + u3 * u3).sqrt()
    a = dict(u3=u3, u3f=float(u3.mid()), c=[], s=[], m=[])
    z = []
    for v in range(12):
        p = (Nr[v][0] - Nr[v][2] * u3) / l
        q = Nr[v][1]
        r = (p * p + q * q).sqrt()
        a["c"].append(p / r)
        a["s"].append(q / r)
        a["m"].append(Nr[v][0] * u3 + Nr[v][2])
        z.append(float(a["m"][-1].mid()))
    o = np.argsort(z)
    a["lay"] = np.empty(12, int)
    a["lay"][o] = np.arange(12) // 3
    a["cf"] = np.array([float(x.mid()) for x in a["c"]])
    a["sf"] = np.array([float(x.mid()) for x in a["s"]])
    return a


def runP(k, step, off):
    Q, f = pslab(k)
    mode = S["P"][k][2]
    ax = axis()
    t = time.time()
    F3 = fam3(f[0], f[1])
    cnt = {}
    X3, r3, _, _ = F3
    P = (
        [X3[4 + ax["lay"][v]] * ax["c"][v] for v in range(12)]
        + [X3[4 + ax["lay"][v]] * ax["s"][v] for v in range(12)]
        + [X3[ax["lay"][v]] for v in range(12)]
        + [X3[8 + ax["lay"][v]] for v in range(12)]
    )
    fine = positive(None, P, r3, [arb_poly([x]) for x in ax["m"]])
    lowb = lambda p: p[0] - arb(sum(up(p[i]) for i in range(1, p.length())) + 2 * r3)
    fine &= bool(lowb(X3[2]) > 0 and lowb(X3[3] - X3[2]) > 0 and lowb(X3[6]) > 0 and lowb(X3[7]) > 0)
    cnt["family " + ("ok" if fine else "BAD")] = 1
    a = sum((P[24 + v] * ax["m"][v] for v in range(12)), arb_poly([0]))
    d = (
        abs(float(a[0].mid()) - f[4])
        + abs(float(a[1].mid()) - f[5])
        + sum(up(a[i]) for i in range(2, a.length()))
        + 12 * r3
    )
    assert d <= f[6] + 1e-4
    for i, q in enumerate(Q):
        if i % step != off and q[6] == 0:
            continue
        r = Ppatch(q, F3, ax, mode)
        cnt[r] = cnt.get(r, 0) + 1
        if not r.startswith("ok"):
            print("P slab", k, q, r, flush=True)
    s = f"P slab {k} every {step}: {cnt} {time.time() - t:.1f} s"
    print(s, flush=True)
    return set(cnt) <= {"ok", "ok-axis", "family ok"} and cnt.get("ok-axis", 0) >= 1


if __name__ == "__main__":
    w = sys.argv[1]
    ks = range(len(S[w])) if sys.argv[2] == "all" else list(map(int, sys.argv[2].split(",")))
    st = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    off = int(sys.argv[4]) if len(sys.argv) > 4 else None
    ok = all([(runT if w == "T" else runP)(k, st, k % st if off is None else off) for k in ks])
    print("CHECK", w, sys.argv[2], "every", st, "OK" if ok else "FAILED")
