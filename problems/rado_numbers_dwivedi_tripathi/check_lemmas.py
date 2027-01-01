"""Check the lemmas of PROOF.md on small cases, from the definitions in STATEMENT.md.

Run from the repo root:
    uv run python problems/rado_numbers_dwivedi_tripathi/check_lemmas.py              # every lemma below
    uv run python problems/rado_numbers_dwivedi_tripathi/check_lemmas.py --self-test  # wrong variants must fail

Nothing here is taken from the proof's own formulas except the quantities it defines (n, H, H3, g, b', the classes
mod b); each lemma is tested by computing its objects directly: colourings with no monochromatic solution are found
by this file's own search (unit propagation over the solutions, no solver), and solutions are listed by brute force.

  shift     a monochromatic solution of (E) on [1, n] exists iff one of the shifted equation on [0, n-1] does
            (PROOF.md, section 2), for every colouring of [1, n], n <= 11, several coefficient vectors.
  lower     the colouring of section 1 has no monochromatic solution of sum a_i x_i + d = z, for 22 positive
            coefficient vectors (not only the ones of the theorems) and d <= 5, by brute force.
  steps     Steps 0 to 5 and 7a/7b of section 3 and 4, on colourings of [0, L] with no monochromatic solution of
            X + bY + T = Z, found by search: for L < (b+3)T (only the range-conditioned statements), and at L = (b+3)T
            in the cases b' even, where such colourings exist (every statement, Steps 2 and (G) included).
  step6     for b' odd and L = (b+3)T no such colouring exists (complete search), b <= 6, b <= T <= b+6.
  group     Step 7b's group lemma for every h on Z_2g with h(r+g) != h(r), h(0) = R, g <= 10.
  antiperiod  Step 7a: every f on Z_b with f(r+T) != f(r) has b' even and f(r+g) != f(r), b <= 12, T <= 2b.
  ranges    the inequalities (G), 2g-1 <= H3 and 4g-2+T <= H3 for every admissible b, T, n with b < 300.
  base      section 6: every colouring of [1, B+3] has a monochromatic solution of x + y + Bw - z = B+3 (B <= 9),
            and every colouring of [1, 2B+9] one of x + y + Bw - z = B-1 (B <= 6, Remark 6.4), by search; the
            solutions named in both chains are solutions inside the range (B < 200).
  scaling   section 6: u -> lam(u-1)+1 maps solutions with constant c0 + S - 1 to solutions with constant
            lam c0 + S - 1, and R(x + y + Bw - z = B + 1 + 2 lam) <= lam (B+2) + 1 by search, B <= 7, lam <= 3;
            R(x + y + Bw - z = B + 1 - 2 lam) <= lam (2B+8) + 1, B <= 3, lam <= 2.
  even      section 6, Lemmas 6.5 and 6.6 (B even): both forcing chains replayed from chi(1) = R for every even
            B <= 400 (each tuple a solution in range, its other entries of one colour, the contradiction exactly
            at the last step), and for every odd B <= 400 each chain breaks off; complete search on [1, 2B+1]
            (c = B+2) and [1, 2B+5] (c = B), B = 2, 4, 6, 8; the scaled bounds 2B lam + 1 and (2B+4) lam + 1 by
            search, B = 2, 4, lam <= 2. Wrong variants: the chains for odd B, and with the constant one larger.
  remarks   section 7: x + 4y + 2 = z has no monochromatic solution under floor((n-1)/2) mod 2 on [1, 600];
            at a = 1 the colouring of section 1 avoids x + y - z = c on [1, 3(1-c)+1], c >= -8.
"""

from __future__ import annotations

import itertools
import random
import sys
from math import gcd

R, B = 0, 1


def nu2(n: int) -> int:
    if n == 0:
        return 10**9
    v, n = 0, abs(n)
    while n % 2 == 0:
        n, v = n // 2, v + 1
    return v


# ---- brute-force solutions ----------------------------------------------------------------------------------------


def solutions(coef: tuple[int, ...], const: int, lo: int, hi: int):
    """all tuples (x_1..x_k, z) in [lo, hi] with sum coef_i x_i + const = z"""
    for xs in itertools.product(range(lo, hi + 1), repeat=len(coef)):
        z = sum(c * x for c, x in zip(coef, xs)) + const
        if lo <= z <= hi:
            yield xs + (z,)


