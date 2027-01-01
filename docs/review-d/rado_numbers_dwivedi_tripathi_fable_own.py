"""Reviewer's own check for problems/rado_numbers_dwivedi_tripathi (account D, 2027-01-01).

Imports nothing from problems/.  Whole numbers only.  Colour classes are Python integers used as
bit sets (bit v set = the integer v is in the class).

Part 1  Lemma 1.1: the three-block colouring, every solution listed by nested loops.
Part 2  Rado numbers from the definition by a complete search over all colourings:
        x + a y - z = c (c <= 0), x + y + B w - z = c (every sign of c), and the m-variable
        equation itself (not the reduced one), compared with the formulas and with
        "exists iff c(a + m) is even".
Part 3  The colourings of all positive integers, on a long interval.
Part 4  The forcing chains of Lemma 6.2, Remark 6.4, Lemmas 6.5 and 6.6, replayed as lists of tuples.
Part 5  Lemma 6.1 (scaling) against the exact values of part 2, and the bounds of section 6.
Part 6  The range inequalities of Steps 2, 5 and 7b and the 2-adic equivalences on a grid.
"""
import sys
from itertools import product
from math import gcd

CHECKS = 0


def ok(cond, what):
    global CHECKS
    CHECKS += 1
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


def nu2(n):
    if n == 0:
        return 10 ** 9
    n = abs(n)
    k = 0
    while n % 2 == 0:
        n //= 2
        k += 1
    return k


# ---------------------------------------------------------------- the definition, slow and plain
def has_mono_plain(coeffs, c, colour, n):
    """colour: dict v -> 0/1 on [1, n].  True iff some solution of sum a_i x_i - x_0 = c in [1, n]
    has all entries of one colour.  Nested loops over every tuple."""
    for col in (0, 1):
        cls = [v for v in range(1, n + 1) if colour[v] == col]
        s = set(cls)
        for xs in product(cls, repeat=len(coeffs)):
            z = sum(a * x for a, x in zip(coeffs, xs)) - c
            if z in s:
                return True
    return False


# ---------------------------------------------------------------- the definition, by bit sets
def sumset_scaled(acc, cls_bits, a):
    """{p + a x : p in acc, x in cls}."""
    out = 0
    x = 0
    b = cls_bits
    while b:
        if b & 1:
            out |= acc << (a * x)
        b >>= 1
        x += 1
    return out


def class_has_solution(coeffs, c, cls_bits):
    acc = 1  # {0}
    for a in coeffs:
        acc = sumset_scaled(acc, cls_bits, a)
    # need z in cls with z + c in acc
    shifted = acc >> c if c >= 0 else acc << (-c)
    return (shifted & cls_bits) != 0


def longest(coeffs, c, cap):
    """Largest n <= cap such that some 2-colouring of [1, n] has no monochromatic solution.
    Complete depth-first search; colour of 1 fixed by symmetry.  Returns (n, a colouring)."""
    best = 0
    best_col = None
    cls = [0, 0]
    seq = []

    def rec(v):
        nonlocal best, best_col
        if v - 1 > best:
            best = v - 1
            best_col = list(seq)
        if best >= cap or v > cap:
            return
        for col in ((0,) if v == 1 else (0, 1)):
            old = cls[col]
            cls[col] = old | (1 << v)
            if not class_has_solution(coeffs, c, cls[col]):
                seq.append(col)
                rec(v + 1)
                seq.pop()
            cls[col] = old
            if best >= cap:
                return

    sys.setrecursionlimit(10000)
    rec(1)
    return best, best_col


def rado(coeffs, c, cap):
    """Rado number if it is <= cap, else None.  The returned witness colouring of [1, R - 1] is
    checked again by the plain definition when that is cheap."""
    n, col = longest(coeffs, c, cap)
    if n >= cap:
        return None
    if n >= 1 and n ** len(coeffs) <= 400000:
        ok(not has_mono_plain(coeffs, c, {v: col[v - 1] for v in range(1, n + 1)}, n),
           f"witness colouring {coeffs} c={c}")
    return n + 1


