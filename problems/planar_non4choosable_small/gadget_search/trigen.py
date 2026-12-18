"""Generate all sphere triangulations up to N vertices (isomorphism classes, mirror images identified)
by vertex splitting from K4. Rotation system: rot[v] = list of neighbours in cyclic (ccw) order.
Saves pickled lists per N.
"""
import pickle, sys

def canon_code(rot):
    n = len(rot)
    deg = [len(r) for r in rot]
    pos = [{u: i for i, u in enumerate(r)} for r in rot]
    best = None
    pairs = [(deg[v], deg[w]) for v in range(n) for w in rot[v]]
    mn = min(pairs)
    for v in range(n):
        if deg[v] != mn[0]:
            continue
        for w in rot[v]:
            if deg[w] != mn[1]:
                continue
            for orient in (1, -1):
                # BFS numbering
                num = {v: 0}; order = [v]; first = {v: w}
                code = []
                i = 0
                while i < len(order):
                    x = order[i]; i += 1
                    r = rot[x]; d = len(r); s = pos[x][first[x]]
                    code.append(d)
                    for j in range(d):
                        y = r[(s + orient * j) % d]
                        if y not in num:
                            num[y] = len(order); order.append(y); first[y] = x
                        code.append(num[y])
                    if best is not None and code > best[:len(code)]:
                        break
                else:
                    if best is None or code < best:
                        best = code
    return tuple(best)

def split(rot, v, ia, ib):
    """split v: neighbours a=rot[v][ia], b=rot[v][ib]; new vertex w takes the arc strictly between
    a and b going ccw from a; v keeps the rest. a,b adjacent to both."""
    n = len(rot)
    w = n
    r = rot[v]; d = len(r)
    a, b = r[ia], r[ib]
    arc = []  # strictly between a and b ccw
    j = (ia + 1) % d
    while j != ib:
        arc.append(r[j]); j = (j + 1) % d
    rest = []  # strictly between b and a ccw
    j = (ib + 1) % d
    while j != ia:
        rest.append(r[j]); j = (j + 1) % d
    new = [list(x) for x in rot] + [None]
    # v: a, w, b, rest...   (ccw: a then w? keep orientation: arc lay between a and b ccw;
    # now w sits in that position)
    new[v] = [a, w, b] + rest
    new[w] = [b, v, a] + arc[::-1][::-1]  # placeholder fixed below
    # w's ccw order: starting at a going ccw around w: a, arc..., b, v
    new[w] = [a] + arc + [b, v]
    # but around v ccw: a, w, b, rest ; around w we need consistent orientation: at w, ccw
    # order is the reverse direction viewed from v side. Determine: original around v ccw:
    # a, arc..., b, rest... Face (v, a, arc0) becomes (w, a, arc0). Around w ccw the order of
    # neighbours is a, arc..., b then v? Check with face v-b-w: around v ccw ... w, b ...
    # For a ccw rotation at v listing x then y means face (v, x, y). Faces at v: (v,a,w),(v,w,b).
    # Faces at w: (w, b, v)?? face (v,w,b) == (w,b,v): around w ccw: b then v. and (v,a,w)==(w,v,a):
    # around w ccw: v then a. Faces (w, a, arc0) ... So ccw at w: v, a, arc..., b. Same cyclic seq.
    for x in arc:
        rx = new[x]; new[x] = [w if y == v else y for y in rx]
    # a: insert w next to v. Around a ccw, faces (a, ?, ?). Old faces at a: (v, a, arc0) means
    # around a ccw: arc0 then v? face (v,a,arc0)==(a,arc0,v): around a: arc0 then v.
    # New faces: (a, arc0, w) and (a, w, v): around a: arc0, w, v. So insert w before v.
    ra = new[a]; k = ra.index(v); new[a] = ra[:k] + [w] + ra[k:]
    # b: old face (v, arc_last, b) == (b, v, arc_last): around b: v then arc_last.
    # new faces (b, v, w), (b, w, arc_last): insert w after v.
    rb = new[b]; k = rb.index(v); new[b] = rb[:k + 1] + [w] + rb[k + 1:]
    return new

def check(rot):
    # each directed edge face consistency
    n = len(rot)
    for v in range(n):
        for i, u in enumerate(rot[v]):
            nx = rot[v][(i + 1) % len(rot[v])]
            # face (v, u, nx): around u ccw: nx then v
            ru = rot[u]; k = ru.index(nx)
            if ru[(k + 1) % len(ru)] != v:
                return False
    E = sum(len(r) for r in rot) // 2
    return E == 3 * n - 6

def gen(NMAX):
    K4 = [[1, 2, 3], [0, 3, 2], [0, 1, 3], [0, 2, 1]]
    assert check(K4), "K4 orientation"
    levels = {4: [K4]}
    for N in range(5, NMAX + 1):
        seen = {}
        for rot in levels[N - 1]:
            for v in range(N - 1):
                d = len(rot[v])
                for ia in range(d):
                    for ib in range(d):
                        if ia == ib:
                            continue
                        new = split(rot, v, ia, ib)
                        c = canon_code(new)
                        if c not in seen:
                            seen[c] = new
        levels[N] = list(seen.values())
        print(N, len(levels[N]), file=sys.stderr)
    return levels

if __name__ == "__main__":
    NMAX = int(sys.argv[1])
    lv = gen(NMAX)
    for N, L in lv.items():
        assert all(check(r) for r in L[:50])
    pickle.dump(lv, open(f"tri_upto{NMAX}.pkl", "wb"))
