"""J1a program 2: pc(n) for n <= 150 by a recursion that is not the folder's.

The folder counts multisets of primitive vectors sorted by slope (a knapsack over vectors, by columns in verify.py,
by rows in search.py) with the closed formula (1)/(2) of PROOF.md.  This program uses neither primitive vectors, nor
gcd, nor slopes, nor formula (1).  It counts convex lattice chains by Euclid's algorithm.

A chain is a convex decreasing polygonal line from (0, H) to (W, 0) with lattice break points; its colength is the
number of lattice points (x, y), 0 <= x < W, 0 <= y < c(x), i.e. sum over columns of ceil(c(x)).  Let
Q[w][h](t) = sum over chains of width w and height h of t^colength.  Three facts, each re-derived by hand:

 (S) shear.  If all edges are steeper than 1, c'(x) = c(x) - (W - x) is again a chain (slopes r - 1 > 0, same break
     columns, lattice break points), of width W and height H - W, every chain arises once, and since W - x is an
     integer, ceil(c(x)) = ceil(c'(x)) + W - x: colength = colength' + W(W + 1)/2.
 (T) transpose.  (x, y) -> (y, x) maps chains with all slopes < 1 onto chains with all slopes > 1, swaps width and
     height and keeps the colength (it maps the points below one chain onto the points below the other).
 (D) split.  Every chain is a steep part (slopes > 1), then k >= 0 edges (1, -1), then a flat part (slopes < 1).
     If the part after the steep one has height g, the columns of the steep part are each raised by g:
     colength = col(steep) + W_steep * g + col(rest); and k diagonal edges above a flat part of height b occupy
     k columns of heights b + k, ..., b + 1: col(rest) = k b + k(k + 1)/2 + col(flat).

So, with St[a][b] = t^(a(a+1)/2) Q[a][b - a] (steep, width a, height b) and Fl[a][b] = St[b][a],
    DF[a][b] = sum_k t^(k(k+1)/2 + k(b-k)) Fl[a-k][b-k],     Q[w][h] = sum t^(ws * g) St[ws][h - g] DF[w - ws][g],
and Q[0][0] = 1.  Each right side only needs Q at a smaller w + h.  A steep chain of width a has colength
>= a(a+1)/2, so only a <= 16 matters up to 150.

Polynomials are Python integers (one 64-bit slot per coefficient; every coefficient is a count of chains, below
2^40, so slots never overflow; this is checked).  Exact integer arithmetic only.

Checks: Q[w][h] against the concave partitions of n <= 26 listed from the definition and sorted by (lambda_1, number
of parts, n); pc(n) for n <= 150 against the folder's result.json (read as data) and, if a copy is given as
the second argument, the OEIS b-file; pc(n-1) <= pc(n) and N(n) <= (n+1) pc(n) for n <= 150.
"""

from __future__ import annotations

import json
import sys
import time
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

sys.setrecursionlimit(10000)
HERE = Path(__file__).resolve().parent
TOP = 150
SLOT = 64
MASK = (1 << (SLOT * (TOP + 1))) - 1
WIDE = 16  # a(a + 1)/2 <= 150 iff a <= 16
assert WIDE * (WIDE + 1) // 2 <= TOP < (WIDE + 1) * (WIDE + 2) // 2


def shift(p: int, s: int) -> int:
    return (p << (SLOT * s)) & MASK if s <= TOP else 0


def mul(p: int, q: int) -> int:
    return (p * q) & MASK


def coefficients(p: int) -> list[int]:
    return [(p >> (SLOT * m)) & ((1 << SLOT) - 1) for m in range(TOP + 1)]


@lru_cache(maxsize=None)
def q_poly(w: int, h: int) -> int:
    if w == 0 or h == 0:
        return 1 if w == h == 0 else 0
    if w + h - 1 > TOP:  # the w + h - 1 points on the axes lie below every chain
        return 0
    total = 0
    for ws in range(w + 1):
        for g in range(min(h, w - ws) + 1):  # the part with slopes <= 1 has height g <= its width w - ws
            if ws * g > TOP:
                break
            a = steep(ws, h - g)
            if a:
                b = diag_flat(w - ws, g)
                if b:
                    total += shift(mul(a, b), ws * g)
    return total


