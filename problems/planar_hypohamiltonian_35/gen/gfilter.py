"""Grinberg filter for 4-gon cores.

G has the core's f4 quadrilaterals and otherwise only pentagons. By Grinberg,
a Hamiltonian cycle needs g4 = (#quads inside) with g4 = 2*f4 (mod 3).
We list the inside/outside colourings of the core quads that a Hamiltonian
cycle could induce, using only necessary local conditions:
  (a) at an interior core vertex the incident quads, in rotation order, form
      exactly two monochromatic arcs (the cycle passes the vertex once);
  (c) at any vertex at most 2 interior core edges separate differently
      coloured quads (each such edge lies on the cycle).
A core is "obstructed" if no admissible colouring has g4 = 2*f4 (mod 3).
Prints the names of obstructed cores.
usage: gfilter.py core_files...
"""
import sys
from itertools import product


def load(path):
    faces = []
    bnd = []
    with open(path) as fh:
        tok = fh.read().split("\n")
    n, m = map(int, tok[0].split())
    bline = tok[1 + m].split()
    bnd = list(map(int, bline[1:]))
    for line in tok[2 + m:]:
        if line.startswith("F "):
            faces.append(tuple(map(int, line.split()[1:])))
    return n, faces, bnd


def admissible_g4(n, faces, bnd):
    f4 = len(faces)
    # edge -> faces
    ef = {}
    for i, f in enumerate(faces):
        for t in range(len(f)):
            a, b = f[t], f[(t + 1) % len(f)]
            ef.setdefault((min(a, b), max(a, b)), []).append(i)
    inner_edges = [(e, fs) for e, fs in ef.items() if len(fs) == 2]
    bset = set(bnd)
    # rotation order of faces around interior vertices: faces containing v,
    # chained by shared edges
    inc = {}
    for i, f in enumerate(faces):
        for v in f:
            inc.setdefault(v, []).append(i)
    interior = [v for v in range(n) if v not in bset]
    cyc_around = {}
    for v in interior:
        fs = inc[v]
        # order: start at fs[0], move to the face sharing the edge (v, x)
        order = [fs[0]]
        used = {fs[0]}
        while len(order) < len(fs):
            cur = faces[order[-1]]
            k = cur.index(v)
            nbrs = [cur[(k + 1) % 4], cur[(k - 1) % 4]]
            moved = False
            for x in nbrs:
                for j in ef[(min(v, x), max(v, x))]:
                    if j not in used:
                        order.append(j); used.add(j); moved = True
                        break
                if moved:
                    break
            assert moved
        cyc_around[v] = order
    vedges = {}
    for e, fs in inner_edges:
        for v in e:
            vedges.setdefault(v, []).append(fs)
    res = set()
    for col in product((0, 1), repeat=f4):
        ok = True
        for v, order in cyc_around.items():
            ch = sum(col[order[i]] != col[order[(i + 1) % len(order)]] for i in range(len(order)))
            if ch != 2:
                ok = False; break
        if not ok:
            continue
        for v, lst in vedges.items():
            if sum(col[a] != col[b] for a, b in lst) > 2:
                ok = False; break
        if ok:
            ok = components_ok(col, faces, ef, f4, F5)
        if ok:
            res.add(sum(col))
    return f4, res


def components_ok(col, faces, ef, f4, f5):
    """(e) a monochromatic component of quads with no boundary edge is enclosed
    by the cycle, so it must be the whole of its side: then no other quad has
    its colour, the other side holds all pentagons, and Grinberg must hold."""
    nf = len(faces)
    seen = [False] * nf
    for s0 in range(nf):
        if seen[s0]:
            continue
        comp = [s0]; seen[s0] = True; st = [s0]; touches_bnd = False
        while st:
            i = st.pop()
            f = faces[i]
            for t in range(4):
                a, b = f[t], f[(t + 1) % 4]
                fs = ef[(min(a, b), max(a, b))]
                if len(fs) == 1:
                    touches_bnd = True
                    continue
                j = fs[0] if fs[1] == i else fs[1]
                if col[j] == col[i] and not seen[j]:
                    seen[j] = True; comp.append(j); st.append(j)
        if touches_bnd:
            continue
        c = col[s0]
        same = sum(1 for x in col if x == c)
        if same != len(comp):
            return False
        # this side: len(comp) quads, 0 pentagons; other side the rest
        g4 = len(comp); h4 = f4 - g4
        if 2 * (g4 - h4) - 3 * f5 != 0:
            return False
    return True


F5 = 0
if __name__ == "__main__":
    nob = 0
    F5 = int(sys.argv[1])
    for p in sys.argv[2:]:
        n, faces, bnd = load(p)
        f4, res = admissible_g4(n, faces, bnd)
        need = (2 * f4) % 3
        if not any(g % 3 == need for g in res):
            nob += 1
            print(p, "admissible g4:", sorted(res))
    print("obstructed", nob, "of", len(sys.argv) - 2, file=sys.stderr)
