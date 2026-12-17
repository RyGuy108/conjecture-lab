"""Cube-and-conquer for n = 14: is there a good colouring of the triples of [14]?

Run from the repo root (`uv run python ...` or the tools venv; python-sat 1.9.dev27, CaDiCaL
1.9.5). CHECKER is an lrat_check binary built from lrat_check.c in this folder, a verbatim
copy of problems/rado_three_colour_b11/lrat_check.c (gcc -O2 -o lrat_check lrat_check.c):

    python problems/hypergraph_ramsey_k4e_k5/cube_conquer.py base OUT.cnf
        Write the base CNF B (below) and print its SHA-256.
    python problems/hypergraph_ramsey_k4e_k5/cube_conquer.py run WORKDIR CHECKER
            [--budget C] [--jobs J] [--timeout S] [--max-depth D] [--hours H]
        The run. Breadth-first over the cube tree; every cube that survives unit propagation
        is solved from scratch by CaDiCaL with a text LRAT proof and a conflict budget C
        (one subprocess per cube, killed after S seconds); an UNSAT cube's proof is checked
        with CHECKER and its SHA-256 and size are recorded in WORKDIR/records.jsonl, then the
        CNF and proof are deleted. A cube undecided within C conflicts is split (up to depth
        D). Cubes refuted by unit propagation get a short LRAT proof written here, also
        checked with CHECKER (counts in WORKDIR/up.jsonl). A SAT cube is a good colouring of
        T(14): written to WORKDIR/witness_n14.json and the run stops. No new cube is started
        after H hours. A stopped run resumes from records.jsonl.
    python problems/hypergraph_ramsey_k4e_k5/cube_conquer.py manifest WORKDIR OUT.json [D]
        Write the cube manifest (refuted cubes with proof hashes, open cubes) from the records.
    python problems/hypergraph_ramsey_k4e_k5/cube_conquer.py check-manifest [MANIFEST]
        Exact check, without a solver, that the manifest's cubes cover every assignment that
        unit propagation does not refute (see "Cover").
    python problems/hypergraph_ramsey_k4e_k5/cube_conquer.py cubes [MANIFEST]
        Print every listed cube (path, refuted/open, DIMACS literals).
    python problems/hypergraph_ramsey_k4e_k5/cube_conquer.py redo MANIFEST PATH CHECKER WORKDIR
        Re-solve one refuted cube, re-check its proof and compare the proof's SHA-256.
    python problems/hypergraph_ramsey_k4e_k5/cube_conquer.py lemma CHECKER WORKDIR
        Checked LRAT proof that every colouring of T(8) has a red K4^- or an all-blue 4-set.

The formula. Variables 1..364 are the triples of [14] in lexicographic order (true = red).
F = search.base_clauses(14): every 4-set has at most 2 red triples, every 5-set has a red
triple. The symmetry-broken formula is F, plus the units "the 4 triples inside {0,1,2,3} are
blue", plus lex-leader clauses (auxiliary variables 365..3679) for the 6 + 45 transpositions
of G = Sym({0,1,2,3}) x Sym({4,...,13}) in the vector order triple_order(14): the triples
inside {0,1,2,3}, then the link triples {a,b,v} vertex by vertex (v = 4..13), then the rest
in lexicographic order. (So the link patterns of 4, 5, ..., 13 on {0,1,2,3} come first and
the transpositions (v v+1) sort them.) Soundness, i.e. no good colouring is lost:
  1. Every good colouring c of T(14) has an all-blue 4-set: any 8 of its points carry a
     colouring of T(8) without a red K4^- (a 4-set with >= 3 red triples), and every such
     colouring has an all-blue 4-set (R(K4^-, K4; 3) <= 8: `lemma` gives a checked LRAT proof,
     test_problem.py a SAT check). Relabel the points so that this 4-set is {0,1,2,3};
     relabelling keeps a colouring good.
  2. G maps good colourings with {0,1,2,3} all blue to such colourings. Let x be the least
     0/1 vector (in triple_order) in the G-orbit of c. For a transposition s in G, x o s
     (triple t gets the colour of s(t)) is x relabelled by s, so it is in the orbit and
     x <= x o s. The lex-leader clauses for s are satisfied by x with the auxiliary e_m set
     to "x and x o s agree on the compared positions up to m". test_cube_conquer.py checks
     that the clauses with x fixed are satisfiable iff x <= x o s for all 51 transpositions
     (random x at n = 14), that the orbit minimum satisfies the formula (sampled good
     colourings at n = 7, 8, whole group), and at n = 6 that every orbit of good
     colourings with {0,1,2,3} blue contains a model and every model is good.
So if a good colouring of T(14) exists, the symmetry-broken formula is satisfiable.

The base CNF B is this formula without its four unit clauses. CaDiCaL 1.9.5 (python-sat)
propagates unit clauses while clauses are still being added and numbers the clauses it
derives then in between the original ones, which breaks LRAT clause ids. So a cube CNF has
no unit clause: for each literal l of the four units and of the cube it has (l, z) and
(l, -z), z = 3680 a fresh variable; together they are equivalent to the unit l.

Cubes. For a vertex v >= 4 its link pattern is the 6-bit number with bit k set iff the
triple {a, b, v} is red, {a, b} the k-th pair of {0,1,2,3} in lexicographic order. A node of
the cube tree is a path (pattern of SPLIT_ORDER[0], pattern of SPLIT_ORDER[1], ...) and its
cube fixes those link triples. Each node is split into its 64 children; a child is dropped
when unit propagation on B + units + its cube reaches a conflict (the run checks an LRAT
proof of that conflict with CHECKER; the manifest check redoes the propagation). Nodes of
depth < MIN_DEPTH are always split; deeper ones are solved and split only when undecided.

Cover: check-manifest rebuilds the tree from the listed paths and requires every child of
every internal node to be listed, internal, or refuted by unit propagation. Then the listed
cubes cover every assignment of the split triples consistent with B + units, so B + units is
UNSAT iff every listed cube CNF is UNSAT.

Certificates: each refuted cube's LRAT proof is checked by lrat_check.c, this repo's own
checker (not drat-trim or cake_lpr), so a complete run is computational evidence, not a proof
(AGENTS.md). Proofs are not kept (disk): CaDiCaL with a conflict budget is deterministic, so
`redo` regenerates a cube's proof and compares its recorded SHA-256.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if __package__ in (None, ""):
    sys.path.insert(0, str(HERE))
    import search  # noqa: E402
else:
    from . import search  # noqa: E402

N = 14
PAIRS = list(itertools.combinations(range(4), 2))
SPLIT_ORDER = [4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
MIN_DEPTH = 3
DEFAULT_BUDGET = 150_000
MANIFEST = HERE / "cube_manifest.json"
LRAT_CHECK_C_SHA256 = "3e07416a5cefb5a4e074dc547d7c2820c835f19ab6b36531c38af5442ee84006"


def triple_order(n: int):
    """The order of the triples used for lex-leader: the four triples inside {0,1,2,3}, then
    the link triples {a,b,v} vertex by vertex (v = 4..n-1, pairs {a,b} of {0,1,2,3} in
    lexicographic order), then the remaining triples in lexicographic order."""
    triples = list(itertools.combinations(range(n), 3))
    inner = list(itertools.combinations(range(4), 3))
    link = [(a, b, v) for v in range(4, n) for a, b in PAIRS]
    seen = set(inner) | set(link)
    return inner + link + [t for t in triples if t not in seen]


def lexleader(n: int, var, perms, nextvar: int):
    """Clauses forcing x <=_lex x o s for each involution s, in the order triple_order(n)
    (x o s gives triple t the value of s(t)). Positions fixed by s are skipped, and of the two
    positions t, s(t) only the earlier is compared (at the later one the two vectors agree
    once they agree on everything before it). Auxiliary e_m means "equal up to position m"."""
    order = triple_order(n)
    rank = {t: i for i, t in enumerate(order)}
    cls = []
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


def formula(n: int = N):
    """(triples, var, nvars, base clauses B, the four unit literals, z).

    B = F_n (search.base_clauses) + lex-leader clauses (order triple_order(n)) for the
    transpositions of Sym({0,1,2,3}) x Sym({4..n-1}). The units say the 4 triples inside
    {0,1,2,3} are blue; they are kept out of B (see the module docstring)."""
    triples = list(itertools.combinations(range(n), 3))
    var = {t: i + 1 for i, t in enumerate(triples)}
    perms = [search.transposition(n, i, j) for i in range(4) for j in range(i + 1, 4)]
    perms += [search.transposition(n, i, j) for i in range(4, n) for j in range(i + 1, n)]
    sb, nextvar = lexleader(n, var, perms, len(triples) + 1)
    base = search.base_clauses(n, var) + sb
    units = [-var[t] for t in itertools.combinations(range(4), 3)]
    return triples, var, nextvar - 1, base, units, nextvar


def link_vars(var, v: int) -> list[int]:
    return [var[(a, b, v)] for a, b in PAIRS]


def cube_of(var, path) -> list[int]:
    lits = []
    for depth, bits in enumerate(path):
        for k, x in enumerate(link_vars(var, SPLIT_ORDER[depth])):
            lits.append(x if bits >> k & 1 else -x)
    return lits


def cube_cnf_lines(nv: int, base, units, z: int, cube):
    extra = [[l, z] for l in units + cube] + [[l, -z] for l in units + cube]
    yield f"p cnf {z} {len(base) + len(extra)}\n"
    for c in itertools.chain(base, extra):
        yield " ".join(map(str, c)) + " 0\n"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def path_str(path) -> str:
    return "-".join(map(str, path))


# ------------------------------------------------------------------ solving one cube

def solve_cnf(cnf: str, proof: str, budget: int) -> None:
    """Subprocess entry: CaDiCaL 1.9.5 with a text LRAT proof and a conflict budget."""
    import pysolvers
    from pysat.formula import CNF
    from pysat.solvers import Solver
    f = CNF(from_file=cnf)
    solver = Solver(name="cadical195")
    b = solver.solver
    pysolvers.cadical195_set(b.cadical, "lrat", 1)
    pysolvers.cadical195_set(b.cadical, "binary", 0)
    fp = open(proof, "wb+")
    b.prfile = fp
    b.prfp = pysolvers.cadical195_tracepr(b.cadical, fp)
    for c in f.clauses:
        assert len(c) >= 2, "unit clause in a cube CNF"
        solver.add_clause(c)
    solver.conf_budget(budget)
    res = solver.solve_limited()
    conflicts = solver.accum_stats().get("conflicts", -1)
    pysolvers.flushpr(b.prfp)
    if res is True:
        print("SAT", conflicts, " ".join(map(str, solver.get_model())), flush=True)
    else:
        print("UNSAT" if res is False else "UNKNOWN", conflicts, flush=True)
    solver.delete()
    fp.close()


def run_cube(job):
    """Solve one cube from scratch, check the proof, delete the files. Returns a record."""
    path, cube, budget, timeout, checker, workdir, formula_data = job
    nv, base, units, z = formula_data
    tag = path_str(path)
    cnf, proof = Path(workdir) / f"tmp/{tag}.cnf", Path(workdir) / f"tmp/{tag}.lrat"
    with open(cnf, "w") as f:
        f.writelines(cube_cnf_lines(nv, base, units, z, cube))
    rec = {"path": path, "budget": budget}
    t0 = time.time()
    try:
        out = subprocess.run([sys.executable, str(Path(__file__).resolve()), "solve-cnf",
                              str(cnf), str(proof), str(budget)],
                             capture_output=True, text=True, timeout=timeout)
        words = out.stdout.split()
        rec["result"] = words[0] if words else "ERROR"
        if not words:
            rec["stderr"] = out.stderr[-500:]
        rec["conflicts"] = int(words[1]) if len(words) > 1 else -1
    except subprocess.TimeoutExpired:
        rec["result"], rec["conflicts"] = "TIMEOUT", -1
        words = []
    rec["solve_s"] = round(time.time() - t0, 2)
    if rec["result"] == "SAT":
        rec["model"] = [int(x) for x in words[2:]]
    if rec["result"] == "UNSAT":
        rec["cnf_sha256"] = sha256(cnf)
        rec["proof_sha256"] = sha256(proof)
        rec["proof_bytes"] = proof.stat().st_size
        t1 = time.time()
        try:
            chk = subprocess.run([checker, str(cnf), str(proof)], capture_output=True, text=True,
                                 timeout=max(600, 10 * timeout))
            rec["lrat_check"] = chk.returncode == 0 and "s VERIFIED" in chk.stdout
            if not rec["lrat_check"]:
                rec["check_msg"] = (chk.stdout + chk.stderr)[-300:]
        except subprocess.TimeoutExpired:
            rec["lrat_check"] = False
            rec["check_msg"] = "checker timeout"
        rec["check_s"] = round(time.time() - t1, 2)
    for p in (cnf, proof):
        if p.exists():
            p.unlink()
    return rec


# ------------------------------------------------------------------ the tree

class UnitProp:
    """Unit propagation on B + the cube's units, with the clause ids of cube CNF(cube)
    (B is ids 1..|B|; a cube literal's two clauses follow, see cube_cnf_lines)."""

    def __init__(self, base):
        self.base = base
        self.occ = {}
        for i, c in enumerate(base):
            for l in c:
                self.occ.setdefault(-l, []).append(i)  # clauses where literal l is false

    def refute(self, lits):
        """None if unit propagation from lits finds no conflict; otherwise the LRAT hint
        chain [(kind, x)]: ("unit", l) for a cube/unit literal, ("clause", i) for clause i
        of B (unit or, last, falsified)."""
        val = {}
        trail, hints = [], []
        for l in lits:
            if val.get(abs(l)) == (l < 0):
                return hints + [("unit", l)]  # l already false: contradictory cube
            if abs(l) not in val:
                val[abs(l)] = l > 0
                trail.append(l)
                hints.append(("unit", l))
        k = 0
        while k < len(trail):
            l = trail[k]
            k += 1
            for i in self.occ.get(l, ()):
                c = self.base[i]
                free, sat = None, False
                nfree = 0
                for x in c:
                    v = val.get(abs(x))
                    if v is None:
                        nfree += 1
                        free = x
                    elif v == (x > 0):
                        sat = True
                        break
                if sat or nfree > 1:
                    continue
                if nfree == 0:
                    return hints + [("clause", i)]
                val[abs(free)] = free > 0
                trail.append(free)
                hints.append(("clause", i))
        return None


def up_lrat(nb: int, units, cube, chain) -> str:
    """Text LRAT refutation of cube CNF(cube) from a unit-propagation chain: first each
    literal l of units + cube as a unit lemma from its clauses (l, z) and (l, -z), then the
    empty clause from the chain."""
    lits = units + cube
    m = len(lits)
    uid, out, nid = {}, [], nb + 2 * m
    for j, l in enumerate(lits):
        if l in uid:
            continue
        nid += 1
        uid[l] = nid
        out.append(f"{nid} {l} 0 {nb + 1 + j} {nb + m + 1 + j} 0\n")
    hints = [uid[x] if kind == "unit" else x + 1 for kind, x in chain]
    if chain[-1][0] == "unit":  # contradictory literals: hint both units
        hints.append(uid[-chain[-1][1]])
    nid += 1
    out.append(f"{nid} 0 " + " ".join(map(str, hints)) + " 0\n")
    return "".join(out)


def children(path, var, up: UnitProp, units):
    """Children of an internal node: (paths that survive unit propagation, the others with
    their propagation chains)."""
    v = SPLIT_ORDER[len(path)]
    out, triv = [], []
    for bits in range(64):
        child = list(path) + [bits]
        chain = up.refute(units + cube_of(var, child))
        if chain is None:
            out.append(child)
        else:
            triv.append((child, chain))
    return out, triv


def check_up_proofs(triv, var, nv, base, units, z, checker, workdir) -> int:
    """Write each propagation-refuted cube's CNF and LRAT proof and check it with checker.
    Returns the number checked; raises if one fails."""
    d = Path(workdir) / "tmp"
    for child, chain in triv:
        cube = cube_of(var, child)
        cnf, proof = d / "up.cnf", d / "up.lrat"
        with open(cnf, "w") as f:
            f.writelines(cube_cnf_lines(nv, base, units, z, cube))
        proof.write_text(up_lrat(len(base), units, cube, chain))
        r = subprocess.run([checker, str(cnf), str(proof)], capture_output=True, text=True)
        if r.returncode != 0 or "s VERIFIED" not in r.stdout:
            raise RuntimeError(f"UP proof of {child} rejected: {r.stderr[-200:]}")
    return len(triv)


def run(workdir: str, checker: str, budget: int, jobs: int, timeout: int,
        max_depth: int, deadline: float, first: list[int], retry_open: bool = False,
        only: list[int] | None = None) -> int:
    """Order: every cube of depth <= MIN_DEPTH first; then whole subtrees of the root's
    children in the order `first` (then the rest), depth-first in path order inside each,
    so that subtrees get closed one at a time. The order does not change the tree."""
    from collections import deque
    import heapq
    from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
    wd = Path(workdir)
    (wd / "tmp").mkdir(parents=True, exist_ok=True)
    triples, var, nv, base, units, z = formula()
    up = UnitProp(base)
    recfile = wd / "records.jsonl"
    done = {}
    if recfile.exists():
        for line in open(recfile):
            r = json.loads(line)
            done[tuple(r["path"])] = r
    log = open(wd / "run.log", "a")

    def say(msg):
        print(time.strftime("%H:%M:%S"), msg, file=log, flush=True)

    def expand(p, check: bool):
        kids, triv = children(p, var, up, units)
        if check:
            k = check_up_proofs(triv, var, nv, base, units, z, checker, workdir)
            with open(wd / "up.jsonl", "a") as f:
                f.write(json.dumps({"path": p, "up_refuted": k, "lrat_check": True}) + "\n")
        return kids

    say(f"start: budget {budget}, jobs {jobs}, max depth {max_depth}, {len(done)} records")
    todo, queue = deque(), deque([[]])
    upcheck_done = set()
    if (wd / "up.jsonl").exists():
        upcheck_done = {tuple(json.loads(x)["path"]) for x in open(wd / "up.jsonl")}
    while queue:
        p = queue.popleft()
        if only and p and p[0] not in only:
            continue
        r = done.get(tuple(p))
        if len(p) < MIN_DEPTH or (r is not None and r["result"] in ("UNKNOWN", "TIMEOUT")
                                  and len(p) < max_depth):
            queue.extend(expand(p, tuple(p) not in upcheck_done))
        elif r is None:
            todo.append(p)
        elif retry_open and r["result"] in ("UNKNOWN", "TIMEOUT") and r["budget"] < budget:
            todo.append(p)  # open at max depth: try again with the larger budget
        elif r["result"] == "UNSAT" and not r.get("lrat_check"):
            say(f"FAILED CHECK on record {p}: {r}")
    prio = {b: i for i, b in enumerate(first)}

    def key(p):
        return (len(p) > MIN_DEPTH, prio.get(p[0], len(prio) + p[0]), p)
    todo = [(key(p), p) for p in todo]
    heapq.heapify(todo)
    say(f"{len(todo)} cubes to solve")
    fdata = (nv, base, units, z)
    stats = {"UNSAT": 0, "split": 0, "open": 0}
    with ProcessPoolExecutor(max_workers=jobs) as ex:
        pending = {}

        def submit():
            while todo and len(pending) < jobs and time.time() < deadline:
                p = heapq.heappop(todo)[1]
                job = (p, cube_of(var, p), budget, timeout, checker, workdir, fdata)
                pending[ex.submit(run_cube, job)] = p
        submit()
        while pending:
            fin, _ = wait(pending, return_when=FIRST_COMPLETED)
            for fut in fin:
                p = pending.pop(fut)
                r = fut.result()
                with open(recfile, "a") as f:
                    f.write(json.dumps(r) + "\n")
                res = r["result"]
                if res == "SAT":
                    true = {x for x in r["model"] if x > 0}
                    red = [list(t) for t in triples if var[t] in true]
                    w = {"colourings": [{"n": N, "claim": "R(K4-e,K5;3) >= 15", "red": red}]}
                    (wd / "witness_n14.json").write_text(json.dumps(w) + "\n")
                    say(f"SAT at {p}: witness written")
                    ex.shutdown(cancel_futures=True)
                    return 2
                if res == "UNSAT":
                    stats["UNSAT"] += 1
                    if not r.get("lrat_check"):
                        say(f"CHECK FAILED at {p}: {r.get('check_msg')}")
                elif res in ("UNKNOWN", "TIMEOUT"):
                    if len(p) >= max_depth:
                        stats["open"] += 1
                    else:
                        stats["split"] += 1
                        for c in expand(p, True):
                            heapq.heappush(todo, (key(c), c))
                else:
                    say(f"ERROR at {p}: {r}")
                say(f"{path_str(p)} {res} {r['conflicts']} confl {r['solve_s']}s "
                    f"check {r.get('check_s')}s {r.get('proof_bytes', 0) >> 20} MB | {stats} "
                    f"queued {len(todo)}")
            submit()
    say(f"stopped: {stats}, {len(todo)} cubes not tried")
    return 0


# ------------------------------------------------------------------ manifest

def build_manifest(workdir: str, out: str, max_depth: int) -> None:
    """Rebuild the tree from records.jsonl exactly as `run` grows it: a node with an UNKNOWN
    record above max_depth is split into its children that survive unit propagation; an
    UNSAT record is a refuted leaf; a node without a record, or UNKNOWN at max_depth, is an
    open leaf."""
    recs = {}
    for line in open(Path(workdir) / "records.jsonl"):
        r = json.loads(line)
        recs[tuple(r["path"])] = r
    _, var, nv, base, units, z = formula()
    up = UnitProp(base)
    refuted, open_, split = [], [], 0
    stack = [[]]
    while stack:
        p = stack.pop()
        r = recs.get(tuple(p))
        if len(p) < MIN_DEPTH or (r is not None and r["result"] in ("UNKNOWN", "TIMEOUT")
                                  and len(p) < max_depth):
            split += len(p) >= MIN_DEPTH
            stack.extend(children(p, var, up, units)[0])
        elif r is None:
            open_.append([path_str(p), "untried"])
        elif r["result"] == "UNSAT":
            assert r.get("lrat_check") is True, f"unchecked proof at {p}"
            refuted.append([path_str(p), r["budget"], r["conflicts"], r["proof_bytes"],
                            r["proof_sha256"]])
        elif r["result"] in ("UNKNOWN", "TIMEOUT"):
            open_.append([path_str(p), f"undecided within {r['budget']} conflicts"])
        else:
            raise SystemExit(f"unexpected record {r}")
    refuted.sort(key=lambda x: [int(y) for y in x[0].split("-")])
    open_.sort(key=lambda x: [int(y) for y in x[0].split("-")])
    h = hashlib.sha256()
    for ln in base_lines(nv, base):
        h.update(ln.encode())
    data = {
        "problem": "hypergraph_ramsey_k4e_k5",
        "question": "is there a good colouring of T(14) (no red K4^-, no blue K5)?",
        "formula": "cube_conquer.formula(): B = search.base_clauses(14) + lex-leader "
                   "(triple_order) for the transpositions of Sym({0..3}) x Sym({4..13}); "
                   "units = the 4 triples inside {0,1,2,3} blue; a cube CNF is B plus "
                   "clauses (l, z), (l, -z) for every unit and cube literal l",
        "base_cnf_sha256": h.hexdigest(),
        "base_nvars": nv, "base_nclauses": len(base), "units": units, "z": z,
        "split_order": SPLIT_ORDER, "min_depth": MIN_DEPTH, "max_depth": max_depth,
        "pattern_bits": "bit k of a path entry = triple {a,b,v} red, {a,b} = k-th pair of "
                        "{0,1,2,3} in lexicographic order, v = split_order[depth]",
        "solver": "CaDiCaL 1.9.5 via python-sat 1.9.dev27, from scratch per cube, text "
                  "LRAT, conflict budget",
        "checker": "lrat_check.c (this folder; verbatim copy of "
                   "problems/rado_three_colour_b11/lrat_check.c, "
                   "source sha256 " + LRAT_CHECK_C_SHA256 + "); this repo's own checker",
        "split_nodes": split,
        "refuted_fields": ["path", "budget", "conflicts", "proof_bytes", "proof_sha256"],
        "refuted": refuted,
        "open": open_,
        "total_proof_bytes": sum(x[3] for x in refuted),
        "total_conflicts": sum(x[2] for x in refuted),
    }
    with open(out, "w") as f:
        json.dump(data, f, separators=(",", ":"))
        f.write("\n")
    print(f"{len(refuted)} refuted leaves, {len(open_)} open, {split} split nodes")


def base_lines(nv: int, base):
    yield f"p cnf {nv} {len(base)}\n"
    for c in base:
        yield " ".join(map(str, c)) + " 0\n"


def check_manifest(path: str) -> int:
    """Exact coverage check. Every internal node (proper prefix of a listed path) must have
    each of its 64 children listed, internal, or refuted by unit propagation on B + units +
    the cube. Then the listed cubes cover every assignment that unit propagation does not
    refute, so: all listed cubes UNSAT => B + units UNSAT. Prints the counts; returns 0 if
    the cover is complete (open cubes may remain; they are reported)."""
    data = json.loads(Path(path).read_text())
    _, var, nv, base, units, z = formula()
    assert data["split_order"] == SPLIT_ORDER and data["units"] == units and data["z"] == z
    h = hashlib.sha256()
    for ln in base_lines(nv, base):
        h.update(ln.encode())
    assert h.hexdigest() == data["base_cnf_sha256"], "base CNF hash differs"
    up = UnitProp(base)
    listed = {}
    for row in data["refuted"]:
        assert len(row[4]) == 64 and row[3] > 0
        listed[tuple(int(x) for x in row[0].split("-"))] = "refuted"
    for row in data["open"]:
        t = tuple(int(x) for x in row[0].split("-"))
        assert t not in listed, f"{row[0]} listed twice"
        listed[t] = "open"
    assert len(listed) == len(data["refuted"]) + len(data["open"]), "duplicate path"
    for t in listed:
        assert len(t) >= MIN_DEPTH and all(0 <= b < 64 for b in t), t
        assert up.refute(units + cube_of(var, list(t))) is None, f"{t} refuted by UP"
    internal = {t[:k] for t in listed for k in range(len(t))}
    assert not internal & set(listed), "a listed cube is also split"
    nup = 0
    for node in internal:
        for bits in range(64):
            child = node + (bits,)
            if child in listed or child in internal:
                continue
            assert up.refute(units + cube_of(var, list(child))) is not None, \
                f"cube {child} is not covered"
            nup += 1
    nopen = sum(1 for v in listed.values() if v == "open")
    print(f"cover complete: {len(listed) - nopen} cubes refuted with checked LRAT proofs, "
          f"{nopen} open, {nup} refuted by unit propagation, {len(internal)} split nodes")
    return 0


def lemma(checker: str, workdir: str) -> int:
    """R(K4^-, K4; 3) <= 8: no colouring of T(8) has every 4-set with 1 or 2 red triples."""
    n = 8
    triples = list(itertools.combinations(range(n), 3))
    var = {t: i + 1 for i, t in enumerate(triples)}
    cls = []
    for q in itertools.combinations(range(n), 4):
        ts = [var[t] for t in itertools.combinations(q, 3)]
        cls += [[-a, -b, -c] for a, b, c in itertools.combinations(ts, 3)]
        cls.append(ts)
    wd = Path(workdir)
    wd.mkdir(parents=True, exist_ok=True)
    cnf, proof = wd / "lemma_n8.cnf", wd / "lemma_n8.lrat"
    with open(cnf, "w") as f:
        f.write(f"p cnf {len(triples)} {len(cls)}\n")
        f.writelines(" ".join(map(str, c)) + " 0\n" for c in cls)
    out = subprocess.run([sys.executable, str(Path(__file__).resolve()), "solve-cnf", str(cnf),
                          str(proof), str(10**9)], capture_output=True, text=True)
    chk = subprocess.run([checker, str(cnf), str(proof)], capture_output=True, text=True)
    print(out.stdout.split()[0], "cnf", sha256(cnf), "proof", sha256(proof),
          proof.stat().st_size, "bytes;", chk.stdout.strip())
    return 0 if chk.returncode == 0 else 1


def main(argv: list[str]) -> int:
    cmd = argv[0]
    if cmd == "solve-cnf":
        solve_cnf(argv[1], argv[2], int(argv[3]))
        return 0
    if cmd == "base":
        _, _, nv, base, _, _ = formula()
        with open(argv[1], "w") as f:
            f.writelines(base_lines(nv, base))
        print(sha256(Path(argv[1])))
        return 0
    if cmd == "run":
        import argparse
        ap = argparse.ArgumentParser()
        ap.add_argument("workdir")
        ap.add_argument("checker")
        ap.add_argument("--budget", type=int, default=DEFAULT_BUDGET)
        ap.add_argument("--jobs", type=int, default=2)
        ap.add_argument("--timeout", type=int, default=600)
        ap.add_argument("--max-depth", type=int, default=len(SPLIT_ORDER))
        ap.add_argument("--hours", type=float, default=1e6)
        ap.add_argument("--first", default="", help="root patterns to close first, e.g. 12,44")
        ap.add_argument("--only", default="", help="only cubes under these root patterns")
        ap.add_argument("--retry-open", action="store_true",
                        help="re-solve cubes left open at max depth with a smaller budget")
        a = ap.parse_args(argv[1:])
        first = [int(x) for x in a.first.split(",") if x]
        return run(a.workdir, a.checker, a.budget, a.jobs, a.timeout, a.max_depth,
                   time.time() + 3600 * a.hours, first, a.retry_open,
                   [int(x) for x in a.only.split(",") if x])
    if cmd == "manifest":
        build_manifest(argv[1], argv[2], int(argv[3]) if len(argv) > 3 else 5)
        return 0
    if cmd == "check-manifest":
        return check_manifest(argv[1] if len(argv) > 1 else str(MANIFEST))
    if cmd == "cubes":
        data = json.loads(Path(argv[1] if len(argv) > 1 else MANIFEST).read_text())
        _, var, *_ = formula()
        for row in data["refuted"] + data["open"]:
            t = [int(x) for x in row[0].split("-")]
            print(row[0], "refuted" if row in data["refuted"] else "open",
                  " ".join(map(str, cube_of(var, t))))
        return 0
    if cmd == "redo":
        data = json.loads(Path(argv[1]).read_text())
        leaf = next(x for x in data["refuted"] if x[0] == argv[2])
        _, var, nv, base, units, z = formula()
        t = [int(x) for x in leaf[0].split("-")]
        Path(argv[4], "tmp").mkdir(parents=True, exist_ok=True)
        r = run_cube((t, cube_of(var, t), leaf[1], 3600, argv[3], argv[4],
                      (nv, base, units, z)))
        same = r.get("proof_sha256") == leaf[4]
        print(json.dumps(r), "same proof hash" if same else "PROOF HASH DIFFERS")
        return 0 if same and r.get("lrat_check") else 1
    if cmd == "lemma":
        return lemma(argv[1], argv[2])
    raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