def steep(a: int, b: int) -> int:
    if a == 0:
        return 1 if b == 0 else 0
    if b <= a or a > WIDE:
        return 0
    return shift(q_poly(a, b - a), a * (a + 1) // 2)


def flat(a: int, b: int) -> int:
    return steep(b, a)


@lru_cache(maxsize=None)
def diag_flat(a: int, b: int) -> int:
    total = 0
    for k in range(min(a, b) + 1):
        f = flat(a - k, b - k)
        if f:
            total += shift(f, k * (k + 1) // 2 + k * (b - k))
    return total


def table() -> list[int]:
    steep_by_width = [1] + [shift(sum(q_poly(a, h) for h in range(1, TOP + 1)), a * (a + 1) // 2) for a in range(1, WIDE + 1)]
    flat_by_height = steep_by_width  # (T)
    rest_by_height = []
    for b in range(TOP + 1):
        rest_by_height.append(sum(shift(flat_by_height[b - k], k * (k + 1) // 2 + k * (b - k))
                                  for k in range(b + 1) if b - k <= WIDE))
    total = 0
    for ws in range(WIDE + 1):
        for g in range(TOP + 1):
            if ws * g > TOP:
                break
            total += shift(mul(steep_by_width[ws], rest_by_height[g]), ws * g)
    return coefficients(total)


# ---- the definition, for the two-parameter check ---------------------------------------------------------------------


def partitions(n: int, largest: int):
    if n == 0:
        yield ()
        return
    for first in range(min(n, largest), 0, -1):
        for rest in partitions(n - first, first):
            yield (first, *rest)


def concave(lam) -> bool:
    """No point of F in conv(generators) + quadrant; segment test with Fractions (as cert_in of program 1)."""
    rows = list(lam) + [0]
    gens = [(w, y) for y, w in enumerate(rows) if y == 0 or rows[y - 1] > w]
    for py, width in enumerate(lam):
        for px in range(width):
            for i, (a1, b1) in enumerate(gens):
                if b1 > py:
                    continue
                for a2, b2 in gens[i + 1:]:
                    top = min(py, b2)
                    if Fraction(a1) - Fraction((a1 - a2) * (top - b1), b2 - b1) <= px:
                        return False
    return True


def main() -> int:
    t0 = time.time()
    ok = True
    small = 26
    seen: dict[tuple[int, int], list[int]] = {}
    for n in range(small + 1):
        for lam in partitions(n, n):
            if concave(lam):
                key = (lam[0] if lam else 0, len(lam))
                seen.setdefault(key, [0] * (small + 1))[n] += 1
    compared = 0
    for w in range(0, small + 2):
        for h in range(0, small + 2):
            want = seen.get((w, h), [0] * (small + 1))
            if w <= WIDE:
                got = coefficients(q_poly(w, h))[: small + 1]
            elif h <= WIDE:
                got = coefficients(q_poly(h, w))[: small + 1]  # (T) for the whole chain
            else:
                continue
            compared += 1
            if got != want:
                print(f"FAIL: Q[{w}][{h}] = {got}, by definition {want}")
                ok = False
    print(f"Q[w][h] equals the count of concave partitions with lambda_1 = w and h parts, by the definition: "
          f"n <= {small}, {compared} pairs (w, h), {sum(map(sum, seen.values()))} partitions   [{time.time() - t0:.1f} s]")
    pc = table()
    biggest = max(max(coefficients(q_poly(w, h))) for w in range(WIDE + 1) for h in range(TOP + 1))
    if not (biggest < 2**40 and max(pc) < 2**40):
        print("FAIL: a slot may have overflowed")
        ok = False
    print(f"pc(n), n <= {TOP}, by the shear recursion; pc(150) = {pc[TOP]}; largest coefficient met {max(biggest, max(pc))}"
          f"   [{time.time() - t0:.1f} s]")
    record_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("problems/concave_partition_growth_constant/result.json")
    record = json.loads(record_path.read_text())
    if record["pc"] != pc or record["n_max"] != TOP:
        bad = [n for n in range(TOP + 1) if n >= len(record["pc"]) or record["pc"][n] != pc[n]]
        print(f"FAIL: result.json differs at n = {bad[:10]}")
        ok = False
    else:
        print("equal to the folder's result.json for all 0 <= n <= 150")
    if len(sys.argv) > 2:  # an optional copy of the OEIS b-file of A084913 (lines "n pc(n)")
        oeis_lines = [line.split() for line in Path(sys.argv[2]).read_text().splitlines()
                      if line.strip() and not line.startswith("#")]
        oeis = [int(v) for _, v in oeis_lines]
        if [int(i) for i, _ in oeis_lines] != list(range(TOP + 1)) or oeis != pc:
            print("FAIL: the OEIS b-file differs")
            ok = False
        else:
            print("equal to the OEIS b-file of A084913 (151 lines, n = 0..150)")
    running = 0
    for n in range(TOP + 1):
        running += pc[n]
        if running > (n + 1) * pc[n] or (n and pc[n - 1] > pc[n]):
            print(f"FAIL: Lemma 4 at n = {n}")
            ok = False
    print("pc(n - 1) <= pc(n) and N(n) <= (n + 1) pc(n) for n <= 150")
    if any(q_poly(w, h) != q_poly(h, w) for w in range(WIDE + 1) for h in range(WIDE + 1)):
        print("FAIL: Q[w][h] != Q[h][w]")
        ok = False
    else:
        print(f"Q[w][h] = Q[h][w] for w, h <= {WIDE} (conjugation: rows or columns give the same pc(n))")
    import math  # floating point from here on: evidence only, not part of OK/FAIL
    for n in (100, 150):
        print(f"  (float) ln pc({n}) / (n^(1/3) (ln n)^(2/3)) = {math.log(pc[n]) / (n ** (1 / 3) * math.log(n) ** (2 / 3)):.4f}")
    print("OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
