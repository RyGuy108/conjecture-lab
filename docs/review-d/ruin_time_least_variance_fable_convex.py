"""Reviewer's own check of problems/ruin_time_least_variance/PROOF_CONVEX.md (and of formula (1) of PROOF.md).

Run from the repository root:
    uv run python docs/review-d/ruin_time_least_variance_fable_convex.py

Nothing is imported from the repository.  Two recorded files are read as data, through paths relative to the
current directory: problems/ruin_time_least_variance/convex.json and result.json.

The game: players hold whole-number fortunes; each round two players with positive fortunes are chosen, a fair
coin is flipped and the loser gives one unit to the winner; T is the number of rounds until one player has
everything.  Everything below starts from these rules:

  * the law of T under "always a closest pair" comes from the recursion over rounds (not from a formula);
  * the largest mean of min(T, t) over all strategies comes from dynamic programming over all pairs;
  * hitting times of the walk with steps +2 and -2 come from counting paths, or from exact linear equations.

Exactness: probabilities for t rounds are integers after multiplication by 2^t.  A power series
sum_t a_t z^t is stored through the integers a_t 2^t (a series in w = z/2), cut off after degree D, and packed
into one integer in base 2^KB, so that sums and products are integer sums and products modulo 2^(KB (D+1)).
An identity between series is therefore checked exactly up to degree D, and no further.  Identities between
the functions cosh are checked with exact fractions at rational points e^theta.

Wrong variants (another strategy, a changed constant, a dropped condition) are tried as well; each of them
must be noticed.  Last line: number of checks and of failures.  Exit code 1 on any failure.
"""

from __future__ import annotations

import json
import random
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

START = time.time()
CHECKS = 0
FAILS = 0
SHOWN = 0
WRONG: list[tuple[str, bool]] = []


def check(ok: bool, name: str, detail: object = "") -> bool:
    global CHECKS, FAILS, SHOWN
    CHECKS += 1
    if not ok:
        FAILS += 1
        if SHOWN < 40:
            SHOWN += 1
            print(f"FAIL: {name} {detail}")
    return bool(ok)


def noticed(name: str, wrong_statement_holds: bool) -> None:
    """A wrong variant counts as one check; it passes if the program sees that the variant is false."""
    WRONG.append((name, not wrong_statement_holds))
    check(not wrong_statement_holds, "wrong variant was not noticed: " + name)


def section(title: str, before: int) -> None:
    print(f"[{time.time() - START:6.1f}s] {title}: {CHECKS - before} checks")


# ----------------------------------------------------------------------------------------------------------
# Power series cut off after degree D, packed into integers
# ----------------------------------------------------------------------------------------------------------

D = 96
NB = (D + 56) // 8  # bytes per coefficient; coefficients stay far below 2^(8 NB - 1)
KB = 8 * NB
MOD = 1 << (KB * (D + 1))
MASK = MOD - 1  # x & MASK is x modulo MOD, also for x < 0
W = 1 << KB  # the series w = z/2
HALF = 1 << (KB - 1)
OFFSET = sum(HALF << (KB * t) for t in range(D + 1))
ONE = 1


def pack(coefficients: list[int]) -> int:
    value = 0
    for t, a in enumerate(coefficients[: D + 1]):
        value += a << (KB * t)
    return value & MASK


def unpack(value: int) -> list[int]:
    raw = ((value + OFFSET) & MASK).to_bytes(NB * (D + 1), "little")
    return [int.from_bytes(raw[NB * t : NB * (t + 1)], "little") - HALF for t in range(D + 1)]


def eq(a: int, b: int) -> bool:
    return (a - b) & MASK == 0


def power(base: int, k: int) -> int:
    out = ONE
    for _ in range(k):
        out = out * base & MASK
    return out


def in_p(value: int, k: int) -> bool:
    """Are the coefficients of value / (1 - z)^k all >= 0, up to degree D?  (1 - z = 1 - 2w.)"""
    c = unpack(value)
    for _ in range(k):
        acc = 0
        for t in range(D + 1):
            acc = c[t] + 2 * acc
            c[t] = acc
    return min(c) >= 0


def hit_counts(a: int, b: int, rounds: int = D) -> list[int]:
    """Number of paths with steps +2 and -2 from a that are for the first time at b or -b after t steps."""
    assert 0 <= a <= b and (b - a) % 2 == 0 and b >= 1
    if a == b:
        return [1] + [0] * rounds
    paths = {a: 1}
    out = [0]
    for _ in range(rounds):
        new: dict[int, int] = {}
        hit = 0
        for place, count in paths.items():
            for nxt in (place + 2, place - 2):
                if abs(nxt) == b:
                    hit += count
                else:
                    new[nxt] = new.get(nxt, 0) + count
        out.append(hit)
        paths = new
    return out


_R: dict[int, int] = {-1: ONE}


def R(h: int) -> int:
    """The series of r_h: for h >= 0 the time of the walk from h to h + 2 or -(h + 2); r_(-1) = 1."""
    if h not in _R:
        assert h >= 0
        _R[h] = pack(hit_counts(h, h + 2))
    return _R[h]


# ----------------------------------------------------------------------------------------------------------
# States
# ----------------------------------------------------------------------------------------------------------


def partitions(n: int, most_parts: int | None = None, largest: int | None = None):
    if n == 0:
        yield ()
        return
    if most_parts == 0:
        return
    top = n if largest is None else min(n, largest)
    for first in range(top, 0, -1):
        rest_parts = None if most_parts is None else most_parts - 1
        for rest in partitions(n - first, rest_parts, first):
            yield (first,) + rest


def canon(x) -> tuple[int, ...]:
    return tuple(sorted((v for v in x if v), reverse=True))


def play(x: tuple[int, ...], u: int, v: int) -> tuple[int, ...]:
    """x + e_u - e_v"""
    y = list(x)
    y[u] += 1
    y[v] -= 1
    assert y[v] >= 0
    return tuple(y)


def alive(x) -> list[int]:
    return [u for u, v in enumerate(x) if v > 0]


def mindiff(x) -> int | None:
    values = sorted(v for v in x if v > 0)
    if len(values) < 2:
        return None
    return min(b - a for a, b in zip(values, values[1:]))


def squares(x) -> int:
    return sum(v * v for v in x)


def majorizes(a, b) -> bool:
    a, b = sorted(a, reverse=True), sorted(b, reverse=True)
    n = max(len(a), len(b))
    a, b = a + [0] * (n - len(a)), b + [0] * (n - len(b))
    if sum(a) != sum(b):
        return False
    sa = sb = 0
    for u, v in zip(a, b):
        sa += u
        sb += v
        if sa < sb:
            return False
    return True


def value_pairs(s: tuple[int, ...]) -> list[tuple[int, int]]:
    """Index pairs (a, b), a < b, of a sorted state, one for each pair of fortunes."""
    seen = set()
    out = []
    for a in range(len(s)):
        for b in range(a + 1, len(s)):
            if (s[a], s[b]) not in seen:
                seen.add((s[a], s[b]))
                out.append((a, b))
    return out


def most_parts_for(n: int) -> int | None:
    if n <= FULL:
        return None
    if n <= 21:
        return 5
    if n <= 26:
        return 4
    return 3


LARGEST_TOTAL = 34
FULL = 16  # all states with at most this many units
GG: dict[tuple[int, ...], list[int]] = {}  # 2^t P(T* <= t)
FS: dict[tuple[int, ...], list[int]] = {}  # 2^t E min(T*, t)
PHI: dict[tuple[int, ...], int] = {}  # packed series of E z^(T*)
STATES: dict[int, list[tuple[int, ...]]] = {}


def build_closest_pair_laws() -> None:
    """The law of T when the first closest pair (in the order of the sorted state) always plays: by rounds."""
    for n in range(1, LARGEST_TOTAL + 1):
        states = list(partitions(n, most_parts_for(n)))
        STATES[n] = states
        step: dict[tuple[int, ...], tuple[tuple[int, ...], tuple[int, ...]] | None] = {}
        for s in states:
            if len(s) == 1:
                step[s] = None
                continue
            least = mindiff(s)
            a, b = next((a, b) for a in range(len(s)) for b in range(a + 1, len(s)) if s[a] - s[b] == least)
            step[s] = (canon(play(s, a, b)), canon(play(s, b, a)))
        g = {s: [1 if len(s) == 1 else 0] for s in states}
        for t in range(1, D + 1):
            for s in states:
                nxt = step[s]
                g[s].append(2**t if nxt is None else g[nxt[0]][t - 1] + g[nxt[1]][t - 1])
        for s in states:
            GG[s] = g[s]
            PHI[s] = pack([g[s][0]] + [g[s][t] - 2 * g[s][t - 1] for t in range(1, D + 1)])
            f = [0]
            for t in range(D):
                f.append(2 * f[t] + 2 * (2**t - g[s][t]))
            FS[s] = f


