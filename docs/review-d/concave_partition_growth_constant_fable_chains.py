"""J1a program 3: attack Lemma 1, (1), (2), Lemma 1', Lemma 2 and Lemma 4 of PROOF.md from the definitions.

Nothing is imported from the repository.  Exact integers and Fractions only.  Lattice points "strictly below C" are
found by testing every point of a box against the chain (cross-multiplied), never by a column formula.

Part A, every partition lambda of n <= SMALL (concave or not):
  A1 the lower boundary C of conv(I) runs from (0, H) to (W, 0), its vertices are minimal generators, every edge has
     dx >= 1 and dy <= -1 (strictly negative, finite slope);
  A2 on the box [0, W + 2] x [0, H + 2] a lattice point is outside conv(I) (certified both ways, see below) exactly
     when x < W and y < c(x); this covers the points with x >= W or y >= H;
  A3 those points lie in F, and lambda is concave (no point of F in conv(I)) iff they are all of F;
  A4 for concave lambda: formula (1) on the multiset of primitive directions gives n; the points below the chain
     rebuilt from the sorted multiset give lambda back; different lambda give different multisets;
  A5 the multisets with n(k) = n by formula (1), listed by an own recursion, are as many as the concave partitions
     of n, each has exactly n points below its chain, and its Ferrers set is a concave partition of width sum u and
     height sum v whose chain is that multiset (the converse direction of Lemma 1);
  A6 Lemma 4: lambda concave => (lambda_1 + 1, lambda_2, ...) concave, the empty partition included; injective.
Part B, random chains (multisets of primitive vectors, multiplicities up to 4, u, v <= 14):
  B1 each edge, flattest first: it ends at height h_e and starts at h_e + v_e, and the columns it covers hold
     u h_e + (u v + u + v - 1)/2 points; total = formula (1) = direct count;
  B2 Lemma 1': area by the shoelace formula = (1/2) integral X_C^2 (X_C from its definition) = (1/2) sum over ordered
     pairs of u_e u_e' min(r_e, r_e'); n = that + sum (u + v - 1)/2;
  B3 Lemma 2: area <= n; and for random rational points strictly below C the floor point is strictly below C;
  B4 the set I of lattice points on or above C: its complement is a Ferrers set, concave by the definition.
Part C: identity (2) for all coprime u, v <= 80, and that it FAILS for some non-coprime pair (so gcd = 1 is needed).
Part D, the tests can fail: three wrong readings must be noticed (h_e taken as the START height of the edge; a
  lattice point ON the chain counted as below it; multiplicity handled as one edge (k u, k v) in formula (1)).

Certificates for "p in conv(I)" (I = generators + N^2, conv(I) = conv(generators) + quadrant):
  IN: a rational point of a segment between two generators that is <= p;   OUT: w > 0 with w.g >= c for every
  generator g and w.p < c.  Exactly one must hold for every tested point.
"""

from __future__ import annotations

import random
import time
from fractions import Fraction
from math import gcd

SMALL = 27


def partitions(n: int, largest: int):
    if n == 0:
        yield ()
        return
    for first in range(min(n, largest), 0, -1):
        for rest in partitions(n - first, first):
            yield (first, *rest)


def min_generators(lam):
    rows = list(lam) + [0]
    return [(w, y) for y, w in enumerate(rows) if y == 0 or rows[y - 1] > w]


def cert_in(p, gens) -> bool:
    px, py = p
    if any(a <= px and b <= py for a, b in gens):
        return True
    for i, (a1, b1) in enumerate(gens):
        if b1 > py:
            continue
        for a2, b2 in gens[i + 1:]:
            top = min(py, b2)
            if Fraction(a1) - Fraction((a1 - a2) * (top - b1), b2 - b1) <= px:
                return True
    return False


