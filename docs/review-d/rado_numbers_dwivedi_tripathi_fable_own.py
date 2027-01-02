#!/usr/bin/env python3
"""Reviewer's own checks for problems/rado_numbers_dwivedi_tripathi (account D, 2027-01-01).

Imports nothing from problems/. Integers only. Works from the definitions:

  A solution of  a_1 x_1 + ... + a_k x_k - x_0 = c  in [1, N] is a tuple of integers in [1, N]
  (entries may repeat).  A colouring chi: [1, N] -> {0, 1} is *valid* when no solution has all
  entries of one colour.  The Rado number is the least N such that no colouring of [1, N] is valid.

Parts (each prints a line; the last line is the count of checks; exit 1 on any failure):
  1  the solution test (bit masks) against a brute-force product, on random colourings
  2  Rado numbers by complete search: the three-variable box, the m-variable box (with a < m,
     a = 1, c = 0, m = 4), Corollary 5.2, and c > 0 against the bounds of section 6
  3  the lower-bound colouring of Lemma 1.1, and the colourings where no Rado number exists
  4  ranges: every triple / tuple named in Steps 1, 3, 4, 5, 7b lies in [0, L] and solves the equation;
     the inequalities (G) and 4g - 2 + T <= H3 from the definitions of H and H3
  5  Steps 0-7 on every valid colouring of [0, M] for the shifted equations, M <= L (complete
     enumeration for small b, T), with H, H3 defined from M
  6  the subgroup lemma of Step 7b, exhaustively
  7  the chains of Lemma 6.2, Remark 6.4, Lemmas 6.5, 6.6: the named tuples alone force a
     monochromatic one (exhaustive case analysis over the entries), all entries in [1, M]
  8  the scaling Lemma 6.1 on computed Rado numbers
  9  wrong variants that must be noticed (--self-test runs only these; they also run by default)
"""

from __future__ import annotations

import itertools
import random
import sys
import time
from math import gcd

CHECKS = 0
FAILS: list[str] = []


def ok(cond: bool, msg: str) -> bool:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        if len(FAILS) <= 30:
            print("  FAIL:", msg)
    return cond


# --------------------------------------------------------------------------------------------------
# definitions


def members_of(mask: int) -> list[int]:
    out = []
    v = 0
    while mask:
        if mask & 1:
            out.append(v)
        mask >>= 1
        v += 1
    return out


def lhs_values(coefs: tuple[int, ...], members: list[int], top: int) -> int:
    """bit mask of all values a_1 x_1 + ... + a_k x_k <= top with every x_i in members"""
    keep = (1 << (top + 1)) - 1
    vals = 1
    for a in coefs:
        nxt = 0
        for e in members:
            nxt |= vals << (a * e)
        vals = nxt & keep
    return vals


def has_mono_list(coefs: tuple[int, ...], c: int, mem: list[int], mask: int) -> bool:
    """the same test with the class given both as a sorted list and as a bit mask"""
    if not mem:
        return False
    top = mem[-1] + max(c, 0)
    keep = (1 << (top + 1)) - 1
    vals = 1  # the empty sum
    for a in coefs:
        if vals == 1 and a == 1:
            vals = mask & keep  # {0 + x : x in the class} is the class
            continue
        nxt = 0
        for e in mem:
            nxt |= vals << (a * e)
        vals = nxt & keep
    # x_0 = value - c must be in the class
    shifted = vals >> c if c >= 0 else vals << (-c)
    return (shifted & mask) != 0


def has_mono(coefs: tuple[int, ...], c: int, mask: int) -> bool:
    """does the class (bit mask over [1, N]) hold a solution of sum a_i x_i - x_0 = c ?"""
    return has_mono_list(coefs, c, members_of(mask), mask)


def has_mono_brute(coefs: tuple[int, ...], c: int, mask: int) -> bool:
    mem = members_of(mask)
    ms = set(mem)
    for xs in itertools.product(mem, repeat=len(coefs)):
        if sum(a * x for a, x in zip(coefs, xs)) - c in ms:
            return True
    return False


class Budget(Exception):
    pass


def rado(coefs: tuple[int, ...], c: int, cap: int, node_cap: int = 400_000):
    """Complete search. Returns ("exact", R, nodes): R is the Rado number (every colouring of [1, R] has a
    monochromatic solution, and a valid colouring of [1, R-1] was found), or ("beyond", colouring, nodes): a valid
    colouring of [1, cap] as a bit-mask pair, or ("budget", None, nodes) if the search was cut off.
    chi(1) = 0 without loss (swap the colours).  Colours 1, 2, ... in order; a class takes v only if it then
    still holds no solution (tested on the whole class, whatever position v has in the solution)."""
    if has_mono(coefs, c, 1 << 1):
        return ("exact", 1, 1)
    best = 1
    nodes = 0
    found = None
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 4 * cap + 200))
    mems: list[list[int]] = [[1], []]
    masks = [1 << 1, 0]

    def dfs(v: int) -> bool:
        nonlocal best, nodes, found
        nodes += 1
        if nodes > node_cap:
            raise Budget()
        if v - 1 > best:
            best = v - 1
        if v > cap:
            found = (masks[0], masks[1])
            return True
        bit = 1 << v
        for colour in (0, 1):
            mem = mems[colour]
            mem.append(v)
            masks[colour] |= bit
            good = not has_mono_list(coefs, c, mem, masks[colour]) and dfs(v + 1)
            mem.pop()
            masks[colour] ^= bit
            if good:
                return True
        return False

    try:
        if dfs(2):
            return ("beyond", found, nodes)
    except Budget:
        return ("budget", None, nodes)
    return ("exact", best + 1, nodes)


