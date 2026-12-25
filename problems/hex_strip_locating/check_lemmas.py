"""Check every lemma and displayed formula of PROOF.md on small cases, both sides computed from the definitions.

Added in the review by account D (2026-12-25).

    python check_lemmas.py [--dir PROBLEM_FOLDER] [--self-test]

certificate.json and result.json are read as data only; nothing from problems/ is imported. Standard library,
exact integers and Fractions. Not covered: the details of lower_b.cpp (section 3, a cross-check only), and the two
statements of "Sharpness" that PROOF.md says are known by program only (k <= 130 and even a).
"""

from __future__ import annotations

import heapq
import json
import random
import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

# Deliberate mistakes, switched on by --self-test only; each must produce a failure.
MUTATIONS = (
    "value",
    "ld_without_locating",
    "lemma1_without_2",
    "cover",
    "trapezoid_needs_3",
    "shift_e",
    "pattern",
    "certificate",
    "lemma5_one_too_strong",
)
MUT: set[str] = set()


class Tally:
    def __init__(self) -> None:
        self.t: dict[str, list[int]] = {}

    def __call__(self, name: str, ok: object) -> None:
        c = self.t.setdefault(name, [0, 0])
        c[0] += 1
        c[1] += not ok

    def failed(self) -> int:
        return sum(f for _, f in self.t.values())


def s_of(k):
    return k + 4 if k % 3 == 1 else k + 2


def n_of(k):
    return k + 2 if k % 3 == 1 else k + 1


def value(k):
    s = s_of(k) + (1 if "value" in MUT else 0)
    return F(1, 3) if k % 3 == 0 else F(1, 3) + F(1, 3 * k * s)


# ---------- section 0: the graph and periodic sets ----------


def nbrs(k, v, lo=0):
    i, x = v
    out = [(i, x - 1), (i, x + 1)]
    j = i + 1 if (i + x) % 2 else i - 1
    if lo <= j < lo + k:
        out.append((j, x))
    return out


class Per:
    """A set of the strip with rows lo..lo+k-1, invariant under x -> x+L (L even)."""

    def __init__(self, k, L, members, lo=0):
        self.k, self.L, self.lo = k, L, lo
        self.m = {(i, x % L) for i, x in members}

    def has(self, v):
        return (v[0], v[1] % self.L) in self.m

    def nb(self, v):
        return nbrs(self.k, v, self.lo)

    def ins(self, v):
        return frozenset(w for w in self.nb(v) if self.has(w))

    def verts(self, x0=0, x1=None):
        x1 = self.L if x1 is None else x1
        return [(i, x) for x in range(x0, x1) for i in range(self.lo, self.lo + self.k)]

    def ld_at(self, v):
        if self.has(v):
            return True
        mine = self.ins(v)
        if not mine:
            return False
        if "ld_without_locating" in MUT:
            return True
        near = {z for w in self.nb(v) for z in self.nb(w)} - {v}
        return all(self.has(z) or self.ins(z) != mine for z in near)

    def is_ld(self):
        return all(self.ld_at(v) for v in self.verts())

    def p(self, c):
        return sum(1 for w in self.nb(c) if not self.has(w) and len(self.ins(w)) == 1)

    def D(self, v):
        if self.has(v):
            return (1 - self.p(v)) + (3 - len(self.nb(v))) + len(self.ins(v))
        return 1 if len(self.ins(v)) == 3 else 0

    def density(self):
        return F(len(self.m), self.k * self.L)

    def count(self, x0, x1):
        return sum(1 for v in self.verts(x0, x1) if self.has(v))


def random_ld(k, L, rng):
    s = Per(k, L, [(i, x) for i in range(k) for x in range(L)])
    order = sorted(s.m)
    rng.shuffle(order)
    for v in order:
        s.m.discard(v)
        near = {v, *s.nb(v)}
        near |= {z for w in list(near) for z in s.nb(w)}
        if not all(s.ld_at(u) for u in near):
            s.m.add(v)
    return s


