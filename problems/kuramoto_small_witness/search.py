"""Search for small witnesses: twisted states on clique blow-ups of circulants (numpy floats).

Run from the repo root:
    python3 problems/kuramoto_small_witness/search.py            # writes result.json
    python3 problems/kuramoto_small_witness/search.py --exhaustive 26 2/3

Family: G = C_n(S)[K_m] (vertex (j,i) ~ (j',i') iff j = j', i != i' or j'-j in S), phases
2 pi q j / n. By Cayley-graph characters the nontrivial Hessian eigenvalues are
m * sum_{k in S} cos(2 pi q k/n)(1 - cos(2 pi p k/n)), p = 1..n-1, and, when m >= 2,
m * (1 + sum_{k in S} cos(2 pi q k/n)). mu = (m(|S|+1) - 1)/(nm - 1).
Floats here are evidence only; verify.py re-checks every witness exactly.

Second family (session 2026-12-13): Cayley graphs Cay(A, C) on abelian A = Z_n1 x ... with
phases 2 pi chi(x), chi: A -> Z_k a homomorphism (k phase classes, partial blocks allowed).
Every symmetric C gives an equilibrium; the Hessian eigenvalue at character psi is
sum_{g in C} c_g (1 - Re psi(g)), c_g = cos 2 pi chi(g), linear in C. Writing C = A - 0 - D,
only elements with c_g < 0 are worth removing. Modes:
    --cayley-exact N0 N1 r      exhaustive branch and bound over all A of order N, all chi, all D
    --cayley-sweep N0 N1 r      greedy with restarts (not exhaustive), groups passing the bound
    --knapsack                  bound mu < 1 - beta_k/k from the character chi (see RESULT.md)
    --count-bound r N0 N1       session 3: class-count relaxation over the characters chi^j
                                (group-independent); prints every (N, k) it cannot rule out
"""

from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

OUT = Path(__file__).with_name("result.json")
THRESHOLDS = [Fraction(2, 3), Fraction(17, 25)]


def sym(n: int, half) -> list[int]:
    return sorted(set(half) | {(n - h) % n for h in half})


def margins(n: int, S: list[int], q: int = 1) -> tuple[float, float]:
    """(min quotient eigenvalue per unit m, transverse eigenvalue per unit m)."""
    k = np.array(S)
    c = np.cos(2 * np.pi * q * k / n)
    p = np.arange(1, n)[:, None]
    lam = (c[None, :] * (1 - np.cos(2 * np.pi * p * k[None, :] / n))).sum(1).min()
    return float(lam), float(1 + c.sum())


def smallest_m(n: int, size: int, r: Fraction, need_transverse_ok: bool) -> int | None:
    """Least m with (m(size+1)-1)/(nm-1) > r (m = 1 is the plain circulant)."""
    if Fraction(size, n - 1) > r:
        return 1
    if not need_transverse_ok or Fraction(size + 1, n) <= r:
        return None
    m = 2
    while not Fraction(m * (size + 1) - 1, n * m - 1) > r:
        m += 1
    return m


