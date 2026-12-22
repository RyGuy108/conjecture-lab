"""Independent check of halving_lines_lower (review by account D).

Method: allowable-sequence sweep, not side counting. Order the points by projection onto a
rotating direction; each time the direction becomes perpendicular to a pair, those two points,
adjacent in the order, swap. A swap of positions r, r+1 (0-based) means r points lie on one
side of the line and n-2-r on the other. Directions are compared by integer cross products.
General position is re-derived: no three pairwise swaps may share a direction through a common
point, and every swapping pair must be adjacent when it swaps.

Also recomputes the structural numbers the paper states (k-edge vectors, crossings by counting
convex quadruples, hull layers, halving-graph degrees, coordinate ranges).

Run: python3 docs/review-d/halving_lines_lower_check.py [result.json]
"""

import json
import sys
from functools import cmp_to_key
from itertools import combinations, groupby
from math import comb
from pathlib import Path


class Bad(Exception):
    pass


def sweep(pts):
    """Return (k-edge vector E_0..E_{n//2-1}, list of halving pairs)."""
    n = len(pts)
    if any(type(c) is not int for p in pts for c in p) or any(len(p) != 2 for p in pts):
        raise Bad("non-integer point")
    if len({tuple(p) for p in pts}) != n:
        raise Bad("repeated point")
    # initial order: by (x, y). Events: normalised edge vectors in the half plane
    # dx > 0 or (dx == 0 and dy > 0), taken in increasing slope (vertical last).
    order = sorted(range(n), key=lambda i: (pts[i][0], pts[i][1]))
    pos = [0] * n
    for r, i in enumerate(order):
        pos[i] = r
    events = []
    for a, b in combinations(range(n), 2):
        i, j = sorted((a, b), key=lambda t: pos[t])
        events.append((pts[j][0] - pts[i][0], pts[j][1] - pts[i][1], a, b))

    def cmp(e, f):
        c = e[0] * f[1] - e[1] * f[0]
        return -1 if c > 0 else (1 if c < 0 else 0)

    events.sort(key=cmp_to_key(cmp))
    E = [0] * (n // 2)
    halving = []
    for _, grp in groupby(events, key=cmp_to_key(cmp)):
        used = set()
        swaps = []
        for _, _, a, b in grp:
            if a in used or b in used:
                raise Bad("three collinear points")
            used |= {a, b}
            if abs(pos[a] - pos[b]) != 1:
                raise Bad(f"pair {pts[a]} {pts[b]} not adjacent: collinear points")
            swaps.append((a, b))
        for a, b in swaps:
            r = min(pos[a], pos[b])
            k = min(r, n - 2 - r)
            E[k] += 1
            if k == (n - 2) // 2:
                halving.append((a, b))
            order[pos[a]], order[pos[b]] = b, a
            pos[a], pos[b] = pos[b], pos[a]
    assert sum(E) == comb(n, 2)
    assert order == sorted(range(n), key=lambda i: (-pts[i][0], -pts[i][1]))
    return E, halving


def orient(a, b, c):
    d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return (d > 0) - (d < 0)


def inside(p, a, b, c):
    return orient(a, b, p) == orient(b, c, p) == orient(c, a, p)


def crossings(pts):
    """Convex quadrilaterals = 4-subsets with no point inside the triangle of the others."""
    cnt = 0
    for q in combinations(pts, 4):
        if not any(inside(q[i], *(q[:i] + q[i + 1:])) for i in range(4)):
            cnt += 1
    return cnt


def hull(pts):
    s = sorted(pts)

    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and orient(h[-2], h[-1], p) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]

    return s if len(s) < 3 else half(s) + half(s[::-1])


def layers(pts):
    out, rest = [], list(pts)
    while rest:
        h = hull(rest)
        out.append(len(h))
        rest = [p for p in rest if p not in h]
    return out


def main(argv):
    root = Path(__file__).resolve().parents[2]
    path = Path(argv[0]) if argv else root / "problems/halving_lines_lower/result.json"
    try:
        ws = json.loads(path.read_text())["witnesses"]
        if not ws:
            raise Bad("no witnesses")
        for w in ws:
            n, claim = w["n"], w["halving_lines"]
            pts = [tuple(p) for p in w["points"]]
            if type(n) is not int or type(claim) is not int or len(pts) != n:
                raise Bad("bad n or count field")
            E, hal = sweep(pts)
            if len(hal) != claim:
                raise Bad(f"n={n}: claimed {claim}, counted {len(hal)}")
            h = hull(list(pts))
            deg = [sum(i in e for e in hal) for i in range(n)]
            hist = {d: deg.count(d) for d in sorted(set(deg))}
            cr = crossings(pts)
            identity = 3 * comb(n, 4) - sum(k * (n - k - 2) * E[k] for k in range(n // 2))
            assert cr == identity
            inner = [p for p in pts if p not in h]
            print(f"n={n} halving={len(hal)} E={E}")
            print(f"  crossings={cr} hull={len(h)} layers={layers(pts)} degrees={hist}")
            print(f"  hull degrees={[deg[pts.index(p)] for p in h]} max|coord|={max(abs(c) for p in pts for c in p)}")
            print(f"  non-hull box x=[{min(p[0] for p in inner)},{max(p[0] for p in inner)}]"
                  f" y=[{min(p[1] for p in inner)},{max(p[1] for p in inner)}]")
    except (Bad, KeyError, ValueError, TypeError, OSError) as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
