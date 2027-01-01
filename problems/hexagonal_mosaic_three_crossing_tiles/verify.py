"""Independently re-check the recorded hexagonal knot mosaics and the recorded minima of Theorem A, from the definitions.

Run from the repo root:
    uv run python problems/hexagonal_mosaic_three_crossing_tiles/verify.py          # result.json
    uv run python problems/hexagonal_mosaic_three_crossing_tiles/verify.py PATH     # another record, e.g. a control

Definitions (Howards, Li, Liu, "Bounding crossing number in rectangular and hexagonal knot mosaics", arXiv:2410.19570,
pp. 1-4). A hex is (q, s) in axial coordinates with dist(q, s) = max(|q|, |s|, |q + s|); edge i of a hex is the edge it
shares with the hex in direction DIRS[i], and its connection point is the midpoint of that edge. A hexagonal r-mosaic
is the set of hexes with dist <= r - 1; the boundary tiles are those with dist = r - 1, the others are interior tiles.
A tile is a set of arcs between connection points of its own edges; the mosaic is suitably connected when every
connection point used by a tile is used by the tile across that edge. The 3-crossing tiles carry the three diameters
(0,3), (1,4), (2,5), each pair crossing once; the crossing-free three-arc tiles carry three pairwise non-crossing arcs
on all six points. A standard boundary tile (Tiles 1-5 of the source) has no crossing; here, as in PROOF.md, section 1,
every arc of a standard boundary tile joins two adjacent edges.

For each recorded knot this script
  1. draws the closure D of the braid word with its own code (corner points joined by straight lattice runs) and checks
     that D is a closed lattice curve whose only double hexes are the |w| crossing hexes, each crossed by two diameters;
  2. reads the recorded mosaic and checks that it is a suitably connected standard hexagonal r-mosaic whose interior
     tiles are 3-crossing tiles or crossing-free three-arc tiles only, whose 3-crossing tiles are exactly the crossing
     hexes of D, and whose link has exactly one component;
  3. computes the Alexander polynomial and the determinant of that one-component diagram from its crossings (Alexander
     matrix and colouring matrix), and the Alexander polynomial of the closed braid from the reduced Burau
     representation, and requires both to equal the record (and the knot table entry for its name).
For Theorem A it finds, for r = 3, 4, 5, every way of choosing the used ring edges that gives every boundary tile an
even number of used points, tries every perfect matching on every boundary tile, and records the least number of
components (standard: no crossing, adjacent-edge arcs only; semi-enhanced: no crossing; any boundary: everything).
Only integers and fractions are used. Nothing is imported from this folder.
"""

from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
DIRS = [(1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1)]
DIAMETERS = [(0, 3), (1, 4), (2, 5)]
GAP = 9
MOST_R = 200
TABLE = {  # normalised Alexander polynomials, lowest power first (standard knot tables)
    "3_1": [1, -1, 1],
    "4_1": [1, -3, 1],
    "5_1": [1, -1, 1, -1, 1],
    "5_2": [2, -3, 2],
    "6_3": [1, -3, 5, -3, 1],
    "7_7": [1, -5, 9, -5, 1],
}
MINIMA_QUANTITY = (
    "m(r), the least number of components of a suitably connected hexagonal r-mosaic whose interior tiles are all "
    "3-crossing tiles (boundary tiles unrestricted)"
)


class Refused(Exception):
    """The record does not hold what it says."""


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Refused(message)


def no_repeats(pairs):
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def no_float(text):
    raise Refused(f"a float in the record: {text}")


def whole(x) -> bool:
    return type(x) is int


def keys(obj, names, where):
    need(type(obj) is dict and set(obj) == set(names), f"{where}: keys must be exactly {sorted(names)}")


# ---- geometry ------------------------------------------------------------------------------------------------------


def dist(h):
    return max(abs(h[0]), abs(h[1]), abs(h[0] + h[1]))


def step(h, i):
    return (h[0] + DIRS[i][0], h[1] + DIRS[i][1])


def edge_point(h, i):
    other = step(h, i)
    return min(h, other), max(h, other)


def board(r):
    R = r - 1
    return [(q, s) for s in range(-R, R + 1) for q in range(-R, R + 1) if dist((q, s)) <= R]


def chords_cross(a, b) -> bool:
    lo, hi = min(a), max(a)
    return (lo < b[0] < hi) != (lo < b[1] < hi)