def phi(x) -> int:
    return PHI[canon(x)]


def tight(x, u: int, v: int, h: int) -> bool:
    """The definition before Lemma 2."""
    if x[u] - x[v] != h:
        return False
    if h >= 0 and not (x[u] > 0 and x[v] > 0):
        return False
    least = mindiff(x)
    return least is None or least >= h


def tight_counting_the_dead(x, u: int, v: int, h: int) -> bool:
    """A wrong reading of the definition: players with fortune 0 are compared as well."""
    values = sorted(x)
    return x[u] - x[v] == h and min(b - a for a, b in zip(values, values[1:])) >= h


DEAD = [0, 0]  # steps with h >= 1, and those that are not tight when the dead are counted


class Stop(Exception):
    pass


class Ctx:
    """Collects the claims of one case.  strict: every claim is a check.  Otherwise failures are only counted."""

    def __init__(self, strict: bool, label: str) -> None:
        self.strict = strict
        self.label = label
        self.bad = 0

    def ok(self, cond: bool, name: str) -> bool:
        if self.strict:
            check(cond, name, self.label)
        if not cond:
            self.bad += 1
        return bool(cond)


def step(ctx: Ctx, x, u: int, v: int, h: int):
    """Play the pair (u, v), claimed to be h-tight at x; also check the equation of Lemma 2 for this step."""
    if not ctx.ok(x[v] >= 1, "a unit is taken from a player who has one"):
        raise Stop
    ctx.ok(tight(x, u, v, h), f"the pair that plays is {h}-tight")
    if ctx.strict and h >= 1:
        DEAD[0] += 1
        DEAD[1] += not tight_counting_the_dead(x, u, v, h)
    y = play(x, u, v)
    ctx.ok(eq(phi(x), R(h) * phi(y)), "Phi(x) = r_h Phi(x + e_u - e_v) for this step")
    return y


def ew(x, i: int, j: int) -> int:
    """w E_p(x) for p = (i, j): w (Phi(x + p) + Phi(x - p)) - Phi(x), because 2 C(2) = 2/z = 1/w."""
    return (((phi(play(x, i, j)) + phi(play(x, j, i))) << KB) - phi(x)) & MASK


def closest_path(s: tuple[int, ...], pick: str = "first", rng: random.Random | None = None) -> list[int]:
    """Differences played when the richer player of a closest pair wins every round."""
    out = []
    while len(s) > 1:
        least = mindiff(s)
        pairs = [(a, b) for a in range(len(s)) for b in range(a + 1, len(s)) if s[a] - s[b] == least]
        a, b = pairs[0] if pick == "first" else pairs[-1] if pick == "last" else rng.choice(pairs)
        out.append(least)
        s = canon(play(s, a, b))
    return out


# ----------------------------------------------------------------------------------------------------------
# Exact linear algebra
# ----------------------------------------------------------------------------------------------------------


def solve(matrix: list[list[Fraction]], columns: list[list[Fraction]]) -> list[list[Fraction]]:
    n = len(matrix)
    a = [row[:] + [col[i] for col in columns] for i, row in enumerate(matrix)]
    for c in range(n):
        p = next(r for r in range(c, n) if a[r][c] != 0)
        a[c], a[p] = a[p], a[c]
        inv = 1 / a[c][c]
        a[c] = [v * inv for v in a[c]]
        for r in range(n):
            if r != c and a[r][c] != 0:
                f = a[r][c]
                a[r] = [v - f * w for v, w in zip(a[r], a[c])]
    return [[a[i][n + k] for i in range(n)] for k in range(len(columns))]


def walk_solve(a: int, b: int, weight: Fraction, cost) -> Fraction:
    """v(a) for v(p) = cost(p) + weight (v(p + 2) + v(p - 2)) / 2 inside, v = boundary value 1 if cost is None else 0."""
    if a == b:
        return Fraction(1 if cost is None else 0)
    places = list(range(-b + 2, b, 2))
    index = {p: k for k, p in enumerate(places)}
    matrix = [[Fraction(0)] * len(places) for _ in places]
    column = [Fraction(0)] * len(places)
    for p in places:
        k = index[p]
        matrix[k][k] += 1
        column[k] += Fraction(0) if cost is None else Fraction(cost(p))
        for nxt in (p + 2, p - 2):
            if abs(nxt) == b:
                if cost is None:
                    column[k] += weight / 2
            else:
                matrix[k][index[nxt]] -= weight / 2
    return solve(matrix, [column])[0][index[a]]


# ----------------------------------------------------------------------------------------------------------
# Part A.  Section 1 of the proof: the functions of z
# ----------------------------------------------------------------------------------------------------------


def part_a() -> None:
    before = CHECKS
    wrong2 = wrong3 = wrong_r = True
    for u in (Fraction(3, 2), Fraction(2), Fraction(5, 3), Fraction(9, 8), Fraction(3), Fraction(7, 4), Fraction(11, 10), Fraction(4, 3)):

        def C(k: int) -> Fraction:
            return (u**k + u**-k) / 2

        def S(k: int) -> Fraction:
            return (u**k - u**-k) / 2

        z = 1 / C(2)
        check(0 < z < 1, "0 < z < 1")

        def r(h: int) -> Fraction:
            return C(h) / C(h + 2)

        check(r(-1) == 1 and r(0) == z and r(-2) == 1 / z, "r_(-1) = 1, r_0 = z, r_(-2) = 1/z")
        check(S(1) * S(2) == (1 - z) / z * C(1), "S(1) S(2) = ((1 - z)/z) C(1)")
        for h in range(-8, 14):
            check(C(h + 2) + C(h - 2) == 2 * C(2) * C(h), "C(h+2) + C(h-2) = 2 C(2) C(h)")
            check(2 * C(2) == 1 / r(h) + r(h - 2), "(1)", h)
            check(C(h - 1) * C(h + 2) - C(h) * C(h + 1) == S(1) * S(2), "C(h-1)C(h+2) - C(h)C(h+1) = S(1)S(2)")
            check(r(h - 1) - r(h) == S(1) * S(2) / (C(h + 1) * C(h + 2)), "(2)", h)
            check(r(h) - r(h + 1) == r(h + 1) * (r(h - 1) - r(h)), "(3)", h)
            wrong2 = wrong2 and r(h - 1) - r(h) == S(1) * S(3) / (C(h + 1) * C(h + 2))
            wrong3 = wrong3 and r(h) - r(h + 1) == r(h) * (r(h - 1) - r(h))
            if h >= 0:
                o, e = (h + 1, h + 2) if h % 2 == 0 else (h + 2, h + 1)
                check((r(h - 1) - r(h)) / (1 - z) == (1 / z) * (C(1) / C(o)) * (C(0) / C(e)), "formula in (b)", h)
        # the mean of z^time for the walk, from the linear equations of the first step
        for b in range(1, 12):
            for a in range(b % 2, b + 1, 2):
                got = walk_solve(a, b, z, None)
                check(got == C(a) / C(b), "mean of z^(hitting time) = C(A)/C(B)", (a, b))
                if b - a == 2:
                    wrong_r = wrong_r and got == C(a) / C(a + 1)
    noticed("(2) with S(1) S(3) in place of S(1) S(2)", wrong2)
    noticed("(3) with the factor r_h in place of r_(h+1)", wrong3)
    noticed("r_h = C(h)/C(h + 1)", wrong_r)

    # the same as power series, up to degree D
    for h in range(0, 26):
        check(min(unpack(R(h))) >= 0, "(a): r_h has coefficients >= 0")
        check(in_p(ONE - R(h), 1), "(a): 1 - r_h in P_1", h)
        check(in_p(R(h - 1) - R(h), 1), "(b): r_(h-1) - r_h in P_1", h)
        o, e = (h + 1, h + 2) if h % 2 == 0 else (h + 2, h + 1)
        check(eq(2 * W * (R(h - 1) - R(h)), (ONE - 2 * W) * pack(hit_counts(1, o)) * pack(hit_counts(0, e))), "(b) as series", h)
        check(eq(R(h) - R(h + 1), R(h + 1) * (R(h - 1) - R(h))), "(3) as series", h)
        if h >= 1:
            check(eq(R(h), W * (ONE + R(h) * R(h - 2))), "(1) as series", h)
        check(walk_solve(h, h + 2, Fraction(1), lambda p: 1) == h + 1, "mean of tau_h is h + 1", h)
    noticed("r_h - r_(h-1) in P_1 (the order reversed)", all(in_p(R(h) - R(h - 1), 1) for h in range(0, 12)))
    noticed("r_(h-1) - r_h in P_0", all(in_p(R(h - 1) - R(h), 0) for h in range(1, 12)))
    # the expansion of a convex function used under Theorem 1
    for name, f in (("t^2", lambda t: t * t), ("2^t", lambda t: 2**t), ("|t - 7|", lambda t: abs(t - 7)), ("max(t, 5)", lambda t: max(t, 5))):
        good = all(
            f(n) == f(0) + (f(1) - f(0)) * n + sum((f(t + 1) - 2 * f(t) + f(t - 1)) * max(n - t, 0) for t in range(1, n + 2))
            for n in range(0, 40)
        )
        check(good, "phi(T) as a sum of the functions (T - t)^+", name)
    section("A  functions of z, hitting times, the sets P_k", before)


