"""A check of problems/hex_strip_locating for the review by account D, written from the definitions (imports nothing from
problems/). Written on 2026-12-25 by a helper of the reviewer that ran on `claude-sonnet-5-6`; the reviewer (`claude-fable-5-2`)
ran it again and did not read it line by line.

usage: python3 hex_strip_locating_helper_check.py [--long] [--self-test]   (--long adds k = 8, about 2 more minutes)
Exact integers and Fractions only. certificate.json is read as data. Compiles the .c file beside this one.
"""

import heapq
import itertools
import json
import os
import random
import subprocess
import sys
import tempfile
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
CERT = HERE.parents[1] / "problems" / "hex_strip_locating" / "certificate.json"
FLIP = (0, 1, 4, 5, 2, 3)


def s_of(k):
    return k + 4 if k % 3 == 1 else k + 2


def formula(k):
    return F(1, 3) if k % 3 == 0 else F(1, 3) + F(1, 3 * k * s_of(k))


# ---------- the graph and periodic sets, straight from the definitions ----------


def neighbours(k, i, x, rows_from=0):
    """Rows rows_from..rows_from+k-1 of the grid with vertical edge (j,x)-(j+1,x) iff j+x odd."""
    out = [(i, x - 1), (i, x + 1)]
    j = i + 1 if (i + x) % 2 else i - 1
    if rows_from <= j < rows_from + k:
        out.append((j, x))
    return out


class Periodic:
    """A set of H_k (rows rows_from..) invariant under x -> x+L, L even, given by its members in 0 <= x < L."""

    def __init__(self, k, L, members, rows_from=0):
        assert L % 2 == 0
        self.k, self.L, self.lo = k, L, rows_from
        self.m = {(i, x % L) for i, x in members}

    def has(self, v):
        return (v[0], v[1] % self.L) in self.m

    def nb(self, v):
        return neighbours(self.k, v[0], v[1], self.lo)

    def ins(self, v):
        return frozenset(w for w in self.nb(v) if self.has(w))

    def vertices(self, x0=0, x1=None):
        x1 = self.L if x1 is None else x1
        return [(i, x) for i in range(self.lo, self.lo + self.k) for x in range(x0, x1)]

    def ld_at(self, v, weak=False):
        """The definition at v: dominated, and no other outside vertex has the same set (it is within distance 2)."""
        if self.has(v):
            return True
        here = self.ins(v)
        if not here:
            return False
        if weak:
            return True
        near = {z for w in self.nb(v) for z in self.nb(w)} - {v}
        return all(self.has(z) or self.ins(z) != here for z in near)

    def is_ld(self, weak=False):
        return all(self.ld_at(v, weak) for v in self.vertices())

    def p(self, c):
        return sum(1 for w in self.nb(c) if not self.has(w) and len(self.ins(w)) == 1)

    def defects(self, v):
        if self.has(v):
            return (1 - self.p(v)) + (3 - len(self.nb(v))) + len(self.ins(v))
        return 1 if len(self.ins(v)) == 3 else 0

    def density(self):
        return F(len(self.m), self.k * self.L)

    def count(self, x0, x1):
        return sum(1 for v in self.vertices(x0, x1) if self.has(v))


def random_ld(k, L, rng):
    """A minimal LD set of period L: start with every vertex, delete in random order while LD by definition."""
    s = Periodic(k, L, [(i, x) for i in range(k) for x in range(L)])
    order = list(s.m)
    rng.shuffle(order)
    for v in order:
        s.m.discard(v)
        near = {v} | set(s.nb(v))
        near |= {z for w in list(near) for z in s.nb(w)}
        if not all(s.ld_at(u) for u in near):
            s.m.add(v)
    assert s.is_ld()
    return s


def ball_ratio(s, w, r):
    seen, front, inside, total = {w}, [w], 0, 0
    for _ in range(r):
        new = []
        for v in front:
            for z in s.nb(v):
                if z not in seen:
                    seen.add(z)
                    new.append(z)
        front = new
        total += len(new)
        inside += sum(1 for z in new if s.has(z))
    return F(inside, total)


# ---------- (a) exact values by my own programs ----------