def adjacent_edges(a) -> bool:
    return (a[1] - a[0]) % 6 in (1, 5)


class Sets:
    def __init__(self):
        self.up = {}

    def top(self, x):
        self.up.setdefault(x, x)
        while self.up[x] != x:
            self.up[x] = self.up[self.up[x]]
            x = self.up[x]
        return x

    def join(self, a, b):
        self.up[self.top(a)] = self.top(b)

    def count(self):
        return len({self.top(x) for x in list(self.up)})


# ---- Laurent polynomials as {exponent: coefficient} ---------------------------------------------------------------


def padd(a, b):
    out = dict(a)
    for e, c in b.items():
        out[e] = out.get(e, 0) + c
    return {e: c for e, c in out.items() if c}


def pmul(a, b):
    out = {}
    for e1, c1 in a.items():
        for e2, c2 in b.items():
            out[e1 + e2] = out.get(e1 + e2, 0) + c1 * c2
    return {e: c for e, c in out.items() if c}


def pneg(a):
    return {e: -c for e, c in a.items()}


def normalised(p):
    """Coefficients from the lowest power up, lowest coefficient positive."""
    need(bool(p), "a zero polynomial where an Alexander polynomial was expected")
    lo, hi = min(p), max(p)
    coeffs = [p.get(e, 0) for e in range(lo, hi + 1)]
    return [-c for c in coeffs] if coeffs[0] < 0 else coeffs


def pdiv_exact(num, den):
    """num / den for Laurent polynomials, refused unless exact."""
    shift_n, shift_d = min(num), min(den)
    a = [num.get(e, 0) for e in range(shift_n, max(num) + 1)]
    b = [den.get(e, 0) for e in range(shift_d, max(den) + 1)]
    q = [0] * max(len(a) - len(b) + 1, 1)
    for i in range(len(a) - len(b), -1, -1):
        c, rem = divmod(a[i + len(b) - 1], b[-1])
        need(rem == 0, "Burau determinant not divisible by 1 + t + ... + t^(k-1)")
        q[i] = c
        for j, bj in enumerate(b):
            a[i + j] -= c * bj
    need(not any(a), "Burau determinant not divisible by 1 + t + ... + t^(k-1)")
    return {e + shift_n - shift_d: c for e, c in enumerate(q) if c}


def det_poly(matrix):
    """Determinant of a square matrix of Laurent polynomials by expansion along the first row (k - 1 <= 3 here)."""
    n = len(matrix)
    if n == 1:
        return matrix[0][0]
    total = {}
    for j in range(n):
        minor = [row[:j] + row[j + 1 :] for row in matrix[1:]]
        term = pmul(matrix[0][j], det_poly(minor))
        total = padd(total, term if j % 2 == 0 else pneg(term))
    return total


