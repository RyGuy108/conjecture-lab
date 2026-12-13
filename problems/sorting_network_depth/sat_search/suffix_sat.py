"""Re-optimize the last L layers of a sorting network with SAT.
usage: suffix_sat.py TABLE KEY L K [TIMEOUT_S]
Keeps the first depth-L layers fixed, asks for L layers with at most K comparators that sort
every 0-1 output of the prefix. Writes the network to out_<n>_<size>_<depth>.net when SAT."""
import json, sys, itertools, subprocess, struct, time, os, threading
from pysat.formula import IDPool, CNF
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

table, key, L, K = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
tmo = float(sys.argv[5]) if len(sys.argv) > 5 else 600
net = json.load(open(table))[key]; n = net["n"]; layers = net["layers"]
pre = layers[:len(layers) - L]
with open("/tmp/pre_%s.net" % key, "w") as f:
    f.write("%d\n" % n); [f.write("%d %d\n" % (a, b)) for lay in pre for a, b in lay]
cnt = sum(map(len, pre))
subprocess.run(["./sn", "prefix", "/tmp/pre_%s.net" % key, str(cnt), "/tmp/pre_%s.bin" % key], check=True, capture_output=True)
raw = open("/tmp/pre_%s.bin" % key, "rb").read()
vecs = [struct.unpack_from("<I", raw, 4 * i)[0] for i in range(len(raw) // 4)]
print("n=%d prefix layers=%d CEs=%d vectors=%d L=%d K=%d" % (n, len(pre), cnt, len(vecs), L, K), flush=True)

pool = IDPool(); cl = []
def g(l, i, j): return pool.id(("g", l, i, j))
pairs = {l: [(i, j) for i in range(n) for j in range(i + 1, n) if (l < L - 1 or j == i + 1)] for l in range(L)}
for l in range(L):
    for c in range(n):
        lits = [g(l, i, j) for (i, j) in pairs[l] if c in (i, j)]
        cl += CardEnc.atmost(lits, 1, vpool=pool, encoding=EncType.seqcounter).clauses
allg = [g(l, i, j) for l in range(L) for (i, j) in pairs[l]]
cl += CardEnc.atmost(allg, K, vpool=pool, encoding=EncType.seqcounter).clauses
def used(l, c): return pool.id(("u", l, c))
for l in range(L):
    for c in range(n):
        lits = [g(l, i, j) for (i, j) in pairs[l] if c in (i, j)]
        cl.append([-used(l, c)] + lits)
        for x in lits: cl.append([-x, used(l, c)])
TRUE = pool.id("TRUE"); cl.append([TRUE])
for vi, v in enumerate(vecs):
    ones = bin(v).count("1")
    cur = [TRUE if (v >> c) & 1 else -TRUE for c in range(n)]
    for l in range(L):
        nxt = [pool.id(("v", vi, l, c)) for c in range(n)]
        if l == L - 1:  # final values fixed: sorted, ones on top channels
            for c in range(n):
                cl.append([nxt[c]] if c >= n - ones else [-nxt[c]])
        for c in range(n):  # unused: copy
            cl.append([used(l, c), -cur[c], nxt[c]]); cl.append([used(l, c), cur[c], -nxt[c]])
        for (i, j) in pairs[l]:
            gg = g(l, i, j); a, b, lo, hi = cur[i], cur[j], nxt[i], nxt[j]
            cl += [[-gg, -lo, a], [-gg, -lo, b], [-gg, lo, -a, -b],
                   [-gg, hi, -a], [-gg, hi, -b], [-gg, -hi, a, b]]
        cur = nxt
print("vars=%d clauses=%d" % (pool.top, len(cl)), flush=True)
t0 = time.time()
with Solver(name="cadical195", bootstrap_with=cl) as s:
    timer = threading.Timer(tmo, s.interrupt); timer.start()
    r = s.solve_limited(expect_interrupt=True); timer.cancel()
    print("result", r, "time %.1fs" % (time.time() - t0), flush=True)
    if r:
        mdl = set(x for x in s.get_model() if x > 0)
        suf = [[(i, j) for (i, j) in pairs[l] if g(l, i, j) in mdl] for l in range(L)]
        full = [list(map(tuple, lay)) for lay in pre] + suf
        size = sum(map(len, full)); depth = len(full)
        fn = "out_%d_%d_%d.net" % (n, size, depth)
        with open(fn, "w") as f:
            f.write("%d\n" % n); [f.write("%d %d\n" % p) for lay in full for p in lay]
        json.dump({"n": n, "size": size, "depth": depth, "layers": full}, open(fn[:-4] + ".json", "w"))
        print("wrote", fn, "size", size, "depth", depth)
        print(subprocess.run(["./sn", "test", fn], capture_output=True, text=True).stdout)