def bfs(s, w, r):
    dist, front = {w: 0}, [w]
    for d in range(1, r + 1):
        new = []
        for v in front:
            for z in s.nb(v):
                if z not in dist:
                    dist[z] = d
                    new.append(z)
        front = new
    return dist


def check_basics(say, sets):
    for k in range(1, 9):
        for i in range(k):
            for x in range(4):
                lost = (i == 0 and x % 2 == 0) or (i == k - 1 and (k - 1 + x) % 2 == 1)
                say("0: degrees", len(nbrs(k, (i, x))) == (2 if lost else 3))
                # the other parity convention is this graph moved by one column
                even = [(i, x - 1), (i, x + 1)] + ([(i + 1, x)] if (i + x) % 2 == 0 and i + 1 < k else [])
                even += [(i - 1, x)] if (i - 1 + x) % 2 == 0 and i > 0 else []
                say("0: odd and even conventions", {(a, b + 1) for a, b in even} == set(nbrs(k, (i, x + 1))))
    rng = random.Random(11)
    for k in range(1, 8):
        for _ in range(60):
            S = Per(k, 8, [(i, x) for i in range(k) for x in range(8) if rng.randrange(5) < rng.choice((2, 3, 4))])
            dom = all(S.has(v) or S.ins(v) for v in S.verts())
            say("Lemma 0", S.is_ld() == (dom and all(S.p(v) <= 1 for v in S.verts() if S.has(v))))
    for k in range(1, 7):
        S = Per(k, 2, [])
        for x0, i in product((0, 1), range(k)):
            for (_, x), d in bfs(S, (i, x0), 30).items():
                if abs(x - x0) <= 18:
                    say("Lemma 2: |x-x'| <= distance <= |x-x'|+2k+1", abs(x - x0) <= d <= abs(x - x0) + 2 * k + 1)
    for S in sets:
        k, L = S.k, S.L
        for v in S.verts():
            say("defects are integers >= 0", S.D(v) >= 0)
        for n in range(1, 2 * L):
            x0 = (7 * n) % L
            W = S.verts(x0, x0 + n)
            inW = set(W)
            SW = [c for c in W if S.has(c)]
            out = [v for v in W if not S.has(v)]
            E = sum(1 for c in SW for v in S.nb(c) if not S.has(v))
            Fp = sum(len(S.ins(v)) for v in out)
            P = sum(1 for v in out if len(S.ins(v)) == 1)
            T = sum(1 for v in out if len(S.ins(v)) == 3)
            Q = sum(S.p(c) for c in SW)
            tot = sum(S.D(v) for v in W)
            main = (1 if "lemma1_without_2" in MUT else 2) * (3 * len(SW) - k * n)
            say("Lemma 1: |E-F| <= 2k", abs(E - Fp) <= 2 * k)
            say("Lemma 1: E = sum (d-t)", E == sum(len(S.nb(c)) - len(S.ins(c)) for c in SW))
            say("Lemma 1: F = 2(kn-|S W|) - P + T", Fp == 2 * (k * n - len(SW)) - P + T)
            say("Lemma 1: |P-Q| <= 2k", abs(P - Q) <= 2 * k)
            say("Lemma 1: identity", tot == main + (P - Q) + (Fp - E))
            say("Lemma 1: statement", abs(tot - main) <= 4 * k and len(inW) == k * n)
        R = sum(S.D(v) for v in S.verts())
        say("Lemma 2b: density = 1/3 + R/(6kL)", S.density() == F(1, 3) + F(R, 6 * k * L))


def check_balls(say, sets):
    for S in sets[::9]:
        r = 300
        d = bfs(S, (0, 1), r)
        ball = [v for v, t in d.items() if t > 0]
        say("density by N_r(w)", abs(F(sum(map(S.has, ball)), len(ball)) - S.density()) <= F(S.L + 4 * S.k + 4, r))


# ---------- section 3: labels, and Lemmas 3 to 5 on a column graph built from the definition ----------


