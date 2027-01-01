"""n = 14 by the largest codegree: is there a good colouring of the triples of [14]?

A second decomposition of the question of cube_conquer.py, with far fewer and easier cubes.
Run from the repo root with python-sat 1.9.dev27 (CaDiCaL 1.9.5). CHECKER is lrat_check built
from lrat_check.c, SPLITTER is split_literal.so built from split_literal.c:

    gcc -O2 -o lrat_check problems/hypergraph_ramsey_k4e_k5/lrat_check.c
    gcc -O2 -shared -fPIC -o split_literal.so problems/hypergraph_ramsey_k4e_k5/split_literal.c

    python problems/hypergraph_ramsey_k4e_k5/codegree_cubes.py cases [N]
        List the cases (codegree, inner 3-graph, variables, clauses).
    python ... run WORKDIR CHECKER SPLITTER [--n N] [--budget C] [--jobs J] [--hours H]
            [--tmp DIR] [--only CASE,CASE,...]
        Solve every case by a binary cube tree. Each node is solved from scratch by CaDiCaL
        with a text LRAT proof and a budget of C conflicts; an UNSAT node is a leaf: its proof
        is checked with CHECKER, its SHA-256 and size are recorded, and it is deleted. An
        undecided node is split on one triple (red / blue). A SAT node is a good colouring: it
        is written to WORKDIR/witness.json and the run stops. Resumes from
        WORKDIR/nodes.jsonl. --tmp holds the CNFs and proofs while they are checked.
    python ... manifest WORKDIR OUT.json
        The trees in preorder, with the proof hashes.
    python ... check-manifest [MANIFEST]
        Exact check without a solver: the cases are the ones derived here, each formula has the
        recorded SHA-256, and each preorder list is one complete binary tree whose leaves are
        all refuted. Exit code 0 only if nothing is open.
    python ... redo MANIFEST CASE LEAF CHECKER WORKDIR
        Re-solve leaf number LEAF (from 0, in preorder) of case CASE ("5.0") and compare hashes.

Why the cases are enough. Let c be a good colouring of T(n), and let the codegree of a pair
{a,b} be the number of points x with {a,b,x} red. Let k be the largest codegree, {a,b} a pair
with codegree k, and N the set of its k points x.
  1. For x, y in N the triples {a,x,y} and {b,x,y} are blue, because {a,b,x} and {a,b,y} are
     red and the 4-set {a,b,x,y} has at most 2 red triples.
  2. So every 4-subset Q of N contains a red triple: the 5-set Q + {a} has one, and by 1 it
     does not contain a. Q has at most 2 red triples. `inner_classes(k)` lists all such 3-graphs
     on k points up to isomorphism, by extending those on k - 1 points in all ways; there are
     none on 8 points, so k <= 7. For k <= 3 there is no 4-subset and all 3-graphs are listed.
     Among the pairs of codegree k take {a,b} with the fewest red triples inside N, say r.
  3. k >= 1, since a colouring with no red triple has a blue 5-set.
  4. Relabel: {a,b} = {0,1}, N = {2,...,k+1}, with the inner 3-graph equal to its listed
     representative. This is the case (k, representative). It fixes the colours of {0,1,x} for
     all x and of the triples inside N, and says that every pair has codegree at most k. For
     k <= 4 it also says that the k points of every pair of codegree k span at least r red
     triples (`neighbourhoods`; left out for k >= 5, where this takes too many clauses).
  5. Let G be the group of all relabellings that fix {0,1}, N and the inner 3-graph, each as a
     set. G maps the colourings of the case to colourings of the case. The least 0/1 vector x
     (in the order `triple_order`, blue = 0) of an orbit satisfies x <=_lex x o s for every s in
     G, in particular for the s used in `symmetries`: the transpositions outside {0,1} + N,
     and the involutions of G that fix every point outside {0,1} + N.
So if a good colouring of T(n) exists, the formula of one of the cases is satisfiable.

The formula of a case: search.base_clauses(n); for each pair except {0,1} a sequential counter
saying that its codegree is at most k (true counter variables are implied by true triples, so
any colouring with these codegrees extends to them); the clauses of `neighbourhoods`; the
lex-leader clauses; the fixed colours as unit literals. As in cube_conquer.py no CNF has a unit clause: a literal l that is fixed, by
the case or by the cube, is given by the clauses (l, z) and (l, -z) with a fresh variable z.

Certificates: the proofs are checked by lrat_check.c, this repo's own checker, unless
RESULT.md says otherwise, and they are deleted after the check; the solver is deterministic
under a conflict budget, so `redo` gives the same bytes again.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import heapq
import itertools
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if __package__ in (None, ""):
    sys.path.insert(0, str(HERE))
    import search  # noqa: E402
else:
    from . import search  # noqa: E402

N = 14
BUDGET = 1_000_000
MANIFEST = HERE / "codegree_manifest.json"


# ------------------------------------------------------------------ the cases

def canonical(k: int, edges) -> tuple:
    """Least sorted edge list over all relabellings of range(k)."""
    return min(tuple(sorted(tuple(sorted(p[x] for x in t)) for t in edges))
               for p in itertools.permutations(range(k)))


def inner_classes(k: int) -> list[tuple]:
    """All 3-graphs on range(k) in which every 4-set spans 1 or 2 edges, one per isomorphism
    class, by adding the point m to the classes on range(m) in every possible way."""
    classes: set[tuple] = {()}
    for m in range(2, k):  # from m points to m + 1
        pairs = list(itertools.combinations(range(m), 2))
        place = {p: i for i, p in enumerate(pairs)}
        found = set()
        for old in classes:
            # the 4-sets {a,b,c,m}: the old triple abc and the pairs ab, ac, bc
            quads = [(1 if (a, b, c) in old else 0,
                      (place[(a, b)], place[(a, c)], place[(b, c)]))
                     for a, b, c in itertools.combinations(range(m), 3)]
            due: dict[int, list] = {}
            for q in quads:
                due.setdefault(max(q[1]), []).append(q)
            stack: list[tuple[int, ...]] = [()]
            while stack:
                bits = stack.pop()
                if len(bits) == len(pairs):
                    new = old + tuple((a, b, m) for (a, b), x in zip(pairs, bits) if x)
                    found.add(tuple(sorted(new)))
                    continue
                for x in (0, 1):
                    ext = bits + (x,)
                    if all(1 <= e + sum(ext[i] for i in ps) <= 2
                           for e, ps in due.get(len(bits), ())):
                        stack.append(ext)
        classes = {canonical(m + 1, e) for e in found}
    return sorted(classes)


def cases(n: int = N) -> dict[str, tuple[int, tuple]]:
    out = {}
    k = 1
    while k <= n - 2:
        inner = inner_classes(k)
        if not inner:
            break
        for i, e in enumerate(inner):
            out[f"{k}.{i}"] = (k, e)
        k += 1
    return out


def triple_order(n: int, k: int) -> list[tuple]:
    """The order for lex-leader: the triples inside {0,1} + N; for each other point w the
    triples {0,x,w}, {1,x,w} (x in N); then the triples {x,y,w}; then the rest."""
    core, rest = range(2, k + 2), range(k + 2, n)
    order = list(itertools.combinations(range(k + 2), 3))
    for w in rest:
        order += [(a, x, w) for a in (0, 1) for x in core]
    for w in rest:
        order += [(x, y, w) for x, y in itertools.combinations(core, 2)]
    seen = set(order)
    return order + [t for t in itertools.combinations(range(n), 3) if t not in seen]


def symmetries(n: int, k: int, inner) -> list[list[int]]:
    """Involutions s of range(n) that keep the case: transpositions of the points outside
    {0,1} + N, and all involutions moving only points of {0,1} + N."""
    out = [search.transposition(n, i, j)
           for i, j in itertools.combinations(range(k + 2, n), 2)]
    edges = set(inner)
    for p in itertools.permutations(range(k)):
        if any(p[p[x]] != x for x in range(k)):
            continue
        if {tuple(sorted(p[x] for x in t)) for t in edges} != edges:
            continue
        for swap in (False, True):
            s = list(range(n))
            if swap:
                s[0], s[1] = 1, 0
            for x in range(k):
                s[2 + x] = 2 + p[x]
            if s != list(range(n)):
                out.append(s)
    return out


def at_most(xs: list[int], k: int, nextvar: int) -> tuple[list[list[int]], int]:
    """Sequential counter for "at most k of xs are true", 1 <= k < len(xs): the variable
    r[i][j] is implied when more than j of xs[0..i] are true."""
    cls: list[list[int]] = []
    prev: list[int] = []
    for i, x in enumerate(xs):
        if len(prev) == k:
            cls.append([-x, -prev[k - 1]])
        if i == len(xs) - 1:
            break
        cur = list(range(nextvar, nextvar + min(i + 1, k)))
        nextvar += len(cur)
        cls.append([-x, cur[0]])
        for j, r in enumerate(prev):
            cls.append([-r, cur[j]])
            if j + 1 < len(cur):
                cls.append([-x, -r, cur[j + 1]])
        prev = cur
    return cls, nextvar


def neighbourhoods(n: int, var, k: int, r: int) -> list[list[int]]:
    """For every pair {a,b} and k points N with all {a,b,x}, x in N, red: at least r triples
    inside N are red, i.e. every C(k,3) - r + 1 of them contain a red one. No clauses when this
    holds anyway: r = 0, and r = 1 for k >= 4 (step 2 of the docstring)."""
    cls: list[list[int]] = []
    if r == 0 or (r == 1 and k >= 4):
        return cls
    for a, b in itertools.combinations(range(n), 2):
        for pts in itertools.combinations([x for x in range(n) if x not in (a, b)], k):
            off = [-var[tuple(sorted((a, b, x)))] for x in pts]
            inside = [var[t] for t in itertools.combinations(pts, 3)]
            cls += [off + list(h) for h in itertools.combinations(inside, len(inside) - r + 1)]
    return cls


def lexleader(order, var, perms, nextvar: int) -> tuple[list[list[int]], int]:
    """Clauses forcing x <=_lex x o s for each involution s: as in cube_conquer.py."""
    rank = {t: i for i, t in enumerate(order)}
    cls: list[list[int]] = []
    for s in perms:
        pos = []
        for t in order:
            u = tuple(sorted(s[x] for x in t))
            if rank[t] < rank[u]:
                pos.append((var[t], var[u]))
        prev = None
        for m, (a, b) in enumerate(pos):
            pre = [] if prev is None else [-prev]
            cls.append(pre + [-a, b])
            if m == len(pos) - 1:
                break
            e = nextvar
            nextvar += 1
            cls.append(pre + [-a, -b, e])
            cls.append(pre + [a, b, e])
            prev = e
    return cls, nextvar


def formula(n: int, k: int, inner):
    """(triples, var, clauses, fixed literals, z): the case is clauses + fixed literals."""
    triples = list(itertools.combinations(range(n), 3))
    var = {t: i + 1 for i, t in enumerate(triples)}
    clauses = search.base_clauses(n, var)
    if k <= 4:
        clauses += neighbourhoods(n, var, k, len(inner))
    nextvar = len(triples) + 1
    for a, b in itertools.combinations(range(n), 2):
        if (a, b) != (0, 1) and k < n - 2:
            xs = [var[tuple(sorted((a, b, x)))] for x in range(n) if x not in (a, b)]
            new, nextvar = at_most(xs, k, nextvar)
            clauses += new
    new, nextvar = lexleader(triple_order(n, k), var, symmetries(n, k, inner), nextvar)
    clauses += new
    fixed = [var[(0, 1, x)] if x < k + 2 else -var[(0, 1, x)] for x in range(2, n)]
    edges = set(inner)
    for t in itertools.combinations(range(k), 3):
        v = var[tuple(x + 2 for x in t)]
        fixed.append(v if t in edges else -v)
    assert all(len(c) >= 2 for c in clauses)
    return triples, var, clauses, fixed, nextvar


def unit_clauses(lits, z: int) -> list[list[int]]:
    return [[x, z] for x in lits] + [[x, -z] for x in lits]


def dimacs(clauses) -> str:
    return "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)


def formula_sha256(clauses, fixed, z: int) -> str:
    """SHA-256 of the case as a DIMACS file, with the fixed literals as above."""
    extra = unit_clauses(fixed, z)
    text = f"p cnf {z} {len(clauses) + len(extra)}\n" + dimacs(clauses) + dimacs(extra)
    return hashlib.sha256(text.encode()).hexdigest()


# ------------------------------------------------------------------ solving

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


class Splitter:
    def __init__(self, lib: str, ntriples: int, nbase: int, nvars: int, clauses):
        self.lib = ctypes.CDLL(str(Path(lib).resolve()))
        self.lib.split_new.restype = ctypes.c_void_p
        self.lib.split_choose.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int,
                                          ctypes.c_void_p]
        starts, flat = [0], []
        for c in clauses:
            flat += c
            starts.append(len(flat))
        self.state = ctypes.c_void_p(self.lib.split_new(
            nvars, len(clauses), ntriples, nbase, (ctypes.c_int * len(starts))(*starts),
            (ctypes.c_int * len(flat))(*flat)))

    def choose(self, lits) -> tuple[int, int]:
        """(triple to split on, or 0 or -1 when there is none; number of triples fixed)"""
        nfixed = ctypes.c_int()
        v = self.lib.split_choose(self.state, (ctypes.c_int * len(lits))(*lits), len(lits),
                                  ctypes.byref(nfixed))
        return v, nfixed.value


_case: dict = {}  # per worker process: the formulas already built


def load_case(n: int, name: str):
    if (n, name) not in _case:
        k, inner = cases(n)[name]
        triples, var, clauses, fixed, z = formula(n, k, inner)
        _case[(n, name)] = (triples, var, clauses, fixed, z, dimacs(clauses))
    return _case[(n, name)]


def solve(clauses, proof: Path, budget: int):
    """CaDiCaL 1.9.5 from scratch with a text LRAT proof; (result, conflicts, model)."""
    import pysolvers
    from pysat.solvers import Solver
    solver = Solver(name="cadical195")
    inner = solver.solver
    pysolvers.cadical195_set(inner.cadical, "lrat", 1)
    pysolvers.cadical195_set(inner.cadical, "binary", 0)
    with open(proof, "wb+") as fp:
        inner.prfile = fp
        inner.prfp = pysolvers.cadical195_tracepr(inner.cadical, fp)
        for c in clauses:
            solver.add_clause(c)
        solver.conf_budget(budget)
        result = solver.solve_limited()
        conflicts = solver.accum_stats()["conflicts"]
        pysolvers.flushpr(inner.prfp)
        model = solver.get_model() if result else None
        solver.delete()
    return result, conflicts, model


def node_budget(fixed_here: int, fixed_at_root: int, top: int) -> int:
    """Conflict budget: 30,000 at the root, doubled for every 4 further triples that unit
    propagation fixes, at most `top`. Nodes near the root are hardly ever refuted, so a full
    budget there is wasted. Any budget is sound."""
    return min(top, int(30_000 * 2 ** (max(0, fixed_here - fixed_at_root) / 4)))


def solve_node(n: int, name: str, path: list[int], top: int, checker: str, splitter: str,
               tmp: str, budget: int = 0) -> dict:
    """One node of the tree: refuted with a checked proof, or split, or SAT. The budget is
    node_budget(...) unless given (redo)."""
    triples, var, clauses, fixed, z, text = load_case(n, name)
    v = 0
    if not budget:
        key = (n, name, "split")
        if key not in _case:
            nbase = len(search.base_clauses(n, var))
            sp = Splitter(splitter, len(triples), nbase, z - 1, clauses)
            _case[key] = (sp, sp.choose(fixed)[1])
        sp, root = _case[key]
        v, here = sp.choose(fixed + path)
        # v <= 0: the lookahead alone refutes or completes the node, so solve it out
        budget = node_budget(here, root, top) if v > 0 else 20 * top
    extra = unit_clauses(fixed + path, z)
    tag = name + "_" + hashlib.sha256(repr(path).encode()).hexdigest()[:20]
    cnf, proof = Path(tmp) / f"{tag}.cnf", Path(tmp) / f"{tag}.lrat"
    rec = {"case": name, "path": path, "budget": budget}
    t0 = time.time()
    try:
        result, conflicts, model = solve(clauses + extra, proof, budget)
        rec["conflicts"], rec["solve_s"] = conflicts, round(time.time() - t0, 2)
        if result is True:
            true = {x for x in model if x > 0}
            rec["red"] = [list(t) for i, t in enumerate(triples) if i + 1 in true]
        elif result is False:
            with open(cnf, "w") as f:
                f.write(f"p cnf {z} {len(clauses) + len(extra)}\n" + text + dimacs(extra))
            chk = subprocess.run([checker, str(cnf), str(proof)], capture_output=True, text=True)
            if chk.returncode != 0 or "s VERIFIED" not in chk.stdout:
                raise RuntimeError(f"proof rejected at {name} {path}: {chk.stdout[-200:]}")
            rec["proof_sha256"], rec["proof_bytes"] = sha256(proof), proof.stat().st_size
        elif v <= 0:
            raise RuntimeError(f"undecided and nothing to split on at {name} {path}")
        else:
            rec["split"] = v
    finally:
        for p in (cnf, proof):
            p.unlink(missing_ok=True)
    rec["total_s"] = round(time.time() - t0, 2)
    return rec


def read_nodes(workdir) -> dict:
    nodes = {}
    f = Path(workdir) / "nodes.jsonl"
    if f.exists():
        for line in open(f):
            if line.endswith("\n"):  # a line cut short by a crash is solved again
                r = json.loads(line)
                nodes[(r["case"], tuple(r["path"]))] = r
    return nodes


def run(a) -> int:
    from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
    from multiprocessing import get_context
    wd = Path(a.workdir)
    wd.mkdir(parents=True, exist_ok=True)
    tmp = Path(a.tmp) if a.tmp else wd / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=tmp))  # two runs never share a file
    nodes = read_nodes(wd)
    (wd / "nodes.jsonl").write_text("".join(json.dumps(r) + "\n" for r in nodes.values()))
    names = a.only.split(",") if a.only else list(reversed(cases(a.n)))  # solved in this order
    todo: list = []

    def grow(i: int, path: tuple):
        """Queue the unsolved nodes below path, depth first."""
        stack = [path]
        while stack:
            p = stack.pop()
            r = nodes.get((names[i], p))
            if r is None:
                heapq.heappush(todo, (i, [-abs(x) * 2 + (x > 0) for x in p], p))
            elif "split" in r:
                stack += [p + (r["split"],), p + (-r["split"],)]
    for i in range(len(names)):
        grow(i, ())
    log = open(wd / "run.log", "a")
    start, count = time.time(), {"refuted": 0, "split": 0}
    with ProcessPoolExecutor(a.jobs, mp_context=get_context("spawn"),
                             max_tasks_per_child=400) as ex, open(wd / "nodes.jsonl", "a") as out:
        pending: dict = {}
        while todo or pending:
            while todo and len(pending) < a.jobs + 2 and time.time() - start < 3600 * a.hours:
                i, _, p = heapq.heappop(todo)
                pending[ex.submit(solve_node, a.n, names[i], list(p), a.budget, a.checker,
                                  a.splitter, str(tmp))] = (i, p)
            if not pending:
                break
            for fut in wait(pending, return_when=FIRST_COMPLETED)[0]:
                i, p = pending.pop(fut)
                r = fut.result()
                out.write(json.dumps(r) + "\n")
                out.flush()
                nodes[(names[i], p)] = r
                if "red" in r:
                    (wd / "witness.json").write_text(json.dumps({"colourings": [
                        {"n": a.n, "claim": f"R(K4-e,K5;3) >= {a.n + 1}", "red": r["red"]}]}) + "\n")
                    print(f"SAT at {names[i]} {p}: witness.json written", file=log, flush=True)
                    ex.shutdown(cancel_futures=True)
                    return 2
                count["split" if "split" in r else "refuted"] += 1
                if "split" in r:
                    grow(i, p)
                if sum(count.values()) % 200 == 0:
                    print(time.strftime("%H:%M:%S"), names[i], count, "queued", len(todo),
                          "depth", len(p), file=log, flush=True)
    print(time.strftime("%H:%M:%S"), "stopped", count, "queued", len(todo), file=log, flush=True)
    return 0 if not todo else 1


# ------------------------------------------------------------------ manifest

def build_manifest(workdir: str, out: str, n: int) -> int:
    nodes = read_nodes(workdir)
    trees, total = {}, {"leaves": 0, "splits": 0, "open": 0, "conflicts": 0, "proof_bytes": 0}
    for name, (k, inner) in cases(n).items():
        _, _, clauses, fixed, z = formula(n, k, inner)
        tree: list = []
        stack: list[tuple] = [()]
        while stack:
            p = stack.pop()
            r = nodes.get((name, p))
            if r is None:
                tree.append("open")
                total["open"] += 1
            elif "split" in r:
                tree.append(r["split"])
                total["splits"] += 1
                stack += [p + (-r["split"],), p + (r["split"],)]
            else:
                tree.append([r["budget"], r["conflicts"], r["proof_bytes"], r["proof_sha256"]])
                total["leaves"] += 1
                total["conflicts"] += r["conflicts"]
                total["proof_bytes"] += r["proof_bytes"]
        trees[name] = {"codegree": k, "inner": [list(t) for t in inner],
                       "formula_sha256": formula_sha256(clauses, fixed, z), "tree": tree}
    data = {"problem": "hypergraph_ramsey_k4e_k5", "n": n,
            "solver": "CaDiCaL 1.9.5 via python-sat 1.9.dev27",
            "tree_format": "preorder; an integer v is a split on triple variable v, first the "
                           "side v red, then v blue; a list is a refuted leaf: budget, "
                           "conflicts, proof_bytes, proof_sha256",
            "totals": total, "cases": trees}
    Path(out).write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(total)
    return 0


def leaves(tree, ntriples: int):
    """Yield (path, leaf) for each leaf of a preorder list; raises unless it is exactly one
    complete binary tree that never splits twice on a triple along a path."""
    stack: list[tuple] = [()]
    for node in tree:
        if not stack:
            raise ValueError("nodes after the end of the tree")
        p = stack.pop()
        if type(node) is int:
            if not 1 <= node <= ntriples or node in {abs(x) for x in p}:
                raise ValueError(f"bad split {node} at {p}")
            stack += [p + (-node,), p + (node,)]
        else:
            yield p, node
    if stack:
        raise ValueError("the tree is cut short")


def check_manifest(path: str) -> int:
    data = json.loads(Path(path).read_text())
    n = data["n"]
    want = cases(n)
    if set(data["cases"]) != set(want):
        raise ValueError("the cases are not the derived ones")
    total = {"leaves": 0, "splits": 0, "open": 0, "conflicts": 0, "proof_bytes": 0}
    for name, (k, inner) in want.items():
        got = data["cases"][name]
        triples, _, clauses, fixed, z = formula(n, k, inner)
        if got["codegree"] != k or [tuple(t) for t in got["inner"]] != list(inner):
            raise ValueError(f"case {name} differs")
        if got["formula_sha256"] != formula_sha256(clauses, fixed, z):
            raise ValueError(f"the formula of case {name} differs")
        nleaves = nopen = 0
        for _, leaf in leaves(got["tree"], len(triples)):
            if leaf == "open":
                nopen += 1
                continue
            budget, conflicts, size, digest = leaf
            if not (0 <= conflicts and 0 < size and len(digest) == 64 and budget > 0):
                raise ValueError(f"bad leaf {leaf}")
            nleaves += 1
            total["conflicts"] += conflicts
            total["proof_bytes"] += size
        total["leaves"] += nleaves
        total["open"] += nopen
        total["splits"] += sum(type(x) is int for x in got["tree"])
        print(f"case {name}: {nleaves} leaves refuted, {nopen} open")
    if total != data["totals"]:
        raise ValueError(f"totals differ: {total}")
    print(f"n = {n}: every case covered;", total)
    return 0 if total["open"] == 0 else 1


def redo(manifest: str, name: str, number: int, checker: str, workdir: str) -> int:
    data = json.loads(Path(manifest).read_text())
    ntriples = len(list(itertools.combinations(range(data["n"]), 3)))
    path, leaf = list(leaves(data["cases"][name]["tree"], ntriples))[number]
    Path(workdir).mkdir(parents=True, exist_ok=True)
    r = solve_node(data["n"], name, list(path), 0, checker, "", workdir, leaf[0])
    same = [r["conflicts"], r["proof_bytes"], r["proof_sha256"]] == leaf[1:]
    print(r, "same proof" if same else "PROOF DIFFERS")
    return 0 if same else 1


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("cases")
    p.add_argument("n", type=int, nargs="?", default=N)
    p = sub.add_parser("run")
    for x in ("workdir", "checker", "splitter"):
        p.add_argument(x)
    p.add_argument("--n", type=int, default=N)
    p.add_argument("--budget", type=int, default=BUDGET)
    p.add_argument("--jobs", type=int, default=2)
    p.add_argument("--hours", type=float, default=1e6)
    p.add_argument("--tmp", default="")
    p.add_argument("--only", default="")
    p = sub.add_parser("manifest")
    p.add_argument("workdir")
    p.add_argument("out")
    p.add_argument("--n", type=int, default=N)
    p = sub.add_parser("check-manifest")
    p.add_argument("manifest", nargs="?", default=str(MANIFEST))
    p = sub.add_parser("redo")
    for x in ("manifest", "case"):
        p.add_argument(x)
    p.add_argument("leaf", type=int)
    for x in ("checker", "workdir"):
        p.add_argument(x)
    a = ap.parse_args(argv)
    if a.cmd == "cases":
        for name, (k, inner) in cases(a.n).items():
            _, _, clauses, fixed, z = formula(a.n, k, inner)
            print(name, "inner", len(inner), "edges", inner, z - 1, "variables",
                  len(clauses), "clauses", len(fixed), "fixed",
                  len(symmetries(a.n, k, inner)), "symmetries")
        return 0
    if a.cmd == "run":
        return run(a)
    if a.cmd == "manifest":
        return build_manifest(a.workdir, a.out, a.n)
    if a.cmd == "check-manifest":
        return check_manifest(a.manifest)
    return redo(a.manifest, a.case, a.leaf, a.checker, a.workdir)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