def build():
    out = Path(tempfile.gettempdir()) / f"hex_helper_count_{os.getpid()}"
    subprocess.run(["cc", "-O2", "-o", str(out), str(HERE / "hex_strip_locating_helper_count.c")], check=True)
    return str(out)


def run(exe, *args):
    return subprocess.run([exe, *map(str, args)], capture_output=True, text=True, timeout=1800).stdout.strip()


def brute_cycle(k, L):
    """Least size of an LD set of period L, by listing all 2^(kL) sets."""
    cells = [(i, x) for i in range(k) for x in range(L)]
    for size in range(k * L + 1):
        for c in itertools.combinations(cells, size):
            if Periodic(k, L, c).is_ld():
                return size
    return None


def check_values(exe, say, long, shift=F(0)):
    good = True
    for k, L in [(1, 2), (1, 4), (1, 6), (1, 8), (1, 10), (2, 2), (2, 4), (2, 6), (2, 8), (3, 2), (3, 4), (3, 6)]:
        good &= say("C transfer matrix = brute force on periodic sets", brute_cycle(k, L) == int(run(exe, "cycle", k, L)))
    for k in range(1, 9 if long else 8):
        d = formula(k) + shift
        good &= say("no set with density below the formula (min mean cycle)", run(exe, "lower", k, d.numerator, d.denominator).startswith("HOLDS"))
        e = formula(k) + F(1, 100000 if k < 6 else 10000)
        if k < 8:
            good &= say("a periodic set of density below formula+eps exists", run(exe, "lower", k, e.numerator, e.denominator).startswith("FAILS"))
    return good


def check_trapezoid(exe, say):
    """Least defects of T(a) over all sets that are LD near T (a relaxation), without the certificate."""
    for k in (1, 2, 4, 5, 7):
        N = k + 2 if k % 3 == 1 else k + 1
        say("Lemma 13: least defects of T(a), a odd, is 2", run(exe, "trap", k, N, 1) == "2" and (k > 5 or run(exe, "trap", k, N, 3) == "2"))
        say("sharpness: with one A fewer the least is below 2", int(run(exe, "trap", k, N - 1, 1)) < 2)
        if k > 1:
            say("sharpness: for even a the least is 0 or 1", int(run(exe, "trap", k, N, 2)) < 2)


# ---------- (b) the upper bound ----------


def in_O(j, x):
    r = j % 6
    if r in (0, 3):
        return x % 3 == 0
    if r in (1, 2):
        return x % 6 in (1, 5)
    return x % 6 in (2, 4)


def proof_set(k, s=None, flip=False):
    s = s_of(k) if s is None else s
    e = -1 if k % 3 == 2 else 1
    lo = 0 if e == -1 else 1
    if flip:
        e = -e
    members = []
    for j in range(lo, lo + k):
        for x in range(2 * s):
            t = min(x, 2 * s - x)
            if (in_O(j, t) if t <= j else in_O(j + e, t + e)):
                members.append((j, x))
    return Periodic(k, 2 * s, members, lo)


