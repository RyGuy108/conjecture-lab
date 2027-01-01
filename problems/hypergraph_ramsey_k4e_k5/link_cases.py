"""Largest codegree at most 3 at n = 14, by the link of a point of large degree.

Let c be a good colouring of T(14) in which every pair has codegree at most 3, and let the link
of a point v be the graph on the other 13 points whose edges are the pairs {x,y} with {v,x,y}
red. The link is triangle-free (a triangle {x,y,z} makes the 4-set {v,x,y,z} hold 3 red
triples), and the degree of x in it is the codegree of {v,x}, so at most 3; hence it has at most
floor(39/2) = 19 edges. If some link has at least 18 edges, relabel v = 0: then c satisfies the
formula of one of the graphs listed by `link_graphs` (one per isomorphism class), which fixes
the 78 triples {0,x,y}. Why some link has at least 18 edges is a separate step (RESULT.md).

    python problems/hypergraph_ramsey_k4e_k5/link_cases.py graphs
    python ... run WORKDIR CHECKER [--jobs J] [--tmp DIR]
        One CaDiCaL call per graph, from scratch, with an LRAT proof checked by CHECKER as in
        codegree_cubes.py; resumes from WORKDIR/links.jsonl.
"""

from __future__ import annotations

import argparse
import itertools
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import codegree_cubes as cd  # noqa: E402
    import search  # noqa: E402
else:
    from . import codegree_cubes as cd  # noqa: E402
    from . import search  # noqa: E402

N = 14
BUDGET = 50_000_000


def canonical(adj: tuple[int, ...]) -> tuple[int, ...]:
    """Canonical form of a graph given by neighbour masks: least relabelled mask tuple over the
    discrete colourings reached by colour refinement and individualisation."""
    n = len(adj)
    nbrs = [[j for j in range(n) if adj[i] >> j & 1] for i in range(n)]
    best = None

    def refine(col):
        while True:
            keys = [(col[i], tuple(sorted(col[j] for j in nbrs[i]))) for i in range(n)]
            rank = {k: r for r, k in enumerate(sorted(set(keys)))}
            new = [rank[k] for k in keys]
            if len(rank) == len(set(col)):
                return new, len(rank)
            col = new

    stack = [[0] * n]
    while stack:
        col, cells = refine(stack.pop())
        if cells == n:
            out = [0] * n
            for i in range(n):
                for j in nbrs[i]:
                    out[col[i]] |= 1 << col[j]
            if best is None or tuple(out) < best:
                best = tuple(out)
            continue
        size = [0] * cells
        for x in col:
            size[x] += 1
        cell = next(r for r in range(cells) if size[r] > 1)
        for i in range(n):
            if col[i] == cell:
                new = [2 * x + 1 for x in col]
                new[i] -= 1
                stack.append(new)
    return best