def label(S, v, w):
    a, b = S.has(v), S.has(w)
    if a and b:
        return 0
    if not a and not b:
        return 1
    if a:
        return 2 if len(S.ins(w)) == 1 else 3
    return 4 if len(S.ins(v)) == 1 else 5


FLIP = (0, 1, 4, 5, 2, 3)


def vertex_rules(deg):
    """Every tuple of labels a vertex of this degree can see in an LD set, with its defects, from the definitions."""
    table = {}
    for inside in (True, False):
        for kinds in product(range(3), repeat=deg):
            if inside:  # neighbour: 0 in S, 1 outside and private to us, 2 outside, not private
                p = kinds.count(1)
                if p <= 1:
                    table[tuple((0, 2, 3)[t] for t in kinds)] = (1 - p) + (3 - deg) + kinds.count(0)
            elif 2 not in kinds:  # neighbour: 0 in S, 1 outside
                n = kinds.count(0)
                if n >= 1:
                    table[tuple((4 if n == 1 else 5) if t == 0 else 1 for t in kinds)] = 1 if n == 3 else 0
    return table


RULES = {d: vertex_rules(d) for d in (2, 3)}


def check_labels(say, sets):
    for S in sets:
        for v in S.verts():
            seen = tuple(label(S, v, w) for w in S.nb(v))
            say("3: labels of an LD set satisfy the rules, and give D", RULES[len(seen)].get(seen) == S.D(v))
            for w in S.nb(v):
                say("3: FLIP turns the label round", FLIP[label(S, v, w)] == label(S, w, v))
    for k, L in ((1, 10), (2, 6), (3, 4)):
        cells = [(i, x) for i in range(k) for x in range(L)]
        for mask in range(1 << len(cells)):
            S = Per(k, L, [c for b, c in enumerate(cells) if mask >> b & 1])
            ok = all(tuple(label(S, v, w) for w in S.nb(v)) in RULES[len(S.nb(v))] for v in cells)
            say("3: the rules accept exactly the LD sets", ok == S.is_ld())


def column_graph(k):
    """States (parity of the next column, four columns of S); a step adds a column and settles the middle one of five."""
    cache = {}

    def steps(state):
        if state not in cache:
            par, cols = state
            out = []
            for new in range(1 << k):
                five = cols + (new,)
                y = (par - 3) % 2 + 4  # true column of five[2], same parity
                S = Per(k, 64, [(i, y - 2 + j) for j in range(5) for i in range(k) if five[j] >> i & 1])
                col = [(i, y) for i in range(k)]
                if all((S.has(v) or S.ins(v)) and (not S.has(v) or S.p(v) <= 1) for v in col):
                    out.append(((par ^ 1, five[1:]), sum(S.D(v) for v in col)))
            cache[state] = out
        return cache[state]

    states = [(par, cols) for par in (0, 1) for cols in product(range(1 << k), repeat=4)]
    return states, steps


def search(states, steps, P, Q):
    m = Q // P
    front = set(states)
    for _ in range(m):
        front = {t for s in front for t, c in steps(s) if c == 0}
    val = {s: -P * m for s in front}
    todo = list(val)
    while todo:
        s = todo.pop()
        for t, c in steps(s):
            a = val[s] - P + Q * c
            if a < 0 and a < val.get(t, 0):
                val[t] = a
                todo.append(t)
                if a < -50 * Q:
                    return None, None
    return val, min([-P * m, *val.values()])


