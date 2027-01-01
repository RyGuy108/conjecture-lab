"""Build the records of this problem: hexagonal mosaics of six knots from braid words (Theorem B of PROOF.md), and the
least number of components of a hexagonal r-mosaic whose interior tiles are all 3-crossing tiles, r = 3, 4, 5
(Theorem A of PROOF.md), by exhaustive search.

    uv run python problems/hexagonal_mosaic_three_crossing_tiles/search.py            # writes result.json
    uv run python problems/hexagonal_mosaic_three_crossing_tiles/search.py PATH       # writes PATH

Coordinates. A hex is (q, s) in axial coordinates, dist(q, s) = max(|q|, |s|, |q + s|). Edge i of hex h is the edge it
shares with h + DIRS[i]; the connection point of that edge is its midpoint. A hexagonal r-mosaic is the set of hexes
with dist <= r - 1 (Howards, Li, Liu, arXiv:2410.19570, p. 1: "a hexagonal 1-mosaic contains 1 tile"); its boundary is
dist = r - 1 and its interior everything else. A tile is a list of arcs, each a pair of edge indices; the 3-crossing
tile has the three diameters (0, 3), (1, 4), (2, 5), and its crossings are given by which diameter is over.

The construction (PROOF.md, Theorem B): draw the closure D of the braid word on the lattice (draw), put a 3-crossing
tile at each crossing of D, a crossing-free 3-arc tile elsewhere, close up with standard boundary tiles, then re-pair
two arcs of a crossing-free tile that lie on different components until one component is left (merge). In every
3-crossing tile the two diameters of D cross as the braid letter says and the third (filler) diameter lies under both.
This is the construction; verify.py checks the result from the definitions without this code.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import sympy as sp

HERE = Path(__file__).parent
DIRS = [(1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1)]
T3 = ((0, 3), (1, 4), (2, 5))
N1 = [((0, 1), (2, 3), (4, 5)), ((0, 5), (1, 2), (3, 4))]
N2 = [tuple(sorted([(k, k + 3), tuple(sorted(((k + 1) % 6, (k + 2) % 6))), tuple(sorted(((k + 4) % 6, (k + 5) % 6)))]))
      for k in range(3)]
N_TILES = [tuple(sorted(x)) for x in N1 + N2]
GAP = 9
KNOTS = [  # name, strands, braid word (g means sigma_g, -g its inverse)
    ("3_1", 2, [1, 1, 1]),
    ("4_1", 3, [1, -2, 1, -2]),
    ("5_1", 2, [1, 1, 1, 1, 1]),
    ("5_2", 3, [1, 1, 1, 2, -1, 2]),
    ("6_3", 3, [-1, 2, 2, -1, -1, 2]),
    ("7_7", 4, [1, -2, 1, -2, 3, -2, 3]),
]
LEGEND_CHARS = "ghijkmnopqrstuvwyzGHIJKLMNOPQRSTUVWYZ"  # no hex digits, so that no row reads as a hash


def dist(h):
    return max(abs(h[0]), abs(h[1]), abs(h[0] + h[1]))


def nb(h, i):
    return (h[0] + DIRS[i][0], h[1] + DIRS[i][1])


def point(h, i):
    """The connection point of edge i of h, as the unordered pair of the two hexes."""
    n = nb(h, i)
    return (h, n) if h < n else (n, h)


class UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        p = self.p
        p.setdefault(x, x)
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


# ---- Theorem B: the drawing ------------------------------------------------------------------------------------------


def draw(k, word):
    """The closure of the braid word as a closed lattice path (PROOF.md, Theorem B, step (b)). Returns the hexes in
    order (a crossing hex appears twice) and, for each letter g, its crossing hex."""
    n = len(word)
    t = [(GAP * n + 8) + 6 * (k - 1 - j) for j in range(k)]
    X = [-4 * j for j in range(k)]
    x0 = X[k - 1] - t[k - 1] + 6
    events = {}
    cross = []
    for g, gen in enumerate(word):
        i = abs(gen) - 1
        x = x0 + GAP * g + 3
        events[(x, 2 * i)] = ("A", g)
        events[(x + 2, 2 * i + 2)] = ("B", g)
        cross.append((x - 2, 2 * i + 2))
    path = []
    start = (X[0] - t[0] + 1, 0)
    q, p = start
    while True:
        assert len(path) < 10**6
        j = p // 2
        if (q, p) in events:
            kind, g = events[(q, p)]
            if kind == "A":
                x, z = q, q + 4
                path += [(x, p), (x - 1, p + 1), (x - 2, p + 2), (x - 3, p + 3)]
                path += [(c, p + 3) for c in range(x - 2, z + 1)] + [(z, p + 2)]
                q, p = z + 1, p + 2
            else:
                path += [(q, p), (q, p - 1), (q, p - 2)]
                q, p = q + 1, p - 2
        elif q == X[j]:
            path += [(X[j] - u, p + u) for u in range(t[j] + 1)]
            path += [(X[j] - t[j], p + t[j] - u) for u in range(1, t[j] + 1)]
            q = X[j] - t[j] + 1
        else:
            path.append((q, p))
            q += 1
        if (q, p) == start:
            return path, cross


def direction(a, b):
    return next(i for i in range(6) if nb(a, i) == b)


def arcs_of_path(path):
    arcs = {}
    for idx, h in enumerate(path):
        a = direction(h, path[idx - 1])
        b = direction(h, path[(idx + 1) % len(path)])
        arcs.setdefault(h, []).append(tuple(sorted((a, b))))
    return arcs


# ---- Theorem B: fill, close up, merge --------------------------------------------------------------------------------


def boundary_points(r):
    """Used edges of each boundary tile for the standard closure used here: every edge towards the interior, and
    the ring edges on the sides q = -R, s = -R, q + s = R (PROOF.md, Theorem A, step 1)."""
    R = r - 1
    used_sides = {("q", -R), ("s", -R), ("qs", R)}

    def sides(h):
        q, s = h
        return {(name, v) for name, v in (("q", q), ("s", s), ("qs", q + s)) if abs(v) == R}

    out = {}
    for h in [(q, s) for q in range(-R, R + 1) for s in range(-R, R + 1) if dist((q, s)) == R]:
        pts = []
        for i in range(6):
            n = nb(h, i)
            if dist(n) < R or (dist(n) == R and (sides(h) & sides(n)) & used_sides):
                pts.append(i)
        out[h] = pts
    return out


def standard_boundary(pts):
    """Standard boundary tile on given used edges: two points joined by one arc, four points by two arcs each joining
    adjacent edges (Tile 5)."""
    if len(pts) == 2:
        return [tuple(pts)]
    a, b, c, d = pts
    for m in ([(a, b), (c, d)], [(a, d), (b, c)]):
        if all((y - x) % 6 in (1, 5) for x, y in m):
            return m
    raise ValueError(pts)


def build(name, k, word):
    path, cross = draw(k, word)
    darcs = arcs_of_path(path)
    t3 = set(cross)
    assert {h for h, a in darcs.items() if len(a) == 2} == t3 and len(t3) == len(word)
    m = max(dist(h) for h in darcs) + 2
    r = m + 2
    R = r - 1
    tiles = {}
    for q in range(-m, m + 1):
        for s in range(-m, m + 1):
            h = (q, s)
            if dist(h) > m:
                continue
            if h in t3:
                tiles[h] = list(T3)
                continue
            have = darcs.get(h, [])
            tiles[h] = list(next(T for T in N_TILES if all(a in T for a in have)))
    for h, pts in boundary_points(r).items():
        tiles[h] = standard_boundary(pts)
    uf = UF()
    allpts = set()
    for h, arcs in tiles.items():
        for a, b in arcs:
            uf.union(point(h, a), point(h, b))
            allpts |= {point(h, a), point(h, b)}
    comps = len({uf.find(x) for x in allpts})
    merges = 0
    order = sorted(h for h in tiles if dist(h) <= m and h not in t3)
    while comps > 1:
        before = comps
        for h in order:
            for v in range(6):
                arcs = tiles[h]
                a = next(x for x in arcs if v in x)
                b = next(x for x in arcs if (v + 1) % 6 in x)
                if a == b:
                    continue
                ra, rb = uf.find(point(h, a[0])), uf.find(point(h, b[0]))
                if ra == rb:
                    continue
                p4 = sorted(set(a) | set(b))
                options = [((p4[0], p4[1]), (p4[2], p4[3])), ((p4[0], p4[3]), (p4[1], p4[2]))]
                new = next(o for o in options if set(o) != {a, b})
                arcs = sorted([x for x in arcs if x not in (a, b)] + list(new))
                assert tuple(arcs) in N_TILES
                tiles[h] = arcs
                uf.union(ra, rb)
                comps -= 1
                merges += 1
        assert comps < before, "no merge possible"
    # crossings: letter g at its crossing hex; D's strands there are on the diameters (1, 4) (strand A) and (0, 3)
    # (strand B); A is over B when the letter is positive; the filler diameter (2, 5) is under both.
    crossings = []
    for g, h in enumerate(cross):
        crossings.append([h[0], h[1], 0, 1 if word[g] > 0 else 0, 0, 1])
    crossings.sort()
    return r, tiles, crossings, merges


def burau_alexander(k, word):
    """Alexander polynomial of the closure, from the reduced Burau representation: det(I - B) / (1 + ... + t^(k-1))."""
    t = sp.symbols("t")
    size = k - 1
    M = sp.eye(size)
    for gen in word:
        i = abs(gen)
        G = sp.eye(size)
        if size == 1:
            G[0, 0] = -t
        elif i == 1:
            G[0, 0], G[0, 1] = -t, 1
        elif i == k - 1:
            G[size - 1, size - 2], G[size - 1, size - 1] = t, -t
        else:
            G[i - 1, i - 2], G[i - 1, i - 1], G[i - 1, i] = t, -t, 1
        M = M * (G if gen > 0 else G.inv())
    poly = sp.cancel((sp.eye(size) - M).det() * t ** (2 * len(word)) / sum(t**e for e in range(k)))
    coeffs = [int(c) for c in sp.Poly(sp.expand(poly), t).all_coeffs()[::-1]]
    while coeffs[0] == 0:
        coeffs.pop(0)
    if coeffs[0] < 0:
        coeffs = [-c for c in coeffs]
    return coeffs


def encode(r, tiles):
    legend = {}
    rows = []
    R = r - 1
    for s in range(-R, R + 1):
        row = []
        for q in range(-R, R + 1):
            if dist((q, s)) > R:
                continue
            key = tuple(sorted(tuple(sorted(a)) for a in tiles[(q, s)]))
            if key == T3:
                row.append("X")
                continue
            if key not in legend:
                legend[key] = LEGEND_CHARS[len(legend)]
            row.append(legend[key])
        rows.append("".join(row))
    return {c: [list(a) for a in key] for key, c in sorted(legend.items(), key=lambda kv: kv[1])}, rows


# ---- Theorem A: exhaustive minima -------------------------------------------------------------------------------------


def all_matchings(pts):
    if not pts:
        return [[]]
    out = []
    for j in range(1, len(pts)):
        rest = pts[1:j] + pts[j + 1 :]
        out += [[(pts[0], pts[j])] + m for m in all_matchings(rest)]
    return out


def crossing_pair(m):
    (a, b), (c, d) = m
    return (a < c < b) != (a < d < b)


def theorem_a(r):
    """Least number of components with every interior tile a 3-crossing tile, over both boundary patterns and every
    boundary completion allowed in each setting."""
    R = r - 1
    hexes = [(q, s) for q in range(-R, R + 1) for s in range(-R, R + 1) if dist((q, s)) <= R]
    best = {}
    for pattern in (0, 1):
        bp = boundary_points(r)
        if pattern:  # the other alternating pattern is the point reflection of the first
            bp = {(-h[0], -h[1]): [(i + 3) % 6 for i in pts] for h, pts in bp.items()}
        base = UF()
        for h in hexes:
            if dist(h) < R:
                for a, b in T3:
                    base.union(point(h, a), point(h, b))
        four = []
        for h, pts in bp.items():
            pts = sorted(pts)
            if len(pts) == 2:
                base.union(point(h, pts[0]), point(h, pts[1]))
            else:
                four.append((h, pts))
        options = []
        for h, pts in four:
            ms = all_matchings(pts)
            opts = {}
            for mm in ms:
                if crossing_pair(mm):
                    opts["crossing"] = mm
                elif any((y - x) % 6 == 3 for x, y in mm):
                    opts["tile6"] = mm
                else:
                    opts["tile5"] = mm
            options.append((h, opts))
        for setting, allowed in (("standard", ["tile5"]), ("semi_enhanced", ["tile5", "tile6"]),
                                 ("any_boundary", ["tile5", "tile6", "crossing"])):
            for combo in itertools.product(*[[o[a] for a in allowed] for _, o in options]):
                uf = UF()
                uf.p = dict(base.p)
                for (h, _), mm in zip(options, combo):
                    for a, b in mm:
                        uf.union(point(h, a), point(h, b))
                c = len({uf.find(x) for x in list(uf.p)})
                best[setting] = min(best.get(setting, c), c)
    return {"r": r, "standard": best["standard"], "semi_enhanced": best["semi_enhanced"],
            "any_boundary": best["any_boundary"]}


def record():
    knots = []
    for name, k, word in KNOTS:
        r, tiles, crossings, merges = build(name, k, word)
        legend, rows = encode(r, tiles)
        alex = burau_alexander(k, word)
        det = abs(sum(c * (-1) ** e for e, c in enumerate(alex)))
        knots.append({"name": name, "strands": k, "word": word, "r": r, "legend": legend, "rows": rows,
                      "crossings": crossings, "alexander": alex, "determinant": det})
        print(f"{name}: r = {r}, {merges} merges, Alexander {alex}, determinant {det}", flush=True)
    return {"theorem_a": [theorem_a(r) for r in (3, 4, 5)], "knots": knots}


def main(argv):
    out = Path(argv[0]) if argv else HERE / "result.json"
    rec = record()
    print("Theorem A minima:", rec["theorem_a"])
    text = json.dumps(rec, separators=(",", ":"))
    out.write_text(text.replace('"rows":[', '"rows":[\n').replace('","', '",\n"') + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