# ----------------------------------------------------------------------------------------------------------
# Part B.  The law of T*, Lemma 1, Lemma 2, Proposition 3, Theorem 2
# ----------------------------------------------------------------------------------------------------------


def runs_of(x, g: int) -> list[list[int]]:
    """Maximal sequences of alive players, fortunes going down in steps of g (g >= 1), at least two players."""
    by_value = {x[u]: u for u in alive(x)}
    out = []
    for value, u in by_value.items():
        if value + g in by_value:
            continue
        run = [u]
        while x[run[-1]] - g in by_value:
            run.append(by_value[x[run[-1]] - g])
        if len(run) >= 2:
            out.append(run)
    return out


def part_b(recorded: dict[tuple[int, ...], list[int]]) -> None:
    before = CHECKS
    rng = random.Random(20261228)
    lowest_degree = 0
    wrong_tight = wrong_path = wrong_tau = wrong_record = True
    multiset_differs = 0
    other_walk: dict[int, int] = {}
    for n in range(1, LARGEST_TOTAL + 1):
        for s in STATES[n]:
            series = PHI[s]
            coefficients = unpack(series)
            first = next((t for t, a in enumerate(coefficients) if a), None)
            if not check(first is not None, "the series of Phi is not cut off to nothing", s):
                continue
            lowest_degree = max(lowest_degree, first)
            if len(s) == 1:
                check(series == ONE, "Phi = 1 at final states")
                continue
            g = mindiff(s)
            x = s + (0,)
            # (4), (5), Proposition 3 for every closest pair
            for a, b in value_pairs(s):
                d = s[a] - s[b]
                up, down = phi(play(x, a, b)), phi(play(x, b, a))
                if d == g:
                    check(eq(series, R(g) * up), "(4) for every closest pair", (s, a, b))
                    check(eq(W * (up + down), series), "(5)", (s, a, b))
                    if g >= 1:
                        check(tight(play(x, b, a), a, b, g - 2), "Prop. 3: (u, v) is (g-2)-tight at x - c", (s, a, b))
                        check(eq(down, R(g - 2) * series) if g >= 1 else True, "Phi(x - c) = r_(g-2) Phi(x)", (s, a, b))
                    else:
                        check(eq(2 * W * down, series), "Phi(x - c) = r_(-2) Phi(x) for g = 0", (s, a, b))
                else:
                    # dropping the condition "no pair is closer" from the definition of tight
                    wrong_tight = wrong_tight and eq(series, R(d) * up)
            # Lemma 2 with h = -1 and a dead player, and with any tight pair
            for u in range(len(x)):
                for v in range(len(x)):
                    if u != v and x[u] - x[v] >= -1 and x[v] >= 1 and tight(x, u, v, x[u] - x[v]):
                        check(eq(series, R(x[u] - x[v]) * phi(play(x, u, v))), "Lemma 2", (x, u, v))
            # Theorem 2: the product along a path, for three ways of breaking ties
            paths = [closest_path(s, "first"), closest_path(s, "last"), closest_path(s, "random", rng)]
            for path in paths:
                if n <= 12:  # for more units the product follows from (4) at every state of the path, checked above
                    product = ONE
                    for d in path:
                        product = product * R(d) & MASK
                    check(eq(product, series), "Theorem 2: E z^(T*) is the product of the r_g along the path", s)
                check(sum(d + 1 for d in path) * 2 == n * n - squares(s), "sum of (g + 1) is (N^2 - sum x_i^2)/2", s)
            multiset_differs += sorted(paths[0]) != sorted(paths[1]) or sorted(paths[0]) != sorted(paths[2])
            if n <= 12:
                # wrong: the path on which the two largest fortunes play and the richer one wins
                t, product = s, ONE
                while len(t) > 1:
                    product = product * R(t[0] - t[1]) & MASK
                    t = canon(play(t, 0, 1))
                wrong_path = wrong_path and eq(product, series)
                # wrong: times of the walk from g to g + 2 or -(g + 4)
                product = ONE
                for d in paths[0]:
                    if d not in other_walk:
                        counts, places = [0], {d: 1}
                        for _ in range(D):
                            new: dict[int, int] = {}
                            hit = 0
                            for place, count in places.items():
                                for nxt in (place + 2, place - 2):
                                    if nxt == d + 2 or nxt == -(d + 4):
                                        hit += count
                                    else:
                                        new[nxt] = new.get(nxt, 0) + count
                            counts.append(hit)
                            places = new
                        other_walk[d] = pack(counts)
                    product = product * other_walk[d] & MASK
                wrong_tau = wrong_tau and eq(product, series)
            # Lemma 1, the two cases of its proof
            if g == 0:
                zero = [(a, b) for a, b in value_pairs(s) if s[a] == s[b]]
                for a, b in zero:
                    for a2, b2 in zero:
                        if s[a] != s[a2]:
                            xc = play(x, a, b)
                            ok = tight(xc, a2, b2, 0) and eq(phi(xc), R(0) * phi(play(xc, a2, b2)))
                            check(ok, "Lemma 1, g = 0: the other pair is closest in x + c", (s, a, b, a2, b2))
            else:
                runs = runs_of(x, g)
                for run in runs:
                    for k in range(1, len(run) - 1):
                        ck, ck1 = (run[k - 1], run[k]), (run[k], run[k + 1])
                        one, two = play(x, *ck), play(x, *ck1)
                        ok = tight(one, *ck1, g - 1) and tight(two, *ck, g - 1) and play(one, *ck1) == play(two, *ck)
                        check(ok and eq(phi(one), phi(two)), "Lemma 1: neighbouring pairs of one run", (s, run, k))
                for ra in runs:
                    for rb in runs:
                        if ra is rb:
                            continue
                        ctx = Ctx(True, f"Lemma 1, two runs, {s} {ra} {rb}")
                        na, nb = len(ra) - 1, len(rb) - 1
                        start = play(x, ra[na - 1], ra[na])
                        t = start
                        for k in range(na - 1, 0, -1):
                            t = step(ctx, t, ra[k - 1], ra[k], g - 1)
                        w = tuple(v + (u == ra[0]) - (u == ra[na]) for u, v in enumerate(x))
                        ctx.ok(t == w, "the state w")
                        ctx.ok(mindiff(w) is not None and mindiff(w) >= g, "in w all differences are >= g")
                        t = step(ctx, w, rb[nb - 1], rb[nb], g)
                        for k in range(nb - 1, 0, -1):
                            t = step(ctx, t, rb[k - 1], rb[k], g - 1)
                        w2 = tuple(v + (u == rb[0]) - (u == rb[nb]) for u, v in enumerate(w))
                        ctx.ok(t == w2, "the state w'")
                        ctx.ok(eq(phi(start), R(g) * power(R(g - 1), na + nb - 2) * phi(w2)), "Phi(x + c) = r_g r_(g-1)^(n+l-2) Phi(w')")
                        alt("Lemma 1, two runs, with the exponent n + l - 1", eq(phi(start), R(g) * power(R(g - 1), na + nb - 1) * phi(w2)))
            # the recorded list
            if s in recorded and n <= 12:
                check(sorted(recorded[s]) == sorted(paths[0]), "convex.json has the differences of the path", s)
                product = ONE
                for d in recorded[s][:-1] + [recorded[s][-1] + 1]:
                    product = product * R(d) & MASK
                wrong_record = wrong_record and eq(product, series)
    for n in range(13, 17):  # the recorded lists for 13 to 16 units, all states
        for s in partitions(n):
            if len(s) > 1:
                check(sorted(recorded.get(s, [-1])) == sorted(closest_path(s)), "convex.json has the differences of the path", s)
    for n in range(2, 14):  # the law of T*, by rounds, when the last or a random closest pair plays
        states = STATES[n]
        for pick in ("last", "random"):
            nxt = {}
            for s in states:
                if len(s) > 1:
                    pairs = [(a, b) for a in range(len(s)) for b in range(a + 1, len(s)) if s[a] - s[b] == mindiff(s)]
                    a, b = pairs[-1] if pick == "last" else rng.choice(pairs)
                    nxt[s] = (canon(play(s, a, b)), canon(play(s, b, a)))
            law = {s: 1 if len(s) == 1 else 0 for s in states}
            same = True
            for r in range(1, D + 1):
                law = {s: 2**r if len(s) == 1 else law[nxt[s][0]] + law[nxt[s][1]] for s in states}
                same = same and all(law[s] == GG[s][r] for s in states)
            check(same, f"the law of T* does not depend on how ties are broken ({pick} closest pair, {n} units)")
    check(lowest_degree <= D - 36, "every series has at least 36 degrees after its first term", lowest_degree)
    print(f"         the least T* is at most {lowest_degree} in all states used; D = {D}")
    print(f"         states where two ways of breaking ties give different lists of differences: {multiset_differs}")
    noticed("Phi(x) = r_d Phi(x + e_u - e_v) for pairs with a difference d that is not the least", wrong_tight)
    noticed("Theorem 2 along the path of the two largest fortunes", wrong_path)
    noticed("Theorem 2 with the walk stopped at g + 2 or -(g + 4)", wrong_tau)
    noticed("the recorded list with its last difference one larger", wrong_record)
    section("B  law of T*, Lemmas 1 and 2, Proposition 3, Theorem 2", before)