def valid_lines(gens):
    out = [((1, 0), min(a for a, _ in gens)), ((0, 1), min(b for _, b in gens))]
    for i, (a1, b1) in enumerate(gens):
        for a2, b2 in gens[i + 1:]:
            w = (b2 - b1, a1 - a2)
            c = w[0] * a1 + w[1] * b1
            if all(w[0] * a + w[1] * b >= c for a, b in gens):
                out.append((w, c))
    return out


def in_hull(p, gens, lines) -> bool:
    a = cert_in(p, gens)
    b = any(w[0] * p[0] + w[1] * p[1] < c for w, c in lines)
    assert a != b, f"certificates at {p}, generators {gens}"
    return a


def lower_hull(gens):
    hull = []
    for p in sorted(gens):
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) <= 0:
                hull.pop()
            else:
                break
        hull.append(p)
    return hull


def below(p, verts) -> bool:
    """Strictly below the chain with vertices verts, from (0, H) to (W, 0): x < W and y < c(x)."""
    x, y = p
    if not verts or x >= verts[-1][0]:
        return False
    for (x1, y1), (x2, y2) in zip(verts, verts[1:]):
        if x1 <= x < x2:
            return (y - y1) * (x2 - x1) < (y2 - y1) * (x - x1)
    raise AssertionError("column not covered")


def vertices(chain):
    """Break points of the chain of a multiset of primitive vectors: steepest first from (0, H)."""
    es = sorted(chain, key=lambda e: Fraction(e[1], e[0]), reverse=True)
    x, y = 0, sum(v for _, v in es)
    out = [(x, y)]
    for u, v in es:
        x, y = x + u, y - v
        out.append((x, y))
    assert y == 0
    return out


def points_below(verts):
    if len(verts) < 2:
        return set()
    width, height = verts[-1][0], verts[0][1]
    return {(x, y) for x in range(width + 1) for y in range(height + 1) if below((x, y), verts)}


def formula_1(chain, start_height: bool = False, merged: bool = False) -> Fraction:
    es = sorted(chain, key=lambda e: Fraction(e[1], e[0]))  # flattest first
    if merged:  # wrong reading: one edge (k u, k v) per distinct vector
        es = sorted({(u * chain.count((u, v)), v * chain.count((u, v))) for u, v in chain}, key=lambda e: Fraction(e[1], e[0]))
    total, h = Fraction(0), 0
    for u, v in es:
        base = h + v if start_height else h
        total += u * base + Fraction(u * v + u + v - 1, 2)
        h += v
    return total