def mat_mul(a, b):
    n = len(a)
    out = [[{} for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                out[i][j] = padd(out[i][j], pmul(a[i][k], b[k][j]))
    return out


def burau(k, word):
    """Alexander polynomial of the closure of the braid word: det(I - reduced Burau) / (1 + t + ... + t^(k-1))."""
    size = k - 1
    one, t, tinv = {0: 1}, {1: 1}, {-1: 1}

    def identity():
        return [[dict(one) if i == j else {} for j in range(size)] for i in range(size)]

    def generator(i):  # reduced Burau matrix of sigma_i and of its inverse
        g, h = identity(), identity()
        r = i - 1
        if size == 1:
            g[0][0], h[0][0] = pneg(t), pneg(tinv)
        elif i == 1:
            g[0][0], g[0][1] = pneg(t), one
            h[0][0], h[0][1] = pneg(tinv), tinv
        elif i == k - 1:
            g[r][r - 1], g[r][r] = t, pneg(t)
            h[r][r - 1], h[r][r] = one, pneg(tinv)
        else:
            g[r][r - 1], g[r][r], g[r][r + 1] = t, pneg(t), one
            h[r][r - 1], h[r][r], h[r][r + 1] = one, pneg(tinv), tinv
        need(mat_mul(g, h) == identity(), "internal: a Burau inverse is wrong")
        return g, h

    m = identity()
    for gen in word:
        g, h = generator(abs(gen))
        m = mat_mul(m, g if gen > 0 else h)
    i_minus = [[padd(identity()[i][j], pneg(m[i][j])) for j in range(size)] for i in range(size)]
    return normalised(pdiv_exact(det_poly(i_minus), {e: 1 for e in range(k)}))


# ---- invariants of a diagram given as a sequence of crossing passes ---------------------------------------------------


def det_fraction(rows):
    a = [[Fraction(x) for x in row] for row in rows]
    n, det = len(a), Fraction(1)
    for c in range(n):
        p = next((i for i in range(c, n) if a[i][c] != 0), None)
        if p is None:
            return Fraction(0)
        if p != c:
            a[c], a[p] = a[p], a[c]
            det = -det
        det *= a[c][c]
        for i in range(c + 1, n):
            f = Fraction(a[i][c], a[c][c])
            if f:
                a[i] = [x - f * y for x, y in zip(a[i], a[c])]
    return det


def invariants(passes):
    """passes: the crossing passes in the order of one traversal of a one-component diagram, each
    (crossing id, over?, direction vector). Returns (normalised Alexander polynomial, determinant)."""
    ids = {}
    for pos, (cid, over, vec) in enumerate(passes):
        ids.setdefault(cid, []).append((pos, over, vec))
    n = len(ids)
    need(all(len(v) == 2 and v[0][1] != v[1][1] for v in ids.values()), "a crossing is not passed once over, once under")
    under_positions = sorted(pos for pos, (_, over, _) in enumerate(passes) if not over)
    rows = []  # each row: list of (column, (constant, coefficient of t))
    colour = []
    for cid, pair in ids.items():
        (po, _, vo), (pu, _, vu) = pair if pair[0][1] else pair[::-1]
        before = sum(1 for u in under_positions if u < pu)
        k_ = sum(1 for u in under_positions if u < po) % n
        i_ = before % n
        j_ = (before + 1) % n
        sign = vo[0] * vu[1] - vo[1] * vu[0]
        need(sign != 0, "parallel strands at a crossing")
        row = [[0, 0] for _ in range(n)]
        row[k_][0] += 1
        row[k_][1] -= 1
        a_, b_ = (i_, j_) if sign > 0 else (j_, i_)
        row[a_][1] += 1
        row[b_][0] -= 1
        rows.append(row)
        c = [0] * n
        c[k_] += 2
        c[i_] -= 1
        c[j_] -= 1
        colour.append(c)
    # Alexander: the (n-1) minor is a polynomial of degree < n in t; evaluate at t = 0..n-1 and interpolate.
    values = []
    for t in range(n):
        values.append(det_fraction([[e[0] + e[1] * t for e in row[1:]] for row in rows[1:]]))
    coeffs = [Fraction(0)] * n
    for i in range(n):  # Lagrange interpolation with exact fractions
        basis = [Fraction(1)]
        denom = Fraction(1)
        for j in range(n):
            if j != i:
                basis = [Fraction(0)] + basis
                for e in range(len(basis) - 1):
                    basis[e] -= j * basis[e + 1]
                denom *= i - j
        for e in range(len(basis)):
            coeffs[e] += Fraction(values[i] * basis[e], denom)
    need(all(c.denominator == 1 for c in coeffs), "internal: interpolation gave a non-integer")
    alex = normalised({e: int(c) for e, c in enumerate(coeffs) if c})
    det = abs(det_fraction([c[1:] for c in colour[1:]]))
    need(det.denominator == 1, "internal: non-integer determinant")
    return alex, int(det)


# ---- 1. the drawing of the closed braid -----------------------------------------------------------------------------


def corners(k, word):
    """Corner points of D in order, starting at the lower left corner of the outer triangle."""
    n = len(word)
    side = [GAP * n + 8 + 6 * (k - 1 - j) for j in range(k)]
    right = [-4 * j for j in range(k)]
    x0 = right[k - 1] - side[k - 1] + 6
    stops = {}  # line -> list of (q, what)
    for g, gen in enumerate(word):
        i = abs(gen) - 1
        x = x0 + GAP * g + 3
        stops.setdefault(2 * i, []).append((x, "up", g))
        stops.setdefault(2 * i + 2, []).append((x + 2, "down", g))
    for j in range(k):
        stops.setdefault(2 * j, []).append((right[j], "return", j))
    start = (right[0] - side[0], 0)
    out = [start]
    q, line = start
    for _ in range(4 * n + 4 * k + 8):
        nxt = min((x for x in stops.get(line, []) if x[0] > q), default=None)
        need(nxt is not None, "internal: the drawing runs off its line")
        x, what, j = nxt
        if what == "return":
            out += [(x, line), (x - side[j], line + side[j]), (x - side[j], line)]
            q = x - side[j]
        elif what == "up":
            out += [(x, line), (x - 3, line + 3), (x + 4, line + 3), (x + 4, line + 2)]
            q, line = x + 4, line + 2
        else:
            out += [(x, line), (x, line - 2)]
            q, line = x, line - 2
        if (q, line) == start:
            return out[:-1]
    raise Refused("the drawing of the braid closure does not close up")


def drawn_curve(k, word):
    """The hexes of D in order (crossing hexes twice) and the crossing hex of each letter."""
    pts = corners(k, word)
    hexes = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        dq, ds = b[0] - a[0], b[1] - a[1]
        need(dq == 0 or ds == 0 or dq + ds == 0, "internal: two corners not on one lattice line")
        length = max(abs(dq), abs(ds))
        hexes += [(a[0] + dq * u // length, a[1] + ds * u // length) for u in range(length)]
    n = len(word)
    side = GAP * n + 8
    x0 = -4 * (k - 1) - side + 6
    letters = [(x0 + GAP * g + 3 - 2, 2 * (abs(gen) - 1) + 2) for g, gen in enumerate(word)]
    return hexes, letters


def arcs_along(hexes):
    arcs = []
    for idx, h in enumerate(hexes):
        prev, nxt = hexes[idx - 1], hexes[(idx + 1) % len(hexes)]
        e_in = next((i for i in range(6) if step(h, i) == prev), None)
        e_out = next((i for i in range(6) if step(h, i) == nxt), None)
        need(e_in is not None and e_out is not None and e_in != e_out, "the drawing is not a lattice curve")
        arcs.append((h, e_in, e_out))
    return arcs


def check_drawing(k, word):
    need(whole(k) and 2 <= k <= 6, "strands must be an integer from 2 to 6")
    need(type(word) is list and 1 <= len(word) <= 12, "word must be a list of 1 to 12 letters")
    need(all(whole(g) and 1 <= abs(g) <= k - 1 for g in word), "a letter is not a generator of the braid group")
    hexes, letters = drawn_curve(k, word)
    arcs = arcs_along(hexes)
    on = {}
    for h, a, b in arcs:
        need((b - a) % 6 in (1, 3, 5), "the drawing turns by more than 120 degrees")
        on.setdefault(h, []).append(tuple(sorted((a, b))))
    doubles = {h for h, a in on.items() if len(a) > 1}
    need(doubles == set(letters) and len(doubles) == len(word), "the drawing's double hexes are not its letters")
    for h in doubles:
        need(sorted(on[h]) == [(0, 3), (1, 4)], "a crossing hex of the drawing is not two crossing diameters")
    need(not any(step(h, i) in doubles for h in doubles for i in range(6)), "two crossing hexes are adjacent")
    # D alone: at letter g strand A runs on (1, 4), strand B on (0, 3); A is over when the letter is positive.
    sign_of = {letters[g]: word[g] for g in range(len(word))}
    passes = []
    for h, a, b in arcs:
        if h in doubles:
            d = a % 3
            over = (d == 1) == (sign_of[h] > 0)
            passes.append((h, over, DIRS[b]))
    return set(letters), sign_of, invariants(passes), max(dist(h) for h in on)


# ---- 2. the recorded mosaic -------------------------------------------------------------------------------------------


def parse_tiles(rec, r):
    R = r - 1
    legend, rows = rec["legend"], rec["rows"]
    need(type(legend) is dict and 1 <= len(legend) <= 60, "legend must be an object")
    arcsets = {}
    for ch, arcs in legend.items():
        need(len(ch) == 1 and ch != "X", "legend keys are single characters other than X")
        need(type(arcs) is list and all(type(a) is list and len(a) == 2 for a in arcs), f"legend {ch}: arcs are pairs")
        need(all(whole(x) and 0 <= x <= 5 for a in arcs for x in a), f"legend {ch}: edges are 0..5")
        flat = [x for a in arcs for x in a]
        need(len(flat) == len(set(flat)), f"legend {ch}: an edge is used twice")
        arcsets[ch] = [tuple(sorted(a)) for a in arcs]
        need(sorted(arcsets[ch]) != DIAMETERS, f"legend {ch}: the 3-crossing tile must be written X")
    arcsets["X"] = list(DIAMETERS)
    need(type(rows) is list and len(rows) == 2 * R + 1, "rows: one string for each s from -R to R")
    tiles = {}
    for idx, s in enumerate(range(-R, R + 1)):
        row = rows[idx]
        qs = [q for q in range(-R, R + 1) if dist((q, s)) <= R]
        need(type(row) is str and len(row) == len(qs), f"row s = {s} has the wrong length")
        for q, ch in zip(qs, row):
            need(ch in arcsets, f"tile at ({q}, {s}) is not in the legend")
            tiles[(q, s)] = (ch, arcsets[ch])
    return tiles


def check_mosaic(rec, crossing_hexes, sign_of):
    r = rec["r"]
    R = r - 1
    tiles = parse_tiles(rec, r)
    for h, (ch, arcs) in tiles.items():
        used = {e for a in arcs for e in a}
        if dist(h) < R:  # interior
            if ch != "X":
                need(len(arcs) == 3 and not any(chords_cross(a, b) for a, b in itertools.combinations(arcs, 2)),
                     f"interior tile at {h} is neither a 3-crossing tile nor a crossing-free three-arc tile")
        else:  # boundary: standard
            need(ch != "X", f"a 3-crossing tile on the boundary at {h}")
            need(all(dist(step(h, e)) <= R for e in used), f"boundary tile at {h} uses an edge on the outside")
            need(not any(chords_cross(a, b) for a, b in itertools.combinations(arcs, 2)), f"crossing on the boundary at {h}")
            need(all(adjacent_edges(a) for a in arcs), f"boundary tile at {h} is not a standard tile")
        for e in used:
            other = tiles[step(h, e)][1]
            need(any((e + 3) % 6 in a for a in other), f"connection point {h}, edge {e} is not matched")
    xs = {h for h, (ch, _) in tiles.items() if ch == "X"}
    need(xs == crossing_hexes, "the 3-crossing tiles are not exactly the crossings of the drawn braid closure")
    # crossing data
    table = rec["crossings"]
    need(type(table) is list and len(table) == len(xs), "crossings: one entry per 3-crossing tile")
    over = {}
    for entry in table:
        need(type(entry) is list and len(entry) == 6 and all(whole(x) for x in entry), "a crossing entry is 6 integers")
        q, s, orient, o01, o02, o12 = entry
        need((q, s) in xs and (q, s) not in over, f"crossing entry at ({q}, {s}) is not one per 3-crossing tile")
        need(orient in (0, 1) and o01 in (0, 1) and o02 in (0, 2) and o12 in (1, 2), f"bad crossing entry at ({q}, {s})")
        over[(q, s)] = (orient, {frozenset((0, 1)): o01, frozenset((0, 2)): o02, frozenset((1, 2)): o12})
        # the construction: strand A (diameter 1) over strand B (diameter 0) for a positive letter; filler 2 below
        need(o01 == (1 if sign_of[(q, s)] > 0 else 0), f"D's crossing at ({q}, {s}) is not the braid letter's")
        need(o02 == 0 and o12 == 1, f"the filler diameter at ({q}, {s}) is not under D")
    # one component
    sets = Sets()
    for h, (_, arcs) in tiles.items():
        for a, b in arcs:
            sets.join(edge_point(h, a), edge_point(h, b))
    need(sets.count() == 1, f"the mosaic has {sets.count()} components, not 1")
    # one traversal, with every crossing pass in order
    h0 = min(tiles)
    e0 = tiles[h0][1][0][0]
    h, e = h0, e0
    passes = []
    seen = 0
    while True:
        arcs = tiles[h][1]
        a = next(x for x in arcs if e in x)
        f = a[1] if a[0] == e else a[0]
        seen += 1
        if h in xs:
            orient, ov = over[h]
            d = e % 3
            order = sorted((crossing_parameter(e, d2, orient), d2) for d2 in range(3) if d2 != d)
            for _, d2 in order:
                passes.append(((h, frozenset((d, d2))), ov[frozenset((d, d2))] == d, DIRS[f]))
        h, e = step(h, f), (f + 3) % 6
        if (h, e) == (h0, e0):
            break
    need(seen == sum(len(a) for _, a in tiles.values()), "internal: the traversal missed an arc")
    return invariants(passes)


def crossing_parameter(entry, other, orient):
    """Where the diameter entered at edge `entry` meets diameter `other`, as a fraction of the way across. The three
    diameters are drawn as straight segments, each moved off the centre by 1/20 of its normal, so that they bound a
    small triangle (orient 0 or 1 gives the two orientations). Axial coordinates doubled: the midpoint of edge i is
    DIRS[i]; an affine map keeps the order of points on a line."""
    normals = [(1, -2), (1, 1), (-2, 1)]  # DIRS[1]+DIRS[2], DIRS[0]+DIRS[5], DIRS[3]+DIRS[4]
    sign = 1 if orient == 0 else -1
    eps = Fraction(sign, 20)

    def line(d, from_edge):
        n = normals[d]
        start = (DIRS[from_edge][0] + eps * n[0], DIRS[from_edge][1] + eps * n[1])
        direction = (-2 * DIRS[from_edge][0], -2 * DIRS[from_edge][1])
        return start, direction

    (p, u) = line(entry % 3, entry)
    (q, v) = line(other, other)
    # p + lam u = q + mu v
    det = u[0] * (-v[1]) - (-v[0]) * u[1]
    need(det != 0, "internal: parallel diameters")
    rx, ry = q[0] - p[0], q[1] - p[1]
    lam = Fraction(rx * (-v[1]) - (-v[0]) * ry, det)
    need(0 < lam < 1, "internal: a crossing outside its tile")
    return lam


# ---- Theorem A ---------------------------------------------------------------------------------------------------------


def parity_patterns(r):
    """Every set of used ring edges (edges between two boundary tiles) that, with every edge to the interior used,
    gives each boundary tile an even number of used points. Found by walking once round the ring."""
    R = r - 1
    ring_tiles = []
    h = (R, 0)
    for side in range(6):  # walk the ring: from corner (R,0) along the six sides
        d = (side + 2) % 6
        for _ in range(R):
            ring_tiles.append(h)
            h = step(h, d)
    need(h == (R, 0) and len(set(ring_tiles)) == 6 * R, "internal: the ring walk")
    inner = {t: sum(1 for i in range(6) if dist(step(t, i)) < R) for t in ring_tiles}
    found = []
    for first in (0, 1):
        used = [first]  # used[i]: ring edge between ring_tiles[i] and ring_tiles[i+1]
        for i in range(1, len(ring_tiles)):
            used.append((inner[ring_tiles[i]] + used[i - 1]) % 2)
        if (inner[ring_tiles[0]] + used[-1] + used[0]) % 2 == 0:
            found.append({edge_point(ring_tiles[i], next(d for d in range(6)
                                                         if step(ring_tiles[i], d) == ring_tiles[(i + 1) % len(ring_tiles)]))
                          for i in range(len(ring_tiles)) if used[i]})
    return found


def perfect_matchings(points):
    if not points:
        yield []
        return
    a = points[0]
    for j in range(1, len(points)):
        for rest in perfect_matchings(points[1:j] + points[j + 1 :]):
            yield [(a, points[j])] + rest


def least_components(r):
    R = r - 1
    hexes = board(r)
    best = {}
    for ring_used in parity_patterns(r):
        fixed = Sets()
        choices = []
        for h in hexes:
            if dist(h) < R:
                for a, b in DIAMETERS:
                    fixed.join(edge_point(h, a), edge_point(h, b))
                continue
            used = [i for i in range(6) if dist(step(h, i)) < R or edge_point(h, i) in ring_used]
            ms = list(perfect_matchings(used))
            if len(ms) == 1:
                for a, b in ms[0]:
                    fixed.join(edge_point(h, a), edge_point(h, b))
            else:
                choices.append((h, ms))
        for setting in ("standard", "semi_enhanced", "any_boundary"):
            options = []
            for h, ms in choices:
                keep = []
                for m in ms:
                    crossing = any(chords_cross(a, b) for a, b in itertools.combinations(m, 2))
                    if setting == "any_boundary" or (not crossing and (setting == "semi_enhanced" or
                                                                       all(adjacent_edges(a) for a in m))):
                        keep.append(m)
                options.append(keep)
            for combo in itertools.product(*options):
                s = Sets()
                s.up = dict(fixed.up)
                for (h, _), m in zip(choices, combo):
                    for a, b in m:
                        s.join(edge_point(h, a), edge_point(h, b))
                c = s.count()
                best[setting] = min(best.get(setting, c), c)
    return best


# ---- the record -------------------------------------------------------------------------------------------------------


def poly_words(coeffs):
    terms = []
    for e, c in enumerate(coeffs):
        if not c:
            continue
        mono = "1" if e == 0 else ("t" if e == 1 else f"t^{e}")
        mag = abs(c)
        body = mono if mag == 1 and e else (f"{mag}" if e == 0 else f"{mag} {mono}")
        terms.append(("- " if c < 0 else "+ ") + body)
    text = " ".join(terms)
    return text[2:] if text.startswith("+ ") else "-" + text[1:]


def knot_claim(rec):
    word = " ".join(f"s{g}" if g > 0 else f"s{-g}^-1" for g in rec["word"])
    return (f"the knot {rec['name']} (closure of the {rec['strands']}-strand braid {word}) is a standard hexagonal "
            f"{rec['r']}-mosaic with interior tiles only 3-crossing tiles and crossing-free three-arc tiles, one "
            f"component, Alexander polynomial {poly_words(rec['alexander'])} and determinant {rec['determinant']}")


def check(doc):
    keys(doc, ["theorem_a", "knots"], "record")
    rows = doc["theorem_a"]
    need(type(rows) is list and 1 <= len(rows) <= 3, "theorem_a: a list of 1 to 3 entries")
    claims = []
    for idx, row in enumerate(rows):
        keys(row, ["r", "standard", "semi_enhanced", "any_boundary"], "theorem_a entry")
        need(all(whole(v) for v in row.values()), "theorem_a entries are integers")
        need(row["r"] == 3 + idx, "theorem_a: r runs 3, 4, 5 from the start")
        got = least_components(row["r"])
        for key in ("standard", "semi_enhanced", "any_boundary"):
            need(row[key] == got[key], f"theorem_a r = {row['r']}: {key} is {got[key]}, recorded {row[key]}")
        need(got["standard"] == row["r"] - 1 and got["semi_enhanced"] == (row["r"] + 1) // 2,
             "theorem_a: Lemma 4.3 of the source is not reproduced")
        claims.append(f"{MINIMA_QUANTITY.replace('r-mosaic', str(row['r']) + '-mosaic').replace('m(r)', 'm(' + str(row['r']) + ')')} = {row['any_boundary']}")
    knots = doc["knots"]
    need(type(knots) is list and 0 <= len(knots) <= 6, "knots: a list of at most 6 entries")
    names = set()
    for rec in knots:
        keys(rec, ["name", "strands", "word", "r", "legend", "rows", "crossings", "alexander", "determinant"], "knot")
        need(rec["name"] in TABLE and rec["name"] not in names, "knot name not in the table, or repeated")
        names.add(rec["name"])
        need(whole(rec["r"]) and 3 <= rec["r"] <= MOST_R, "r out of range")
        need(type(rec["alexander"]) is list and all(whole(c) for c in rec["alexander"]), "alexander: integers")
        need(whole(rec["determinant"]), "determinant: an integer")
        xs, sign_of, (alex_d, det_d), reach = check_drawing(rec["strands"], rec["word"])
        need(reach <= rec["r"] - 4, "the drawing reaches the penultimate corona")
        from_braid = burau(rec["strands"], rec["word"])
        alex_m, det_m = check_mosaic(rec, xs, sign_of)
        need(from_braid == alex_d, f"{rec['name']}: the drawing's Alexander polynomial is not the braid closure's")
        need(alex_m == from_braid, f"{rec['name']}: the mosaic's Alexander polynomial {alex_m} is not {from_braid}")
        need(det_m == det_d == abs(sum(c * (-1) ** e for e, c in enumerate(from_braid))), f"{rec['name']}: determinant")
        need(rec["alexander"] == from_braid, f"{rec['name']}: recorded Alexander polynomial {rec['alexander']} is wrong")
        need(rec["determinant"] == det_m, f"{rec['name']}: recorded determinant {rec['determinant']} is not {det_m}")
        need(TABLE[rec["name"]] == from_braid, f"{rec['name']}: not the table's Alexander polynomial")
        claims.append(knot_claim(rec))
    need(rows or knots, "the record checks nothing")
    return claims


def main(argv):
    path = Path(argv[0]) if argv else RECORDED
    try:
        doc = json.loads(path.read_text(), object_pairs_hook=no_repeats, parse_float=no_float,
                         parse_constant=no_float)
        claims = check(doc)
    except (Refused, OSError, UnicodeDecodeError, ValueError, KeyError, TypeError, IndexError) as exc:
        print(f"REFUSED {path}: {exc}")
        return 1
    for line in claims:
        print(f"CLAIM: {line}")
    print(f"OK {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
