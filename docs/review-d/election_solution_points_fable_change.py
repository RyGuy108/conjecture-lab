"""Task J2c, program 4: section 5 of problems/election_solution_points/PROOF.md (the five voters printed by
Tovey 2010), from the definition of the epsilon radius in STATEMENT.md.

Definition (majority rule, 5 voters): eps(x) = least e >= 0 such that for every y at least half of the voters have
|v - x| <= |v - y| + e; equivalently eps(x) = sup over y of the third largest of the five numbers |v - x| - |v - y|.

EXACT parts (Fractions; square roots only compared through squares, or bracketed with integer square roots):
 (X1) the table: for each of the three places the printed y gives three voters with |v-x| - |v-y| above a bound that
      is well above the printed value of eps; and better rational y give eps >= 0.798, 0.643, 1.005.
 (X2) non-convexity: eps(2,2) <= 3.521 and eps(2,-1) <= 5.221 by the pair bound
      (|v-x| + |w-x| - |v-w|)/2 for some pair in every triple; eps(2,1/2) >= 4.415; 4.415 > (3.521+5.221)/2.
FLOATING POINT parts (evidence only):
 (F1) eps at the three places (0.7988, 0.6436, 1.0059) by a candidate method, cross-checked by a branch and bound
      over y that uses only the definition and the fact that each gain is 1-Lipschitz in y.
 (F2) "steps 1 and 2 only" of Tovey's test of three discs: three readings of it; which gives 0.2614, 0.2355, 0.2515.
 (F3) new sentence: "also with steps 1 and 2 alone the value is smaller at points next to each of them, so they are
      not local minima of that function either": scan of circles of radius 0.002 ... 0.05 about each place, and about
      every point of the box of half side 0.0005 around it (the printed coordinates have three decimals).
 (F4) the least value of eps: near (5.1784, 5.7557), 0.44254; local minima of eps on a grid.
 (F5) new sentence: "A search that tries only a fixed set of directions need not do that: eps is not smooth, and such
      a search can stop at a point that is not a local minimum."  A search over the 24 neighbours
      x + h (jx, jy), |jx|, |jy| <= 2, with h = 0.1, 0.025, ... (the scheme of the author's program epscore5.c, which
      was read, not run), applied to eps itself and to the two-step function, from several starts.
"""
import itertools
import math
import sys
import time
from fractions import Fraction as Fr

T0 = time.time()
FAIL = []
COUNT = {}


def need(cond, what):
    COUNT[what] = COUNT.get(what, 0) + 1
    if not cond:
        FAIL.append(what)


VQ = [(Fr(4), Fr(8)), (Fr(6), Fr(3)), (Fr(11), Fr(14)), (Fr(1), Fr(5)), (Fr(9), Fr(5, 2))]
V = [(float(a), float(b)) for a, b in VQ]
TRIPLES = list(itertools.combinations(range(5), 3))
DV = [[math.hypot(V[i][0] - V[j][0], V[i][1] - V[j][1]) for j in range(5)] for i in range(5)]
PLACES = [((5.504, 4.998), 0.261, (3.75, 7.5), (0, 2, 3)),
          ((6.065, 5.935), 0.235, (5.25, 3.5), (1, 3, 4)),
          ((5.469, 4.525), 0.251, (3.5, 7.5), (0, 2, 3))]


# ---------- exact helpers ----------
def q(x):
    return Fr(str(x))


def sqd(p, r):
    return (p[0] - r[0]) ** 2 + (p[1] - r[1]) ** 2


def gain_at_least(v, x, y, b):
    """|v - x| - |v - y| >= b, exactly (b >= 0)."""
    A, B = sqd(v, x), sqd(v, y)
    c = A - B - b * b
    return c >= 0 and c * c >= 4 * b * b * B