def check_upper(say, kmax=80):
    for j in range(-6, 12):
        for x in range(-12, 12):
            a = in_O(j, x)
            say("O1 invariances", a == in_O(j + 3, x + 3) == in_O(j, x + 6) == in_O(j, -x))
            say("O2 j -> 3-j", a == in_O(3 - j, x))
            say("O3 no element with x-j = 1 or 2", not (a and x - j in (1, 2)))
    plane = Periodic(36, 6, [(j, x) for j in range(-12, 24) for x in range(6) if in_O(j, x)], -12)
    for v in [(j, x) for j in range(12) for x in range(6)]:
        say("Lemma 6: O is perfect", plane.ld_at(v) and plane.defects(v) == 0)
    for k in range(1, kmax + 1):
        if k % 3 == 0:
            continue
        s, S = s_of(k), proof_set(k)
        say("Theorem B: S is LD", S.is_ld())
        say("Theorem B: density", S.density() == formula(k))
        D = {(j, x % (2 * s)): S.defects((j, x)) for j, x in S.vertices() if S.defects((j, x))}
        want = {(0, 0): 2, (k - 1, s): 2} if k % 3 == 2 else {(j, x % (2 * s)): 1 for j, x in [(1, 1), (1, -1), (k, s - 1), (k, s + 1)]}
        say("Lemma 10: places of the defects", D == want)
        if k > 30:
            continue
        e = -1 if k % 3 == 2 else 1
        for j, x in S.vertices(-2 * s, 2 * s):
            if abs(x) <= j + 2:
                say("Lemma 7a", S.has((j, x)) == in_O(j, x))
            if j + 1 <= x <= 2 * s - j - 1:
                say("Lemma 7b", S.has((j, x)) == in_O(j + e, x + e))
        jstar = lambda j: (k - 1 - j) if e == -1 else (k + 1 - j)
        for j, x in S.vertices():
            v = (j, x)
            tau = (jstar(j), s - x)
            say("Lemma 9: tau keeps S", S.has(v) == S.has(tau))
            say("Lemma 9: tau keeps H", {(jstar(a), s - b) for a, b in S.nb(v)} == set(S.nb(tau)))
            say("Lemma 9: tau swaps O and O'", in_O(j, x) == in_O(jstar(j) + e, s - x + e))
            # Lemma 8: some translate of O or O' by (0, 2sm) agrees with S where the lemma says
            if S.has(v):
                near = {v} | set(neighbours(1000, j, x, -500))
                near |= {z for w in list(near) for z in neighbours(1000, w[0], w[1], -500)}
            else:
                near = set(S.nb(v))
            near = [z for z in near if S.lo <= z[0] < S.lo + k]
            say(
                "Lemma 8: a model agrees with S near v",
                any(
                    all(S.has((a, b)) == in_O(a + sh, b - 2 * s * m + sh) for a, b in near)
                    for sh in (0, e)
                    for m in (-1, 0, 1)
                ),
            )
    for k in (1, 2, 4, 5, 7, 8):
        S = proof_set(k)
        for w in [(S.lo, 0), (S.lo + k - 1, 3)]:
            r = 600
            say("density by balls N_r tends to the formula", abs(ball_ratio(S, w, r) - formula(k)) < F(3 * k + 6, r))
    for k in (3, 6, 9, 12):
        m = [(i, x) for i in range(k) for x in range(2) if (i % 3 == 0 and (i + x) % 2) or (i % 3 == 2 and (i + x) % 2 == 0)]
        S = Periodic(k, 2, m)
        say("multiples of 3: the set is LD with density 1/3", S.is_ld() and S.density() == F(1, 3))


# ---------- (d) lemmas on random sets ----------


def T_of(k, a, N):
    return [(i, x) for i in range(k) for x in range(a + i, a + 2 * N - 1 - i)]


def check_lemmas(say, seed=1, rounds=25):
    rng = random.Random(seed)
    for k in range(1, 10):
        for _ in range(3):
            # Lemma 0 on arbitrary sets
            L = 8
            for _ in range(40):
                S = Periodic(k, L, [(i, x) for i in range(k) for x in range(L) if rng.randrange(5) < rng.choice((2, 3, 4))])
                crit = all(S.has(v) or S.ins(v) for v in S.vertices()) and all(S.p(v) <= 1 for v in S.vertices() if S.has(v))
                say("Lemma 0", crit == S.is_ld())
        for _ in range(rounds):
            L = rng.choice((10, 14, 22, 30))
            S = random_ld(k, L, rng)
            say("defects are >= 0 on LD sets", all(S.defects(v) >= 0 for v in S.vertices()))
            for n in range(0, 2 * L + 1):
                x0 = rng.randrange(L)
                tot = sum(S.defects(v) for v in S.vertices(x0, x0 + n))
                say("Lemma 1", abs(tot - 2 * (3 * S.count(x0, x0 + n) - k * n)) <= 4 * k)
                if k % 3:
                    say("stronger form of Theorem C", S.count(x0, x0 + n) >= k * n * formula(k) - k - 1)
            R = sum(S.defects(v) for v in S.vertices())
            say("Lemma 2b", S.density() == F(1, 3) + F(R, 6 * k * L))
            if k % 3:
                s, N = s_of(k), (k + 2 if k % 3 == 1 else k + 1)
                r = lambda v: (k - 1 - v[0], v[1] + k)
                for a in range(1, L, 2):
                    say("Lemma 13 on random sets: T(a)", sum(S.defects(v) for v in T_of(k, a, N)) >= 2)
                    Tp = [(k - 1 - i, x - k) for i, x in T_of(k, a, N)]
                    say("Lemma 11: T'(a) has 2 defects", sum(S.defects(v) for v in Tp) >= 2)
                say("Lemma 11: r is an automorphism", all({r(w) for w in S.nb(v)} == set(S.nb(r(v))) for v in S.vertices()))
                rows_of_real_set(k, N, S, say)
        if k % 3:
            s, N = s_of(k), (k + 2 if k % 3 == 1 else k + 1)
            cover = {}
            for a in range(-6 * N - 4 * k + 1, 6 * N + 4 * k, 2):
                for v in T_of(k, a, N):
                    cover[v] = cover.get(v, 0) + 1
                for i, x in T_of(k, a, N):
                    w = (k - 1 - i, x - k)
                    cover[w] = cover.get(w, 0) + 1
            say("Lemma 11: every vertex lies in exactly s sets", all(cover.get((i, x), 0) == s for i in range(k) for x in range(-4, 8)))
    for k in range(1, 7):
        S = Periodic(k, 2, [])
        for x0 in (0, 1):
            for i in range(k):
                dist = bfs(S, (i, x0), 40)
                say("Lemma 2: distances", all(abs(x - x0) <= d <= abs(x - x0) + 2 * k + 1 for (j, x), d in dist.items() if abs(x - x0) < 25))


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


