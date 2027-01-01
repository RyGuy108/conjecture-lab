"""Reviewer's own check of problems/even_shift_rado_numbers/PROOF.md (account D, model claude-fable-5-2).

Run from the repository root:  uv run python docs/review-d/even_shift_rado_numbers_fable_own.py

It imports nothing from problems/ and uses whole numbers only.  Everything is computed from the definitions:
a colouring of [1, n] with colours 0 and 1; a triple is (x, y, z) with a x + b y = z and x, y, z in [1, n], repeats
allowed; the colouring is in the even shift if every maximal run of 0s that is followed by a 1 has even length.

 1. R^e_0(a, b) from the definition, by a search over all even-shift colourings with chi(1) = 0, for a + b <= 16
    (2 <= a <= b, a + b even), against a (a+b)(a+b-1) + b.  Also a = 1 with odd b (Hopkins's Theorem 4) and a = b = 1.
 2. The stronger form, for a + b <= 14: for every c with 2 <= c <= s, the longest colouring without a monochromatic
    triple whose first 1 is at c (no condition on runs).  The theorem says: shorter than N for every odd c in [3, s-1].
    It also lists where, for c > a, the longest is not a s c + b - 1 (a remark in RESULT.md, "Dead ends").
 3. The colouring of section 2, literally, for a + b <= 40.
 4. Every identity and every range inequality of sections 3 to 6, for 2 <= a <= b <= 120.
 5. The Coverage Lemma, by residues, for a <= 70, b <= 400; and that the three cases of section 3 cover every c.
"""
from math import gcd
import sys

sys.setrecursionlimit(100000)
CHECKS = 0


def ok(cond, what):
    global CHECKS
    CHECKS += 1
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


def longest(a, b, top, first_one=None, even_shift=False):
    """The largest n <= top such that [1, n] has a colouring with chi(1) = 0 and no monochromatic triple, with the first 1
    at `first_one` if given (then positions before it are 0), and in the even shift if asked.  Depth-first over both
    colours at every position.  When x and y get one colour k, that colour is closed at z = a x + b y; a position with
    both colours closed cannot be coloured, so a branch is left only when it cannot pass the best length found so far."""
    closed = [[0, 0] for _ in range(top + 2)]
    members = ([], [])
    best = 0

    def put(p, k):
        """Colour p with k; return the least position that now has both colours closed (top + 1 if none)."""
        members[k].append(p)
        dead = top + 1
        for x in members[k]:
            for z in {a * x + b * p, a * p + b * x}:
                if z <= top:
                    closed[z][k] += 1
                    if closed[z][1 - k] and z < dead:
                        dead = z
        return dead

    def take(p, k):
        for x in members[k]:
            for z in {a * x + b * p, a * p + b * x}:
                if z <= top:
                    closed[z][k] -= 1
        members[k].pop()

    def go(z, run, cap):
        """Positions 1..z-1 are coloured; `run` is the length of the run of 0s ending at z-1 (0 if chi(z-1) = 1);
        no colouring in this branch is longer than cap."""
        nonlocal best
        best = max(best, z - 1)
        if z > top or cap <= best:
            return
        if first_one is not None and z < first_one:
            options = (0,)
        elif first_one is not None and z == first_one:
            options = (1,)
        else:
            options = (0, 1)
        for colour in options:
            if colour == 1 and even_shift and run % 2 == 1:
                continue
            if closed[z][colour]:
                continue
            dead = put(z, colour)
            go(z + 1, run + 1 if colour == 0 else 0, min(cap, dead - 1))
            take(z, colour)
            if best == top:
                return

    dead = put(1, 0)
    go(2, 1, min(top, dead - 1))
    return best