def check_search(say, sets):
    for k in (1, 2):
        states, steps = column_graph(k)
        P, Q = 2, s_of(k)
        m = Q // P
        val, least = search(states, steps, P, Q)
        say("Theorem A: the search ends at rate 2/s", val is not None)
        if val is None:
            continue
        # every negative sequence of length up to 12 from every state
        best = {s: 0 for s in states}
        for n in range(1, 13):
            new = {}
            for s, a in best.items():
                for t, c in steps(s):
                    b = a + Q * c - P
                    if b < 0 and (t not in new or b < new[t]):
                        new[t] = b
                    if n <= min(m, 12) and c:
                        say("Lemma 4: the first min(m,n) steps of a negative sequence are free", a + Q * c - P >= 0)
            best = new
            if best:
                say("Lemma 5: a_n >= min(-Pm, least recorded)", min(best.values()) >= least + ("lemma5_one_too_strong" in MUT))
        B = -least
        for S in (S for S in sets if S.k == k):
            cost = [sum(S.D((i, x % S.L)) for i in range(k)) for x in range(3 * S.L)]
            for x0, n in product(range(S.L), range(1, 2 * S.L)):
                say("Lemma 3: n columns hold >= (P/Q)n - B/Q defects", Q * sum(cost[x0 : x0 + n]) >= P * n - B)
        # Theorem A and C for this k, exactly: no cycle below the value, one below any larger value
        for rate, stops in ((F(2, s_of(k)), True), (F(2, s_of(k)) + F(1, 50), False)):
            h = dict.fromkeys(states, 0)
            settled = False
            for _ in range(400):
                changed = False
                for s in states:
                    for t, c in steps(s):
                        w = h[s] + rate.denominator * c - rate.numerator
                        if w < h[t]:
                            h[t], changed = w, True
                if not changed:
                    settled = True
                    break
                if min(h.values()) < -60 * rate.denominator:
                    break
            say("Theorem A/C: least mean number of defects per column is 2/s (k=1,2)", settled == stops)
    rng = random.Random(2)
    for _ in range(3000):
        P, Q = rng.randrange(1, 4), rng.randrange(1, 9)
        c = [rng.choice((0, 0, 0, 1, 2)) for _ in range(rng.randrange(1, 12))]
        a = [Q * sum(c[:j]) - P * j for j in range(len(c) + 1)]
        h = max(j for j in range(len(a)) if a[j] == max(a))
        say("Lemma 3: after the last maximum the sequence is negative", all(a[j] - a[h] < 0 for j in range(h + 1, len(a))))


# ---------- section 4 ----------


def in_O(j, x):
    r = j % 6
    if "pattern" in MUT and r == 4:
        return x % 6 in (1, 5)
    if r in (0, 3):
        return x % 3 == 0
    if r in (1, 2):
        return x % 6 in (1, 5)
    return x % 6 in (2, 4)


def shift_of(k):
    e = -1 if k % 3 == 2 else 1
    return -e if "shift_e" in MUT else e


def thm_b(k):
    s, e = s_of(k), shift_of(k)
    lo = 0 if k % 3 == 2 else 1
    members = []
    for j in range(lo, lo + k):
        for x in range(2 * s):
            t = min(x, 2 * s - x)
            if in_O(j, t) if t <= j else in_O(j + e, t + e):
                members.append((j, x))
    return Per(k, 2 * s, members, lo)


TABLE = """0,0 y 0,-1 0,1 -1,0 -
0,1 n 0,0 0,2 1,1 0,0;1,1
0,2 n 0,1 0,3 -1,2 0,3;-1,2
0,3 y 0,2 0,4 1,3 -
1,0 n 1,-1 1,1 2,0 1,-1;1,1
1,1 y 1,0 1,2 0,1 -
1,2 n 1,1 1,3 2,2 1,1
1,3 n 1,2 1,4 0,3 0,3
2,0 n 2,-1 2,1 1,0 2,-1;2,1
2,1 y 2,0 2,2 3,1 -
2,2 n 2,1 2,3 1,2 2,1
2,3 n 2,2 2,4 3,3 3,3"""


