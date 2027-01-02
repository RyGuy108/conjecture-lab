#!/usr/bin/env python3
"""Reviewer's own check of PROOF_TOP_PAIR.md (account D). Imports nothing from problems/.

Everything starts from the rules of the game: fortunes are positive integers, a round moves one unit
between two chosen players with chance 1/2 each way, T = number of rounds until one player has all.

Part A (states with at most NA units, t <= TA): dynamic programming over ALL strategies for the smallest
        and the largest mean of min(T, t); compared with the rule "two largest" and the rule "closest pair".
Part B (at most NB units, power series up to z^TR): law of T under the two largest fortunes from the chain,
        against the product of Theorem 2; Lemma 1, Lemma 3, Lemma 4, Lemma 5, and every displayed identity
        of section 5, (6) to (13), with the case distinction.
Part C: what PROOF_BROWNIAN.md quotes from PROOF_CONVEX.md: Theorem 1, Theorem 2 and Corollary 6 there.
Part D: deliberately wrong variants. Each of them must be caught.

Exact integer arithmetic: the coefficient of z^t is stored multiplied by 2^t.
Prints the number of checks; exit code 1 on any failure.
"""
import sys
import time
from itertools import combinations

NA, TA = 18, 140
NB, TR = 11, 44
NX = 15  # part B once more for Cases 2, 3b and 3d only, up to this many units
CHECKS = 0
FAILS = []
TRAP = None  # in part D: a list that collects the failures of a deliberately wrong variant
WRONG_X = False  # in part D: use Lemma 6's X with one sign wrong


def ok(cond, msg):
    global CHECKS
    if TRAP is not None:
        if not cond:
            TRAP.append(msg)
        return cond
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        if len(FAILS) <= 20:
            print("FAIL:", msg)
    return cond


# ---------------------------------------------------------------- states
def norm(st):
    return tuple(sorted((v for v in st if v > 0), reverse=True))


def mv(st, u, v):
    """labelled state after u wins one unit from v"""
    s = list(st)
    s[u] += 1
    s[v] -= 1
    assert s[v] >= 0
    return tuple(s)