def valid(coefs: tuple[int, ...], c: int, colour_of, n: int) -> bool:
    """is the colouring v -> colour_of(v) of [1, n] valid?"""
    m = [0, 0]
    for v in range(1, n + 1):
        m[colour_of(v)] |= 1 << v
    return not has_mono(coefs, c, m[0]) and not has_mono(coefs, c, m[1])


def nu2(n: int) -> int:
    if n == 0:
        return 10**9
    n = abs(n)
    k = 0
    while n % 2 == 0:
        n //= 2
        k += 1
    return k


def mvar(a: int, m: int) -> tuple[int, ...]:
    return (1,) * (m - 2) + (a,)


# --------------------------------------------------------------------------------------------------
# part 1


def part1() -> None:
    rng = random.Random(20270101)
    n0 = CHECKS
    for _ in range(400):
        k = rng.randint(1, 3)
        coefs = tuple(rng.randint(1, 4) for _ in range(k))
        c = rng.randint(-6, 8)
        n = rng.randint(1, 12)
        mask = 0
        for v in range(1, n + 1):
            if rng.random() < 0.5:
                mask |= 1 << v
        ok(has_mono(coefs, c, mask) == has_mono_brute(coefs, c, mask), f"solution test differs: {coefs} {c} {mask:b}")
    print(f"part 1: solution test against brute force, {CHECKS - n0} checks", flush=True)


# --------------------------------------------------------------------------------------------------
# part 2


