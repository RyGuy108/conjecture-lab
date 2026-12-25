"""Test the displayed formulas and numbered statements of PROOF.md on small cases, from the definitions. Not a proof.

    python3 check_lemmas.py               about 5 s
    python3 check_lemmas.py --self-test   plants five false statements and shows that each is caught

Both sides of every tested statement are computed here from the definitions of Section 0 of PROOF.md: a nested
system is a sequence x_1 < ... < x_m < y_m < ... < y_1 < x_1 + n of integers, M is the largest number of red chords
of one, and a word colours ij red iff the letters are equal. Nothing is taken from verify.py, verify_lowgroup.py,
search.py or the recorded families; result.json is read as data. Integers only.

How a maximum is computed. Let f(i, d) be the most chords with a given property in a nested system inside the
window i, i+1, ..., i+d-1 of the integers. Its outermost chord is the pair of the two ends of the window or it leaves
an end unused, so f(i, d) = max(f(i, d-1), f(i+1, d-1), f(i+1, d-2) + [the pair (i, i+d-1) has the property]), and the
maximum over the circle is max_i f(i, n). A sub-sequence of a nested system is a nested system, so the largest value
of the sum of g_q over a set S of levels is the largest size of a system all of whose chords have their level in
S. The recursion itself is compared with a literal enumeration of all sequences (1) on small circles.

Tested, with the cases (the names are those of PROOF.md):

  Section 0   (1) and M: the recursion against the literal enumeration, 300 random colourings, n <= 8.
  Section 1   Construction: sum of c, the length n = r(r+11), N = r(r+1) runs (r = 4..9).
              Set-up: (2), q_1 >= q_2 >= ..., equal q means the same two runs, (3), different end points, counting
              in a run, and "the type of Y^q is the type of X^q minus q": on random nested systems of the words.
              Bounds for single q, Lemma 2, Lemma 3 (and the change of q in its proof), "g_q <= 1 for
              3 <= q <= r-2", Theorem 1 (M(w) <= r + 8, with equality): r = 4..12.
              The arithmetic of Theorem 1: l = 5..300.
  Section 2   The blow-up has no larger blue clique; the blow-up of a word repeats its letters; Lemma 4 and the three
              parts of its proof (inner, outer, proper chords; no bead with a left and a right end of proper
              chords): 300 random colourings with n <= 7 and t = 1..4, and random nested systems of the blow-ups.
              Corollary 5: on every extremal colouring found by going through all colourings, for
              (l, k) = (3, 1), (3, 2), (4, 1) and t = 1..4, the blow-up has M and blue cliques as the proof says.
              Corollary 6: the choice of t and the chain of inequalities, on a grid of (l, k_0, delta, k).
              Corollary 7: (i) the identity; (ii) every k_0(l) of the table from its pair (k_0, n_0), that
              result.json holds a word for each pair, and the two values in brackets.
              Corollary 8: R_2(k) = 2k (k <= 6); the classes i + j = s (mod N) are nested matchings and cover all
              pairs (N <= 13); at most M * n red edges; a_k <= (2k-1)(l-1) on the exact values found here.
  Section 3   The lengths; -jr = 1 (mod p), phi(rq) = q, phi(ar+b) = a - jb, the phi-values of the heavy types and
              the interval of length D, p > 2D (r = 4..60); phi(type Y^q) = phi(type X^q) + q and "g_q >= 2 means
              both runs are heavy" on random nested systems; g_q <= 1 for D < q < p - D, the Claim (low group <= L),
              the same for the high group, and M(w) <= k - 1, all with equality noted: j = 2 with r = 4..8 and
              j = 3 with r = 4..7. The table of Theorem 9 and its two "in particular" values: l = 5..300.
  Section 4   Every row of the table against result.json (n, the number of letters, M(w) = k - 1 for all eleven
              words, kl, n >= kl) and the formula of its source. The pattern of period 3r + 2: n = 5r(r+8)/2 and
              M(w) = 5r/2 + 14 for even r = 4..16; n < kl for odd r = 5..15.

NOT reached by this program (they stay as read by hand; PROOF.md lists them):

  - the case analysis inside the proof of Lemma 2 (only its statement is tested);
  - Lemma 2, Lemma 3, Theorem 1 and the Claim of Theorem 9 for larger r than the cases above; for all r the Claim
    rests on verify_lowgroup.py and on the reduction "one run settles all r > B" (B = 18, 20), which is not tested
    here; the random nested systems are taken from these small words too;
  - Konig's theorem in Lemma 4, Turan's theorem and the existence of the limit in Corollary 8, and Theorem 4.1 of
    arXiv:2611.08375, which is cited;
  - Corollaries 5 and 6 as statements about the numbers R_l(k), which no program here can compute beyond
    (l, k) = (2, k), (3, 1), (3, 2), (4, 1); what is tested is the colouring that each proof builds;
"""