def has_mono(chi: dict[int, int] | list[int], coef: tuple[int, ...], const: int, lo: int, hi: int) -> bool:
    return any(len({chi[v] for v in sol}) == 1 for sol in solutions(coef, const, lo, hi))


# ---- colourings of [0, L] with no monochromatic X + bY + T = Z, by propagation search ------------------------------


def triples(b: int, t: int, top: int) -> list[list[tuple[int, int, int]]]:
    inc: list[list[tuple[int, int, int]]] = [[] for _ in range(top + 1)]
    for x in range(top + 1):
        y = 0
        while x + b * y + t <= top:
            tr = (x, y, x + b * y + t)
            for e in set(tr):
                inc[e].append(tr)
            y += 1
    return inc


def colourings(b: int, t: int, top: int, most: int, seed: int) -> list[list[int]]:
    """up to `most` colourings of [0, top] with chi(0) = R and no monochromatic X + bY + T = Z"""
    rnd = random.Random(seed)
    inc = triples(b, t, top)
    col = [-1] * (top + 1)
    trail: list[int] = []
    found: list[list[int]] = []

    def assign(e: int, v: int) -> bool:
        if col[e] >= 0:
            return col[e] == v
        col[e] = v
        trail.append(e)
        return True

    def propagate(head: int) -> bool:
        while head < len(trail):
            e = trail[head]
            head += 1
            for tr in inc[e]:
                cs = [col[p] for p in tr]
                for i in range(3):
                    others = [cs[j] for j in range(3) if j != i]
                    if others[0] >= 0 and others[0] == others[1]:
                        if not assign(tr[i], 1 - others[0]):
                            return False
        return True

    def undo(mark: int) -> None:
        while len(trail) > mark:
            col[trail.pop()] = -1

    def dfs() -> None:
        if len(found) >= most:
            return
        free = next((i for i in range(top + 1) if col[i] < 0), None)
        if free is None:
            found.append(list(col))
            return
        order = [R, B] if rnd.random() < 0.5 else [B, R]
        for v in order:
            mark = len(trail)
            if assign(free, v) and propagate(mark):
                dfs()
            undo(mark)

    mark = len(trail)
    if assign(0, R) and propagate(mark):
        dfs()
    for chi in found:
        assert not mono3(chi, b, t)
    return found


def mono3(chi: list[int], b: int, t: int) -> bool:
    top = len(chi) - 1
    for x in range(top + 1):
        y = 0
        while x + b * y + t <= top:
            if chi[x] == chi[y] == chi[x + b * y + t]:
                return True
            y += 1
    return False


# ---- the steps ----------------------------------------------------------------------------------------------------