# ----------------------------------------------------------------------------------------------------------
# Part C.  Theorem 1 from the rules: dynamic programming over all pairs, and other strategies
# ----------------------------------------------------------------------------------------------------------

RULES = {
    "two largest": lambda s: (0, 1),
    "two smallest": lambda s: (len(s) - 2, len(s) - 1),
    "smallest against largest": lambda s: (0, len(s) - 1),
    "least positive difference": lambda s: min(
        ((a, b) for a in range(len(s)) for b in range(a + 1, len(s))), key=lambda p: (s[p[0]] == s[p[1]], s[p[0]] - s[p[1]])
    ),
}
BEST: dict[tuple[int, ...], list[int]] = {}  # 2^t max over strategies of E min(T, t), for at most 12 units


def part_c() -> None:
    before = CHECKS
    rounds = 150
    for n in range(1, 17):
        states = list(partitions(n))
        moves = {s: [(s[a] - s[b], canon(play(s, a, b)), canon(play(s, b, a))) for a, b in value_pairs(s)] for s in states}
        least = {s: (mindiff(s) if len(s) > 1 else None) for s in states}
        best = dict.fromkeys(states, 0)
        history = {s: [0] for s in states}
        all_good = True
        for t in range(rounds):
            new = {}
            for s in states:
                if len(s) == 1:
                    new[s] = 0
                    continue
                values = [(d, best[one] + best[two]) for d, one, two in moves[s]]
                top = max(v for _, v in values)
                all_good = all_good and all(v == top for d, v in values if d == least[s])
                new[s] = 2 ** (t + 1) + top
                history[s].append(new[s])
            best = new
        check(all_good, f"(6): every closest pair attains the largest mean of min(T, t), {n} units, t <= {rounds}")
        if n <= FULL:
            for s in states:
                if len(s) > 1:
                    check(history[s][: D + 1] == FS[s], "largest mean of min(T, t) = E min(T*, t) for all t <= D", s)
        if n <= 12:
            BEST.update(history)
            # the same question asked for E (T - k)^+ : least value over all strategies, by its own recursion
            low = {s: Fraction(n * n - squares(s), 2) for s in states}
            good = True
            for k in range(1, 81):
                new_low = {}
                for s in states:
                    if len(s) == 1:
                        new_low[s] = Fraction(0)
                        continue
                    values = [(d, (low[one] + low[two]) / 2) for d, one, two in moves[s]]
                    bottom = min(v for _, v in values)
                    good = good and all(v == bottom for d, v in values if d == least[s])
                    new_low[s] = bottom
                    good = good and bottom == Fraction(n * n - squares(s), 2) - Fraction(history[s][k], 2**k)
                low = new_low
            check(good, f"every closest pair attains the least mean of (T - k)^+, and it is E T - max E min(T, k); {n} units, k <= 80")
            # other rules: never better, and somewhere worse
            for name, rule in RULES.items():
                value = dict.fromkeys(states, 0)
                never_better, somewhere_worse = True, False
                for t in range(rounds):
                    new = {}
                    for s in states:
                        if len(s) == 1:
                            new[s] = 0
                            continue
                        a, b = rule(s)
                        new[s] = 2 ** (t + 1) + value[canon(play(s, a, b))] + value[canon(play(s, b, a))]
                        never_better = never_better and new[s] <= history[s][t + 1]
                        somewhere_worse = somewhere_worse or new[s] < history[s][t + 1]
                    value = new
                check(never_better, f"'{name}' never has a larger mean of min(T, t), {n} units")
                if n == 12:
                    noticed(f"'{name}' attains the largest mean of min(T, t) everywhere (12 units)", not somewhere_worse)
    section("C  Theorem 1 by dynamic programming over all pairs (all states up to 16 units)", before)


def part_c2() -> None:
    """Strategies that use the past, the number of the round, or extra randomness: exact laws, 60 rounds."""
    before = CHECKS
    rounds = 60
    rng = random.Random(7)

    def apply(s, va, vb):
        t = list(s)
        t.remove(va)
        t.remove(vb)
        return canon(t + [va + 1, vb - 1])

    def closest_values(s):
        g = mindiff(s)
        return next((s[a], s[b]) for a in range(len(s)) for b in range(a + 1, len(s)) if s[a] - s[b] == g)

    table: dict[tuple, tuple[int, int]] = {}

    def lookup(s, t):
        key = (s, t % 3)
        if key not in table:
            a, b = rng.sample(range(len(s)), 2)
            table[key] = (max(s[a], s[b]), min(s[a], s[b]))
        return table[key]

    # a policy gives [(weight, (va, vb))] with weights adding up to 2, and the next memory
    def sticky(s, mem, t):
        pair = mem if mem and mem[0] in s and mem[1] in s and (mem[0] != mem[1] or s.count(mem[0]) >= 2) else (s[0], s[1])
        return [(2, pair)]

    def sticky_memory(pair, richer_won):
        va, vb = (pair[0] + 1, pair[1] - 1) if richer_won else (pair[0] - 1, pair[1] + 1)
        return (max(va, vb), min(va, vb)) if min(va, vb) > 0 else None

    policies = {
        "the same pair until one of the two is ruined, then the two largest": (sticky, sticky_memory),
        "closest pair in even rounds, two largest in odd rounds": (lambda s, mem, t: [(2, closest_values(s) if t % 2 == 0 else (s[0], s[1]))], lambda pair, won: None),
        "two smallest after a win of the richer player, else a closest pair": (
            lambda s, mem, t: [(2, (s[-2], s[-1]) if mem else closest_values(s))],
            lambda pair, won: won,
        ),
        "a coin decides between a closest pair and the two largest": (lambda s, mem, t: [(1, closest_values(s)), (1, (s[0], s[1]))], lambda pair, won: None),
        "a random table of pairs, by state and round modulo 3": (lambda s, mem, t: [(2, lookup(s, t))], lambda pair, won: None),
    }
    for name, (policy, memory) in policies.items():
        never_better, somewhere_worse = True, False
        for n in range(2, 10):
            for start in partitions(n):
                if len(start) == 1:
                    continue
                law = {(start, None): 1}
                mean = Fraction(0)  # E min(T, t)
                for t in range(rounds):
                    mean += Fraction(sum(law.values()), 4**t)  # P(T > t)
                    new: dict[tuple, int] = {}
                    for (s, mem), mass in law.items():
                        for weight, (va, vb) in policy(s, mem, t):
                            assert va in s and vb in s and va >= vb >= 1
                            for won, nxt in ((True, apply(s, va, vb)), (False, apply(s, vb, va))):
                                if len(nxt) > 1:
                                    key = (nxt, memory((va, vb), won))
                                    new[key] = new.get(key, 0) + mass * weight
                    law = new
                    top = Fraction(BEST[start][t + 1], 2 ** (t + 1))
                    never_better = never_better and mean <= top
                    somewhere_worse = somewhere_worse or mean < top
        check(never_better, f"E min(T, t) <= E min(T*, t) for: {name}")
        noticed(f"as good as a closest pair for all t: {name}", not somewhere_worse)
    section("C2 strategies with memory, with the round number, with extra randomness (up to 9 units, 60 rounds)", before)


# ----------------------------------------------------------------------------------------------------------
# Part D.  Means and variances from exact linear equations; formula (1) of PROOF.md; Corollary 6
# ----------------------------------------------------------------------------------------------------------


