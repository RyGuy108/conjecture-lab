"""Build candidate gadget disks B = polygon dissection Q (all Q vertices on the boundary) whose
non-triangle faces (and optionally triangle faces) are filled with chordless triangulated disks
having >= 1 interior vertex (interior degree >= 4). Prints instances "n m E / edges" for gadget2,
with boundary vertices 0..m-1, deduplicated via canonical code of B + apex.
usage: python3 compose.py m BMAX [KMIN]   (KMIN: min total interior vertices, default 1)
"""
import pickle, sys
from itertools import combinations, product
sys.setrecursionlimit(10000)
from trigen import canon_code

m, BMAX = int(sys.argv[1]), int(sys.argv[2])
KMIN = int(sys.argv[3]) if len(sys.argv) > 3 else 1
KMAX = BMAX - m
lv = pickle.load(open("tri_upto12.pkl", "rb"))

# ---- fillings: (L, k, edges) boundary 0..L-1 cyclic, interior L..L+k-1
fill = {}  # L -> list of (k, edges)
for N, tris in lv.items():
    for rot in tris:
        for inf in range(N):
            link = rot[inf]; L = len(link)
            k = N - 1 - L
            if k < 1 or k > KMAX:
                continue
            ls = set(link)
            # chordless link
            chord = False
            for i, a in enumerate(link):
                for b in rot[a]:
                    if b in ls and b != link[(i + 1) % L] and b != link[(i - 1) % L]:
                        chord = True; break
                if chord: break
            if chord:
                continue
            inter = [v for v in range(N) if v != inf and v not in ls]
            if any(len(rot[v]) < 4 for v in inter):
                continue
            lab = {a: i for i, a in enumerate(link)}
            for j, v in enumerate(inter):
                lab[v] = L + j
            E = set()
            for v in range(N):
                if v == inf: continue
                for u in rot[v]:
                    if u == inf: continue
                    a, b = lab[v], lab[u]
                    if a < b and not (a < L and b < L):
                        E.add((a, b))
            key = (L, k, frozenset(E))
            fill.setdefault(L, set()).add((k, frozenset(E)))
fills = {L: sorted(S, key=lambda t: (t[0], sorted(t[1]))) for L, S in fill.items()}
print("# fillings per L:", {L: len(S) for L, S in sorted(fills.items())}, file=sys.stderr)

# ---- dissections (faces of size 3..FMAX)
FMAX = max([L for L in fills] + [3])
from functools import lru_cache
@lru_cache(maxsize=None)
def dis(k, h):
    """dissections of polygon 0..k-1; h = budget of interior vertices (each non-tri face costs >=1)."""
    if k == 2:
        return [((), 0)]
    out = []
    inner = list(range(1, k - 1))
    for s in range(1, min(FMAX - 1, k - 1)):
        size = s + 2
        cost = 1 if size >= 4 else 0
        if cost > h or (size >= 4 and size not in fills):
            continue
        for mids in combinations(inner, s):
            pts = (0,) + mids + (k - 1,)
            parts = [((), cost)]
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                newparts = []
                for faces, hh in parts:
                    for sf, sh in dis(b - a + 1, h):
                        if hh + sh <= h:
                            newparts.append((faces + tuple(tuple(x + a for x in f) for f in sf), hh + sh))
                parts = newparts
                if not parts: break
            out += [(faces + (pts,), hh) for faces, hh in parts]
    return out

def placements(face, L):
    """map boundary index i of filling -> face vertex, all rotations and reflections."""
    res = []
    for r in range(L):
        res.append([face[(i + r) % L] for i in range(L)])
        res.append([face[(r - i) % L] for i in range(L)])
    return res

def canon_apex(n, edges):
    nb = [set() for _ in range(n)]
    for a, b in edges: nb[a].add(b); nb[b].add(a)
    best = None
    for r in range(m):
        for refl in (False, True):
            lab = {}
            for i in range(m):
                lab[i] = (m - ((i + r) % m)) % m if refl else (i + r) % m
            rest = set(range(m, n)); nxt = m
            while rest:
                cand = min(rest, key=lambda v: (sorted(lab[u] for u in nb[v] if u in lab), len(nb[v])))
                lab[cand] = nxt; nxt += 1; rest.discard(cand)
            key = tuple(sorted((min(lab[a], lab[b]), max(lab[a], lab[b])) for a, b in edges))
            if best is None or key < best: best = key
    return best

seen = set(); cnt = 0
for faces, base in dis(m, KMAX):
    Qedges = set()
    for f in faces:
        for a, b in zip(f, f[1:] + f[:1]):
            Qedges.add((min(a, b), max(a, b)))
    big = [f for f in faces if len(f) >= 4]
    tri = [f for f in faces if len(f) == 3]
    # options per face: list of (k, edges-with-face-labels)
    def opts(f, must):
        L = len(f); o = [] if must else [(0, None, None)]
        for k, E in fills.get(L, []):
            for pl in placements(list(f), L):
                o.append((k, E, pl))
        return o
    # triangle faces optionally filled (only if budget allows)
    facelist = [(f, True) for f in big] + [(f, False) for f in tri if 3 in fills]
    def rec(i, used, chosen):
        global cnt
        if i == len(facelist):
            if used < KMIN: return
            n = m + used
            edges = set(Qedges); nxt = m
            for (k, E, pl) in chosen:
                if k == 0: continue
                L = len(pl)
                mp = {j: pl[j] for j in range(L)}
                for j in range(k): mp[L + j] = nxt + j
                nxt += k
                for a, b in E:
                    x, y = mp[a], mp[b]
                    edges.add((min(x, y), max(x, y)))
            # degree filter: boundary deg >= 3, interior >= 4 (interior already)
            deg = [0] * n
            for a, b in edges: deg[a] += 1; deg[b] += 1
            if min(deg[:m]) < 3: return
            # canonical code of B + apex, starting at apex
            key = canon_apex(n, edges)
            if key in seen: return
            seen.add(key); cnt += 1
            print(n, m, len(edges))
            for a, b in sorted(edges): print(a, b)
            return
        f, must = facelist[i]
        for o in opts(f, must):
            if used + o[0] <= KMAX:
                rec(i + 1, used + o[0], chosen + [o])
    rec(0, 0, [])
print(f"# m={m} BMAX={BMAX} instances={cnt}", file=sys.stderr)