def sqrt_bounds(a, scale=10 ** 30):
    lo = math.isqrt(a.numerator * scale * scale // a.denominator)
    return Fr(lo, scale), Fr(lo + 1, scale)


def third_largest_gain_at_least(x, y, b):
    return sum(1 for v in VQ if gain_at_least(v, x, y, b)) >= 3


def pair_upper_bound(x, c):
    """for every triple some pair v, w has (|v-x| + |w-x| - |v-w|)/2 <= c (rigorous, bracketed roots)."""
    for S in TRIPLES:
        ok = False
        for i, j in itertools.combinations(S, 2):
            hi = sqrt_bounds(sqd(VQ[i], x))[1] + sqrt_bounds(sqd(VQ[j], x))[1] - sqrt_bounds(sqd(VQ[i], VQ[j]))[0]
            if hi <= 2 * c:
                ok = True
        if not ok:
            return False
    return True


# ---------- floating point: eps from the definition ----------
def inscribed(S, R):
    """max over y of min_{i in S} (R_i - |v_i - y|), and a maximiser.  The function is concave in y; its maximum
    is at a voter of S, or on a segment between two of them where their two terms are equal, or where all three
    terms are equal.  All these candidates are formed and the function itself is evaluated at each."""
    i, j, k = S
    cands = [V[i], V[j], V[k]]
    for a, b in ((i, j), (i, k), (j, k)):
        D = DV[a][b]
        s = (D + R[a] - R[b]) / 2
        if 0 <= s <= D:
            cands.append((V[a][0] + s * (V[b][0] - V[a][0]) / D, V[a][1] + s * (V[b][1] - V[a][1]) / D))
    # all three equal: |y - v_a| = R_a - e.  Differences are linear in (y, e).
    a11, a12 = 2 * (V[j][0] - V[i][0]), 2 * (V[j][1] - V[i][1])
    a21, a22 = 2 * (V[k][0] - V[i][0]), 2 * (V[k][1] - V[i][1])
    det = a11 * a22 - a12 * a21
    if abs(det) > 1e-12:
        ni = V[i][0] ** 2 + V[i][1] ** 2
        b1 = R[i] ** 2 - R[j] ** 2 - ni + V[j][0] ** 2 + V[j][1] ** 2
        b2 = R[i] ** 2 - R[k] ** 2 - ni + V[k][0] ** 2 + V[k][1] ** 2
        c1, c2 = -2 * (R[i] - R[j]), -2 * (R[i] - R[k])
        px, py = (b1 * a22 - a12 * b2) / det, (a11 * b2 - b1 * a21) / det
        qx, qy = (c1 * a22 - a12 * c2) / det, (a11 * c2 - c1 * a21) / det
        ux, uy = px - V[i][0], py - V[i][1]
        qa = qx * qx + qy * qy - 1
        qb = 2 * (qx * ux + qy * uy + R[i])
        qc = ux * ux + uy * uy - R[i] ** 2
        roots = []
        if abs(qa) < 1e-14:
            if abs(qb) > 1e-14:
                roots = [-qc / qb]
        else:
            disc = qb * qb - 4 * qa * qc
            if disc >= 0:
                sq = math.sqrt(disc)
                roots = [(-qb + sq) / (2 * qa), (-qb - sq) / (2 * qa)]
        for e in roots:
            cands.append((px + e * qx, py + e * qy))
    best, arg = -1e300, None
    for y in cands:
        val = min(R[t] - math.hypot(V[t][0] - y[0], V[t][1] - y[1]) for t in S)
        if val > best:
            best, arg = val, y
    return best, arg


def eps(x, y):
    R = [math.hypot(v[0] - x, v[1] - y) for v in V]
    best = 0.0
    for S in TRIPLES:
        val = inscribed(S, R)[0]
        if val > best:
            best = val
    return best


def eps_arg(x):
    R = [math.hypot(v[0] - x[0], v[1] - x[1]) for v in V]
    return max((inscribed(S, R) for S in TRIPLES), key=lambda t: t[0])


def eps_brute(x, voters=None, tol=1e-6):
    """straight from the definition: sup over y of the third largest of the gains |v - x| - |v - y|.
    Each gain is 1-Lipschitz in y, so the third largest is too: on a square with centre c and half diagonal hd the
    supremum is at most value(c) + hd.  Branch and bound on squares until hd < tol; returns (lower, upper)."""
    W = V if voters is None else voters
    R = [math.hypot(v[0] - x[0], v[1] - x[1]) for v in W]
    k = len(W) // 2  # index of the (k+1)-th largest, n = 2k + 1

    def third(cx, cy):
        g = sorted((R[t] - math.hypot(W[t][0] - cx, W[t][1] - cy) for t in range(len(W))), reverse=True)
        return g[k]

    # a positive third largest gain needs y inside a disc about a voter through x
    rmax = max(R)
    lo_x, hi_x = min(v[0] for v in W) - rmax, max(v[0] for v in W) + rmax
    lo_y, hi_y = min(v[1] for v in W) - rmax, max(v[1] for v in W) + rmax
    half = max(hi_x - lo_x, hi_y - lo_y) / 2
    cells = [((lo_x + hi_x) / 2, (lo_y + hi_y) / 2)]
    best = 0.0  # y = x gives 0
    while True:
        hd = half * math.sqrt(2)
        vals = [(third(cx, cy), cx, cy) for cx, cy in cells]
        best = max(best, max(v for v, _, _ in vals))
        keep = [(cx, cy) for v, cx, cy in vals if v + hd >= best]
        if hd < tol:
            return best, best + hd
        half /= 2
        cells = [(cx + i * half, cy + j * half) for cx, cy in keep for i in (-1, 1) for j in (-1, 1)]


# ---------- the test of three discs with steps 1 and 2 only ----------
def two_step(x, y, reading):
    """sup of the e for which some triple passes step 1 (every two open discs of radii r = |v - x| - e meet) and
    step 2 (one centre lies in the other two open discs).
    reading 'paper': exactly these two conditions, as printed in section 3 of the paper;
    reading 'radii': also r >= 0 for the disc whose centre is used (so y is a voter of the triple);
    reading 'centre': step 2 alone."""
    R = [math.hypot(v[0] - x, v[1] - y) for v in V]
    best = 0.0
    for S in TRIPLES:
        pairs = min((R[a] + R[b] - DV[a][b]) / 2 for a, b in itertools.combinations(S, 2))
        for c in S:
            val = min(R[j] - DV[c][j] for j in S if j != c)
            if reading != 'centre':
                val = min(val, pairs)
            if reading == 'radii':
                val = min(val, R[c])
            best = max(best, val)
    return best


# ---------- searches ----------
def fine_descent(F, p, h0=0.02, hmin=1e-9, ndir=96):
    """descent that looks in 96 directions at every step size: a stand-in for 'finds a lower point nearby'."""
    x, y = p
    f = F(x, y)
    h = h0
    while h > hmin:
        moved = True
        while moved:
            moved = False
            bestc = None
            for k in range(ndir):
                a = 2 * math.pi * k / ndir
                c = (x + h * math.cos(a), y + h * math.sin(a))
                fc = F(*c)
                if fc < f - 1e-15 and (bestc is None or fc < bestc[0]):
                    bestc = (fc, c)
            if bestc:
                f, (x, y) = bestc
                moved = True
        h /= 2
    return (x, y), f


def grid_search_5x5(F, start, h0=0.1, hmin=5e-9):
    """the scheme of 'improve' and 'compute_epscore' in the program epscore5.c, re-written here: best of the 25
    points x + h (jx, jy), repeat while it improves, then h := h / 4, until h <= 5e-9."""
    x, y = start
    h = h0
    f = F(x, y)
    while h > hmin:
        improved = True
        while improved:
            improved = False
            best = (f, x, y)
            for jx in range(-2, 3):
                for jy in range(-2, 3):
                    c = (x + jx * h, y + jy * h)
                    fc = F(*c)
                    if fc < best[0]:
                        best = (fc, c[0], c[1])
                        improved = True
            f, x, y = best
        h /= 4
    return (x, y), f


def ring_min(F, p, rad, n=360):
    return min(F(p[0] + rad * math.cos(2 * math.pi * k / n), p[1] + rad * math.sin(2 * math.pi * k / n)) for k in range(n))


# ================= (X1) =================
print("(X1) the table of section 5")
LOWER = (Fr(798, 1000), Fr(643, 1000), Fr(1005, 1000))
for (p, printed, ytab, voters), lower in zip(PLACES, LOWER):
    x = (q(p[0]), q(p[1]))
    y = (q(ytab[0]), q(ytab[1]))
    diffs = []
    for t in voters:
        a, b = math.sqrt(float(sqd(VQ[t], x))), math.sqrt(float(sqd(VQ[t], y)))
        diffs.append(a - b)
    m = min(diffs)
    bq = Fr(int(m * 1000) - 1, 1000)
    need(all(gain_at_least(VQ[t], x, y, bq) for t in voters), "(X1) exact: the three voters of the table gain at least the bound printed below")
    need(bq > 3 * q(printed) - Fr(2, 10), "(X1) that bound is far above the printed eps")
    ya = eps_arg(p)[1]
    yq = (Fr(round(ya[0] * 10 ** 6), 10 ** 6), Fr(round(ya[1] * 10 ** 6), 10 ** 6))
    need(third_largest_gain_at_least(x, yq, lower), "(X1) exact: eps >= 0.798, 0.643, 1.005 at the three places")
    print(f"   x = {p}: table y = {ytab} gives three gains >= {float(bq):.3f} (exact); y = ({ya[0]:.6f}, {ya[1]:.6f}) gives eps >= {float(lower)} (exact); printed eps {printed}")

# ================= (X2) =================
need(pair_upper_bound((Fr(2), Fr(2)), Fr(3521, 1000)), "(X2) exact: eps(2,2) <= 3.521")
need(pair_upper_bound((Fr(2), Fr(-1)), Fr(5221, 1000)), "(X2) exact: eps(2,-1) <= 5.221")
ya = eps_arg((2.0, 0.5))[1]
yq = (Fr(round(ya[0] * 10 ** 6), 10 ** 6), Fr(round(ya[1] * 10 ** 6), 10 ** 6))
need(third_largest_gain_at_least((Fr(2), Fr(1, 2)), yq, Fr(4415, 1000)), "(X2) exact: eps(2,1/2) >= 4.415")
need(Fr(4415, 1000) > (Fr(3521, 1000) + Fr(5221, 1000)) / 2 == Fr(4371, 1000), "(X2) 4.415 > mean 4.371")
print("(X2) float values: eps(2,2) = %.4f, eps(2,-1) = %.4f, eps(2,0.5) = %.4f" % (eps(2, 2), eps(2, -1), eps(2, 0.5)))

# ================= (F1) =================
vals = [eps(*p) for p, _, _, _ in PLACES]
print("(F1) eps at the three places:", ["%.4f" % v for v in vals])
for v, target in zip(vals, (0.7988, 0.6436, 1.0059)):
    need(abs(v - target) < 2e-4, "(F1) eps at the three places is 0.7988, 0.6436, 1.0059")
for p in [pl[0] for pl in PLACES] + [(2.0, 0.5), (5.1784, 5.7557), (8.0, 9.0)]:
    lo_b, hi_b = eps_brute(p)
    need(lo_b - 1e-9 <= eps(*p) <= hi_b + 1e-9 and hi_b - lo_b < 2e-6,
         "(F1) candidate method = branch and bound over y from the definition (to 2e-6)")

# ================= (F2) =================
print("(F2) the two-step function at the three places (printed: 0.261, 0.235, 0.251)")
for reading in ("paper", "radii", "centre"):
    vals2 = [two_step(p[0], p[1], reading) for p, _, _, _ in PLACES]
    print(f"   reading '{reading}':", ["%.5f" % v for v in vals2])
    if reading == "radii":
        for v, (p, printed, _, _) in zip(vals2, PLACES):
            need(0 <= v - printed < 1e-3, "(F2) reading 'radii' (y a voter of the triple): values cut to 3 digits are the printed ones")
        for v, t in zip(vals2, (0.2614, 0.2355, 0.2515)):
            need(abs(v - t) < 6e-5, "(F2) reading 'radii' gives 0.2614, 0.2355, 0.2515")
TWO = lambda x, y: two_step(x, y, "radii")
TWO_PAPER = lambda x, y: two_step(x, y, "paper")

# ================= (F3) =================
print("(F3) is each printed place a local minimum of the two-step function?  min over a circle minus value at the centre")
for name, F in (("radii", TWO), ("paper", TWO_PAPER)):
    for p, printed, _, _ in PLACES:
        base = F(*p)
        drops = [ring_min(F, p, rad) - base for rad in (0.002, 0.005, 0.02, 0.05)]
        # every point of the rounding box: is there a lower point at distance 0.005 from it?
        worst = -1e9
        for i in range(-2, 3):
            for j in range(-2, 3):
                c = (p[0] + 0.00025 * i, p[1] + 0.00025 * j)
                worst = max(worst, ring_min(F, c, 0.005, 180) - F(*c))
        end, fend = fine_descent(F, p)
        moved = math.hypot(end[0] - p[0], end[1] - p[1])
        print(f"   '{name}' {p}: value {base:.5f}; circle radius 0.002/0.005/0.02/0.05: " + ", ".join("%+.5f" % d for d in drops)
              + f"; worst over rounding box at 0.005: {worst:+.5f}; fine descent ends at ({end[0]:.4f}, {end[1]:.4f}), value {fend:.5f}, moved {moved:.3f}")
        if name == "radii":
            need(all(d < -1e-4 for d in drops) and worst < -1e-4 and moved > 0.05,
                 "(F3) the printed places are not local minima of the two-step function (reading 'radii')")

# ================= (F4) =================
grid = {}
step = 0.1
nx, ny = 141, 171
for a in range(nx):
    for b in range(ny):
        grid[(a, b)] = eps(-1 + step * a, -1 + step * b)
loc = []
for a in range(1, nx - 1):
    for b in range(1, ny - 1):
        c = grid[(a, b)]
        if all(grid[(a + i, b + j)] >= c for i in (-1, 0, 1) for j in (-1, 0, 1)):
            loc.append((-1 + step * a, -1 + step * b))
ends = set()
for p in loc:
    e, fe = fine_descent(eps, p, h0=0.05)
    ends.add((round(e[0], 3), round(e[1], 3), round(fe, 4)))
print(f"(F4) grid [-1,13] x [-1,16], step 0.1: {len(loc)} grid points not above their 8 neighbours; after a fine descent they end at {sorted(ends)}")
pmin, fmin = fine_descent(eps, (6.2, 6.5), h0=0.5)
print("(F4) fine descent from the centroid ends at (%.5f, %.5f), eps = %.6f" % (pmin[0], pmin[1], fmin))
need(abs(pmin[0] - 5.1784) < 2e-4 and abs(pmin[1] - 5.7557) < 2e-4 and abs(fmin - 0.44254) < 2e-5, "(F4) least eps near (5.1784, 5.7557), value 0.44254")
need(len(ends) == 1, "(F4) all grid minima lead to the same point")
need(min(grid.values()) >= fmin - 1e-9, "(F4) no grid value below the least value found")

# ================= (F5) =================
def compass_search(F, start, h0=0.1, hmin=5e-9):
    """the same scheme with the four neighbours x +- h e_1, x +- h e_2 only."""
    x, y = start
    h = h0
    f = F(x, y)
    while h > hmin:
        improved = True
        while improved:
            improved = False
            best = (f, x, y)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c = (x + dx * h, y + dy * h)
                fc = F(*c)
                if fc < best[0]:
                    best = (fc, c[0], c[1])
                    improved = True
            f, x, y = best
        h /= 4
    return (x, y), f


def describe(F, ends, fmin, pmin):
    out = {}
    for e, fe in ends:
        out.setdefault((round(e[0], 3), round(e[1], 3), round(fe, 4)), []).append((e, fe))
    stalls = 0
    for key in sorted(out):
        e, fe = out[key][0]
        lower = min(ring_min(F, e, rad) for rad in (1e-4, 1e-3, 1e-2)) - fe
        stall = fe > fmin + 1e-5 and math.hypot(e[0] - pmin[0], e[1] - pmin[1]) > 1e-3 and lower < -1e-6
        stalls += stall
        print(f"      ends at {key}: {len(out[key])} starts; lower point on a circle of radius 1e-4..1e-2: {lower:+.2e}"
              + ("  <- NOT a local minimum" if stall else ""))
    return stalls


print("(F5) searches that try a fixed set of directions, with h = 0.1, 0.025, ..., > 5e-9")
starts = [(6.2 + dx, 6.5 + dy) for dx, dy in ((0, 0), (5, 7), (-1, -1.5), (-0.7, -2), (0, -0.5), (-2, 1), (2, -3), (1, 3), (-3, -3), (3, 0))]
print("   five voters of the paper, eps itself, 24 neighbours (scheme of epscore5.c):")
st24 = describe(eps, [grid_search_5x5(eps, s0) for s0 in starts], fmin, pmin)
print("   five voters of the paper, eps itself, 4 neighbours (compass search):")
st4 = describe(eps, [compass_search(eps, s0) for s0 in starts], fmin, pmin)
# the stall of the compass search looked at directly: at its end point no axis neighbour is lower at any step size
# between 1e-6 and 0.1, but a point in another direction is lower
stall_pts = [(e, fe) for e, fe in (compass_search(eps, s0) for s0 in starts) if fe > fmin + 0.05]
for e, fe in stall_pts[:1]:
    axis = min(eps(e[0] + sg * h * dx, e[1] + sg * h * dy) - fe
               for k in range(6, 0, -1) for mant in (1, 2, 5) for h in (mant * 10.0 ** -k,)
               for dx, dy in ((1, 0), (0, 1)) for sg in (1, -1))
    other = min((ring_min(eps, e, rad, 720) - fe, rad) for rad in (1e-5, 1e-4, 1e-3, 1e-2))
    print(f"      the end point ({e[0]:.6f}, {e[1]:.6f}), eps {fe:.6f} (least value {fmin:.6f}): smallest change at the axis neighbours,"
          f" h from 1e-6 to 0.5: {axis:+.2e}; in another direction at radius {other[1]}: {other[0]:+.2e}")
    need(axis > -1e-9 and other[0] < -1e-3, "(F5) compass search: end point is not a local minimum, and no axis neighbour is lower")
need(len(stall_pts) >= 1, "(F5) compass search on eps of the paper's voters stops far from the minimum for some start")
print("   five voters of the paper, two-step function, 24 neighbours:")
ends2 = [grid_search_5x5(TWO, s0) for s0 in starts]
near = [(e, fe) for e, fe in ends2 for pl in PLACES if math.hypot(pl[0][0] - e[0], pl[0][1] - e[1]) < 2e-3]
print(f"      {len(set((round(e[0], 2), round(e[1], 2)) for e, _ in ends2))} different end points, all with value"
      f" {max(fe for _, fe in ends2):.4f}; end points within 0.002 of a printed place: {len(near)}")

# random configurations of five voters: does the 24-neighbour search on eps stop away from the minimum?
import random
random.seed(11)
V_SAVE, DV_SAVE = V, DV
stall_conf = 0
nconf = 40
worst = None
for conf in range(nconf):
    V = [(random.uniform(0, 10), random.uniform(0, 10)) for _ in range(5)]
    DV = [[math.hypot(V[i][0] - V[j][0], V[i][1] - V[j][1]) for j in range(5)] for i in range(5)]
    cen = (sum(v[0] for v in V) / 5, sum(v[1] for v in V) / 5)
    found = False
    for s0 in ((cen[0] + 3, cen[1] + 2), (cen[0] - 2, cen[1] + 3), (cen[0] + 1, cen[1] - 4)):
        e, fe = grid_search_5x5(eps, s0)
        e2, fe2 = fine_descent(eps, e, h0=0.01)
        if fe2 < fe - 1e-5:
            found = True
            if worst is None or fe - fe2 > worst[0]:
                worst = (fe - fe2, [tuple(round(c, 6) for c in v) for v in V], s0, e, fe, e2, fe2)
    stall_conf += found
V, DV = V_SAVE, DV_SAVE
print(f"   {nconf} random configurations of five voters in [0,10]^2, eps itself, 24 neighbours, 3 starts each:"
      f" in {stall_conf} configurations the search stopped where a 96-direction descent still gets lower by more than 1e-5")
if worst:
    print("      largest such case: voters", worst[1])
    print(f"      start ({worst[2][0]:.4f}, {worst[2][1]:.4f}); 24-neighbour search stops at ({worst[3][0]:.6f}, {worst[3][1]:.6f}) with eps {worst[4]:.6f};"
          f" from there the fine descent reaches ({worst[5][0]:.6f}, {worst[5][1]:.6f}) with eps {worst[6]:.6f}")
print(f"   summary: stops at a point that is not a local minimum: 24 neighbours, paper's voters: {st24};"
      f" 4 neighbours, paper's voters: {st4}; 24 neighbours, random voters: {stall_conf} of {nconf} configurations")
need(st24 + st4 + stall_conf >= 1, "(F5) some search with a fixed set of directions stops at a point that is not a local minimum of eps")

for k in sorted(COUNT):
    print(f"{COUNT[k]:7d} checks: {k}")
print("time %.1f s" % (time.time() - T0))
if FAIL:
    print("failed:", sorted(set(FAIL)))
    print("FAIL")
    sys.exit(1)
print("OK")