from __future__ import annotations

import json
import random
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).parent
lines: list[tuple[str, int, int]] = []


def report(name: str, cases: int, failures: int) -> None:
    lines.append((name, cases, failures))
    print(f"{'ok  ' if not failures else 'FAIL'} {name}: {cases} cases, {failures} failures")


class Tally:
    """Counts the cases and the failures of one statement."""

    def __init__(self, name: str) -> None:
        self.name, self.cases, self.failures = name, 0, 0

    def test(self, ok: bool) -> None:
        self.cases += 1
        self.failures += not ok

    def done(self) -> None:
        report(self.name, self.cases, self.failures)


# ---- the definitions ----


def largest(n: int, red) -> int:
    """The most chords of a nested system on a circle of n points all of whose chords (i, j), 0 <= i < n and
    i < j < i + n, satisfy red(i, j). red must not change when n is added to both points."""
    if n < 2:
        return 0
    two, one = [0] * n, [0] * n
    for d in range(2, n + 1):
        cur = [max(one[i], one[i + 1 - n], two[i + 1 - n] + (1 if red(i, i + d - 1) else 0)) for i in range(n)]
        two, one = one, cur
    return max(one)


def literal(n: int, red) -> int:
    """The same by going through every sequence (1): x_1 = a, and the other 2m - 1 points chosen in a+1 .. a+n-1."""
    best = 0
    for a in range(n):
        for m in range(1, n // 2 + 1):
            for rest in combinations(range(a + 1, a + n), 2 * m - 1):
                v = (a, *rest)
                if m > best and all(red(v[i], v[2 * m - 1 - i]) for i in range(m)):
                    best = m
    return best


def colouring(n: int, rng: random.Random, weight: int):
    """A random red/blue colouring of the pairs of Z/n as a function of two integers (red = True)."""
    table = [[False] * n for _ in range(n)]
    for i in range(n):
        for j in range(i):
            table[i][j] = table[j][i] = rng.randrange(4) < weight
    return table


def of_table(table):
    n = len(table)
    return lambda i, j: table[i % n][j % n]


def blow_up(table, t: int):
    """Section 2: each point b becomes the bead tb .. tb+t-1; red inside a bead, the old colour between beads."""
    n = len(table)
    return [[i // t == j // t or table[i // t][j // t] for j in range(t * n)] for i in range(t * n)]


def blue_clique(table) -> int:
    """The largest number of points that are pairwise blue."""
    n = len(table)

    def grow(size: int, allowed: list[int]) -> int:
        best = size
        for index, v in enumerate(allowed):
            best = max(best, grow(size + 1, [u for u in allowed[index + 1 :] if not table[v][u]]))
        return best

    return grow(0, list(range(n)))


def sample(n: int, red, rng: random.Random) -> list[tuple[int, int]]:
    """A random nested system of red chords, as pairs (x_i, y_i) of integers with (1), outermost first."""
    a = rng.randrange(n)
    lo, hi = a - 1, a + n
    chords: list[tuple[int, int]] = []
    for _ in range(60):
        if hi - lo < 3:
            break
        x = min(lo + 1 + rng.choice((0, 0, 0, 0, 1, 1, 2, 3, 5, 9, 14)), hi - 2)
        y = max(hi - 1 - rng.choice((0, 0, 0, 0, 1, 1, 2, 3, 5, 9, 14)), x + 1)
        if red(x, y):
            chords.append((x, y))
            lo, hi = x, y
    return chords


def is_nested(chords: list[tuple[int, int]], n: int) -> bool:
    """(1), literally."""
    if not chords:
        return True
    xs, ys = [c[0] for c in chords], [c[1] for c in chords]
    row = xs + ys[::-1] + [xs[0] + n]
    return all(row[i] < row[i + 1] for i in range(len(row) - 1))


# ---- the words of Sections 1, 3 and 4 ----


class Word:
    """Runs I_s, s = 0, 1, ..., of lengths length(s) and letters s mod r, until both repeat."""

    def __init__(self, r: int, period: int, length) -> None:
        self.r, self.period = r, period
        self.runs = r * period
        if r % 2 == 0 and period % 2 == 0:  # only the pattern of Section 4: the least common multiple
            self.runs //= 2
        assert self.runs % r == 0 and self.runs % period == 0
        self.size = [length(s % period) for s in range(self.runs)]
        self.letter: list[int] = []
        self.run: list[int] = []
        for s in range(self.runs):
            self.letter += [s % r] * self.size[s]
            self.run += [s] * self.size[s]
        self.n = len(self.letter)

    def index(self, point: int) -> int:
        """The index s of the run I_s that holds the integer point (I_{s+N} = I_s + n)."""
        return self.run[point % self.n] + self.runs * (point // self.n)

    def red(self, i: int, j: int) -> bool:
        return self.letter[i % self.n] == self.letter[j % self.n]

    def most(self, levels=None) -> int:
        """The most chords of a nested system of red chords whose levels q = (Y - X) / r all lie in levels."""
        n, r = self.n, self.r
        w = self.letter * 2
        s = self.run + [x + self.runs for x in self.run]
        two, one = [0] * n, [0] * n
        for d in range(2, n + 1):
            e = d - 1
            if levels is None:
                cur = [max(one[i], one[i + 1 - n], two[i + 1 - n] + (w[i] == w[i + e])) for i in range(n)]
            else:
                cur = [
                    max(one[i], one[i + 1 - n], two[i + 1 - n] + (w[i] == w[i + e] and (s[i + e] - s[i]) // r in levels))
                    for i in range(n)
                ]
            two, one = one, cur
        return max(one)


def family(j: int, r: int) -> tuple[Word, dict[int, int]]:
    """The word of Section 1 (j = 1) and the two of Section 3, from the printed lengths c_j."""
    p = j * r + 1
    heavy = {
        1: {0: 7, 1: 2, r: 4},
        2: {0: 3, 1: 6, 2: 8, r + 2: 5},
        3: {0: 8, 1: 15, 2: 3, r + 1: 2, 2 * r + 1: 2, 2 * r + 2: 2},
    }[j]
    return Word(r, p, lambda a: heavy.get(a, 1)), heavy


D_OF = {1: 2, 2: 4, 3: 6}
L_OF = {1: 6, 2: 11, 3: 16}


def pattern(r: int) -> Word:
    """Section 4: lengths of period 3r + 2: 15, 15, 4, 2^(r-2), 4, 5, 2^(r-2), 4, 1^(r-1), 2."""
    row = [15, 15, 4] + [2] * (r - 2) + [4, 5] + [2] * (r - 2) + [4] + [1] * (r - 1) + [2]
    assert len(row) == 3 * r + 2
    return Word(r, 3 * r + 2, lambda a: row[a])


def ceil_div(a: int, b: int) -> int:
    return -(-a // b)


# ---- the tests ----


def section_0(rng: random.Random) -> None:
    t = Tally("Section 0, (1) and M: the window recursion equals the literal enumeration")
    for _ in range(300):
        n = rng.randrange(2, 9)
        red = of_table(colouring(n, rng, rng.randrange(1, 4)))
        t.test(largest(n, red) == literal(n, red))
    t.done()


def systems_of_word(word: Word, heavy: dict[int, int], j: int, rng: random.Random, tallies: dict[str, Tally]) -> None:
    """The statements of the Set-up (and of the proof of Theorem 9) on random nested systems of red chords."""
    r, p, n, big = word.r, word.period, word.n, word.runs
    c = lambda a: heavy.get(a % p, 1)
    for _ in range(400):
        chords = sample(n, word.red, rng)
        if not chords:
            continue
        m = len(chords)
        tallies["nested"].test(is_nested(chords, n))
        x_run = [word.index(x) for x, _ in chords]
        y_run = [word.index(y) for _, y in chords]
        row = x_run + y_run[::-1] + [x_run[0] + big]
        tallies["(2)"].test(all(row[i] <= row[i + 1] for i in range(len(row) - 1)))
        tallies["multiple"].test(all((y_run[i] - x_run[i]) % r == 0 for i in range(m)))
        q = [(y_run[i] - x_run[i]) // r for i in range(m)]
        tallies["q"].test(all(p >= q[i] and q[i] >= 0 for i in range(m)) and all(q[i] >= q[i + 1] for i in range(m - 1)))
        tallies["same"].test(all(q[i] != q[k] or (x_run[i], y_run[i]) == (x_run[k], y_run[k]) for i in range(m) for k in range(i)))
        level = {q[i]: (x_run[i], y_run[i]) for i in range(m)}
        tallies["(3)"].test(
            all(level[b][0] <= level[a][0] <= level[a][1] <= level[b][1] for a in level for b in level if a < b)
        )
        ends = [v % n for pair in chords for v in pair]
        tallies["ends"].test(len(set(ends)) == 2 * m)
        in_run: dict[int, int] = {}
        for v in ends:
            in_run[word.run[v]] = in_run.get(word.run[v], 0) + 1
        tallies["count"].test(all(in_run[s] <= word.size[s] for s in in_run))
        if j == 1:
            tallies["type"].test(all((y_run[i] - (x_run[i] - q[i])) % p == 0 for i in range(m)))
        tallies["phi"].test(all((-j * y_run[i] - (-j * x_run[i] + q[i])) % p == 0 for i in range(m)))
        for a in level:
            g = q.count(a)
            xa, ya = level[a]
            if a in (0, p):
                tallies["one run"].test(xa % big == ya % big and 2 * g <= c(xa))
            else:
                tallies["two runs"].test(xa % p != ya % p and g <= min(c(xa), c(ya)))
            if g >= 2:
                tallies["placed"].test(c(xa) >= 2 and c(ya) >= 2)
        # the proof of Lemma 3: the same chords seen from the other side
        other = [(chords[m - 1 - i][1], chords[m - 1 - i][0] + n) for i in range(m)]
        new_q = [(word.index(y) - word.index(x)) // r for x, y in other]
        tallies["Lemma 3"].test(
            is_nested(other, n) and all(word.red(x, y) for x, y in other) and new_q == [p - v for v in q[::-1]]
        )


def sections_1_and_3(rng: random.Random) -> None:
    names = {
        "nested": "the sampler gives nested systems (1)",
        "(2)": "Set-up, (2)",
        "multiple": "Set-up, Y_i - X_i is a multiple of r",
        "q": "Set-up, p >= q_1 >= q_2 >= ... >= 0 (p = r + 1 in Section 1)",
        "same": "Set-up, chords with equal q join the same two runs",
        "(3)": "Set-up, (3)",
        "ends": "Set-up, the 2m end points are different points of the circle",
        "count": "Set-up, counting in a run",
        "type": "Section 1, the type of Y^q is the type of X^q minus q",
        "phi": "Theorem 9, phi(type Y^q) = phi(type X^q) + q",
        "one run": "Bounds for single q, q = 0 and q = p: one run, 2 g_q <= c(a)",
        "two runs": "Bounds for single q, 0 < q < p: two types, g_q <= min(c(a), c(a - q))",
        "placed": "Theorem 9, g_q >= 2 means that both runs are heavy",
        "Lemma 3": "Lemma 3, the system seen from the other side is nested, red, with q' = p - q",
    }
    tallies = {key: Tally(text) for key, text in names.items()}
    cases = [(1, r) for r in range(4, 13)] + [(2, r) for r in range(4, 9)] + [(3, r) for r in range(4, 8)]
    built = {}
    for j, r in cases:
        word, heavy = family(j, r)
        built[j, r] = word
        systems_of_word(word, heavy, j, rng, tallies)
    for t in tallies.values():
        t.done()

    t = Tally("Construction and Theorem 9: sum of c, N = rp runs, n = r(r+11), r(2r+19), r(3r+27) = r(p+10), r(p+18), r(p+26)")
    for j in (1, 2, 3):
        for r in range(4, 14):
            word, heavy = family(j, r)
            p = j * r + 1
            total = sum(heavy.values()) + p - len(heavy)
            want = {1: r * (r + 11), 2: r * (2 * r + 19), 3: r * (3 * r + 27)}[j]
            t.test(total == p + {1: 10, 2: 18, 3: 26}[j] and word.runs == r * p and word.n == want == r * total)
            if j == 1:
                t.test(total == r + 11 and sum(heavy.values()) == 13)
    t.done()

    t = Tally("Bounds for single q, the three minima (types that differ by 1, by 2, by 3..r-2)")
    for r in range(4, 61):
        c = lambda a: {0: 7, 1: 2, r: 4}.get(a % (r + 1), 1)
        for a in range(r + 1):
            pair = {a % (r + 1), (a - 1) % (r + 1)}
            t.test(min(c(a), c(a - 1)) == (4 if pair == {0, r} else 2 if pair == {0, 1} else 1))
            pair = {a % (r + 1), (a - 2) % (r + 1)}
            t.test(min(c(a), c(a - 2)) == (2 if pair == {1, r} else 1))
            t.test(all(min(c(a), c(a - q)) == 1 for q in range(3, r - 1)))
    t.done()

    single = Tally("Bounds for single q: g_0, g_p <= 3; g_1, g_r <= 4; g_2, g_(r-1) <= 2; g_q <= 1 for 3 <= q <= r-2 (largest systems, r = 4..12)")
    lemma2 = Tally("Lemma 2: g_0 + g_1 + g_2 <= 6 (largest systems, r = 4..12)")
    lemma3 = Tally("Lemma 3: g_(r+1) + g_r + g_(r-1) <= 6 (largest systems, r = 4..12)")
    theorem1 = Tally("Theorem 1: M(w) <= r + 8 (r = 4..12; n = 180 for r = 9)")
    equal = Tally("the remark after Theorem 1 and the bracket after Theorem 9: the bounds are attained")
    for r in range(4, 13):
        word = built[1, r]
        for q in range(r + 2):
            bound = 3 if q in (0, r + 1) else 4 if q in (1, r) else 2 if q in (2, r - 1) else 1
            single.test(word.most({q}) <= bound)
        low, high = word.most({0, 1, 2}), word.most({r - 1, r, r + 1})
        lemma2.test(low <= 6)
        lemma3.test(high <= 6)
        size = word.most()
        theorem1.test(size <= r + 8)
        equal.test(low == 6 and high == 6 and size == r + 8)
    theorem1.test(built[1, 9].n == 180)
    for t in (single, lemma2, lemma3, theorem1):
        t.done()

    middle = Tally("Theorem 9: g_q <= 1 for D < q < p - D, and there are p - 1 - 2D such q (j = 2: r = 4..8; j = 3: r = 4..7)")
    claim = Tally("Theorem 9, Claim: g_0 + ... + g_D <= L, and the same for q >= p - D (same cases)")
    theorem9 = Tally("Theorem 9: M(w) <= k - 1 with k = 2r + 15, 3r + 21 (same cases)")
    for j, r in cases:
        if j == 1:
            continue
        word, p, depth, most = built[j, r], j * r + 1, D_OF[j], L_OF[j]
        between = [q for q in range(p + 1) if depth < q < p - depth]
        middle.test(len(between) == p - 1 - 2 * depth)
        for q in between:
            middle.test(word.most({q}) <= 1)
        low, high = word.most(set(range(depth + 1))), word.most(set(range(p - depth, p + 1)))
        claim.test(low <= most)
        claim.test(high <= most)
        size = word.most()
        theorem9.test(size <= {2: 2 * r + 14, 3: 3 * r + 20}[j])
        equal.test(low == most and high == most and size == {2: 2 * r + 14, 3: 3 * r + 20}[j])
    for t in (middle, claim, theorem9, equal):
        t.done()


def arithmetic() -> None:
    t = Tally("Theorem 1, arithmetic: (l-1)(l+10) + 1 = l^2 + 9l - 9, more than kl = l^2 + 8l exactly when l >= 10 (l = 5..300)")
    for l in range(5, 301):
        r, k = l - 1, l + 8
        n = r * (r + 11)
        t.test(n == (l - 1) * (l + 10) and n + 1 == l * l + 9 * l - 9 and k * l == l * l + 8 * l and k - 1 == r + 8)
        t.test((n + 1 > k * l) == (l >= 10))
    t.test(9 * 20 + 1 == 181 and 2 * 18 == 36 and 18 * 10 == 180)
    t.done()

    t = Tally("Theorem 9, phi: -jr = 1 (mod p), phi(rq) = q, phi(ar+b) = a - jb, the heavy values, an interval of length D, p > 2D (r = 4..60)")
    for j in (1, 2, 3):
        for r in range(4, 61):
            p = j * r + 1
            phi = lambda x: (-j * x) % p
            t.test((-j * r) % p == 1 % p)
            t.test(all(phi(r * q) == q % p for q in range(p + 1)))
            t.test(all(phi(a * r + b) == (a - j * b) % p for a in range(-3, 4) for b in range(-3, 4)))
            heavy = {1: (0, 1, r), 2: (0, 1, 2, r + 2), 3: (0, 1, 2, r + 1, 2 * r + 1, 2 * r + 2)}[j]
            printed = {1: (0, -1, 1), 2: (0, -2, -4, -3), 3: (0, -3, -6, -2, -1, -4)}[j]
            t.test([phi(a) for a in heavy] == [v % p for v in printed])
            depth = D_OF[j]
            t.test(any(all((phi(a) - u) % p <= depth for a in heavy) for u in range(p)))
            t.test(not any(all((phi(a) - u) % p <= depth - 1 for a in heavy) for u in range(p)))
            t.test(p > 2 * depth)
    t.done()

    t = Tally("Theorem 9, the count 2L + p - 1 - 2D = r + 8, 2r + 14, 3r + 20, the table and the two values after it (l = 5..300)")
    for l in range(5, 301):
        r = l - 1
        for j in (1, 2, 3):
            p = j * r + 1
            k = {1: r + 9, 2: 2 * r + 15, 3: 3 * r + 21}[j]
            n = {1: r * (r + 11), 2: r * (2 * r + 19), 3: r * (3 * r + 27)}[j]
            t.test(2 * L_OF[j] + p - 1 - 2 * D_OF[j] == k - 1)
            t.test(k == {1: l + 8, 2: 2 * l + 13, 3: 3 * l + 18}[j])
            t.test(n == {1: (l - 1) * (l + 10), 2: (l - 1) * (2 * l + 17), 3: 3 * (l - 1) * (l + 8)}[j])
            t.test(n + 1 == k * l + {1: l - 9, 2: 2 * (l - 8), 3: 3 * l - 23}[j])
            t.test((n + 1 > k * l) == (l >= {1: 10, 2: 9, 3: 8}[j]))
    t.test(2 * (2 * 9 + 13) == 62 and 8 * (2 * 9 + 17) + 1 == 281 and (2 * 9 + 13) * 9 == 279)
    t.test(2 * (3 * 8 + 18) == 84 and 3 * 7 * 16 + 1 == 337 and (3 * 8 + 18) * 8 == 336)
    t.done()


def section_2(rng: random.Random) -> None:
    clique = Tally("Section 2: the blow-up has no larger blue clique (n <= 6, t <= 3)")
    letters = Tally("Section 2: the blow-up of a word colouring is the colouring of the word with each letter t times")
    for _ in range(120):
        n, t = rng.randrange(2, 7), rng.randrange(1, 4)
        table = colouring(n, rng, rng.randrange(1, 4))
        clique.test(blue_clique(blow_up(table, t)) == blue_clique(table))
        w = [rng.randrange(3) for _ in range(n)]
        long = [a for a in w for _ in range(t)]
        of_word = [[w[i] == w[j] for j in range(n)] for i in range(n)]
        for i in range(n):
            of_word[i][i] = False
        big = blow_up(of_word, t)
        letters.test(all(big[i][j] == (long[i] == long[j]) for i in range(t * n) for j in range(t * n) if i != j))
    clique.done()
    letters.done()

    lemma4 = Tally("Lemma 4: M(chi^t) <= t M(chi) + 2 floor(t/2) (n <= 7, t = 1..4)")
    inner = Tally("Lemma 4, inner chords: at most floor(t/2); outer chords: at most floor(t/2); proper chords: at most t M(chi)")
    row4 = Tally("Lemma 4, (4), all inner chords in one bead, all outer chords in the bead of X_1, no bead with a left and a right end of proper chords")
    for _ in range(300):
        n, t = rng.randrange(2, 8), rng.randrange(1, 5)
        table = colouring(n, rng, rng.randrange(0, 4))
        base = largest(n, of_table(table))
        big = blow_up(table, t)
        red = lambda i, j: i % (t * n) != j % (t * n) and big[i % (t * n)][j % (t * n)]
        lemma4.test(largest(t * n, red) <= t * base + 2 * (t // 2))
        inner.test(largest(t * n, lambda i, j: red(i, j) and j // t == i // t) <= t // 2)
        inner.test(largest(t * n, lambda i, j: red(i, j) and j // t == i // t + n) <= t // 2)
        inner.test(largest(t * n, lambda i, j: red(i, j) and j // t not in (i // t, i // t + n)) <= t * base)
        for _ in range(6):
            chords = sample(t * n, red, rng)
            if not chords:
                continue
            xs, ys = [x // t for x, _ in chords], [y // t for _, y in chords]
            row = xs + ys[::-1] + [xs[0] + n]
            ok = all(row[i] <= row[i + 1] for i in range(len(row) - 1))
            kinds = ["inner" if y == x else "outer" if y == x + n else "proper" for x, y in zip(xs, ys)]
            ok = ok and len({x for x, kind in zip(xs, kinds) if kind == "inner"}) <= 1
            ok = ok and all(x == xs[0] for x, kind in zip(xs, kinds) if kind == "outer")
            left = {x % n for x, kind in zip(xs, kinds) if kind == "proper"}
            right = {y % n for y, kind in zip(ys, kinds) if kind == "proper"}
            row4.test(ok and not (left & right))
    lemma4.done()
    inner.done()
    row4.done()


def good_colourings(n: int, k: int, l: int) -> list:
    """Every colouring of the pairs of Z/n with M <= k - 1 and no l points pairwise blue."""
    pairs = [(i, j) for i in range(n) for j in range(i)]
    found = []
    for code in range(1 << len(pairs)):
        table = [[False] * n for _ in range(n)]
        for index, (i, j) in enumerate(pairs):
            table[i][j] = table[j][i] = bool(code >> index & 1)
        if largest(n, of_table(table)) <= k - 1 and blue_clique(table) < l:
            found.append(table)
    return found


def corollaries(rng: random.Random) -> dict[tuple[int, int], int]:
    exact: dict[tuple[int, int], int] = {}
    t5 = Tally("Corollary 5, the colouring of its proof: M(chi^t) <= tk - 1 for odd t and <= tk for all t, no blue K_l (extremal chi, t = 1..4)")
    for l, k in ((3, 1), (3, 2), (4, 1)):
        n, last = 1, [[[False]]]
        while True:
            now = good_colourings(n + 1, k, l)
            if not now:
                break
            n, last = n + 1, now
        exact[l, k] = n + 1  # R_l(k): goodness passes to a subset of the points, so no larger circle has a good colouring
        for table in last[:40]:
            for t in range(1, 5):
                big = blow_up(table, t)
                size = largest(t * n, lambda i, j: i % (t * n) != j % (t * n) and big[i % (t * n)][j % (t * n)])
                t5.test(size <= (t * k - 1 if t % 2 else t * k) and blue_clique(big) < l)
    t5.done()

    t = Tally("Corollary 5, the arithmetic: t(k-1) + 2 floor(t/2) is tk - 1 for odd t and tk for even t (t, k <= 60)")
    for a in range(1, 61):
        for k in range(1, 61):
            t.test(a * (k - 1) + 2 * (a // 2) == (a * k - 1 if a % 2 else a * k))
    t.done()

    t = Tally("Corollary 6: the integer t >= T with t k_0 + 1 <= k <= (t+1) k_0, and t n_0 + 1 >= (t+1) k_0 l + 1 > kl (grid)")
    for l in range(2, 15):
        for k0 in range(1, 26):
            for delta in range(1, 13):
                n0 = l * k0 + delta
                big_t = ceil_div(l * k0, delta)
                for k in range(big_t * k0 + 1, big_t * k0 + 3 * k0 + 3):
                    a = (k - 1) // k0
                    t.test(a >= big_t and a * k0 + 1 <= k <= (a + 1) * k0)
                    t.test(a * n0 + 1 == a * l * k0 + a * delta + 1 >= a * l * k0 + l * k0 + 1 == (a + 1) * k0 * l + 1 > k * l)
    t.done()

    t = Tally("Corollary 7 (i): t(l-1)(l+10) + 1 = kl + t(l-10) + 1 with k = t(l+8); more than 180t for l = 10")
    for l in range(5, 61):
        for a in range(1, 40, 2):
            k = a * (l + 8)
            t.test(a * (l - 1) * (l + 10) + 1 == k * l + a * (l - 10) + 1)
    t.test(all(a * 9 * 20 + 1 > 180 * a and 2 * a * 18 == 36 * a for a in range(1, 40, 2)))
    t.done()

    entries = json.loads((HERE / "result.json").read_text())["entries"]
    stored = {(e["l"], e["k"], e["n"]) for e in entries}
    t = Tally("Corollary 7 (ii): each k_0(l) of the table from its pair (k_0, n_0), the pair is in result.json, and the last column")
    table = {7: (6299, 67, 474), 8: (50143, 137, 1099), 9: (2206, 35, 320), 10: (3631, 33, 333), 11: (1761, 40, 450), 12: (2369, 37, 451), 13: (1756, 45, 600)}

    def threshold(l: int, k0: int, n0: int) -> int:
        return ceil_div(l * k0, n0 - l * k0) * k0 + 1

    for l, (printed, k0, n0) in table.items():
        t.test(n0 - l * k0 >= 1 and threshold(l, k0, n0) == printed and (l, k0, n0) in stored)
    t.test(320 - 315 == 5 and 315 == 5 * 63 and 63 * 35 + 1 == 2206)
    for l in range(11, 301):
        k0, n0 = l + 8, (l - 1) * (l + 10)
        t.test(n0 - l * k0 == l - 10 and threshold(l, k0, n0) == (l + 8) * ceil_div(l * (l + 8), l - 10) + 1)

    def from_theorem_9(l: int) -> int:
        r = l - 1
        pairs = ((r + 9, r * (r + 11)), (2 * r + 15, r * (2 * r + 19)), (3 * r + 21, r * (3 * r + 27)))
        return min(threshold(l, k0, n0) for k0, n0 in pairs if n0 > l * k0)

    t.test(from_theorem_9(9) == 6076 and from_theorem_9(10) == 3631)
    t.done()

    t = Tally("Corollary 8: R_2(k) = 2k; the classes i + j = s (mod N) are nested matchings that cover all pairs; red edges <= M n")
    for n in range(1, 13):
        t.test(largest(n, lambda i, j: True) == n // 2)  # all red: M <= k - 1 exactly when n <= 2k - 1
    for n in range(3, 14):
        seen = set()
        for s in range(n):
            chords = {frozenset((i, (s - i) % n)) for i in range(n) if i != (s - i) % n}
            t.test(largest(n, lambda i, j: (i + j) % n == s) == len(chords))
            t.test(not (seen & chords))
            seen |= chords
        t.test(len(seen) == n * (n - 1) // 2)
    for _ in range(200):
        n = rng.randrange(2, 9)
        table = colouring(n, rng, rng.randrange(0, 5))
        t.test(sum(map(sum, table)) // 2 <= largest(n, of_table(table)) * n)
    t.done()

    t = Tally("Corollary 8: a_k <= (2k-1)(l-1) on the exact values R_3(1), R_3(2), R_4(1) found above and on R_2(k)")
    for (l, k), value in exact.items():
        t.test(value - 1 <= (2 * k - 1) * (l - 1))
    t.test(all(2 * k - 1 <= (2 * k - 1) * 1 for k in range(1, 7)))
    for big_k in range(2, 200):
        for k in range(1, big_k):
            a = (big_k - 1) // k
            t.test(big_k >= a * k + 1 and a * k >= big_k - 1 - k)
    t.done()
    return exact


def section_4() -> None:
    entries = json.loads((HERE / "result.json").read_text())["entries"]
    rows = [
        (7, 30, 210, 210, ("pattern", 6)), (7, 67, 474, 469, None), (8, 42, 336, 336, (3, 7)), (8, 137, 1099, 1096, None),
        (9, 31, 280, 279, (2, 8)), (9, 35, 320, 315, ("pattern", 8)), (10, 18, 180, 180, (1, 9)), (10, 33, 333, 330, (2, 9)),
        (11, 40, 450, 440, ("pattern", 10)), (12, 37, 451, 444, (2, 11)), (13, 45, 600, 585, ("pattern", 12)),
    ]  # fmt: skip
    t = Tally("Section 4, the table: each row is a word of result.json with n points, l - 1 letters and M(w) = k - 1; kl; n >= kl; the source's formula")
    t.test(sorted((e["l"], e["k"], e["n"]) for e in entries) == sorted(row[:3] for row in rows))
    for l, k, n, kl, source in rows:
        entry = next(e for e in entries if (e["l"], e["k"], e["n"]) == (l, k, n))
        runs = entry["runs"]
        letters = [a for a, size in runs for _ in range(size)]
        t.test(len(letters) == n and len(set(letters)) == l - 1)
        t.test(largest(n, lambda i, j: letters[i % n] == letters[j % n]) == k - 1)
        t.test(kl == k * l and n >= kl)
        if source and source[0] == "pattern":
            r = source[1]
            t.test(l == r + 1 and 2 * n == 5 * r * (r + 8) and 2 * k == 5 * r + 30)
        elif source:
            j, r = source
            t.test(l == r + 1 and n == family(j, r)[0].n and k == {1: r + 9, 2: 2 * r + 15, 3: 3 * r + 21}[j])
    t.done()

    t = Tally("Section 4, the pattern of period 3r + 2: n = 5r(r+8)/2, M(w) = 5r/2 + 14, n - kl = 5(r-6)/2 (even r = 4..16); n < kl (odd r = 5..15)")
    for r in range(4, 17, 2):
        word = pattern(r)
        size = word.most()
        k, l = size + 1, r + 1
        t.test(2 * word.n == 5 * r * (r + 8) and 2 * size == 5 * r + 28 and 2 * (word.n - k * l) == 5 * (r - 6))
    for r in range(5, 16, 2):
        word = pattern(r)
        t.test(word.n < (word.most() + 1) * (r + 1))
    t.done()


def self_test() -> int:
    """Five false statements near the true ones. Each must be found false by the same functions."""
    rng = random.Random(5)
    word, _ = family(1, 4)
    planted = {
        "Lemma 2 with 5 in place of 6": word.most({0, 1, 2}) <= 5,
        "Theorem 1 with r + 7 in place of r + 8": word.most() <= 4 + 7,
        "Theorem 9, j = 2, with L = 10 in place of 11": family(2, 4)[0].most(set(range(5))) <= 10,
        "k_0(9) = 2205 in place of 2206": ceil_div(9 * 35, 320 - 9 * 35) * 35 + 1 == 2205,
    }
    lost = True
    for _ in range(300):
        n, t = rng.randrange(2, 8), rng.randrange(1, 5)
        table = colouring(n, rng, rng.randrange(0, 4))
        big = blow_up(table, t)
        size = largest(t * n, lambda i, j: i % (t * n) != j % (t * n) and big[i % (t * n)][j % (t * n)])
        lost = lost and size <= t * largest(n, of_table(table))
    planted["Lemma 4 without the term 2 floor(t/2)"] = lost
    for name, held in planted.items():
        print(f"{'NOT CAUGHT' if held else 'caught    '} {name}")
    return 1 if any(planted.values()) else 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--self-test"]:
        return self_test()
    if argv:
        print(__doc__)
        return 2
    lines.clear()
    rng = random.Random(20261225)
    section_0(rng)
    sections_1_and_3(rng)
    arithmetic()
    section_2(rng)
    exact = corollaries(rng)
    section_4()
    failures = sum(line[2] for line in lines)
    print(f"exact values found on the way: R_3(1) = {exact[3, 1]}, R_3(2) = {exact[3, 2]}, R_4(1) = {exact[4, 1]}")
    print(f"{len(lines)} statements, {sum(line[1] for line in lines)} cases, {failures} failures")
    return 1 if failures or any(line[1] == 0 for line in lines) else 0


if __name__ == "__main__":
    sys.exit(main())
