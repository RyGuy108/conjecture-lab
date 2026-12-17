"""Search tool: colour-blind SAT for colourings of K_n that a permutation group preserves up to a
permutation of the colours (no orderable K_4, no rainbow K_4).

Variables eq(e, f) say that edges e and f get one colour; eq is constant on orbits of the group on
pairs of edges, so every group element maps the colouring to a recolouring of itself. Transitivity
is added eagerly (for every orbit of edge triples). K_4 constraints are added once per orbit of
4-sets. UNSAT rules out only colourings with that symmetry, and it is uncertified solver output
(computational evidence, not proof).

Run from the repo root:
    uv run python problems/canonical_ramsey_cr44/group_sat.py cycles 36,1
    uv run python problems/canonical_ramsey_cr44/group_sat.py grid S5xS5 [--n 36]
"""

from __future__ import annotations

import argparse
import itertools
import sys
import time

import numpy as np


class UF:
    def __init__(self, n: int) -> None:
        self.p = list(range(n))

    def find(self, x: int) -> int:
        p = self.p
        while p[x] != x:
            p[x] = p[p[x]]
            x = p[x]
        return x

    def union(self, a: int, b: int) -> None:
        a, b = self.find(a), self.find(b)
        if a != b:
            self.p[a] = b


def cycles_group(struct: list[int]) -> list[list[int]]:
    g: list[int] = []
    off = 0
    for c in struct:
        g += [off + (i + 1) % c for i in range(c)]
        off += c
    return [g]


def pgl25() -> list[list[int]]:
    """Generators of PGL(2,5) (isomorphic to S_5) on the projective line {0..4, 5 = infinity},
    the automorphism group of the 1-factorization GK_6 (up to colour permutation)."""
    t = [(x + 1) % 5 if x < 5 else 5 for x in range(6)]
    m = [(2 * x) % 5 if x < 5 else 5 for x in range(6)]
    j = [5 if x == 0 else 0 if x == 5 else (-pow(x, 3, 5)) % 5 for x in range(6)]
    return [t, m, j]


def grid_group(kind: str, n: int) -> list[list[int]]:
    """Groups on the 6 x 6 grid (vertex 6p + i is element i of part p), plus a fixed vertex 36 when
    n = 37."""

    def grid(f1: list[int] | None, f2: list[int] | None) -> list[int]:
        g = list(range(n))
        for p in range(6):
            for i in range(6):
                g[6 * p + i] = 6 * (f1[p] if f1 else p) + (f2[i] if f2 else i)
        return g

    rot = [(x + 1) % 6 for x in range(6)]
    gens = pgl25()
    return {
        "S5xS5": [grid(g, None) for g in gens] + [grid(None, g) for g in gens],
        "S5diag": [grid(g, g) for g in gens],
        "S5outer": [grid(g, None) for g in gens],
        "S5inner": [grid(None, g) for g in gens],
        "Z6xZ6": [grid(rot, None), grid(None, rot)],
    }[kind]