def c_formula(s: tuple[int, ...], m: int, majorizing: list[tuple[int, ...]]) -> int:
    n = sum(s)
    if m == 0:
        return n * n - squares(s)
    return max(n * n - squares(y) - 2 * m * sum(k * v for k, v in enumerate(y)) for y in majorizing)


def part_d(recorded: dict[tuple[int, ...], list[int]], least_variance: dict[tuple[int, ...], int]) -> None:
    before = CHECKS
    rules = dict(RULES)
    rules["closest pair"] = lambda s: next((a, b) for a in range(len(s)) for b in range(a + 1, len(s)) if s[a] - s[b] == mindiff(s))
    var_tau: dict[int, Fraction] = {}

    def variance_of_tau(h: int) -> Fraction:
        if h not in var_tau:
            places = list(range(-h, h + 1, 2))
            index = {p: k for k, p in enumerate(places)}
            matrix = [[Fraction(0)] * len(places) for _ in places]
            for p in places:
                matrix[index[p]][index[p]] += 1
                for nxt in (p + 2, p - 2):
                    if abs(nxt) != h + 2:
                        matrix[index[p]][index[nxt]] -= Fraction(1, 2)
            (m1,) = solve(matrix, [[Fraction(1)] * len(places)])
            col = []
            for p in places:
                col.append(1 + sum(m1[index[nxt]] for nxt in (p + 2, p - 2) if abs(nxt) != h + 2))
            (m2,) = solve(matrix, [col])
            var_tau[h] = m2[index[h]] - m1[index[h]] ** 2
        return var_tau[h]

    wrong_linear = wrong_smallest = True
    for n in range(2, 10):
        states = list(partitions(n))
        index = {s: k for k, s in enumerate(states)}
        variances = {}
        for name, rule in rules.items():
            matrix = [[Fraction(0)] * len(states) for _ in states]
            ones, dsq, dlin = [], [], []
            sm = [[] for _ in range(n + 1)]
            nxt_of = {}
            for s in states:
                k = index[s]
                matrix[k][k] += 1
                if len(s) == 1:
                    ones.append(Fraction(0)), dsq.append(Fraction(0)), dlin.append(Fraction(0))
                    for m in range(n + 1):
                        sm[m].append(Fraction(0))
                    continue
                a, b = rule(s)
                d = s[a] - s[b]
                nxt_of[s] = (canon(play(s, a, b)), canon(play(s, b, a)))
                for t in nxt_of[s]:
                    matrix[k][index[t]] -= Fraction(1, 2)
                ones.append(Fraction(1)), dsq.append(Fraction(d * d)), dlin.append(Fraction(d))
                for m in range(n + 1):
                    sm[m].append(Fraction((d >= m) + (d >= m + 1)))
            cols = solve(matrix, [ones, dsq, dlin] + (sm if name == "closest pair" else []))
            m1 = cols[0]
            second = [Fraction(0) if len(s) == 1 else 1 + sum(m1[index[t]] for t in nxt_of[s]) for s in states]
            (m2,) = solve(matrix, [second])
            for s in states:
                k = index[s]
                var = m2[k] - m1[k] ** 2
                variances[name, s] = var
                check(2 * m1[k] == n * n - squares(s), "E T = (N^2 - sum x_i^2)/2 for every rule", (name, s))
                check(var == cols[1][k], "PROOF.md (1): Var T = E sum of d_t^2", (name, s))
                if len(s) > 2:
                    wrong_linear = wrong_linear and var == cols[2][k]
                if name == "closest pair":
                    path = closest_path(s)
                    check(var == sum(variance_of_tau(h) for h in path), "Var T* = sum of the variances of the tau_g", s)
                    check(var == least_variance.get(s), "Var T* is the least variance recorded in result.json", s)
                    majorizing = [y for y in states if majorizes(y, s)]
                    c = [c_formula(s, m, majorizing) for m in range(n + 3)]
                    for m in range(1, n + 1):
                        check(cols[3 + m][k] == c[m], "mean of sum s_M(d_t) under a closest pair = C_M (PROOF.md)", (s, m))
        for s in states:
            for name in RULES:
                check(variances["closest pair", s] <= variances[name, s], "the closest pair has no larger variance", (name, s))
            wrong_smallest = wrong_smallest and variances["two smallest", s] <= variances["closest pair", s]
        if n == 5:
            check(variances["closest pair", (2, 2, 1)] == 22 and variances["two smallest", (2, 2, 1)] == 24, "(2, 2, 1): 22 and 24, as in the source")
    noticed("Var T = E sum of d_t (not squared)", wrong_linear)
    noticed("'two smallest' has nowhere a larger variance than a closest pair", wrong_smallest)

    # Corollary 6
    wrong_half = wrong_shift = True
    for n in range(1, 17):
        states = list(partitions(n))
        for s in states:
            majorizing = [y for y in states if majorizes(y, s)]
            c = [c_formula(s, m, majorizing) for m in range(n + 4)]
            count = Counter(closest_path(s))
            for h in range(n + 1):
                check(2 * count[h] == c[h] - 2 * c[h + 1] + c[h + 2], "Corollary 6", (s, h))
                wrong_half = wrong_half and count[h] == c[h] - 2 * c[h + 1] + c[h + 2]
                wrong_shift = wrong_shift and 2 * count[h] == c[h + 1] - 2 * c[h + 2] + c[h + 3]
            for m in range(n + 2):
                check(c[m] == 2 * sum(k * max(h + 1 - m, 0) for h, k in count.items()), "C_M = 2 sum n_h max(h + 1 - M, 0)", (s, m))
    noticed("Corollary 6 without the division by 2", wrong_half)
    noticed("Corollary 6 with M shifted by one", wrong_shift)
    for m in range(1, 13):

        def psi(d: int) -> Fraction:
            d = abs(d)
            if d >= m:
                return Fraction(-((d - m) ** 2), 2)
            return Fraction(0) if (d - m) % 2 == 0 else Fraction(-1, 2)

        for d in range(-40, 41):
            check(psi(d) - (psi(d + 2) + psi(d - 2)) / 2 == (abs(d) >= m) + (abs(d) >= m + 1), "the function psi of Corollary 6", (m, d))
        for h in range(0, 11):
            got = walk_solve(h, h + 2, Fraction(1), lambda p: (abs(p) >= m) + (abs(p) >= m + 1))
            check(got == 2 * max(h + 1 - m, 0), "mean of sum s_M over one passage = 2 max(h + 1 - M, 0)", (m, h))
    # "if the poorer player of a closest pair wins, the same pair is still closest": the pair plays on
    for n in range(2, FULL + 1):
        for s in STATES[n]:
            if len(s) == 1:
                continue
            g = mindiff(s)
            a, b = next((a, b) for a in range(len(s)) for b in range(a + 1, len(s)) if s[a] - s[b] == g)
            x = list(s)
            good = True
            for _ in range(g):  # the poorer one wins g times: the difference goes g, g - 2, ..., -g
                x[a] -= 1
                x[b] += 1
                good = good and mindiff(x) == abs(x[a] - x[b]) and x[a] > 0 and x[b] > 0
            check(good, "the same pair stays closest while its difference is at most g", s)
    section("D  means and variances by linear equations, PROOF.md (1), Corollary 6", before)


# ----------------------------------------------------------------------------------------------------------
# Part E.  Lemma 4
# ----------------------------------------------------------------------------------------------------------


def nothing_between(x, lo: int, hi: int) -> bool:
    return not any(lo < v < hi for v in x)