def check_pattern(say):
    pair = lambda t: tuple(map(int, t.split(",")))
    for j, x in product(range(-9, 12), range(-12, 13)):
        a = in_O(j, x)
        say("(O1)", a == in_O(j + 3, x + 3) == in_O(j, x + 6) == in_O(j, -x))
        say("(O2)", a == in_O(3 - j, x))
        say("(O3)", not (a and x - j in (1, 2)))
    plane = Per(48, 6, [(j, x) for j in range(-18, 30) for x in range(6) if in_O(j, x)], -18)
    for row in TABLE.split("\n"):
        v, inside, a, b, c, want = row.split()
        v = pair(v)
        say("Lemma 6 table: membership", plane.has(v) == (inside == "y"))
        say("Lemma 6 table: neighbours", sorted(map(pair, (a, b, c))) == sorted(plane.nb(v)))
        say("Lemma 6 table: neighbours in O", sorted(plane.ins(v)) == ([] if want == "-" else sorted(map(pair, want.split(";")))))
        say("Lemma 6: private kinds", plane.has(v) or (len(plane.ins(v)) == 1) == (v in ((1, 2), (1, 3), (2, 2), (2, 3))))
    for v in product(range(12), range(12)):
        say("Lemma 6: O is perfect", plane.ld_at(v) and plane.D(v) == 0)


def check_sets(say):
    for k in (k for k in range(1, 30) if k % 3):
        s, e, S = s_of(k), shift_of(k), thm_b(k)
        lo = S.lo
        rows = range(lo, lo + k)
        say("Theorem B: LD", S.is_ld())
        say("Theorem B: density 1/3 + 1/(3ks)", S.density() == value(k))
        D = {v: S.D(v) for v in S.verts() if S.D(v)}
        if k % 3 == 2:
            want = {(0, 0): 2, (k - 1, s): 2}
        else:
            want = {(j, x % (2 * s)): 1 for j, x in ((1, 1), (1, -1), (k, s - 1), (k, s + 1))}
        say("Lemma 10: where the defects are", D == want)
        for j in rows:
            say("Lemma 7: j+2 <= s-1", j + 2 <= s - 1)
            for x in range(-2 * s, 2 * s + 1):
                if abs(x) <= j + 2:
                    say("Lemma 7a", S.has((j, x)) == in_O(j, x))
                if j + 1 <= x <= 2 * s - j - 1:
                    say("Lemma 7b", S.has((j, x)) == in_O(j + e, x + e))
                say("Lemma 7: O' is invariant under x -> 2s-x", in_O(j + e, 2 * s - x + e) == in_O(j + e, x + e))
                say("Lemma 8: |x|-j changes by at most 1", all(abs((abs(b) - a) - (abs(x) - j)) <= 1 for a, b in nbrs(999, (j, x), -99)))
        js = lambda j: (k - 1 - j) if e == -1 else (k + 1 - j)
        for j, x in S.verts():
            tv = (js(j), s - x)
            say("Lemma 9: parity formula", js(j) - 1 + s - x == (2 * k if e == -1 else 2 * k + 4) - (j + x))
            say("Lemma 9: tau is an automorphism of H", {(js(a), s - b) for a, b in S.nb((j, x))} == set(S.nb(tv)))
            say("Lemma 9: tau(v) in O' iff v in O", in_O(js(j) + e, s - x + e) == in_O(j, x))
            say("Lemma 9: tau keeps S", S.has((j, x)) == S.has(tv))
            G = nbrs(999, (j, x), -99)
            near = {(j, x), *G, *(z for w in G for z in nbrs(999, w, -99))} if S.has((j, x)) else set(S.nb((j, x)))
            near = [z for z in near if z[0] in rows]
            say(
                "Lemma 8: a model agrees with S near v",
                any(
                    all(S.has((a, b)) == in_O(a + d, b - 2 * s * t + d) for a, b in near)
                    for d in (0, e)
                    for t in (-1, 0, 1)
                ),
            )
            if S.has((j, x)) and len(S.nb((j, x))) == 3:
                say("Lemma 10: an element with three edges has no defect", S.D((j, x)) == 0 and S.p((j, x)) == 1)
            if not S.has((j, x)):
                say("Lemma 10: outside vertices have 1 or 2 neighbours in S", len(S.ins((j, x))) in (1, 2))
        if "shift_e" not in MUT:
            N = n_of(k)
            for a in range(1, 2 * s, 2):
                T = trapezoid(k, a, N)
                S0 = Per(k, 2 * s, [(j - lo, x + lo) for j, x in S.m])
                say("Sharpness: T(a) and T'(a) have exactly 2 defects in S", sum(S0.D(v) for v in T) == 2 == sum(S0.D((k - 1 - i, x - k)) for i, x in T))
    for k in (3, 6, 9, 12):
        S = Per(k, 2, [(i, x) for i in range(k) for x in range(2) if (i % 3 == 0 and (i + x) % 2) or (i % 3 == 2 and not (i + x) % 2)])
        say("Multiples of 3: LD of density 1/3", S.is_ld() and S.density() == F(1, 3))


