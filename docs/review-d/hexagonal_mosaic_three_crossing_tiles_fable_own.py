#!/usr/bin/env python3
"""Reviewer D's own check of problems/hexagonal_mosaic_three_crossing_tiles (PROOF.md of commit 0aba650b).

Imports nothing from problems/. Works from the definitions of Howards, Li, Liu, arXiv:2410.19570v1, with the tiles as
I read them in the source's Figure 1.1 (tilesaispace.pdf in the arXiv source):
  Tile 1 blank; Tile 2 one arc on adjacent edges; Tile 3 one arc skipping one edge; Tile 4 a diameter;
  Tile 5 two adjacent-edge arcs on four consecutive edges; Tile 6 a diameter with a cap on one side;
  Tile 17 three adjacent-edge arcs; Tile 18 a diameter with a cap on each side; Tiles 24-27 three diameters with
  crossings (24, 25 the two rotation classes of "one strand on top, one in the middle, one below", 26, 27 the two cyclic
  patterns).
Exact arithmetic only (integers, Fractions). Prints a count of checks and exits 1 on any failure.

Sections: F (tile facts), A (Theorem A: Lemma A1, Lemma A2, minima), B (Theorem B: drawing, filling, merging, knot
type by the Jones polynomial from the Kauffman bracket of the whole mosaic diagram), and planted wrong variants.
"""
import itertools
import random
import sys
import time

DIRS = [(1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1)]
CHECKS = 0
FAILS = []


def ok(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)
    return cond


PLANTED = []


def planted(name, wrong_statement_holds):
    """A deliberately wrong statement: the check must see that it does not hold."""
    global CHECKS
    CHECKS += 1
    PLANTED.append((name, not wrong_statement_holds))
    if wrong_statement_holds:
        FAILS.append("planted wrong variant not noticed: " + name)
        print("FAIL: planted wrong variant not noticed:", name)


def dist(h):
    return max(abs(h[0]), abs(h[1]), abs(h[0] + h[1]))


def nb(h, i):
    return (h[0] + DIRS[i % 6][0], h[1] + DIRS[i % 6][1])


def board(r):
    R = r - 1
    return [(q, s) for q in range(-R, R + 1) for s in range(-R, R + 1) if dist((q, s)) <= R]


def pt(h, i):
    o = nb(h, i)
    return (h, o) if h < o else (o, h)


def arc(a, b):
    a, b = a % 6, b % 6
    return (a, b) if a < b else (b, a)


def rot(tile, k):
    return frozenset(arc(a + k, b + k) for a, b in tile)


def rots(tile):
    return {rot(frozenset(tile), k) for k in range(6)}


def chords_cross(a, b):
    return (a[0] < b[0] < a[1]) != (a[0] < b[1] < a[1])


# The source's tiles (arc sets up to rotation), from Figure 1.1.
TILE1 = rots([])
TILE2 = rots([(0, 1)])
TILE3 = rots([(0, 2)])
TILE4 = rots([(0, 3)])
TILE5 = rots([(0, 1), (2, 3)])
TILE6 = rots([(0, 3), (1, 2)])
TILE17 = rots([(0, 1), (2, 3), (4, 5)])
TILE18 = rots([(0, 3), (1, 2), (4, 5)])
DIAM = frozenset([(0, 3), (1, 4), (2, 5)])
STANDARD = TILE1 | TILE2 | TILE3 | TILE4 | TILE5
NTILES = TILE17 | TILE18


class UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        p = self.p
        if x not in p:
            p[x] = x
            return x
        root = x
        while p[root] != root:
            root = p[root]
        while p[x] != root:
            p[x], x = root, p[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[ra] = rb

    def count(self):
        return len({self.find(x) for x in list(self.p)})


# ---------------------------------------------------------------------------------------------------------------------
# F. Tile facts
# ---------------------------------------------------------------------------------------------------------------------

def matchings(points):
    if not points:
        yield []
        return
    a = points[0]
    for j in range(1, len(points)):
        for rest in matchings(points[1:j] + points[j + 1:]):
            yield [arc(a, points[j])] + rest


def section_f():
    allm = [frozenset(m) for m in matchings(list(range(6)))]
    ok(len(allm) == 15, "15 perfect matchings of six points")
    allcross = [m for m in allm if all(chords_cross(a, b) for a, b in itertools.combinations(sorted(m), 2))]
    ok(allcross == [DIAM], "F1: the only pairwise crossing matching is the three diameters")
    nocross = {m for m in allm if not any(chords_cross(a, b) for a, b in itertools.combinations(sorted(m), 2))}
    ok(len(nocross) == 5 and nocross == NTILES, "F1: five crossing-free matchings = rotations of Tiles 17, 18")
    ok(len(TILE17) == 2 and len(TILE18) == 3 and not (TILE17 & TILE18), "F1: classes of 2 and 3 rotations")
    planted("F1 with one rotation class only", len(TILE17) == 5 or len(TILE18) == 5)
    # F2: four used points ring, interior, interior, ring = four consecutive edges 0,1,2,3
    ms = [frozenset(m) for m in matchings([0, 1, 2, 3])]
    kinds = sorted(("tile5" if m in TILE5 else "tile6" if m in TILE6 else "crossing"
                    if chords_cross(*sorted(m)) else "other") for m in ms)
    ok(kinds == ["crossing", "tile5", "tile6"], "F2: the three matchings are Tile 5, Tile 6 and a crossing")
    # F3
    for a in range(6):
        for b in range(a + 1, 6):
            in_n = any((a, b) in t for t in NTILES)
            ok(in_n == ((b - a) in (1, 3, 5)), f"F3 arc {(a, b)}")
    # F4
    n = 0
    for t in NTILES:
        for v in range(6):
            a = next(x for x in t if v in x)
            b = next(x for x in t if (v + 1) % 6 in x)
            if a == b:
                continue
            x = a[0] if a[1] == v else a[1]
            y = b[0] if b[1] == (v + 1) % 6 else b[1]
            rest = [c for c in t if c not in (a, b)]
            band = frozenset(rest + [arc(v, v + 1), arc(x, y)])
            other = frozenset(rest + [arc(v, y), arc(v + 1, x)])
            ok(band in NTILES and other not in NTILES, f"F4 at tile {sorted(t)} vertex {v}")
            n += 1
    ok(n == 2 * 3 + 3 * 4, "F4: 18 (tile, vertex) cases")
    # boundary tiles with no crossing and adjacent-edge arcs only, that avoid k >= 2 consecutive outer edges,
    # are rotations of Tiles 1, 2, 5 (so the folder's narrower 'standard' is inside the source's Tiles 1-5)
    for outer in ([0, 1], [0, 1, 2]):
        free = [e for e in range(6) if e not in outer]
        for size in (0, 2, 4):
            for pts in itertools.combinations(free, size):
                for m in matchings(list(pts)):
                    if all((b - a) in (1, 5) for a, b in m):
                        ok(frozenset(m) in (TILE1 | TILE2 | TILE5), f"adjacent-arc boundary tile {m} is Tile 1, 2 or 5")


# ---------------------------------------------------------------------------------------------------------------------
# A. Theorem A
# ---------------------------------------------------------------------------------------------------------------------

def ring_data(r):
    R = r - 1
    btiles = [h for h in board(r) if dist(h) == R]
    info = {}
    redges = set()
    for h in btiles:
        inner, ring, outer = [], [], []
        for i in range(6):
            d = dist(nb(h, i))
            (inner if d < R else ring if d == R else outer).append(i)
        info[h] = (inner, ring, outer)
        for i in ring:
            redges.add(pt(h, i))
    return btiles, info, sorted(redges)


def sides(h, R):
    q, s = h
    out = set()
    for name, val in (("q", q), ("s", s), ("t", q + s)):
        if val == R:
            out.add(name + "+")
        if val == -R:
            out.add(name + "-")
    return out


P1_SIDES = {"q-", "s-", "t+"}
P2_SIDES = {"q+", "s+", "t-"}


def pattern_edges(r, which):
    R = r - 1
    used_sides = P1_SIDES if which == 1 else P2_SIDES
    _, _, redges = ring_data(r)
    return {e for e in redges if sides(e[0], R) & sides(e[1], R) & used_sides}


def lemma_a1():
    # brute force over all sets of ring edges, r = 2, 3, 4
    for r in (2, 3, 4):
        btiles, info, redges = ring_data(r)
        idx = {e: i for i, e in enumerate(redges)}
        ok(len(redges) == 6 * (r - 1), f"A1 r={r}: 6R ring edges")
        rows = []
        for h in btiles:
            inner, ring, outer = info[h]
            mask = 0
            for i in ring:
                mask |= 1 << idx[pt(h, i)]
            rows.append((mask, len(inner) & 1))
            corner = len(sides(h, r - 1)) == 2
            ok((len(inner), len(ring), len(outer)) == ((1, 2, 3) if corner else (2, 2, 2)), f"A1 r={r}: edges of {h}")
        sols = []
        for sub in range(1 << len(redges)):
            if all(((bin(sub & m).count("1") + p) & 1) == 0 for m, p in rows):
                sols.append({redges[i] for i in range(len(redges)) if sub >> i & 1})
        p1, p2 = pattern_edges(r, 1), pattern_edges(r, 2)
        ok(len(sols) == 2 and p1 in sols and p2 in sols and p1 != p2, f"A1 r={r}: exactly P1 and P2 (brute force)")
        planted(f"A1 r={r}: all ring edges used is a parity solution", set(redges) in sols)
    # rank over GF(2), r = 2..14: exactly two solutions, and they are P1, P2 as the proof defines them
    for r in range(2, 15):
        R = r - 1
        btiles, info, redges = ring_data(r)
        idx = {e: i for i, e in enumerate(redges)}
        E = len(redges)
        rows = []
        for h in btiles:
            inner, ring, _ = info[h]
            mask = 0
            for i in ring:
                mask |= 1 << idx[pt(h, i)]
            rows.append(mask | ((len(inner) & 1) << E))
        rank = 0
        rows2 = rows[:]
        for col in range(E):
            piv = next((i for i in range(rank, len(rows2)) if rows2[i] >> col & 1), None)
            if piv is None:
                continue
            rows2[rank], rows2[piv] = rows2[piv], rows2[rank]
            for i in range(len(rows2)):
                if i != rank and rows2[i] >> col & 1:
                    rows2[i] ^= rows2[rank]
            rank += 1
        consistent = all(row == 0 or (row & ((1 << E) - 1)) for row in rows2)
        ok(rank == E - 1 and consistent, f"A1 r={r}: the parity system has exactly two solutions")
        for which in (1, 2):
            used = pattern_edges(r, which)
            good = True
            for h in btiles:
                inner, ring, _ = info[h]
                ur = [i for i in ring if pt(h, i) in used]
                pts = sorted(inner + ur)
                corner = len(sides(h, R)) == 2
                if (len(pts) & 1):
                    good = False
                if corner:
                    good &= len(pts) == 2 and (pts[1] - pts[0]) in (1, 5)
                elif len(ur) == 0:
                    good &= len(pts) == 2 and (pts[1] - pts[0]) in (1, 5)
                else:
                    e = next(e for e in range(6) if all((e + j) % 6 in pts for j in range(4)))
                    good &= len(pts) == 4 and (e % 6 in ring) and ((e + 3) % 6 in ring) \
                        and ((e + 1) % 6 in inner) and ((e + 2) % 6 in inner)
            ok(good, f"A1 r={r} P{which}: corner tiles and caps have two adjacent points, four-point tiles are ring,int,int,ring")
            p_sides = P1_SIDES if which == 1 else P2_SIDES
            four = [h for h in btiles if len([i for i in info[h][1] if pt(h, i) in used]) == 2]
            ok(all(len(sides(h, R)) == 1 and sides(h, R) <= p_sides for h in four) and len(four) == 3 * (R - 1),
               f"A1 r={r} P{which}: four-point tiles are the 3(R-1) non-corner tiles of the used sides")


def forced(r, which):
    """Arcs fixed by an all-3-crossing interior and the two-point boundary tiles of pattern P<which>.
    Returns (uf over points, list of four-point tiles as (h, [ring, int, int, ring] edges), all points,
    dict arc -> (hex, diameter) for interior arcs)."""
    R = r - 1
    used = pattern_edges(r, which)
    btiles, info, _ = ring_data(r)
    uf = UF()
    points = set()
    four = []
    for h in board(r):
        if dist(h) < R:
            for a, b in DIAM:
                uf.union(pt(h, a), pt(h, b))
                points.update((pt(h, a), pt(h, b)))
    for h in btiles:
        inner, ring, _ = info[h]
        pts = sorted(inner + [i for i in ring if pt(h, i) in used])
        for i in pts:
            points.add(pt(h, i))
            uf.find(pt(h, i))
        if len(pts) == 2:
            uf.union(pt(h, pts[0]), pt(h, pts[1]))
        else:
            e = next(e for e in range(6) if all((e + j) % 6 in pts for j in range(4)))
            four.append((h, [(e + j) % 6 for j in range(4)]))
    return uf, four, points


def line_of(h, d):
    return (d, h[1] if d == 0 else h[0] + h[1] if d == 1 else h[0])


def lemma_a2_and_theorem_a():
    for r in range(3, 15):
        m = r - 2
        for which in (1, 2):
            uf, four, points = forced(r, which)
            open_roots = {uf.find(pt(h, e)) for h, es in four for e in es}
            closed_roots = {uf.find(p) for p in points} - open_roots
            ok(len(closed_roots) == (r - 1) // 2, f"A2 r={r} P{which}: floor((r-1)/2) closed curves fixed by the interior")
            if r >= 5 and which == 1:
                planted(f"A2 r={r}: exactly one fixed closed curve", len(closed_roots) == 1)
            # which lines do they use
            sgn = 1 if which == 1 else -1
            in_s = lambda d, c: (c * sgn < 0) if d in (0, 2) else (c * sgn > 0)
            depth_sets = {}
            lines_closed = set()
            lines_open = set()
            for h in board(r):
                if dist(h) <= m:
                    for d in range(3):
                        root = uf.find(pt(h, d))
                        ln = line_of(h, d)
                        if root in closed_roots:
                            lines_closed.add(ln)
                            depth_sets.setdefault(root, set()).add(abs(ln[1]))
                        else:
                            lines_open.add(ln)
            all_lines = {(d, c) for d in range(3) for c in range(-m, m + 1)}
            s_lines = {ln for ln in all_lines if ln[1] != 0 and in_s(*ln)}
            ok(lines_closed == s_lines and not (lines_closed & lines_open) and len(s_lines) == 3 * m,
               f"A2 r={r} P{which}: the closed curves are exactly the lines of S")
            ok(sorted(map(sorted, depth_sets.values())) == sorted(sorted({d, m + 1 - d}) for d in range(1, (m + 1) // 2 + 1)),
               f"A2 r={r} P{which}: one curve for each pair of depths d, m+1-d")
            ok((0, 0) in lines_open, f"Theorem A r={r} P{which}: L0(0) is not on a fixed closed curve")
            if which == 1:
                planted(f"A2 r={r}: the line s = 0 belongs to a fixed closed curve", (0, 0) in lines_closed)
            # hence at least floor((r-1)/2) + 1 components whatever the four-point tiles hold
            ok(len(closed_roots) + 1 == (r + 1) // 2, f"Theorem A r={r}: floor((r-1)/2)+1 = ceil(r/2)")


def reduced(r, which):
    uf, four, points = forced(r, which)
    open_roots = sorted({uf.find(pt(h, e)) for h, es in four for e in es})
    idx = {root: i for i, root in enumerate(open_roots)}
    closed = len({uf.find(p) for p in points}) - len(open_roots)
    tiles = [[idx[uf.find(pt(h, e))] for e in es] for h, es in four]
    return closed, len(open_roots), tiles


def comps_for(closed, npaths, tiles, combo):
    parent = list(range(npaths))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    c = npaths
    for (a, b, cc, d), k in zip(tiles, combo):
        pairs = ((a, b), (cc, d)) if k == 0 else ((a, d), (b, cc)) if k == 1 else ((a, cc), (b, d))
        for x, y in pairs:
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[rx] = ry
                c -= 1
    return closed + c


def theorem_a_minima(rmax_any=6, rmax_semi=7):
    """k = 0: Tile 5 (two corner arcs); k = 1: Tile 6 (diameter and cap); k = 2: the crossing matching."""
    rng = random.Random(20270101)
    tile6_counts = {}
    for r in range(2, 13):
        for which in (1, 2):
            closed, npaths, tiles = reduced(r, which)
            n = len(tiles)
            std = comps_for(closed, npaths, tiles, [0] * n)
            ok(std == r - 1, f"source Lemma 4.3, standard: r-1 components, r={r} P{which} (got {std})")
            if r >= 3:
                allx = comps_for(closed, npaths, tiles, [2] * n)
                ok(allx == r + 1, f"source Lemma 4.3, saturated enhanced: r+1 components, r={r} P{which} (got {allx})")
                t6 = comps_for(closed, npaths, tiles, [1] * n)
                tile6_counts[(r, which)] = t6
                ok(t6 == (r - 1 if r % 2 == 0 else r), f"all four-point tiles Tile 6: r-1 (r even) or r (r odd), r={r} (got {t6})")
            if which == 2 and r > 4:
                continue
            if r <= rmax_semi and r >= 3:
                best = min(comps_for(closed, npaths, tiles, c) for c in itertools.product((0, 1), repeat=n))
                ok(best == (r + 1) // 2, f"source Lemma 4.3, semi-enhanced minimum ceil(r/2), r={r} P{which} (got {best})")
            if r <= rmax_any and r >= 3:
                best = min(comps_for(closed, npaths, tiles, c) for c in itertools.product((0, 1, 2), repeat=n))
                ok(best == (r + 1) // 2, f"Theorem A: minimum over all boundaries is ceil(r/2), r={r} P{which} (got {best})")
                if r == 4:
                    planted("Theorem A with the bound r-1 for every boundary, r=4", best >= r - 1)
            elif r >= 3:
                lo = min(comps_for(closed, npaths, tiles, [rng.randrange(3) for _ in range(n)]) for _ in range(300))
                ok(lo >= (r + 1) // 2, f"Theorem A: 300 random boundaries, r={r} P{which}: at least ceil(r/2) (least seen {lo})")
    planted("Tile 5 taken as diameter-and-cap gives the source's standard count r-1 for every r from 3 to 12",
            all(v == r - 1 for (r, _), v in tile6_counts.items()))
    planted("Tile 5 taken as diameter-and-cap gives the source's standard count at r = 3", tile6_counts[(3, 1)] == 2)


# ---------------------------------------------------------------------------------------------------------------------
# Kauffman bracket and Jones polynomial of a diagram given by its crossing passes along one closed curve
# ---------------------------------------------------------------------------------------------------------------------

def true_vec(d):
    """An axial direction (dq, ds) as a vector of the plane in which DIRS run counterclockwise: the true position of
    (q, s) is ((2q+s)/2, -sqrt(3) s/2), a positive scaling of (2q+s, -s)."""
    return (2 * d[0] + d[1], -d[1])


def cross2(u, v):
    return u[0] * v[1] - u[1] * v[0]


def pd_from_passes(passes):
    """passes: list of (crossing id, is_over, travel vector in a counterclockwise-oriented plane), in the order of one
    traversal. Edge p runs into pass p, edge p+1 out of it. Returns planar diagram code and the writhe."""
    n2 = len(passes)
    by = {}
    for p, (cid, over, vec) in enumerate(passes):
        by.setdefault(cid, []).append((p, over, vec))
    pd, writhe = [], 0
    for cid, two in by.items():
        if len(two) != 2 or two[0][1] == two[1][1]:
            raise ValueError("a crossing is not passed once over and once under")
        (po, _, o), (pu, _, u) = two if two[0][1] else two[::-1]
        c = cross2(u, o)
        if c == 0:
            raise ValueError("parallel strands at a crossing")
        a, a2, b, b2 = pu, (pu + 1) % n2, po, (po + 1) % n2
        if c < 0:      # counterclockwise from the incoming under edge comes the outgoing over edge: a positive crossing
            pd.append((a, b2, a2, b))
            writhe += 1
        else:
            pd.append((a, b, a2, b2))
            writhe -= 1
    return pd, writhe


def padd(p, q, k=1):
    out = dict(p)
    for e, c in q.items():
        v = out.get(e, 0) + k * c
        if v:
            out[e] = v
        else:
            out.pop(e, None)
    return out


def pshift(p, s, k=1):
    return {e + s: k * c for e, c in p.items()}


def pmul(p, q):
    out = {}
    for e1, c1 in p.items():
        for e2, c2 in q.items():
            out[e1 + e2] = out.get(e1 + e2, 0) + c1 * c2
    return {e: c for e, c in out.items() if c}


DELTA = {2: -1, -2: -1}


def bracket(pd):
    """Kauffman bracket <D>(A), <circle> = 1, by adding one crossing at a time and keeping the pairings of open edges.
    X[a,b,c,d] (a the incoming under edge, counterclockwise): A-smoothing joins a-b and c-d, B-smoothing a-d and b-c."""
    todo = list(pd)
    states = {(): {0: 1}}
    opened = set()
    while todo:
        best = max(range(len(todo)), key=lambda i: sum(1 for x in todo[i] if x in opened))
        a, b, c, d = todo.pop(best)
        new = {}
        for key, poly in states.items():
            for pairs, sh in ((((a, b), (c, d)), 1), (((a, d), (b, c)), -1)):
                mt = dict(key)
                mt.update({y: x for x, y in key})
                loops = 0
                for x, y in pairs:
                    if x == y:
                        loops += 1
                        continue
                    px = mt.pop(x, None)
                    py = mt.pop(y, None)
                    if px is None and py is None:
                        mt[x] = y
                        mt[y] = x
                    elif px is not None and py is None:
                        mt[px] = y
                        mt[y] = px
                    elif px is None:
                        mt[py] = x
                        mt[x] = py
                    elif px == y:
                        loops += 1
                    else:
                        mt[px] = py
                        mt[py] = px
                val = pshift(poly, sh)
                for _ in range(loops):
                    val = pmul(val, DELTA)
                k2 = tuple(sorted((x, y) for x, y in mt.items() if x < y))
                new[k2] = padd(new.get(k2, {}), val)
        states = new
        opened.update((a, b, c, d))
    if list(states) != [()]:
        raise ValueError("open edges left: not a closed diagram")
    p = states[()]
    quo = {}
    while p:                      # exact division by delta = -A^2 - A^-2
        e = max(p)
        cf = p[e]
        quo[e - 2] = -cf
        p = padd(p, pshift(DELTA, e - 2), cf)
        if p and max(p) >= e:
            raise ValueError("bracket not divisible by delta")
    return quo


def jones(passes):
    """Jones polynomial as {exponent of t: coefficient}: f = (-A^3)^(-w) <D>, t = A^-4."""
    if not passes:
        return {0: 1}
    pd, w = pd_from_passes(passes)
    br = bracket(pd)
    f = pshift(br, -3 * w, -1 if w % 2 else 1)
    out = {}
    for e, c in f.items():
        if e % 4:
            raise ValueError("a power of A that is not a multiple of 4")
        out[-e // 4] = c
    return out


def mirror(p):
    return {-e: c for e, c in p.items()}


def braid_passes(k, word):
    """Standard diagram of the closed braid: strands run to the right at heights 0..k-1; letter g with generator i
    exchanges heights i-1 and i; a positive letter is a positive crossing (the descending strand is over)."""
    passes = []
    pos = 0
    while True:
        for g, letter in enumerate(word):
            i = abs(letter)
            if pos == i - 1:
                up = True
            elif pos == i:
                up = False
            else:
                continue
            over = (not up) if letter > 0 else up
            passes.append((g, over, (1, 1) if up else (1, -1)))
            pos = i if up else i - 1
        if pos == 0:
            return passes


def is_knot_word(k, word):
    perm = list(range(k))
    for letter in word:
        i = abs(letter)
        perm[i - 1], perm[i] = perm[i], perm[i - 1]
    seen, x = 0, 0
    while True:
        seen += 1
        x = perm.index(x)
        if x == 0:
            break
    return seen == k and set(abs(l) for l in word) <= set(range(1, k))


# ---------------------------------------------------------------------------------------------------------------------
# B. Theorem B
# ---------------------------------------------------------------------------------------------------------------------

def draw(k, word, gap=9):
    """Lemma B1 as written in PROOF.md: returns the cyclic list of hexes of D and the crossing hex of each letter."""
    n = len(word)
    t = [gap * n + 8 + 6 * (k - 1 - j) for j in range(k)]
    X = [-4 * j for j in range(k)]
    xg = [X[k - 1] - t[k - 1] + 9 + gap * g for g in range(n)]
    up, down = {}, {}
    for g, letter in enumerate(word):
        p = 2 * (abs(letter) - 1)
        up[(xg[g], p)] = g
        down[(xg[g] + 2, p + 2)] = g
    start = (X[0] - t[0], 0)
    path = [start]
    h = start
    counts = {"tri": 0, "up": 0, "down": 0}

    def run(h, d, steps):
        for _ in range(steps):
            h = nb(h, d)
            path.append(h)
        return h
    limit = 40 * (n + k + 2) * (t[0] + 10)
    while len(path) < limit:
        if h in up:
            counts["up"] += 1
            h = run(h, 4, 3)
            h = run(h, 0, 7)
            h = run(h, 2, 1)
        elif h in down:
            counts["down"] += 1
            h = run(h, 2, 2)
        elif h[1] % 2 == 0 and 0 <= h[1] // 2 < k and h[0] == X[h[1] // 2]:
            j = h[1] // 2
            counts["tri"] += 1
            h = run(h, 4, t[j])
            h = run(h, 2, t[j])
        if h == start and len(path) > 1:
            path.pop()
            break
        h = run(h, 0, 1)
    else:
        return None
    cross = [(xg[g] - 2, 2 * abs(letter)) for g, letter in enumerate(word)]
    return path, cross, counts, (t, X, xg)


def arcs_of(path):
    out = []
    L = len(path)
    for i, h in enumerate(path):
        prev, nxt = path[i - 1], path[(i + 1) % L]
        ein = next((e for e in range(6) if nb(h, e) == prev), None)
        eout = next((e for e in range(6) if nb(h, e) == nxt), None)
        out.append((h, ein, eout))
    return out


def drawing_ok(k, word, gap=9, count=True):
    """Items 1 and 2 of Lemma B1, from the drawing itself. Returns (ok?, data)."""
    res = draw(k, word, gap)
    if res is None:
        return False, None
    path, cross, counts, (t, X, xg) = res
    n = len(word)
    good = counts == {"tri": k, "up": n, "down": n}
    arcs = arcs_of(path)
    on = {}
    for h, ein, eout in arcs:
        if ein is None or eout is None or (eout - ein) % 6 not in (1, 3, 5):
            return False, None
        on.setdefault(h, []).append(arc(ein, eout))
    doubles = {h for h, a in on.items() if len(a) > 1}
    good &= doubles == set(cross) and len(set(cross)) == n
    good &= all(sorted(on[h]) == [(0, 3), (1, 4)] for h in doubles)
    good &= not any(nb(h, e) in doubles for h in doubles for e in range(6))
    good &= all(abs(a[0] - b[0]) >= 9 for a, b in itertools.combinations(cross, 2))
    return good, (path, arcs, on, cross)


def boundary_tiles(r, which, kind=0):
    """Boundary closed as in Lemma A1 with pattern P<which>; kind 0: Tile 5 at the four-point tiles, 1: Tile 6."""
    R = r - 1
    used = pattern_edges(r, which)
    btiles, info, _ = ring_data(r)
    out = {}
    for h in btiles:
        inner, ring, _ = info[h]
        pts = sorted(inner + [i for i in ring if pt(h, i) in used])
        if len(pts) == 2:
            out[h] = [arc(pts[0], pts[1])]
        else:
            e = next(e for e in range(6) if all((e + j) % 6 in pts for j in range(4)))
            out[h] = [arc(e, e + 1), arc(e + 2, e + 3)] if kind == 0 else [arc(e, e + 3), arc(e + 1, e + 2)]
    return out


def n_tile_with(a, rng):
    """An N tile that contains the arc a (a corner arc or a diameter)."""
    options = sorted(sorted(t) for t in NTILES if a in t)
    return list(rng.choice(options)) if rng else list(options[0])


def fill(k, word, data, extra=1, which=1, rng=None, n1_only=True):
    path, arcs, on, cross = data
    m = max(dist(h) for h in on) + extra
    r = m + 2
    tiles = {}
    n1 = sorted(sorted(t) for t in TILE17)
    nall = sorted(sorted(t) for t in NTILES)
    for h in board(r):
        if dist(h) > m:
            continue
        if h in on:
            if len(on[h]) == 2:
                tiles[h] = sorted(DIAM)
            else:
                tiles[h] = n_tile_with(on[h][0], rng)
        else:
            tiles[h] = list(n1[0]) if rng is None else list(rng.choice(n1 if n1_only else nall))
    tiles.update(boundary_tiles(r, which))
    return r, tiles


def mosaic_ok(r, tiles, standard_set=STANDARD):
    """Suitably connected; boundary tiles in the source's standard set; interior tiles 3-crossing, Tile 17 or 18."""
    R = r - 1
    if set(tiles) != set(board(r)):
        return False
    for h, arcs in tiles.items():
        t = frozenset(arcs)
        used = [e for a in arcs for e in a]
        if len(used) != len(set(used)):
            return False
        if dist(h) < R:
            if t != DIAM and t not in NTILES:
                return False
        elif t not in standard_set:
            return False
        for e in used:
            o = nb(h, e)
            if o not in tiles or not any((e + 3) % 6 in a for a in tiles[o]):
                return False
    return True


def components(tiles):
    uf = UF()
    for h, arcs in tiles.items():
        for a, b in arcs:
            uf.union(pt(h, a), pt(h, b))
    return uf


def merge(r, tiles, rng, legal_only=True):
    """Lemma B2: one pass over all (N tile, vertex) in random order, re-pairing when the two arcs lie on different
    components. Returns (number of merges, components before)."""
    uf = components(tiles)
    before = uf.count()
    cands = [(h, v) for h, arcs in tiles.items() if dist(h) < r - 1 and frozenset(arcs) != DIAM for v in range(6)]
    rng.shuffle(cands)
    merges = 0
    for h, v in cands:
        pa, pb = pt(h, v), pt(h, v + 1)
        different = uf.find(pa) != uf.find(pb)
        if different == legal_only:
            arcs = tiles[h]
            a = next(x for x in arcs if v in x)
            b = next(x for x in arcs if (v + 1) % 6 in x)
            if a == b:
                continue
            x = a[0] if a[1] == v else a[1]
            y = b[0] if b[1] == (v + 1) % 6 else b[1]
            new = [c for c in arcs if c not in (a, b)] + [arc(v, v + 1), arc(x, y)]
            if frozenset(new) not in NTILES:
                raise ValueError("F4 failed")
            tiles[h] = sorted(new)
            uf.union(pa, pb)
            merges += 1
            if not legal_only:
                break
    return merges, before


def has_merge_vertex(r, tiles, uf):
    for h, arcs in tiles.items():
        if dist(h) < r - 1 and frozenset(arcs) != DIAM:
            for v in range(6):
                if uf.find(pt(h, v)) != uf.find(pt(h, v + 1)):
                    return True
    return False


def t3_params(eps_sign):
    """Where the three diameters of a 3-crossing tile meet, with the diameter (2,5) pushed off the centre by eps*M0
    (eps_sign = +1 or -1 gives the two orientations of the small triangle). Returns param[d][d2] = position of the
    crossing with d2 along the line of d, in units of M_d from the centre (rationals as (num, den) cross products)."""
    from fractions import Fraction
    M = [true_vec(DIRS[d]) for d in range(3)]
    c = [(0, 0), (0, 0), (Fraction(eps_sign, 10) * M[0][0], Fraction(eps_sign, 10) * M[0][1])]
    param = {}
    for a in range(3):
        for b in range(3):
            if a != b:
                diff = (c[b][0] - c[a][0], c[b][1] - c[a][1])
                param[(a, b)] = Fraction(cross2(diff, M[b])) / cross2(M[a], M[b])
    return param


PARAMS = {+1: t3_params(+1), -1: t3_params(-1)}


def traverse(tiles, over, orient):
    """Walk the single closed curve of the mosaic; at each 3-crossing tile record the two crossings of the diameter
    being followed, in the order in which it meets them. over[h][frozenset({d, d2})] is the diameter on top."""
    total = sum(len(a) for a in tiles.values())
    h0 = min(tiles, key=lambda h: (len(tiles[h]) == 0, h))
    e0 = tiles[h0][0][0]
    h, e = h0, e0
    passes = []
    seen = 0
    while True:
        a = next(x for x in tiles[h] if e in x)
        f = a[0] if a[1] == e else a[1]
        seen += 1
        if frozenset(tiles[h]) == DIAM:
            d = e % 3
            sg = 1 if f == d else -1
            par = PARAMS[orient.get(h, 1)]
            for d2 in sorted((x for x in range(3) if x != d), key=lambda x: sg * par[(d, x)]):
                top = over[h][frozenset((d, d2))]
                passes.append(((h, frozenset((d, d2))), top == d, true_vec(DIRS[f])))
        h, e = nb(h, f), (f + 3) % 6
        if (h, e) == (h0, e0):
            break
        if seen > total:
            raise ValueError("traversal does not close")
    return passes, seen == total


def construction_over(word, cross, filler="under"):
    """PROOF.md (e): D's crossing as the letter says (diameter 1 = strand A over diameter 0 = strand B for a positive
    letter), the filler diameter 2 under both."""
    over = {}
    for letter, h in zip(word, cross):
        top01 = 1 if letter > 0 else 0
        if filler == "under":
            over[h] = {frozenset((0, 1)): top01, frozenset((0, 2)): 0, frozenset((1, 2)): 1}
        elif filler == "over":
            over[h] = {frozenset((0, 1)): top01, frozenset((0, 2)): 2, frozenset((1, 2)): 2}
        else:  # between: over B, under A
            over[h] = {frozenset((0, 1)): top01, frozenset((0, 2)): 2, frozenset((1, 2)): 1}
    return over


def build(k, word, seed, which=1, extra=1, n1_only=True, plain=False):
    good, data = drawing_ok(k, word)
    if not good:
        return None
    rng = random.Random(seed)
    r, tiles = fill(k, word, data, extra=extra, which=which, rng=None if plain else rng, n1_only=n1_only)
    return r, tiles, data, rng


KNOWN_JONES = {  # written from memory, up to mirror image; each agrees with the closed braid computed below
    "3_1": {1: 1, 3: 1, 4: -1},
    "4_1": {-2: 1, -1: -1, 0: 1, 1: -1, 2: 1},
    "5_1": {2: 1, 4: 1, 5: -1, 6: 1, 7: -1},
    "5_2": {1: 1, 2: -1, 3: 2, 4: -1, 5: 1, 6: -1},
}
RECORDED_WORDS = [("3_1", 2, [1, 1, 1]), ("4_1", 3, [1, -2, 1, -2]), ("5_1", 2, [1, 1, 1, 1, 1]),
                  ("5_2", 3, [1, 1, 1, 2, -1, 2]), ("6_3", 3, [-1, 2, 2, -1, -1, 2]),
                  ("7_7", 4, [1, -2, 1, -2, 3, -2, 3])]


def section_b():
    # calibration of the Jones routine on closed braids
    jb = {name: jones(braid_passes(k, w)) for name, k, w in RECORDED_WORDS}
    ok(jb["3_1"] == KNOWN_JONES["3_1"], "Jones of the closure of s1^3 is t + t^3 - t^4 (positive trefoil)")
    ok(jones(braid_passes(2, [-1, -1, -1])) == mirror(KNOWN_JONES["3_1"]), "Jones of the closure of s1^-3 is the mirror")
    for name in ("4_1", "5_1", "5_2"):
        ok(jb[name] in (KNOWN_JONES[name], mirror(KNOWN_JONES[name])), f"Jones of the braid word of {name} is the table's")
    ok(jb["4_1"] == mirror(jb["4_1"]) and jb["6_3"] == mirror(jb["6_3"]), "4_1 and 6_3: Jones symmetric")
    ok(jones(braid_passes(2, [1])) == {0: 1} and jones(braid_passes(3, [1, -2])) == {0: 1}, "unknot words: Jones 1")
    dets = {name: abs(sum(c * (-1) ** e for e, c in p.items())) for name, p in jb.items()}
    ok(dets == {"3_1": 3, "4_1": 5, "5_1": 5, "5_2": 7, "6_3": 13, "7_7": 21}, f"determinants |V(-1)| of the six words {dets}")

    rng0 = random.Random(7)
    words = [(name, k, w) for name, k, w in RECORDED_WORDS]
    words += [("unknot s1", 2, [1]), ("unknot s1^-1", 2, [-1]), ("mirror 3_1", 2, [-1, -1, -1]),
              ("unknot s1 s2^-1", 3, [1, -2])]
    while len(words) < 17:
        k = rng0.randrange(2, 5)
        w = [rng0.choice([1, -1]) * rng0.randrange(1, k) for _ in range(rng0.randrange(2, 8))]
        if is_knot_word(k, w):
            words.append((f"random {w}", k, w))
    convention = set()
    sizes = {}
    for idx, (name, k, w) in enumerate(words):
        ok(is_knot_word(k, w), f"{name}: the permutation of the word is a k-cycle")
        good, data = drawing_ok(k, w)
        ok(good, f"B1 {name}: D is one closed lattice curve of corner arcs and diameters, double hexes = the letters' "
                 "crossing hexes (two diameters 03 and 14), no two adjacent")
        if not good:
            continue
        path, arcs, on, cross = data
        n = len(w)
        ok(max(dist(h) for h in on) <= 9 * n + 6 * k + 8, f"B1 {name}: size of the drawing")
        # D alone, crossing by the letter: its Jones polynomial against the closed braid's
        passes_d = []
        for h, ein, eout in arcs:
            if len(on[h]) == 2:
                d = ein % 3
                letter = w[cross.index(h)]
                passes_d.append((h, (d == 1) == (letter > 0), true_vec(DIRS[eout])))
        jd = jones(passes_d)
        jw, jm = jones(braid_passes(k, w)), jones(braid_passes(k, [-x for x in w]))
        ok(jd in (jw, jm), f"B1 item 3 {name}: D with the letters' crossings has the Jones polynomial of the closed braid")
        for variant in range(2 if idx < 6 else 1):
            which = 1 + (idx + variant) % 2
            plain = variant == 0 and idx < 6
            rng = random.Random(1000 * idx + variant)
            r, tiles = fill(k, w, data, extra=1 + variant, which=which, rng=None if plain else rng, n1_only=(variant == 0))
            sizes[name] = r
            ok(mosaic_ok(r, tiles), f"(c) {name}: the filled board is a suitably connected standard mosaic of allowed tiles")
            t3 = {h for h, a in tiles.items() if frozenset(a) == DIAM}
            ok(t3 == set(cross) and all(dist(h) <= r - 3 for h in t3), f"(c) {name}: the 3-crossing tiles are the n crossing hexes")
            ok(all(a in tiles[h] for h, arcsh in on.items() for a in arcsh), f"(c) {name}: every arc of D is on its tile")
            before_tiles = dict(tiles)
            merges, before = merge(r, tiles, rng)
            uf = components(tiles)
            ok(uf.count() == 1 and merges == before - 1, f"B2 {name}: {before} components merged to one by {merges} re-pairings")
            ok(mosaic_ok(r, tiles) and {h for h, a in tiles.items() if frozenset(a) == DIAM} == t3,
               f"B2 {name}: after merging still a standard mosaic of allowed tiles with the same 3-crossing tiles")
            ok(all(tiles[h] == before_tiles[h] for h in tiles if dist(h) == r - 1), f"B2 {name}: boundary unchanged")
            orient = {h: rng.choice([1, -1]) for h in cross}
            passes, whole = traverse(tiles, construction_over(w, cross), orient)
            ok(whole and len(passes) == 6 * n, f"(e) {name}: one curve through every arc, 3n crossings")
            jg = jones(passes)
            ok(jg == jd, f"B3 {name}: the mosaic (filler under D) has the Jones polynomial of D: {jg} vs {jd}")
            if jw != jm:
                convention.add("same" if jg == jw else "mirror" if jg == jm else "neither")
            if name in KNOWN_JONES:
                ok(jg in (KNOWN_JONES[name], mirror(KNOWN_JONES[name])), f"{name}: Jones polynomial of the table")
            if idx == 0 and variant == 0:
                trefoil = (r, dict(tiles), cross, list(w), data, dict(before_tiles))
            if idx == 1 and variant == 0:
                fig8 = (r, dict(tiles), cross, list(w))
    ok(len(convention) == 1 and "neither" not in convention, f"one fixed convention for all words: {convention}")
    print("   board sizes r:", sizes)
    print("   mosaic of word w is the closure of w with positive letters as", "positive" if convention == {"same"} else
          "negative", "crossings (in the plane where DIRS run counterclockwise)")

    # ---- planted wrong variants on the recorded mosaics ----
    r, tiles, cross, w, data, unmerged = trefoil
    base = jones(traverse(tiles, construction_over(w, cross), {})[0])
    jo = jones(traverse(tiles, construction_over(w, cross, "over"), {})[0])
    ok(jo == base, "filler over D everywhere also gives the knot (the mirror of the argument); not a wrong variant")
    flip = construction_over(w, cross)
    flip[cross[0]][frozenset((0, 1))] ^= 1
    planted("one of D's crossings flipped still gives the trefoil", jones(traverse(tiles, flip, {})[0]) == base)
    r4, tiles4, cross4, w4 = fig8
    base4 = jones(traverse(tiles4, construction_over(w4, cross4), {})[0])
    rngv = random.Random(5)
    changed = 0
    for _ in range(12):
        ov = construction_over(w4, cross4)
        for h in cross4:
            ov[h][frozenset((0, 2))] = rngv.choice([0, 2])
            ov[h][frozenset((1, 2))] = rngv.choice([1, 2])
        changed += jones(traverse(tiles4, ov, {})[0]) != base4
    planted("random crossings at the filler never change the figure-eight mosaic's Jones polynomial", changed == 0)
    print(f"   random filler crossings changed the Jones polynomial of the 4_1 mosaic in {changed} of 12 trials")
    planted("the unmerged board of (c) is already one component", components(unmerged).count() == 1)
    t6 = dict(tiles)
    t6.update(boundary_tiles(r, 1, kind=1))
    planted("a boundary with Tile 6 at the four-point tiles passes as standard", mosaic_ok(r, t6))
    bad = dict(tiles)
    merges, _ = merge(r, bad, random.Random(3), legal_only=False)
    planted("re-pairing two arcs of the same component keeps one component",
            merges == 1 and components(bad).count() == 1)
    planted("the drawing with letters 6 apart passes Lemma B1 for s1^3", drawing_ok(2, [1, 1, 1], gap=6)[0])
    planted("a word whose closure has two components passes as a knot word", is_knot_word(2, [1, 1]))
    moved = dict(tiles)
    hx = cross[0]
    far = nb(nb(hx, 0), 0)
    moved[hx], moved[far] = moved[far], moved[hx]
    planted("a 3-crossing tile moved two steps leaves a suitably connected mosaic with the same crossing hexes",
            mosaic_ok(r, moved) and {h for h, a in moved.items() if frozenset(a) == DIAM} == set(cross))


def lemma_b1_many_words():
    """Lemma B1 on many words (drawing only): 300 random knot words on 2 to 6 strands with up to 14 letters, and the
    extreme cases (one letter; only the lowest or only the highest generators next to the others)."""
    rng = random.Random(2027)
    words = [(2, [1]), (2, [-1]), (3, [2, 1]), (3, [-1, -2]), (6, [1, 2, 3, 4, 5]), (6, [5, 4, 3, 2, 1]),
             (6, [-5, 4, -3, 2, -1, 5, 5]), (4, [3, 3, 3, 2, 1]), (4, [1, 1, 1, 2, 3])]
    while len(words) < 309:
        k = rng.randrange(2, 7)
        w = [rng.choice([1, -1]) * rng.randrange(1, k) for _ in range(rng.randrange(1, 15))]
        if is_knot_word(k, w):
            words.append((k, w))
    conv = set()
    bad = 0
    for k, w in words:
        good, data = drawing_ok(k, w)
        if not good:
            bad += 1
            continue
        path, arcs, on, cross = data
        passes_d = []
        for h, ein, eout in arcs:
            if len(on[h]) == 2:
                passes_d.append((h, ((ein % 3) == 1) == (w[cross.index(h)] > 0), true_vec(DIRS[eout])))
        jd = jones(passes_d)
        jw, jm = jones(braid_passes(k, w)), jones(braid_passes(k, [-x for x in w]))
        if jd not in (jw, jm):
            bad += 1
        elif jw != jm:
            conv.add("same" if jd == jw else "mirror")
        t = 9 * len(w) + 8 + 6 * (k - 1)
        if max(dist(h) for h in on) > t + 4 * k:
            bad += 1
    ok(bad == 0, f"B1: {len(words)} words: items 1, 2 hold and D has the Jones polynomial of the closed braid ({bad} bad)")
    ok(conv == {"same"}, f"B1: one fixed convention over all words: {conv}")


def lemma_b2_general():
    """Lemma B2 away from the construction: random boards with non-adjacent 3-crossing tiles anywhere in the interior,
    any N tiles, both ring patterns; and every board for r = 3, pattern P1."""
    rng = random.Random(99)
    nall = [sorted(t) for t in sorted(NTILES, key=sorted)]
    for trial in range(150):
        r = rng.randrange(3, 9)
        which = rng.randrange(1, 3)
        tiles = {}
        interior = [h for h in board(r) if dist(h) <= r - 2]
        rng.shuffle(interior)
        dens = rng.choice([0.05, 0.2, 0.5])
        for h in interior:
            if rng.random() < dens and not any(frozenset(tiles.get(nb(h, e), [])) == DIAM for e in range(6)):
                tiles[h] = sorted(DIAM)
            else:
                tiles[h] = list(rng.choice(nall))
        tiles.update(boundary_tiles(r, which))
        if not mosaic_ok(r, tiles):
            ok(False, f"B2 random board {trial}: not a mosaic")
            continue
        merges, before = merge(r, tiles, rng)
        ok(components(tiles).count() == 1 and merges == before - 1 and mosaic_ok(r, tiles),
           f"B2 random board {trial} (r={r}, P{which}): merged to one component")
    # all boards for r = 3, P1: if two or more components, a merge vertex exists
    r = 3
    interior = [h for h in board(r) if dist(h) <= 1]
    bnd = boundary_tiles(r, 1)
    base = UF()
    for h, arcs in bnd.items():
        for a, b in arcs:
            base.union(pt(h, a), pt(h, b))
    n_boards = n_multi = 0
    for mask in range(1 << 7):
        t3 = [interior[i] for i in range(7) if mask >> i & 1]
        if any(nb(a, e) in t3 for a in t3 for e in range(6)):
            continue
        rest = [h for h in interior if h not in t3]
        for choice in itertools.product(range(5), repeat=len(rest)):
            tiles = {h: sorted(DIAM) for h in t3}
            for h, c in zip(rest, choice):
                tiles[h] = nall[c]
            uf = UF()
            uf.p = dict(base.p)
            for h, arcs in tiles.items():
                for a, b in arcs:
                    uf.union(pt(h, a), pt(h, b))
            n_boards += 1
            if uf.count() > 1:
                n_multi += 1
                if not has_merge_vertex(r, tiles, uf):
                    ok(False, f"B2 r=3: no merge vertex on a board with several components: {tiles}")
    ok(n_boards == 216875, f"B2 r=3 P1: all {n_boards} boards with non-adjacent 3-crossing tiles")
    ok(n_multi > 0, f"B2 r=3 P1: {n_multi} boards with several components, each has a merge vertex")
    # without non-adjacency: the all-3-crossing interior has several components and no N tile at all
    for r in (3, 4, 5):
        tiles = {h: sorted(DIAM) for h in board(r) if dist(h) <= r - 2}
        tiles.update(boundary_tiles(r, 1))
        uf = components(tiles)
        planted(f"Lemma B2 without non-adjacent 3-crossing tiles (all-3-crossing interior, r={r})",
                uf.count() == 1 or has_merge_vertex(r, tiles, uf))


def corollary_r2():
    """The 2-mosaic with a 3-crossing centre: one curve; all 8 crossing patterns in both triangle orientations."""
    r = 2
    tiles = {(0, 0): sorted(DIAM)}
    tiles.update(boundary_tiles(r, 1))
    ok(mosaic_ok(r, tiles) and components(tiles).count() == 1, "r=2: one component, standard")
    ok(all(frozenset(a) in TILE2 for h, a in tiles.items() if h != (0, 0)), "r=2: six corner tiles with one corner arc")
    # One orientation of the small triangle gives the trefoil shadow, the other a curve with three kinks. So the
    # two cyclic patterns give the two trefoils in one orientation and unknots in the other; the six transitive
    # patterns give the unknot in both (there a Reidemeister III move changes the orientation).
    found = {}
    per = {}
    for eps in (1, -1):
        for a, b, c in itertools.product((0, 1), (0, 2), (1, 2)):
            over = {(0, 0): {frozenset((0, 1)): a, frozenset((0, 2)): b, frozenset((1, 2)): c}}
            j = jones(traverse(tiles, over, {(0, 0): eps})[0])
            key = "unknot" if j == {0: 1} else "trefoil+" if j == KNOWN_JONES["3_1"] else \
                "trefoil-" if j == mirror(KNOWN_JONES["3_1"]) else "other"
            found[key] = found.get(key, 0) + 1
            cyclic = (a, b, c) in ((0, 2, 1), (1, 0, 2))
            per.setdefault((eps, cyclic), set()).add(key)
    ok(set(found) == {"unknot", "trefoil+", "trefoil-"} and sum(found.values()) == 16,
       f"r=2: unknot or a trefoil only: {found}")
    ok(per[(1, False)] == {"unknot"} and per[(-1, False)] == {"unknot"}, "r=2: transitive patterns give the unknot in both orientations")
    ok(sorted(map(sorted, (per[(1, True)], per[(-1, True)]))) == [["trefoil+", "trefoil-"], ["unknot"]],
       f"r=2: the two cyclic patterns give both trefoils in one orientation, unknots in the other: {per}")
    planted("r=2: every crossing pattern gives a trefoil", "unknot" not in found)


def main():
    t0 = time.time()
    section_f()
    print(f"F done, checks so far {CHECKS}  ({time.time() - t0:.1f} s)")
    lemma_a1()
    print(f"A1 done, checks so far {CHECKS}  ({time.time() - t0:.1f} s)")
    lemma_a2_and_theorem_a()
    print(f"A2 done, checks so far {CHECKS}  ({time.time() - t0:.1f} s)")
    theorem_a_minima()
    print(f"Theorem A minima done, checks so far {CHECKS}  ({time.time() - t0:.1f} s)")
    corollary_r2()
    print(f"Corollary r=2 done, checks so far {CHECKS}  ({time.time() - t0:.1f} s)")
    section_b()
    print(f"B (construction) done, checks so far {CHECKS}  ({time.time() - t0:.1f} s)")
    lemma_b1_many_words()
    print(f"B1 (many words) done, checks so far {CHECKS}  ({time.time() - t0:.1f} s)")
    lemma_b2_general()
    print(f"B2 (general boards) done, checks so far {CHECKS}  ({time.time() - t0:.1f} s)")
    noticed = sum(1 for _, seen in PLANTED if seen)
    print(f"planted wrong variants noticed: {noticed} of {len(PLANTED)}")
    for name in sorted({n.split(", r=")[0].split(" r=")[0] for n, _ in PLANTED}):
        print("   -", name)
    print(f"checks: {CHECKS}, failures: {len(FAILS)}, time {time.time() - t0:.1f} s")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