def step_failures(chi: list[int], b: int, t: int, variant: str = "") -> list[str]:
    """failures of the statements of Steps 0-5 and 7 on one colouring of [0, L] (L = len(chi) - 1)"""
    top = len(chi) - 1
    full = top == (b + 3) * t
    fails: list[str] = []
    if t <= top and chi[t] != B:
        fails.append("step 0")
    # Step 1: 1 red, p red, p + b <= T and p + b + (b+2)T <= L  =>  p + b red
    if top >= 1 and chi[1] == R:
        for p in range(0, t - b + 1):
            in_range = p + b + (b + 2) * t <= top or variant == "step1-without-range"
            if in_range and chi[p] == R and chi[p + b] != R:
                fails.append("step 1")
    blues = [v for v in range(1, top + 1) if chi[v] == B]
    if not blues:
        return fails
    n = blues[0]
    if full:  # Step 2 needs the full range
        if n >= 2 and not (n <= b - 1 and t % b >= n and t >= 2 * n + 1):
            fails.append("step 2")
    if variant == "n-minus-one":
        n = max(1, n - 1)
    h = top - t - b * (n - 1)
    hh = min(h + b if variant == "h-plus-b" else h, top)
    # Step 3: on [0, H] each class mod b is red, then blue
    for r in range(b):
        seq = [chi[v] for v in range(r, hh + 1, b)]
        if any(seq[i] == B and seq[i + 1] == R for i in range(len(seq) - 1)):
            fails.append("step 3")
    # Step 4: H3 = H - bn - T; each class is (R) red on [0, H3] or (B) blue on [0, H]
    h3 = h - b * n - t
    if variant == "h3-plus":
        h3 += b * (n + 1)
    h3c = min(h3, top)
    kind: dict[int, str] = {}
    for r in range(b):
        red = all(chi[v] == R for v in range(r, h3c + 1, b))
        blue = all(chi[v] == B for v in range(r, min(h, top) + 1, b))
        if not (red or blue):
            fails.append("step 4")
        kind[r] = "R" if red and r <= h3c else ("B" if blue else "?")
    g_holds = b - 1 + t <= h3 <= top
    if full and not g_holds and variant == "":
        fails.append("condition G")
    # Step 5: with (G), C of type (R) => C + T of type (B), and the other way round
    shift = 2 * t if variant == "shift-2T" else t
    if g_holds:
        for r in range(b):
            if kind[r] == "R" and kind[(r + shift) % b] != "B":
                fails.append("step 5 (R)")
            if kind[r] == "B" and kind[(r + shift) % b] != "R":
                fails.append("step 5 (B)")
    g = gcd(b, t)
    if full and (b // g) % 2 == 0 and g_holds:
        # Step 7a: chi(v + g) != chi(v) on [0, H3]
        period = g // 2 if variant == "antiperiod-half" and g % 2 == 0 else g
        if any(chi[v + period] == chi[v] for v in range(0, h3 - period + 1)):
            fails.append("step 7a")
        # Step 7b (g even): red x, y in [0, 2g-1] with x + y + T red and <= H3
        if g % 2 == 0 or variant == "step7b-g-odd":
            if not any(
                chi[x] == chi[y] == R and x + y + t <= h3 and chi[x + y + t] == R
                for x in range(2 * g)
                for y in range(2 * g)
            ):
                fails.append("step 7b")
    return fails


def steps_cases() -> list[tuple[int, int, int]]:
    cases = []
    for b in range(1, 9):
        for t in range(b, b + 9):
            full = (b + 3) * t
            if (b // gcd(b, t)) % 2 == 0:
                cases.append((b, t, full))
            cases.append((b, t, full - 1))
            cases.append((b, t, full - t))
    for b, t in ((4, 14), (8, 12), (8, 20), (12, 14)):
        cases.append((b, t, (b + 3) * t))
    return cases


def check_steps(variant: str = "") -> tuple[int, int]:
    """(colourings tested, colourings with a failure)"""
    tested = bad = 0
    for b, t, top in steps_cases():
        for chi in colourings(b, t, top, 6, seed=1000 * b + t + top):
            tested += 1
            if step_failures(chi, b, t, variant):
                bad += 1
    return tested, bad


def check_step6(variant: str = "") -> list[str]:
    """no colouring of [0, (b+3)T] avoids when b' is odd (variant: also claimed for b' even, must fail)"""
    fails = []
    for b in range(1, 7):
        for t in range(b, b + 7):
            odd = (b // gcd(b, t)) % 2 == 1
            if odd or variant == "step6-b-even":
                if colourings(b, t, (b + 3) * t, 1, seed=b * t):
                    fails.append(f"step 6 b={b} T={t}")
    return fails


def check_step7b_needs_g_even() -> int:
    """the parity colouring (b even, T odd: g odd) has no red x + y + T = z at all"""
    count = 0
    for b in range(2, 17, 2):
        for t in range(b + 1, b + 12, 2):
            top = (b + 3) * t
            chi = [v % 2 for v in range(top + 1)]
            assert not mono3(chi, b, t)
            if step_failures(chi, b, t, "step7b-g-odd"):
                count += 1
    return count


# ---- arithmetic lemmas --------------------------------------------------------------------------------------------


def check_group(variant: str = "") -> list[str]:
    fails = []
    for g in range(1, 11):
        if g % 2 == 1 and variant != "group-g-odd":
            continue
        for bits in itertools.product((R, B), repeat=g - 1):
            h = [R] + list(bits)
            h = h + [1 - v for v in h]
            if not any(h[x] == h[y] == R and h[(x + y + g) % (2 * g)] == R for x in range(2 * g) for y in range(2 * g)):
                fails.append(f"group g={g}")
    return fails


def check_antiperiod(variant: str = "") -> list[str]:
    fails = []
    for b in range(1, 13):
        for t in range(1, 2 * b + 1):
            g = gcd(b, t)
            step = 2 * g if variant == "antiperiod-2g" else g
            for bits in itertools.product((R, B), repeat=b):
                if all(bits[(r + t) % b] != bits[r] for r in range(b)):
                    if (b // g) % 2 == 1:
                        fails.append(f"b'={b // g} odd")
                    if any(bits[(r + step) % b] == bits[r] for r in range(b)):
                        fails.append(f"antiperiod b={b} T={t}")
    return fails


def check_ranges(variant: str = "") -> list[str]:
    fails = []
    for b in range(1, 300):
        for t in range(b, 3 * b + 3):
            g = gcd(b, t)
            ns = [1] + [n for n in range(2, b) if t % b >= n and t >= 2 * n + 1]
            for n in ns:
                top = (b + 2) * t if variant == "short-L" else (b + 3) * t
                h = top - t - b * (n - 1)
                h3 = h - b * n - t
                if not b - 1 + t <= h3:
                    fails.append(f"G b={b} T={t} n={n}")
                if (b // g) % 2 == 0 and g % 2 == 0 and not (2 * g - 1 <= h3 and 4 * g - 2 + t <= h3):
                    fails.append(f"7b range b={b} T={t} n={n}")
    return fails


# ---- section 6: positive c ----------------------------------------------------------------------------------------


def avoider(sols: list[tuple[int, ...]], n: int) -> list[int] | None:
    """a colouring of [1, n] with chi(1) = R under which no tuple in sols is one colour, or None (complete search
    with propagation: when every element of a tuple but one has the same colour, the last gets the other)"""
    sets = [sorted(set(s)) for s in sols]
    inc: list[list[list[int]]] = [[] for _ in range(n + 1)]
    for s in sets:
        for e in s:
            inc[e].append(s)
    col = [-1] * (n + 1)
    trail: list[int] = []

    def assign(e: int, v: int) -> bool:
        if col[e] >= 0:
            return col[e] == v
        col[e] = v
        trail.append(e)
        return True

    def propagate(head: int) -> bool:
        while head < len(trail):
            e = trail[head]
            head += 1
            for s in inc[e]:
                known = [col[p] for p in s if col[p] >= 0]
                if len(set(known)) != 1:
                    continue
                free = [p for p in s if col[p] < 0]
                if not free:
                    return False
                if len(free) == 1 and not assign(free[0], 1 - known[0]):
                    return False
        return True

    def undo(mark: int) -> None:
        while len(trail) > mark:
            col[trail.pop()] = -1

    def dfs() -> bool:
        free = next((i for i in range(1, n + 1) if col[i] < 0), None)
        if free is None:
            return True
        for v in (R, B):
            mark = len(trail)
            if assign(free, v) and propagate(mark) and dfs():
                return True
            undo(mark)
        return False

    if assign(1, R) and propagate(0) and dfs():
        chi = list(col)
        assert not any(len({chi[v] for v in s}) == 1 for s in sols)
        return chi
    return None


def sols_minus(coef: tuple[int, ...], c: int, n: int) -> list[tuple[int, ...]]:
    """solutions (x_1..x_k, z) in [1, n] of sum coef_i x_i - z = c"""
    out = []
    for xs in itertools.product(range(1, n + 1), repeat=len(coef)):
        z = sum(a * x for a, x in zip(coef, xs)) - c
        if 1 <= z <= n:
            out.append(xs + (z,))
    return out


def check_base(variant: str = "") -> list[str]:
    fails = []
    for bb in range(1, 200):
        c = bb + 3
        for sol in ((2, 2, 1, 1), (1, 3, 1, 1), (2, 2, 2, bb + 1), (3, 3, 2, bb + 3), (1, bb + 3, 1, bb + 1)):
            x, y, w, z = sol
            if x + y + bb * w - z != c or not all(1 <= v <= bb + 3 for v in sol):
                fails.append(f"chain B={bb}")
    for bb in range(1, 10):
        n = bb + 2 if variant == "base-one-less" else bb + 3
        if avoider(sols_minus((1, 1, bb), bb + 3, n), n) is not None:
            fails.append(f"base B={bb} n={n}")
    # the base c = B - 1 (= S - 3) of Remark 6.4: z = x + y + B(w-1) + 1 on [1, 2B+9]
    for bb in range(1, 200):
        c = bb - 1
        for sol in ((1, 1, 1, 3), (1, 2, 1, 4), (3, 3, 3, 2 * bb + 7), (4, 4, 3, 2 * bb + 9), (2 * bb + 7, 1, 1, 2 * bb + 9),
                    (2, 2, 2, bb + 5), (3, 3, 2, bb + 7), (1, bb + 5, 1, bb + 7)):
            x, y, w, z = sol
            if x + y + bb * w - z != c or not all(1 <= v <= 2 * bb + 9 for v in sol):
                fails.append(f"chain S-3 B={bb}")
    for bb in range(1, 7):
        n = 2 * bb + 8 if variant == "base-one-less" else 2 * bb + 9
        if avoider(sols_minus((1, 1, bb), bb - 1, n), n) is not None:
            fails.append(f"base S-3 B={bb} n={n}")
    return fails


def check_scaling(variant: str = "") -> list[str]:
    fails = []
    for coef in ((1, 1, 1), (1, 1, 2), (1, 2), (2, 3), (1, 1, 1, 1)):
        sigma = sum(coef) - 1
        for c0 in range(-3, 4):
            for lam in range(1, 4):
                for us in itertools.product(range(1, 6), repeat=len(coef)):
                    u0 = sum(a * u for a, u in zip(coef, us)) - (c0 + sigma)
                    xs = [lam * (u - 1) + 1 for u in us]
                    x0 = lam * (u0 - 1) + 1
                    if sum(a * x for a, x in zip(coef, xs)) - x0 != lam * c0 + sigma:
                        fails.append(f"map {coef} c0={c0} lam={lam}")
    for bb in range(1, 8):
        for lam in range(1, 4):
            c = bb + 1 + 2 * lam
            n = lam * (bb + 2) + 1 - (1 if variant == "scaling-one-less" else 0)
            if avoider(sols_minus((1, 1, bb), c, n), n) is not None:
                fails.append(f"scaled bound B={bb} lam={lam} n={n}")
    for bb in range(1, 4):  # Remark 6.4, scaled: c = B + 1 - 2 lam, bound lam (2B+8) + 1
        for lam in range(1, 3):
            c = bb + 1 - 2 * lam
            n = lam * (2 * bb + 8) + 1 - (1 if variant == "scaling-one-less" else 0)
            if avoider(sols_minus((1, 1, bb), c, n), n) is not None:
                fails.append(f"scaled S-3 bound B={bb} lam={lam} n={n}")
    return fails


def even_chains(bb: int) -> dict[str, tuple[int, int, list[tuple[tuple[int, int, int, int], int]]]]:
    """the two chains of PROOF.md, Lemmas 6.5 and 6.6, for B = bb: name -> (c, top, steps); a step is a solution
    (x, y, w, z) of x + y + B w - z = c and the position (0..3) of the entry whose colour it forces"""
    half = bb // 2
    plus = [((2, 1, 1, 1), 0), ((2, 2, 2, bb + 2), 3), ((bb + 2, 1, 1, bb + 1), 3)]
    for k in range(1, half + 1):
        plus += [((2 * k, 1, 1, 2 * k - 1), 0), ((2, 2 * k, 2, 2 * k + bb), 3),
                 ((2 * k + bb + 1, 1, 1, 2 * k + bb), 0), ((2, 2 * k + 1, 2, 2 * k + bb + 1), 1)]
    minus = [((1, 1, 1, 2), 3), ((2, 2, 2, bb + 4), 3), ((bb + 3, 1, 1, bb + 4), 0)]
    for k in range(1, half + 2):
        minus += [((2 * k - 1, 1, 1, 2 * k), 3), ((2, 2 * k, 2, 2 * k + bb + 2), 3),
                  ((2 * k + bb + 2, 1, 1, 2 * k + bb + 3), 3), ((2, 2 * k + 1, 2, 2 * k + bb + 3), 1)]
    return {"6.5": (bb + 2, 2 * bb + 1, plus), "6.6": (bb, 2 * bb + 5, minus)}


def replay(bb: int, c: int, top: int, steps: list[tuple[tuple[int, int, int, int], int]]) -> int | None:
    """replay a forcing chain from chi(1) = R: each step must be a solution in [1, top] whose other entries already
    have one colour; its forced entry gets the other colour, or, if it already has that same colour, the tuple is
    monochromatic. Return the index of the step where that happens (the contradiction), or None"""
    col = {1: R}
    for i, (sol, pos) in enumerate(steps):
        x, y, w, z = sol
        if x + y + bb * w - z != c or not all(1 <= v <= top for v in sol):
            return None
        others = {col.get(v, -1) for j, v in enumerate(sol) if j != pos}
        if len(others) != 1 or -1 in others:
            return None
        (same,) = others
        target = sol[pos]
        if target in col:
            if col[target] == same:
                return i
            continue
        col[target] = 1 - same
    return None


def check_even_bases(variant: str = "") -> list[str]:
    """PROOF.md, Lemmas 6.5 and 6.6 (B even) and their scaled bounds (Corollary 6.7)"""
    fails = []
    parity = 1 if variant == "even-bases-odd-B" else 0
    for bb in range(1, 401):
        if bb % 2 != parity:
            continue
        for name, (c, top, steps) in even_chains(bb).items():
            if variant == "even-bases-constant-plus-one":
                c += 1
            hit = replay(bb, c, top, steps)
            if hit != len(steps) - 1:
                fails.append(f"chain {name} B={bb} ends at {hit}")
    if variant:
        return fails
    for bb in range(1, 401, 2):  # the chains need B even: for odd B each one breaks off
        for name, (c, top, steps) in even_chains(bb).items():
            if replay(bb, c, top, steps) is not None:
                fails.append(f"chain {name} reaches a contradiction for odd B={bb}")
    for bb in range(2, 9, 2):  # complete search on the two bases
        for c, n in ((bb + 2, 2 * bb + 1), (bb, 2 * bb + 5)):
            if avoider(sols_minus((1, 1, bb), c, n), n) is not None:
                fails.append(f"even base B={bb} c={c} n={n}")
    for bb in (2, 4):  # scaled: R(sigma + lam) <= 2B lam + 1, R(sigma - lam) <= (2B+4) lam + 1, sigma = B + 1
        for lam in range(1, 3):
            for c, n in ((bb + 1 + lam, 2 * bb * lam + 1), (bb + 1 - lam, (2 * bb + 4) * lam + 1)):
                if avoider(sols_minus((1, 1, bb), c, n), n) is not None:
                    fails.append(f"scaled even bound B={bb} lam={lam} c={c} n={n}")
    return fails


# ---- section 7: remarks -------------------------------------------------------------------------------------------


def check_remarks(variant: str = "") -> list[str]:
    fails = []
    n = 600
    half = 4 if variant == "remark-period-8" else 2
    chi = [-1] + [((v - 1) // half) % 2 for v in range(1, n + 1)]
    for x in range(1, n + 1):
        y = 1
        while x + 4 * y + 2 <= n:
            if chi[x] == chi[y] == chi[x + 4 * y + 2]:
                fails.append("x + 4y + 2 = z")
                break
            y += 1
        if fails:
            break
    for c in range(0, -9, -1):
        top = 3 * (1 - c) + 1
        t = 1 - c
        chi = [-1] + [1 if t + 1 <= v <= 3 * t else 0 for v in range(1, top + 1)]
        if variant == "remark-a1-plus-t":
            top = 4 * t + 1
            chi = [-1] + [1 if t + 1 <= v <= 3 * t else 0 for v in range(1, top + 1)]
        if has_mono(chi, (1, 1), -c, 1, top):
            fails.append(f"a=1 c={c}")
    return fails


# ---- section 1 and 2 ----------------------------------------------------------------------------------------------


VECTORS = [(1,), (2,), (3,), (1, 1), (1, 2), (1, 3), (2, 2), (2, 3), (1, 4), (3, 5), (1, 1, 1), (1, 1, 2), (1, 2, 2),
           (1, 1, 3), (2, 2, 3), (1, 1, 4), (1, 2, 3), (1, 1, 1, 1), (1, 1, 1, 2), (1, 1, 2, 2), (2, 2, 2), (1, 1, 5)]


def lower_chi(coef: tuple[int, ...], d: int, shift_by: int = 0) -> tuple[list[int], int]:
    s = sum(coef)
    t = s - 1 + d
    n = (s + 2) * t
    return [-1] + [1 if t + 1 + shift_by <= v <= (s + 1) * t else 0 for v in range(1, n + 1)], n


def mono_fast(chi: list[int], coef: tuple[int, ...], d: int) -> bool:
    """brute force by dynamic programming over the entries one at a time (sum coef_i x_i + d = z)"""
    n = len(chi) - 1
    for colour in (R, B):
        cls = [v for v in range(1, n + 1) if chi[v] == colour]
        reach = {0}
        for a in coef:
            reach = {r + a * x for r in reach for x in cls if r + a * x + d <= n}
        if any(chi[r + d] == colour for r in reach if 1 <= r + d <= n):
            return True
    return False


def check_lower(variant: str = "") -> list[str]:
    fails = []
    for coef in VECTORS:
        for d in range(0, 6):
            if sum(coef) - 1 + d == 0:
                continue
            chi, n = lower_chi(coef, d, 1 if variant == "lower-block-moved" else 0)
            if mono_fast(chi, coef, d):
                fails.append(f"lower {coef} d={d}")
    return fails


def check_shift(variant: str = "") -> list[str]:
    fails = []
    for coef in ((1, 1), (1, 2), (1, 1, 2), (2, 3)):
        s = sum(coef)
        for d in range(0, 3):
            t = s - 1 + d + (1 if variant == "shift-off-by-one" else 0)
            for n in range(3, 12 if len(coef) == 2 else 9):
                for bits in itertools.product((R, B), repeat=n - 1):
                    chi = (None, R) + bits
                    left = has_mono(chi, coef, d, 1, n)
                    shifted = {v - 1: chi[v] for v in range(1, n + 1)}
                    right = has_mono(shifted, coef, t, 0, n - 1)
                    if left != right:
                        fails.append(f"shift {coef} d={d} n={n}")
                        break
    return fails


# ---- driver -------------------------------------------------------------------------------------------------------


def run_all() -> list[str]:
    out = []
    out += check_shift()
    out += check_lower()
    tested, bad = check_steps()
    assert tested >= 300, tested
    if bad:
        out.append(f"steps: {bad} of {tested} colourings fail")
    out += check_step6()
    out += check_group()
    out += check_antiperiod()
    out += check_ranges()
    out += check_base()
    out += check_scaling()
    out += check_even_bases()
    out += check_remarks()
    print(f"steps: {tested} colourings of [0, L] checked")
    return out


WRONG = {
    "shift constant off by one": lambda: check_shift("shift-off-by-one"),
    "lower colouring with the middle block moved": lambda: check_lower("lower-block-moved"),
    "Step 1 without its range condition": lambda: ["x"] if check_steps("step1-without-range")[1] else [],
    "Step 3 on [0, H + b]": lambda: ["x"] if check_steps("h-plus-b")[1] else [],
    "Step 3 with n - 1 in place of n": lambda: ["x"] if check_steps("n-minus-one")[1] else [],
    "Step 4 with H3 + b(n+1)": lambda: ["x"] if check_steps("h3-plus")[1] else [],
    "Step 5 with shift 2T": lambda: ["x"] if check_steps("shift-2T")[1] else [],
    "Step 7a with antiperiod g/2": lambda: ["x"] if check_steps("antiperiod-half")[1] else [],
    "Step 7b for g odd": lambda: ["x"] if check_step7b_needs_g_even() else [],
    "Step 6 for b' even": lambda: check_step6("step6-b-even"),
    "group lemma for g odd": lambda: check_group("group-g-odd"),
    "antiperiod 2g": lambda: check_antiperiod("antiperiod-2g"),
    "ranges with L = (b+2)T": lambda: check_ranges("short-L"),
    "base chain on [1, B+2]": lambda: check_base("base-one-less"),
    "scaled bound one less": lambda: check_scaling("scaling-one-less"),
    "even-B chains for odd B": lambda: check_even_bases("even-bases-odd-B"),
    "even-B chains with constant c + 1": lambda: check_even_bases("even-bases-constant-plus-one"),
    "x + 4y + 2 = z with period 8": lambda: check_remarks("remark-period-8"),
    "a = 1 colouring on [1, 4(1-c)+1]": lambda: check_remarks("remark-a1-plus-t"),
}


def main(argv: list[str]) -> int:
    if "--self-test" in argv:
        missed = [name for name, run in WRONG.items() if not run()]
        for name in WRONG:
            print(f"{'noticed' if name not in missed else 'MISSED'}: {name}")
        if missed:
            print(f"FAIL: {len(missed)} wrong variant(s) not noticed")
            return 1
        print(f"ok: all {len(WRONG)} wrong variants noticed")
        return 0
    fails = run_all()
    if fails:
        print("FAIL:", fails[:10])
        return 1
    print("ok: shift, lower, steps 0-5 and 7, step 6, group, antiperiod, ranges, base, scaling, even bases, remarks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