# ---------- section 5 ----------


def trapezoid(k, a, N):
    return [(i, x) for i in range(k) for x in range(a + i, a + 2 * N - 1 - i)]


def check_cover(say):
    for k in (k for k in range(1, 20) if k % 3):
        s, N = s_of(k), n_of(k)
        say("5: s = 2N - k", s == 2 * N - k)
        for i in range(k):
            row = [x for r, x in trapezoid(k, 1, N) if r == i]
            kinds = [(i + x) % 2 for x in row]
            say("5: row i of T has N-i A's and N-i-1 B's", (kinds.count(1), kinds.count(0)) == (N - i, N - i - 1) and kinds[0] == kinds[-1] == 1)
        say("5: last row has 3 or 2 A's", N - k + 1 == (3 if k % 3 == 1 else 2))
        T = {a: set(trapezoid(k, a, N)) for a in range(-61, 80, 2)}
        Tp = {a: {(k - 1 - i, x - k) for i, x in t} for a, t in T.items()}
        for i, x in product(range(k), range(0, 6)):
            v, A = (i, x), (i + x) % 2
            one, two = sum(v in t for t in T.values()), sum(v in t for t in Tp.values())
            say("Lemma 11: number of a with v in T(a)", one == (N - i if A else N - i - 1))
            say("Lemma 11: number of a with v in T'(a)", two == (N - k + i if A else N - k + 1 + i))
            say("Lemma 11: every vertex in exactly s sets", one + two == s + ("cover" in MUT))
        for y, m in product((0, 1), (1, 2, 5)):
            cols = [x for a in range(y + 1, y + 2 * m + 1) if a % 2 for t in (T[a], Tp[a]) for _, x in t]
            say("Lemma 11: the 2m sets lie in columns y+1-k .. y+2m+2N-2", y + 1 - k <= min(cols) and max(cols) <= y + 2 * m + 2 * N - 2)
        for n in range(2 * N - 2 + k, 6 * N + 40):
            m = (n - (2 * N - 2 + k)) // 2
            M = F(2 * (2 * N + k), s)
            say("Lemma 11: 4m/s >= 2n/s - M", F(4 * m, s) >= F(2 * n, s) - M)
            say("Stronger form: M = 2+4k/s < 6 and (M+4k)/6 < k+1", M == 2 + F(4 * k, s) < 6 and (M + 4 * k) / 6 < k + 1)


def out_of(aut, word):
    q = 0
    for c in word:
        q = aut["next"][q][c]
    return aut["output"][q]