def part_e() -> None:
    before = CHECKS
    cases = Counter()
    for n in range(2, LARGEST_TOTAL + 1):
        for s in STATES[n]:
            if len(s) == 1:
                continue
            x = s + (0,)
            g = mindiff(x)
            closest = [(a, b) for a, b in value_pairs(s) if s[a] - s[b] == g]
            for i, j in value_pairs(s):
                q = x[i] - x[j]
                xp = play(x, i, j)
                label = f"Lemma 4, {s}, fortunes {x[i]} and {x[j]}"
                check(in_p(phi(xp) - phi(x), 1), "Lemma 4 for one move from the poorer to the richer player", label)
                if not nothing_between(x, x[j], x[i]):
                    # Step 2
                    l = next(u for u in range(len(x)) if x[j] < x[u] < x[i])
                    x1 = play(x, i, l)
                    ok = x[i] - x[l] < q and x1[l] >= x1[j] >= 1 and 0 <= x1[l] - x1[j] < q and play(x1, l, j) == xp
                    check(ok, "Lemma 4, Step 2: two moves with smaller differences", label)
                    continue
                # Step 1
                ctx = Ctx(True, label)
                if q == g:
                    ctx.ok(eq(phi(x), R(g) * phi(xp)), "case 1")
                    cases[1] += 1
                    continue
                above = [w for w in alive(x) if w not in (i, j) and x[w] - x[i] == g]
                below = [w for w in alive(x) if w not in (i, j) and x[j] - x[w] == g]
                for kind, players in ((2, above[:1]), (3, below[:1])):
                    for w in players:
                        cases[kind] += 1
                        c = (w, i) if kind == 2 else (j, w)
                        xc = play(x, *c)
                        ctx.ok(tight(x, *c, g), "c is a closest pair")
                        ctx.ok(step(ctx, xp, *c, g - 1) == play(xc, i, j), "x + p + c")
                        ctx.ok(xc[i] >= xc[j] >= 1 and nothing_between(xc, xc[j], xc[i]), "Step 1 applies to x + c")
                        ctx.ok(squares(xc) > squares(x), "Q grows")
                        both = phi(play(xc, i, j))
                        ctx.ok(eq(phi(xp) - phi(x), (R(g - 1) - R(g)) * both + R(g) * (both - phi(xc))), "formula of cases 2 and 3")
                        alt("Lemma 4, the formula of case 4 for a closest pair with i or j", eq(phi(xp) - phi(x), R(g) * (both - phi(xc))))
                if not above and not below:
                    cases[4] += 1
                    ctx.ok(all(i not in (a, b) and j not in (a, b) for a, b in [(u, v) for u in alive(x) for v in alive(x) if u != v and abs(x[u] - x[v]) == g]), "case 4: no closest pair has i or j")
                    ctx.ok(mindiff(xp) >= g, "case 4: in x + p all differences are >= g")
                    for a, b in closest:
                        xc = play(x, a, b)
                        ctx.ok(tight(xp, a, b, g) and eq(phi(xp), R(g) * phi(play(xp, a, b))), "case 4: c is closest in x + p")
                        ctx.ok(xc[i] >= xc[j] >= 1 and nothing_between(xc, xc[j], xc[i]), "case 4: Step 1 applies to x + c")
                        ctx.ok(eq(phi(xp) - phi(x), R(g) * (phi(play(xc, i, j)) - phi(xc))), "case 4: formula")
    print(f"         Step 1, cases 1 to 4: {cases[1]}, {cases[2]}, {cases[3]}, {cases[4]}")
    # all pairs of states, and Step 3
    wrong_reverse = wrong_squares = wrong_p0 = True
    pairs = 0
    for n in list(range(2, 15)) + [16, 21, 26, 34]:
        states = STATES[n]
        for x in states:
            for y in states:
                if x == y:
                    continue
                smaller = all(a >= b for a, b in zip(GG[y], GG[x]))  # P_y(T* <= t) >= P_x(T* <= t) for all t <= D
                if majorizes(y, x):
                    pairs += 1
                    check(smaller, "Lemma 4: Phi(y) - Phi(x) in P_1 when y majorizes x", (x, y))
                    wrong_reverse = wrong_reverse and all(a <= b for a, b in zip(GG[y], GG[x]))
                    wrong_p0 = wrong_p0 and in_p(PHI[y] - PHI[x], 0)
                    # Step 3
                    size = max(len(x), len(y))
                    xs, ys = list(x) + [0] * (size - len(x)), list(y) + [0] * (size - len(y))
                    k = next(r for r in range(size) if xs[r] != ys[r])
                    l = next(r for r in range(k + 1, size) if sum(xs[: r + 1]) == sum(ys[: r + 1]))
                    nxt = xs[:]
                    nxt[k] += 1
                    nxt[l] -= 1
                    ok = ys[k] > xs[k] and ys[l] < xs[l] and nxt == sorted(nxt, reverse=True) and majorizes(ys, nxt) and xs[k] >= xs[l] >= 1
                    check(ok, "Lemma 4, Step 3: the move from l to k", (x, y))
                elif squares(y) > squares(x):
                    wrong_squares = wrong_squares and smaller
    print(f"         pairs of states with y majorizing x: {pairs}")
    noticed("Lemma 4 in the other direction", wrong_reverse)
    noticed("Lemma 4 with P_0 in place of P_1", wrong_p0)
    noticed("Lemma 4 for every y with a larger sum of squares, majorizing or not", wrong_squares)
    section("E  Lemma 4", before)


# ----------------------------------------------------------------------------------------------------------
# Part F.  Lemma 5, case by case as written, on both sides of the mirror image
# ----------------------------------------------------------------------------------------------------------

ALT: dict[str, list[int]] = {}  # wrong formula -> [times tried, times it differed]


def alt(name: str, holds: bool) -> None:
    entry = ALT.setdefault(name, [0, 0])
    entry[0] += 1
    entry[1] += not holds


class Side:
    def __init__(self, here: bool, i: int, j: int, r1: list[int], r2: list[int]) -> None:
        self.here = here
        self.I, self.J = (i, j) if here else (j, i)
        self.Wg, self.Vg = (r1, r2) if here else (r2, r1)
        self.name = "here" if here else "mirror"

    def op(self, upper: int, lower: int) -> tuple[int, int]:
        """A pair, richer player first.  'upper' is the richer one here and the poorer one in the mirror image."""
        return (upper, lower) if self.here else (lower, upper)


def first_steps(ctx: Ctx, side: Side, x, i: int, j: int, g: int, q: int):
    Wg, I, op = side.Wg, side.I, side.op
    n = len(Wg)
    t = Wg[-1]
    x1 = play(x, *op(t, I))
    s = step(ctx, x, *op(Wg[0], I), g)
    for k in range(1, n):
        s = step(ctx, s, *op(Wg[k], Wg[k - 1]), g - 1)
    ctx.ok(s == x1, "first steps from x end in x'")
    s = play(x, i, j)
    s = step(ctx, s, *op(Wg[0], I), g - 1)
    for k in range(1, n):
        s = step(ctx, s, *op(Wg[k], Wg[k - 1]), g - 1)
    ctx.ok(s == play(x1, i, j), "first steps from x + p end in x' + p")
    A, B = phi(play(x1, i, j)), phi(play(x1, j, i))
    ctx.ok(eq(phi(x), R(g) * power(R(g - 1), n - 1) * phi(x1)), "(10), first part")
    ctx.ok(eq(phi(play(x, i, j)), power(R(g - 1), n) * A), "(10), second part")
    ctx.ok(x1[i] - x1[j] == q - 1 and x1[j] >= 1 and squares(x1) > squares(x), "p is a pair of alive players in x', Q grows")
    ctx.ok(majorizes(play(x1, i, j), play(x1, j, i)) and in_p(A - B, 1), "x' + p majorizes x' - p, A - B in P_1")
    ctx.ok(in_p(ew(x1, i, j), 2), "E_p(x') in P_2")
    return x1, A, B


