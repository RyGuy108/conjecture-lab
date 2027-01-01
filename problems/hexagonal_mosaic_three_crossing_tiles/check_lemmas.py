"""Test the numbered statements of PROOF.md on small cases computed from the definitions. Not a proof.

    uv run python problems/hexagonal_mosaic_three_crossing_tiles/check_lemmas.py               # about half a minute
    uv run python problems/hexagonal_mosaic_three_crossing_tiles/check_lemmas.py --self-test   # wrong variants must fail

Every object is built from the definitions of PROOF.md, section 0 (hexes, tiles as sets of arcs between edge
midpoints, suitably connected mosaics, components as connected sets of connection points), never from a formula of
PROOF.md. The knot invariants are computed from crossing data: the Alexander polynomial from the Alexander matrix of the
diagram and, for a braid word, from the reduced Burau representation. Nothing is imported from this folder.
"""

from __future__ import annotations

import itertools
import random
import sys

import sympy as sp

DIRS = [(1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1)]
DIAM = [(0, 3), (1, 4), (2, 5)]


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


# ---- definitions --------------------------------------------------------------------------------------------------


def dist(h):
    return max(abs(h[0]), abs(h[1]), abs(h[0] + h[1]))


def nb(h, i):
    return (h[0] + DIRS[i][0], h[1] + DIRS[i][1])


def pt(h, i):
    n = nb(h, i)
    return (h, n) if h < n else (n, h)


def hexes(r):
    R = r - 1
    return [(q, s) for q in range(-R, R + 1) for s in range(-R, R + 1) if dist((q, s)) <= R]


def cross(a, b):
    lo, hi = sorted(a)
    return (lo < b[0] < hi) != (lo < b[1] < hi)


def matchings(points):
    if not points:
        return [[]]
    out = []
    for j in range(1, len(points)):
        rest = points[1:j] + points[j + 1 :]
        out += [[tuple(sorted((points[0], points[j])))] + m for m in matchings(rest)]
    return out


def rotate(arcs, k):
    return tuple(sorted(tuple(sorted(((a + k) % 6, (b + k) % 6))) for a, b in arcs))


