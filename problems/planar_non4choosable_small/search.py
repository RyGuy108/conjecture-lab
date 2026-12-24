"""Assemble a 63-vertex non-4-choosable planar graph from four copies of Mirzakhani's
17-vertex block (glued along other edges than in her figure, see RESULT.md), with lists, a face list (planarity certificate), and per-apex-colour blocks.
Block (local labels): boundary 0..11 = u,q1,p1,v,q2,p2,w,q3,p3,x,q4,p4; central hub 12 in
square (0,3,6,9); side hubs 13..16 in (0,1,2,3), (3,4,5,6), (6,7,8,9), (9,10,11,0).
Boundary forbidding pattern (unique up to colour permutation, found by gadget2all):
f = 0 2 3 1 3 0 2 0 1 3 1 2.
"""
import json, itertools, sys
from pathlib import Path
sys.setrecursionlimit(100000)

F = [0, 2, 3, 1, 3, 0, 2, 0, 1, 3, 1, 2]
SQ = [0, 3, 6, 9]
SIDES = [[0, 1, 2, 3], [3, 4, 5, 6], [6, 7, 8, 9], [9, 10, 11, 0]]
APEX = 0

def block_faces():
    fs = []
    for i in range(4):
        fs.append((12, SQ[i], SQ[(i + 1) % 4]))
    for s, side in enumerate(SIDES):
        h = 13 + s
        for i in range(4):
            fs.append((h, side[i], side[(i + 1) % 4]))
    return fs

def build(edges_choice, sigmas):
    """edges_choice[j] = (out_edge of block j as local (a,b)), in_edge of block j+1 as local (a',b'))."""
    nv = 1  # apex = 0
    faces = []
    lists = {APEX: [1, 2, 3, 4]}
    blocks = []
    glob_of = []
    for j in range(4):
        gl = {}
        if j > 0:
            (oa, ob), (ia, ib) = edges_choice[j - 1]
            prev = glob_of[j - 1]
            gl[ia] = prev[oa]; gl[ib] = prev[ob]
        for loc in range(17):
            if loc not in gl:
                gl[loc] = nv; nv += 1
        glob_of.append(gl)
        colour = j + 1
        pal = [c for c in range(1, 6) if c != colour]
        sig = sigmas[j]  # local colour index 0..3 -> pal colour
        for loc in range(17):
            g = gl[loc]
            if loc >= 12:
                L = pal
            else:
                L = [c for c in range(1, 6) if c != pal[sig[F[loc]]]]
            if g in lists and sorted(lists[g]) != sorted(L):
                return None
            lists[g] = sorted(L)
        for (a, b, c) in block_faces():
            faces.append((gl[a], gl[b], gl[c]))
        blocks.append(sorted(set(gl.values())))
    # apex faces: for each block's boundary edge, a face (apex, x, y) unless that edge is shared
    shared = set()
    for j in range(3):
        (oa, ob), _ = edges_choice[j]
        g = glob_of[j]
        shared.add(frozenset((g[oa], g[ob])))
    for j in range(4):
        g = glob_of[j]
        for i in range(12):
            x, y = g[i], g[(i + 1) % 12]
            if frozenset((x, y)) in shared:
                continue
            faces.append((APEX, x, y))
    return nv, lists, faces, blocks

def orient(faces):
    # orient faces consistently: BFS over faces sharing edges
    from collections import defaultdict, deque
    byedge = defaultdict(list)
    for i, f in enumerate(faces):
        for k in range(3):
            byedge[frozenset((f[k], f[(k + 1) % 3]))].append(i)
    out = [None] * len(faces); out[0] = tuple(faces[0])
    dq = deque([0])
    while dq:
        i = dq.popleft(); f = out[i]
        for k in range(3):
            a, b = f[k], f[(k + 1) % 3]
            for j in byedge[frozenset((a, b))]:
                if out[j] is None:
                    g = faces[j]
                    # need directed edge (b,a) in g
                    cand = [tuple(g), (g[0], g[2], g[1])]
                    for c in cand:
                        de = [(c[t], c[(t + 1) % 3]) for t in range(3)]
                        if (b, a) in de:
                            out[j] = c; dq.append(j); break
    assert all(o is not None for o in out)
    return out

def colourable(vs, edges, lists, forced_out):
    vs = list(vs); S = set(vs)
    adj = {v: [u for (a, b) in edges for u in ((b,) if a == v else (a,) if b == v else ()) if u in S] for v in vs}
    L = {v: [c for c in lists[v] if c not in forced_out.get(v, ())] for v in vs}
    col = {}
    def rec():
        best = None; bk = 99
        for v in vs:
            if v not in col:
                k = sum(1 for c in L[v] if all(col.get(u) != c for u in adj[v]))
                if k < bk: best, bk = v, k
        if best is None: return True
        for c in L[best]:
            if all(col.get(u) != c for u in adj[best]):
                col[best] = c
                if rec(): return True
                del col[best]
        return False
    return rec()

def assemble():
    """Chain four blocks round the apex (consecutive blocks share one boundary edge) and
    return the result.json data. Raises RuntimeError if no consistent gluing is found."""
    bedges = [(i, (i + 1) % 12) for i in range(12)]
    perms = list(itertools.permutations(range(4)))
    for oe in bedges:
        for ie in bedges:
            if oe == ie or set(oe) & set(ie):
                continue  # the in edge and out edge of a middle block must be disjoint
            ec = [((oe[0], oe[1]), (ie[1], ie[0]))] * 3
            for s0 in perms:
                for s1 in perms:
                    r = build(ec, [s0, s1, s0, s1])
                    if r is None:
                        continue
                    nv, lists, faces, blocks = r
                    faces = orient(faces)
                    return {"n": nv, "apex": APEX,
                            "lists": [lists[v] for v in range(nv)],
                            "faces": [list(f) for f in faces],
                            "scenario_blocks": {str(c): blocks[c - 1] for c in [1, 2, 3, 4]}}
    raise RuntimeError("no consistent assembly found")


def main() -> int:
    data = assemble()
    faces = data["faces"]
    lists = dict(enumerate(data["lists"]))
    edges = sorted({tuple(sorted((f[k], f[(k + 1) % 3]))) for f in faces for k in range(3)})
    print("vertices", data["n"], "edges", len(edges), "faces", len(faces), file=sys.stderr)
    nbr_apex = {b for (a, b) in edges if a == APEX} | {a for (a, b) in edges if b == APEX}
    for c in [1, 2, 3, 4]:
        blk = data["scenario_blocks"][str(c)]
        ok = colourable(blk, edges, lists, {v: (c,) for v in blk if v in nbr_apex})
        print("apex colour", c, "block colourable:", ok, file=sys.stderr)
    out = Path(__file__).with_name("result.json")
    out.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print("wrote", out, file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
