#!/usr/bin/env python3
"""Reviewer's own check of PROOF_CONSTRAINED.md (account D). Imports nothing from problems/. Exact arithmetic throughout.

 1. (1): mean and variance of a duel, from the equations for the first round of the walk (linear equations, Fractions).
 2. Lemma 1 from the rules: the game round by round as a Markov chain whose strategy looks at the winner and at the
    parity of the length of the last duel; mean and variance of T by linear equations; against the mixture of tree sums.
 3. Proposition 2, (3), (4): for every merging tree of every start with at most 11 units.
 4. Proposition 4 from the definition: least D over ALL merging trees (dynamic programming over multisets)
    against the existence of an equal split (all ways to put the numbers into m sets), for small (m, B).
 5. Section 4 step by step on random merging trees with big fortunes: the cases (a), (b), (c), the bounds (5), (6), (7),
    formula (8), (9), (10), the case R = R_0, also with q = 1, and the final inequalities for a range of S.
 6. deliberately wrong variants, which must fail.
 7. what the source says about the constrained game (its formulas for four players, its two statements on the best tree).
"""
import random
import sys
import time
from fractions import Fraction
from functools import lru_cache
from itertools import combinations

CHECKS = 0
FAILS = []


def ok(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        if len(FAILS) <= 20:
            print("FAIL:", msg)
    return cond


def solve(mat, rhs):
    """exact elimination with sparse rows; the matrices here are I - (part of a transition matrix), so the pivots are not 0"""
    n = len(mat)
    rows = [{c: v for c, v in enumerate(row) if v != 0} for row in mat]
    b = list(rhs)
    for col in range(n):
        if rows[col].get(col, 0) == 0:
            piv = next(q for q in range(col + 1, n) if rows[q].get(col, 0) != 0)
            rows[col], rows[piv] = rows[piv], rows[col]
            b[col], b[piv] = b[piv], b[col]
        pivot = rows[col][col]
        for q in range(col + 1, n):
            v = rows[q].get(col)
            if v:
                f = v / pivot
                rq = rows[q]
                del rq[col]
                for c, w in rows[col].items():
                    if c != col:
                        new = rq.get(c, 0) - f * w
                        if new == 0:
                            rq.pop(c, None)
                        else:
                            rq[c] = new
                b[q] -= f * b[col]
    out = [Fraction(0)] * n
    for q in range(n - 1, -1, -1):
        out[q] = (b[q] - sum(v * out[c] for c, v in rows[q].items() if c > q)) / rows[q][q]
    return out


# ------------------------------------------------------------------ 1. one duel
@lru_cache(maxsize=None)
def duel_moments(n):
    """mean and variance of the number of rounds from a against n - a, a = 0..n, by first-step equations"""
    size = n - 1
    if size == 0:
        return [Fraction(0)] * 2, [Fraction(0)] * 2
    mat = [[Fraction(0)] * size for _ in range(size)]
    for a in range(1, n):
        mat[a - 1][a - 1] = Fraction(1)
        for nb in (a - 1, a + 1):
            if 1 <= nb <= n - 1:
                mat[a - 1][nb - 1] -= Fraction(1, 2)
    mean = [Fraction(0)] + solve(mat, [Fraction(1)] * size) + [Fraction(0)]
    # E tau^2 = 1 + 2 avg(mean) + avg(second)
    rhs = [1 + mean[a - 1] + mean[a + 1] for a in range(1, n)]
    second = [Fraction(0)] + solve(mat, rhs) + [Fraction(0)]
    return mean, [second[a] - mean[a] ** 2 for a in range(n + 1)]


def u_formula(a, b):
    return Fraction(a * b * (a * a + b * b - 2), 3)


def test_duel():
    for n in range(2, 31):
        mean, var = duel_moments(n)
        for a in range(0, n + 1):
            b = n - a
            ok(mean[a] == a * b, f"mean of the duel {(a, b)}")
            ok(var[a] == u_formula(a, b), f"(1): variance of the duel {(a, b)}")
    # the law itself for small duels: E tau and Var tau from the distribution, truncated far out (exact rationals)
    for a, b in ((1, 1), (2, 1), (3, 2), (4, 1)):
        dist = {a: Fraction(1)}
        m1 = m2 = Fraction(0)
        for t in range(1, 400):
            new = {}
            for pos, pr in dist.items():
                for nb in (pos - 1, pos + 1):
                    if nb in (0, a + b):
                        m1 += pr / 2 * t
                        m2 += pr / 2 * t * t
                    else:
                        new[nb] = new.get(nb, 0) + pr / 2
            dist = new
        left = sum(dist.values())
        ok(left < Fraction(1, 10**15) and abs(m1 - a * b) < Fraction(1, 10**9) and abs(m2 - m1 * m1 - u_formula(a, b)) < Fraction(1, 10**6),
           f"law of the duel {(a, b)}")


# ------------------------------------------------------------------ 2. Lemma 1 from the rules
def norm(values):
    return tuple(sorted(values, reverse=True))


@lru_cache(maxsize=None)
def tree_sums(state):
    """all pairs (sum of U, sum of ab(a-b)^2) over the merging trees of the multiset"""
    if len(state) == 1:
        return frozenset({(Fraction(0), 0)})
    out = set()
    seen = set()
    for i, j in combinations(range(len(state)), 2):
        a, b = state[i], state[j]
        if (a, b) in seen:
            continue
        seen.add((a, b))
        rest = norm([v for q, v in enumerate(state) if q not in (i, j)] + [a + b])
        for us, cs in tree_sums(rest):
            out.add((us + u_formula(a, b), cs + a * b * (a - b) ** 2))
    return frozenset(out)


def chain_moments(start, first_pair, policy):
    """The game round by round. State: (fortunes by player, pair that duels, parity of the rounds of this duel).
    After a duel the policy names the next pair from (fortunes, winner, parity). Returns mean, variance of T and
    the chances of the outcomes (winner, parity) of the first duel."""
    start_state = (tuple(start), first_pair, 0, 0)  # the last entry numbers the duel
    index = {}
    order = []
    todo = [start_state]
    trans = {}
    outcome_of = {}
    while todo:
        s = todo.pop()
        if s in index:
            continue
        index[s] = len(order)
        order.append(s)
        fort, pair, par, num = s
        nxt = []
        for w, l in (pair, pair[::-1]):
            f = list(fort)
            f[w] += 1
            f[l] -= 1
            f = tuple(f)
            if f[l] > 0:
                nxt.append((f, pair, 1 - par, num))
            else:
                alive = [q for q in range(len(f)) if f[q] > 0]
                if len(alive) == 1:
                    nxt.append(None)
                else:
                    new_pair = policy(f, w, 1 - par)
                    assert f[new_pair[0]] > 0 and f[new_pair[1]] > 0
                    nxt.append((f, new_pair, 0, num + 1))
                if num == 0:
                    outcome_of[(s, len(nxt) - 1)] = (w, 1 - par)
        trans[s] = nxt
        todo.extend(t for t in nxt if t is not None)
    n = len(order)
    mat = [[Fraction(0)] * n for _ in range(n)]
    for s in order:
        mat[index[s]][index[s]] += 1
        for t in trans[s]:
            if t is not None:
                mat[index[s]][index[t]] -= Fraction(1, 2)
    mean = solve(mat, [Fraction(1)] * n)
    rhs = [1 + sum(mean[index[t]] for t in trans[s] if t is not None) for s in order]
    second = solve(mat, rhs)
    # chance of each outcome of the first duel: expected number of exits of that kind
    outcomes = {}
    for o in set(outcome_of.values()):
        rhs_o = [sum(Fraction(1, 2) for q, t in enumerate(trans[s]) if outcome_of.get((s, q)) == o) for s in order]
        # only the states of duel 0 can exit duel 0; solve on the whole chain but stop at the exit: use a chain cut after duel 0
        mat0 = [[Fraction(0)] * n for _ in range(n)]
        for s in order:
            mat0[index[s]][index[s]] += 1
            for t in trans[s]:
                if t is not None and s[3] == 0 and t[3] == 0:
                    mat0[index[s]][index[t]] -= Fraction(1, 2)
        outcomes[o] = solve(mat0, rhs_o)[0]
    return mean[0], second[0] - mean[0] ** 2, outcomes, n


def rest_sum(fort, pair):
    """tree sum of U when `pair` duels next and the last two then duel (three players alive)"""
    alive = [v for v in fort if v > 0]
    a, b = fort[pair[0]], fort[pair[1]]
    c = sum(alive) - a - b
    return u_formula(a, b) + u_formula(a + b, c)


def test_lemma1():
    cnt = 0
    for start in ((2, 2, 1, 1), (3, 1, 1, 1), (2, 1, 2, 1), (1, 2, 3, 1), (3, 2, 1, 1)):
        n = sum(start)
        mean_want = Fraction(n * n - sum(v * v for v in start), 2)
        sums = {us for us, _ in tree_sums(norm(start))}

        def alive(f):
            return [q for q in range(4) if f[q] > 0]

        policies = {
            "fixed: the two lowest numbers": lambda f, w, par: tuple(alive(f)[:2]),
            "winner against the smaller other": lambda f, w, par: (w, min((q for q in alive(f) if q != w), key=lambda q: (f[q], q))),
            "by parity of the length": lambda f, w, par: (w, [q for q in alive(f) if q != w][par]) if len(alive(f)) == 3 else tuple(alive(f)),
            "by winner and parity": lambda f, w, par: (tuple(q for q in alive(f) if q != w) if (par + w) % 2 else (w, [q for q in alive(f) if q != w][0]))
            if len(alive(f)) == 3 else tuple(alive(f)),
        }
        for first in ((0, 1), (0, 3), (2, 3)):
            for name, pol in policies.items():
                mean, var, outcomes, size = chain_moments(start, first, pol)
                ok(mean == mean_want, f"Lemma 1, mean at {start}, first {first}, {name}")
                ok(sum(outcomes.values()) == 1, f"outcomes of the first duel at {start}")
                a, b = start[first[0]], start[first[1]]
                want = u_formula(a, b)
                for (w, par), chance in outcomes.items():
                    f = list(start)
                    f[w] = a + b
                    f[first[0] + first[1] - w] = 0
                    f = tuple(f)
                    want += chance * rest_sum(f, pol(f, w, par))
                ok(var == want, f"Lemma 1, variance at {start}, first {first}, {name}: {var} against {want}")
                ok(min(sums) <= var <= max(sums), f"Lemma 1, between the tree sums at {start}")
                cnt += 1
    return cnt


# ------------------------------------------------------------------ 3. Proposition 2
def partitions(n, largest=None):
    if largest is None:
        largest = n
    if n == 0:
        yield ()
        return
    for first in range(min(n, largest), 0, -1):
        for rest in partitions(n - first, first):
            yield (first,) + rest


def test_identity():
    trees = 0
    for a in range(1, 41):
        for b in range(1, 41):
            e = (a + b) ** 4 - a**4 - b**4
            ok(e == 4 * a * b * (a * a + b * b) + 6 * a * a * b * b, f"e(a,b) at {(a, b)}")
            ok(3 * a * b * (a - b) ** 2 == 7 * a * b * (a * a + b * b) - e, f"(3) at {(a, b)}")
            ok(4 * a * b * (a - b) ** 2 <= e, f"(4) at {(a, b)}")
    for n in range(2, 12):
        for st in partitions(n):
            if len(st) == 1:
                continue
            c = Fraction(n**4 - sum(v**4 for v in st), 21) - Fraction(n * n - sum(v * v for v in st), 3)
            sums = tree_sums(st)
            for us, cs in sums:
                ok(us == c + Fraction(cs, 7), f"Proposition 2 at {st}")
                ok(4 * cs <= n**4, f"D <= B^4/4 at {st}")
                trees += 1
            ok(min(us for us, _ in sums) == c + Fraction(min(cs for _, cs in sums), 7), f"least variance and least D at {st}")
            # equality Var = c(x) exactly if all duels are between equals: possible iff some tree has D = 0
            ok((min(cs for _, cs in sums) == 0) == any(us == c for us, _ in sums), f"equality case at {st}")
    return trees


# ------------------------------------------------------------------ 4. Proposition 4 from the definition
_COST = {}


def least_d(state):
    """least sum of ab(a-b)^2 over all merging trees of the multiset (sorted tuple)"""
    if len(state) == 1:
        return 0
    got = _COST.get(state)
    if got is not None:
        return got
    best = None
    seen = set()
    for i in range(len(state)):
        for j in range(i + 1, len(state)):
            a, b = state[i], state[j]
            if (a, b) in seen:
                continue
            seen.add((a, b))
            rest = norm(state[:i] + state[i + 1:j] + state[j + 1:] + (a + b,))
            val = a * b * (a - b) ** 2 + least_d(rest)
            if best is None or val < best:
                best = val
    _COST[state] = best
    return best


def can_split(numbers, m, b):
    """can the numbers be put into m sets of sum b? plain search over all assignments (with symmetry cut)"""
    numbers = sorted(numbers, reverse=True)

    def go(q, bins):
        if q == len(numbers):
            return all(v == b for v in bins)
        tried = set()
        for s in range(m):
            if bins[s] + numbers[q] <= b and bins[s] not in tried:
                tried.add(bins[s])
                bins[s] += numbers[q]
                if go(q + 1, bins):
                    bins[s] -= numbers[q]
                    return True
                bins[s] -= numbers[q]
        return False

    return go(0, [0] * m)


def test_reduction(cases, theta_variant=None, h_variant=None, expect_all=True):
    agree = disagree = 0
    for m, b in cases:
        s = m * b
        big = 10 * s**4 if h_variant is None else h_variant(s)
        theta4 = 4 * m * big * b * (big - b) ** 2 + m * b**4  # four times Theta
        if theta_variant is not None:
            theta4 = theta_variant(m, b, big)
        for small in partitions(s):
            _COST.clear() if len(_COST) > 400000 else None
            d = least_d(norm((big,) * m + small))
            split = can_split(small, m, b)
            if (4 * d <= theta4) == split:
                agree += 1
            else:
                disagree += 1
                if expect_all:
                    ok(False, f"Proposition 4 at m={m}, B={b}, list {small}: 4D={4 * d}, 4Theta={theta4}, split={split}")
    if expect_all:
        ok(disagree == 0, "Proposition 4")
    return agree, disagree


# ------------------------------------------------------------------ 5. section 4 on random trees
class Node:
    __slots__ = ("h", "a", "kids")

    def __init__(self, h, a, kids=None):
        self.h, self.a, self.kids = h, a, kids


def join(x, y):
    return Node(x.h + y.h, x.a + y.a, (x, y))


def duels_of(node, out):
    if node.kids:
        for kid in node.kids:
            duels_of(kid, out)
        out.append(node.kids)
    return out


def analyse(root, m, b, big, rnd_label=""):
    """D of the tree, its case, and the bounds of section 4. Returns (case, D - Theta as a Fraction)."""
    s = m * b
    amount = lambda nd: nd.h * big + nd.a
    duels = duels_of(root, [])
    d = sum(amount(x) * amount(y) * (amount(x) - amount(y)) ** 2 for x, y in duels)
    theta = Fraction(4 * m * big * b * (big - b) ** 2 + m * b**4, 4)
    ok(theta <= s * big**3 + Fraction(s**4, 4), "(5)")
    ok(theta == big**3 * s + big**2 * (-2 * m * b * b) + m * b**3 * big + Fraction(m * b**4, 4), "Theta written with R_0")
    case_a = [(x, y) for x, y in duels if x.h >= 1 and y.h >= 1 and x.h != y.h]
    if case_a:
        ok(d >= 2 * big**2 * (big - s) ** 2 >= 2 * big**4 - 4 * s * big**3 > theta, f"case (a) bound {rnd_label}")
        return "a", d - theta
    joins = [(x, y) if x.h == 0 else (y, x) for x, y in duels if (x.h == 0) != (y.h == 0)]  # (small part, part with big)
    ok(sum(x.a for x, _ in joins) == s, f"the small parts that join add up to S {rnd_label}")
    for x, y in duels:
        if x.h >= 1 and y.h >= 1:
            ok(x.h == y.h and x.h & (x.h - 1) == 0, f"equal powers of two {rnd_label}")
    if any(y.h >= 2 for _, y in joins):
        for x, y in joins:
            cost = amount(x) * amount(y) * (amount(x) - amount(y)) ** 2
            ok(cost >= y.h * big * x.a * (y.h * big - s) ** 2, f"case (b), one duel {rnd_label}")
        low = (s - 1) * big * (big - s) ** 2 + 2 * big * (2 * big - s) ** 2
        ok(d >= low >= (s + 7) * big**3 - 2 * (s - 1) * s * big**2 - 8 * s * big**2 > theta, f"case (b) bound {rnd_label}")
        return "b", d - theta
    # case (c)
    q = m.bit_length() - 1
    first = 0
    cubes = 0
    sigma = 0  # sum over j of sum_{i<i'} b_i b_i'
    for x, y in joins:
        ok(y.h == 1, "case (c)")
        bb, aa = x.a, y.a
        cost = amount(x) * amount(y) * (amount(x) - amount(y)) ** 2
        exact = big**3 * bb + big**2 * (3 * aa * bb - 2 * bb * bb) + big * bb * (aa - bb) * (3 * aa - bb) + bb * aa * (aa - bb) ** 2
        ok(cost == exact, f"(6), the expansion {rnd_label}")
        ok(3 * cost >= 3 * big**3 * bb + 3 * big**2 * (3 * aa * bb - 2 * bb * bb) - big * bb**3, f"(6), the bound {rnd_label}")
        first += 3 * aa * bb - 2 * bb * bb
        cubes += bb**3
        sigma += aa * bb
    ok(cubes <= s**3, "sum of the cubes")
    second = 0
    level = {}
    for x, y in duels:
        if x.h >= 1 and y.h >= 1:
            ok(amount(x) * amount(y) * (amount(x) - amount(y)) ** 2 >= x.h**2 * big**2 * (x.a - y.a) ** 2, "duel of two parts with big fortunes")
            second += x.h**2 * (x.a - y.a) ** 2
            i = x.h.bit_length() - 1
            level[i] = level.get(i, 0) + x.a**2 + y.a**2
    level[q] = s * s
    r = first + second
    ok(3 * d >= 3 * big**3 * s + 3 * big**2 * r - big * s**3, f"(7) {rnd_label}")
    ok(second == sum(4**i * (2 * level[i] - level[i + 1]) for i in range(q)), "second part of R by levels")
    ok(r == 7 * sigma + sum(7 * 4 ** (i - 1) * level[i] for i in range(1, q)) - 4 ** (q - 1) * s * s, f"(8) {rnd_label}")
    r0 = -2 * m * b * b
    ok(all(level[i] * 2 ** (q - i) >= s * s for i in range(1, q)) and r >= r0, f"R >= R_0 {rnd_label}")
    if r > r0:
        ok(d - theta >= big**2 - Fraction(big * s**3, 3) - m * b**3 * big - Fraction(m * b**4, 4) > 0, f"case R > R_0 {rnd_label}")
        return "c, R > R_0", d - theta
    # R = R_0: at most one part joins each big fortune, every part with h = 2 has the small sum 2B
    per_big = {}
    for x, y in joins:
        per_big[id(y)] = per_big.get(id(y), 0) + 1
    ok(sigma == 0, "R = R_0: at most one small part for each big fortune")
    low = 0
    ds = []
    for x, y in duels:
        if x.h == 1 and y.h == 1:
            ok(x.a + y.a == 2 * b, "R = R_0: a pair has the small sum 2B")
            dd = x.a - b
            ds.append(dd)
            three = big * (b + dd) * (big - b - dd) ** 2 + big * (b - dd) * (big - b + dd) ** 2 + (big + b + dd) * (big + b - dd) * (2 * dd) ** 2
            ok(three == 2 * big * b * (big - b) ** 2 + 14 * big * b * dd * dd + 4 * dd * dd * (b * b - dd * dd), "(10)")
            low += 2 * big * b * (big - b) ** 2 + 14 * big * b * dd * dd
    ok(d >= low, "R = R_0: the exact costs of the pairs")
    if any(ds):
        ok(d >= m * big * b * (big - b) ** 2 + 14 * big * b > theta, f"case R = R_0 with some d != 0 {rnd_label}")
        return "c, R = R_0, d != 0", d - theta
    return "c, R = R_0, all d = 0", d - theta


def random_merge(nodes, rnd):
    nodes = list(nodes)
    while len(nodes) > 1:
        i, j = sorted(rnd.sample(range(len(nodes)), 2))
        y = nodes.pop(j)
        x = nodes.pop(i)
        nodes.append(join(x, y))
    return nodes[0]


def random_composition(total, parts, rnd, positive=False):
    if positive:
        cuts = sorted(rnd.sample(range(1, total), parts - 1))
        return [b - a for a, b in zip([0] + cuts, cuts + [total])]
    cuts = sorted(rnd.randint(0, total) for _ in range(parts - 1))
    return [b - a for a, b in zip([0] + cuts, cuts + [total])]


def small_parts(amount, rnd):
    """a random list of positive integers with this sum, merged in a random way into parts (each a Node with h = 0)"""
    if amount == 0:
        return []
    k = rnd.randint(1, min(amount, 4))
    sums = random_composition(amount, k, rnd, positive=True) if k > 1 else [amount]
    parts = []
    for v in sums:
        pieces = random_composition(v, rnd.randint(1, min(v, 3)), rnd, positive=True) if v > 1 and rnd.random() < 0.6 else [v]
        if len(pieces) == 1:
            parts.append(Node(0, v))
        else:
            parts.append(random_merge([Node(0, w) for w in pieces], rnd))
    return parts


def build_tree(m, b, rnd, kind):
    """kind: 'c' all small parts join single big fortunes; 'b' one part joins later; 'a' unbalanced; 'tight' R = R_0"""
    s = m * b
    big_nodes = [Node(1, 0) for _ in range(m)]
    if kind == "tight":
        per_big = []
        for _ in range(m // 2):
            dd = rnd.randint(-b, b)
            per_big += [b + dd, b - dd]
        tops = []
        for nd, amt in zip(big_nodes, per_big):
            if amt:
                pieces = random_composition(amt, rnd.randint(1, min(amt, 3)), rnd, positive=True) if amt > 1 else [amt]
                part = random_merge([Node(0, w) for w in pieces], rnd) if len(pieces) > 1 else Node(0, amt)
                nd = join(nd, part)
            tops.append(nd)
        level = [join(tops[2 * i], tops[2 * i + 1]) for i in range(m // 2)]  # the pairs as they were made
        while len(level) > 1:
            rnd.shuffle(level)
            level = [join(level[2 * i], level[2 * i + 1]) for i in range(len(level) // 2)]
        return level[0]
    per_big = random_composition(s, m, rnd)
    late = None
    if kind == "b":
        take = rnd.randint(1, s)
        per_big = random_composition(s - take, m, rnd)
        late = random_merge(small_parts(take, rnd), rnd)
    tops = []
    for nd, amt in zip(big_nodes, per_big):
        for part in small_parts(amt, rnd):
            nd = join(nd, part)
        tops.append(nd)
    if kind == "a":
        root = random_merge(tops, rnd)
        return root
    level = tops
    rnd.shuffle(level)
    joined_late = late is None
    while len(level) > 1:
        level = [join(level[2 * i], level[2 * i + 1]) for i in range(len(level) // 2)]
        if not joined_late and (len(level) == 1 or rnd.random() < 0.5):
            k = rnd.randrange(len(level))
            level[k] = join(level[k], late)
            joined_late = True
        rnd.shuffle(level)
    return level[0]


def leaves_by_big(root):
    """the multiset of given small numbers (leaves with h = 0)"""
    out = []
    stack = [root]
    while stack:
        nd = stack.pop()
        if nd.kids:
            stack.extend(nd.kids)
        elif nd.h == 0:
            out.append(nd.a)
    return out


def test_section4():
    rnd = random.Random(2027)
    seen = {}
    for trial in range(6000):
        m = rnd.choice((2, 2, 4, 4, 8, 16))
        b = rnd.randint(1, 9 if m <= 4 else 4)
        s = m * b
        big = 10 * s**4
        kind = rnd.choice(("a", "b", "c", "c", "tight", "tight"))
        root = build_tree(m, b, rnd, kind)
        ok(root.h == m and root.a == s, "the tree has all fortunes")
        case, margin = analyse(root, m, b, big, f"(m={m}, B={b}, {kind})")
        seen[case] = seen.get(case, 0) + 1
        small = leaves_by_big(root)
        if case == "c, R = R_0, all d = 0":
            ok(margin <= 0, "a tree from an equal split has D <= Theta")
            ok(can_split(small, m, b), "all d = 0 gives an equal split")
        else:
            ok(margin > 0, f"D > Theta in case {case} (m={m}, B={b})")
    # the final inequalities for a range of S (H = 10 S^4)
    for s in range(2, 400):
        big = 10 * s**4
        ok(2 * big**4 - 4 * s * big**3 > s * big**3 + Fraction(s**4, 4), f"(a) at S={s}")
        ok(7 * big**3 > (2 * s * s + 6 * s) * big**2 + Fraction(s**4, 4), f"(b) at S={s}")
        ok(big * (big - Fraction(s**3, 3) - s**3 - 1) > 0 and s**4 < big and s**3 < 56 * big, f"(c) at S={s}")
    for q in range(1, 9):
        m = 2**q
        for s in (m, 3 * m, 10 * m):
            r0 = sum(Fraction(7 * 4 ** (i - 1) * s * s, 2 ** (q - i)) for i in range(1, q)) - 4 ** (q - 1) * s * s
            ok(r0 == Fraction(s * s * (m**3 - 8), 4 * m) - Fraction(m * m * s * s, 4) == Fraction(-2 * s * s, m) == -2 * m * (s // m) ** 2, f"(9) at q={q}, S={s}")
    return seen


# ------------------------------------------------------------------ 7. against formulas of the source (section 8 and 9 of Grigorescu and Yao)
def test_source():
    def uu(a, b):  # the variance of a duel from the first-step equations, not from the formula
        return duel_moments(a + b)[1][a]

    cnt = 0
    ok(uu(1, 2) + uu(3, 2) == 24 and uu(2, 3) == 22, "the example (1, 2, 2) of the source: 24 and 22")
    rnd = random.Random(8)
    for _ in range(300):
        e1, e2, e3, e4 = (rnd.randint(1, 7) for _ in range(4))
        v1 = uu(e3, e4) + uu(e1, e2) + uu(e1 + e2, e3 + e4)
        v2 = uu(e2, e3) + uu(e1, e4) + uu(e1 + e4, e2 + e3)
        v3 = uu(e2, e4) + uu(e1, e3) + uu(e1 + e3, e2 + e4)
        ok(v1 - v2 == (e1 - e3) * (e2 - e4) * (e1 * e3 + e2 * e4), f"source, V(S1) - V(S2) at {(e1, e2, e3, e4)}")
        ok(v1 - v3 == (e1 - e4) * (e2 - e3) * (e1 * e4 + e2 * e3), f"source, V(S1) - V(S3) at {(e1, e2, e3, e4)}")
        cnt += 2
    # K = 3: the two smallest first is best (source, section 9)
    for a in range(1, 11):
        for b in range(1, a + 1):
            for c in range(1, b + 1):
                best = min(us for us, _ in tree_sums((a, b, c)))
                ok(best == uu(b, c) + uu(b + c, a), f"source, K = 3 at {(a, b, c)}")
                cnt += 1
    # K = 4 with e1 >= e2 > e3 >= e4 and e3 + e4 >= e1: S2 is best
    for e1 in range(1, 8):
        for e2 in range(1, e1 + 1):
            for e3 in range(1, e2):
                for e4 in range(1, e3 + 1):
                    if e3 + e4 >= e1:
                        best = min(us for us, _ in tree_sums((e1, e2, e3, e4)))
                        ok(best == uu(e2, e3) + uu(e1, e4) + uu(e1 + e4, e2 + e3), f"source, S2 is best at {(e1, e2, e3, e4)}")
                        cnt += 1
    return cnt


def main():
    t0 = time.time()
    test_duel()
    print(f"1. (1): mean and variance of every duel with at most 30 units, from the first-step equations  [{time.time() - t0:.1f}s]")
    c = test_lemma1()
    print(f"2. Lemma 1 from the game round by round: {c} strategies (fixed, by winner, by parity of the length)  [{time.time() - t0:.1f}s]")
    c = test_identity()
    print(f"3. Proposition 2, (3), (4): {c} (start, tree value) pairs, all starts with at most 11 units  [{time.time() - t0:.1f}s]")
    cases = [(2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (4, 1), (4, 2), (4, 3), (8, 1)]
    agree, _ = test_reduction(cases)
    print(f"4. Proposition 4, least D over all merging trees against equal split: {agree} lists, (m, B) in {cases}  [{time.time() - t0:.1f}s]")
    seen = test_section4()
    print(f"5. section 4 on random trees, cases seen: {dict(sorted(seen.items()))}  [{time.time() - t0:.1f}s]")
    c = test_source()
    print(f"7. formulas and examples of the source on the constrained game (section 8 and 9): {c} cases  [{time.time() - t0:.1f}s]")
    # 6. wrong variants
    small_cases = [(2, 2), (2, 3), (2, 4), (4, 2)]
    _, d1 = test_reduction(small_cases, theta_variant=lambda m, b, big: 4 * m * big * b * (big - b) ** 2, expect_all=False)
    _, d2 = test_reduction(small_cases, theta_variant=lambda m, b, big: 4 * m * big * b * (big - b) ** 2 + m * b**4 + 4 * 14 * big * b, expect_all=False)
    _, d3 = test_reduction(small_cases, theta_variant=lambda m, b, big: 4 * (m - 1) * big * b * (big - b) ** 2 + m * b**4, expect_all=False)
    ok(d1 > 0, "wrong variant: Theta without mB^4/4 should fail")
    ok(d2 > 0, "wrong variant: Theta + 14HB should fail")
    ok(d3 > 0, "wrong variant: Theta with m - 1 should fail")
    ok(any(duel_moments(n)[1][a] != Fraction(a * (n - a) * (a * a + (n - a) ** 2 - 1), 3) for n in range(2, 8) for a in range(1, n)), "wrong U should fail")
    bad = 0
    for st in partitions(7):
        if len(st) > 1:
            c = Fraction(7**4 - sum(v**4 for v in st), 21) - Fraction(49 - sum(v * v for v in st), 3)
            bad += sum(1 for us, cs in tree_sums(st) if us != c + Fraction(cs, 6))
    ok(bad > 0, "wrong variant: one sixth in place of one seventh should fail")
    print(f"6. wrong variants caught: Theta without mB^4/4: {d1} lists, Theta + 14HB: {d2}, m - 1: {d3}, one sixth: {bad}  [{time.time() - t0:.1f}s]")
    print(f"checks: {CHECKS}, failures: {len(FAILS)}, time {time.time() - t0:.1f}s")
    if FAILS:
        print("FAILED")
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
