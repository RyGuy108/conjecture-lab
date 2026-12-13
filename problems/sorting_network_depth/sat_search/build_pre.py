"""Build reflection-symmetric block prefixes on n channels and greedy symmetric extra layers.
usage: build_pre.py SPEC OUTPREFIX NKEEP SEED
SPEC json: {"n": n, "blocks": [{"layers": [...block-local...], "map": [global channel per block channel]}], "extra": k}"""
import sys, json, random, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from pfx import outputs, product, apply, refl
spec = json.load(open(sys.argv[1])); out = sys.argv[2]; keep = int(sys.argv[3]); rng = random.Random(int(sys.argv[4]))
n = spec["n"]
layers = [[] for _ in range(max(len(b["layers"]) for b in spec["blocks"]))]
parts = []
for b in spec["blocks"]:
    m = len(b["map"]); o = outputs(m, b["layers"]); parts.append((o, b["map"]))
    for d, lay in enumerate(b["layers"]):
        for i, j in lay:
            gi, gj = b["map"][i], b["map"][j]; assert gi < gj, "block map must preserve order"
            layers[d].append([gi, gj])
vs = product(parts, n)
print("blocks", [len(p[0]) for p in parts], "product outputs", len(vs), flush=True)
def sym_layer(vs):
    used = set(); lay = []
    while True:
        cands = []
        for i in range(n):
            for j in range(i + 1, n):
                p = (i, j); q = refl(p, n); ch = {i, j, q[0], q[1]}
                if ch & used or (q != p and len(ch) < 4): continue
                v2 = apply(vs, i, j)
                if q != p: v2 = apply(v2, *q)
                u = np.unique(v2)
                if len(u) == len(vs) and np.array_equal(np.sort(v2), vs): continue
                cands.append((len(u), rng.random(), p, q, u))
        if not cands: return lay, vs
        cands.sort(key=lambda t: (t[0], t[1]))
        c = cands[0] if rng.random() < 0.75 or len(cands) < 3 else cands[rng.randrange(3)]
        _, _, p, q, u = c
        lay.append(list(p)); used |= set(p)
        if q != p: lay.append(list(q)); used |= set(q)
        vs = u
res = {}
for t in range(spec.get("tries", 40)):
    ls = [l[:] for l in layers]; v = vs
    for e in range(spec.get("extra", 1)):
        lay, v = sym_layer(v); ls.append(lay)
    key = json.dumps(ls[len(layers):])
    res[key] = (len(v), ls)
best = sorted(res.values(), key=lambda t: t[0])[:keep]
for k, (c, ls) in enumerate(best):
    json.dump({"n": n, "layers": ls, "outputs": c}, open("%s_%d.json" % (out, k), "w"))
    print(k, "outputs", c)