def solve(n: int, gens: list[list[int]], log=print) -> list[list[int]] | None:
    from pysat.solvers import Solver

    t0 = time.time()
    edges = list(itertools.combinations(range(n), 2))
    ne = len(edges)
    eid = np.full((n, n), -1, dtype=np.int64)
    for k, (a, b) in enumerate(edges):
        eid[a, b] = eid[b, a] = k
    ea = np.array(edges)
    gen_e = [eid[np.array(g)[ea[:, 0]], np.array(g)[ea[:, 1]]] for g in gens]
    I, J = np.triu_indices(ne, 1)
    npairs = len(I)
    pid = np.full(ne * ne, -1, dtype=np.int64)
    pid[I * ne + J] = np.arange(npairs)
    pid[J * ne + I] = np.arange(npairs)
    uf = UF(npairs)
    for ge in gen_e:
        img = pid[ge[I] * ne + ge[J]].tolist()
        for a, b in enumerate(img):
            uf.union(a, b)
    roots = np.array([uf.find(a) for a in range(npairs)])
    _, lab = np.unique(roots, return_inverse=True)
    nv = int(lab.max()) + 1
    V = np.zeros((ne, ne), dtype=np.int64)
    V[I, J] = lab + 1
    V[J, I] = lab + 1
    del pid, roots
    uf_e = UF(ne)
    for ge in gen_e:
        for a, b in enumerate(ge.tolist()):
            uf_e.union(a, b)
    reps = sorted({uf_e.find(a) for a in range(ne)})
    quads = list(itertools.combinations(range(n), 4))
    qid = {q: k for k, q in enumerate(quads)}
    uf_q = UF(len(quads))
    for g in gens:
        for k, q in enumerate(quads):
            uf_q.union(k, qid[tuple(sorted(g[x] for x in q))])
    qreps = sorted({uf_q.find(k) for k in range(len(quads))})
    log(f"n={n} eq-vars={nv} edge orbits={len(reps)} K4 orbits={len(qreps)} ({time.time() - t0:.1f}s)")

    def eq(e: int, f: int) -> object:
        return True if e == f else int(V[e, f])

    def neg(lit: object) -> object:
        return False if lit is True else -lit  # type: ignore[operator]

    clauses: list[list[int]] = []

    def add(lits: list[object]) -> None:
        out = []
        for x in lits:
            if x is True:
                return
            if x is not False:
                out.append(int(x))  # type: ignore[call-overload]
        if not out:
            raise ValueError("empty clause")
        clauses.append(out)

    for k in qreps:
        q = quads[k]
        ed = {(x, y): int(eid[q[x], q[y]]) for x in range(4) for y in range(4) if x != y}
        es = [ed[p] for p in itertools.combinations(range(4), 2)]
        add([eq(es[i], es[j]) for i, j in itertools.combinations(range(6), 2)])
        for x in range(4):
            o = [y for y in range(4) if y != x]
            s1, s2 = eq(ed[(x, o[0])], ed[(x, o[1])]), eq(ed[(x, o[0])], ed[(x, o[2])])
            for y in o:
                r = [z for z in o if z != y]
                add([neg(s1), neg(s2), neg(eq(ed[(y, r[0])], ed[(y, r[1])]))])
    solver = Solver(name="cadical153", bootstrap_with=clauses)
    ntr = 0
    for e in reps:
        ok = (I != e) & (J != e)
        a, b, c = V[e, I[ok]], V[e, J[ok]], V[I[ok], J[ok]]
        for x, y, z in ((a, b, c), (a, c, b), (b, c, a)):
            arr = np.unique(np.sort(np.stack([-x, -y, z], axis=1), axis=1), axis=0)
            solver.append_formula(arr.tolist())
            ntr += len(arr)
    log(f"K4 clauses={len(clauses)} transitivity clauses={ntr} ({time.time() - t0:.1f}s)")
    solver.set_phases([-v for v in range(1, nv + 1)])
    sat = solver.solve()
    log(f"{'SAT' if sat else 'UNSAT'} ({time.time() - t0:.1f}s)")
    if not sat:
        return None
    model = set(x for x in solver.get_model() if x > 0)
    uf_c = UF(ne)
    for e, f in zip(I.tolist(), J.tolist()):
        if int(V[e, f]) in model:
            uf_c.union(e, f)
    col: dict[int, int] = {}
    out = [[0] * n for _ in range(n)]
    for k, (a, b) in enumerate(edges):
        out[a][b] = out[b][a] = col.setdefault(uf_c.find(k), len(col) + 1)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("family", choices=["cycles", "grid"])
    ap.add_argument("spec")
    ap.add_argument("--n", type=int, default=37)
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    if a.family == "cycles":
        struct = [int(x) for x in a.spec.split(",")]
        n, gens = sum(struct), cycles_group(struct)
    else:
        n, gens = a.n, grid_group(a.spec, a.n)
    r = solve(n, gens)
    if r is not None:
        print("colours:", len({r[i][j] for i in range(n) for j in range(n) if i != j}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
