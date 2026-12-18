"""Find and certify T- or O-symmetric spherical t-designs on S^2 at Gräf's symmetric sizes.

Run from the repo root:
    uv run python problems/symmetric_spherical_designs/search.py G t [STARTS] [SEED]
    (G = T or O; the design is k generic G-orbits, N = |G| k, with k half the number of
    invariant equations, so the system is square)

Method (see STATEMENT.md):
1. numpy: minimize the design energy A_t(X) = sum_{x,y in X} sum_{l=1..t} (2l+1) P_l(x.y)
   over the k orbit representatives (own L-BFGS), from random starts. A_t >= 0, with
   equality iff X is a t-design. This start is what made t >= 20 reachable: Levenberg-
   Marquardt from random points alone stalls in local minima.
2. numpy: Levenberg-Marquardt on the square invariant system (Sobolev's theorem): for each
   product q of the invariant generators with 1 <= deg q <= t, sum_i q(p_i) = k mean_{S^2}(q).
3. mpmath (80 digits): Newton; the centre is rounded to dyadic (u, v) with denominator 2^300.
4. mpmath.iv (400 bits): Krawczyk test on the box of half-width 2^-90 in stereographic (u, v).
Writes certificates/<G><t>.json if the test passes. verify.py re-checks it by another method.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import permutations
from math import prod
from pathlib import Path

import numpy as np
from mpmath import iv, mp

HERE = Path(__file__).parent
DEN_LOG2 = 300


def _perm_sign(p: tuple[int, ...]) -> int:
    s = 1
    for i in range(3):
        for j in range(i + 1, 3):
            if p[i] > p[j]:
                s = -s
    return s


def group(name: str) -> list[tuple[tuple[int, ...], tuple[int, int, int]]]:
    """rotations as (perm, signs): p -> (s0 p[perm0], s1 p[perm1], s2 p[perm2])."""
    out = []
    for perm in permutations(range(3)):
        for s in [(a, b, c) for a in (1, -1) for b in (1, -1) for c in (1, -1)]:
            if _perm_sign(perm) * s[0] * s[1] * s[2] != 1:
                continue
            if name == "T" and _perm_sign(perm) != 1:
                continue
            out.append((perm, s))
    return out


def _pmul(p: dict, q: dict) -> dict:
    r: dict = {}
    for a, ca in p.items():
        for b, cb in q.items():
            key = (a[0] + b[0], a[1] + b[1], a[2] + b[2])
            r[key] = r.get(key, 0) + ca * cb
    return {key: v for key, v in r.items() if v}


_D = _pmul(
    _pmul({(2, 0, 0): 1, (0, 2, 0): -1}, {(0, 2, 0): 1, (0, 0, 2): -1}),
    {(0, 0, 2): 1, (2, 0, 0): -1},
)
_XYZ = {(1, 1, 1): 1}
_Q4 = {(4, 0, 0): 1, (0, 4, 0): 1, (0, 0, 4): 1}
# invariant generators (two primary, one secondary) as (degree, polynomial)
GENS = {
    "T": [(3, _XYZ), (4, _Q4), (6, _D)],
    "O": [(4, _Q4), (6, {(2, 2, 2): 1}), (9, _pmul(_XYZ, _D))],
}


class QS:
    """a + b sqrt(5) with rational a, b (exact)."""

    __slots__ = ("a", "b")

    def __init__(self, a, b=0) -> None:
        self.a, self.b = Fraction(a), Fraction(b)

    @staticmethod
    def lift(x) -> QS:
        return x if isinstance(x, QS) else QS(x)

    def __add__(self, o) -> QS:
        o = QS.lift(o)
        return QS(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o) -> QS:
        o = QS.lift(o)
        return QS(self.a - o.a, self.b - o.b)

    def __rsub__(self, o) -> QS:
        return QS.lift(o) - self

    def __mul__(self, o) -> QS:
        o = QS.lift(o)
        return QS(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __neg__(self) -> QS:
        return QS(-self.a, -self.b)

    def __pow__(self, n: int) -> QS:
        r = QS(1)
        for _ in range(n):
            r = r * self
        return r

    def inv(self) -> QS:
        n = self.a * self.a - 5 * self.b * self.b
        return QS(self.a / n, -self.b / n)

    def __bool__(self) -> bool:
        return bool(self.a or self.b)

    def __eq__(self, o) -> bool:
        o = QS.lift(o)
        return self.a == o.a and self.b == o.b

    def to(self, ctx):
        """value in the arithmetic of ctx (float, mp or iv)."""
        if ctx is Float:
            return float(self.a) + float(self.b) * 5**0.5
        a = ctx.mpf(self.a.numerator) / self.a.denominator
        b = ctx.mpf(self.b.numerator) / self.b.denominator
        return a + b * ctx.sqrt(5)


PHI = QS(Fraction(1, 2), Fraction(1, 2))
IPHI = PHI - 1


def _linprod(forms) -> dict:
    out = {(0, 0, 0): QS(1)}
    for f in forms:
        out = _pmul(out, {(1, 0, 0): QS.lift(f[0]), (0, 1, 0): QS.lift(f[1]), (0, 0, 1): QS.lift(f[2])})
    return out


def _cyc(v):
    return [v, (v[2], v[0], v[1]), (v[1], v[2], v[0])]


# icosahedron for the I below: vertices (0, +-phi, +-1) and cyclic shifts
ICO_AXES = [w for v in [(0, PHI, 1), (0, PHI, -1)] for w in _cyc(v)]
DOD_AXES = [(1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)] + [
    w for v in [(0, IPHI, PHI), (0, IPHI, -PHI)] for w in _cyc(v)
]
MID_AXES = [(1, 0, 0), (0, 1, 0), (0, 0, 1)] + [
    w
    for v in [(1, PHI, PHI * PHI), (1, -1 * PHI, PHI * PHI), (-1, PHI, PHI * PHI), (1, PHI, -1 * PHI * PHI)]
    for w in _cyc(v)
]
GENS["I"] = [(6, _linprod(ICO_AXES)), (10, _linprod(DOD_AXES)), (15, _linprod(MID_AXES))]
# the I designs also contain the 12 icosahedron vertices (one fixed orbit)
VERTICES = [w for v in ICO_AXES for w in (v, tuple(-1 * c for c in v))]


def exps(G: str, t: int) -> list[tuple[int, int, int]]:
    (d1, _), (d2, _), (d3, _) = GENS[G]
    return sorted(
        (a, b, c)
        for c in range(2)
        for b in range(t // d2 + 1)
        for a in range(t // d1 + 1)
        if 1 <= a * d1 + b * d2 + c * d3 <= t
    )


def means(G: str, t: int) -> list[Fraction]:
    def df(n: int) -> int:
        return prod(range(n, 0, -2)) if n > 0 else 1

    gens = [g for _, g in GENS[G]]
    out = []
    for e in exps(G, t):
        p = {(0, 0, 0): 1}
        for r in range(3):
            for _ in range(e[r]):
                p = _pmul(p, gens[r])
        out.append(
            sum(
                (
                    co * Fraction(df(a - 1) * df(b - 1) * df(c - 1), df(a + b + c + 1))
                    for (a, b, c), co in p.items()
                    if a % 2 == 0 and b % 2 == 0 and c % 2 == 0
                ),
                Fraction(0),
            )
        )
    return out


def order(G: str) -> int:
    return {"T": 12, "O": 24, "I": 60}[G]


def extra_points(G: str) -> int:
    return len(VERTICES) if G == "I" else 0


def targets(G: str, t: int) -> list:
    """exact right-hand sides: sum over the k orbit representatives of q must equal this."""
    E = exps(G, t)
    k = len(E) // 2
    mus = means(G, t)
    if G != "I":
        return [k * mu for mu in mus]
    n = order(G) * k + len(VERTICES)
    gens = [g for _, g in GENS[G]]
    degs = [d for d, _ in GENS[G]]
    norm2 = PHI + 2  # |vertex|^2
    out = []
    for e, mu in zip(E, mus):
        d = sum(e[r] * degs[r] for r in range(3))
        c = QS(0)
        if d % 2 == 0:
            for v in VERTICES:
                val = QS(1)
                for r in range(3):
                    gv = sum((co * v[0] ** m[0] * v[1] ** m[1] * v[2] ** m[2] for m, co in gens[r].items()), QS(0))
                    for _ in range(e[r]):
                        val = val * gv
                c = c + val
            for _ in range(d // 2):
                c = c * norm2.inv()
        out.append((n * QS.lift(mu) - c) * Fraction(1, order(G)))
    return out


def _conv(c, ctx):
    if isinstance(c, QS):
        return c.to(ctx)
    return c


def _grad(p: dict) -> list[dict]:
    out = []
    for r in range(3):
        g = {}
        for m, c in p.items():
            if m[r]:
                mm = list(m)
                mm[r] -= 1
                g[tuple(mm)] = c * m[r]
        out.append(g)
    return out


def _ev(p: dict, x, y, z, one):
    total = one * 0
    for (a, b, c), co in p.items():
        total += co * x**a * y**b * z**c
    return total


def system(ctx, X, E, k, G):
    """residual sums and Jacobian w.r.t. (u_i, v_i) in the arithmetic of ctx."""
    gens = [g for _, g in GENS[G]]
    grads = [_grad(g) for g in gens]
    gens = [{key: _conv(c, ctx) for key, c in g.items()} for g in gens]
    grads = [[{key: _conv(c, ctx) for key, c in gr.items()} for gr in grs] for grs in grads]
    m = len(E)
    one = ctx.mpf(1)
    top = [max(e[r] for e in E) for r in range(3)]
    R = [one * 0] * m
    J = [[one * 0] * (2 * k) for _ in range(m)]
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
        F = [_ev(g, x, y, z, one) for g in gens]
        DF = [[_ev(gr[r], x, y, z, one) for r in range(3)] for gr in grads]
        pw = [[one] for _ in range(3)]
        for r in range(3):
            for _ in range(top[r]):
                pw[r].append(pw[r][-1] * F[r])
        for j, e in enumerate(E):
            R[j] += pw[0][e[0]] * pw[1][e[1]] * pw[2][e[2]]
            g = [one * 0] * 3
            for r in range(3):
                if e[r]:
                    w = e[r] * pw[r][e[r] - 1]
                    for s in range(3):
                        if s != r:
                            w = w * pw[s][e[s]]
                    g = [g[c] + w * DF[r][c] for c in range(3)]
            J[j][2 * i] += g[0] * xu + g[1] * yu + g[2] * zu
            J[j][2 * i + 1] += g[0] * xv + g[1] * yv + g[2] * zv
    return R, J


class Float:
    mpf = float


def matrices(G: str) -> np.ndarray:
    if G == "I":
        p = (1 + 5**0.5) / 2
        g5 = np.array([[1, p, p - 1], [-p, p - 1, 1], [p - 1, -1, p]]) / 2
        r3 = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)
        el, fr = [np.eye(3)], [np.eye(3)]
        while fr:
            new = []
            for a in fr:
                for g in (g5, r3):
                    c = a @ g
                    if not any(np.allclose(c, e) for e in el):
                        el.append(c)
                        new.append(c)
            fr = new
        assert len(el) == 60
        return np.array(el)
    out = []
    for perm, s in group(G):
        m = np.zeros((3, 3))
        for r in range(3):
            m[r, perm[r]] = s[r]
        out.append(m)
    return np.array(out)


def fixed_points(G: str) -> np.ndarray:
    if G != "I":
        return np.zeros((0, 3))
    V = np.array([[QS.lift(c).to(Float) for c in v] for v in VERTICES])
    return V / np.linalg.norm(V, axis=1)[:, None]


def energy(t: int, M: np.ndarray, x: np.ndarray, fixed: np.ndarray | None = None):
    """A_t of the union of the orbits of the rows of x (normalized), and its gradient."""
    P = x.reshape(-1, 3)
    nrm = np.linalg.norm(P, axis=1)
    U = P / nrm[:, None]
    GP = np.einsum("gab,jb->gja", M, U).reshape(-1, 3)
    Z = np.clip(U @ GP.T, -1, 1)
    p0, p1, d0, d1 = np.ones_like(Z), Z.copy(), np.zeros_like(Z), np.ones_like(Z)
    K, dK = 3 * Z, 3 * np.ones_like(Z)
    for n in range(1, t):
        p2 = ((2 * n + 1) * Z * p1 - n * p0) / (n + 1)
        d2 = d0 + (2 * n + 1) * p1
        p0, p1, d0, d1 = p1, p2, d1, d2
        K += (2 * n + 3) * p2
        dK += (2 * n + 3) * d2
    E = len(M) * K.sum()
    gU = 2 * len(M) * (dK @ GP)
    if fixed is not None and len(fixed):
        Zf = np.clip(GP @ fixed.T, -1, 1)
        q0, q1, e0, e1 = np.ones_like(Zf), Zf.copy(), np.zeros_like(Zf), np.ones_like(Zf)
        Kf, dKf = 3 * Zf, 3 * np.ones_like(Zf)
        for n in range(1, t):
            q2 = ((2 * n + 1) * Zf * q1 - n * q0) / (n + 1)
            e2 = e0 + (2 * n + 1) * q1
            q0, q1, e0, e1 = q1, q2, e1, e2
            Kf += (2 * n + 3) * q2
            dKf += (2 * n + 3) * e2
        E += 2 * Kf.sum()
        Zff = np.clip(fixed @ fixed.T, -1, 1)
        r0, r1 = np.ones_like(Zff), Zff.copy()
        E += 3 * Zff.sum()
        for n in range(1, t):
            r0, r1 = r1, ((2 * n + 1) * Zff * r1 - n * r0) / (n + 1)
            E += (2 * n + 3) * r1.sum()
        W = dKf.reshape(len(M), len(P), -1)
        gU += 2 * np.einsum("gjf,gab,fa->jb", W, M, fixed)
    gP = (gU - (gU * U).sum(1)[:, None] * U) / nrm[:, None]
    return E, gP.reshape(-1)


def lbfgs(f, x, iters=4000, mem=12):
    fx, g = f(x)
    S, Y = [], []
    for _ in range(iters):
        q = g.copy()
        al = []
        for s, y in reversed(list(zip(S, Y))):
            a = (s @ q) / (y @ s)
            al.append(a)
            q -= a * y
        if S:
            q *= (S[-1] @ Y[-1]) / (Y[-1] @ Y[-1])
        for (s, y), a in zip(zip(S, Y), reversed(al)):
            q += (a - (y @ q) / (y @ s)) * s
        d = -q
        if g @ d >= 0:
            d, S, Y = -g, [], []
        step = 1.0
        while True:
            xn = x + step * d
            fn, gn = f(xn)
            if fn <= fx + 1e-4 * step * (g @ d) or step < 1e-20:
                break
            step *= 0.5
        s, y = xn - x, gn - g
        if y @ s > 1e-300:
            S.append(s)
            Y.append(y)
            if len(S) > mem:
                S.pop(0)
                Y.pop(0)
        done = abs(fx - fn) < 1e-16 * max(1.0, abs(fx)) and np.abs(gn).max() < 1e-11
        x, fx, g = xn, fn, gn
        if done:
            break
    return x, fx


def to_uv(G: str, P: np.ndarray) -> np.ndarray:
    M = matrices(G)
    X = []
    for p in P:
        q = max(M @ (p / np.linalg.norm(p)), key=lambda w: w[2])
        X += [q[0] / (1 + q[2]), q[1] / (1 + q[2])]
    return np.array(X)


def lm(E, k, G, rhs, X, maxit=3000):
    def rj(X):
        R, J = system(Float, X, E, k, G)
        return np.array(R) - rhs, np.array(J)

    lam = 1e-2
    r, J = rj(X)
    f = r @ r
    for _ in range(maxit):
        A, g = J.T @ J, J.T @ r
        dX = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-12), -g)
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


def _exact_to(x, ctx):
    if isinstance(x, QS):
        return x.to(ctx)
    return ctx.mpf(x.numerator) / x.denominator


def certify(G: str, t: int, X0, E, k, rhs) -> dict | None:
    mp.dps = 80
    X = [mp.mpf(float(v)) for v in X0]
    for _ in range(40):
        R, J = system(mp, X, E, k, G)
        R = [R[j] - _exact_to(rhs[j], mp) for j in range(len(E))]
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
    Rm, _ = system(iv, Xm, E, k, G)
    Rm = [Rm[j] - _exact_to(rhs[j], iv) for j in range(len(E))]
    _, Jb = system(iv, Xb, E, k, G)
    _, Jc = system(mp, [mp.mpf(c.numerator) / c.denominator for c in cen], E, k, G)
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
        "group": G,
        "t": t,
        "k": k,
        "N": order(G) * k + extra_points(G),
        **({"vertex_orbit": 12} if G == "I" else {}),
        "den_log2": DEN_LOG2,
        "uv_num": nums,
        "search_krawczyk": "mpmath.iv 400 bits, box 2^-90 in (u, v)",
    }


def min_distance(G: str, X: np.ndarray) -> float:
    U, V = X[0::2], X[1::2]
    d = 1 + U * U + V * V
    P = np.stack([2 * U / d, 2 * V / d, (1 - U * U - V * V) / d], 1)
    pts = np.concatenate([np.einsum("gab,jb->gja", matrices(G), P).reshape(-1, 3), fixed_points(G)])
    D = np.sqrt(((pts[:, None] - pts[None]) ** 2).sum(-1))
    np.fill_diagonal(D, 9)
    return float(D.min())


def solve(G: str, t: int, X: np.ndarray) -> int:
    """certify a float solution X (stereographic, 2k numbers); used with saved starts."""
    E = exps(G, t)
    k = len(E) // 2
    rhs = targets(G, t)
    X, f = lm(E, k, G, np.array([float(_exact_to(v, mp)) for v in rhs]), np.array(X, float))
    cert = certify(G, t, X, E, k, rhs) if f < 1e-20 else None
    if not cert:
        return 1
    out = HERE / "certificates" / f"{G}{t:02d}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(cert) + "\n")
    print(f"{G} t = {t}: certified, written {out.name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    G, t = args[0], int(args[1])
    starts = int(args[2]) if len(args) > 2 else 50
    rng = np.random.default_rng(int(args[3]) if len(args) > 3 else 0)
    E = exps(G, t)
    if len(E) % 2:
        print(f"{G} t = {t}: {len(E)} equations, odd; no square system")
        return 1
    k = len(E) // 2
    rhs = targets(G, t)
    rhsf = np.array([float(_exact_to(v, mp)) for v in rhs])
    M = matrices(G)
    fixed = fixed_points(G)
    for trial in range(starts):
        x, a_t = lbfgs(lambda x: energy(t, M, x, fixed), rng.normal(size=3 * k))
        X, f = lm(E, k, G, rhsf, to_uv(G, x.reshape(-1, 3)))
        md = min_distance(G, X)
        print(
            f"{G} t = {t}, N = {len(M) * k + len(fixed)}, start {trial}: A_t {a_t:.1e}, "
            f"residual {f:.1e}, min distance {md:.4f}",
            flush=True,
        )
        if f < 1e-20 and md > 0.01:
            try:
                cert = certify(G, t, X, E, k, rhs)
            except ZeroDivisionError:
                cert = None
            if cert:
                out = HERE / "certificates" / f"{G}{t:02d}.json"
                out.parent.mkdir(exist_ok=True)
                out.write_text(json.dumps(cert) + "\n")
                print(f"{G} t = {t}: certified, written {out.name}")
                return 0
            print(f"{G} t = {t}: Krawczyk test failed at this solution")
    print(f"{G} t = {t}: no certified design in {starts} starts")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
