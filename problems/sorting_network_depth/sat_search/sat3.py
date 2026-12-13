"""SAT search for the last L layers of an n-channel sorting network after a fixed prefix.
usage: sat3.py PREFIX.json L [--sym] [--K k] [--tail2] [--timeout s] [--out file]
PREFIX.json: {"n": n, "layers": [[[i,j],...],...]} (global channel indices, i<j: min to i).
--sym: force the suffix to be reflection symmetric (c -> n-1-c) and use only one vector per
       reflection-complement pair (valid when the prefix output set is closed under it).
--tail2: last layer only (i,i+1), second-to-last only (i,i+1),(i,i+2) [search restriction]."""
import os, sys, json, time, threading, argparse, subprocess, struct
import numpy as np
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver
ap = argparse.ArgumentParser()
ap.add_argument("prefix"); ap.add_argument("L", type=int)
ap.add_argument("--sym", action="store_true"); ap.add_argument("--K", type=int)
ap.add_argument("--tail2", action="store_true"); ap.add_argument("--timeout", type=float, default=600)
ap.add_argument("--out", default=None); ap.add_argument("--solver", default="cadical195")
a = ap.parse_args()
P = json.load(open(a.prefix)); n = P["n"]; pre = P["layers"]; L = a.L
# prefix outputs via C tool
with open("/tmp/sat3_pre_%d.net" % os.getpid() + "", "w") as f:
    f.write("%d\n" % n); [f.write("%d %d\n" % (min(p), max(p))) for lay in pre for p in lay]
cnt = sum(map(len, pre))
subprocess.run(["./sn", "prefix", "/tmp/sat3_pre_%d.net" % os.getpid() + "", str(cnt), "/tmp/sat3_pre_%d.bin" % os.getpid() + ""], check=True, capture_output=True)
vecs = list(np.fromfile("/tmp/sat3_pre_%d.bin" % os.getpid() + "", dtype=np.uint32).tolist())
FULL = (1 << n) - 1
def rc(v): return int(format(v, "0%db" % n)[::-1], 2) ^ FULL   # reflect channels and complement
nv0 = len(vecs)
if a.sym:
    s = set(vecs); assert all(rc(v) in s for v in vecs), "prefix output set not reflection-closed"
    vecs = sorted({min(v, rc(v)) for v in vecs})
print("n=%d prefix depth=%d CEs=%d outputs(unsorted)=%d used=%d L=%d" % (n, len(pre), cnt, nv0, len(vecs), L), flush=True)
pool = IDPool(); cl = []
def allowed(l, i, j):
    if not a.tail2: return True
    if l == L - 1: return j == i + 1
    if l == L - 2: return j - i <= 2
    return True
pairs = {l: [(i, j) for i in range(n) for j in range(i + 1, n) if allowed(l, i, j)] for l in range(L)}
def g(l, i, j): return pool.id(("g", l, i, j))
for l in range(L):
    for c in range(n):
        lits = [g(l, i, j) for (i, j) in pairs[l] if c in (i, j)]
        if len(lits) > 1: cl += CardEnc.atmost(lits, 1, vpool=pool, encoding=EncType.seqcounter).clauses
    if a.sym:
        for (i, j) in pairs[l]:
            r = (n - 1 - j, n - 1 - i)
            if r in pairs[l] and r > (i, j): cl += [[-g(l, i, j), g(l, *r)], [g(l, i, j), -g(l, *r)]]
            elif r not in pairs[l]: cl.append([-g(l, i, j)])
if a.K is not None:
    cl += CardEnc.atmost([g(l, i, j) for l in range(L) for (i, j) in pairs[l]], a.K, vpool=pool, encoding=EncType.seqcounter).clauses
def used(l, c): return pool.id(("u", l, c))
for l in range(L):
    for c in range(n):
        lits = [g(l, i, j) for (i, j) in pairs[l] if c in (i, j)]
        cl.append([-used(l, c)] + lits); cl += [[-x, used(l, c)] for x in lits]
TRUE = pool.id("T"); cl.append([TRUE])
for vi, v in enumerate(vecs):
    ones = bin(v).count("1")
    lo = (v & -v).bit_length() - 1                         # lowest 1
    hi = max(c for c in range(n) if not (v >> c) & 1)      # highest 0
    win = range(lo, hi + 1)
    cur = {c: (TRUE if (v >> c) & 1 else -TRUE) for c in win}
    for l in range(L):
        nxt = {c: pool.id(("v", vi, l, c)) for c in win}
        if l == L - 1:
            for c in win: cl.append([nxt[c]] if c >= n - ones else [-nxt[c]])
        for c in win:
            # c unused, or used only by comparators leaving the window (no-op on values)
            inwin = [g(l, i, j) for (i, j) in pairs[l] if c in (i, j) and lo <= i and j <= hi]
            cl.append(inwin + [-cur[c], nxt[c]]); cl.append(inwin + [cur[c], -nxt[c]])
        for (i, j) in pairs[l]:
            if i < lo or j > hi: continue
            gg = g(l, i, j); x, y, p, q = cur[i], cur[j], nxt[i], nxt[j]
            cl += [[-gg, -p, x], [-gg, -p, y], [-gg, p, -x, -y], [-gg, q, -x], [-gg, q, -y], [-gg, -q, x, y]]
        cur = nxt
print("vars=%d clauses=%d" % (pool.top, len(cl)), flush=True)
t0 = time.time()
with Solver(name=a.solver, bootstrap_with=cl) as s:
    del cl
    tm = threading.Timer(a.timeout, s.interrupt); tm.start()
    r = s.solve_limited(expect_interrupt=True); tm.cancel()
    print("result", r, "time %.1fs" % (time.time() - t0), flush=True)
    if r:
        m = set(x for x in s.get_model() if x > 0)
        suf = [[[i, j] for (i, j) in pairs[l] if g(l, i, j) in m] for l in range(L)]
        full = [[list(p) for p in lay] for lay in pre] + suf
        # drop comparators that never swap (redundant) is done separately
        out = a.out or "found_%d_%d.json" % (n, len(full))
        json.dump({"n": n, "depth": len(full), "size": sum(map(len, full)), "layers": full}, open(out, "w"))
        print("wrote", out, "size", sum(map(len, full)), "depth", len(full))
