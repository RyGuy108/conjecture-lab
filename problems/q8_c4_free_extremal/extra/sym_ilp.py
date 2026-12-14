"""Minimum G-invariant square-hitting edge sets of Q_8 by HiGHS, for subgroups G of Aut(Q_8)
given by generators. Evidence only (HiGHS optimality is not certified). A G-invariant hitting
set of size <= 341 would give a 683-edge C4-free subgraph.
usage: python sym_ilp.py N_GROUPS SEED TIME_LIMIT OUT.jsonl [mode]"""
import json, random, sys, time, itertools
import highspy, numpy as np

n = 8; NV = 1 << n
edges = [(x, x | 1 << i) for x in range(NV) for i in range(n) if not x >> i & 1]
eidx = {e: k for k, e in enumerate(edges)}
squares = []
for x in range(NV):
    for i in range(n):
        for j in range(i + 1, n):
            if x >> i & 1 or x >> j & 1: continue
            a, b = x | 1 << i, x | 1 << j; c = a | b
            squares.append([eidx[(x, a)], eidx[(x, b)], eidx[(a, c)], eidx[(b, c)]])

def apply(g, x):
    p, t = g
    y = 0
    for i in range(n):
        if x >> i & 1: y |= 1 << p[i]
    return y ^ t

def edge_perm(g):
    out = []
    for (u, v) in edges:
        a, b = apply(g, u), apply(g, v)
        out.append(eidx[(min(a, b), max(a, b))])
    return out

def orbits(gens):
    par = list(range(len(edges)))
    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for g in gens:
        for k, m in enumerate(edge_perm(g)):
            ra, rb = f(k), f(m)
            if ra != rb: par[ra] = rb
    roots = {}
    lab = [roots.setdefault(f(k), len(roots)) for k in range(len(edges))]
    return lab, len(roots)

def solve(gens, tl, target=341, cap=341):
    lab, no = orbits(gens)
    size = [0] * no
    for l in lab: size[l] += 1
    if all(z % 2 == 0 for z in size):
        return dict(n_orbits=no, n_rows=None, status="parity", primal=None, dual=None, secs=0, sizes=sorted(set(size)), R=None)
    rows = {tuple(sorted(set(lab[e] for e in s))) for s in squares}
    h = highspy.Highs(); h.setOptionValue("output_flag", False)
    h.setOptionValue("time_limit", float(tl)); h.setOptionValue("threads", 1)
    inf = highspy.kHighsInf
    for o in range(no):
        h.addCol(float(size[o]), 0.0, 1.0, 0, np.array([], dtype=np.int32), np.array([], dtype=np.double))
    h.changeColsIntegrality(no, np.arange(no, dtype=np.int32), np.array([highspy.HighsVarType.kInteger] * no))
    for r in rows:
        h.addRow(1.0, inf, len(r), np.array(r, dtype=np.int32), np.ones(len(r)))
    if cap is not None:
        h.addRow(0.0, float(cap), no, np.arange(no, dtype=np.int32), np.array(size, dtype=np.double))
    t0 = time.time(); h.run()
    info = h.getInfo(); st = h.modelStatusToString(h.getModelStatus())
    prim = info.objective_function_value; dual = info.mip_dual_bound
    sol = None
    if st == "Optimal" or info.primal_solution_status > 0:
        x = h.getSolution().col_value
        R = [e for e in range(len(edges)) if x[lab[e]] > 0.5]
        sol = R
    return dict(n_orbits=no, n_rows=len(rows), status=st, primal=prim, dual=dual,
                secs=round(time.time() - t0, 1), sizes=sorted(set(size)), R=sol)

def rand_elem(rng, kind):
    p = list(range(n))
    if kind == "perm":
        rng.shuffle(p); t = 0
    elif kind == "trans":
        t = rng.randrange(1, NV)
    else:
        rng.shuffle(p); t = rng.randrange(NV)
    return (tuple(p), t)

if __name__ == "__main__":
    N, seed, tl, out = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    mode = sys.argv[5] if len(sys.argv) > 5 else "mixed"
    rng = random.Random(seed)
    with open(out, "a") as fo:
        for k in range(N):
            ng = rng.choice([1, 1, 2]) if mode == "mixed" else int(mode)
            gens = [rand_elem(rng, rng.choice(["perm", "trans", "both", "both"])) for _ in range(ng)]
            r = solve(gens, tl)
            found = r["R"] is not None and len(r["R"]) <= 341
            rec = dict(gens=[[list(p), t] for p, t in gens], **{k2: v for k2, v in r.items() if k2 != "R"},
                       found683=found)
            if found: rec["R"] = r["R"]
            if r["R"] is not None: rec["best_R"] = len(r["R"])
            fo.write(json.dumps(rec) + "\n"); fo.flush()
            print(k, rec["n_orbits"], rec["status"], rec["primal"], rec["dual"], rec["secs"], "FOUND" if found else "", flush=True)
