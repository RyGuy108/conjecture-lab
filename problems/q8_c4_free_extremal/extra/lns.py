"""Large-neighbourhood search with exact HiGHS subproblems for a square-hitting set R of Q_8.
Start from a cover (file of the C4-free complement S, 'u v' per line), repeatedly free the
edges in a random region, keep R fixed elsewhere, and re-solve the region exactly with small
random tie-breaking weights; accept when |R| does not grow (plateau walk). Evidence only.
usage: python lns.py START_FILE SEED SECONDS OUT_PREFIX"""
import sys, time, random
import numpy as np, highspy
import sym_ilp as S

start, seed, secs, outp = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
rng = random.Random(seed)
E = S.edges; idx = S.eidx; SQ = S.squares
Sset = set()
for l in open(start):
    u, v = map(int, l.split()); Sset.add((min(u, v), max(u, v)))
R = set(k for k, e in enumerate(E) if e not in Sset)
assert all(any(e in R for e in sq) for sq in SQ)
esq = [[] for _ in E]
for q, sq in enumerate(SQ):
    for e in sq: esq[e].append(q)

def region():
    kind = rng.choice(["sub4", "pair", "pair", "triple"])
    if kind == "ball2":
        c = rng.randrange(256)
        V = {c} | {c ^ 1 << i for i in range(8)} | {c ^ (1 << i | 1 << j) for i in range(8) for j in range(i)}
    elif kind in ("sub4", "sub5"):
        free = rng.sample(range(8), int(kind[-1])); base = rng.randrange(256)
        for i in free: base &= ~(1 << i)
        V = set()
        for m in range(1 << len(free)):
            x = base
            for k, i in enumerate(free):
                if m >> k & 1: x |= 1 << i
            V.add(x)
    else:
        c = rng.randrange(256); d = c ^ (1 << rng.randrange(8)) ^ (1 << rng.randrange(8)) ^ (1 << rng.randrange(8))
        cs = [c, d] if kind == "pair" else [c, d, d ^ (1 << rng.randrange(8)) ^ (1 << rng.randrange(8))]
        V = set()
        for z in cs:
            V |= {z} | {z ^ 1 << i for i in range(8)}
    F = [k for k, (u, v) in enumerate(E) if u in V or v in V]
    return kind, F

t0 = time.time(); it = 0; best = len(R); acc = 0
while time.time() - t0 < secs:
    it += 1
    kind, F = region(); Fs = set(F); pos = {e: i for i, e in enumerate(F)}
    rows = set()
    for e in F:
        for q in esq[e]:
            sq = SQ[q]
            if any(f in R and f not in Fs for f in sq):
                continue  # met by a fixed edge
            rows.add(tuple(sorted(pos[f] for f in sq if f in Fs)))
    h = highspy.Highs(); h.setOptionValue("output_flag", False); h.setOptionValue("threads", 1)
    h.setOptionValue("time_limit", 20.0)
    nf = len(F)
    for i in range(nf):
        h.addCol(1.0 + rng.random() * 0.01, 0.0, 1.0, 0, np.array([], dtype=np.int32), np.array([], dtype=np.double))
    h.changeColsIntegrality(nf, np.arange(nf, dtype=np.int32), np.array([highspy.HighsVarType.kInteger] * nf))
    for r in rows:
        h.addRow(1.0, highspy.kHighsInf, len(r), np.array(r, dtype=np.int32), np.ones(len(r)))
    h.run()
    if h.modelStatusToString(h.getModelStatus()) != "Optimal":
        continue
    x = h.getSolution().col_value
    newF = {F[i] for i in range(nf) if x[i] > 0.5}
    oldF = R & Fs
    if len(newF) <= len(oldF):
        if newF != oldF: acc += 1
        R = (R - Fs) | newF
        if len(R) < best:
            best = len(R)
            assert all(any(e in R for e in sq) for sq in SQ)
            with open(f"{outp}_best.txt", "w") as f:
                for k, e in enumerate(E):
                    if k not in R: f.write(f"{e[0]} {e[1]}\n")
            print(f"it {it} t={time.time()-t0:.0f}s NEW BEST |R|={best} edges={1024-best}", flush=True)
    if it % 100 == 0:
        print(f"it {it} t={time.time()-t0:.0f}s |R|={len(R)} best={best} plateau moves={acc}", flush=True)
assert all(any(e in R for e in sq) for sq in SQ)
print(f"done it={it} best |R|={best} edges={1024-best} plateau moves={acc}")