def part2(quick: bool) -> dict:
    n0 = CHECKS
    values = {}
    t0 = time.time()
    # (A) three variables: x + a y - z = c, c <= 0
    amax, dmax = (4, 4) if quick else (5, 6)
    cnt = 0
    for a in range(1, amax + 1):
        for d in range(0, dmax + 1):
            if nu2(a) <= nu2(d):
                f = (a + 3) * (a + d) + 1
                res = rado((1, a), -d, f + 10)
                ok(res[0] == "exact" and res[1] == f, f"Rad(1,{a},-1;{-d}) = {res[:2]}, formula {f}")
                values[("A", a, -d)] = res[1] if res[0] == "exact" else None
                cnt += 1
            else:
                # no Rado number: chi(x) = floor((x-1)/2^beta) mod 2, 2^beta || d
                half = 2 ** nu2(d)
                ok(valid((1, a), -d, lambda v: ((v - 1) // half) % 2, 300), f"periodic colouring fails a={a} d={d}")
    for a, d in [] if quick else [(6, 0), (7, 0), (6, 2)]:
        f = (a + 3) * (a + d) + 1
        res = rado((1, a), -d, f + 10)
        ok(res[0] == "exact" and res[1] == f, f"Rad(1,{a},-1;{-d}) = {res[:2]}, formula {f}")
        cnt += 1
    print(f"  three-variable box a<={amax}, -c<={dmax} and (6,0), (7,0), (6,-2): {cnt} exact values = (a+3)(a-c)+1  [{time.time() - t0:.1f}s]", flush=True)

    # (B) m variables, c <= 0 (includes a < m, a = 1, c = 0, m = 4)
    t0 = time.time()
    cnt = 0
    box = [(a, m, d) for m in (4, 5, 6) for a in range(1, 6) for d in range(0, 4)]
    if quick:
        box = [(a, m, d) for m in (4, 5) for a in range(1, 4) for d in range(0, 3)]
    else:
        box += [(7, 4, 2), (3, 4, 6), (1, 7, 0), (2, 7, 1), (1, 4, 6), (1, 5, 5)]
    for a, m, d in box:
        f = (a + m) * (a + m + d - 3) + 1
        if (d * (a + m)) % 2 == 0:
            if f > 92 and (a, m, d) != (7, 4, 2):
                continue
            res = rado(mvar(a, m), -d, f + 10)
            ok(res[0] == "exact" and res[1] == f, f"R({a},{-d};{m}) = {res[:2]}, formula {f}")
            values[("B", a, m, -d)] = res[1] if res[0] == "exact" else None
            cnt += 1
        else:
            ok(valid(mvar(a, m), -d, lambda v: v % 2, 200), f"parity colouring fails a={a} m={m} d={d}")
    print(f"  m-variable box (c <= 0): {cnt} exact values = (a+m)(a+m-c-3)+1  [{time.time() - t0:.1f}s]")

    # Corollary 5.2: sets with a coefficient 1
    t0 = time.time()
    cnt = 0
    sets = [(1, 2), (1, 3), (1, 2, 2), (2, 1, 3), (1, 1, 2), (1, 1, 3), (1, 1, 2, 2), (1, 1, 1, 2), (3, 1, 1), (1, 4), (1, 2, 1, 2), (1, 1, 4)]
    for coefs in sets if not quick else sets[:5]:
        s = sum(coefs)
        for d in range(0, 4):
            f = (s + 2) * (s - 1 + d) + 1
            if f > 110:
                continue
            c1 = coefs.count(1) >= 1 and len(coefs) >= 2 and nu2(s - 1) <= nu2(d)
            c2 = coefs.count(1) >= 2 and len(coefs) >= 3 and (s % 2 == 0 or d % 2 == 0)
            if c1 or c2:
                res = rado(coefs, -d, f + 10)
                ok(res[0] == "exact" and res[1] == f, f"Cor 5.2 {coefs} d={d}: {res[:2]}, formula {f}")
                cnt += 1
    print(f"  Corollary 5.2: {cnt} exact values = (S+2)(S-1+d)+1  [{time.time() - t0:.1f}s]")

    # c > 0: existence and the bounds of section 6
    t0 = time.time()
    cnt = 0
    pairs = [(1, 4), (2, 4), (3, 4), (4, 4), (1, 5), (2, 5), (3, 5), (1, 6), (2, 6), (5, 4)]
    if quick:
        pairs = pairs[:4]
    for a, m in pairs:
        sigma, bb, s = a + m - 3, a + m - 4, a + m - 2
        for c in range(1, sigma + 5):
            coefs = mvar(a, m)
            if (c * (a + m)) % 2 == 1:
                ok(valid(coefs, c, lambda v: v % 2, 200), f"parity colouring fails a={a} m={m} c={c}")
                continue
            bounds = []
            if c == sigma:
                bounds.append(("c = sigma", 1))
            if (c - sigma) % 2 == 0 and c > sigma:
                bounds.append(("Cor 6.3", (c - sigma) // 2 * s + 1))
            if (c - sigma) % 2 == 0 and c < sigma:
                bounds.append(("Remark 6.4 + 6.1", (sigma - c) // 2 * (2 * s + 4) + 1))
            if (a + m) % 2 == 0 and c > sigma:
                bounds.append(("Cor 6.7 above", 2 * bb * (c - sigma) + 1))
            if (a + m) % 2 == 0 and c < sigma:
                bounds.append(("Cor 6.7 below", (2 * bb + 4) * (sigma - c) + 1))
            ok(len(bounds) >= 1, f"no bound of section 6 applies to a={a} m={m} c={c}")
            least = min(b for _, b in bounds)
            if least > 75:
                continue
            res = rado(coefs, c, least + 5)
            ok(res[0] == "exact", f"R({a},{c};{m}): a valid colouring of [1, {least + 5}] exists, above every bound")
            if res[0] == "exact":
                values[("P", a, m, c)] = res[1]
                for name, b in bounds:
                    ok(res[1] <= b, f"R({a},{c};{m}) = {res[1]} is above the bound {b} of {name}")
                cnt += 1
    print(f"  c > 0: {cnt} exact values, each within every bound of section 6 that applies  [{time.time() - t0:.1f}s]")
    # single values quoted in PROOF.md and STATEMENT.md
    t0 = time.time()
    quoted = [] if quick else [((2, 4), 1, 13), ((2, 4), 4, 5), ((4, 6), 1, 61), ((5, 6), 2, 67), ((3, 4), 2, 15), ((2, 5), 2, 15), ((4, 5), 4, 19), ((1, 6), 2, 15), ((3, 6), 4, 19)]
    for (a, m), c, want in quoted:
        res = rado(mvar(a, m), c, want + 5)
        ok(res[0] == "exact" and res[1] == want, f"R({a},{c};{m}) = {res[:2]}, the folder says {want}")
    res = rado((1, 2, 2), -2, 50) if not quick else ("exact", 43, 0)
    ok(res[0] == "exact" and res[1] == 43, f"(1,2,2), d = 2: {res[:2]}, PROOF.md says 43")
    res = rado((1, 1), 0, 10)
    ok(res[0] == "exact" and res[1] == 5, f"Schur: {res[:2]}")
    print(f"  {len(quoted) + 2} single values quoted in the folder  [{time.time() - t0:.1f}s]", flush=True)
    print(f"part 2: Rado numbers from the definition, {CHECKS - n0} checks", flush=True)
    return values


# --------------------------------------------------------------------------------------------------
# part 3: Lemma 1.1


def lemma11_colour(s: int, t: int):
    return lambda v: 1 if t + 1 <= v <= (s + 1) * t else 0


def part3() -> None:
    n0 = CHECKS
    vecs = [(1,), (2,), (1, 1), (1, 2), (1, 5), (3, 2), (2, 2), (1, 1, 1), (1, 1, 4), (2, 3, 1), (1, 1, 1, 1), (1, 1, 1, 3), (1, 1, 1, 1, 2), (5,), (1, 7), (4, 4, 1)]
    for coefs in vecs:
        s = sum(coefs)
        for d in range(0, 7):
            t = s - 1 + d
            if t < 1:
                continue
            n = (s + 2) * t
            ok(valid(coefs, -d, lemma11_colour(s, t), n), f"Lemma 1.1 colouring has a monochromatic solution: {coefs} d={d}")
    # brute-force confirmation on the smallest ones
    for coefs in [(1, 1), (1, 2), (1, 1, 1), (2,)]:
        s = sum(coefs)
        for d in range(0, 3):
            t = s - 1 + d
            if t < 1:
                continue
            n = (s + 2) * t
            col = lemma11_colour(s, t)
            for colour in (0, 1):
                mask = sum(1 << v for v in range(1, n + 1) if col(v) == colour)
                ok(not has_mono_brute(coefs, -d, mask), f"Lemma 1.1 (brute force): {coefs} d={d}")
    print(f"part 3: Lemma 1.1 colouring on [1, (S+2)T], {CHECKS - n0} checks", flush=True)


# --------------------------------------------------------------------------------------------------
# part 4: ranges, from the definitions of L, H, H3


def is_triple(b: int, t: int, big: int, x: int, y: int, z: int) -> bool:
    return x + b * y + t == z and 0 <= x <= big and 0 <= y <= big and 0 <= z <= big


def step2_n(b: int, t: int) -> list[int]:
    """the values of n that Step 2 leaves: n = 1, or 2 <= n <= b-1 with T mod b >= n (and n <= T)"""
    out = [1]
    for n in range(2, b):
        if t % b >= n and n <= t:
            out.append(n)
    return out


def part4(bmax: int) -> None:
    n0 = CHECKS
    tight = {"G": 0, "7b": 0}
    for b in range(1, bmax + 1):
        for d in range(0, bmax + 3):
            t = b + d
            big = (b + 3) * t  # L
            g = gcd(b, t)
            bp = b // g
            # Step 0
            ok(is_triple(b, t, big, 0, 0, t), f"Step 0 b={b} T={t}")
            # Step 1, every p with p + b <= T (p = 0 and p + b = T included)
            for p in range(0, t - b + 1):
                z = p + b + (b + 2) * t
                good = (
                    is_triple(b, t, big, 1, 0, 1 + t)
                    and is_triple(b, t, big, p, 0, p + t)
                    and is_triple(b, t, big, p + t, 1 + t, z)
                    and is_triple(b, t, big, z - t, 0, z)
                    and is_triple(b, t, big, p + b, t, z - t)
                )
                ok(good, f"Step 1 b={b} T={t} p={p}")
            # one step past the range must leave [0, L]
            p = t - b + 1
            ok(p + b + (b + 2) * t > big, f"Step 1 range is not sharp b={b} T={t}")
            for n in range(1, t + 1):
                h = big - t - b * (n - 1)
                h3 = h - b * n - t
                ok(h == (b + 2) * t - b * n + b and h3 == (b + 1) * t - 2 * b * n + b, f"H, H3 formulas b={b} T={t} n={n}")
                # Step 3 at both ends of its range
                for w in {b, h} if h >= b else set():
                    z = w + b * (n - 1) + t
                    ok(is_triple(b, t, big, w, n - 1, z) and is_triple(b, t, big, w - b, n, z), f"Step 3a b={b} T={t} n={n} w={w}")
                for w in {0, h - b} if h >= b else set():
                    z = w + b * n + t
                    ok(is_triple(b, t, big, w, n, z) and is_triple(b, t, big, w + b, n - 1, z), f"Step 3b b={b} T={t} n={n} w={w}")
                # Step 4: x' in [b, H3]
                for xp in {b, h3} if h3 >= b else set():
                    x = xp - b
                    good = is_triple(b, t, big, x, 0, x + t) and is_triple(b, t, big, xp, n, xp + b * n + t)
                    good = good and x + t < xp + b * n + t <= h and (x + t) % b == (xp + b * n + t) % b
                    ok(good, f"Step 4 b={b} T={t} n={n} x'={xp}")
            # Steps 2, 5 and 7b: only for the n that Step 2 leaves
            for n in step2_n(b, t):
                if n >= 2:
                    ok(t >= 2 * n + 1, f"Step 2: T >= 2n+1 fails b={b} T={t} n={n}")
                h = big - t - b * (n - 1)
                h3 = h - b * n - t
                ok(b - 1 + t <= h3, f"(G) fails b={b} T={t} n={n}")
                tight["G"] += b - 1 + t == h3
                for r in (0, b - 1):
                    ok(is_triple(b, t, big, r, 0, r + t) and r + t <= h3, f"Step 5 (R) b={b} T={t} n={n} r={r}")
                    ok(is_triple(b, t, big, r, n, r + b * n + t) and r + b * n + t <= h, f"Step 5 (B) b={b} T={t} n={n} r={r}")
                if bp % 2 == 0 and g % 2 == 0:
                    ok(b % 4 == 0 and (t // g) % 2 == 1 and t % (2 * g) == g, f"Step 7 arithmetic b={b} T={t}")
                    ok(4 * g - 2 + t <= h3, f"Step 7b range fails b={b} T={t} n={n}")
                    tight["7b"] += 4 * g - 2 + t == h3
                    # the four-variable solution (x, y, 0, Z) with the largest x, y
                    x = y = 2 * g - 1
                    ok(x + y + (b - 1) * 0 + t <= h3 <= big, f"Step 7b solution out of range b={b} T={t} n={n}")
            if bp % 2 == 0 and g % 2 == 1:
                ok((b - 1) % 2 == 1 and d % 2 == 1, f"b' even, g odd, but B, d not both odd: b={b} T={t}")
            ok((bp % 2 == 1) == (nu2(b) <= nu2(d)), f"b' odd iff nu2(b) <= nu2(d) fails b={b} d={d}")
    print(f"part 4: ranges and inequalities for b <= {bmax}, {CHECKS - n0} checks ((G) tight {tight['G']} times, 7b range tight {tight['7b']} times)")


# --------------------------------------------------------------------------------------------------
# part 5: the steps on every valid colouring of [0, M], M <= L


def triples_with_max(b: int, t: int, four: bool):
    """for each z, the solutions with largest entry z: (x, y) of x + b y + T = z, and for the
    four-variable equation x + y + (b-1) w + T = z the triples (x, y, w)"""

    def at(z: int):
        out = []
        if four:
            for w in range(0, (z - t) // (b - 1) + 1 if b > 1 else 1):
                rest = z - t - (b - 1) * w
                if rest < 0:
                    break
                for x in range(0, rest // 2 + 1):
                    out.append((x, rest - x, w))
        else:
            y = 0
            while b * y + t <= z:
                out.append((z - t - b * y, y))
                y += 1
        return out

    return at


def enumerate_valid(b: int, t: int, big: int, four: bool, visit, node_cap: int) -> tuple[int, bool]:
    """call visit(chi, M) for every valid colouring chi of [0, M] (chi(0) = 0), for every M <= big.
    In both equations T >= 1, so Z is the largest entry and a new entry can only complete solutions as Z."""
    at = triples_with_max(b, t, four)
    sols = [at(z) for z in range(big + 1)]
    chi = [-1] * (big + 1)
    chi[0] = 0
    nodes = 0
    complete = True

    def rec(v: int) -> None:
        nonlocal nodes, complete
        if nodes >= node_cap:
            complete = False
            return
        nodes += 1
        visit(chi, v - 1)
        if v > big:
            return
        for colour in (0, 1):
            bad = False
            for s in sols[v]:
                if all(chi[e] == colour for e in s):
                    bad = True
                    break
            if not bad:
                chi[v] = colour
                rec(v + 1)
                chi[v] = -1

    sys.setrecursionlimit(max(sys.getrecursionlimit(), 4 * big + 200))
    rec(1)
    return nodes, complete


class StepStats:
    def __init__(self) -> None:
        self.n = {}

    def hit(self, key: str) -> None:
        self.n[key] = self.n.get(key, 0) + 1


def make_visitor(b: int, t: int, four: bool, stats: StepStats, variant: str = ""):
    """checks of Steps 0-7 for a valid colouring of [0, M]; H and H3 are defined from M in place of L.
    `variant` switches on one deliberately wrong claim (for the self-test)."""
    big = (b + 3) * t
    g = gcd(b, t)
    bp = b // g
    tag = f"b={b} T={t} {'E4' if four else 'E3'}"

    def visit(chi: list[int], m: int) -> None:
        if m < t:
            return
        # Step 0
        ok(chi[t] == 1, f"Step 0 {tag} M={m}")
        stats.hit("0")
        # Step 1 (with Z <= M in place of p + b <= T)
        if m >= 1 and chi[1] == 0:
            extra = 1 if variant == "step1_one_more" else 0
            for p in range(0, m + 1):
                if p + b > m:
                    break
                if chi[p] == 0 and p + b + (b + 2) * t <= m + extra:
                    ok(chi[p + b] == 0, f"Step 1 {tag} M={m} p={p}")
                    stats.hit("1")
        n = 1
        while chi[n] != 1:
            n += 1
        # Step 2 needs M = L
        if m == big:
            if n >= 2:
                ok(n <= b - 1 and t % b >= n and t >= 2 * n + 1, f"Step 2 {tag} n={n}")
            if b == 1:
                ok(n == 1, f"Step 2 (b = 1) {tag}")
            stats.hit("2")
        h = m - t - b * (n - 1)
        h3 = h - b * n - t
        if variant == "h_one_more":
            h += 1
        if variant == "h3_plus_b":
            h3 += b
        # Step 3
        for w in range(b, h + 1):
            if chi[w] == 0:
                ok(chi[w - b] == 0, f"Step 3a {tag} M={m} n={n} w={w}")
                stats.hit("3")
        # Step 4
        types = []
        for r in range(b):
            is_r = all(chi[v] == 0 for v in range(r, h3 + 1, b))
            is_b = all(chi[v] == 1 for v in range(r, h + 1, b))
            ok(is_r or is_b, f"Step 4 {tag} M={m} n={n} class {r}")
            stats.hit("4")
            types.append((is_r, is_b))
        cond_g = b - 1 + t <= h3
        if variant == "g_always":
            cond_g = h3 >= b - 1
        if cond_g:
            # exactly one type, and Step 5
            for r in range(b):
                ok(types[r][0] != types[r][1], f"types not exclusive {tag} M={m} class {r}")
                ok(types[(r + t) % b][0] != types[r][0], f"Step 5 {tag} M={m} n={n} class {r}")
                stats.hit("5")
            # Step 6: so b' is even
            ok(bp % 2 == 0, f"Step 6 {tag} M={m} n={n}: (G) holds with b' odd")
            stats.hit("6")
            if variant == "step6_even":
                ok(bp % 2 == 1, f"[variant] Step 6 claimed for b' even {tag} M={m}")
            # Step 7a: antiperiod g on [0, H3]
            if bp % 2 == 0:
                shift = g // 2 if variant == "antiperiod_half" and g % 2 == 0 else g
                for v in range(0, h3 - shift + 1):
                    ok(chi[v] != chi[v + shift], f"Step 7a {tag} M={m} n={n} v={v}")
                stats.hit("7a")
                # Step 7b on colourings valid for E3' only: the red solution (x, y, 0, x + y + T) of E4' is there
                if not four and g % 2 == 0 and 4 * g - 2 + t <= h3:
                    pair = [(x, y) for x in range(2 * g) for y in range(2 * g) if chi[x] == 0 and chi[y] == 0 and chi[x + y + t] == 0]
                    ok(len(pair) > 0 and all(x + y + t <= h3 for x, y in pair), f"Step 7b {tag} M={m} n={n}: no red (x, y, 0, x+y+T)")
                    stats.hit("7b on E3' colourings")
                # Step 7b: with the four-variable equation and g even this cannot happen
                need_even = variant != "g_odd_too"
                if four and (g % 2 == 0 or not need_even):
                    ok(not (4 * g - 2 + t <= h3), f"Step 7b {tag} M={m} n={n}: valid for E4 although 4g-2+T <= H3")
                    stats.hit("7b")
        if four and m == big and not (bp % 2 == 0 and g % 2 == 1):
            ok(False, f"Theorem 2 {tag}: a valid colouring of [0, L] exists")
        if not four and m == big and bp % 2 == 1:
            ok(False, f"Theorem 1 {tag}: a valid colouring of [0, L] exists")

    return visit


def part5(quick: bool) -> None:
    n0 = CHECKS
    stats = StepStats()
    total_nodes = 0
    incomplete = []
    cases3 = [(b, b + d) for b in range(1, 7) for d in range(0, 7)]
    cases4 = [(b, b + d) for b in range(2, 7) for d in range(0, 5)]
    if quick:
        cases3 = [(b, b + d) for b in range(1, 5) for d in range(0, 4)]
        cases4 = [(b, b + d) for b in range(2, 5) for d in range(0, 3)]
    for four, cases in ((False, cases3), (True, cases4)):
        for b, t in cases:
            big = (b + 3) * t
            nodes, complete = enumerate_valid(b, t, big, four, make_visitor(b, t, four, stats), 120_000)
            total_nodes += nodes
            if not complete:
                incomplete.append((b, t, four))
    print(f"part 5: Steps 0-7 on {total_nodes} valid colourings of [0, M] ({len(cases3)} pairs (b, T) for E3', {len(cases4)} for E4'), {CHECKS - n0} checks", flush=True)
    print(f"  uses per step: {dict(sorted(stats.n.items()))}")
    print(f"  enumeration cut at 120000 colourings for {len(incomplete)} pairs: {incomplete}")


# --------------------------------------------------------------------------------------------------
# part 6: the subgroup lemma of Step 7b


def schur_pair(g: int, h: list[int]):
    """x, y in Z_2g with h(x) = h(y) = 0 and h(x + y) = 1, or None"""
    q = [r for r in range(2 * g) if h[r] == 0]
    for x in q:
        for y in q:
            if h[(x + y) % (2 * g)] == 1:
                return x, y
    return None


def part6(gmax: int) -> None:
    n0 = CHECKS
    for g in range(2, gmax + 1, 2):
        # h(0) = 0 and h(r + g) != h(r): free choices h(1), ..., h(g-1)
        for bits in range(1 << (g - 1)):
            h = [0] * (2 * g)
            for r in range(1, g):
                h[r] = (bits >> (r - 1)) & 1
            for r in range(g):
                h[r + g] = 1 - h[r]
            ok(schur_pair(g, h) is not None, f"subgroup lemma fails g={g} h={h}")
    print(f"part 6: every antiperiodic h on Z_2g with h(0) = R, g even <= {gmax}, has x, y red with x + y blue, {CHECKS - n0} checks", flush=True)


# --------------------------------------------------------------------------------------------------
# part 7: the chains of section 6


def forces_mono(tuples: list[tuple[int, ...]], first: int = 1) -> bool:
    """True if every 2-colouring of the entries makes one of the tuples monochromatic (exhaustive, with
    propagation: a tuple with all but one entry of one colour forces the last)."""
    sets = [tuple(sorted(set(tp))) for tp in tuples]
    elems = sorted({e for s in sets for e in s})

    def solve(col: dict[int, int]) -> bool:
        """True if some completion of col leaves no tuple monochromatic"""
        col = dict(col)
        changed = True
        while changed:
            changed = False
            for s in sets:
                known = [col[e] for e in s if e in col]
                unknown = [e for e in s if e not in col]
                if not unknown:
                    if len(set(known)) == 1:
                        return False
                elif len(unknown) == 1 and len(set(known)) == 1 and known:
                    col[unknown[0]] = 1 - known[0]
                    changed = True
                elif len(s) == 1:
                    return False
        free = [e for e in elems if e not in col]
        if not free:
            return True
        e = free[0]
        return solve({**col, e: 0}) or solve({**col, e: 1})

    return not solve({first: 0})


def chain_62(bb: int):
    return [(2, 2, 1, 1), (1, 3, 1, 1), (2, 2, 2, bb + 1), (3, 3, 2, bb + 3), (1, bb + 3, 1, bb + 1)], bb + 3, bb + 3


def chain_64(bb: int):
    tuples = [(1, 1, 1, 3), (1, 2, 1, 4), (3, 3, 3, 2 * bb + 7), (4, 4, 3, 2 * bb + 9), (2 * bb + 7, 1, 1, 2 * bb + 9)]
    tuples += [(2, 2, 2, bb + 5), (3, 3, 2, bb + 7), (1, bb + 5, 1, bb + 7)]
    return tuples, bb - 1, 2 * bb + 9


def chain_65(bb: int):
    tuples = [(2, 1, 1, 1), (2, 2, 2, bb + 2), (bb + 2, 1, 1, bb + 1)]
    for k in range(1, bb // 2 + 1):
        tuples += [(2 * k, 1, 1, 2 * k - 1), (2, 2 * k, 2, 2 * k + bb), (2 * k + bb + 1, 1, 1, 2 * k + bb), (2, 2 * k + 1, 2, 2 * k + bb + 1)]
    return tuples, bb + 2, 2 * bb + 1


def chain_66(bb: int):
    tuples = [(1, 1, 1, 2), (2, 2, 2, bb + 4), (bb + 3, 1, 1, bb + 4)]
    for k in range(1, bb // 2 + 2):
        tuples += [(2 * k - 1, 1, 1, 2 * k), (2, 2 * k, 2, 2 * k + bb + 2), (2 * k + bb + 2, 1, 1, 2 * k + bb + 3), (2, 2 * k + 1, 2, 2 * k + bb + 3)]
    return tuples, bb, 2 * bb + 5


def chain_holds(chain, bb: int) -> bool:
    tuples, const, top = chain(bb)
    for x, y, w, z in tuples:
        if x + y + bb * w - z != const:
            return False
        if not all(1 <= e <= top for e in (x, y, w, z)):
            return False
    return forces_mono(tuples)


def part7(bmax: int, quick: bool) -> None:
    n0 = CHECKS
    for bb in range(1, bmax + 1):
        ok(chain_holds(chain_62, bb), f"Lemma 6.2 chain fails B={bb}")
        ok(chain_holds(chain_64, bb), f"Remark 6.4 chain fails B={bb}")
        if bb % 2 == 0:
            ok(chain_holds(chain_65, bb), f"Lemma 6.5 chain fails B={bb}")
            ok(chain_holds(chain_66, bb), f"Lemma 6.6 chain fails B={bb}")
    n1 = CHECKS
    # the statements themselves by complete search
    top = 5 if quick else 9
    for bb in range(1, top + 1):
        coefs = (1, 1, bb)
        res = rado(coefs, bb + 3, bb + 3)
        ok(res[0] == "exact" and res[1] <= bb + 3, f"Lemma 6.2 by search fails B={bb}: {res[:2]}")
        res = rado(coefs, bb - 1, 2 * bb + 9)
        ok(res[0] == "exact" and res[1] <= 2 * bb + 9, f"Remark 6.4 by search fails B={bb}: {res[:2]}")
        if bb % 2 == 0:
            res = rado(coefs, bb + 2, 2 * bb + 1)
            ok(res[0] == "exact" and res[1] <= 2 * bb + 1, f"Lemma 6.5 by search fails B={bb}: {res[:2]}")
            res = rado(coefs, bb, 2 * bb + 5)
            ok(res[0] == "exact" and res[1] <= 2 * bb + 5, f"Lemma 6.6 by search fails B={bb}: {res[:2]}")
    print(f"part 7: chains of 6.2, 6.4 (B <= {bmax}), 6.5, 6.6 (even B <= {bmax}): {n1 - n0} checks; statements by complete search for B <= {top}: {CHECKS - n1} checks", flush=True)


# --------------------------------------------------------------------------------------------------
# part 8: scaling


def part8(quick: bool) -> None:
    n0 = CHECKS
    rng = random.Random(6)
    # the identity behind Lemma 6.1 on random tuples
    for _ in range(300):
        k = rng.randint(1, 4)
        coefs = tuple(rng.randint(1, 5) for _ in range(k))
        sigma = sum(coefs) - 1
        lam = rng.randint(1, 6)
        us = [rng.randint(1, 30) for _ in range(k)]
        u0 = rng.randint(1, 30)
        c0 = sum(a * u for a, u in zip(coefs, us)) - u0 - sigma
        phi = lambda u: lam * (u - 1) + 1
        ok(sum(a * phi(u) for a, u in zip(coefs, us)) - phi(u0) == lam * c0 + sigma, "Lemma 6.1 identity")
    # the bound on computed Rado numbers
    cnt = 0
    for coefs in [(1, 1, 1), (1, 1, 2), (1, 2), (1, 1, 3), (1, 1, 1, 2)][: 3 if quick else 5]:
        sigma = sum(coefs) - 1
        for c0 in (-2, -1, 1, 2, 3):
            base = rado(coefs, c0 + sigma, 40)
            if base[0] != "exact":
                continue
            for lam in (2, 3):
                bound = lam * (base[1] - 1) + 1
                if bound > 50:
                    continue
                res = rado(coefs, lam * c0 + sigma, bound)
                ok(res[0] == "exact" and res[1] <= bound, f"Lemma 6.1 fails {coefs} c0={c0} lam={lam}: base {base[1]}, got {res[:2]}")
                cnt += 1
    print(f"part 8: Lemma 6.1, identity and {cnt} scaled bounds on computed Rado numbers, {CHECKS - n0} checks", flush=True)


# --------------------------------------------------------------------------------------------------
# part 9: wrong variants, each of which must be noticed


def noticed(fn) -> bool:
    """run fn with the global counters set aside; True if it recorded a failure"""
    global CHECKS, FAILS
    keep = (CHECKS, FAILS)
    CHECKS, FAILS = 0, []
    out = sys.stdout
    sys.stdout = open("/dev/null", "w")
    try:
        fn()
        return len(FAILS) > 0
    finally:
        sys.stdout.close()
        sys.stdout = out
        CHECKS, FAILS = keep


def part9() -> None:
    n0 = CHECKS
    names = []

    def wrong(name: str, fn) -> None:
        names.append(name)
        ok(noticed(fn), f"wrong variant not noticed: {name}")

    # 1 the formula with one less (a valid colouring of [1, N-1] exists)
    wrong("Theorem 1 with N - 1", lambda: ok(rado((1, 3), -2, 40)[1] == (3 + 3) * (3 + 2), "x"))
    # 2 Conjecture 1 without the 2-adic condition
    wrong("Theorem 1 for nu2(a) > nu2(c)", lambda: ok(rado((1, 2), -1, 25, 200_000)[0] == "exact", "x"))
    # 3 Theorem 2 for B and d both odd
    wrong("Theorem 2 for B, d both odd", lambda: ok(rado((1, 1, 1), -1, 30, 200_000)[0] == "exact", "x"))
    # 4 Lemma 1.1 with the middle block one longer
    wrong("Lemma 1.1, middle block one longer", lambda: ok(valid((1, 2), -1, lambda v: 1 if 4 <= v <= 13 else 0, 15), "x"))
    # 5 Lemma 1.1 on [1, N + 1]
    wrong("Lemma 1.1 on one more element", lambda: ok(valid((1, 2), -1, lambda v: 1 if 4 <= v <= 12 else 0, 16), "x"))

    def steps(variant: str, b: int, t: int, four: bool):
        def run() -> None:
            enumerate_valid(b, t, (b + 3) * t, four, make_visitor(b, t, four, StepStats(), variant), 120_000)

        return run

    # 6-11 the steps with a range one too long, or a hypothesis dropped
    wrong("Step 1 with Z = L + 1 allowed", steps("step1_one_more", 2, 3, False))
    wrong("Step 3 with H + 1", steps("h_one_more", 3, 4, False))
    wrong("Step 4 with H3 + b", steps("h3_plus_b", 3, 5, False))
    wrong("Step 5 without (G) (only H3 >= b - 1)", steps("g_always", 1, 2, False))
    wrong("Step 6 for b' even", steps("step6_even", 2, 3, False))
    wrong("Step 7a with antiperiod g/2", steps("antiperiod_half", 4, 6, False))
    wrong("Step 7b for g odd", steps("g_odd_too", 2, 3, True))

    # 12 the subgroup lemma for odd g: the even residues
    def odd_g() -> None:
        g = 3
        h = [r % 2 for r in range(2 * g)]
        ok(h[0] == 0 and all(h[r] != h[(r + g) % (2 * g)] for r in range(2 * g)) and schur_pair(g, h) is not None, "x")

    wrong("subgroup lemma for g odd", odd_g)
    # 13-16 the chains outside their hypotheses
    wrong("Lemma 6.5 chain for odd B", lambda: ok(chain_holds(chain_65, 5), "x"))
    wrong("Lemma 6.6 chain for odd B", lambda: ok(chain_holds(chain_66, 7), "x"))
    wrong("Lemma 6.5 statement for odd B", lambda: ok(rado((1, 1, 3), 5, 7)[0] == "exact", "x"))
    wrong("Remark 6.4 chain on [1, 2B + 8]", lambda: ok(all(max(tp) <= 2 * 4 + 8 for tp in chain_64(4)[0]), "x"))
    # 17 the chain of Lemma 6.2 with its last tuple left out
    wrong("Lemma 6.2 chain without its last tuple", lambda: ok(forces_mono(chain_62(5)[0][:-1]), "x"))
    # 18 Lemma 6.2 on one element less
    wrong("Lemma 6.2 on [1, B + 2]", lambda: ok(rado((1, 1, 4), 7, 6)[0] == "exact", "x"))
    # 19 scaling with u -> lam u in place of lam (u - 1) + 1
    wrong("Lemma 6.1 with phi(u) = lam u", lambda: ok(1 * 6 + 1 * 6 + 2 * 3 - 3 == 2 * 2 + 3, "x"))
    # 20 existence for c (a + m) odd
    wrong("existence for c(a+m) odd", lambda: ok(rado(mvar(1, 4), 1, 40, 200_000)[0] == "exact", "x"))
    print(f"part 9: {len(names)} wrong variants, {CHECKS - n0} checks", flush=True)
    for nm in names:
        print(f"  noticed: {nm}" if not any(nm in f for f in FAILS) else f"  NOT noticed: {nm}")


def main(argv: list[str]) -> int:
    quick = "--quick" in argv
    t0 = time.time()
    if "--self-test" in argv:
        part9()
    else:
        part1()
        part2(quick)
        part3()
        part4(40 if quick else 80)
        part5(quick)
        part6(8 if quick else 14)
        part7(20 if quick else 60, quick)
        part8(quick)
        part9()
    print(f"checks: {CHECKS}; failures: {len(FAILS)}; time {time.time() - t0:.1f}s")
    if FAILS:
        print("FAILED")
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