def link_graphs(n: int = N - 1, top: int = 3, low: int = 18) -> list[tuple[int, ...]]:
    """Triangle-free graphs on n vertices with maximum degree at most `top` and at least `low`
    edges, one per isomorphism class. Every such graph arises by adding a vertex of minimum
    degree last, again and again: deleting a vertex of degree d <= 2e/m from a graph with m
    vertices and e edges leaves one with e - d edges, and that bounds from below the edges
    needed at each stage."""
    need = {n: low}
    for m in range(n, 1, -1):
        # least e' = e - d over the graphs on m vertices with e >= need[m], d <= min(top, 2e/m)
        need[m - 1] = min(e - min(top, 2 * e // m) for e in range(need[m], top * m // 2 + 1))
    level = {(0,)}
    for m in range(1, n):
        new = set()
        for g in level:
            deg = [x.bit_count() for x in g]
            edges = sum(deg) // 2
            free = [i for i in range(m) if deg[i] < top]
            for d in range(top + 1):
                if edges + d < need[m + 1]:
                    continue
                for s in itertools.combinations(free, d):
                    mask = sum(1 << i for i in s)
                    if any(g[i] & mask for i in s):
                        continue
                    if any(deg[i] + (i in s) < d for i in range(m)):
                        continue  # the new vertex must have minimum degree
                    h = tuple(g[i] | (1 << m if i in s else 0) for i in range(m)) + (mask,)
                    new.add(canonical(h))
        level = new
    return sorted(g for g in level if sum(x.bit_count() for x in g) // 2 >= low)


def base_formula(cap: int = 3):
    """(var, clauses, z): a good colouring of T(14) with every codegree at most cap."""
    triples = list(itertools.combinations(range(N), 3))
    var = {t: i + 1 for i, t in enumerate(triples)}
    clauses, nextvar = search.base_clauses(N, var), len(triples) + 1
    for a, b in itertools.combinations(range(N), 2):
        xs = [var[tuple(sorted((a, b, x)))] for x in range(N) if x not in (a, b)]
        new, nextvar = cd.at_most(xs, cap, nextvar)
        clauses += new
    return var, clauses, nextvar


def link_literals(var, g) -> list[int]:
    return [var[(0, x + 1, y + 1)] * (1 if g[x] >> y & 1 else -1)
            for x, y in itertools.combinations(range(N - 1), 2)]


_base: list = []


def solve_graph(job) -> dict:
    index, g, checker, tmp = job
    if not _base:
        var, clauses, z = base_formula()
        _base.extend([var, clauses, z, cd.dimacs(clauses)])
    var, clauses, z, text = _base
    extra = cd.unit_clauses(link_literals(var, g), z)
    cnf, proof = Path(tmp) / f"link{index}.cnf", Path(tmp) / f"link{index}.lrat"
    t0 = time.time()
    rec = {"index": index, "graph": list(g)}
    try:
        result, rec["conflicts"], model = cd.solve(clauses + extra, proof, BUDGET)
        if result is None:
            rec["open"] = True
        elif result:
            true = {x for x in model if x > 0}
            rec["red"] = [list(t) for t, v in var.items() if v in true]
        else:
            with open(cnf, "w") as f:
                f.write(f"p cnf {z} {len(clauses) + len(extra)}\n" + text + cd.dimacs(extra))
            chk = subprocess.run([checker, str(cnf), str(proof)], capture_output=True, text=True)
            if chk.returncode != 0 or "s VERIFIED" not in chk.stdout:
                raise RuntimeError(f"proof rejected at graph {index}: {chk.stdout[-200:]}")
            rec["proof_sha256"], rec["proof_bytes"] = cd.sha256(proof), proof.stat().st_size
    finally:
        for p in (cnf, proof):
            p.unlink(missing_ok=True)
    rec["total_s"] = round(time.time() - t0, 2)
    return rec


def run(a) -> int:
    from concurrent.futures import ProcessPoolExecutor, as_completed
    wd = Path(a.workdir)
    wd.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.mkdtemp(dir=a.tmp or wd)
    log = wd / "links.jsonl"
    done = {json.loads(x)["index"] for x in open(log)} if log.exists() else set()
    jobs = [(i, g, a.checker, tmp) for i, g in enumerate(link_graphs()) if i not in done]
    with ProcessPoolExecutor(a.jobs, max_tasks_per_child=100) as ex, open(log, "a") as out:
        for fut in as_completed([ex.submit(solve_graph, j) for j in jobs]):
            r = fut.result()
            out.write(json.dumps(r) + "\n")
            out.flush()
            if "red" in r:
                print("SAT", r, flush=True)
                ex.shutdown(cancel_futures=True)
                return 2
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("graphs")
    p = sub.add_parser("run")
    p.add_argument("workdir")
    p.add_argument("checker")
    p.add_argument("--jobs", type=int, default=2)
    p.add_argument("--tmp", default="")
    a = ap.parse_args(argv)
    if a.cmd == "graphs":
        gs = link_graphs()
        by: dict[int, int] = {}
        for g in gs:
            e = sum(x.bit_count() for x in g) // 2
            by[e] = by.get(e, 0) + 1
        print(len(gs), "graphs, by number of edges", by)
        return 0
    return run(a)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