def check_rows_of_sets(say, sets, V):
    for S in sets:
        k = S.k
        if not k % 3:
            continue
        s, N = s_of(k), n_of(k)
        for y in range(S.L):
            for n in range(1, 2 * S.L, 3):
                tot = sum(S.D(v) for v in S.verts(y, y + n))
                say("Lemma 11: n columns hold >= 2n/s - M defects", tot >= F(2 * n, s) - F(2 * (2 * N + k), s))
                say("Theorem C, stronger form", S.count(y, y + n) >= k * n * value(k) - k - 1)
        need = 3 if "trapezoid_needs_3" in MUT else 2
        for a in range(1, S.L, 2):
            T = trapezoid(k, a, N)
            say("Lemma 13: T(a) has at least 2 defects", sum(S.D(v) for v in T) >= need)
            say("Lemma 11: T'(a) has at least 2 defects", sum(S.D((k - 1 - i, x - k)) for i, x in T) >= 2)
            sofar, prev = 0, None
            for i in range(k):
                d = sum(S.D((i, x)) for x in range(a + i, a + 2 * N - 1 - i))
                sofar += d
                w = [label(S, (i, x), (i + 1, x)) for x in range(a + i, a + 2 * N - 1 - i, 2)] if i < k - 1 else None
                if i:
                    up = [label(S, (i - 1, x), (i, x)) for x in range(a + i - 1, a + 2 * N - i, 2)]
                    say("5: the upper word of row i (side sites included) is w_(i-1)", up == prev)
                if k == 1:
                    say("Lemma 12c on rows of LD sets", d >= 2)
                elif i == 0:
                    say("Lemma 12a on rows of LD sets", d >= out_of(V[1], w))
                elif i < k - 1:
                    say("Lemma 12b on rows of LD sets", d >= out_of(V[(i + 1) % 3], w) - out_of(V[i % 3], prev))
                else:
                    say("Lemma 12d/e on rows of LD sets", d >= 2 - out_of(V[1 if k % 3 == 2 else 0], prev))
                if i < k - 1:
                    say("Lemma 13: rows 0..i hold >= V_(i+1)(w_i)", sofar >= out_of(V[(i + 1) % 3], w))
                    prev = w
        r = lambda v: (k - 1 - v[0], v[1] + k)
        say("Lemma 11: r is an automorphism", all({r(w) for w in S.nb(v)} == set(S.nb(r(v))) for v in S.verts()))
        R = Per(k, S.L, [r(v) for v in S.m])
        say("Lemma 11: r keeps LD and defects", R.is_ld() and all(R.D(r(v)) == S.D(v) for v in S.verts()))


def rows_hold(above, below, need, exact=None):
    """All rows B A B ... A B built from the vertex rules; min defects per (label, state of above, state of below)."""

    def follow(aut, q, c):
        return aut["next"][q][c] if aut else 0

    def moves(vertical, flip_vertical):
        table = {}
        for h in range(6):
            best = {}
            for o in range(6):
                for u in range(6) if vertical else (None,):
                    seen = (FLIP[h], o) + (() if u is None else (FLIP[u] if flip_vertical else u,))
                    d = RULES[len(seen)].get(seen)
                    if d is not None:
                        best[o, u] = min(d, best.get((o, u), 9))
            table[h] = best
        return table

    A, B = moves(below is not None, False), moves(above is not None, True)
    start = {(o, follow(above, 0, u) if above else 0, 0): 0 for h in range(6) for o, u in B[h]}

    def bad(h, qu, qw, d):
        return any(d < need(follow(above, qu, u) if above else 0, qw) for u in {u for _, u in B[h]})

    def through_a(h, qu, qw, d):
        for (o, w), c in A[h].items():
            yield (o, qu, follow(below, qw, w) if below else 0), d + c

    def through_b(h, qu, qw, d):
        for (o, u), c in B[h].items():
            yield (o, follow(above, qu, u) if above else 0, qw), d + c

    if exact is not None:
        layer = start
        for m in range(exact):
            mid = {}
            for key, d in layer.items():
                for st, v in through_a(*key, d):
                    mid[st] = min(v, mid.get(st, 99))
            if m == exact - 1:
                return not any(bad(*key, d) for key, d in mid.items())
            layer = {}
            for key, d in mid.items():
                for st, v in through_b(*key, d):
                    layer[st] = min(v, layer.get(st, 99))
    dist, heap = dict(start), [(0, key) for key in start]
    heapq.heapify(heap)
    while heap:
        d, key = heapq.heappop(heap)
        if d > dist[key]:
            continue
        for mid, v in through_a(*key, d):
            if bad(*mid, v):
                return False
            for st, u in through_b(*mid, v):
                if u < dist.get(st, 99):
                    dist[st] = u
                    heapq.heappush(heap, (u, st))
    return True