def knn_best(r: Fraction, nmax: int = 400):
    """Smallest N over k-nearest-neighbour rings (q = 1) and their clique blow-ups."""
    best = None
    for n in range(4, nmax):
        for k in range(1, (n - 1) // 2 + 1):
            S = sym(n, range(1, k + 1))
            if Fraction(len(S) + 1, n) <= r:
                continue
            lam, tr = margins(n, S)
            if lam <= 1e-9:
                continue
            m = smallest_m(n, len(S), r, tr > 1e-9)
            if m and (best is None or n * m < best[0]):
                best = (n * m, n, m, S)
    return best


def exhaustive(nmax: int, r: Fraction):
    """All symmetric S and q for n < nmax; return the smallest N found (or None)."""
    best = None
    for n in range(4, nmax):
        half = list(range(1, n // 2 + 1))
        for size in range(len(half), 0, -1):
            for H in itertools.combinations(half, size):
                S = sym(n, H)
                if Fraction(len(S) + 1, n) <= r:
                    continue
                for q in range(1, n // 2 + 1):
                    lam, tr = margins(n, S, q)
                    if lam <= 1e-9:
                        continue
                    m = smallest_m(n, len(S), r, tr > 1e-9)
                    if m and (best is None or n * m < best[0]):
                        best = (n * m, n, m, S, q)
    return best


# ---------------------------------------------------------------- Cayley, few phase classes
EPS = 1e-4  # required numerical gap


def groups(N: int, maxrank: int = 3) -> list[list[int]]:
    """Abelian groups of order N as invariant-factor lists n1 | n2 | ..."""
    out = []

    def rec(rem, prev, acc):
        if rem == 1:
            out.append(acc)
            return
        for d in range(2, rem + 1):
            if rem % d == 0 and (prev is None or d % prev == 0) and (rem // d == 1 or (rem // d) % d == 0):
                if len(acc) < maxrank:
                    rec(rem // d, d, acc + [d])

    rec(N, None, [])
    return out


def cay_setup(ns, chi):
    E = np.array(list(itertools.product(*[range(n) for n in ns])), dtype=np.int64).reshape(-1, len(ns))
    L = int(np.lcm.reduce(ns))
    w = np.array([L // n for n in ns])
    ph = (E * np.array(chi) * w).sum(1) % L
    k = L // int(np.gcd.reduce(np.append(ph, L)))
    c = np.cos(2 * np.pi * ph / L)
    cosgp = np.cos(2 * np.pi * (((E * w) @ E.T) % L) / L)  # [g, p]
    lf = (c[:, None] * (1 - cosgp)).sum(0)  # eigenvalues of the complete graph
    idx = {tuple(e): i for i, e in enumerate(E)}
    orb, seen = [], set()
    for i in np.nonzero(c < -1e-12)[0]:
        if i not in seen:
            o = sorted({int(i), idx[tuple((-E[i]) % np.array(ns))]})
            seen.update(o)
            orb.append(o)
    G = np.array([-(c[o][:, None] * (1 - cosgp[o])).sum(0)[1:] for o in orb]).reshape(len(orb), -1)
    need = EPS - lf[1:]  # removing D must lift every nontrivial eigenvalue above EPS
    return E, k, orb, G, np.array([len(o) for o in orb]), need


def chis(ns):
    seen = set()
    for chi in itertools.product(*[range(n) for n in ns]):
        if any(chi) and tuple((-a) % n for a, n in zip(chi, ns)) not in seen:
            E, k, orb, G, sz, need = cay_setup(ns, chi)
            if k >= 3 and k != 4 and tuple((-a) % n for a, n in zip(chi, ns)) not in seen:
                seen.add(tuple(chi))  # chi and -chi give the same graphs and spectra
                yield chi, (E, k, orb, G, sz, need)


def cay_exact(data, Dmax):
    """Least |D| <= Dmax (branch and bound, exhaustive), or None."""
    E, k, orb, G, sz, need = data
    order = np.argsort(-G.max(1) / sz)
    G, sz = G[order], sz[order]
    suf = np.zeros((len(G) + 1, G.shape[1]))
    for i in range(len(G) - 1, -1, -1):
        suf[i] = np.maximum(suf[i + 1], G[i])
    best = [Dmax + 1]

    def dfs(i, acc, size):
        if (acc > need).all():
            best[0] = size
            return
        room = best[0] - 1 - size
        if i == len(G) or room <= 0 or ((suf[i] * room) < need - acc).any():
            return
        if sz[i] <= room:
            dfs(i + 1, acc + G[i], size + sz[i])
        dfs(i + 1, acc, size)

    dfs(0, np.zeros(G.shape[1]), 0)
    return best[0] if best[0] <= Dmax else None


def cay_greedy(data, restarts=100, seed=1):
    """Heuristic least |D|: start from all negative elements, drop orbits while feasible."""
    E, k, orb, G, sz, need = data
    if not len(orb) or not (G.sum(0) > need).all():
        return None
    rng = np.random.default_rng(seed)
    best = None
    for rs in range(restarts):
        x, acc = np.ones(len(orb), bool), G.sum(0)
        order = rng.permutation(len(orb)) if rs else np.argsort(G.max(1) / sz)
        changed = True
        while changed:
            changed = False
            for i in order:
                if x[i] and (acc - G[i] > need).all():
                    x[i], acc, changed = False, acc - G[i], True
        if best is None or sz[x].sum() < best[0]:
            best = (int(sz[x].sum()), sorted(g for i in np.nonzero(x)[0] for g in orb[i]))
    return best


def beta(k: int, per: float = 1.0) -> float:
    """Fractional knapsack: least |D|/(N/k) with sum_D (-c)(1-c) >= N/2 (character chi)."""
    w = sorted((-np.cos(2 * np.pi * t / k) * (1 - np.cos(2 * np.pi * t / k)) for t in range(k)), reverse=True)
    need, tot = k / 2, 0.0
    for x in w:
        if x <= 0:
            return float("inf")
        if x >= need:
            return tot + need / x
        need, tot = need - x, tot + 1
    return float("inf")


def cay_witness(ns, chi, r: Fraction) -> dict:
    data = cay_setup(ns, chi)
    size, D = cay_greedy(data, restarts=300)
    E = data[0]
    C = [E[g].tolist() for g in range(1, len(E)) if g not in set(D)]
    assert Fraction(len(C), len(E) - 1) > r
    return {"group": ns, "chi": list(chi), "conn": C, "threshold": {"num": r.numerator, "den": r.denominator}}


def cayley_scan(N0: int, N1: int, r: Fraction, exact: bool) -> None:
    for N in range(N0, N1 + 1):
        Dmax = -int(-(1 - r) * (N - 1) // 1) - 1  # |D| < (1 - r)(N - 1)
        for ns in groups(N):
            for chi, data in chis(ns):
                if (N / data[1]) * beta(data[1]) > Dmax + 1e-9:
                    continue  # the knapsack bound rules this k out
                got = cay_exact(data, Dmax) if exact else (lambda b: b and b[0] <= Dmax and b[0])(cay_greedy(data))
                if got:
                    print(f"FOUND N={N} group={ns} chi={chi} k={data[1]} |D|={got} mu={Fraction(N - 1 - got, N - 1)}")
                    return
    print(f"none for {N0} <= N <= {N1} at mu > {r}")


# ---------------------------------------------------------------- class-count relaxation (session 3)
NONEXISTENCE = [(2, 194, Fraction(17, 25)), (2, 43, Fraction(2, 3)), (2, 207, Fraction(681, 1000))]


def count_feasible(N: int, k: int, r: Fraction) -> bool:
    """Float DFS: is there a class-count vector n_t (t in Z_k, n_t = n_-t, n_t <= N/k, n_0 <= N/k - 1)
    with sum n_t >= floor(r (N-1)) + 1 and lambda_j = sum_t n_t c_t (1 - c_jt) > 0 for j = 1..k/2?
    Classes with c_t >= 0 are fixed at their maximum (that only raises every lambda_j)."""
    m, H = N // k, k // 2
    c = np.cos(2 * np.pi * np.arange(k) / k)
    mult = [1 if t == 0 or 2 * t == k else 2 for t in range(H + 1)]
    cap = [m - 1 if t == 0 else m for t in range(H + 1)]
    coef = [[mult[t] * c[t] * (1 - c[(j * t) % k]) for t in range(H + 1)] for j in range(1, H + 1)]
    fixed = [t for t in range(H + 1) if 4 * t <= k]
    free = [t for t in range(H + 1) if 4 * t > k]
    T = int(r * (N - 1) // 1) + 1

    def dfs(i, lam, deg):
        need = T - deg
        for a, row in enumerate(coef):  # fractional knapsack: least penalty for `need` more units
            p, rest = 0.0, need
            for w, u in sorted((-row[t] / mult[t], mult[t] * cap[t]) for t in free[i:]):
                if rest <= 0:
                    break
                p, rest = p + w * min(u, rest), rest - min(u, rest)
            if rest > 0 or lam[a] - p <= 1e-12:
                return False
        if need <= 0:
            return True
        t = free[i]
        return any(dfs(i + 1, [lam[a] + coef[a][t] * v for a in range(len(coef))], deg + mult[t] * v) for v in range(cap[t], -1, -1))

    lam = [sum(row[t] * cap[t] for t in fixed) for row in coef]
    return dfs(0, lam, sum(mult[t] * cap[t] for t in fixed))


def count_scan(r: Fraction, N0: int, N1: int) -> list[tuple[int, int]]:
    return [(N, k) for N in range(N0, N1 + 1) for k in range(2, N + 1) if N % k == 0 and count_feasible(N, k, r)]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] in ("--cayley-exact", "--cayley-sweep"):
        cayley_scan(int(args[1]), int(args[2]), Fraction(args[3]), args[0] == "--cayley-exact")
        return 0
    if args and args[0] == "--count-bound":
        print(count_scan(Fraction(args[1]), int(args[2]), int(args[3])) or "none")
        return 0
    if args and args[0] == "--knapsack":
        for k in range(3, 31):
            print(k, "mu <", round(1 - beta(k) / k, 5) if k != 4 else "flat (chi^2 eigenvalue 0)")
        return 0
    if args and args[0] == "--exhaustive":
        print(exhaustive(int(args[1]), Fraction(args[2])))
        return 0
    witnesses = []
    for r in THRESHOLDS:
        N, n, m, S = knn_best(r)
        print(f"mu > {r}: N = {N} (n = {n}, m = {m}, |S| = {len(S)})")
        witnesses.append({"n": n, "m": m, "q": 1, "S": S, "threshold": {"num": r.numerator, "den": r.denominator}})
    print("mu > 11/16:", knn_best(Fraction(11, 16)))
    for ns, chi, r in (([195], (15,), Fraction(17, 25)), ([2, 2, 52], (0, 0, 4), Fraction(681, 1000))):
        witnesses.append(cay_witness(ns, chi, r))
        print(f"Cayley 13 classes on {ns}: N = {len(witnesses[-1]['conn']) and int(np.prod(ns))}, mu > {r}")
    none = [
        {"family": "homomorphic_cayley", "N_min": a, "N_max": b, "threshold": {"num": r.numerator, "den": r.denominator}}
        for a, b, r in NONEXISTENCE
        if not count_scan(r, a, b)
    ]
    OUT.write_text(json.dumps({"witnesses": witnesses, "nonexistence": none}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