def case_e(ctx: Ctx, side: Side, x, i: int, j: int, g: int, q: int, chain: list[int], e: list[int], count: bool) -> str:
    I, J, op = side.I, side.J, side.op
    m = len(chain) - 1
    O = side.Wg[0]
    y = play(x, j, i)
    x1, A, B = first_steps(ctx, side, x, i, j, g, q)
    yc = play(y, *op(O, I))
    ctx.ok(yc == play(x1, j, i), "x' - p = y + c")
    La = chain if side.here else chain[::-1]
    ea = e if side.here else [None] + e[:0:-1]
    ctx.ok(not (side.Vg and ea[m] == g) or ea[1] == g, "the choice of the side")
    EX, E1 = ew(x, i, j), ew(x1, i, j)
    rg, rg1 = R(g), R(g - 1)
    if m >= 2 and ea[1] == g:
        zeta = play(y, *op(O, La[1]))
        y1 = step(ctx, y, *op(I, La[1]), g)
        if ea[2] >= g + 1:
            ctx.ok(step(ctx, y1, *op(O, I), g) == zeta, "E1: y_1 to zeta")
        else:
            ctx.ok(m == 2, "E1: e_2 = g only if m = 2")
            ctx.ok(step(ctx, y1, *op(La[1], La[2]), g - 1) == x, "E1: y_1 to x")
            ctx.ok(step(ctx, zeta, *op(La[1], La[2]), g - 1) == x1, "E1: zeta to x'")
        ctx.ok(step(ctx, yc, *op(I, La[1]), g - 1) == zeta, "E1: y + c to zeta")
        Z = phi(zeta)
        ctx.ok(eq(phi(y), rg * rg * Z) and eq(B, rg1 * Z), "E1: Phi(y) = r_g^2 Z, B = r_(g-1) Z")
        ctx.ok(eq(EX, rg * E1 + W * (rg1 - rg) * (A - rg * Z)), "E1: formula for E_p(x)")
        ctx.ok(majorizes(play(x1, i, j), zeta) and in_p(A - rg * Z, 1), "E1: x' + p majorizes zeta, A - r_g Z in P_1")
        if count:
            alt("E1 with A - r_(g-1) Z", eq(EX, rg * E1 + W * (rg1 - rg) * (A - rg1 * Z)))
        return "E1"
    if ea[m] == g and all(ea[k] == g + 1 for k in range(1, m)):
        if m >= 2:
            ctx.ok(not side.Vg, "E2: R2 is empty for m >= 2")
        s = y
        for k in range(m, 0, -1):
            s = step(ctx, s, *op(La[k - 1], La[k]), g)
        ctx.ok(s == x, "E2: y to x")
        s = yc
        for k in range(m, 1, -1):
            s = step(ctx, s, *op(La[k - 1], La[k]), g)
        s = step(ctx, s, *op(La[0], La[1]), g - 1)
        ctx.ok(s == x1, "E2: y + c to x'")
        P1 = phi(x1)
        ctx.ok(eq(phi(y), power(rg, m + 1) * P1) and eq(B, power(rg, m - 1) * rg1 * P1), "E2: Phi(y) and B")
        ctx.ok(eq(EX, rg * E1 + W * (rg1 - rg) * (A - power(rg, m) * P1)), "E2: formula for E_p(x)")
        ctx.ok(majorizes(play(x1, i, j), x1) and in_p(A - power(rg, m) * P1, 1), "E2: x' + p majorizes x', A - r_g^m Phi(x') in P_1")
        if count:
            alt("E2 with r_g^(m-1) in place of r_g^m", eq(EX, rg * E1 + W * (rg1 - rg) * (A - power(rg, m - 1) * P1)))
        return "E2"
    ctx.ok(ea[1] >= g + 1, "E3: e_1 >= g + 1")
    if ea[m] >= g + 1:
        s_index = m
    else:
        large = [k for k in range(1, m) if ea[k] >= g + 2]
        if not ctx.ok(m >= 2 and not side.Vg and bool(large), "E3: m >= 2, R2 empty, some e_k >= g + 2"):
            if not large:
                raise Stop
        s_index = max(large)
    s = y
    for k in range(m, s_index, -1):
        s = step(ctx, s, *op(La[k - 1], La[k]), g)
    ystar = s
    if s_index < m:
        ctx.ok(ystar == play(y, *op(La[s_index], J)), "E3: the state y*")
    s = yc
    for k in range(m, s_index, -1):
        s = step(ctx, s, *op(La[k - 1], La[k]), g)
    ctx.ok(s == play(ystar, *op(O, I)), "E3: y + c to y* + c")
    ctx.ok(step(ctx, ystar, *op(O, I), g + 1) == s, "E3: (w, i) is (g+1)-tight at y*")
    ctx.ok(eq(phi(y), R(g + 1) * B), "E3: Phi(y) = r_(g+1) B")
    ctx.ok(eq(EX, rg * E1 + W * (rg1 - rg) * (A - R(g + 1) * B)), "E3: formula for E_p(x)")
    ctx.ok(in_p(A - R(g + 1) * B, 1), "E3: A - r_(g+1) B in P_1")
    if count:
        alt("E3 with r_g in place of r_(g+1)", eq(EX, rg * E1 + W * (rg1 - rg) * (A - rg * B)))
    return "E3" if s_index == m else "E3 with s < m"


