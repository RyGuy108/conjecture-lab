"""Search for PGL(2,q)-invariant colourings: lower bounds for R(s,t;4).

Run from the repo root, e.g.:
    uv run python problems/hypergraph_ramsey_lower/search.py --s 5 --t 5 --q 47
    uv run python problems/hypergraph_ramsey_lower/search.py --s 6 --t 6 --q 625 --frobenius

The points are the projective line PG(1,q) = F_q u {inf} (q a prime power; inf is stored
as the integer q). The colour of a 4-subset is a function tau of the class of its
cross-ratio, where the class of lambda in F_q \\ {0,1} is its orbit under the six
reorderings {l, 1/l, 1-l, 1/(1-l), l/(l-1), (l-1)/l}. Such a colouring is invariant under
PGL(2,q), which is 3-transitive on PG(1,q), so an m-subset (m >= 3) is monochromatic
somewhere iff some m-subset {inf, 0, 1} u T is. The search lists the set of classes met by
the 4-subsets of every such m-subset, for m = s (colour 0 must not fill it) and m = t
(colour 1 must not fill it), keeps the distinct sets, and asks CaDiCaL (python-sat) for
tau. With --frobenius (q = p^e, e > 1) tau must also be constant on the orbits of the
Frobenius x -> x^p on classes: a restriction of the search space only (a heuristic).

Other routes:
  --group psl   (q = 3 mod 4, where PSL(2,q) is 3-homogeneous so the same reduction holds)
                a finer class per 4-set: (cross-ratio, square class of det g) under PSL(2,q).
                Records of this kind are written with "colour0_pairs"; verify.py does not
                read them (none is claimed).
  --cnf F       write the CNF only, for the local search probsat.c (tabu mode: CB < 0).
  --from-model M --out R   turn a probsat.c model into a record.

The SAT solver runs in a child process killed at --timeout (python-sat's interrupt does not
stop CaDiCaL). A found colouring is written as JSON (see verify.py for the format): the
field (p, e and the reduction polynomial), (s, t), and the list of every lambda in
F_q \\ {0,1} with tau = 0. verify.py re-checks it independently.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
U1 = np.uint64(1)
U0 = np.uint64(0)
U64 = np.uint64(64)


# ---------------------------------------------------------------- finite fields


def prime_power(q: int) -> tuple[int, int]:
    for p in range(2, q + 1):
        if q % p == 0:
            e, r = 0, q
            while r % p == 0:
                r //= p
                e += 1
            if r != 1:
                raise ValueError(f"{q} is not a prime power")
            return p, e
    raise ValueError(q)


class Field:
    """F_q, q = p^e. Element i <-> the polynomial whose coefficients are the base-p digits
    of i (lowest digit = constant term), reduced modulo x^e + poly[e-1] x^(e-1) + ... +
    poly[0]; for e = 1 plain integers mod p."""

    def __init__(self, q: int, poly: list[int] | None = None):
        self.q = q
        self.p, self.e = prime_power(q)
        p, e = self.p, self.e
        digits = np.array([[(i // p**k) % p for k in range(e)] for i in range(q)], dtype=np.int64)
        weights = np.array([p**k for k in range(e)], dtype=np.int64)
        self.sub = ((digits[:, None, :] - digits[None, :, :]) % p) @ weights
        self.poly = poly if poly is not None else self._find_primitive_poly()
        g = p if e > 1 else self._primitive_root()
        exp = np.zeros(q - 1, dtype=np.int64)
        x = 1
        for k in range(q - 1):
            exp[k] = x
            x = self._mul_slow(x, g)
        assert x == 1 and len(set(exp.tolist())) == q - 1, "not primitive"
        self.exp = exp
        self.log = np.full(q, -1, dtype=np.int64)
        self.log[exp] = np.arange(q - 1)

    def _mul_slow(self, a: int, b: int) -> int:
        p, e = self.p, self.e
        if e == 1:
            return a * b % p
        da = [(a // p**k) % p for k in range(e)]
        db = [(b // p**k) % p for k in range(e)]
        prod = [0] * (2 * e - 1)
        for i in range(e):
            for j in range(e):
                prod[i + j] += da[i] * db[j]
        for k in range(2 * e - 2, e - 1, -1):  # x^e = -(poly[0] + ... + poly[e-1] x^(e-1))
            c = prod[k] % p
            prod[k] = 0
            for i in range(e):
                prod[k - e + i] -= c * self.poly[i]
        return sum((prod[k] % p) * p**k for k in range(e))

    def _primitive_root(self) -> int:
        p = self.p
        fac = [r for r in range(2, p) if (p - 1) % r == 0 and all(r % d for d in range(2, r))]
        for g in range(2, p):
            if all(pow(g, (p - 1) // r, p) != 1 for r in fac):
                return g
        return 1  # p = 2

    def _find_primitive_poly(self) -> list[int]:
        p, e, q = self.p, self.e, self.q
        if e == 1:
            return []
        for coeffs in itertools.product(range(p), repeat=e):
            if coeffs[0] == 0:
                continue
            self.poly = list(coeffs)
            x, ok = 1, True
            for _ in range(1, q - 1):
                x = self._mul_slow(x, p)
                if x == 1:
                    ok = False
                    break
            if ok and self._mul_slow(x, p) == 1:
                return list(coeffs)
        raise RuntimeError("no primitive polynomial")


# ------------------------------------------------------------------- classes


def classes(F: Field) -> np.ndarray:
    """cls[lambda] = class index for lambda in F_q \\ {0,1}; -1 at 0 and 1."""
    q, log, exp, sub = F.q, F.log, F.exp, F.sub
    n = q - 1

    def inv(a):
        return int(exp[(-log[a]) % n])

    def div(a, b):
        return int(exp[(log[a] - log[b]) % n])

    cls = np.full(q, -1, dtype=np.int64)
    k = 0
    for lam in range(2, q):
        if cls[lam] >= 0:
            continue
        one_m, m_one = int(sub[1, lam]), int(sub[lam, 1])
        for v in {lam, inv(lam), one_m, inv(one_m), div(lam, m_one), div(m_one, lam)}:
            cls[v] = k
        k += 1
    return cls


def frobenius_class_map(F: Field, cls: np.ndarray) -> list[int]:
    """Class of lambda^p for each class (well defined since Frobenius is a field map)."""
    nc = int(cls.max()) + 1
    out = [-1] * nc
    for lam in range(2, F.q):
        lp = int(F.exp[(F.log[lam] * F.p) % (F.q - 1)])
        c, d = int(cls[lam]), int(cls[lp])
        assert out[c] in (-1, d)
        out[c] = d
    return out


def _masks(cols: list[np.ndarray], words: int = 2) -> np.ndarray:
    out = [np.zeros(cols[0].shape, dtype=np.uint64) for _ in range(words)]
    for c in cols:
        c = c.astype(np.uint64)
        for w in range(words):
            lo = np.uint64(64 * w)
            inw = (c >= lo) & (c < lo + U64)
            out[w] |= np.where(inw, np.left_shift(U1, np.where(inw, c - lo, U0)), U0)
    return np.unique(np.stack(out, axis=1), axis=0)


def psl_classes(F: Field) -> np.ndarray:
    """T[lambda, par]: PSL(2,q)-orbit index of 4-subsets, for q odd.

    For an ordered 4-tuple (a,b,c,d) let g be the element of PGL(2,q) with g(a,b,c) =
    (inf,0,1); lambda = g(d) is the cross-ratio and par = 0 or 1 as det(g) is a square or
    not. PSL(2,q) (the det-square part) preserves (lambda, par), and (lambda, par) determines
    the PSL-orbit of the ordered tuple; the orbit of the 4-set is the union over its 24
    orderings. Computed on finite representatives with exact field arithmetic."""
    q, n = F.q, F.q - 1
    log, exp, sub = F.log, F.exp, F.sub

    def mul(a, b):
        return 0 if a == 0 or b == 0 else int(exp[(log[a] + log[b]) % n])

    def div(a, b):
        return 0 if a == 0 else int(exp[(log[a] - log[b]) % n])

    def chi(a):
        return int(log[a] % 2)

    def inv4(a, b, c, d):  # all finite, distinct
        lam = div(mul(sub[d, b], sub[c, a]), mul(sub[d, a], sub[c, b]))
        return lam, chi(mul(mul(sub[c, a], sub[c, b]), sub[b, a]))

    nonsq = int(exp[1])
    T = np.full((q, 2), -1, dtype=np.int64)
    k = 0
    for lam in range(2, q):
        for par in (0, 1):
            if T[lam, par] >= 0:
                continue
            tup = (q, 0, 1, lam) if par == 0 else (q, 0, nonsq, mul(nonsq, lam))
            used = set(tup)
            r = next(v for v in range(q) if v not in used)
            # f(x) = -1/(x - r): det 1, in PSL; f(inf) = 0
            fin = tuple(0 if x == q else int(sub[0, div(1, sub[x, r])]) for x in tup)
            assert inv4(*fin) == (lam, par)
            for perm in itertools.permutations(fin):
                l2, p2 = inv4(*perm)
                assert T[l2, p2] in (-1, k)
                T[l2, p2] = k
            k += 1
    return T


def clause_sets(F: Field, cls: np.ndarray, m: int, T: np.ndarray | None = None) -> np.ndarray:
    """Distinct class sets (bitmasks) of the m-subsets {inf,0,1} u T.

    cls: PGL classes; if the PSL table T is given (q = 3 mod 4), use PSL classes."""
    q, n = F.q, F.q - 1
    exp = F.exp
    D = F.log[F.sub]  # D[a,b] = log(a-b), -1 if a == b (never used then)
    lx = F.log
    nclass = int(T.max()) + 1 if T is not None else int(cls.max()) + 1
    words = (nclass + 63) // 64

    def C(numlogs, denlogs, parlogs):
        lam = exp[(sum(numlogs) - sum(denlogs)) % n]
        if T is None:
            return cls[lam]
        return T[lam, sum(parlogs) % 2]

    pts = np.arange(2, q)
    zero = np.zeros(1, dtype=np.int64)
    if m == 5:
        X, Y = np.triu_indices(len(pts), 1)
        x, y = pts[X], pts[Y]
        cols = [C([lx[x]], [zero], [zero]), C([lx[y]], [zero], [zero]),
                C([lx[y]], [lx[x]], [lx[x]]),                          # (inf,0,x,y)
                C([D[y, 1]], [D[x, 1]], [D[x, 1]]),                    # (inf,1,x,y)
                C([lx[x], D[y, 1]], [lx[y], D[x, 1]], [lx[x], D[x, 1]])]  # (0,1,x,y)
        return _masks(cols, words)
    if m == 6:
        acc = []
        for i, x in enumerate(pts[:-2]):
            rest = pts[i + 1:]
            Yi, Zi = np.triu_indices(len(rest), 1)
            y, z = rest[Yi], rest[Zi]
            xs = np.full(y.shape, x)
            cols = [C([lx[v]], [zero], [zero]) for v in (xs, y, z)]
            for a, b in ((xs, y), (xs, z), (y, z)):
                cols.append(C([lx[b]], [lx[a]], [lx[a]]))
                cols.append(C([D[b, 1]], [D[a, 1]], [D[a, 1]]))
                cols.append(C([lx[a], D[b, 1]], [lx[b], D[a, 1]], [lx[a], D[a, 1]]))
            cols.append(C([D[z, x]], [D[y, x]], [D[y, x]]))                       # (inf,x,y,z)
            cols.append(C([D[z, x], lx[y]], [lx[z], D[y, x]], [lx[y], D[y, x], lx[x]]))  # (0,x,y,z)
            cols.append(C([D[z, x], D[y, 1]], [D[z, 1], D[y, x]],
                          [D[y, 1], D[y, x], D[x, 1]]))                              # (1,x,y,z)
            acc.append(_masks(cols, words))
            if len(acc) >= 32:
                acc = [np.unique(np.concatenate(acc), axis=0)]
        return np.unique(np.concatenate(acc), axis=0)
    raise ValueError("m must be 5 or 6")


def bits(row) -> list[int]:
    return [64 * w + b for w, v in enumerate(row) for b in range(64) if int(v) >> b & 1]


# ------------------------------------------------------------------------ SAT


def build(q: int, s: int, t: int, frobenius: bool = False, verbose: bool = True,
          group: str = "pgl"):
    t0 = time.time()
    F = Field(q)
    cls = classes(F)
    T = None
    if group == "psl":
        if q % 4 != 3:
            raise ValueError("PSL route needs q = 3 mod 4 (3-homogeneous action)")
        T = psl_classes(F)
    nc = int(T.max()) + 1 if T is not None else int(cls.max()) + 1
    red = [bits(r) for r in clause_sets(F, cls, s, T)]
    blue = red if t == s else [bits(r) for r in clause_sets(F, cls, t, T)]
    if verbose:
        print(f"q={q} group={group} classes={nc} sets: colour0 {len(red)} colour1 {len(blue)} "
              f"({time.time() - t0:.1f}s)", flush=True)
    # variable c+1 true <=> class c has colour 1
    clauses = [[c + 1 for c in S] for S in red] + [[-(c + 1) for c in S] for S in blue]
    if frobenius and F.e > 1 and T is None:
        for c, d in enumerate(frobenius_class_map(F, cls)):
            if c != d:
                clauses += [[-(c + 1), d + 1], [c + 1, -(d + 1)]]
    if s == t:  # colour swap symmetry: fix the class of lambda = -1 (or class 0 in char 2)
        h = int(cls[F.sub[0, 1]]) if T is None else int(T[F.sub[0, 1], 0])
        clauses.append([max(h, 0) + 1])
    return F, cls, T, nc, clauses


def run_solver(clauses: list[list[int]], name: str = "cadical195",
               timeout: float = 600.0) -> tuple[bool | None, list[int] | None]:
    """Solve in a child process, killed after `timeout` seconds (python-sat's interrupt does
    not stop CaDiCaL). Returns (True, model), (False, None) or (None, None) on timeout."""
    import multiprocessing as mp

    ctx = mp.get_context("fork")
    parent, child = ctx.Pipe(duplex=False)

    def work() -> None:
        from pysat.solvers import Solver

        with Solver(name=name, bootstrap_with=clauses) as S:
            res = S.solve()
            child.send((res, S.get_model() if res else None))

    proc = ctx.Process(target=work)
    proc.start()
    out = (None, None)
    if parent.poll(timeout):
        out = parent.recv()
    proc.terminate()
    proc.join()
    return out


def solve(q: int, s: int, t: int, frobenius: bool = False, timeout: float = 600.0,
          verbose: bool = True, solver: str = "cadical195",
          group: str = "pgl") -> tuple[str, dict | None]:
    t0 = time.time()
    F, cls, T, nc, clauses = build(q, s, t, frobenius, verbose, group)
    res, model = run_solver(clauses, solver, timeout)
    dt = time.time() - t0
    if res is None:
        return f"TIMEOUT {dt:.0f}s", None
    if not res:
        return f"UNSAT {dt:.0f}s", None
    tau = [1 if model[c] > 0 else 0 for c in range(nc)]
    rec = {"k": 4, "s": s, "t": t, "q": q, "p": F.p, "e": F.e, "poly": F.poly, "points": q + 1}
    if T is None:
        rec["colour0_cross_ratios"] = [lam for lam in range(2, q) if tau[int(cls[lam])] == 0]
    else:
        rec["group"] = "PSL"
        rec["colour0_pairs"] = [[lam, par] for lam in range(2, q) for par in (0, 1)
                                if tau[int(T[lam, par])] == 0]
    return f"SAT {dt:.0f}s", rec


def record_from_model(q: int, s: int, t: int, group: str, model: list[int]) -> dict:
    F = Field(q)
    cls = classes(F)
    rec = {"k": 4, "s": s, "t": t, "q": q, "p": F.p, "e": F.e, "poly": F.poly, "points": q + 1}
    pos = {abs(v) for v in model if v > 0}
    tau = lambda c: 1 if c + 1 in pos else 0  # noqa: E731
    if group == "pgl":
        rec["colour0_cross_ratios"] = [lam for lam in range(2, q) if tau(int(cls[lam])) == 0]
    else:
        T = psl_classes(F)
        rec["group"] = "PSL"
        rec["colour0_pairs"] = [[lam, par] for lam in range(2, q) for par in (0, 1)
                                if tau(int(T[lam, par])) == 0]
    return rec


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s", type=int, required=True)
    ap.add_argument("--t", type=int, required=True)
    ap.add_argument("--q", type=int, nargs="+", required=True)
    ap.add_argument("--frobenius", action="store_true")
    ap.add_argument("--timeout", type=float, default=600.0)
    ap.add_argument("--solver", default="cadical195")
    ap.add_argument("--group", choices=["pgl", "psl"], default="pgl")
    ap.add_argument("--cnf", type=str, default=None,
                    help="only write the CNF (for probsat.c) to this path; one q")
    ap.add_argument("--from-model", type=str, default=None,
                    help="turn a probsat.c model into a record (written to --out); one q")
    ap.add_argument("--out", type=str, default=None, help="write the first colouring found")
    a = ap.parse_args(argv)
    if a.cnf:
        _, _, _, nc, clauses = build(a.q[0], a.s, a.t, a.frobenius, True, a.group)
        with open(a.cnf, "w") as fh:
            fh.write(f"p cnf {nc} {len(clauses)}\n")
            for cl in clauses:
                fh.write(" ".join(map(str, cl)) + " 0\n")
        return 0
    if a.from_model:
        model = [int(x) for x in Path(a.from_model).read_text().split()]
        rec = record_from_model(a.q[0], a.s, a.t, a.group, model)
        Path(a.out).write_text(json.dumps(rec) + "\n")
        print(f"wrote {a.out}")
        return 0
    for q in a.q:
        status, rec = solve(q, a.s, a.t, a.frobenius, a.timeout, solver=a.solver,
                            group=a.group)
        print(f"R({a.s},{a.t};4) PG(1,{q}) {a.group} frob={a.frobenius}: {status}", flush=True)
        if rec is not None and a.out:
            Path(a.out).write_text(json.dumps(rec) + "\n")
            print(f"wrote {a.out}")
            return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