def label(S, v, w):
    a, b = S.has(v), S.has(w)
    if a and b:
        return 0
    if not a and not b:
        return 1
    if a:
        return 2 if len(S.ins(w)) == 1 else 3
    return 4 if len(S.ins(v)) == 1 else 5


AUT = None


def automata():
    global AUT
    if AUT is None:
        AUT = json.loads(CERT.read_text())["automata"]
    return AUT


def value(aut, word):
    q = 0
    for c in word:
        q = aut["next"][q][c]
    return aut["output"][q]


def rows_of_real_set(k, N, S, say):
    """Lemma 12 and the induction of Lemma 13 on the rows of trapezoids of real LD sets."""
    V = automata()
    for a in range(1, S.L, 2):
        sofar, prev = 0, None
        for i in range(k):
            sites = [(i, x) for x in range(a + i, a + 2 * N - 1 - i)]
            d = sum(S.defects(v) for v in sites)
            sofar += d
            w = [label(S, (i, x), (i + 1, x)) for x in range(a + i, a + 2 * N - 1 - i, 2)] if i < k - 1 else None
            if i > 0:  # the upper word, seen from the upper end, sits on the B's of this row and its side sites
                seen = [label(S, (i - 1, x), (i, x)) for x in range(a + i - 1, a + 2 * N - i, 2)]
                say("upper word of row i is w of row i-1", seen == prev)
            if k == 1:
                say("Lemma 12c on real rows", d >= 2)
            elif i == 0:
                say("Lemma 12a on real rows", d >= value(V[1], w))
            elif i < k - 1:
                j = i % 3
                say("Lemma 12b on real rows", d >= value(V[(j + 1) % 3], w) - value(V[j], prev))
            else:
                say("Lemma 12d/e on real rows", d >= 2 - value(V[1 if k % 3 == 2 else 0], prev))
            if i < k - 1:
                say("induction of Lemma 13", sofar >= value(V[(i + 1) % 3], w))
                prev = w


# ---------- (c) the certificate, by a shortest path over rows ----------


def vertex_defects(labels):
    """None if no vertex can see these labels, else its number of defects. Derived from the meaning of the labels."""
    if all(c in (0, 2, 3) for c in labels):
        p, t, d = labels.count(2), labels.count(0), len(labels)
        return None if p > 1 else (1 - p) + (3 - d) + t
    if all(c in (1, 4, 5) for c in labels):
        n = len(labels) - labels.count(1)
        if n == 0 or (n == 1) != (4 in labels) or (n > 1 and 4 in labels):
            return None
        return 1 if n == 3 else 0
    return None


