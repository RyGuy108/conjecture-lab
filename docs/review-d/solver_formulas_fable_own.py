"""Reviewer's own test of three formula builders (account D, model claude-fable-5-2).

Run from the repository root:  uv run python docs/review-d/solver_formulas_fable_own.py

The question: does the formula whose unsatisfiability is certified say the same as the claim?  Here the builders of

    problems/generalized_schur_four_colour/verify_upper.py   (build_cnf)
    problems/ordered_ramsey_alt_paths/verify_unsat.py         (dimacs)
    problems/regular_induced_six_lower/verify.py              (build_cnf)

are loaded as the objects under test (nothing else is taken from the folders), at the real parameters of the claims
but one size smaller, where the folder has a witness.  For each witness W:

  (a) W is checked from the definition by code written here;
  (b) the formula for the size of W must be TRUE at W (after the renaming of colours that the symmetry clauses ask
      for).  Auxiliary variables occur positively only as the head of an implication, so the least model is found by
      forward propagation and every clause is then evaluated.  A sound clause that were false at a real object would
      show here;
  (c) W is spoiled in one place so that the definition is violated (checked by the code of (a)); the formula must
      then be FALSE for every value of the auxiliary variables (the propagation must force a contradiction).

Whole numbers only.  This does not check any proof of unsatisfiability.
"""
import importlib.util
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve()
while not (ROOT / "problems").is_dir():
    ROOT = ROOT.parent
CHECKS = 0


def ok(cond, what):
    global CHECKS
    CHECKS += 1
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse(text):
    lines = text.split("\n")
    head = lines[0].split()
    ok(head[:2] == ["p", "cnf"], "header")
    clauses = []
    for ln in lines[1:]:
        if ln:
            xs = [int(t) for t in ln.split()]
            ok(xs[-1] == 0, "clause end")
            clauses.append(xs[:-1])
    ok(len(clauses) == int(head[3]), "clause count")
    return int(head[2]), clauses


def holds(clauses, base):
    """base: value of every base variable.  True if some values of the other variables satisfy every clause.
    Requires: at most one positive literal on a non-base variable in each clause (checked)."""
    true_aux = set()
    pending = []
    for cl in clauses:
        if any((lit > 0) == base[abs(lit)] for lit in cl if abs(lit) in base):
            continue
        rest = [lit for lit in cl if abs(lit) not in base]
        pos = [lit for lit in rest if lit > 0]
        ok(len(pos) <= 1, "a clause with two positive auxiliary literals")
        if not rest:
            return False
        pending.append((pos[0] if pos else 0, [-lit for lit in rest if lit < 0]))
    changed = True
    while changed:
        changed = False
        keep = []
        for headv, body in pending:
            if headv in true_aux:
                continue
            if all(v in true_aux for v in body):
                if headv == 0:
                    return False
                true_aux.add(headv)
                changed = True
            else:
                keep.append((headv, body))
        pending = keep
    return True


# ---------------------------------------------------------------- generalized Schur numbers
def schur_good(col, t):
    """col[i-1] in 0..3 for i in [1, n].  Good: no colour c has x_1 + ... + x_(t_c - 1) = x_(t_c) inside it."""
    n = len(col)
    for c in range(4):
        members = [i for i in range(1, n + 1) if col[i - 1] == c]
        sums = set(members)
        for _ in range(t[c] - 2):
            sums = {s + x for s in sums for x in members if s + x <= n}
        if sums & set(members):
            return False
    return True


def schur():
    folder = ROOT / "problems" / "generalized_schur_four_colour"
    mod = load(folder / "verify_upper.py", "schur_upper")
    runs = json.loads((folder / "upper_bounds.json").read_text())["runs"]
    records = json.loads((folder / "result.json").read_text())["records"]
    done = 0
    for run in runs:
        t, aux = run["t"], run.get("aux", 0)
        rec = next(r for r in records if r["t"] == t)
        col = list(rec["colouring"])
        n = len(col)
        ok(n == run["n"] - 1 == rec["n"], "the witness is one shorter than the refuted length")
        ok(schur_good(col, t), f"witness for {t} is good by the definition")
        # the symmetry clauses: colours with equal t appear in the order of their index
        for value in set(t):
            group = [c for c in range(4) if t[c] == value]
            first = sorted(group, key=lambda c: col.index(c) if c in col else n + c)
            rename = dict(zip(first, group))
            col = [rename.get(c, c) for c in col]
        ok(schur_good(col, t), "still good after the renaming")
        text, count = mod.build_cnf(t, n, aux)
        nvars, clauses = parse(text)
        ok(count == len(clauses), "count")

        def base_of(colouring):
            return {4 * (i - 1) + c + 1: colouring[i - 1] == c for i in range(1, n + 1) for c in range(4)}

        ok(holds(clauses, base_of(col)), f"the formula for {t}, n = {n} is true at the witness")
        spoiled = 0
        for i in range(n - 1, -1, -1):
            for c in range(4):
                if c != col[i]:
                    bad = col[:i] + [c] + col[i + 1:]
                    in_order = all(
                        (bad.index(p) if p in bad else n + p) < (bad.index(q) if q in bad else n + q)
                        for p in range(4) for q in range(p + 1, 4) if t[p] == t[q])
                    if in_order and not schur_good(bad, t):
                        ok(not holds(clauses, base_of(bad)), f"the formula for {t} is false at a spoiled witness")
                        spoiled += 1
            if spoiled >= 12:
                break
        ok(spoiled >= 12, "spoiled witnesses found")
        done += 1
    print(f"1. generalized_schur_four_colour: {done} formulas (the recorded t and aux, n one less than refuted): true at the "
          "recorded good colouring after the renaming, false at 12 or more spoiled colourings each (one position changed, the order of the colours kept): ok")


