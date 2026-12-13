"""Delete-and-augment search (search side; nothing here is trusted).

Start from a 4-chromatic girth->=6 graph G on n0 > 63 vertices, delete a set S of n0 - 63
vertices, and ask: is there a set F of new edges such that H = G - S plus F has girth >= 6 and
no proper 3-colouring? Decided exactly (up to solver correctness) by counterexample-guided
search with CaDiCaL:

- candidates: pairs at distance >= 5 in G - S (the only edges that can be added alone);
- master: one variable per candidate; a proposed F is extended greedily to a maximal
  girth-preserving set; if H + F has a cycle of length <= 5 (through two or more new edges)
  the clause "not all of these new edges" is learned;
- if H + F is 3-colourable with colouring c, every graph G - S + F' that c does not colour
  properly must contain a candidate edge that c makes monochromatic, so the clause "some
  candidate monochromatic under c" is learned. An empty clause means no F exists;
- a non-3-colourable H + F is a witness, written to the output file for verify.py's pipeline.

Usage: python augment.py WITNESS.json OUT.jsonl MODE COUNT SEED
  MODE = random (S uniform), ball (S inside a small ball), path (S along a path).
Prints one line per instance: S, candidates, iterations, verdict.
"""

from __future__ import annotations

import json
import random
import sys
import time

from pysat.solvers import Solver


def bfs_dist(adj, src, limit):
    dist = {src: 0}
    front = [src]
    for d in range(1, limit + 1):
        nxt = []
        for x in front:
            for y in adj[x]:
                if y not in dist:
                    dist[y] = d
                    nxt.append(y)
        front = nxt
    return dist


def short_cycle(adj, n, new_edges):
    """A cycle of length <= 5 using at least one new edge, as a list of edges, or None."""
    for (u, v) in new_edges:
        # shortest u-v path avoiding the edge u-v, length <= 4
        par = {u: None}
        front = [u]
        found = False
        for _ in range(4):
            nxt = []
            for x in front:
                for y in adj[x]:
                    if x == u and y == v:
                        continue
                    if y not in par:
                        par[y] = x
                        nxt.append(y)
                        if y == v:
                            found = True
            front = nxt
            if found:
                break
        if found:
            path = []
            y = v
            while par[y] is not None:
                path.append((min(y, par[y]), max(y, par[y])))
                y = par[y]
            return path + [(min(u, v), max(u, v))]
    return None


def colour(n, adj):
    with Solver(name="cadical195") as s:
        for v in range(n):
            s.add_clause([3 * v + 1, 3 * v + 2, 3 * v + 3])
            for w in adj[v]:
                if w > v:
                    for c in range(3):
                        s.add_clause([-(3 * v + c + 1), -(3 * w + c + 1)])
        s.add_clause([1])
        if not s.solve():
            return None
        m = set(x for x in s.get_model() if x > 0)
        return [next(c for c in range(3) if 3 * v + c + 1 in m) for v in range(n)]


def augment(n, base_edges, rng, max_iter=200000):
    adj0 = [set() for _ in range(n)]
    for u, v in base_edges:
        adj0[u].add(v)
        adj0[v].add(u)
    cands = []
    for u in range(n):
        d = bfs_dist(adj0, u, 4)
        for v in range(u + 1, n):
            if v not in d:
                cands.append((u, v))
    idx = {e: i + 1 for i, e in enumerate(cands)}
    master = Solver(name="cadical195")
    it = 0
    while it < max_iter:
        it += 1
        if not master.solve():
            master.delete()
            return "none", len(cands), it, None
        model = master.get_model() or []
        chosen = [cands[x - 1] for x in model if 0 < x <= len(cands)]
        adj = [set(s) for s in adj0]
        for u, v in chosen:
            adj[u].add(v)
            adj[v].add(u)
        cyc = short_cycle(adj, n, chosen)
        if cyc is not None:
            master.add_clause([-idx[e] for e in cyc if e in idx])
            continue
        # extend greedily (random order) to a maximal girth-preserving set
        free = [e for e in cands if e not in set(chosen)]
        rng.shuffle(free)
        for (u, v) in free:
            if u in adj[v]:
                continue
            d = bfs_dist(adj, u, 4)
            if v not in d:
                adj[u].add(v)
                adj[v].add(u)
        col = colour(n, adj)
        if col is None:
            master.delete()
            edges = sorted((u, v) for u in range(n) for v in adj[u] if u < v)
            return "WITNESS", len(cands), it, edges
        cl = [idx[(u, v)] for (u, v) in cands if col[u] == col[v]]
        if not cl:
            master.delete()
            return "none", len(cands), it, None
        master.add_clause(cl)
    master.delete()
    return "limit", len(cands), it, None


def main() -> int:
    wit, out, mode, count, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    rec = json.load(open(wit))
    n0 = rec["n"]
    E = [tuple(e) for e in rec["edges"]]
    adjg = [set() for _ in range(n0)]
    for u, v in E:
        adjg[u].add(v)
        adjg[v].add(u)
    k = n0 - 63
    rng = random.Random(seed)
    stats = {}
    t0 = time.time()
    for _ in range(count):
        if mode == "random":
            S = rng.sample(range(n0), k)
        elif mode == "ball":
            c = rng.randrange(n0)
            ball = sorted(bfs_dist(adjg, c, 2))
            S = rng.sample(ball, k)
        else:  # path
            S = [rng.randrange(n0)]
            while len(S) < k:
                nb = [w for w in adjg[S[-1]] if w not in S]
                S.append(rng.choice(nb))
        keep = [v for v in range(n0) if v not in S]
        lab = {v: i for i, v in enumerate(keep)}
        base = [(lab[u], lab[v]) for u, v in E if u in lab and v in lab]
        verdict, nc, it, edges = augment(63, base, rng)
        stats[verdict] = stats.get(verdict, 0) + 1
        print(f"S={sorted(S)} cands={nc} iters={it} {verdict}", flush=True)
        if edges:
            with open(out, "a") as f:
                f.write(json.dumps({"n": 63, "edges": edges, "seed_graph": wit, "deleted": sorted(S)}) + "\n")
    print(f"SUMMARY {wit} mode={mode} k={k} instances={count} {stats} t={time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