def part1():
    rows = []
    for s in range(4, 17, 2):
        for a in range(2, s // 2 + 1):
            b = s - a
            N = a * s * (s - 1) + b
            got = longest(a, b, N, even_shift=True) + 1
            ok(got == N, f"R^e_0({a}, {b}) = {got}, formula {N}")
            rows.append(f"({a},{b}): {N}")
    for b in (3, 5, 7):
        ok(longest(1, b, b * b + 2 * b + 5, even_shift=True) + 1 == b * b + 2 * b, f"a = 1, b = {b}")
    ok(longest(1, 1, 10, even_shift=True) + 1 == 2, "a = b = 1")
    print("1. R^e_0(a, b) from the definition, all even-shift colourings: " + ", ".join(rows) + "; a = 1: 15, 35, 63 for b = 3, 5, 7; R^e_0(1, 1) = 2: ok")


def part2():
    notes = []
    for s in range(4, 15, 2):
        for a in range(2, s // 2 + 1):
            b = s - a
            N = a * s * (s - 1) + b
            row = {}
            for c in range(2, s + 1):
                row[c] = longest(a, b, N, first_one=c)
                if c % 2 == 1 and 3 <= c <= s - 1:
                    ok(row[c] < N, f"stronger form at ({a}, {b}), c = {c}")
            ok(row[s - 1] == N - 1, "the colouring of section 2 is the longest for c = s - 1")
            full = [c for c in row if row[c] == N]
            ok(full == [s], f"only c = s reaches N at ({a}, {b}): {full}")
            differ = [(c, row[c]) for c in range(a + 1, s) if row[c] != a * s * c + b - 1]
            if differ:
                notes.append(f"({a},{b}): for c > a the longest is not a s c + b - 1 at (c, longest) = {differ}")
    print("2. the longest colouring with first 1 at c, 2 <= c <= s, a + b <= 14: shorter than N for every c <= s - 1 "
          "(even or odd), N - 1 at c = s - 1, N reached at c = s.  " + "; ".join(notes) + ": ok")


def part3():
    done = 0
    for s in range(4, 41, 2):
        for a in range(2, s // 2 + 1):
            b = s - a
            N = a * s * (s - 1) + b
            chi = [None] + [0 if (x <= s - 2 or x >= s * (s - 1)) else 1 for x in range(1, N)]
            ok(chi[1] == 0 and (s - 2) % 2 == 0, "first run")
            # runs of 0s followed by a 1
            x = 1
            while x < N:
                if chi[x] == 0:
                    y = x
                    while y < N and chi[y] == 0:
                        y += 1
                    if y < N:
                        ok((y - x) % 2 == 0, "a run of 0s before a 1 is even")
                    x = y
                else:
                    x += 1
            for x in range(1, (N - 1) // a + 1):
                for y in range(1, (N - 1 - a * x) // b + 1):
                    ok(not (chi[x] == chi[y] == chi[a * x + b * y]), "a monochromatic triple")
            done += 1
    print(f"3. the colouring of section 2 for a + b <= 40 ({done} pairs): in the even shift, no monochromatic triple in [1, N - 1]: ok")


def part4():
    pairs = 0
    for a in range(2, 121):
        for b in range(a, 121):
            if (a + b) % 2:
                continue
            pairs += 1
            s = a + b
            N = a * s * (s - 1) + b
            g = gcd(a, b)
            a1, b1 = a // g, b // g
            # section 2
            ok(s * (s - 2) <= s * (s - 1) - 1 and min(a * s * (s - 1) + b, a + b * s * (s - 1)) == N, "section 2")
            # F-step, for the largest p
            p = s - 1
            ok(a * s * p + b == a * (a * p) + b * (a * p + 1) and a * s * p + b <= N, "F-step")
            # case A: ranges, for every c > b'
            for c in {b1 + 1, min(s - 1, b1 + 2), s - 1}:
                if b1 < c <= s - 1:
                    ok((a - 1) * c >= (a1 - 1) * (b1 - 1), "conductor")
                    ok(a * (a * c + 1) + b * c <= a * s * c + b <= N and a * c + b * (a * c + 1) <= a * s * c + b, "case A ranges")
            # cases B and C
            w = a * (s - 1) + 1
            ok(a * s + b * w <= N and s <= a * (s - 1), "GS range")
            ok(a * w + b * b1 <= N, "L1 range in section 5")
            ok(a * b + b * w <= N, "L2' range in section 5")
            if g >= 2:
                ok(2 * b1 <= b <= s - 1, "case C: p <= s - 1")
                for c in (a + 1, b1):
                    if a < c <= b1:
                        pp = c + b1
                        ok(a * pp - c >= (a1 - 1) * (b1 - 1) and a * pp + 1 <= w, "case C: a p and a p + 1")
            else:
                ok(a * b + 1 <= w and a * (s - 1) + 1 <= w, "case B: a p + 1 in range")
            # case D
            if a >= 3:
                E = a * b + a * b * s
                ok(E <= N and a * b + b * (a * s) == E and a * (b * s) + b * a == E, "D0")
                ok(a * ((a - 1) * s + b) + b * (s - 1) * a == a * s * (s - 1), "(Ia) largest z")
                ok(s + (a - 2) * b <= (a - 1) * s and N - (a * s + a * b * s - a * b) == a * s * (a - 2) + a * b + b > 0, "(Ib)")
                ok(s * (a - 1) * a <= N and a * b * (s - 1) + b * (a + 1) == a * b * s + b <= N, "(A1), (A2)")
                ok(s * (a + 1) <= N and s * (a + 1) - (a + 1) * b == a * a + a, "(A3) and the descent")
                ok(N - a * s * (a + 1) == a * s * (b - 2) + b and a * b * (a - 1) <= a * s * (b - 2), "II.2, first range")
                ok(a * b * (2 * a - 1) + a * b * (a + 1) == 3 * a * a * b <= a * s * (s - 1), "II.2, second range")
                # II.1
                if (b * (b - 1)) % a == 0:
                    Eprev = a * b + b * s
                    for i in range(2, a + 1):
                        X = (i - 1) * b * (b - 1) // a + i * b
                        Ei = i * b * (s - 1) + a * b + b
                        ok(a * X + b == Eprev and a * X + b * s == Ei and Ei <= N, "II.1 chain")
                        Eprev = Ei
                    ok(Eprev == a * b * s + b, "E_a")
                # II.3
                for c in (3, a):
                    T2 = (N - a * s * c) // b
                    ok(T2 >= a * (b - 1) >= b * (c - 1), "II.3c: T2")
                    ok(a * (s * c - b) + b * (T2 + a) <= N, "(D1), the last step")
                if a >= 4:
                    ok((N - a * s * (a - 1)) // b >= a * s + 1, "II.3b: T2 >= a s + 1")
    print(f"4. identities and ranges of sections 2 to 6 for {pairs} pairs 2 <= a <= b <= 120 with a + b even: ok")


def part5():
    cov = 0
    for a in range(3, 71):
        for b in range(a, 401):
            if (b * (b - 1)) % a == 0:
                continue
            for c in range(3, a + 1):
                if any((b * y) % a in range(1, c) for y in range(1, c)):
                    continue
                ok(c <= a - 1 and a * b * (b + c - 1) <= a * (a + b) * (b - 2) + b, f"Coverage Lemma at {a}, {b}, {c}")
                cov += 1
    cover = 0
    for a in range(2, 40):
        for b in range(a, 40):
            if (a + b) % 2 == 0:
                b1 = b // gcd(a, b)
                for c in range(3, a + b):
                    ok(sum([c > b1, a < c <= b1, c <= a and c <= b1]) == 1, "the cases A, B/C, D")
                    if c <= a and c <= b1:
                        ok(a >= 3, "case D needs a >= 3")
                    cover += 1
    print(f"5. the Coverage Lemma in {cov} cases (a <= 70, b <= 400); the cases A (c > b'), B/C (a < c <= b') and D (c <= a, c <= b') "
          f"cover each c exactly once ({cover} cases): ok")


if __name__ == "__main__":
    part4()
    part5()
    part3()
    part1()
    part2()
    print(f"OK: {CHECKS} checks")