# ---------------------------------------------------------------- Part 1
def part1():
    cnt = 0
    vecs = [(1,), (2,), (3,), (1, 1), (1, 2), (2, 2), (1, 3), (2, 3), (1, 1, 1), (1, 1, 2), (1, 2, 2),
            (2, 2, 2), (1, 1, 3), (1, 1, 1, 1), (1, 1, 1, 2)]
    for coeffs in vecs:
        S = sum(coeffs)
        for d in range(0, 5):
            T = S - 1 + d
            if T < 1:
                continue
            N = (S + 2) * T
            if N ** len(coeffs) > 3000000:
                continue
            colour = {}
            for v in range(1, N + 1):
                colour[v] = 0 if (v <= T or v >= (S + 1) * T + 1) else 1
            ok(not has_mono_plain(coeffs, -d, colour, N), f"Lemma 1.1 {coeffs} d={d}")
            cnt += 1
    print(f"part 1: Lemma 1.1 colouring free of monochromatic solutions in {cnt} cases")


# ---------------------------------------------------------------- Part 2
def part2():
    exact = {}
    # (a) x + a y - z = c, c <= 0
    n_ex = n_non = 0
    for a in range(1, 7):
        for d in range(0, 7):
            if a + d > 9:
                continue
            formula = (a + 3) * (a + d) + 1
            if nu2(a) <= nu2(d):
                r = rado((1, a), -d, formula + 3)
                ok(r == formula, f"Theorem 1 a={a} c={-d}: search {r}, formula {formula}")
                n_ex += 1
            else:
                r = rado((1, a), -d, 3 * formula)
                ok(r is None, f"a={a} c={-d}: 2-adic condition fails but search ends at {r}")
                n_non += 1
    print(f"part 2a: x + a y - z = c: formula in {n_ex} cases; {n_non} cases with nu2(a) > nu2(c) "
          f"have a colouring of [1, 3(a+3)(a-c)+3] (no number up to there)")
    # (b) x + y + B w - z = -d
    n_ex = n_non = 0
    for B in range(1, 6):
        for d in range(0, 5):
            if B + d > 6:
                continue
            formula = (B + 4) * (B + 1 + d) + 1
            if B % 2 == 1 and d % 2 == 1:
                r = rado((1, 1, B), -d, 2 * formula)
                ok(r is None, f"B={B} d={d} both odd but search ends at {r}")
                n_non += 1
            else:
                r = rado((1, 1, B), -d, formula + 3)
                ok(r == formula, f"Theorem 2 B={B} d={d}: search {r}, formula {formula}")
                exact[(B, -d)] = r
                n_ex += 1
    print(f"part 2b: x + y + B w + d = z: formula in {n_ex} cases; {n_non} both-odd cases have a "
          f"colouring of twice the length")
    # (c) the m-variable equation itself, c <= 0
    n_ex = n_non = 0
    for m in (4, 5, 6):
        for a in range(1, 5):
            for c in range(-3, 1):
                S = a + m - 2
                formula = (a + m) * (a + m - c - 3) + 1
                if formula > 50:
                    continue
                coeffs = (1,) * (m - 2) + (a,)
                if (c * (a + m)) % 2 == 0:
                    r = rado(coeffs, c, formula + 2)
                    ok(r == formula, f"claim 2 m={m} a={a} c={c}: search {r}, formula {formula}")
                    n_ex += 1
                else:
                    r = rado(coeffs, c, 2 * formula)
                    ok(r is None, f"m={m} a={a} c={c} odd case ends at {r}")
                    n_non += 1
    print(f"part 2c: m-variable equation itself, c <= 0: formula in {n_ex} cases, {n_non} odd cases "
          f"without a number up to twice the formula")
    # (d) existence for every sign of c, four-variable equation and the m-variable one
    n_ex = n_non = 0
    for B in range(1, 5):
        S = B + 2
        sigma = S - 1
        for c in range(-3, 9):
            if c <= 0 and (B, c) in exact:
                continue
            if c <= 0:
                continue
            r = rado((1, 1, B), c, 80)
            if B % 2 == 1 and c % 2 == 1:
                ok(r is None, f"B={B} c={c} both odd, ends at {r}")
                n_non += 1
            else:
                ok(r is not None, f"B={B} c={c}: no number up to 80")
                exact[(B, c)] = r
                n_ex += 1
                lam = abs(c - sigma)
                if c == sigma:
                    ok(r == 1, "c = sigma gives 1")
                elif (c - sigma) % 2 == 0 and c > sigma:
                    ok(r <= (lam // 2) * S + 1, f"Corollary 6.3 bound B={B} c={c}: {r}")
                elif (c - sigma) % 2 == 0 and c < sigma:
                    ok(r <= (lam // 2) * (2 * S + 4) + 1, f"Remark 6.4 bound B={B} c={c}: {r}")
                if B % 2 == 0 and c > sigma:
                    ok(r <= 2 * B * lam + 1, f"Corollary 6.7 upper B={B} c={c}: {r}")
                if B % 2 == 0 and c < sigma:
                    ok(r <= (2 * B + 4) * lam + 1, f"Corollary 6.7 lower B={B} c={c}: {r}")
    print(f"part 2d: x + y + B w - z = c, 1 <= c <= 8, B <= 4: a number in {n_ex} cases, each within "
          f"the bounds of section 6; none up to 80 in the {n_non} both-odd cases")
    n_ex = n_non = 0
    for m in (4, 5):
        for a in range(1, 4):
            for c in range(1, 7):
                coeffs = (1,) * (m - 2) + (a,)
                B = a + m - 4
                r = rado(coeffs, c, 60)
                if (c * (a + m)) % 2 == 1:
                    ok(r is None, f"m={m} a={a} c={c} odd, ends at {r}")
                    n_non += 1
                else:
                    ok(r is not None, f"m={m} a={a} c={c}: no number up to 60")
                    ok(r <= exact[(B, c)], f"m={m} a={a} c={c}: {r} above the reduced equation's "
                                            f"{exact[(B, c)]}")
                    n_ex += 1
    print(f"part 2e: m-variable equation itself, 1 <= c <= 6, m in (4, 5), a <= 3: a number in "
          f"{n_ex} cases, each at most that of x + y + B w - z = c; none up to 60 in {n_non} odd cases")
    return exact


# ---------------------------------------------------------------- Part 3
def part3():
    cnt = 0
    LONG = 3000
    # parity colouring, m-variable equation: c and a + m odd
    for m in (4, 5, 6, 7):
        for a in range(1, 8):
            for c in range(-7, 12):
                if (c * (a + m)) % 2 == 0:
                    continue
                S = a + m - 2
                # a solution of one parity: sum of S entries of that parity (weights) minus one more
                for par in (0, 1):
                    ok((S * par - par - c) % 2 != 0, f"parity colouring m={m} a={a} c={c}")
                    cnt += 1
    # block colouring floor((x - 1) / 2^beta) mod 2 for x + a y - z = c, nu2(a) > nu2(c) = beta
    for a in range(2, 13, 2):
        for d in range(1, 13):
            beta = nu2(d)
            if nu2(a) <= beta:
                continue
            blk = 2 ** beta
            cls = [0, 0]
            for v in range(1, LONG + 1):
                cls[((v - 1) // blk) % 2] |= 1 << v
            for col in (0, 1):
                ok(not class_has_solution((1, a), -d, cls[col]), f"block colouring a={a} c={-d}")
                cnt += 1
    # both-odd case of Theorem 2 on a long interval, from the definition
    for B in (1, 3, 5):
        for d in (1, 3, 5):
            cls = [0, 0]
            for v in range(1, 600):
                cls[v % 2] |= 1 << v
            for col in (0, 1):
                ok(not class_has_solution((1, 1, B), -d, cls[col]), f"parity colouring B={B} d={d}")
                cnt += 1
    print(f"part 3: colourings of the positive integers: {cnt} checks (parity by residues; block "
          f"colouring on [1, {LONG}] from the definition)")


# ---------------------------------------------------------------- Part 4
def replay(B, c, bound, tuples):
    """tuples: list of (x, y, w, z).  Start with 1 red.  Each tuple must be a solution inside
    [1, bound]; it must either be monochromatic already (then the chain has its contradiction),
    or have exactly one uncoloured value with all coloured entries of one colour, which is then
    forced to the other colour.  Returns True iff a monochromatic tuple is reached."""
    colour = {1: 0}
    for (x, y, w, z) in tuples:
        ok(x + y + B * w - z == c, f"tuple {(x, y, w, z)} is not a solution, B={B} c={c}")
        ok(all(1 <= e <= bound for e in (x, y, w, z)), f"tuple {(x, y, w, z)} leaves [1, {bound}]")
        vals = set((x, y, w, z))
        known = {colour[e] for e in vals if e in colour}
        unknown = [e for e in vals if e not in colour]
        if not unknown and len(known) == 1:
            return True
        if len(unknown) == 1 and len(known) == 1:
            colour[unknown[0]] = 1 - known.pop()
            continue
        if not unknown and len(known) == 2:
            continue  # tuple tells nothing new; the printed chain should not need this
        return False
    return False


def chain_62(B):
    return [(2, 2, 1, 1), (1, 3, 1, 1), (2, 2, 2, B + 1), (3, 3, 2, B + 3), (1, B + 3, 1, B + 1)]


def chain_64(B, two_red):
    if two_red:
        return [(1, 1, 1, 3), (1, 2, 1, 4), (3, 3, 3, 2 * B + 7), (4, 4, 3, 2 * B + 9),
                (2 * B + 7, 1, 1, 2 * B + 9)]
    return [(1, 1, 1, 3), (2, 2, 2, B + 5), (3, 3, 2, B + 7), (1, B + 5, 1, B + 7)]


def chain_65(B):
    t = [(2, 1, 1, 1), (2, 2, 2, B + 2), (B + 2, 1, 1, B + 1)]
    for k in range(1, B // 2 + 1):
        t += [(2 * k, 1, 1, 2 * k - 1), (2, 2 * k, 2, 2 * k + B), (2 * k + B + 1, 1, 1, 2 * k + B),
              (2, 2 * k + 1, 2, 2 * k + B + 1)]
    return t


def chain_66(B):
    t = [(1, 1, 1, 2), (2, 2, 2, B + 4), (B + 3, 1, 1, B + 4)]
    for k in range(1, B // 2 + 2):
        t += [(2 * k - 1, 1, 1, 2 * k), (2, 2 * k, 2, 2 * k + B + 2), (2 * k + B + 2, 1, 1, 2 * k + B + 3),
              (2, 2 * k + 1, 2, 2 * k + B + 3)]
    return t


def replay_64(B, two_red):
    """Remark 6.4 has a case split on the colour of 2: give 2 its colour before the chain."""
    colour_two = 0 if two_red else 1
    tuples = chain_64(B, two_red)
    colour = {1: 0, 2: colour_two}
    bound = 2 * B + 9
    c = B - 1
    for (x, y, w, z) in tuples:
        ok(x + y + B * w - z == c, f"6.4 tuple {(x, y, w, z)} B={B}")
        ok(all(1 <= e <= bound for e in (x, y, w, z)), f"6.4 tuple {(x, y, w, z)} range B={B}")
        vals = set((x, y, w, z))
        known = {colour[e] for e in vals if e in colour}
        unknown = [e for e in vals if e not in colour]
        if not unknown and len(known) == 1:
            return True
        if len(unknown) == 1 and len(known) == 1:
            colour[unknown[0]] = 1 - known.pop()
            continue
        if not unknown:
            continue
        return False
    return False


def part4():
    top = 300
    for B in range(1, top + 1):
        ok(replay(B, B + 3, B + 3, chain_62(B)), f"Lemma 6.2 chain B={B}")
        ok(replay_64(B, True), f"Remark 6.4 chain, 2 red, B={B}")
        ok(replay_64(B, False), f"Remark 6.4 chain, 2 blue, B={B}")
        if B % 2 == 0:
            ok(replay(B, B + 2, 2 * B + 1, chain_65(B)), f"Lemma 6.5 chain B={B}")
            ok(replay(B, B, 2 * B + 5, chain_66(B)), f"Lemma 6.6 chain B={B}")
    # the chains of 6.5 and 6.6 with the bound one less must leave the range
    for B in (2, 4, 10):
        mx5 = max(max(t) for t in chain_65(B))
        mx6 = max(max(t) for t in chain_66(B))
        ok(mx5 == 2 * B + 1 and mx6 == 2 * B + 5, "largest entries of the chains")
    print(f"part 4: chains of Lemma 6.2 and Remark 6.4 for B <= {top}, of Lemmas 6.5 and 6.6 for "
          f"even B <= {top}: every tuple a solution in range, every colour forced, each ends "
          f"monochromatic")


# ---------------------------------------------------------------- Part 5
def part5(exact):
    cnt = 0
    # bases: exact values against the intervals of the lemmas
    for B in range(1, 5):
        r62 = exact.get((B, B + 3)) or rado((1, 1, B), B + 3, 80)
        ok(r62 is not None and r62 <= B + 3, f"Lemma 6.2 B={B}: {r62}")
        r64 = rado((1, 1, B), B - 1, 80) if B - 1 > 0 else exact[(B, B - 1)]
        ok(r64 is not None and r64 <= 2 * B + 9, f"Remark 6.4 B={B}: {r64}")
        cnt += 2
        if B % 2 == 0:
            r65 = rado((1, 1, B), B + 2, 80)
            r66 = rado((1, 1, B), B, 80)
            ok(r65 is not None and r65 <= 2 * B + 1, f"Lemma 6.5 B={B}: {r65}")
            ok(r66 is not None and r66 <= 2 * B + 5, f"Lemma 6.6 B={B}: {r66}")
            cnt += 2
    # Lemma 6.1: R(lambda c0 + sigma) <= lambda (R(c0 + sigma) - 1) + 1
    for coeffs in ((1, 1), (1, 2), (1, 1, 1), (1, 1, 2), (1, 3)):
        S = sum(coeffs)
        sigma = S - 1
        for c0 in (-2, -1, 1, 2, 3):
            M = rado(coeffs, c0 + sigma, 60)
            if M is None:
                continue
            for lam in (2, 3):
                bound = lam * (M - 1) + 1
                if bound > 70:
                    continue
                r = rado(coeffs, lam * c0 + sigma, bound + 1)
                ok(r is not None and r <= bound, f"Lemma 6.1 {coeffs} c0={c0} lam={lam}: {r} > {bound}")
                cnt += 1
    print(f"part 5: bases and Lemma 6.1 against exact values: {cnt} checks")


# ---------------------------------------------------------------- Part 6
def part6():
    cnt = 0
    for b in range(1, 61):
        for d in range(0, 61):
            T = b + d
            g = gcd(b, T)
            bp = b // g
            tp = T // g
            ok((nu2(b) <= nu2(d)) == (bp % 2 == 1), "b' odd iff nu2(b) <= nu2(d)")
            ok((nu2(b) <= nu2(d)) == (nu2(b) <= nu2(T)), "nu2(d) against nu2(T)")
            L = (b + 3) * T
            # every n that Step 2 allows: n = 1, or 2 <= n <= b - 1 with T mod b >= n
            ns = [1] + [n for n in range(2, b) if T % b >= n]
            for n in ns:
                if n >= 2:
                    ok(T >= 2 * n + 1, "Step 2: T >= 2n + 1")
                H = L - T - b * (n - 1)
                H3 = H - b * n - T
                ok(H == (b + 2) * T - b * n + b and H3 == (b + 1) * T - 2 * b * n + b, "H, H3")
                ok(b - 1 + T <= H3, f"(G) b={b} T={T} n={n}")
                ok(b - 1 + b * n + T <= H, "Step 5, type (B) range")
                if bp % 2 == 0:
                    B, dd = b - 1, T - b
                    if not (B % 2 == 1 and dd % 2 == 1):
                        ok(g % 2 == 0 and b % 4 == 0 and tp % 2 == 1, "Step 7: g even, 4 | b")
                        ok(4 * g - 2 + T <= H3, f"Step 7b range b={b} T={T} n={n}")
                        ok(T % (2 * g) == g, "T = g mod 2g")
                cnt += 1
    # Step 7b group fact: Q in Z_2g with 0 in Q, Q and Q + g a partition, g even => Q not closed
    for g in range(1, 9):
        n_sets = 0
        for mask in range(2 ** (2 * g)):
            if not mask & 1:
                continue
            Q = [r for r in range(2 * g) if mask >> r & 1]
            if len(Q) != g or any(((r + g) % (2 * g)) in Q for r in Q):
                continue
            closed = all(((x + y) % (2 * g)) in Q for x in Q for y in Q)
            n_sets += 1
            if g % 2 == 0:
                ok(not closed, f"Step 7b: closed antiperiodic set for even g={g}")
            elif closed:
                ok(Q == list(range(0, 2 * g, 2)), f"g={g} odd: closed set is the even residues")
        ok(n_sets == 2 ** (g - 1), "count of antiperiodic sets")
    print(f"part 6: range inequalities and 2-adic facts on {cnt} (b, d, n); Step 7b group fact for g <= 8")


if __name__ == "__main__":
    part1()
    part4()
    part6()
    part3()
    exact = part2()
    part5(exact)
    print(f"all parts passed: {CHECKS} checks")