def partitions(n, largest=None):
    if largest is None:
        largest = n
    if n == 0:
        yield ()
        return
    for first in range(min(n, largest), 0, -1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def majorizes(y, x):
    y, x = norm(y), norm(x)
    if sum(y) != sum(x):
        return False
    n = max(len(x), len(y))
    y = y + (0,) * (n - len(y))
    x = x + (0,) * (n - len(x))
    sy = sx = 0
    for a, b in zip(y, x):
        sy += a
        sx += b
        if sy < sx:
            return False
    return True


# ---------------------------------------------------------------- part A
def rule_top(st):
    return [(0, 1)]


def rule_all_top(st):
    """every pair that holds the two largest fortunes (positions in the sorted state)"""
    return [(i, j) for i, j in combinations(range(len(st)), 2) if (st[i], st[j]) == (st[0], st[1])]


def rule_closest(st):
    d = min(st[i] - st[i + 1] for i in range(len(st) - 1))
    return [(i, j) for i, j in combinations(range(len(st)), 2) if st[i] - st[j] == d]


def rule_two_smallest(st):
    return [(len(st) - 2, len(st) - 1)]


def part_a(n_max, t_max, extremal_rule, sense, label, expect_fail=False):
    """sense = min or max. Check: every pair named by the rule attains the optimum over all pairs, for every t,
    where the optimum is computed by dynamic programming from the rules (value times 2^t)."""
    bad = 0
    count = 0
    for n in range(2, n_max + 1):
        states = list(partitions(n))
        moves = {}
        for st in states:
            if len(st) == 1:
                continue
            seen = {}
            for i, j in combinations(range(len(st)), 2):
                key = (st[i], st[j])
                if key not in seen:
                    seen[key] = (norm(mv(st, i, j)), norm(mv(st, j, i)))
            named = {(st[i], st[j]) for i, j in extremal_rule(st)}
            moves[st] = [(key in named, a, b) for key, (a, b) in seen.items()]
        val = dict.fromkeys(states, 0)  # 2^t * optimum of E min(T, t)
        for t in range(t_max):
            new = {}
            for st in states:
                if len(st) == 1:
                    new[st] = 0
                    continue
                sums = [(named, val[a] + val[b]) for named, a, b in moves[st]]
                best = sense(v for _, v in sums)
                for named, v in sums:
                    if named:
                        count += 1
                        if v != best:
                            bad += 1
                new[st] = 2 ** (t + 1) + best
            val = new
    if expect_fail:
        ok(bad > 0, f"wrong variant not caught: {label}")
    else:
        ok(bad == 0, f"{label}: {bad} of {count} comparisons fail")
    return count, bad


# ---------------------------------------------------------------- series
ONE = [1] + [0] * TR
ZERO = [0] * (TR + 1)


def sadd(*a):
    return [sum(c) for c in zip(*a)]


def ssub(a, b):
    return [x - y for x, y in zip(a, b)]


def smul(a, b, *more):
    out = [0] * (TR + 1)
    for s, x in enumerate(a):
        if x:
            for t in range(TR + 1 - s):
                out[s + t] += x * b[t]
    for m in more:
        out = smul(out, m)
    return out


def zshift(a):
    return [0] + [2 * x for x in a[:-1]]


def partial(a):
    out, run = [], 0
    for x in a:
        run = 2 * run + x
        out.append(run)
    return out


def in_p(a, k):
    for _ in range(k):
        a = partial(a)
    return all(x >= 0 for x in a)


def walk_series(start, target):
    """2^t P(first time |W| = target is t), W from start with steps +2, -2"""
    if abs(start) == target:
        return list(ONE)
    paths = {start: 1}
    out = [0]
    for _ in range(TR):
        now, hit = {}, 0
        for place, cnt in paths.items():
            for new in (place + 2, place - 2):
                if abs(new) == target:
                    hit += cnt
                else:
                    now[new] = now.get(new, 0) + cnt
        out.append(hit)
        paths = now
    return out


_R = {}


def r(h):
    """generating function of tau_h, from the walk; r_(-1) = 1"""
    assert h >= -1
    if h not in _R:
        _R[h] = walk_series(h, h + 2)
    return _R[h]


def dl(h):
    assert h >= 0
    return ssub(r(h - 1), r(h))


def prod(series):
    out = list(ONE)
    for s in series:
        out = smul(out, s)
    return out


# ---------------------------------------------------------------- part B
PHI = {}
PHI_CL = {}


def build_laws(n_max):
    """2^t P(T = t) from the chain, for the rule of the two largest and for the closest pair (first such pair in the sorted state)"""
    for n in range(1, n_max + 1):
        states = list(partitions(n))
        for table, rule in ((PHI, rule_top), (PHI_CL, rule_closest)):
            nxt = {}
            for st in states:
                if len(st) > 1:
                    i, j = rule(st)[0]
                    nxt[st] = (norm(mv(st, i, j)), norm(mv(st, j, i)))
            cur = {st: (1 if len(st) == 1 else 0) for st in states}
            law = {st: [cur[st]] for st in states}
            for _ in range(TR):
                cur = {st: (cur[nxt[st][0]] + cur[nxt[st][1]] if st in nxt else 0) for st in states}
                for st in states:
                    law[st].append(cur[st])
            table.update(law)


def phi(st):
    return PHI[norm(st)]


def top_labels(st):
    """all ordered label pairs (a, b), st[a] >= st[b], that hold the two largest values"""
    vals = sorted(st, reverse=True)
    return [(a, b) for a in range(len(st)) for b in range(len(st)) if a != b and st[a] == vals[0] and st[b] == vals[1]]


def dpair(st, u, v):
    return sadd(phi(mv(st, u, v)), phi(mv(st, v, u)))


def gee(st, p):
    a, b = top_labels(st)[0]
    return ssub(dpair(st, a, b), dpair(st, *p))


def classify(st, i, j):
    """case of the pair (i, j), st[i] >= st[j] >= 1, as in section 5"""
    assert st[i] >= st[j] >= 1
    vals = sorted(st, reverse=True)
    a1, a2 = vals[0], vals[1]
    if sorted((st[i], st[j]), reverse=True) == [a1, a2]:
        return "top"
    if st[i] < a2:
        return "1"
    if st[i] > a2:
        assert st[i] == a1 and st[j] < a2
        return "2"
    assert st[j] <= a2
    if st[j] == a2:
        return "3a"
    if st[j] == a2 - 1:
        return "3c"
    # n = players other than a richest one (not i), i and j with the fortune a2
    n = sum(1 for k, v in enumerate(st) if v == a2 and k not in (i, j)) - (1 if a1 == a2 else 0)
    return "3b" if n == 0 else "3d"


def take_highest(st, marked, times):
    st = list(st)
    diffs = []
    for _ in range(times):
        k = max((q for q in range(len(st)) if q != marked), key=lambda q: st[q])
        assert st[k] >= 1
        diffs.append(st[marked] - st[k])
        st[k] -= 1
        st[marked] += 1
    return tuple(st), diffs


def heights_product(st):
    """Phi as defined in section 2: product of r_(x_1 + s - m_s)"""
    st = norm(st)
    if len(st) == 1:
        return list(ONE)
    heights = sorted((h for f in st[1:] for h in range(1, f + 1)), reverse=True)
    return prod(r(st[0] + s - m) for s, m in enumerate(heights))


def part_b():
    counts = {}

    def tick(name):
        counts[name] = counts.get(name, 0) + 1

    # (1), (2), (a), (b)
    for h in range(0, 14):
        ok(ssub(r(h), r(h + 1)) == smul(r(h + 1), ssub(r(h - 1), r(h))), f"(2) at h={h}")
        ok(in_p(r(h), 0) and in_p(ssub(ONE, r(h)), 1) and r(h)[0] == 0, f"(a) at h={h}")
        ok(in_p(dl(h), 1), f"(b) at h={h}")
        if h >= 1:  # (1) times z r_h:  2 r_h = z (1 + r_h r_(h-2))
            ok([2 * c for c in r(h)] == zshift(sadd(ONE, smul(r(h), r(h - 2)))), f"(1) at h={h}")
    ok(r(0) == zshift(ONE), "r_0 = z")

    for n in range(2, NB + 1):
        for st in partitions(n):
            if len(st) == 1:
                continue
            # Theorem 2 / Proposition 2: the law from the chain is the product along the path, and the product of section 2
            _, diffs = take_highest(st, 0, n - st[0])
            ok(PHI[st] == prod(r(g) for g in diffs), f"Theorem 2 at {st}")
            ok(PHI[st] == heights_product(st), f"definition of Phi at {st}")
            tick("law")
            k = len(st)
            # Lemma 1, also with h = -1
            for u in range(k):
                for v in range(k):
                    if u != v and sorted((st[u], st[v]), reverse=True) == [st[0], st[1]] and st[u] - st[v] >= -1:
                        ok(PHI[st] == smul(r(st[u] - st[v]), phi(mv(st, u, v))), f"Lemma 1 at {st} {u},{v}")
                        tick("lemma1")
            for i in range(k):
                for j in range(k):
                    if i == j or st[i] < st[j] or (st[i] == st[j] and i > j):
                        continue
                    p = (i, j)
                    G = gee(st, p)
                    ok(in_p(G, 2), f"Lemma 5 at {st} pair {p}")
                    tick("lemma5")
                    case = classify(st, i, j)
                    tick("case " + case)
                    vals = sorted(st, reverse=True)
                    a1, a2 = vals[0], vals[1]
                    if case == "top":
                        ok(G == ZERO, f"top pair G=0 at {st} {p}")
                    elif case == "1":
                        for l1, l2 in top_labels(st):
                            g = st[l1] - st[l2]
                            ok(G == smul(r(g), gee(mv(st, l1, l2), p)), f"Case 1 at {st} {p}")
                    elif case == "2":
                        for l2 in [q for q in range(k) if st[q] == a2 and q != i]:
                            check_case2(st, i, j, l2, G)
                            tick("case 2 choices")
                    else:
                        for l1 in [q for q in range(k) if st[q] == a1 and q not in (i, j)]:
                            check_case3(st, i, j, l1, G, case)
                            tick("case 3 choices")
    # Lemma 4 and Lemma 3
    for n in range(2, NB + 1):
        states = list(partitions(n))
        for x in states:
            for y in states:
                if majorizes(y, x):
                    ok(in_p(ssub(PHI[y], PHI[x]), 1), f"Lemma 4 at y={y}, x={x}")
                    tick("lemma4")
    for n in range(2, 9):
        for st in partitions(n):
            if len(st) == 1:
                continue
            rest_total = n - st[0]
            reach = {st}
            for steps in range(1, min(rest_total, 4) + 1):
                reach = {mv(x, 0, q) for x in reach for q in range(1, len(st)) if x[q] >= 1}
                target, _ = take_highest(st, 0, steps)
                for x in reach:
                    ok(majorizes(x, target), f"Lemma 3 at {st}, {steps} units: {x}")
                    tick("lemma3")
                if steps < rest_total:
                    ok(majorizes(take_highest(st, 0, steps + 1)[0], target), f"Lemma 3, second statement at {st}")
    # Lemma 6 for a range of g < e, with (13)
    for g in range(0, 9):
        for e in range(g + 1, 12):
            X = lemma6_x(g, e)
            ok(in_p(X, 2), f"Lemma 6 at g={g}, e={e}")
            # z J = z(1 - r_(e+2)) - r_e (z r_(g-2)) + z r_e r_(e-2)
            zr = list(ONE) if g == 0 else zshift(r(g - 2))
            zJ = sadd(zshift(ssub(ONE, r(e + 2))), [-c for c in smul(r(e), zr)], zshift(smul(r(e), r(e - 2))))
            ok(zJ[0] == 0 and in_p(zJ, 1), f"J in P_1 at g={g}, e={e}")
            tot = smul(r(g), ssub(ONE, r(e)), zJ)
            for h in range(g, e):
                zd = ssub(ONE, zshift(ONE)) if h == 0 else zshift(dl(h - 1))
                term = smul(r(g), zd, ssub(r(h), r(e)))
                ok(in_p(term, 2), f"term h={h} of (13) in P_2 at g={g}, e={e}")
                tot = sadd(tot, smul(r(e), term))
            ok(zshift(X) == smul(r(e + 1), tot), f"(13) at g={g}, e={e}")
            tick("lemma6")
    # the example: K players with one unit each
    for k in range(2, NB + 1):
        ok(PHI[(1,) * k] == prod(r(h) for h in range(0, k - 1)), f"example K={k}")
        odd, even = (k - 1, k) if k % 2 == 0 else (k, k - 1)
        ok(PHI[(1,) * k] == smul(walk_series(1, odd), walk_series(0, even)), f"example, two hitting times, K={k}")
    return counts


def part_b_ext(n_lo, n_hi):
    """the places to attack once more, on larger states: Theorem 2, and Cases 2, 3b and 3d of Lemma 5"""
    counts = {"law": 0, "2": 0, "3b": 0, "3d": 0}
    for n in range(n_lo, n_hi + 1):
        for st in partitions(n):
            if len(st) == 1:
                continue
            _, diffs = take_highest(st, 0, n - st[0])
            ok(PHI[st] == prod(r(g) for g in diffs), f"Theorem 2 at {st}")
            counts["law"] += 1
            k = len(st)
            done = set()
            for i in range(k):
                for j in range(i + 1, k):
                    if (st[i], st[j]) in done:
                        continue
                    done.add((st[i], st[j]))
                    case = classify(st, i, j)
                    if case not in counts:
                        continue
                    vals = sorted(st, reverse=True)
                    G = gee(st, (i, j))
                    ok(in_p(G, 2), f"Lemma 5 at {st} pair {(i, j)}")
                    if case == "2":
                        check_case2(st, i, j, [q for q in range(k) if st[q] == vals[1] and q != i][0], G)
                    else:
                        check_case3(st, i, j, [q for q in range(k) if st[q] == vals[0] and q not in (i, j)][0], G, case)
                    counts[case] += 1
    return counts


def lemma6_x(g, e, wrong=None):
    wrong = WRONG_X if wrong is None else wrong
    x = ssub(smul(r(g), r(e), ssub(ONE, r(e + 1))), smul(r(g), r(e + 1), r(e + 2), ssub(ONE, r(e))))
    last = smul(r(e), r(e + 1), dl(g))
    return sadd(x, last) if wrong else ssub(x, last)


def check_case2(st, i, j, l2, G):
    p = (i, j)
    g = st[i] - st[l2]
    ok(g >= 1 and st[l2] >= 2, f"Case 2 numbers at {st}")
    y = mv(st, i, l2)
    ok(classify(y, i, j) in ("top", "2"), f"Case 2: y is not top or Case 2 at {st}")
    yp, ym = mv(y, i, j), mv(y, j, i)
    bracket = ssub(smul(r(g + 1), phi(yp)), phi(ym))
    ok(G == sadd(smul(r(g), gee(y, p)), smul(dl(g), bracket)), f"(6) at {st} {p}")
    ok(in_p(bracket, 1), f"bracket of (6) in P_1 at {st} {p}")
    w1, d1 = take_highest(ym, i, 1)
    w2, d2 = take_highest(ym, i, 2)
    ok(majorizes(yp, w2) and majorizes(w2, w1), f"Lemma 3 in Case 2 at {st}")
    h = d1[0]
    ok(h in (g, g + 1), f"h in Case 2 at {st}")
    if h == g + 1:
        ok(phi(ym) == smul(r(g + 1), phi(w1)), f"Case 2, h=g+1 at {st}")
        ok(bracket == smul(r(g + 1), ssub(phi(yp), phi(w1))), f"Case 2 bracket, h=g+1 at {st}")
        ok(in_p(ssub(phi(yp), phi(w1)), 1), f"Case 2 Lemma 4 use at {st}")
    else:
        h2 = d2[1]
        ok(h2 in (g + 1, g + 2), f"h' in Case 2 at {st}")
        ok(phi(ym) == smul(r(g), r(h2), phi(w2)), f"Case 2, h=g at {st}")
        coef = sadd(ssub(r(g + 1), r(h2)), smul(r(h2), ssub(ONE, r(g))))
        ok(coef == ssub(r(g + 1), smul(r(g), r(h2))) and in_p(coef, 1), f"Case 2 coefficient at {st}")
        ok(bracket == sadd(smul(r(g + 1), ssub(phi(yp), phi(w2))), smul(coef, phi(w2))), f"Case 2 bracket, h=g at {st}")
        ok(in_p(ssub(phi(yp), phi(w2)), 1), f"Case 2 Lemma 4 use at {st}")


def check_case3(st, i, j, l1, G, case):
    p = (i, j)
    k = len(st)
    g = st[l1] - st[i]
    x2 = st[i]
    others = [q for q in range(k) if q not in (l1, i, j)]
    n = sum(1 for q in others if st[q] == x2)
    A = phi(mv(st, l1, i))
    ok(g >= 0 and phi(st) == smul(r(g), A), f"Case 3 start at {st}")
    xp, xm = mv(st, i, j), mv(st, j, i)
    if case == "3a":
        ok(G == smul(A, ssub(ONE, r(g - 1)), ssub(ONE, r(g))), f"(7) at {st} {p}")
    elif case == "3c":
        s = g + n + 1
        kk = sum(1 for q in others if st[q] == x2 - 1)
        heights = sorted((h for q in range(k) if q != l1 for h in range(1, st[q] + 1)), reverse=True)
        ok(heights[: 2 * n + 3 + kk] == [x2] * (n + 1) + [x2 - 1] * (n + 2 + kk), f"heights in 3c at {st}")
        lower = [r(st[l1] + pos - m) for pos, m in enumerate(heights) if pos >= 2 * n + 3 + kk]
        P = prod([r(q) for q in range(g + 1, g + n + 1)] + [r(q) for q in range(s + 2, s + n + kk + 3)] + lower)
        ok(phi(st) == smul(P, r(g), r(s + 1)), f"(9), Phi(x) at {st} {p}")
        ok(phi(xp) == smul(P, r(g - 1), r(s)), f"(9), Phi(x+p) at {st} {p}")
        ok(norm(xm) == norm(st), f"3c: x - p is x at {st}")
        a, b = r(g - 1), r(g)
        mid = sadd(ONE, [-2 * c for c in b], smul(a, b), [-c for c in smul(a, dl(s))])
        ok(G == smul(P, r(s + 1), mid), f"3c, first bracket at {st} {p}")
        inner = sadd(smul(ssub(ONE, r(g)), ssub(ONE, r(g + 1))), smul(r(g - 1), ssub(dl(g + 1), dl(s))))
        ok(G == smul(P, r(s + 1), inner), f"(10) at {st} {p}")
        ok(in_p(ssub(dl(g + 1), dl(s)), 2), f"3c: delta_(g+1) - delta_s in P_2 at {st}")
    elif case == "3b":
        ok(n == 0 and st[j] <= x2 - 2, f"3b numbers at {st}")
        Gp = gee(mv(st, l1, i), p)
        Gm = gee(mv(st, i, l1), p)
        ok([2 * c for c in G] == zshift(sadd(Gp, Gm)), f"(8) at {st} {p}")
        # the walk on x + kc: up to end 1, down to end 2
        up = st
        while classify_roles(up, i, j, l1) == "3b":
            up = mv(up, l1, i)
        ok(classify_roles(up, i, j, l1) in ("3c", "3d"), f"3b end 1 at {st}: {up}")
        down, steps_down = st, 0
        while classify_roles(down, i, j, l1) == "3b":
            down = mv(down, i, l1)
            steps_down += 1
        ok(down[i] > down[l1] and classify(down, i, j) == "2", f"3b end 2 at {st}: {down}")
        ok(down[l1] - down[i] in (-1, -2) and down[l1] == sorted(down, reverse=True)[1], f"3b end 2 differences at {st}")
        # G_p(x) = u G_p(end 1) + v G_p(end 2), with the walk on k
        steps_up = up[l1] - st[l1]
        lo, hi = -steps_down, steps_up
        paths = {0: 1}
        u, v = [0], [0]
        for _ in range(TR):
            now, hu, hv = {}, 0, 0
            for place, cnt in paths.items():
                for new in (place + 1, place - 1):
                    if new == hi:
                        hu += cnt
                    elif new == lo:
                        hv += cnt
                    else:
                        now[new] = now.get(new, 0) + cnt
            u.append(hu)
            v.append(hv)
            paths = now
        ok(G == sadd(smul(u, gee(up, p)), smul(v, gee(down, p))), f"3b: the two ends at {st} {p}")
    else:
        ok(n >= 1 and st[j] <= x2 - 2, f"3d numbers at {st}")
        e = g + n
        M = prod(r(h) for h in range(g + 1, e))
        v = list(st)
        v[l1] += n + 1
        for q in [i] + [q for q in others if st[q] == x2]:
            v[q] -= 1
        v = tuple(v)
        pp = (l1, j)
        vp, vm = mv(v, l1, j), mv(v, j, l1)
        ok(phi(st) == smul(M, r(g), r(e), phi(v)), f"(11), Phi(x) at {st} {p}")
        ok(phi(xp) == smul(M, r(g - 1), r(e), r(e + 1), phi(vp)), f"(11), Phi(x+p) at {st} {p}")
        ok(phi(xm) == smul(M, r(g), phi(vm)), f"(11), Phi(x-p) at {st} {p}")
        ok(classify(v, l1, j) == "2", f"3d: p' is in Case 2 at v, {st}")
        w, dd = take_highest(vm, l1, 2)
        ok(dd == [e + 1, e + 2] and phi(vm) == smul(r(e + 1), r(e + 2), phi(w)), f"3d: Phi(v - p') at {st}")
        ok(majorizes(vp, w), f"3d: v + p' maj w at {st}")
        d = smul(r(e + 1), r(e + 2), ssub(phi(vp), phi(w)))
        ok(in_p(d, 1), f"3d: d in P_1 at {st}")
        Gv = gee(v, pp)
        ok(in_p(Gv, 2), f"3d: G_p'(v) in P_2 at {st}")
        X = lemma6_x(g, e)
        rhs = smul(M, sadd(smul(r(g), r(e), Gv), smul(r(g), ssub(ONE, r(e)), d), smul(X, phi(vp))))
        ok(G == rhs, f"(12) at {st} {p}")


def classify_roles(st, i, j, l1):
    """Case 3b as the proof uses it on x + kc: player l1 not poorer than player i, and i above j + 1 and above every other player"""
    others = [q for q in range(len(st)) if q not in (l1, i, j)]
    if st[l1] < st[i]:
        return "end2"
    if st[i] >= st[j] + 2 and all(st[i] > st[q] for q in others):
        ok(classify(st, i, j) == "3b", f"range of 3b at {st}")
        return "3b"
    return classify(st, i, j)


# ---------------------------------------------------------------- part C
def part_c():
    cnt = 0
    for n in range(2, NB + 1):
        parts = list(partitions(n))
        for st in parts:
            if len(st) == 1:
                continue
            # the path "richer player of a closest pair wins every round"
            cur, diffs = st, []
            while len(cur) > 1:
                i, j = rule_closest(cur)[0]
                diffs.append(cur[i] - cur[j])
                cur = norm(mv(cur, i, j))
            ok(PHI_CL[st] == prod(r(g) for g in diffs), f"PROOF_CONVEX Theorem 2 at {st}")
            # Corollary 6: n_h = (C_h - 2 C_(h+1) + C_(h+2))/2, C_M = max over the partitions that majorize
            maj = [y for y in parts if majorizes(y, st)]

            def cm(m):
                return max(n * n - sum(v * v for v in y) - 2 * m * sum(q * v for q, v in enumerate(y)) for y in maj)

            c = [cm(m) for m in range(0, n + 4)]
            ok(c[0] == n * n - sum(v * v for v in st) and all(v == 0 for v in c[n:]), f"C_0 and C_M = 0 for M >= N at {st}")
            for h in range(0, n + 1):
                ok(2 * diffs.count(h) == c[h] - 2 * c[h + 1] + c[h + 2], f"PROOF_CONVEX Corollary 6 at {st}, h={h}")
            cnt += 1
    return cnt


# ---------------------------------------------------------------- main
def main():
    t0 = time.time()
    c1, _ = part_a(NA, TA, rule_all_top, min, "Theorem 1: every top pair attains the smallest mean of min(T, t)")
    print(f"A: two largest fortunes = smallest E min(T,t) over all strategies, N <= {NA}, t <= {TA}: {c1} comparisons  [{time.time() - t0:.1f}s]")
    c2, _ = part_a(NA, TA, rule_closest, max, "PROOF_CONVEX Theorem 1: every closest pair attains the largest mean of min(T, t)")
    print(f"A: closest pair = largest E min(T,t) over all strategies, same range: {c2} comparisons  [{time.time() - t0:.1f}s]")

    build_laws(NX)
    counts = part_b()
    print(f"B: N <= {NB}, series up to z^{TR}: " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) + f"  [{time.time() - t0:.1f}s]")
    ce = part_b_ext(NB + 1, NX)
    print(f"B, larger states, N = {NB + 1}..{NX}: " + ", ".join(f"{k}: {v}" for k, v in sorted(ce.items())) + f"  [{time.time() - t0:.1f}s]")
    cc = part_c()
    print(f"C: PROOF_CONVEX Theorem 2 and Corollary 6 at {cc} states  [{time.time() - t0:.1f}s]")

    # remark of section 6: G_p(x) is often not in P_1
    not_p1 = [(st, (i, j)) for n in range(3, 9) for st in partitions(n) if len(st) > 1
              for i, j in combinations(range(len(st)), 2) if not in_p(gee(st, (i, j)), 1)]
    ok(len(not_p1) > 0, "remark: no G_p outside P_1 found")
    print(f"remark of section 6: G_p(x) is not in P_1 in {len(not_p1)} cases with N <= 8, first {not_p1[0]}")

    # ------------------------------------------------------------ part D: wrong variants, each must be caught
    before = len(FAILS)
    _, b1 = part_a(9, 40, rule_closest, min, "WRONG: closest pair gives the smallest mean", expect_fail=True)
    _, b2 = part_a(9, 40, rule_two_smallest, min, "WRONG: two smallest give the smallest mean", expect_fail=True)
    _, b3 = part_a(9, 40, rule_all_top, max, "WRONG: two largest give the largest mean", expect_fail=True)
    _, b4 = part_a(9, 40, rule_two_smallest, max, "WRONG: two smallest give the largest mean", expect_fail=True)
    w = []
    # wrong law: differences shifted by one; and the target h + 1 instead of h + 2
    w.append(any(PHI[st] != prod(r(g + 1) for g in take_highest(st, 0, sum(st) - st[0])[1]) for st in partitions(6) if len(st) > 1))
    w.append(any(PHI[st] != prod(walk_series(g, g + 4) for g in take_highest(st, 0, sum(st) - st[0])[1]) for st in partitions(6) if len(st) > 1))
    # wrong law: the path of the closest pair in place of the path of the two largest
    def closest_path(st):
        cur, diffs = st, []
        while len(cur) > 1:
            i, j = rule_closest(cur)[0]
            diffs.append(cur[i] - cur[j])
            cur = norm(mv(cur, i, j))
        return diffs
    w.append(any(PHI[st] != prod(r(g) for g in closest_path(st)) for st in partitions(6) if len(st) > 1))
    # Lemma 4 the other way round
    w.append(any(not in_p(ssub(PHI[x], PHI[y]), 1) for x in partitions(7) for y in partitions(7) if majorizes(y, x)))
    # Lemma 5 with P_1 in place of P_2
    w.append(len(not_p1) > 0)
    # Lemma 6's X with the last sign wrong: (12) must fail at the states of Case 3d, and (13) must fail
    global TRAP, WRONG_X
    TRAP, WRONG_X = [], True
    n3d = 0
    for st in partitions(10):
        for i, j in combinations(range(len(st)), 2):
            if len(st) > 2 and classify(st, i, j) == "3d":
                n3d += 1
                check_case3(st, i, j, 0, gee(st, (i, j)), "3d")
    trapped = [m for m in TRAP if m.startswith("(12)")]
    TRAP, WRONG_X = None, False
    w.append(n3d > 0 and len(trapped) == n3d)
    w.append(all(lemma6_x(g, e, wrong=True) != lemma6_x(g, e, wrong=False) for g in range(0, 5) for e in range(g + 1, 8)))
    # (7) with r_(g+1) in place of r_(g-1)
    bad7 = False
    for st in partitions(8):
        for i, j in combinations(range(len(st)), 2):
            if len(st) > 2 and classify(st, i, j) == "3a":
                l1 = 0
                g = st[l1] - st[i]
                if gee(st, (i, j)) != smul(phi(mv(st, l1, i)), ssub(ONE, r(g + 1)), ssub(ONE, r(g))):
                    bad7 = True
    w.append(bad7)
    for idx, caught in enumerate(w):
        ok(caught, f"wrong variant {idx} of part D was not caught")
    ok(len(FAILS) == before, "part D")
    print(f"D: wrong variants caught: DP {b1 > 0}, {b2 > 0}, {b3 > 0}, {b4 > 0}; series {w}")

    print(f"checks: {CHECKS}, failures: {len(FAILS)}, time {time.time() - t0:.1f}s")
    if FAILS:
        print("FAILED")
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