def row_check(upper, lower, need, exact=None):
    """upper, lower: an automaton or None (no such edges). need(qu, qw) = defects a row must at least have.
    Returns True if every possible row (any number >= 1 of A's, or exactly `exact`) has that many."""
    step = lambda aut, q, c: aut["next"][q][c] if aut else 0
    ulet = range(6) if upper else (None,)
    llet = range(6) if lower else (None,)
    start = {}
    for hin in range(6):
        for u in ulet:
            for hout in range(6):
                lab = [FLIP[hin], hout] + ([FLIP[u]] if upper else [])
                if vertex_defects(lab) is not None:
                    start[(hout, step(upper, 0, u), 0)] = 0
    a_cache, b_cache, end_cache = {}, {}, {}

    def a_moves(h):
        if h not in a_cache:
            best = {}
            for w in llet:
                for o in range(6):
                    d = vertex_defects([FLIP[h], o] + ([w] if lower else []))
                    if d is not None:
                        best[(o, w)] = min(d, best.get((o, w), 9))
            a_cache[h] = best
        return a_cache[h]

    def b_moves(h):
        if h not in b_cache:
            best = {}
            for u in ulet:
                for o in range(6):
                    d = vertex_defects([FLIP[h], o] + ([FLIP[u]] if upper else []))
                    if d is not None:
                        best[(o, u)] = min(d, best.get((o, u), 9))
            b_cache[h] = best
        return b_cache[h]

    def violates(h, qu, qw, d):
        if h not in end_cache:
            end_cache[h] = {u for o, u in b_moves(h)}  # the right side site: any outer label, not counted
        return any(d < need(step(upper, qu, u), qw) for u in end_cache[h])

    if exact is None:
        dist = dict(start)
        heap = [(0, st) for st in start]
        heapq.heapify(heap)
        while heap:
            d, (h, qu, qw) = heapq.heappop(heap)
            if d > dist[(h, qu, qw)]:
                continue
            for (o, w), da in a_moves(h).items():
                qw2 = step(lower, qw, w)
                d2 = d + da
                if violates(o, qu, qw2, d2):
                    return False
                for (o2, u), db in b_moves(o).items():
                    st = (o2, step(upper, qu, u), qw2)
                    if d2 + db < dist.get(st, 99):
                        dist[st] = d2 + db
                        heapq.heappush(heap, (d2 + db, st))
        return True
    layer = dict(start)
    for m in range(exact):
        mid = {}
        for (h, qu, qw), d in layer.items():
            for (o, w), da in a_moves(h).items():
                st = (o, qu, step(lower, qw, w))
                mid[st] = min(d + da, mid.get(st, 99))
        if m == exact - 1:
            return not any(violates(h, qu, qw, d) for (h, qu, qw), d in mid.items())
        layer = {}
        for (h, qu, qw), d in mid.items():
            for (o, u), db in b_moves(h).items():
                st = (o, step(upper, qu, u), qw)
                layer[st] = min(d + db, layer.get(st, 99))


def certificate_ok(V):
    for a in V:
        if len(a["next"]) != len(a["output"]) or not all(type(o) is int and 0 <= o <= 2 for o in a["output"]):
            return False
        if not all(len(r) == 6 and all(type(t) is int and 0 <= t < len(a["next"]) for t in r) for r in a["next"]):
            return False
    if len(V) != 3:
        return False
    out = lambda j, q: V[j]["output"][q]
    return (
        row_check(None, V[1], lambda qu, qw: out(1, qw))
        and all(row_check(V[j], V[(j + 1) % 3], lambda qu, qw, j=j: out((j + 1) % 3, qw) - out(j, qu)) for j in range(3))
        and row_check(None, None, lambda qu, qw: 2, exact=3)
        and row_check(V[1], None, lambda qu, qw: 2 - out(1, qu), exact=2)
        and row_check(V[0], None, lambda qu, qw: 2 - out(0, qu), exact=3)
    )


def check_certificate(say, count_raised=False):
    V = automata()
    say("Lemma 12 (a)-(e), all row lengths", certificate_ok(V))
    say("automata sizes 53, 53, 39", [len(a["output"]) for a in V] == [53, 53, 39])
    say("statement string names both formulas", "1/(3k(k+4))" in json.loads(CERT.read_text())["statement"])
    if count_raised:
        tried = refused = 0
        for j in range(3):
            for q, o in enumerate(V[j]["output"]):
                if o < 2:
                    W = json.loads(json.dumps(V))
                    W[j]["output"][q] += 1
                    tried += 1
                    refused += not certificate_ok(W)
        print(f"raising one output by 1: refused {refused} of {tried}")


