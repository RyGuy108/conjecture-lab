"""Search: 5-chromatic unit-distance graphs in small disks.

Builds Heule's candidate set W = V1939 ∪ θ_4(V1939) (arXiv:1805.12181) exactly in
K = Q(√3, √5, √11), cuts it to a closed disk, tests 4-colourability with CaDiCaL
(python-sat), shrinks a non-4-colourable cut to a small subgraph, and writes a record that
verify.py re-checks.

Run from the repo root (python-sat comes from the tools venv, not the repo env):
    PY=python3   # a Python with python-sat; set UDG_RUNS for the scratch directory
    $PY problems/udg_five_chromatic_disks/search.py cut R_NUM R_DEN
    $PY problems/udg_five_chromatic_disks/search.py shrink R_NUM R_DEN OUT.json PROOF.lrat [SEED]

Number representation: an element of K is a tuple of 8 integers over the basis
(1, √3, √5, √15, √11, √33, √55, √165) (index = bit mask over √3, √5, √11), and a point is a
pair of such tuples over the common denominator D = 96. Floats are used only to find
candidate pairs and to rank radii; every edge is decided by exact integer arithmetic.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import random
import sys
import time
from pathlib import Path

RUNS = Path(os.environ.get('UDG_RUNS', Path.home() / 'runs' / 'udg'))

D = 96
PRIMES = (3, 5, 11)
SQ = [math.sqrt(math.prod(p for i, p in enumerate(PRIMES) if m >> i & 1)) for m in range(8)]
ZERO = (0,) * 8


def kmul_raw(a, b):
    out = [0] * 8
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    c = x * y
                    common = i & j
                    for k, p in enumerate(PRIMES):
                        if common >> k & 1:
                            c *= p
                    out[i ^ j] += c
    return out


def kadd(a, b):
    return tuple(x + y for x, y in zip(a, b))


def ksub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def kscaled_mul(a, b):
    """(a/D)(b/D) = c/D: returns c (asserts exact division)."""
    raw = kmul_raw(a, b)
    assert all(v % D == 0 for v in raw), raw
    return tuple(v // D for v in raw)


def kval(a):
    return sum(x * s for x, s in zip(a, SQ)) / D


def el(c1=0, r3=0, r5=0, r15=0, r11=0, r33=0, r55=0, r165=0):
    return (c1, r3, r5, r15, r11, r33, r55, r165)


def cmul(z, w):
    (a, b), (c, d) = z, w
    re = [u - v for u, v in zip(kmul_raw(a, c), kmul_raw(b, d))]
    im = [u + v for u, v in zip(kmul_raw(a, d), kmul_raw(b, c))]
    assert all(v % D == 0 for v in re + im), (re, im)
    return (tuple(v // D for v in re), tuple(v // D for v in im))


def cadd(z, w):
    return (kadd(z[0], w[0]), kadd(z[1], w[1]))


ONE = (el(c1=D), ZERO)
ORIGIN = (ZERO, ZERO)
T1 = (el(c1=48), el(r3=48))  # rotation by 60 degrees
T3 = (el(c1=80), el(r11=16))  # cos 5/6, sin sqrt(11)/6
T3H = (el(r33=16), el(r3=16))  # half of T3: cos sqrt(33)/6, sin sqrt(3)/6
T4 = (el(c1=84), el(r15=12))  # cos 7/8, sin sqrt(15)/8


def conj(z):
    return (z[0], tuple(-v for v in z[1]))


def power(z, k):
    out = ONE
    w = z if k >= 0 else conj(z)
    for _ in range(abs(k)):
        out = cmul(out, w)
    return out


def fval(z):
    return (kval(z[0]), kval(z[1]))


def norm2f(z):
    x, y = fval(z)
    return x * x + y * y


def v31():
    pts = {ORIGIN}
    for j in range(6):
        for r in (conj(T3), conj(T3H), ONE, T3H, T3):
            pts.add(cmul(power(T1, j), r))
    return pts


def minkowski(a, b, radius=None):
    out = set()
    for p in a:
        for q in b:
            s = cadd(p, q)
            if radius is not None and norm2f(s) > radius * radius + 1e-9:
                continue
            out.add(s)
    return out


def candidate_set():
    a = v31()
    assert len(a) == 31
    b = minkowski(a, a, radius=1.0)
    c = minkowski(a, b)
    w = c | {cmul(T4, p) for p in c}
    return sorted(w), len(b), len(c)


def is_unit(p, q):
    dx, dy = ksub(p[0], q[0]), ksub(p[1], q[1])
    s = [u + v for u, v in zip(kmul_raw(dx, dx), kmul_raw(dy, dy))]
    return s == [D * D] + [0] * 7


def unit_edges(pts):
    fl = [fval(p) for p in pts]
    grid = {}
    for i, (x, y) in enumerate(fl):
        grid.setdefault((math.floor(x), math.floor(y)), []).append(i)
    edges = []
    for i, (x, y) in enumerate(fl):
        gx, gy = math.floor(x), math.floor(y)
        for ax in (gx - 1, gx, gx + 1):
            for ay in (gy - 1, gy, gy + 1):
                for j in grid.get((ax, ay), ()):
                    if j > i:
                        d2 = (x - fl[j][0]) ** 2 + (y - fl[j][1]) ** 2
                        if abs(d2 - 1) < 1e-6 and is_unit(pts[i], pts[j]):
                            edges.append((i, j))
    return sorted(edges)


def find_triangle(n, edges):
    adj = [set() for _ in range(n)]
    for i, j in edges:
        adj[i].add(j)
        adj[j].add(i)
    for i, j in edges:
        common = adj[i] & adj[j]
        if common:
            return (i, j, min(common))
    return None


class Colouring:
    """4-colouring CNF with one selector per vertex on its at-least-one clause."""

    def __init__(self, n, edges, k=4, solver="cadical195"):
        from pysat.solvers import Solver

        self.n, self.k = n, k
        self.s = Solver(name=solver)
        self.sel = [n * k + 1 + v for v in range(n)]
        for v in range(n):
            self.s.add_clause([-self.sel[v]] + [self.x(v, c) for c in range(k)])
        for i, j in edges:
            for c in range(k):
                self.s.add_clause([-self.x(i, c), -self.x(j, c)])

    def x(self, v, c):
        return v * self.k + c + 1

    def solve(self, verts, fixed=()):
        verts = list(verts)
        assum = [self.sel[v] for v in verts] + [self.x(v, c) for v, c in fixed]
        if self.s.solve(assumptions=assum):
            return True, None
        core = set(self.s.get_core())
        return False, sorted(v for v in verts if self.sel[v] in core)


def induced(pts, edges, keep):
    keep = sorted(keep)
    idx = {v: i for i, v in enumerate(keep)}
    sub = [(idx[i], idx[j]) for i, j in edges if i in idx and j in idx]
    return [pts[v] for v in keep], sub


def cut(pts, r, centre=(0.0, 0.0)):
    cx, cy = centre
    out = []
    for p in pts:
        x, y = fval(p)
        if (x - cx) ** 2 + (y - cy) ** 2 <= r * r - 1e-12:
            out.append(p)
    return out


def four_colourable(pts, edges, log=print):
    n = len(pts)
    tri = find_triangle(n, edges)
    col = Colouring(n, edges)
    fixed = [(v, c) for c, v in enumerate(tri)] if tri else []
    t = time.time()
    ok, core = col.solve(range(n), fixed)
    log(f"  n={n} m={len(edges)} 4-colourable={ok} ({time.time() - t:.1f}s)")
    return ok, core


def fresh_solve(n, edges, verts, fixed, solver="cadical195", budget=None):
    """4-colourability of the induced subgraph on verts, with a new solver each call.

    With a conflict budget the answer may be None (unknown)."""
    from pysat.solvers import Solver

    vs = set(verts)
    s = Solver(name=solver)
    for v in vs:
        s.add_clause([4 * v + c + 1 for c in range(4)])
    for i, j in edges:
        if i in vs and j in vs:
            for c in range(4):
                s.add_clause([-(4 * i + c + 1), -(4 * j + c + 1)])
    for v, c in fixed:
        s.add_clause([4 * v + c + 1])
    if budget is None:
        res = s.solve()
    else:
        s.conf_budget(budget)
        res = s.solve_limited()
    s.delete()
    return res


def rotation_orbits(pts):
    """Orbits of the 60-degree rotation about the origin (W is invariant under it)."""
    index = {p: i for i, p in enumerate(pts)}
    seen, orbits = set(), []
    for i, p in enumerate(pts):
        if i in seen:
            continue
        orb, q = [], p
        while True:
            j = index[q]
            if j in seen:
                break
            seen.add(j)
            orb.append(j)
            q = cmul(T1, q)
        orbits.append(orb)
    return orbits


def shrink_orbits(pts, edges, seed=0, block=64, log=print, budget=300000):
    """Delete whole rotation orbits while the graph stays non-4-colourable.

    Blocks of orbits are tried; a block whose removal makes the graph 4-colourable (or whose
    test runs out of its conflict budget) is split in two and the halves are tried, down to
    single orbits, which are then kept.
    """
    rng = random.Random(seed)
    t0 = time.time()
    tri = find_triangle(len(pts), edges)
    fixed = [(v, c) for c, v in enumerate(tri)]
    orbits = rotation_orbits(pts)
    protected = [o for o in orbits if set(o) & set(tri)]
    free = [o for o in orbits if not set(o) & set(tri)]
    rng.shuffle(free)
    kept = set(range(len(free)))

    def unsat_without(drop):
        verts = [v for k in kept - drop for v in free[k]] + [v for o in protected for v in o]
        return fresh_solve(len(pts), edges, verts, fixed, budget=budget) is False

    stack = [list(range(i, min(i + block, len(free)))) for i in range(0, len(free), block)]
    stack.reverse()
    tests = 0
    while stack:
        blk = [k for k in stack.pop() if k in kept]
        if not blk:
            continue
        tests += 1
        if unsat_without(set(blk)):
            kept -= set(blk)
            log(f"  dropped {len(blk)} orbits, {len(kept)} left "
                f"({tests} tests, {time.time() - t0:.0f}s)")
        elif len(blk) > 1:
            h = len(blk) // 2
            stack.append(blk[h:])
            stack.append(blk[:h])
    keep = sorted([v for k in kept for v in free[k]] + [v for o in protected for v in o])
    log(f"  {len(keep)} vertices after {tests} tests ({time.time() - t0:.0f}s)")
    return keep


def shrink_blocks(pts, edges, seed=0, block=32, log=print, budget=1000000, limit=2400.0,
                  checkpoint=None):
    """Delete vertices in blocks while the graph stays non-4-colourable.

    A block whose removal makes the graph 4-colourable (or whose test runs out of its conflict
    budget) is split in two, down to single vertices, which are then kept. One triangle is
    never deleted and keeps colours 0, 1, 2 in every test. Stops after `limit` seconds.
    """
    rng = random.Random(seed)
    t0 = time.time()
    tri = find_triangle(len(pts), edges)
    fixed = [(v, c) for c, v in enumerate(tri)]
    free = [v for v in range(len(pts)) if v not in tri]
    rng.shuffle(free)
    kept = set(free)
    stack = [free[i:i + block] for i in range(0, len(free), block)]
    stack.reverse()
    tests = 0
    while stack and time.time() - t0 < limit:
        blk = [v for v in stack.pop() if v in kept]
        if not blk:
            continue
        tests += 1
        verts = sorted((kept - set(blk)) | set(tri))
        if fresh_solve(len(pts), edges, verts, fixed, budget=budget) is False:
            kept -= set(blk)
            log(f"  dropped {len(blk)}, {len(kept) + 3} left ({tests} tests, "
                f"{time.time() - t0:.0f}s)")
            if checkpoint:
                checkpoint(sorted(kept | set(tri)))
        elif len(blk) > 1:
            h = len(blk) // 2
            stack.append(blk[h:])
            stack.append(blk[:h])
    if stack:
        log("  time limit reached")
    return sorted(kept | set(tri))


def colouring_clauses(n, edges, tri):
    """The CNF verify.py rebuilds, in the same clause order (LRAT ids depend on it).

    Variable 4v + c + 1 means "vertex v has colour c". The triangle tri = (a, b, c) takes
    colours 0, 1, 2 implicitly, without unit clauses: its vertices get no clauses, a vertex
    adjacent to tri[k] loses colour k from its at-least-one clause, and edges touching the
    triangle are dropped. (CaDiCaL numbers lemmas in between unit clauses as they are added,
    which would break sequential clause ids.) Returns the clauses and, for each clause, the
    vertices it involves.
    """
    ts = set(tri)
    banned = [set() for _ in range(n)]
    for i, j in edges:
        for u, v in ((i, j), (j, i)):
            if v in ts:
                banned[u].add(tri.index(v))
    clauses, owner = [], []
    for v in range(n):
        if v not in ts:
            clauses.append([4 * v + c + 1 for c in range(4) if c not in banned[v]])
            owner.append((v,))
    for i, j in edges:
        if i in ts or j in ts:
            continue
        for c in range(4):
            clauses.append([-(4 * i + c + 1), -(4 * j + c + 1)])
            owner.append((i, j))
    return clauses, owner


def write_lrat(clauses, nvars, cnf_path, proof_path, options=None):
    import pysolvers
    from pysat.solvers import Solver

    assert all(len(cl) > 1 for cl in clauses)
    with open(cnf_path, "w") as f:
        f.write(f"p cnf {nvars} {len(clauses)}\n")
        for cl in clauses:
            f.write(" ".join(map(str, cl)) + " 0\n")
    solver = Solver(name="cadical195")
    backend = solver.solver
    pysolvers.cadical195_set(backend.cadical, "lrat", 1)
    pysolvers.cadical195_set(backend.cadical, "binary", 0)
    for key, value in (options or {}).items():
        pysolvers.cadical195_set(backend.cadical, key, value)
    fh = open(proof_path, "wb+")
    backend.prfile = fh
    backend.prfp = pysolvers.cadical195_tracepr(backend.cadical, fh)
    for cl in clauses:
        solver.add_clause(cl)
    res = solver.solve()
    pysolvers.flushpr(backend.prfp)
    solver.delete()
    fh.close()
    return res


def lrat_used(proof_path, nclauses):
    """Original clause ids reached by tracing hints back from the empty clause."""
    hints, empty, first = {}, None, None
    with open(proof_path) as f:
        for line in f:
            t = line.split()
            if len(t) < 2 or t[1] == "d":
                continue
            nums = list(map(int, t))
            z = nums.index(0, 1)
            if first is None:
                first = nums[0]
            hints[nums[0]] = nums[z + 1:-1]
            if z == 1:
                empty = nums[0]
    assert first == nclauses + 1 and empty is not None
    used, stack = set(), [empty]
    while stack:
        c = stack.pop()
        if c not in used:
            used.add(c)
            if c > nclauses:
                stack.extend(hints[c])
    return {c for c in used if c <= nclauses}


def proof_core(pts, edges, tag, log=print):
    """LRAT refutation of 4-colourability, then the vertices its used clauses touch."""
    n = len(pts)
    tri = find_triangle(n, edges)
    clauses, owner = colouring_clauses(n, edges, tri)
    proof = RUNS / f"{tag}.lrat"
    t = time.time()
    res = write_lrat(clauses, 4 * n, RUNS / f"{tag}.cnf", proof)
    log(f"  n={n} m={len(edges)} solve {'SAT' if res else 'UNSAT'} ({time.time() - t:.0f}s)")
    if res:
        return None
    used = lrat_used(proof, len(clauses))
    verts = set(tri)
    for c in used:
        verts.update(owner[c - 1])
    return sorted(verts)


def iterate_core(pts, edges, tag, log=print, rounds=8):
    for _ in range(rounds):
        core = proof_core(pts, edges, tag, log)
        if core is None:
            return None
        if len(core) == len(pts):
            break
        pts, _ = induced(pts, edges, core)
        edges = unit_edges(pts)
        log(f"  core {len(pts)} vertices, {len(edges)} edges, "
            f"radius about origin {enclosing_radius_float(pts):.4f}")
    return pts, edges


def five_colouring(n, edges):
    from pysat.solvers import Solver

    s = Solver(name="cadical195")
    for v in range(n):
        s.add_clause([5 * v + c + 1 for c in range(5)])
    for i, j in edges:
        for c in range(5):
            s.add_clause([-(5 * i + c + 1), -(5 * j + c + 1)])
    assert s.solve()
    model = {lit for lit in s.get_model() if lit > 0}
    return [next(c for c in range(5) if 5 * v + c + 1 in model) for v in range(n)]


def enclosing_radius_float(pts, centre=(0.0, 0.0)):
    return max(math.hypot(x - centre[0], y - centre[1]) for x, y in map(fval, pts))


def trim_lrat(src, dst, nclauses):
    """Keep only the lemmas reachable from the empty clause (drops deletions)."""
    hints, lines, empty = {}, {}, None
    with open(src) as f:
        for line in f:
            t = line.split()
            if len(t) < 2 or t[1] == "d":
                continue
            nums = list(map(int, t))
            z = nums.index(0, 1)
            hints[nums[0]], lines[nums[0]] = nums[z + 1:-1], line
            if z == 1:
                empty = nums[0]
                break
    used, stack = set(), [empty]
    while stack:
        c = stack.pop()
        if c not in used:
            used.add(c)
            if c > nclauses:
                stack.extend(hints[c])
    keep = sorted(c for c in used if c > nclauses)
    with open(dst, "w") as g:
        for c in keep:
            g.write(lines[c])
    return len(keep)


PROOF_OPTIONS = {"stabilize": 0}


def write_record(pts, out, proof_dir, disk, description, log=print):
    """Edges, triangle, 5-colouring, trimmed LRAT refutation (kept outside the repo)."""
    edges = unit_edges(pts)
    tri = find_triangle(len(pts), edges)
    clauses, _ = colouring_clauses(len(pts), edges, tri)
    proof_dir.mkdir(parents=True, exist_ok=True)
    raw, trimmed = proof_dir / "proof_raw.lrat", proof_dir / "proof.lrat"
    t = time.time()
    assert write_lrat(clauses, 4 * len(pts), proof_dir / "f.cnf", raw, PROOF_OPTIONS) is False
    lemmas = trim_lrat(raw, trimmed, len(clauses))
    data = trimmed.read_bytes()
    log(f"  UNSAT with LRAT ({time.time() - t:.0f}s); {lemmas} lemmas kept, {len(data)} bytes")
    rec = {
        "description": description,
        "field_basis": ["1", "sqrt3", "sqrt5", "sqrt15", "sqrt11", "sqrt33", "sqrt55", "sqrt165"],
        "denominator": D,
        "disk": disk,
        "points": [list(p[0]) + list(p[1]) for p in pts],
        "edges": [list(e) for e in edges],
        "triangle": list(tri),
        "five_colouring": five_colouring(len(pts), edges),
        "claimed": {"vertices": len(pts), "edges": len(edges)},
        "proof": {
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "lemmas": lemmas,
            "solver": "CaDiCaL 1.9.5 through python-sat 1.9.dev27, options lrat=1 binary=0 "
            "stabilize=0, then trimmed to the lemmas used (search.py trim_lrat)",
            "regenerate": "search.py record OUT.json PROOF_DIR",
        },
    }
    out.write_text(json.dumps(rec, separators=(",", ":")) + "\n")
    log(f"wrote {out}: {len(pts)} vertices, {len(edges)} edges")


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    log = lambda m: print(m, flush=True)  # noqa: E731
    t = time.time()
    w, nb, nc = candidate_set()
    log(f"V151 {nb}, V1939 {nc}, W {len(w)} ({time.time() - t:.0f}s)")
    if args[0] == "cut":  # cut R_NUM R_DEN: 4-colourability of W cut to an open disk
        r = int(args[1]) / int(args[2])
        pts = cut(w, r)
        four_colourable(pts, unit_edges(pts), log)
        return 0
    if args[0] == "record":  # record OUT.json PROOF_DIR: the whole of W, closed disk radius 2
        write_record(w, Path(args[1]), Path(args[2]), {"centre": [[0, 1], [0, 1]], "radius": [2, 1]},
                     "Heule's V1939 ∪ θ_4(V1939) (arXiv:1805.12181), rebuilt exactly by "
                     "search.py", log)
        return 0
    if args[0] == "disk":  # disk CX_NUM CX_DEN R_NUM R_DEN SEED OUT.json PROOF_DIR
        cxn, cxd, rn, rd, seed = map(int, args[1:6])
        out, proof_dir = Path(args[6]), Path(args[7])
        pts = cut(w, rn / rd, (cxn / cxd, 0.0))
        edges = unit_edges(pts)
        log(f"cut: {len(pts)} points, {len(edges)} edges")
        res = iterate_core(pts, edges, "diskcore", log, rounds=4)
        assert res is not None, "the cut is 4-colourable"
        pts, edges = res
        keep = shrink_blocks(pts, edges, seed=seed, log=log,
                             checkpoint=lambda k: (RUNS / "disk_keep.json").write_text(
                                 json.dumps([list(p[0]) + list(p[1]) for p in induced(pts, edges, k)[0]])))
        sp, _ = induced(pts, edges, keep)
        disk = {"centre": [[cxn, cxd], [0, 1]], "radius": [rn, rd]}
        write_record(sp, out, proof_dir, disk,
                     f"subgraph of Heule's V1939 ∪ θ_4(V1939) (arXiv:1805.12181) in the disk of "
                     f"centre ({cxn}/{cxd}, 0) and radius {rn}/{rd}, shrunk by search.py "
                     f"(seed {seed})", log)
        return 0
    if args[0] == "orbits":  # orbits SEED OUT.json PROOF_DIR
        seed, out, proof = int(args[1]), Path(args[2]), Path(args[3])
        edges = unit_edges(w)
        keep = shrink_orbits(w, edges, seed=seed, log=log)
        sp, _ = induced(w, edges, keep)
        write_record(sp, out, proof, {"centre": [[0, 1], [0, 1]], "radius": [2, 1]},
                     "orbit-shrunk subgraph of Heule's V1939 ∪ θ_4(V1939)", log)
        return 0
    raise SystemExit("usage: search.py cut|record|orbits ...")


if __name__ == "__main__":
    raise SystemExit(main())