def lemma5(x, i: int, j: int, stats: Counter, other_side: Counter) -> None:
    q, g = x[i] - x[j], mindiff(x)
    label = f"Lemma 5, {canon(x)}, fortunes {x[i]} and {x[j]}"
    ctx = Ctx(True, label)
    EX = ew(x, i, j)
    y, xp = play(x, j, i), play(x, i, j)
    ctx.ok(in_p(EX, 2), "Lemma 5: E_p(x) in P_2")
    alt("Lemma 5 with P_1 in place of P_2", in_p(EX, 1))
    alt("Lemma 5 for -E_p(x)", in_p(-EX, 2))
    # (7), with E min(T*, t) from the rounds
    c = next((a, b) for a in alive(x) for b in alive(x) if a != b and x[a] - x[b] == g)
    lhs = pack(FS[canon(play(x, *c))]) + pack(FS[canon(play(x, c[1], c[0]))]) - pack(FS[canon(xp)]) - pack(FS[canon(y)])
    ctx.ok(eq(lhs * (ONE - 2 * W) * (ONE - 2 * W), 2 * EX), "(7)")
    if q == g:
        ctx.ok(EX == 0, "E_p(x) = 0 for a closest pair")
        stats["p is closest"] += 1
        return
    players = range(len(x))
    al = alive(x)
    gname = "g = 0" if g == 0 else "g >= 1"
    # Case A
    found = False
    if g >= 1:
        for l in players:
            if not x[j] < x[l] < x[i]:
                continue
            for c, p2 in (((i, l), (l, j)), ((l, j), (i, l))):
                if x[c[0]] - x[c[1]] != g:
                    continue
                found = True
                q2 = x[p2[0]] - x[p2[1]]
                ctx.ok(g <= q2 < q, "A: the difference of p' is >= g and < q")
                ctx.ok(step(ctx, play(x, *p2), *c, g - 1) == xp, "A: from x + p' to x + p")
                minus = play(x, p2[1], p2[0])
                ctx.ok(step(ctx, y, *c, g - 1) == minus, "A: from x - p to x - p'")
                ctx.ok(eq(EX - ew(x, *p2), W * (ONE - R(g - 1)) * (phi(xp) - phi(minus))), "A: formula")
                ctx.ok(majorizes(xp, minus) and in_p(phi(xp) - phi(minus), 1), "A: x + p majorizes x - p'")
                ctx.ok(in_p(ew(x, *p2), 2), "A: E_p'(x) in P_2")
                alt("A with 1 - r_g in place of 1 - r_(g-1)", eq(EX - ew(x, *p2), W * (ONE - R(g)) * (phi(xp) - phi(minus))))
    if found:
        stats["A", gname] += 1
        return
    # the groups
    if g >= 1:
        by_value = {x[u]: u for u in al}
        r1, r2 = [], []
        while x[i] + g * (len(r1) + 1) in by_value:
            r1.append(by_value[x[i] + g * (len(r1) + 1)])
        while x[j] - g * (len(r2) + 1) in by_value:
            r2.append(by_value[x[j] - g * (len(r2) + 1)])
    else:
        r1 = [u for u in al if u != i and x[u] == x[i]]
        r2 = [u for u in al if u != j and x[u] == x[j]]
    g1, g2 = {i, *r1}, {j, *r2}
    closest = [(a, b) for a in al for b in al if a != b and x[a] - x[b] == g and (g > 0 or a < b)]
    ok = True
    for a, b in closest:
        if i in (a, b):
            ok = ok and x[a if b == i else b] == x[i] + g and (g == 0 or b == i)
        if j in (a, b):
            ok = ok and x[b if a == j else a] == x[j] - g and (g == 0 or a == j)
        for group in (g1, g2):
            ok = ok and ((a in group) == (b in group))
    ctx.ok(ok, "preparations: closest pairs with i, with j, and with a player of a group")
    ctx.ok(all(abs(x[a] - x[b]) >= q for a in g1 for b in g2), "a player of the first group and one of the second differ by >= q")
    if q >= g + 2:
        ok = mindiff(y) >= g and all(abs(y[a] - y[b]) == g + 1 for a, b in closest if i in (a, b) or j in (a, b))
        ctx.ok(ok, "(8)")
    else:
        ctx.ok(nothing_between(x, x[j], x[i]) and step(ctx, y, i, j, g - 1) == x, "(9)")
    # Case B
    outside = [(a, b) for a, b in closest if not ({a, b} & (g1 | g2))]
    if outside:
        seen = set()
        for a, b in outside:
            if (x[a], x[b]) in seen:
                continue
            seen.add((x[a], x[b]))
            xc = play(x, a, b)
            ctx.ok(eq(phi(x), R(g) * phi(xc)), "B: first equation")
            for start in (xp, play(xp, a, b)):
                s, prev = start, i
                for w in r1:
                    s, prev = step(ctx, s, w, prev, g - 1), w
                prev = j
                for v in r2:
                    s, prev = step(ctx, s, prev, v, g - 1), v
                if start is xp:
                    last = s
                    top, bottom = ([i] + r1)[-1], ([j] + r2)[-1]
                    ctx.ok(s == tuple(val + (u == top) - (u == bottom) for u, val in enumerate(x)), "B: the state s")
                    ctx.ok(tight(s, a, b, g), "B: c is g-tight at s")
                else:
                    ctx.ok(s == play(last, a, b), "B: the same pairs lead from x + p + c to s + c")
            ctx.ok(eq(phi(xp), R(g) * phi(play(xp, a, b))), "B: second equation")
            if q >= g + 2:
                ctx.ok(tight(y, a, b, g), "B: c is g-tight at y")
            else:
                ctx.ok(step(ctx, play(y, a, b), i, j, g - 1) == xc, "B: p is (g-1)-tight at y + c")
            ctx.ok(eq(phi(y), R(g) * phi(play(y, a, b))), "B: third equation")
            ctx.ok(eq(EX, R(g) * ew(xc, i, j)), "B: E_p(x) = r_g E_p(x + c)")
        stats["B", gname] += 1
        return
    for a, b in closest:  # wrong: Case B with a closest pair that has a player in a group
        if a != i and b != j and (g > 0 or (a not in (i, j) and b not in (i, j))):
            alt("B for a closest pair inside a group", eq(EX, R(g) * ew(play(x, a, b), i, j)))
    n, l = len(r1), len(r2)
    ctx.ok(n >= 1 or l >= 1, "outside Case B one of the groups has a second player")
    sides = [Side(True, i, j, r1, r2), Side(False, i, j, r1, r2)]
    if q == g + 1:
        for side in sides:
            if side.Wg:
                k = len(side.Wg)
                x1, A, B = first_steps(ctx, side, x, i, j, g, q)
                ctx.ok(step(ctx, x1, i, j, g) == play(x1, i, j), "C: p is g-tight at x'")
                ctx.ok(eq(EX, W * power(R(g - 1), k - 1) * (R(g - 1) - R(g)) * (ONE - R(g)) * A), "C: formula for E_p(x)")
                alt("C with 1 - r_(g-1) in place of 1 - r_g", eq(EX, W * power(R(g - 1), k - 1) * (R(g - 1) - R(g)) * (ONE - R(g - 1)) * A))
                stats["C", side.name, gname] += 1
        return
    if n >= 2 or l >= 2:
        for side in sides:
            Wg, I, op = side.Wg, side.I, side.op
            k = len(Wg)
            if k < 2:
                continue
            x1, A, B = first_steps(ctx, side, x, i, j, g, q)
            s = step(ctx, y, *op(Wg[1], Wg[0]), g)
            for r in range(2, k):
                s = step(ctx, s, *op(Wg[r], Wg[r - 1]), g - 1)
            ctx.ok(s == play(y, *op(Wg[-1], Wg[0])), "D: the state y + e_t - e_(w_1)")
            ctx.ok(step(ctx, s, *op(Wg[0], I), g) == play(x1, j, i), "D: the last step leads to x' - p")
            rg, rg1 = R(g), R(g - 1)
            ctx.ok(eq(phi(y), rg * rg * power(rg1, k - 2) * B), "D: Phi(y) = r_g^2 r_(g-1)^(n-2) B")
            E1 = ew(x1, i, j)
            ctx.ok(eq(EX, rg * power(rg1, k - 1) * E1 + W * power(rg1, k - 2) * (rg1 - rg) * (rg1 * A - rg * B)), "D: formula for E_p(x)")
            ctx.ok(in_p(rg1 * A - rg * B, 1), "D: r_(g-1) A - r_g B in P_1")
            alt("D with r_(g-1)^(n-1) in the second term", eq(EX, rg * power(rg1, k - 1) * E1 + W * power(rg1, k - 1) * (rg1 - rg) * (rg1 * A - rg * B)))
            stats["D", side.name, gname] += 1
        return
    # Case E
    between = sorted((u for u in players if x[j] < x[u] < x[i]), key=lambda u: -x[u])
    ctx.ok(len({x[u] for u in between}) == len(between), "E: the fortunes strictly between are different")
    chain = [i] + between + [j]
    m = len(chain) - 1
    e = [None] + [y[chain[k - 1]] - y[chain[k]] for k in range(1, m + 1)]
    ctx.ok(e[1] >= g and e[m] >= g and all(e[k] >= g + 1 for k in range(2, m)), "E: e_1, e_m >= g, the others >= g + 1")
    ok = True  # the other differences of neighbours in y
    order = sorted(alive(y), key=lambda u: -y[u])
    inner = set(chain)
    for a, b in zip(order, order[1:]):
        if a in inner and b in inner:
            continue
        d = y[a] - y[b]
        if b == i:
            ok = ok and (d == g + 1) == bool(r1) and d >= g + 1
        elif a == j:
            ok = ok and (d == g + 1 if r2 else d >= g + 2)
        else:
            ok = ok and d >= g + 1
    ctx.ok(ok, "E: the other differences of neighbours in y")
    if n == 1 and l == 1 and e[m] == g and e[1] >= g + 1:
        chosen = sides[1]
    elif n == 1:
        chosen = sides[0]
    else:
        chosen = sides[1]
    name = case_e(ctx, chosen, x, i, j, g, q, chain, e, True)
    stats[name, chosen.name, gname] += 1
    if n == 1 and l == 1:
        other = sides[0] if chosen is sides[1] else sides[1]
        dry = Ctx(False, label)
        try:
            case_e(dry, other, x, i, j, g, q, chain, e, False)
        except Stop:
            dry.bad += 1
        forced = e[m] == g and e[1] >= g + 1 or e[1] == g and e[m] >= g + 1
        other_side["forced" if forced else "free", "fails" if dry.bad else "holds"] += 1


def part_f() -> None:
    before = CHECKS
    stats: Counter = Counter()
    other_side: Counter = Counter()
    pairs = 0
    for n in range(2, LARGEST_TOTAL + 1):
        for s in STATES[n]:
            if len(s) == 1:
                continue
            x = s + (0,)
            for i, j in value_pairs(s):
                pairs += 1
                try:
                    lemma5(x, i, j, stats, other_side)
                except Stop:
                    check(False, "Lemma 5: a case could not be followed", (s, i, j))
    print(f"         states and pairs treated: {pairs}")
    for key in sorted(stats, key=str):
        print(f"         {key}: {stats[key]}")
    wanted = [(c, side, gg) for c in ("C", "D", "E1", "E2", "E3", "E3 with s < m") for side in ("here", "mirror") for gg in ("g = 0", "g >= 1")]
    for key in wanted + [("A", "g >= 1"), ("B", "g = 0"), ("B", "g >= 1")]:
        check(stats[key] > 0, "every case occurs, on both sides, with g = 0 and with g >= 1", key)
    print(f"         Case E with one player in each group, the side that was not chosen: {dict(other_side)}")
    noticed("Case E on the other side when the choice of the side is forced", other_side["forced", "fails"] == 0)
    noticed(f"every step stays tight when players with fortune 0 are counted (steps {DEAD[0]}, not tight {DEAD[1]})", DEAD[1] == 0)
    for name in sorted(ALT):
        tried, differed = ALT[name]
        noticed(f"{name} (tried {tried}, differed {differed})", differed == 0)
    section("F  Lemma 5, (7), all cases with their paths and formulas", before)


# ----------------------------------------------------------------------------------------------------------


def read_records() -> tuple[dict[tuple[int, ...], list[int]], dict[tuple[int, ...], int]]:
    folder = Path("problems") / "ruin_time_least_variance"
    recorded: dict[tuple[int, ...], list[int]] = {}
    least: dict[tuple[int, ...], int] = {}
    try:
        for entry in json.loads((folder / "convex.json").read_text()):
            for fortunes, differences in entry["differences"]:
                recorded[tuple(fortunes)] = list(differences)
        for entry in json.loads((folder / "result.json").read_text()):
            for fortunes, value in entry["least"]:
                least[tuple(fortunes)] = value
        check(len(recorded) == 914 and len(least) == 914, "the two recorded files have 914 states each")
    except (OSError, ValueError, KeyError, TypeError) as error:
        check(False, "the recorded files could not be read; run from the repository root", error)
    return recorded, least


def main() -> int:
    recorded, least = read_records()
    part_a()
    build_closest_pair_laws()
    print(f"[{time.time() - START:6.1f}s] laws of T* for {len(PHI)} states: all with at most {FULL} units, at most 5 players up to 21 units, 4 up to 26, 3 up to {LARGEST_TOTAL}")
    part_b(recorded)
    part_c()
    part_c2()
    part_d(recorded, least)
    part_e()
    part_f()
    print("wrong variants:")
    for name, seen in WRONG:
        print(f"  {'noticed' if seen else 'NOT NOTICED'}: {name}")
    print(f"run time {time.time() - START:.1f} s")
    print(f"{CHECKS} checks, {FAILS} failures")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