def primitive_edges(verts):
    out = []
    for (x1, y1), (x2, y2) in zip(verts, verts[1:]):
        g = gcd(x2 - x1, y1 - y2)
        out += [((x2 - x1) // g, (y1 - y2) // g)] * g
    return out


def multisets_by_formula(top: int):
    """All multisets of primitive vectors with n(k) <= top, n(k) from formula (1), added flattest first."""
    vecs = sorted(((u, v) for u in range(1, top + 1) for v in range(1, top + 1)
                   if gcd(u, v) == 1 and u * v + u + v - 1 <= 2 * top), key=lambda e: Fraction(e[1], e[0]))
    out = {m: [] for m in range(top + 1)}

    def grow(start, chain, h, m):
        out[m].append(tuple(chain))
        for i in range(start, len(vecs)):
            u, v = vecs[i]
            cost = u * h + (u * v + u + v - 1) // 2
            if m + cost <= top:
                chain.append((u, v))
                grow(i, chain, h + v, m + cost)
                chain.pop()

    grow(0, [], 0, 0)
    return out


def ferrers(lam):
    return {(x, y) for y, w in enumerate(lam) for x in range(w)}


def partition_from(cells):
    """The partition whose Ferrers set is cells, or None if cells is not a down-set."""
    if any((x > 0 and (x - 1, y) not in cells) or (y > 0 and (x, y - 1) not in cells) for x, y in cells):
        return None
    rows = {}
    for x, y in cells:
        rows[y] = rows.get(y, 0) + 1
    return tuple(rows[y] for y in sorted(rows))


def concave_def(lam) -> bool:
    gens = min_generators(lam)
    lines = valid_lines(gens)
    return not any(in_hull(p, gens, lines) for p in ferrers(lam))


def part_a() -> list[int]:
    by_formula = multisets_by_formula(SMALL)
    counts = []
    for n in range(SMALL + 1):
        chains = {}
        for lam in partitions(n, n):
            width, height = (lam[0] if lam else 0), len(lam)
            gens = min_generators(lam)
            lines = valid_lines(gens)
            hull = lower_hull(gens)
            # A1
            assert hull[0] == (0, height) and hull[-1] == (width, 0), lam
            assert all(p in gens for p in hull), lam
            assert all(x2 - x1 >= 1 and y2 - y1 <= -1 for (x1, y1), (x2, y2) in zip(hull, hull[1:])), lam
            # A2
            cells = ferrers(lam)
            under = set()
            for x in range(width + 3):
                for y in range(height + 3):
                    outside = not in_hull((x, y), gens, lines)
                    assert outside == below((x, y), hull), (lam, x, y)
                    if outside:
                        under.add((x, y))
            # A3
            assert under <= cells, lam
            is_concave = not any(in_hull(p, gens, lines) for p in cells)
            assert is_concave == (under == cells), lam
            if not is_concave:
                continue
            # A4
            chain = tuple(sorted(primitive_edges(hull)))
            assert formula_1(list(chain)) == n, lam
            assert partition_from(points_below(vertices(list(chain)))) == lam, lam
            assert chain not in chains, lam
            chains[chain] = lam
            # A6
            bigger = (lam[0] + 1, *lam[1:]) if lam else (1,)
            assert concave_def(bigger), lam
        # A5
        assert len(by_formula[n]) == len(chains), (n, len(by_formula[n]), len(chains))
        for chain in by_formula[n]:
            verts = vertices(list(chain))
            cells = points_below(verts)
            assert len(cells) == n, chain
            lam = partition_from(cells)
            assert lam is not None and concave_def(lam), chain
            assert (lam[0] if lam else 0) == sum(u for u, _ in chain) and len(lam) == sum(v for _, v in chain), chain
            assert chains[tuple(sorted(chain))] == lam, chain
        counts.append(len(chains))
    return counts


def random_chain(rng, size=14, kinds=6, copies=4):
    chain = []
    for _ in range(rng.randint(0, kinds)):
        while True:
            u, v = rng.randint(1, size), rng.randint(1, size)
            if gcd(u, v) == 1:
                break
        chain += [(u, v)] * rng.randint(1, copies)
    return chain


def x_of(chain, s: Fraction) -> int:
    return sum(u for u, v in chain if Fraction(v, u) > s)


def part_b(rounds: int) -> tuple[int, dict[str, int]]:
    rng = random.Random(9)
    noticed = {"start height": 0, "on the chain": 0, "merged copies": 0}
    biggest = 0
    for _ in range(rounds):
        chain = random_chain(rng)
        verts = vertices(chain)
        width, height = verts[-1][0], verts[0][1]
        cells = points_below(verts)
        n = len(cells)
        biggest = max(biggest, n)
        # B1
        es = sorted(chain, key=lambda e: Fraction(e[1], e[0]))
        h, x_end = 0, width
        for u, v in es:  # flattest first: from the right end of the chain
            x0 = x_end - u
            here = sum(1 for (x, y) in cells if x0 <= x < x_end)
            assert here == u * h + Fraction(u * v + u + v - 1, 2), (chain, u, v)
            # the edge runs from (x0, h + v) to (x_end, h): both ends are on the chain
            for px, py in ((x0, h + v), (x_end, h)):
                assert not below((px, py), verts) and (py == 0 or below((px, py - 1), verts) or px == width), chain
            h, x_end = h + v, x0
        assert x_end == 0 and h == height
        assert formula_1(chain) == n, chain
        noticed["start height"] += formula_1(chain, start_height=True) != n
        on_chain = sum(1 for x in range(width) for y in range(height + 1)
                       if not below((x, y), verts) and (y == 0 or below((x, y - 1), verts)) and (x, y) != (0, height)
                       and any((y - y1) * (x2 - x1) == (y2 - y1) * (x - x1) and x1 <= x <= x2 for (x1, y1), (x2, y2) in zip(verts, verts[1:])))
        noticed["on the chain"] += on_chain > 0  # counting them as "below" would change the count
        noticed["merged copies"] += formula_1(chain, merged=True) != n
        # B2
        area2 = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(verts, verts[1:]))  # origin, then the chain reversed
        area = Fraction(-area2, 2)
        slopes = sorted({Fraction(v, u) for u, v in chain})
        integral, prev = Fraction(0), Fraction(0)
        for r in slopes:
            mid = (prev + r) / 2
            value = x_of(chain, mid)
            assert value == x_of(chain, prev)  # X_C is constant on [prev, r)
            integral += value * value * (r - prev)
            prev = r
        assert x_of(chain, prev) == 0
        pairs = sum(u1 * u2 * min(Fraction(v1, u1), Fraction(v2, u2)) for u1, v1 in chain for u2, v2 in chain)
        assert area == integral / 2 == pairs / 2, chain
        assert n == integral / 2 + sum(Fraction(u + v - 1, 2) for u, v in chain), chain
        # B3
        assert area <= n, chain
        for _ in range(20):
            if not chain:
                break
            s = Fraction(rng.randint(0, 60 * width), 60)
            t = Fraction(rng.randint(0, 60 * height), 60)
            if s >= width:
                continue
            for (x1, y1), (x2, y2) in zip(verts, verts[1:]):
                if x1 <= s < x2:
                    under = (t - y1) * (x2 - x1) < (y2 - y1) * (s - x1)
            if under:
                assert below((s.numerator // s.denominator, t.numerator // t.denominator), verts), chain
        # B4
        lam = partition_from(cells)
        assert lam is not None and sum(lam) == n, chain
        if n <= 400:
            assert concave_def(lam), chain
            assert sorted(primitive_edges(lower_hull(min_generators(lam)))) == sorted(chain), chain
    return biggest, noticed


def part_c(top: int) -> int:
    done = 0
    for u in range(1, top + 1):
        for v in range(1, top + 1):
            lhs = sum(-((-v * i) // u) for i in range(1, u + 1))
            if gcd(u, v) == 1:
                assert 2 * lhs == u * v + u + v - 1, (u, v)
                assert 2 * sum(v * i // u for i in range(1, u)) == (u - 1) * (v - 1), (u, v)
                done += 1
            else:
                assert 2 * lhs == u * v + u + v - gcd(u, v), (u, v)  # so (2) fails exactly when gcd > 1
    return done


def main() -> int:
    t0 = time.time()
    try:
        counts = part_a()
        print(f"Part A (A1-A6), every partition of n <= {SMALL}: passed; concave counts {counts}   [{time.time() - t0:.1f} s]")
        biggest, noticed = part_b(1200)
        print(f"Part B (B1-B4), 1200 random chains, colength up to {biggest}: passed   [{time.time() - t0:.1f} s]")
        print(f"Part D, wrong readings noticed on this many of the 1200 chains: {noticed}")
        assert all(noticed.values()), "a wrong reading was never noticed"
        done = part_c(80)
        print(f"Part C, (2) and sum floor(v i/u) = (u-1)(v-1)/2 for the {done} coprime pairs u, v <= 80; for gcd = g the sum is"
              f" (uv + u + v - g)/2, so (2) needs gcd = 1")
    except AssertionError as error:
        print(f"FAIL: {error}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
