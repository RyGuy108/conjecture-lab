"""Enumerate disk patches made of k quadrilaterals, up to plane isomorphism
(reflections identified), and write each as a core file for fill.c.

A patch is stored as a list of oriented faces (quad on the left) and its
outer boundary cycle (outer region on the left). Interior vertices of a patch
must have degree >= 3. Patches grow by gluing a quad along 1, 2 or 3
consecutive boundary edges.

usage: patches.py K outdir
"""
import os
import sys


def canon(faces, outer, nv):
    """Canonical code of the sphere map faces+outer, from darts at an outer-face
    vertex marker. We add a marker vertex Z inside the outer face joined to every
    boundary vertex, so the code identifies the patch with its boundary."""
    Z = nv
    L = len(outer)
    allf = [list(f) for f in faces]
    # split the outer face into triangles with Z: outer darts b_i -> b_{i+1}
    for i in range(L):
        a, b = outer[i], outer[(i + 1) % L]
        allf.append([a, b, Z])
    nxt_in_face = {}
    for f in allf:
        for i in range(len(f)):
            nxt_in_face[(f[i], f[(i + 1) % len(f)])] = f[(i + 2) % len(f)]
    # rotation: next(v->w) = (v -> x) where x follows v in the face containing dart w->v
    def rot(v, w):
        return nxt_in_face[(w, v)]
    # reverse rotation
    prev = {}
    for (w, v), x in nxt_in_face.items():
        prev[(v, x)] = w  # rot(v,w)=x  => prevrot(v,x)=w
    def rotp(v, x):
        return prev[(v, x)]
    best = None
    for b in outer:
        for dirn in (0, 1):
            step = rot if dirn == 0 else rotp
            lab = {Z: 0}
            first = {Z: b}
            order = [Z]
            code = []
            qi = 0
            while qi < len(order):
                v = order[qi]; qi += 1
                w0 = first[v]
                w = w0
                while True:
                    if w not in lab:
                        lab[w] = len(order); order.append(w); first[w] = v
                    code.append(lab[w])
                    w = step(v, w)
                    if w == w0:
                        break
                code.append(-1)
            t = tuple(code)
            if best is None or t < best:
                best = t
    return best


def grow(patch):
    faces, outer, nv, deg = patch
    L = len(outer)
    adj = set()
    for f in faces:
        for i in range(4):
            a, b = f[i], f[(i + 1) % 4]
            adj.add((a, b)); adj.add((b, a))
    out = []
    for s in range(L):
        for j in (1, 2, 3):
            if j >= L - 1:
                continue
            path = [outer[(s + t) % L] for t in range(j + 1)]
            newv = list(range(nv, nv + (3 - j)))
            quad = path + newv[::-1] if j < 3 else path
            # quad: b_s..b_{s+j}, then new vertices back to b_s
            quad = path + list(reversed(newv))
            if j == 3 and (path[0], path[3]) in adj:
                continue
            nd = dict(deg)
            ok = True
            for i in range(4):
                a, b = quad[i], quad[(i + 1) % 4]
                if (a, b) not in adj:
                    nd[a] = nd.get(a, 0) + 1
                    nd[b] = nd.get(b, 0) + 1
            for t in range(1, j):
                if nd[path[t]] < 3:
                    ok = False
            if not ok:
                continue
            # new outer: b_s, (newv in order from b_s side), b_{s+j}, rest
            # outer darts along new path are reverses of quad darts:
            # quad goes b_{s+j} -> newv[-1] ... wait quad = path + reversed(newv)
            # so quad darts: b_{s+j} -> newv[-1] -> ... -> newv[0] -> b_s
            # outer darts:   b_s -> newv[0] -> ... -> newv[-1] -> b_{s+j}
            rest = [outer[(s + j + t) % L] for t in range(L - j + 1)]  # b_{s+j} .. b_s
            newouter = rest[:-1] + [path[0]] + newv  # ... b_s, newv..., then wraps to b_{s+j}
            # rotate so it is a proper cycle list
            newouter = rest[:-1] + [path[0]] + newv
            out.append((faces + [tuple(quad)], newouter, nv + (3 - j), nd))
    return out


def main():
    K = int(sys.argv[1]); outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    start = ([(0, 1, 2, 3)], [3, 2, 1, 0], 4, {0: 2, 1: 2, 2: 2, 3: 2})
    # outer region on the left of 3->2->1->0 : quad darts 0->1 etc, reversed
    level = {canon(start[0], start[1], start[2]): start}
    for k in range(2, K + 1):
        nl = {}
        for p in level.values():
            for q in grow(p):
                c = canon(q[0], q[1], q[2])
                if c not in nl:
                    nl[c] = q
        level = nl
        print("quads", k, "patches", len(level), flush=True)
    for i, (faces, outer, nv, deg) in enumerate(sorted(level.values(), key=lambda p: len(p[1]))):
        edges = set()
        for f in faces:
            for t in range(4):
                a, b = f[t], f[(t + 1) % 4]
                edges.add((min(a, b), max(a, b)))
        with open(os.path.join(outdir, f"p{K}_{i:05d}.core"), "w") as fh:
            fh.write(f"{nv} {len(edges)}\n")
            for a, b in sorted(edges):
                fh.write(f"{a} {b}\n")
            fh.write(f"{len(outer)} " + " ".join(map(str, outer)) + "\n")
            for f in faces:
                fh.write("F " + " ".join(map(str, f)) + "\n")


if __name__ == "__main__":
    main()
