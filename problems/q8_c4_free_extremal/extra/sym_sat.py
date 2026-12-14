"""CaDiCaL (python-sat) search for a G-invariant square-hitting set of Q_8 with <= 341 edges,
for groups whose edge orbits have two sizes {1, s}. Evidence only (no certificates).
usage: python sym_sat.py NAME TIME_LIMIT"""
import sys, time, json, threading
from pysat.solvers import Solver
from pysat.card import ITotalizer
import sym_ilp as S, sym_driver as D

name, tl = sys.argv[1], float(sys.argv[2]); BOUND = int(sys.argv[3]) if len(sys.argv) > 3 else 341
gens = dict(D.structured())[name]
lab, no = S.orbits(gens)
size = [0] * no
for l in lab: size[l] += 1
cls = sorted(set(size)); assert len(cls) == 2 and cls[0] == 1, cls
s = cls[1]
ones = [o + 1 for o in range(no) if size[o] == 1]; big = [o + 1 for o in range(no) if size[o] == s]
rows = {tuple(sorted(set(lab[e] + 1 for e in sq))) for sq in S.squares}
top = no
ta = ITotalizer(lits=ones, ubound=len(ones), top_id=top); top = ta.top_id
tb = ITotalizer(lits=big, ubound=len(big), top_id=top); top = tb.top_id
sol = Solver(name="cadical195")
for r in rows: sol.add_clause(list(r))
for c in ta.cnf.clauses + tb.cnf.clauses: sol.add_clause(c)
# a >= j  (ta.rhs[j-1] true) implies b <= floor((341 - j)/s) (tb.rhs[k] false for k = bound)
for j in range(0, len(ones) + 1):
    kb = (BOUND - j) // s
    if kb < len(big):
        cl = [-tb.rhs[kb]]
        if j > 0: cl = [-ta.rhs[j - 1]] + cl
        sol.add_clause(cl)
timer = threading.Timer(tl, lambda: sol.interrupt()); timer.start()
t0 = time.time()
res = sol.solve_limited(expect_interrupt=True)
timer.cancel()
out = dict(name=name, bound=BOUND, n_orbits=no, sizes=cls, result=res, secs=round(time.time() - t0, 1))
if res:
    m = set(l for l in sol.get_model() if 0 < l <= no)
    R = [e for e in range(len(S.edges)) if lab[e] + 1 in m]
    out["R_size"] = len(R); out["R"] = R
print(json.dumps({k: v for k, v in out.items() if k != "R"}), flush=True)
with open("sym_sat.jsonl", "a") as f: f.write(json.dumps(out) + "\n")
