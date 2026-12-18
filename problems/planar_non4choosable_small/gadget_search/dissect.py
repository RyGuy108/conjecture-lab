"""Enumerate polygon dissections (faces of size 3..FMAX) up to dihedral symmetry.
A face of size >= 4 gets a hub. Prints instances for gadget.c with b = m + hubs <= BMAX.
usage: python3 dissect.py m BMAX FMAX
"""
import sys
from functools import lru_cache
from itertools import combinations

m, BMAX, FMAX = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
HMAX = BMAX - m

@lru_cache(maxsize=None)
def dis(k, h):
    """dissections of polygon 0..k-1 (k>=2) using at most h hubs; list of (faces tuple, hubs)."""
    if k == 2:
        return [((), 0)]
    out = []
    inner = list(range(1, k - 1))
    for s in range(1, min(FMAX - 1, k - 1)):  # s intermediate vertices -> face size s+2
        size = s + 2
        hub = 1 if size >= 4 else 0
        if hub > h:
            continue
        for mids in combinations(inner, s):
            pts = (0,) + mids + (k - 1,)
            parts = [((), hub)]
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                sub = dis(b - a + 1, h)
                newparts = []
                for faces, hh in parts:
                    for sf, sh in sub:
                        if hh + sh > h:
                            continue
                        newparts.append((faces + tuple(tuple(x + a for x in f) for f in sf), hh + sh))
                parts = newparts
                if not parts:
                    break
            for faces, hh in parts:
                out.append((faces + (pts,), hh))
    return out

def canon(faces):
    best = None
    for r in range(m):
        for refl in (False, True):
            def mp(x):
                y = (x + r) % m
                return (m - y) % m if refl else y
            fs = tuple(sorted(tuple(sorted(mp(x) for x in f)) for f in faces))
            if best is None or fs < best:
                best = fs
    return best

seen = set()
cnt = 0
for faces, h in dis(m, HMAX):
    # degree check: boundary vertex degree in B >= 3
    deg = [0] * m
    edges = set()
    for f in faces:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            edges.add((min(a, b), max(a, b)))
        if len(f) >= 4:
            for x in f:
                deg[x] += 1
    for a, b in edges:
        deg[a] += 1; deg[b] += 1
    if min(deg) < 3:
        continue
    c = canon(faces)
    if c in seen:
        continue
    seen.add(c)
    cnt += 1
    # faces as cycles: our faces are increasing vertex sequences = cyclic order along boundary
    print(m, len(faces))
    for f in faces:
        print(len(f), *f)
print(f"# m={m} BMAX={BMAX} instances={cnt}", file=sys.stderr)