# ---------- driver ----------


class Tally:
    def __init__(self, quiet=False):
        self.t, self.quiet = {}, quiet

    def __call__(self, name, ok):
        c = self.t.setdefault(name, [0, 0])
        c[0] += 1
        c[1] += not ok
        return bool(ok)

    def failed(self):
        return sum(f for _, f in self.t.values())


def self_test(exe):
    """Each wrong version must be noticed."""
    missed = []

    def expect(name, noticed):
        print(("noticed " if noticed else "MISSED  ") + name)
        if not noticed:
            missed.append(name)

    for k in (1, 2, 4, 5, 7):
        d = formula(k) + F(1, 10000)
        expect(f"value too large, k={k}", not run(exe, "lower", k, d.numerator, d.denominator).startswith("HOLDS"))
    expect("k=4 with the formula of k=2 mod 3", run(exe, "lower", 4, *((F(1, 3) + F(1, 3 * 4 * 6)).as_integer_ratio())).startswith("FAILS"))
    for k in (2, 4):
        d = formula(k) - F(1, 10000)
        expect(f"value too small has no periodic set, k={k}", run(exe, "lower", k, d.numerator, d.denominator).startswith("HOLDS"))
    for k in (4, 5, 7, 8):
        expect(f"S with s+3, k={k}", not (proof_set(k, s=s_of(k) + 3).is_ld() and proof_set(k, s=s_of(k) + 3).density() == formula(k)))
        expect(f"S with the other shift e, k={k}", not (proof_set(k, flip=True).is_ld() and proof_set(k, flip=True).density() == formula(k)))
    S = Periodic(1, 6, [(0, 1), (0, 4)])  # on the path, 0 and 2 both see only 1
    expect("LD without the separating condition", S.is_ld(weak=True) and not S.is_ld())
    rng = random.Random(3)
    sets = [random_ld(4, 14, rng) for _ in range(20)]
    expect(
        "Lemma 1 without the factor 2",
        any(abs(sum(S.defects(v) for v in S.vertices(0, n)) - (3 * S.count(0, n) - 4 * n)) > 16 for S in sets for n in range(1, 400, 7)),
    )
    expect("Lemma 13 with 3 defects in place of 2", run(exe, "trap", 4, 6, 1) != "3")
    expect("Lemma 13 with one A fewer", int(run(exe, "trap", 5, 5, 1)) < 2)
    V = automata()
    for name, edit in [
        ("all outputs 2", lambda W: [a.__setitem__("output", [2] * len(a["output"])) for a in W]),
        ("all outputs 0", lambda W: [a.__setitem__("output", [0] * len(a["output"])) for a in W]),
        ("automata rotated", lambda W: W.append(W.pop(0))),
        ("every output of V1 one higher (capped at 2)", lambda W: W[1].__setitem__("output", [min(2, o + 1) for o in W[1]["output"]])),
        ("a float output", lambda W: W[0]["output"].__setitem__(0, 1.0)),
    ]:
        W = json.loads(json.dumps(V))
        edit(W)
        expect("certificate: " + name, not certificate_ok(W))
    return missed


def main(argv):
    exe = build()
    if "--self-test" in argv:
        missed = self_test(exe)
        print("self-test", "FAILED" if missed else "passed")
        return 1 if missed else 0
    say = Tally()
    long = "--long" in argv
    for name, part in [
        ("upper", lambda: check_upper(say)),
        ("certificate", lambda: check_certificate(say, count_raised=True)),
        ("lemmas", lambda: check_lemmas(say)),
        ("values", lambda: check_values(exe, say, long)),
        ("trapezoid", lambda: check_trapezoid(exe, say)),
    ]:
        part()
        print(f"done {name}", flush=True)
    for name, (n, bad) in say.t.items():
        print(f"{n:8d} cases {bad:4d} failures  {name}")
    print("FAILED" if say.failed() else "OK")
    return 1 if say.failed() else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
