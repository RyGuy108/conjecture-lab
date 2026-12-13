import sys, random, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from pfx import apply, all_inputs, refl
def sym_layer_greedy(vs, n, rng, full=True):
    used = set(); lay = []
    while True:
        best = None; bestc = None
        cands = []
        for i in range(n):
            for j in range(i + 1, n):
                p = (i, j); q = refl(p, n)
                chans = {i, j, q[0], q[1]}
                if chans & used: continue
                if q != p and len(chans) < 4: continue
                v2 = apply(vs, i, j)
                if q != p: v2 = apply(v2, *q)
                if np.array_equal(v2, vs): continue  # redundant
                cands.append((len(np.unique(v2)), rng.random(), p, q, v2))
        if not cands: break
        cands.sort(key=lambda t: (t[0], t[1]))
        c, _, p, q, v2 = cands[0] if rng.random() < 0.7 or len(cands) < 2 else cands[rng.randrange(min(3, len(cands)))]
        lay.append(p); used |= {p[0], p[1]}
        if q != p: lay.append(q); used |= {q[0], q[1]}
        vs = np.unique(v2)
    return lay, vs
def beam(n, depth, width, tries, seed):
    rng = random.Random(seed)
    states = [([], np.unique(all_inputs(n)))]
    for d in range(depth):
        new = {}
        for layers, vs in states:
            for t in range(tries):
                lay, v2 = sym_layer_greedy(vs, n, rng)
                key = tuple(sorted(lay))
                new[(tuple(map(tuple, layers)), key)] = (layers + [lay], v2)
        states = sorted(new.values(), key=lambda s: len(s[1]))[:width]
        print("depth", d + 1, "best", [len(s[1]) for s in states[:8]], flush=True)
    return states
if __name__ == "__main__":
    n, depth, width, tries, seed = map(int, sys.argv[1:6])
    st = beam(n, depth, width, tries, seed)
    import json
    json.dump([{"layers": s[0], "outs": len(s[1])} for s in st], open("beam_%d_%d.json" % (n, depth), "w"))