def check_certificate(say, V):
    say("Lemma 12: three automata, outputs 0..2, total transitions", len(V) == 3 and all(
        len(a["next"]) == len(a["output"]) and all(type(o) is int and 0 <= o <= 2 for o in a["output"])
        and all(len(r) == 6 and all(type(t) is int and 0 <= t < len(a["next"]) for t in r) for r in a["next"])
        for a in V))
    out = lambda j, q: V[j]["output"][q]
    say("Lemma 12a, every length", rows_hold(None, V[1], lambda qu, qw: out(1, qw)))
    for j in range(3):
        say("Lemma 12b, every length", rows_hold(V[j], V[(j + 1) % 3], lambda qu, qw, j=j: out((j + 1) % 3, qw) - out(j, qu)))
    say("Lemma 12c", rows_hold(None, None, lambda qu, qw: 2, exact=3))
    say("Lemma 12d", rows_hold(V[1], None, lambda qu, qw: 2 - out(1, qu), exact=2))
    say("Lemma 12e", rows_hold(V[0], None, lambda qu, qw: 2 - out(0, qu), exact=3))


def check_record(say, record):
    for case in record["cases"]:
        k, rows = case["k"], case["rows"]
        S = Per(k, len(rows[0]), [(i, x) for i, r in enumerate(rows) for x, c in enumerate(r) if c == "O"])
        say("Recorded set: LD with the recorded density", S.is_ld() and S.density() == F(*case["density"]))
        if k % 3:
            say("Recorded density is the formula's", F(*case["density"]) == value(k))


def random_sets():
    rng = random.Random(7)
    return [random_ld(k, L, rng) for k in (1, 2, 4, 5, 7, 8) for L in (10, 14, 22) for _ in range(3)] + [
        random_ld(k, 10, rng) for k in (3, 6) for _ in range(3)
    ]


def load(folder):
    cert = json.loads((folder / "certificate.json").read_text())["automata"]
    record = json.loads((folder / "result.json").read_text())
    if "certificate" in MUT:
        cert[1]["output"] = [min(2, o + 1) for o in cert[1]["output"]]
    return cert, record


def run(say, folder):
    V, record = load(folder)
    sets = random_sets()
    optimal = [thm_b(k) for k in (1, 2, 4, 5, 7, 8)]
    # sets of section 4 in the coordinates of section 0, so that optimal sets are among those tested
    sets += [Per(S.k, S.L, [(j - S.lo, x + S.lo) for j, x in S.m]) for S in optimal]
    sets = [S for S in sets if S.is_ld()] if MUT else sets
    for S in sets:
        say("the sets used as test cases are LD", S.is_ld())
    check_basics(say, sets)
    check_balls(say, sets)
    check_labels(say, sets)
    check_search(say, sets)
    check_pattern(say)
    check_sets(say)
    check_cover(say)
    check_certificate(say, V)
    check_rows_of_sets(say, sets, V)
    check_record(say, record)


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    folder = Path(args[args.index("--dir") + 1]) if "--dir" in args else Path(__file__).resolve().parent
    if "--self-test" in args:
        missed = []
        for name in MUTATIONS:
            MUT.clear()
            MUT.add(name)
            say = Tally()
            try:
                run(say, folder)
                noticed = say.failed() > 0
            finally:
                MUT.clear()
            print(f"{'noticed' if noticed else 'MISSED '} {name}: {[n for n, (_, f) in say.t.items() if f][:3]}")
            missed += [] if noticed else [name]
        return 1 if missed else 0
    say = Tally()
    run(say, folder)
    for name, (cases, bad) in say.t.items():
        print(f"{cases:8d} cases {bad:4d} failures  {name}")
    print("FAILED" if say.failed() else "OK")
    return 1 if say.failed() else 0


if __name__ == "__main__":
    raise SystemExit(main())
