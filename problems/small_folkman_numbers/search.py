"""Search for small C4-free and J4-free graphs G with G ->v (3,3).

Run from the repo root, for example:
    uv run python problems/small_folkman_numbers/search.py g8 OUT.json
    uv run python problems/small_folkman_numbers/search.py circulant 48 62
    uv run python problems/small_folkman_numbers/search.py poly --m 20 --b 3 --trials 200
    uv run python problems/small_folkman_numbers/search.py repair --delete 1 --trials 50

Model. Only triangles matter for G ->v (3,3), so the search works with 3-uniform hypergraphs
("triple systems") and takes G to be the union of their triangles. For such a G:
  * G is J4-free iff every two adjacent vertices have at most one common neighbour;
  * G is C4-free iff every two distinct vertices have at most one common neighbour.
Both force the triples to be exactly the triangles of G. In hypergraph terms J4-free means a
linear triple system with no Berge 3-cycle (girth >= 4), C4-free means girth >= 5.
G ->v (3,3) iff the triple system has no 2-colouring without a monochromatic triple; this is
decided with a SAT solver (pysat). The solver answer is only a search heuristic: a found
witness is re-checked exhaustively by verify.py, which does not use this file.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import deque
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).parent

# --- triple systems ------------------------------------------------------------------------


def adjacency(n: int, triples) -> list[int]:
    """Bitset adjacency of the union of the triangles."""
    adj = [0] * n
    for a, b, c in triples:
        adj[a] |= (1 << b) | (1 << c)
        adj[b] |= (1 << a) | (1 << c)
        adj[c] |= (1 << a) | (1 << b)
    return adj


def is_ok(n: int, adj: list[int], forbidden: str) -> bool:
    """C4: every pair has <= 1 common neighbour. J4: every adjacent pair has <= 1."""
    for u in range(n):
        au = adj[u]
        for v in range(u + 1, n):
            if forbidden == "J4" and not (au >> v) & 1:
                continue
            if (au & adj[v]).bit_count() > 1:
                return False
    return True


def two_colouring(n: int, triples, solver_name: str = "cadical153"):
    """Return a 2-colouring with no monochromatic triple, or None (SAT solver; heuristic)."""
    from pysat.solvers import Solver

    with Solver(name=solver_name) as s:
        for a, b, c in triples:
            s.add_clause([a + 1, b + 1, c + 1])
            s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        if n:
            s.add_clause([1])  # colour symmetry
        if s.solve():
            m = s.get_model()
            col = [0] * n
            for lit in m:
                if 0 < abs(lit) <= n:
                    col[abs(lit) - 1] = 1 if lit > 0 else 0
            # the model is a certificate: check it, so a "2-colourable" answer is never trusted blindly
            assert all(not (col[a] == col[b] == col[c]) for a, b, c in triples), "bad SAT model"
            return col
        return None


def bfs_relabel(n: int, triples):
    """Relabel vertices in breadth-first order (helps verify.py's ordered backtracking)."""
    adj = adjacency(n, triples)
    order: list[int] = []
    seen = [False] * n
    for s0 in range(n):
        if seen[s0]:
            continue
        seen[s0] = True
        q = deque([s0])
        while q:
            u = q.popleft()
            order.append(u)
            for w in range(n):
                if (adj[u] >> w) & 1 and not seen[w]:
                    seen[w] = True
                    q.append(w)
    new = {old: i for i, old in enumerate(order)}
    return [tuple(sorted(new[x] for x in t)) for t in triples]


def write_witness(path: Path, n: int, triples, forbidden: str) -> None:
    triples = bfs_relabel(n, triples)
    edges = sorted({tuple(sorted(p)) for t in triples for p in combinations(t, 2)})
    data = {
        "n": n,
        "forbidden": forbidden,
        "arrows": [3, 3],
        "claim": f"Fv(3,3;{forbidden}) <= {n}",
        "edges": [list(e) for e in edges],
    }
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")


def degrees(n: int, triples) -> list[int]:
    d = [0] * n
    for t in triples:
        for x in t:
            d[x] += 1
    return d


def core(n: int, triples):
    """Drop triples through vertices of degree <= 1, repeatedly (such a vertex can always be
    recoloured to fix its one triple, so this never changes 2-colourability)."""
    ts = [tuple(t) for t in triples]
    while True:
        d = degrees(n, ts)
        keep = [t for t in ts if all(d[x] >= 2 for x in t)]
        if len(keep) == len(ts):
            return ts
        ts = keep


# --- the paper's G8 ------------------------------------------------------------------------


def gf8_mul(a: int, b: int) -> int:
    """Multiplication in GF(8) = GF(2)[x]/(x^3 + x + 1)."""
    r = 0
    for i in range(3):
        if (b >> i) & 1:
            r ^= a << i
    for i in (4, 3):
        if (r >> i) & 1:
            r ^= 0b1011 << (i - 3)
    return r


def g8_triples():
    """G8 of arXiv:2605.16542: vertices F_8^2 minus 0, (x1,y1) ~ (x2,y2) iff x1*y2 + x2*y1 = 1.

    Its triangles are {u, v, u+v} with det(u, v) = 1. Returns (63, sorted triples)."""
    verts = [(x, y) for x in range(8) for y in range(8) if (x, y) != (0, 0)]
    adj = [0] * 63
    for i, (x1, y1) in enumerate(verts):
        for j, (x2, y2) in enumerate(verts):
            if i != j and gf8_mul(x1, y2) ^ gf8_mul(x2, y1) == 1:
                adj[i] |= 1 << j
    triples = set()
    for a in range(63):
        for b in range(a + 1, 63):
            if not (adj[a] >> b) & 1:
                continue
            common = adj[a] & adj[b]
            for c in range(b + 1, 63):
                if (common >> c) & 1:
                    triples.add((a, b, c))
    for a, b, c in triples:  # the third vertex of each triangle is the sum of the other two
        va, vb, vc = verts[a], verts[b], verts[c]
        assert (va[0] ^ vb[0], va[1] ^ vb[1]) == vc
    return 63, sorted(triples)


# --- circulant and polycirculant triple systems -------------------------------------------


def orbit(m: int, base):
    """Orbit of a triple of (block, residue) points under r -> r + 1 (mod m) in every block."""
    out = set()
    for s in range(m):
        t = tuple(sorted(blk * m + (r + s) % m for blk, r in base))
        if len(set(t)) == 3:
            out.add(t)
    return frozenset(out)


def base_triples(m: int, b: int):
    """All orbits of triples on b blocks of Z_m under simultaneous translation."""
    seen = set()
    pts = [(blk, r) for blk in range(b) for r in range(m)]
    for p, q, r in combinations(pts, 3):
        orb = orbit(m, (p, q, r))
        if orb and orb not in seen:
            seen.add(orb)
    return sorted(seen, key=lambda o: min(o))


def try_add(adj: list[int], triples) -> list[int] | None:
    new_adj = list(adj)
    for a, b, c in triples:
        if (new_adj[a] >> b) & 1 or (new_adj[a] >> c) & 1 or (new_adj[b] >> c) & 1:
            return None
        new_adj[a] |= (1 << b) | (1 << c)
        new_adj[b] |= (1 << a) | (1 << c)
        new_adj[c] |= (1 << a) | (1 << b)
    return new_adj


def greedy_poly(m: int, b: int, forbidden: str, rng: random.Random, orbits):
    """Random greedy maximal union of orbits keeping the graph forbidden-free."""
    n = m * b
    order = list(orbits)
    rng.shuffle(order)
    chosen: list[tuple[int, int, int]] = []
    adj = [0] * n
    for orb in order:
        new_adj = try_add(adj, orb)
        if new_adj is not None and is_ok(n, new_adj, forbidden):
            adj = new_adj
            chosen.extend(orb)
    return n, chosen


def cmd_circulant(args) -> int:
    """Every circulant triple system on Z_n made of one or two full orbits {0,a,b} (plus each
    short orbit {0,n/3,2n/3} when 3 | n, with and without) that is forbidden-free."""
    found = 0
    for n in range(args.lo, args.hi + 1):
        orbs = base_triples(n, 1)
        full = [o for o in orbs if len(o) == n]
        short = [o for o in orbs if len(o) < n]
        tested = arrow = 0
        for k in (1, 2):
            for c in combinations(full, k):
                for e in [()] + [(s,) for s in short]:
                    adj = try_add([0] * n, [t for o in c + e for t in o])
                    if adj is None or not is_ok(n, adj, args.forbidden):
                        continue
                    triples = sorted({t for o in c + e for t in o})
                    tested += 1
                    if two_colouring(n, triples) is None:
                        arrow += 1
                        found += 1
                        print(f"ARROWS n={n} bases={[min(o) for o in c + e]}", flush=True)
        print(f"circulant n={n} {args.forbidden}-free systems tested={tested} arrowing={arrow}", flush=True)
    return 0


def cmd_poly(args) -> int:
    rng = random.Random(args.seed)
    orbits = base_triples(args.m, args.b)
    n = args.m * args.b
    best = hits = 0
    t0 = time.time()
    for trial in range(args.trials):
        n, triples = greedy_poly(args.m, args.b, args.forbidden, rng, orbits)
        triples = core(n, triples)
        best = max(best, len(triples))
        if triples and two_colouring(n, triples) is None:
            hits += 1
            out = HERE / f"hit_{args.forbidden}_m{args.m}_b{args.b}_s{args.seed}_{trial}.json"
            write_witness(out, n, triples, args.forbidden)
            print(f"ARROWS m={args.m} b={args.b} n={n} triples={len(triples)} -> {out}", flush=True)
            if args.stop:
                break
    print(
        f"poly m={args.m} b={args.b} n={n} {args.forbidden} trials={args.trials} seed={args.seed} "
        f"orbits={len(orbits)} max_core_triples={best} arrowing={hits} time={time.time() - t0:.0f}s",
        flush=True,
    )
    return 0


def far_pairs(n: int, adj: list[int], k: int = 4) -> set[tuple[int, int]]:
    """Pairs at graph distance >= k."""
    out = set()
    for s in range(n):
        seen = (1 << s)
        frontier = seen
        for _ in range(k - 1):
            nxt = 0
            f = frontier
            while f:
                low = f & -f
                nxt |= adj[low.bit_length() - 1]
                f ^= low
            frontier = nxt & ~seen
            seen |= frontier
        for t in range(s + 1, n):
            if not (seen >> t) & 1:
                out.add((s, t))
    return out


def cmd_repair(args) -> int:
    """Delete `delete` vertices of G8 (vertex 0 and random others), then add random triples
    whose pairs are at distance >= 4 (this keeps the graph C4-free) until none is left, and test
    arrowing. G8 is vertex-transitive, so deleting vertex 0 first loses nothing."""
    rng = random.Random(args.seed)
    n0, t0 = g8_triples()
    hits = best = 0
    for trial in range(args.trials):
        dele = {0}
        while len(dele) < args.delete:
            dele.add(rng.randrange(n0))
        keep = [v for v in range(n0) if v not in dele]
        relab = {v: i for i, v in enumerate(keep)}
        n = len(keep)
        triples = [tuple(sorted(relab[x] for x in t)) for t in t0 if not (set(t) & dele)]
        added = 0
        while True:
            far = far_pairs(n, adjacency(n, triples))
            cand = [(u, v, w) for (u, v) in far for w in range(v + 1, n) if (u, w) in far and (v, w) in far]
            if not cand:
                break
            triples.append(rng.choice(cand))
            added += 1
        assert is_ok(n, adjacency(n, triples), "C4")
        best = max(best, added)
        if two_colouring(n, core(n, triples)) is None:
            hits += 1
            out = HERE / f"hit_C4_repair_d{args.delete}_s{args.seed}_{trial}.json"
            write_witness(out, n, core(n, triples), "C4")
            print(f"ARROWS repair n={n} added={added} -> {out}", flush=True)
            if args.stop:
                break
    print(f"repair delete={args.delete} trials={args.trials} seed={args.seed} max_added={best} arrowing={hits}", flush=True)
    return 0


def improve_colouring(col, triples, T, n, rng, passes=2):
    """Greedy flips that keep `triples` properly coloured and shrink the number of orbits
    (rows of T) holding a monochromatic triple: a shorter, stronger CEGAR clause."""
    import numpy as np

    c = np.array(col, dtype=np.int8)
    through = [[] for _ in range(n)]
    for t in triples:
        for x in t:
            through[x].append(t)

    def size(arr):
        return int(((arr[T[:, :, 0]] == arr[T[:, :, 1]]) & (arr[T[:, :, 1]] == arr[T[:, :, 2]])).any(axis=1).sum())

    cur = size(c)
    for _ in range(passes):
        order = list(range(n))
        rng.shuffle(order)
        for v in order:
            c[v] ^= 1
            if any(c[a] == c[b] == c[d] for a, b, d in through[v]):
                c[v] ^= 1
                continue
            new = size(c)
            if new < cur or (new == cur and rng.random() < 0.3):
                cur = new
            else:
                c[v] ^= 1
    return [int(x) for x in c]


def cegar(m: int, b: int, forbidden: str, max_iter: int, time_limit: float, log=print, min_deg: int = 0,
          images: int = 0, seed: int = 1, improve: int = 0):
    """Counterexample-guided search over unions of Z_m-orbits on b blocks.

    Outer SAT: one variable per orbit (orbits that are not forbidden-free on their own are
    dropped). Two orbits sharing a pair are exclusive (at most one per pair class). Each
    forbidden configuration found in a candidate adds a clause excluding that set of orbits;
    each 2-colouring found for a candidate adds the clause "some chosen orbit has a
    monochromatic triple under it". Outer UNSAT means: no union of these orbits is
    forbidden-free and arrows (computational evidence, no certificate). Returns
    ("witness", triples) / ("none", stats) / ("timeout", stats).
    """
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Solver

    n = m * b
    orbits = []
    for o in base_triples(m, b):
        adj = try_add([0] * n, o)
        if adj is not None and is_ok(n, adj, forbidden):
            orbits.append(sorted(o))
    norb = len(orbits)
    import numpy as np
    from math import gcd

    rng = random.Random(seed)
    units = [u for u in range(1, m) if gcd(u, m) == 1] or [1]
    # Orbits of a short orbit (size m/3) are padded by repeating their triples.
    T = np.array([(o * m)[:m] for o in orbits], dtype=np.int32).reshape(len(orbits), m, 3)
    edge_orbits: dict[tuple[int, int], list[int]] = {}
    for i, o in enumerate(orbits):
        for t in o:
            for e in combinations(t, 2):
                edge_orbits.setdefault(e, []).append(i)
    s = Solver(name="cadical153")
    top = norb
    seen_lists = set()
    for e, lst in edge_orbits.items():
        key = tuple(sorted(set(lst)))
        if len(key) < 2 or key in seen_lists:
            continue
        seen_lists.add(key)
        enc = CardEnc.atmost(lits=[i + 1 for i in key], bound=1, top_id=top, encoding=EncType.seqcounter)
        top = max(top, enc.nv)
        for cl in enc.clauses:
            s.add_clause(cl)
    # Exact forbidden-freeness: edge-class variables and "at most one common neighbour".
    def ecls(u: int, v: int) -> tuple[int, int]:
        """Canonical representative of the Z_m-class of the pair {u, v}."""
        best = None
        for sh in range(m):
            a = (u // m) * m + (u % m + sh) % m
            bb = (v // m) * m + (v % m + sh) % m
            key = (min(a, bb), max(a, bb))
            if best is None or key < best:
                best = key
        return best

    evar: dict[tuple[int, int], int] = {}
    cls_of: dict[tuple[int, int], tuple[int, int]] = {}
    for u in range(n):
        for v in range(u + 1, n):
            c = ecls(u, v)
            cls_of[(u, v)] = c
            if c not in evar:
                top += 1
                evar[c] = top
    holders: dict[int, set[int]] = {}
    for i, o in enumerate(orbits):
        for t in o:
            for e in combinations(t, 2):
                holders.setdefault(evar[cls_of[e]], set()).add(i)
    for ev in evar.values():
        hs = holders.get(ev, set())
        s.add_clause([-ev] + [i + 1 for i in sorted(hs)])
        for i in hs:
            s.add_clause([-(i + 1), ev])

    def E(u: int, v: int) -> int:
        return evar[cls_of[(min(u, v), max(u, v))]]

    for c in sorted(set(cls_of.values())):
        u, v = c
        ps = []
        for w in range(n):
            if w in (u, v):
                continue
            top += 1
            s.add_clause([-E(u, w), -E(w, v), top])
            ps.append(top)
        if forbidden == "J4":
            # at most one common neighbour only for adjacent pairs
            top += 1
            gate = top
            s.add_clause([-E(u, v), gate])
            enc = CardEnc.atmost(lits=ps, bound=1, top_id=top, encoding=EncType.seqcounter)
            top = max(top, enc.nv)
            for cl in enc.clauses:
                s.add_clause(cl + [-gate])
        else:
            enc = CardEnc.atmost(lits=ps, bound=1, top_id=top, encoding=EncType.seqcounter)
            top = max(top, enc.nv)
            for cl in enc.clauses:
                s.add_clause(cl)
    if min_deg:
        # every vertex of block 0 (hence of every block, by symmetry) lies in >= min_deg triples
        for blk in range(b):
            v = blk * m
            lits = []
            for i, o in enumerate(orbits):
                k = sum(1 for t in o if v in t)
                for j in range(k):
                    if j == 0:
                        lits.append(i + 1)
                    else:  # a fresh copy of the orbit variable (cardinality needs distinct literals)
                        top += 1
                        s.add_clause([-top, i + 1])
                        s.add_clause([top, -(i + 1)])
                        lits.append(top)
            enc = CardEnc.atleast(lits=lits, bound=min_deg, top_id=top, encoding=EncType.seqcounter)
            top = max(top, enc.nv)
            for cl in enc.clauses:
                s.add_clause(cl)
    t0 = time.time()
    it = n_forb = n_col = 0
    while it < max_iter and time.time() - t0 < time_limit:
        it += 1
        if not s.solve():
            s.delete()
            return "none", dict(iters=it, orbits=norb, forb=n_forb, col=n_col, time=time.time() - t0)
        model = s.get_model()
        chosen = [i for i in range(norb) if model[i] > 0]
        triples = [t for i in chosen for t in orbits[i]]
        owner = {}
        for i in chosen:
            for t in orbits[i]:
                for e in combinations(t, 2):
                    owner[e] = i
        adj = adjacency(n, triples)
        added = 0
        for u in range(n):
            for v in range(u + 1, n):
                if forbidden == "J4" and not (adj[u] >> v) & 1:
                    continue
                common = adj[u] & adj[v]
                if common.bit_count() > 1:
                    ws = [w for w in range(n) if (common >> w) & 1][:2]
                    es = [tuple(sorted((u, w))) for w in ws] + [tuple(sorted((v, w))) for w in ws]
                    if forbidden == "J4":
                        es.append((u, v))
                    cl = sorted({owner[e] for e in es})
                    s.add_clause([-(i + 1) for i in cl])
                    added += 1
        if added:
            raise AssertionError("exact encoding let a forbidden configuration through")
        col = two_colouring(n, triples)
        if col is None:
            s.delete()
            return "witness", triples
        n_col += 1
        if improve:
            col = improve_colouring(col, triples, T, n, rng, passes=improve)
        for img in range(1 + images):
            if img == 0:
                c_arr = np.array(col, dtype=np.int8)
            else:
                # The colouring moved by a symmetry of the orbit family: a multiplier u, a block
                # permutation and an independent shift in each block. Its clause is valid too.
                u = rng.choice(units)
                perm = list(range(b))
                rng.shuffle(perm)
                shifts = [rng.randrange(m) for _ in range(b)]
                c_arr = np.empty(n, dtype=np.int8)
                for blk in range(b):
                    for r in range(m):
                        c_arr[perm[blk] * m + (u * r + shifts[blk]) % m] = col[blk * m + r]
            mono = ((c_arr[T[:, :, 0]] == c_arr[T[:, :, 1]]) & (c_arr[T[:, :, 1]] == c_arr[T[:, :, 2]])).any(axis=1)
            s.add_clause([int(i) + 1 for i in np.nonzero(mono)[0]])
        if it % 200 == 0:
            log(f"  iter={it} forb_clauses={n_forb} colourings={n_col} chosen={len(chosen)} triples={len(triples)} t={time.time()-t0:.0f}s")
    s.delete()
    return "timeout", dict(iters=it, orbits=norb, forb=n_forb, col=n_col, time=time.time() - t0)


def cmd_cegar(args) -> int:
    for spec in args.mb:
        m, b = map(int, spec.split("x"))
        res, info = cegar(m, b, args.forbidden, args.max_iter, args.time_limit, min_deg=args.min_deg,
                          images=args.images, seed=args.seed, improve=args.improve)
        if res == "witness":
            n = m * b
            out = HERE / f"hit_{args.forbidden}_cegar_m{m}_b{b}.json"
            write_witness(out, n, core(n, info), args.forbidden)
            print(f"cegar m={m} b={b} n={m*b} {args.forbidden}: ARROWS triples={len(info)} -> {out}", flush=True)
        else:
            print(f"cegar m={m} b={b} n={m*b} {args.forbidden} min_deg={args.min_deg} images={args.images} improve={args.improve}: {res} {info}", flush=True)
    return 0


def is_ok_blocks(m: int, b: int, adj: list[int], forbidden: str) -> bool:
    """is_ok for a Z_m-invariant graph: it suffices to check pairs whose first vertex is the
    first vertex of a block."""
    n = m * b
    for blk in range(b):
        u = blk * m
        au = adj[u]
        for v in range(n):
            if v == u or (forbidden == "J4" and not (au >> v) & 1):
                continue
            if (au & adj[v]).bit_count() > 1:
                return False
    return True


def cmd_clique(args) -> int:
    """Exhaustive search over unions of Z_m-orbits on b blocks in which every vertex lies in
    between dmin and dmax triples (per block, so exactly by symmetry), forbidden-free at every
    step; each complete union is tested for arrowing with the SAT solver."""
    m, b, forbidden = args.m, args.b, args.forbidden
    n = m * b
    orbits = []
    for o in base_triples(m, b):
        adj = try_add([0] * n, o)
        if adj is not None and is_ok(n, adj, forbidden):
            dc = [0] * b
            for t in o:
                for x in t:
                    dc[x // m] += 1
            orbits.append((sorted(o), [d // m for d in dc], adj))
    # Classes of orbits under the symmetries of the whole family: multipliers r -> u r,
    # permutations of the blocks, and a separate shift in each block. Every union S of orbits
    # has an image that contains the representative of the smallest class S meets and
    # otherwise only orbits of classes >= it, so the search starts from class representatives.
    from math import gcd

    where = {}
    for i, (o, _, _) in enumerate(orbits):
        for t in o:
            where[t] = i
    gens = [lambda blk, r, u=u: (blk, (u * r) % m) for u in range(2, m) if gcd(u, m) == 1]
    for j in range(b):
        gens.append(lambda blk, r, j=j: (blk, (r + 1) % m if blk == j else r))
        for k in range(j + 1, b):
            gens.append(lambda blk, r, j=j, k=k: ((k if blk == j else j if blk == k else blk), r))
    cls = [-1] * len(orbits)
    ncls = 0
    for i in range(len(orbits)):
        if cls[i] != -1:
            continue
        cls[i] = ncls
        stack = [i]
        while stack:
            x = stack.pop()
            t = orbits[x][0][0]
            for g in gens:
                img = tuple(sorted(blk * m + r for blk, r in (g(v // m, v % m) for v in t)))
                y = where.get(img)
                if y is None:
                    raise AssertionError("symmetry image of a valid orbit is not a valid orbit")
                if cls[y] == -1:
                    cls[y] = ncls
                    stack.append(y)
        ncls += 1
    order = sorted(range(len(orbits)), key=lambda i: (cls[i], i))
    orbits = [orbits[i] for i in order]
    cls = [cls[i] for i in order]
    first_of = {}
    for i, c in enumerate(cls):
        first_of.setdefault(c, i)
    t0 = time.time()
    stats = dict(nodes=0, leaves=0, arrowing=0)
    best = []

    def dfs(start, chosen, adj, deg):
        stats["nodes"] += 1
        if time.time() - t0 > args.time_limit:
            raise TimeoutError
        if all(d >= args.dmin for d in deg):
            stats["leaves"] += 1
            triples = [t for i in chosen for t in orbits[i][0]]
            if two_colouring(n, triples) is None:
                stats["arrowing"] += 1
                best.append(list(chosen))
                out = HERE / f"hit_{forbidden}_clique_m{m}_b{b}_{stats['arrowing']}.json"
                write_witness(out, n, core(n, triples), forbidden)
                print(f"ARROWS m={m} b={b} n={n} triples={len(triples)} orbits={chosen} -> {out}", flush=True)
                if args.stop:
                    raise StopIteration
        for i in range(start, len(orbits)):
            o, dc, oadj = orbits[i]
            nd = [deg[j] + dc[j] for j in range(b)]
            if any(x > args.dmax for x in nd):
                continue
            # the lowest-degree-deficient block must eventually be served; prune by ordering:
            new_adj = [adj[k] | oadj[k] for k in range(n)]
            if any((adj[k] & oadj[k]) for k in range(0, n, m)):
                continue  # shares an edge (checked on block representatives; Z_m-invariant)
            if not is_ok_blocks(m, b, new_adj, forbidden):
                continue
            dfs(i + 1, chosen + [i], new_adj, nd)

    status = "complete"
    try:
        for c in range(ncls):
            i = first_of[c]
            o, dc, oadj = orbits[i]
            if any(x > args.dmax for x in dc):
                continue
            dfs(i + 1, [i], list(oadj), list(dc))
    except TimeoutError:
        status = "timeout"
    except StopIteration:
        status = "stopped"
    print(
        f"clique m={m} b={b} n={n} {forbidden} deg=[{args.dmin},{args.dmax}] orbits={len(orbits)} classes={ncls} "
        f"{status} nodes={stats['nodes']} leaves={stats['leaves']} arrowing={stats['arrowing']} "
        f"time={time.time() - t0:.0f}s",
        flush=True,
    )
    return 0


def cmd_g8(args) -> int:
    n, triples = g8_triples()
    assert is_ok(n, adjacency(n, triples), "C4")
    assert len(triples) == 84 and all(d == 4 for d in degrees(n, triples))
    print("G8: 63 vertices, 84 triangles, C4-free; SAT says 2-colourable:", two_colouring(n, triples) is not None)
    if args.out:
        write_witness(Path(args.out), n, triples, "C4")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("g8")
    g.add_argument("out", nargs="?")
    c = sub.add_parser("circulant")
    c.add_argument("lo", type=int)
    c.add_argument("hi", type=int)
    c.add_argument("--forbidden", default="C4", choices=["C4", "J4"])
    q = sub.add_parser("poly")
    q.add_argument("--m", type=int, required=True)
    q.add_argument("--b", type=int, required=True)
    q.add_argument("--trials", type=int, default=100)
    q.add_argument("--seed", type=int, default=1)
    q.add_argument("--forbidden", default="C4", choices=["C4", "J4"])
    q.add_argument("--stop", action="store_true")
    r = sub.add_parser("repair")
    r.add_argument("--delete", type=int, default=1)
    r.add_argument("--trials", type=int, default=20)
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--stop", action="store_true")
    k = sub.add_parser("cegar")
    k.add_argument("mb", nargs="+", help="specs like 7x9 (m x b)")
    k.add_argument("--forbidden", default="C4", choices=["C4", "J4"])
    k.add_argument("--max-iter", type=int, default=100000)
    k.add_argument("--time-limit", type=float, default=600)
    k.add_argument("--min-deg", type=int, default=0)
    k.add_argument("--images", type=int, default=20, help="symmetric images of each colouring clause")
    k.add_argument("--seed", type=int, default=1)
    k.add_argument("--improve", type=int, default=0, help="greedy passes shortening each colouring clause")
    cq = sub.add_parser("clique")
    cq.add_argument("--m", type=int, required=True)
    cq.add_argument("--b", type=int, required=True)
    cq.add_argument("--dmin", type=int, default=4)
    cq.add_argument("--dmax", type=int, default=4)
    cq.add_argument("--forbidden", default="C4", choices=["C4", "J4"])
    cq.add_argument("--time-limit", type=float, default=600)
    cq.add_argument("--stop", action="store_true")
    args = p.parse_args(argv)
    return {"clique": cmd_clique, "g8": cmd_g8, "circulant": cmd_circulant, "poly": cmd_poly, "repair": cmd_repair, "cegar": cmd_cegar}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