class UF:
    def __init__(self, parent=None):
        self.p = dict(parent or {})

    def f(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def u(self, a, b):
        self.p[self.f(a)] = self.f(b)


def components(tiles):
    uf = UF()
    for h, arcs in tiles.items():
        for a, b in arcs:
            uf.u(pt(h, a), pt(h, b))
    return uf, len({uf.f(x) for x in list(uf.p)})


def ring_edges(r):
    R = r - 1
    return sorted({pt(h, i) for h in hexes(r) if dist(h) == R for i in range(6) if dist(nb(h, i)) == R})


def sides(h, R):
    q, s = h
    return {n for n, v in (("q", q), ("-q", -q), ("s", s), ("-s", -s), ("qs", q + s), ("-qs", -(q + s))) if v == R}


def alternating(r, first):
    """Ring edges on the sides q = -R, s = -R, q + s = R (first = True) or on the other three sides."""
    R = r - 1
    want = {"-q", "-s", "qs"} if first else {"q", "s", "-qs"}
    return {e for e in ring_edges(r) if (sides(e[0], R) & sides(e[1], R)) & want}


def used_points(r, ring_used):
    R = r - 1
    return {h: [i for i in range(6) if dist(nb(h, i)) < R or pt(h, i) in ring_used] for h in hexes(r) if dist(h) == R}


TILE5, TILE6 = "two corner arcs", "diameter and cap"


def kind(m):
    if any(cross(a, b) for a, b in itertools.combinations(m, 2)):
        return "crossing"
    return TILE6 if any((b - a) % 6 == 3 for a, b in m) else TILE5


def closure(r, first, choose=TILE5):
    """A boundary for an interior using every point: each boundary tile's used points matched, four-point tiles by
    `choose`."""
    out = {}
    for h, p in used_points(r, alternating(r, first)).items():
        ms = [m for m in matchings(p) if len(p) == 2 or kind(m) == choose]
        need(len(ms) == 1, f"closure at {h}")
        out[h] = ms[0]
    return out


# ---- section 1: tiles ----------------------------------------------------------------------------------------------


def check_tiles(wrong=False):
    ms = matchings(list(range(6)))
    need(len(ms) == 15, "15 perfect matchings of 6 points")
    allcross = [m for m in ms if all(cross(a, b) for a, b in itertools.combinations(m, 2))]
    need(allcross == [DIAM], "F1: the only pairwise-crossing matching is the three diameters")
    free = {tuple(sorted(m)) for m in ms if not any(cross(a, b) for a, b in itertools.combinations(m, 2))}
    classes = {min(rotate(m, k) for k in range(6)) for m in free}
    sizes = sorted(len({rotate(c, k) for k in range(6)}) for c in classes)
    need(len(free) == 5 and (sizes == [5] if wrong else sizes == [2, 3]),
         "F1: 5 crossing-free matchings, in rotation classes of sizes 2 (N1) and 3 (N2)")
    # F2: the three matchings at a four-point boundary tile
    for r in (3, 4, 5, 6):
        for h, p in used_points(r, alternating(r, True)).items():
            if len(p) == 4:
                need(sorted(kind(m) for m in matchings(p)) == sorted(["crossing", TILE5, TILE6]), "F2")
    # every corner arc and every diameter lies in an N tile (used in step (c)); no other arc does
    for a in itertools.combinations(range(6), 2):
        need(any(a in m for m in free) == ((a[1] - a[0]) in (1, 3, 5)), "which arcs extend to an N tile")
    return free


# ---- section 2: Theorem A -------------------------------------------------------------------------------------------


def check_parity(wrong=False):
    """Lemma A1, by brute force over all sets of ring edges, r = 2, 3, 4."""
    for r in (2, 3, 4):
        R = r - 1
        ring = ring_edges(r)
        tiles = [h for h in hexes(r) if dist(h) == R]
        inner = {h: sum(1 for i in range(6) if dist(nb(h, i)) < R) for h in tiles}
        inc = {h: [k for k, e in enumerate(ring) if h in e] for h in tiles}
        sols = []
        for mask in range(1 << len(ring)):
            if all((inner[h] + sum(mask >> k & 1 for k in inc[h])) % 2 == 0 for h in tiles):
                sols.append({ring[k] for k in range(len(ring)) if mask >> k & 1})
        expect = [alternating(r, True), alternating(r, False)]
        if wrong:
            expect.append(set(ring))
        need(sorted(map(sorted, sols)) == sorted(map(sorted, expect)), f"Lemma A1 at r = {r}")


def s_lines(m, first, wrong=False):
    """The set S of PROOF.md, as (direction, value): dir 0 = line s = c, dir 1 = q + s = c, dir 2 = q = c."""
    sgn = 1 if first else -1
    top = 0 if wrong else -1
    out = set()
    for c in range(-m, m + 1):
        if sgn * c <= top:
            out |= {(0, c), (2, c)}
        if -sgn * c <= top:
            out.add((1, c))
    return out


def line_of(h, d):
    return (d, (h[1], h[0] + h[1], h[0])[d])


def check_fixed_cycles(wrong_count=False, wrong_s=False):
    """Lemma A2: the arcs fixed whatever the 4-point tiles hold form exactly floor((r-1)/2) closed curves, which run
    along the lines of S; each uses lines of depths d and m + 1 - d only."""
    for r in range(3, 13):
        m = r - 2
        for first in (True, False):
            tiles = {h: DIAM for h in hexes(r) if dist(h) < r - 1}
            four = set()
            for h, p in used_points(r, alternating(r, first)).items():
                if len(p) == 2:
                    tiles[h] = [tuple(p)]
                else:
                    four.add(h)
            uf, _ = components(tiles)
            groups = {}
            for h, arcs in tiles.items():
                for a, b in arcs:
                    groups.setdefault(uf.f(pt(h, a)), set()).add((h, (a, b)))
            open_roots = {uf.f(pt(h, i)) for h in four for i in used_points(r, alternating(r, first))[h]}
            closed = [g for root, g in groups.items() if root not in open_roots]
            want = 1 if wrong_count else (r - 1) // 2
            need(len(closed) == want, f"Lemma A2: {len(closed)} closed curves at r = {r}, not {want}")
            lines = set()
            for g in closed:
                ls = {line_of(h, (a % 3)) for h, (a, b) in g if dist(h) < r - 1}
                depths = {abs(v) for _, v in ls}
                need(len(depths) <= 2 and (len(depths) == 1 or sum(depths) == m + 1), "Lemma A2: depth classes")
                lines |= ls
            need(lines == s_lines(m, first, wrong_s), f"Lemma A2: the closed curves do not run along S at r = {r}")
            need(len(groups) > len(closed), "Theorem A: something besides S")


def least(r, settings, allow_tile6_as_standard=False):
    """Least number of components over every boundary completion, all interior tiles 3-crossing."""
    best = {}
    for first in (True, False):
        base = UF()
        for h in hexes(r):
            if dist(h) < r - 1:
                for a, b in DIAM:
                    base.u(pt(h, a), pt(h, b))
        four = []
        for h, p in used_points(r, alternating(r, first)).items():
            if len(p) == 2:
                base.u(pt(h, p[0]), pt(h, p[1]))
            else:
                four.append((h, {kind(mm): mm for mm in matchings(p)}))
        for name, kinds in settings.items():
            for combo in itertools.product(*[[o[k] for k in kinds] for _, o in four]):
                uf = UF(base.p)
                for (h, _), mm in zip(four, combo):
                    for a, b in mm:
                        uf.u(pt(h, a), pt(h, b))
                c = len({uf.f(x) for x in list(uf.p)})
                best[name] = min(best.get(name, c), c)
    return best


def check_theorem_a(wrong_bound=False, wrong_tile5=False):
    std = [TILE6] if wrong_tile5 else [TILE5]
    for r in (3, 4, 5):
        b = least(r, {"standard": std, "semi": [TILE5, TILE6], "any": [TILE5, TILE6, "crossing"]})
        need(b["standard"] == r - 1, f"Lemma 4.3 of the source (standard count r - 1) at r = {r}")
        need(b["semi"] == (r + 1) // 2, f"Lemma 4.3 (semi-enhanced ceil(r/2)) at r = {r}")
        bound = r - 1 if wrong_bound else (r + 1) // 2
        need(b["any"] >= bound, f"Theorem A: {b['any']} components at r = {r}, bound {bound}")
    rng = random.Random(5)
    for r in (6, 7, 8):  # random completions, crossings allowed
        for _ in range(60):
            first = rng.random() < 0.5
            tiles = {h: DIAM for h in hexes(r) if dist(h) < r - 1}
            for h, p in used_points(r, alternating(r, first)).items():
                tiles[h] = rng.choice(matchings(p))
            c = components(tiles)[1]
            need(c >= (r + 1) // 2, f"Theorem A: {c} components at r = {r}")


# ---- section 3: Theorem B -------------------------------------------------------------------------------------------


def n_tile_arcs_linked(free):
    """Step (d)1: in a crossing-free three-arc tile, the arcs, joined when they meet consecutive edges at a vertex, form
    one connected set."""
    for m in free:
        arcs = list(m)
        uf = UF()
        for v in range(6):
            a = next(x for x in arcs if v in x)
            b = next(x for x in arcs if (v + 1) % 6 in x)
            uf.u(a, b)
        need(len({uf.f(a) for a in arcs}) == 1, "step (d)1")


def repair(arcs, v):
    a = next(x for x in arcs if v in x)
    b = next(x for x in arcs if (v + 1) % 6 in x)
    if a == b:
        return None
    p = sorted(set(a) | set(b))
    options = [((p[0], p[1]), (p[2], p[3])), ((p[0], p[3]), (p[1], p[2]))]
    new = next(o for o in options if set(o) != {a, b})
    return a, b, tuple(sorted([x for x in arcs if x not in (a, b)] + list(new)))


def check_repairing(free):
    """Step (d): re-pairing the two arcs at a vertex of an N tile gives an N tile."""
    for m in free:
        for v in range(6):
            got = repair(list(m), v)
            if got:
                need(got[2] in free, "re-pairing leaves the tiles N1, N2")


def two_consecutive_inner_vertices(r):
    """Step (d)2: every interior hex has two consecutive vertices whose other two hexes are both interior."""
    R = r - 1
    for h in hexes(r):
        if dist(h) >= R:
            continue
        good = [dist(nb(h, v)) < R and dist(nb(h, (v + 1) % 6)) < R for v in range(6)]
        need(any(good[v] and good[(v + 1) % 6] for v in range(6)), f"step (d)2 at {h}, r = {r}")


def check_merging(free, wrong=False):
    """Lemma B2: if the 3-crossing tiles are pairwise non-adjacent and the mosaic has two or more components, some
    N tile has two consecutive arcs on different components, and re-pairing them lowers the count by one."""
    rng = random.Random(11)
    free = sorted(free)
    for r in range(3, 11):
        two_consecutive_inner_vertices(r)
    boards = 0
    for trial in range(120):
        r = rng.randrange(3, 9)
        R = r - 1
        inner = [h for h in hexes(r) if dist(h) < R]
        t3 = set(inner) if (wrong and trial % 4 == 0) else set()
        if not t3:
            for h in rng.sample(inner, len(inner)):
                if rng.random() < 0.4 and not any(nb(h, i) in t3 for i in range(6)):
                    t3.add(h)
        tiles = {h: (DIAM if h in t3 else rng.choice(free)) for h in inner}
        tiles.update(closure(r, rng.random() < 0.5))
        for h, p in tiles.items():  # suitably connected
            for a, b in p:
                for e in (a, b):
                    need(any((e + 3) % 6 in x for x in tiles[nb(h, e)]), "suitably connected")
        uf, c = components(tiles)
        if c < 2:
            continue
        boards += 1
        found = None
        for h in inner:
            if h in t3:
                continue
            for v in range(6):
                got = repair(list(tiles[h]), v)
                if got and uf.f(pt(h, got[0][0])) != uf.f(pt(h, got[1][0])):
                    found = (h, got[2])
                    break
            if found:
                break
        need(found is not None, f"Lemma B2: no merge on a board with {c} components, r = {r}")
        tiles[found[0]] = list(found[1])
        need(components(tiles)[1] == c - 1, "Lemma B2: a merge lowers the count by one")
    need(boards >= 40, "too few boards with two or more components were tried")
    # step (d)4: every standard boundary arc has an interior point
    for r in range(3, 8):
        for first in (True, False):
            for h, arcs in closure(r, first).items():
                need(all(any(dist(nb(h, e)) < r - 1 for e in a) for a in arcs), "step (d)4")


# ---- the drawing and the knot invariants -------------------------------------------------------------------------


def turtle(k, word, gap=9):
    """PROOF.md, step (b), followed literally: returns the closed list of hexes (crossing hexes twice)."""
    n = len(word)
    t = [gap * n + 8 + 6 * (k - 1 - j) for j in range(k)]
    X = [-4 * j for j in range(k)]
    x0 = X[k - 1] - t[k - 1] + 6
    up = {(x0 + gap * g + 3, 2 * (abs(w) - 1)): g for g, w in enumerate(word)}
    down = {(x0 + gap * g + 5, 2 * (abs(w) - 1) + 2): g for g, w in enumerate(word)}
    path, h = [], (X[0] - t[0], 0)
    start = h
    while True:
        path.append(h)
        need(len(path) < 10**6, "drawing does not close")
        q, s = h
        if h in up:  # strand A: 3 steps at 120 degrees, 7 east, 1 at 240 degrees
            for d in [4, 4, 4, 0, 0, 0, 0, 0, 0, 0, 2]:
                h = nb(h, d)
                path.append(h)
        elif h in down:  # strand B: 2 steps at 240 degrees
            for d in (2, 2):
                h = nb(h, d)
                path.append(h)
        elif s % 2 == 0 and q == X[s // 2]:  # round triangle s // 2 back to its lower left corner
            j = s // 2
            for d in [4] * t[j] + [2] * t[j]:
                h = nb(h, d)
                path.append(h)
            if h == start:
                path.pop()
                return path
        h = nb(h, 0)


def arcs_of(path):
    out = {}
    for i, h in enumerate(path):
        a = next(d for d in range(6) if nb(h, d) == path[i - 1])
        b = next(d for d in range(6) if nb(h, d) == path[(i + 1) % len(path)])
        need((b - a) % 6 in (1, 3, 5), "a turn of more than 120 degrees")
        out.setdefault(h, []).append((a, b))
    return out


def alexander(passes):
    """passes: (crossing id, is over, direction) along one traversal. Alexander matrix, t symbolic."""
    t = sp.symbols("t")
    ids = {}
    for pos, (c, over, v) in enumerate(passes):
        ids.setdefault(c, []).append((pos, over, v))
    n = len(ids)
    unders = [pos for pos, (_, o, _) in enumerate(passes) if not o]
    M = sp.zeros(n, n)
    for row, pair in enumerate(ids.values()):
        (po, _, vo), (pu, _, vu) = sorted(pair, key=lambda x: not x[1])
        k_ = sum(u < po for u in unders) % n
        i_ = sum(u < pu for u in unders) % n
        j_ = (i_ + 1) % n
        if vo[0] * vu[1] - vo[1] * vu[0] > 0:
            M[row, k_] += 1 - t; M[row, i_] += t; M[row, j_] -= 1
        else:
            M[row, k_] += 1 - t; M[row, j_] += t; M[row, i_] -= 1
    return norm(M[1:, 1:].det(method="berkowitz"))


def norm(expr):
    t = sp.symbols("t")
    c = [int(x) for x in sp.Poly(sp.expand(expr), t).all_coeffs()[::-1]]
    while c and c[0] == 0:
        c.pop(0)
    return [-x for x in c] if c and c[0] < 0 else c


def burau(k, word):
    t = sp.symbols("t")
    n = k - 1
    M = sp.eye(n)
    for w in word:
        i = abs(w)
        G = sp.eye(n)
        if n == 1:
            G[0, 0] = -t
        else:
            G[i - 1, i - 1] = -t
            if i > 1:
                G[i - 1, i - 2] = t
            if i < n:
                G[i - 1, i] = 1
        M = M * (G if w > 0 else G.inv())
    d = sp.cancel((sp.eye(n) - M).det() * t ** (3 * len(word)) / sum(t**e for e in range(k)))
    return norm(d)


def is_knot_word(k, word):
    perm = list(range(k))
    for w in word:
        i = abs(w) - 1
        perm[i], perm[i + 1] = perm[i + 1], perm[i]
    seen, x = {0}, perm[0]
    while x != 0:
        seen.add(x)
        x = perm[x]
    return len(seen) == k


def d_passes(path, word, crossings):
    passes = []
    for i, h in enumerate(path):
        if h in crossings:
            a = next(d for d in range(6) if nb(h, d) == path[i - 1])
            b = next(d for d in range(6) if nb(h, d) == path[(i + 1) % len(path)])
            g = crossings[h]
            passes.append((h, (a % 3 == 1) == (word[g] > 0), DIRS[b]))
    return passes


def check_drawing(gap=9, words=None):
    """Lemma B1 on random braid words whose closures are knots."""
    rng = random.Random(2)
    if words is None:
        words = []
        while len(words) < 25:
            k = rng.randrange(2, 5)
            w = [rng.choice([1, -1]) * rng.randrange(1, k) for _ in range(rng.randrange(1, 7))]
            if is_knot_word(k, w):
                words.append((k, w))
    for k, w in words:
        path = turtle(k, w, gap)
        arcs = arcs_of(path)
        doubles = {h for h, a in arcs.items() if len(a) > 1}
        need(len(doubles) == len(w), f"Lemma B1: {len(doubles)} double hexes for {w}")
        for h in doubles:
            pair = [tuple(sorted(x)) for x in arcs[h]]
            need(len(pair) == 2 and all((b - a) == 3 for a, b in pair) and cross(*pair), "Lemma B1: crossing hex")
        need(not any(nb(h, i) in doubles for h in doubles for i in range(6)), "Lemma B1: adjacent crossings")
        n = len(w)
        x0 = -4 * (k - 1) - (gap * n + 8) + 6
        crossings = {(x0 + gap * g + 1, 2 * (abs(v) - 1) + 2): g for g, v in enumerate(w)}
        need(set(crossings) == doubles, "Lemma B1: the crossing hex of letter g")
        need(alexander(d_passes(path, w, crossings)) == burau(k, w), f"Lemma B1: D is not the closure of {w}")


def construct(k, w, free, rng, crossing_rule):
    """Steps (c)-(e) on a short word, with a random merge order; returns the Alexander polynomial of the result."""
    path = turtle(k, w)
    arcs = arcs_of(path)
    n = len(w)
    x0 = -4 * (k - 1) - (9 * n + 8) + 6
    crossings = {(x0 + 9 * g + 1, 2 * (abs(v) - 1) + 2): g for g, v in enumerate(w)}
    m = max(dist(h) for h in arcs) + 1  # interior radius; crossings may reach the penultimate corona's inside
    r = m + 2
    tiles = {}
    for h in hexes(r):
        if dist(h) > m:
            continue
        if h in crossings:
            tiles[h] = list(DIAM)
        else:
            have = [tuple(sorted(a)) for a in arcs.get(h, [])]
            tiles[h] = list(rng.choice([f for f in sorted(free) if all(a in f for a in have)]))
    tiles.update(closure(r, rng.random() < 0.5))
    uf, c = components(tiles)
    order = [h for h in tiles if dist(h) <= m and h not in crossings]
    while c > 1:
        rng.shuffle(order)
        for h in order:
            for v in rng.sample(range(6), 6):
                got = repair(tiles[h], v)
                if got and uf.f(pt(h, got[0][0])) != uf.f(pt(h, got[1][0])):
                    uf.u(pt(h, got[0][0]), pt(h, got[1][0]))
                    tiles[h] = list(got[2])
                    c -= 1
    need(components(tiles)[1] == 1, "one component after merging")
    # traverse; at a crossing tile decide each of its three crossings
    D_diams = {h: {1: "A", 0: "B"} for h in crossings}
    h0 = path[0]
    e0 = next(d for d in range(6) if nb(h0, d) == path[-1])
    h, e = h0, e0
    passes = []
    while True:
        a = next(x for x in tiles[h] if e in x)
        f = a[1] if a[0] == e else a[0]
        if h in crossings:
            d = e % 3
            for d2 in sorted((x for x in range(3) if x != d), key=lambda x: meet(e, x)):
                passes.append(((h, frozenset((d, d2))), crossing_rule(h, d, d2, w[crossings[h]]), DIRS[f]))
        h, e = nb(h, f), (f + 3) % 6
        if (h, e) == (h0, e0):
            break
    return alexander(passes)


def meet(entry, other):
    """How far along the diameter entered at edge `entry` it meets diameter `other`, when the three diameters are
    moved off the centre by 1/20 of the normals (1,-2), (1,1), (-2,1) (axial coordinates doubled, so that the midpoint of
    edge i is DIRS[i]; an affine map keeps the order of points on a line)."""
    from fractions import Fraction

    normals = [(1, -2), (1, 1), (-2, 1)]
    e = Fraction(1, 20)
    p = (DIRS[entry][0] + e * normals[entry % 3][0], DIRS[entry][1] + e * normals[entry % 3][1])
    u = (-2 * DIRS[entry][0], -2 * DIRS[entry][1])
    q = (DIRS[other][0] + e * normals[other][0], DIRS[other][1] + e * normals[other][1])
    v = (-2 * DIRS[other][0], -2 * DIRS[other][1])
    det = -u[0] * v[1] + v[0] * u[1]
    lam = Fraction(-(q[0] - p[0]) * v[1] + v[0] * (q[1] - p[1]), det)
    need(0 < lam < 1, "crossing inside the tile")
    return lam


def filler_under(h, d, d2, letter):
    """D's two diameters (1 = strand A, 0 = strand B) cross as the letter says; the filler diameter 2 is under both."""
    if {d, d2} == {0, 1}:
        return d == (1 if letter > 0 else 0)
    return d != 2


def check_subcurve(free, wrong=False):
    """Step (e): with the filler strands under D, the one-component result carries the braid closure's knot
    (Alexander polynomial), for several random merge orders."""
    rng = random.Random(9)
    words = [(2, [1, 1, 1]), (3, [1, -2, 1, -2])]
    for k, w in words:
        for _ in range(2):
            if wrong:
                rule_rng = random.Random(rng.random())
                choice = {}

                def rule(h, d, d2, letter):
                    key = (h, frozenset((d, d2)))
                    choice.setdefault(key, rule_rng.choice([d, d2]))
                    return choice[key] == d
            else:
                rule = filler_under
            need(construct(k, w, free, rng, rule) == burau(k, w), f"step (e) for {w}")


# ---- driver --------------------------------------------------------------------------------------------------------


def run_all():
    free = check_tiles()
    check_parity()
    check_fixed_cycles()
    check_theorem_a()
    n_tile_arcs_linked(free)
    check_repairing(free)
    check_merging(free)
    check_drawing()
    check_subcurve(free)


WRONG = {
    "F1 with one rotation class of crossing-free tiles": lambda: check_tiles(wrong=True),
    "Lemma A1 also allowing every ring edge used": lambda: check_parity(wrong=True),
    "Lemma A2 with one closed curve": lambda: check_fixed_cycles(wrong_count=True),
    "Lemma A2 with the line s = 0 in S": lambda: check_fixed_cycles(wrong_s=True),
    "Theorem A with the bound r - 1 in every setting": lambda: check_theorem_a(wrong_bound=True),
    "Tile 5 taken to be the diameter-and-cap tile": lambda: check_theorem_a(wrong_tile5=True),
    "Lemma B2 without pairwise non-adjacent 3-crossing tiles": lambda: check_merging(check_tiles(), wrong=True),
    "Lemma B1 with letters 6 apart": lambda: check_drawing(gap=6, words=[(3, [1, 2, 1, 2]), (2, [1, 1, 1])]),
    "step (e) with random crossings at the filler": lambda: check_subcurve(check_tiles(), wrong=True),
}


def main(argv):
    if argv == ["--self-test"]:
        bad = 0
        for name, test in WRONG.items():
            try:
                test()
            except Wrong as exc:
                print(f"noticed: {name} ({exc})")
                continue
            print(f"NOT NOTICED: {name}")
            bad += 1
        return 1 if bad else 0
    if argv:
        print(__doc__)
        return 2
    try:
        run_all()
    except Wrong as exc:
        print(f"FAILED: {exc}")
        return 1
    print("all statements hold on the cases tried")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