# ---------------------------------------------------------------- ordered Ramsey numbers
def path_edges(b):
    """P_b^alt visits 1, b, 2, b - 1, 3, ...: the edges between consecutive vertices of that walk (0-based)."""
    walk, lo, hi = [], 0, b - 1
    while lo <= hi:
        walk.append(lo)
        if hi != lo:
            walk.append(hi)
        lo, hi = lo + 1, hi - 1
    walk = walk[:b]
    return [tuple(sorted(e)) for e in zip(walk, walk[1:])]


def ordered_good(n, a, b, red):
    for S in itertools.combinations(range(n), a):
        if all(p in red for p in itertools.combinations(S, 2)):
            return False
    edges = path_edges(b)
    for S in itertools.combinations(range(n), b):
        if all((S[i], S[j]) not in red for i, j in edges):
            return False
    return True


def ordered():
    folder = ROOT / "problems" / "ordered_ramsey_alt_paths"
    mod = load(folder / "verify_unsat.py", "ordered_unsat")
    ok(path_edges(5) == [(0, 4), (1, 4), (1, 3), (2, 3)], "the path on 5 vertices")
    done = 0
    for rec in json.loads((folder / "result.json").read_text())["lower_bounds"]:
        n, a, b = rec["n"], rec["a"], rec["b"]
        red = {(i - 1, j - 1) for i, j in rec["red_edges"]}
        ok(all(0 <= i < j < n for i, j in red), "red edges")
        ok(ordered_good(n, a, b, red), "the witness is good by the definition")
        nvars, count, data = mod.dimacs(n, a, b)
        _, clauses = parse(data.decode())
        pairs = list(itertools.combinations(range(n), 2))

        def base_of(red_set):
            return {k + 1: (p not in red_set) for k, p in enumerate(pairs)}

        ok(holds(clauses, base_of(red)), f"the formula for K_{a}, P_{b}, n = {n} is true at the witness")
        spoiled = 0
        for p in pairs:
            bad = red ^ {p}
            if not ordered_good(n, a, b, bad):
                ok(not holds(clauses, base_of(bad)), "the formula is false at a spoiled witness")
                spoiled += 1
                if spoiled >= 25:
                    break
        ok(spoiled >= 25, "spoiled witnesses found")
        done += 1
    print(f"2. ordered_ramsey_alt_paths: {done} formulas (K_4 against P_7 on 22 vertices, K_3 against P_9 on 19): true at the "
          "recorded colouring, false at 25 colourings with one edge changed each: ok")


# ---------------------------------------------------------------- regular induced subgraphs on six vertices
def graph6(s):
    n = ord(s[0]) - 63
    bits = [(ord(ch) - 63) >> sh & 1 for ch in s[1:] for sh in (5, 4, 3, 2, 1, 0)]
    adj = [[0] * n for _ in range(n)]
    k = 0
    for j in range(1, n):
        for i in range(j):
            adj[i][j] = adj[j][i] = bits[k]
            k += 1
    return n, adj


def regular_six(adj, S):
    return len({sum(adj[v][w] for w in S) for v in S}) == 1


def regular():
    folder = ROOT / "problems" / "regular_induced_six_lower"
    mod = load(folder / "verify.py", "regular_verify")
    graphs = [ln.strip() for ln in (folder / "known_r6_27.g6").read_text().split("\n") if ln.strip()]
    done = 0
    for s in graphs:
        n, adj = graph6(s)
        ok(n == 27, "order 27")
        ok(not any(regular_six(adj, S) for S in itertools.combinations(range(n), 6)), "no regular 6-set (definition)")
        m = 23
        rows = [sum(adj[i][j] << j for j in range(m)) for i in range(m)]
        nvars, clauses = mod.build_cnf(m, rows, n)
        free = [(i, j) for j in range(m, n) for i in range(j)]
        ok(nvars == len(free), "one variable for each pair with a free end")

        def base_of(graph):
            return {k + 1: bool(graph[i][j]) for k, (i, j) in enumerate(free)}

        ok(holds(clauses, base_of(adj)), "the formula is true at the witness")
        spoiled = 0
        for (i, j) in free[::7]:
            bad = [row[:] for row in adj]
            bad[i][j] = bad[j][i] = 1 - bad[i][j]
            others = [v for v in range(n) if v not in (i, j)]
            if any(regular_six(bad, (i, j) + T) for T in itertools.combinations(others, 4)):
                ok(not holds(clauses, base_of(bad)), "the formula is false at a spoiled witness")
                spoiled += 1
        ok(spoiled >= 5, "spoiled witnesses found")
        done += 1
    print(f"3. regular_induced_six_lower: {done} formulas (each recorded graph of order 27, first 23 vertices as the base): "
          "true at the graph, false at every tested graph with one pair changed that has a regular 6-set: ok")


if __name__ == "__main__":
    schur()
    ordered()
    regular()
    print(f"OK: {CHECKS} checks")
