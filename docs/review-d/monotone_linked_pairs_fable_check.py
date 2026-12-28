"""Independent check of problems/monotone_linked_pairs (review program, imports nothing from the repository).

Everything is computed from the definitions of STATEMENT.md:
  * a point set in general position is a permutation p (point i is (i, p[i]));
  * a k-linked pair is a pair of ends of a monotone sequence of k + 1 points;
  * sets with equal coordinates are subsets of a small grid, with the weak definition.
All arithmetic is on Python integers.  Random parts use fixed seeds.

Sections
  A  the definition (table against plain listing), t(n, k) against the example of the source
  B  f(n, k) = t(n, k), Conjecture 2 and Theorem 1 by exhaustion; sets with equal coordinates
  C  every step of PROOF.md section 3 on all small permutations and on random larger ones
  D  Lemma A on abstract patterns (exhaustive for a = b = 1, random above)
  E  controls: wrong variants that must be noticed
"""

from __future__ import annotations

import random
import sys
import time
from collections import defaultdict
from itertools import combinations, permutations, product

COUNT: dict[str, list[int]] = defaultdict(lambda: [0, 0])
FIRST: dict[str, str] = {}
CONTROL: dict[str, int] = defaultdict(int)
NOTE: dict[str, int] = defaultdict(int)


def ck(label: str, cond: bool, detail: object = None) -> bool:
    c = COUNT[label]
    c[0] += 1
    if not cond:
        c[1] += 1
        if label not in FIRST:
            FIRST[label] = repr(detail)
    return cond


def t_formula(n: int, k: int) -> int:
    """t(n, k) exactly as in STATEMENT.md."""
    if n <= k * k:
        return 0
    return sum(((n + i - 1) // k - k + 1) * ((n + i - 1) // k - k) // 2 for i in range(1, k + 1))


def tables(p):
    """up[i][j] / dn[i][j]: number of points of a longest rising / falling sequence from i to j (0 if none)."""
    n = len(p)
    up = [[0] * n for _ in range(n)]
    dn = [[0] * n for _ in range(n)]
    for i in range(n):
        ui, di = up[i], dn[i]
        ui[i] = di[i] = 1
        for j in range(i + 1, n):
            bu = bd = 0
            pj = p[j]
            for m in range(i, j):
                if p[m] < pj:
                    if ui[m] > bu:
                        bu = ui[m]
                elif di[m] > bd:
                    bd = di[m]
            ui[j] = bu + 1 if bu else 0
            di[j] = bd + 1 if bd else 0
    return up, dn


def pairs_by_listing(p, k):
    """Linked pairs straight from the definition: all (k+1)-subsets."""
    found = set()
    for spots in combinations(range(len(p)), k + 1):
        h = [p[i] for i in spots]
        if all(h[i] < h[i + 1] for i in range(k)) or all(h[i] > h[i + 1] for i in range(k)):
            found.add((spots[0], spots[-1]))
    return found


def pairs_by_table(p, k, tab=None):
    up, dn = tab or tables(p)
    n = len(p)
    return {(i, j) for i in range(n) for j in range(i + 1, n) if up[i][j] > k or dn[i][j] > k}


def example(n, k):
    """The point set of the source, section 2: k falling runs of sizes n_1..n_k, each right-above the one before."""
    sizes = [(n + i - 1) // k for i in range(1, k + 1)]
    assert sum(sizes) == n
    out, base = [], 0
    for s in sizes:
        out += [base + s - 1 - j for j in range(s)]
        base += s
    return tuple(out)


# --------------------------------------------------------------------------------------------- section 3 objects


def side(p, up, dn, k, rng, cap, deep=True):
    """Rising side of section 3 for permutation p: inc, Y, level sequences, beta, greedy rho and all possible rows.

    Used on the reflected permutation for the falling side.  Checks the statements of 'The greedy choice',
    Fact 1, Fact 2 and the neighbouring-row conditions in this frame.
    """
    n, K = len(p), k + 1
    inc = [max(up[i][x] for i in range(x + 1)) for x in range(n)]
    ck("3 greedy: points with equal inc fall from left to right",
       all(p[u] > p[v] for u in range(n) for v in range(u + 1, n) if inc[u] == inc[v]), p)
    lev = {j: [z for z in range(n) if inc[z] == j] for j in range(1, k + 1)}

    memo: dict[int, list[tuple[int, ...]]] = {}

    def level_seqs(x):
        if x in memo:
            return memo[x]
        res = []

        def rec(cur, j, acc):
            if j == 0:
                res.append(tuple(reversed(acc)))
                return
            for z in lev[j]:
                if z < cur and p[z] < p[cur]:
                    acc.append(z)
                    rec(z, j - 1, acc)
                    acc.pop()

        rec(x, k, [])
        memo[x] = res
        return res

    big = [x for x in range(n) if inc[x] >= K]
    Y = [x for x in big if up[0][x] < K and dn[0][x] < K]
    ck("3 greedy: every x with inc >= k+1 has a level sequence", all(level_seqs(x) for x in big), p)
    beta = {x: max(e[0] for e in level_seqs(x)) for x in big if level_seqs(x)}
    ck("3 greedy: beta(x) is not o for x in Y", all(beta[x] != 0 for x in Y), p)

    rho, rows, ys = [], [], []
    cand = list(Y)
    while cand and len(rho) <= n:
        m = min(beta[x] for x in cand)
        chosen = [x for x in cand if beta[x] == m]
        rho.append(m)
        ys.append(chosen)
        rows.append([e + (x,) for x in chosen for e in level_seqs(x) if e[0] == m])
        ck("3 greedy: rho_i is inc-linked to y_i", all(up[m][x] >= K for x in chosen), p)
        cand = [x for x in cand if up[m][x] < K]
    ck("3 greedy: the rho go right and down, inc = 1",
       all(rho[i] < rho[i + 1] and p[rho[i]] > p[rho[i + 1]] for i in range(len(rho) - 1)) and all(inc[r] == 1 for r in rho), p)
    if rho:
        ck("3 greedy: rho_1 is right-below o", rho[0] > 0 and p[rho[0]] < p[0], p)
    ck("3 Fact 2: at most k-1 points rho (or gamma)", len(rho) <= k - 1, (p, k, rho))

    def rbp(u, v):
        return u > v and p[u] < p[v]

    def some(lst):
        return lst if len(lst) <= cap else rng.sample(lst, cap)

    if deep:
        # Fact 1, for every row choice, every x with inc >= k+1 (the proof states it for x in Y), every level sequence
        for i, r in enumerate(rho):
            for row in some(rows[i]):
                for x in big:
                    for e in some(level_seqs(x)):
                        if not (e[0] > r and p[e[0]] < p[r]):
                            continue
                        concl = (all(rbp(e[j], row[j]) for j in range(k)) and all(rbp(e[j + 1], row[j]) for j in range(k - 1))
                                 and rbp(x, row[k - 1]))
                        if up[r][x] >= K:
                            if not concl:
                                CONTROL["Fact 1 without 'x not inc-linked to rho_i' fails (expected > 0)"] += 1
                            continue
                        if x in Y:
                            NOTE[f"coverage k = {k}: Fact 1 with x in Y, triples (row, x, level sequence) tested"] += 1
                        ck("3 Fact 1 (x in Y)" if x in Y else "3 Fact 1 (x with inc >= k+1, linked to o; beyond the statement)",
                           concl, (p, k, i, row, x, e))
        # neighbouring rows: (1) and (3) of Lemma A
        for i in range(len(rho) - 1):
            for row in some(rows[i]):
                for row2 in some(rows[i + 1]):
                    ck("3 rows: (1) for neighbouring rows",
                       all(rbp(row2[j], row[j]) for j in range(k)) and all(rbp(row2[j + 1], row[j]) for j in range(k - 1)), (p, k, row, row2))
                    ck("3 rows: (3) for neighbouring rows", up[rho[i]][row2[k]] < K, (p, k, row, row2))
        if rho:
            for row in rows[0]:
                ck("3 rows: c_1^1, c_1^2 right-below o and (3) from o",
                   rbp(row[0], 0) and rbp(row[1], 0) and up[0][row[k]] < K and dn[0][row[k]] < K, (p, k, row))
        # the step "beta(y) is rho_a or to its right, so by Fact 1 y is right-below c_(a-1)^k"
        for a in range(1, k + 1):
            if a - 1 > len(rho):
                break
            for y in Y:
                if any(up[rho[i]][y] >= K for i in range(a - 1)):
                    continue
                if not ck("3 R_t: y in Y inc-linked to none of rho_1..rho_(a-1) => rho_a exists", len(rho) >= a, (p, k, a, y)):
                    continue
                ck("3 R_t: beta(y) is rho_a or to its right", beta[y] >= rho[a - 1], (p, k, a, y))
                if a >= 2:
                    for row in some(rows[a - 2]):
                        ck("3 R_t: y is right-below c_(a-1)^k", rbp(y, row[k - 1]), (p, k, a, y, row))
    return {"inc": inc, "Y": Y, "rho": rho, "rows": rows, "beta": beta}


def fall_seqs(p, dn, g, x, K, cap, rng):
    """Falling sequences of K points from g to x (all, or at most cap of them in random order)."""
    out = []

    def rec(cur, acc):
        if len(out) >= cap:
            return
        need = K - len(acc)
        if need == 0:
            if cur == x:
                out.append(tuple(acc))
            return
        nxt = [z for z in range(cur + 1, x + 1) if p[z] < p[cur] and dn[z][x] >= need]
        if len(nxt) > 1:
            rng.shuffle(nxt)
        for z in nxt:
            acc.append(z)
            rec(z, acc)
            acc.pop()

    rec(g, [g])
    return out


def combos(lists, cap, rng):
    total = 1
    for l in lists:
        total *= len(l)
    if total <= cap:
        return list(product(*lists))
    NOTE["row combinations sampled instead of all"] += 1
    return [tuple(rng.choice(l) for l in lists) for _ in range(cap)]


def check_perm(p, k, rng, cap=30, deep=True):
    """All statements of PROOF.md sections 1 and 3 for one permutation and one k."""
    n, K = len(p), k + 1
    up, dn = tables(p)

    def lk(a, b):
        if a > b:
            a, b = b, a
        return a != b and (up[a][b] >= K or dn[a][b] >= K)

    def incl(a, b):
        return a < b and up[a][b] >= K

    def decl(a, b):
        return a < b and dn[a][b] >= K

    def rb(u, v):
        return u > v and p[u] < p[v]

    def ra(u, v):
        return u > v and p[u] > p[v]

    inc = [max(up[i][x] for i in range(x + 1)) for x in range(n)]
    dec = [max(dn[i][x] for i in range(x + 1)) for x in range(n)]
    left = [[a for a in range(x) if lk(a, x)] for x in range(n)]
    ends = [x for x in range(n) if left[x]]
    # ---- section 1
    ck("1: x is a right end iff inc >= k+1 or dec >= k+1", all(bool(left[x]) == (inc[x] >= K or dec[x] >= K) for x in range(n)), (p, k))
    ck("1: the pairs (inc, dec) are different", len({(inc[x], dec[x]) for x in range(n)}) == n, (p, k))
    ck("1: at most k^2 points are no right ends", n - len(ends) <= k * k, (p, k))
    rdeg = [sum(1 for x in range(v + 1, n) if lk(v, x)) for v in range(n)]
    D = max(rdeg)
    ck("Corollary 2: n <= k^2 + k * (largest number of partners on the right)", n <= k * k + k * D, (p, k))
    npairs = sum(len(l) for l in left)
    ck("Conjecture 1, lower bound: pairs >= t(n, k)", npairs >= t_formula(n, k), (p, k))
    if (n - 1) % k == 0 and (n - 1) // k >= k:
        ck("Conjecture 2 with partners on the right", D >= (n - 1) // k - k + 1, (p, k))
    if k == 1:
        ck("Theorem 1, k = 1: R = {o}", all(lk(0, x) for x in range(1, n)), p)
        return
    # ---- section 3
    q = tuple(n - 1 - v for v in p)
    A = side(p, up, dn, k, rng, cap, deep)
    B = side(q, dn, up, k, rng, cap, deep)
    rho, gamma, rowsC, rowsD = A["rho"], B["rho"], A["rows"], B["rows"]
    if rho and gamma:
        NOTE[f"coverage k = {k}: sets with at least one rho and one gamma"] += 1
    if len(rho) == k - 1 or len(gamma) == k - 1:
        NOTE[f"coverage k = {k}: sets with k-1 points rho or k-1 points gamma"] += 1

    def R(t):
        return [0] + rho[:t] + gamma[: max(0, k - 1 - t)]

    def uncovered(x, Rt):
        return not any(r < x and lk(r, x) for r in Rt)

    ck("3: |R_t| <= k", all(len(set(R(t))) <= k for t in range(k)), (p, k))
    works = [all(not uncovered(x, R(t)) for x in ends) for t in range(k)]
    ck("Theorem 1: some R_t is linked from the left to every right end", any(works), (p, k, rho, gamma))
    if not works[0]:
        CONTROL[f"k = {k}: sets where R_0 (o and the gamma only) misses a right end (expected > 0)"] += 1
    if not works[k - 1]:
        CONTROL[f"k = {k}: sets where R_(k-1) (o and the rho only) misses a right end (expected > 0)"] += 1
    if not works[0] and not works[k - 1]:
        CONTROL[f"k = {k}: sets where only a mixed R_t works (RESULT.md, dead end; possible for k >= 3 only)"] += 1
    if k >= 3 and ends:
        short = [0] + rho[: k - 2] + gamma[: k - 2]
        if not any(all(not uncovered(x, [0] + rho[:t] + gamma[: max(0, k - 2 - t)]) for x in ends) for t in range(k - 1)):
            CONTROL[f"k = {k}: sets where the sets R_t made with k-2 greedy points all miss a right end (expected > 0)"] += 1
    badI = [[x for x in ends if inc[x] >= K and uncovered(x, R(t))] for t in range(k)]
    badD = [[x for x in ends if dec[x] >= K and uncovered(x, R(t))] for t in range(k)]
    ck("3 R_t: no type I point is missed by R_(k-1)", not badI[k - 1], (p, k))
    ck("3 R_t: no type D point is missed by R_0", not badD[0], (p, k))
    for t in range(1, k):
        ck("3 cases: never (type I point missed by R_(t-1)) together with (type D point missed by R_t)",
           not (badI[t - 1] and badD[t]), (p, k, t, badI[t - 1], badD[t]))
    if not deep:
        return
    # ---- Lemma A with the greedy rows (case 1 and case 2a, and Fact 2), for every point y that has the position asked for
    for na in range(0, k):
        nb = k - 1 - na
        if na > len(rho) or nb > len(gamma):
            continue
        for combo in combos(rowsC[:na] + rowsD[:nb], cap, rng):
            ca = combo[na - 1] if na else None
            db = combo[-1] if nb else None
            for y in range(1, n):
                if na and not rb(y, ca[k - 1]):
                    continue
                if nb and not ra(y, db[k - 1]):
                    continue
                if na and nb:
                    NOTE[f"coverage k = {k}: Lemma A with greedy rows of both kinds (a-1 >= 1, b >= 1), points y tested"] += 1
                ck("3 cases 1, 2a: Lemma A with greedy rows c_1..c_(a-1), d_1..d_b gives a link from o, a rho_i or a gamma_i to y",
                   lk(0, y) or any(incl(rho[i], y) for i in range(na)) or any(decl(gamma[i], y) for i in range(nb)), (p, k, na, nb, combo, y))
    # ---- case 2b: a falling sequence e from gamma_b to x replaces row d_b
    for b in range(1, min(len(gamma), k - 1) + 1):
        g = gamma[b - 1]
        na = k - 1 - b
        for x in range(g + 1, n):
            if not decl(g, x):
                continue
            if b >= 2 and decl(gamma[b - 2], x):
                continue
            if b == 1 and decl(0, x):
                continue
            for e in fall_seqs(p, dn, g, x, K, cap, rng):
                if b >= 2:
                    for d in (rowsD[b - 2] if len(rowsD[b - 2]) <= cap else rng.sample(rowsD[b - 2], cap)):
                        NOTE[f"coverage k = {k}: case 2b with b >= 2, pairs (e, row d_(b-1)) tested"] += 1
                        ck("3 case 2b: e^j right-above d_(b-1)^j (j <= k) and e^(j+1) right-above d_(b-1)^j (j < k)",
                           all(ra(e[j], d[j]) for j in range(k)) and all(ra(e[j + 1], d[j]) for j in range(k - 1)), (p, k, b, e, d))
                else:
                    ck("3 case 2b, b = 1: e^1 right-above o and e^2 above o", ra(e[0], 0) and ra(e[1], 0), (p, k, e))
                if na > len(rho):
                    continue
                for combo in combos(rowsC[:na] + rowsD[: b - 1], cap, rng):
                    ca = combo[na - 1] if na else None
                    for y in range(1, n):
                        if not ra(y, e[k - 1]):
                            continue
                        if na and not rb(y, ca[k - 1]):
                            continue
                        if na and b >= 2:
                            NOTE[f"coverage k = {k}: case 2b, Lemma A with replaced row, a-1 >= 1 and b >= 2, points y tested"] += 1
                        ck("3 case 2b: Lemma A with the replaced row gives a link from o, a rho_i (i < a) or a gamma_i (i <= b) to y",
                           lk(0, y) or any(incl(rho[i], y) for i in range(na)) or any(decl(gamma[i], y) for i in range(b)),
                           (p, k, b, e, combo, y))


# --------------------------------------------------------------------------------------------- Lemma A, abstract


def lemma_a_pattern(a, b, merge=None, drop_y=False):
    """Names and the order relations (1), (2) of Lemma A.  merge maps a name to the name it is identified with."""
    k = a + b + 1
    names = ["o", "y"]
    xl, yl = [], []
    for row, size in (("c", a), ("d", b)):
        up_row = row == "c"

        def lower(u, v, up_row=up_row):  # v is right-below u (c) or right-above u (d)
            xl.append((u, v))
            yl.append((v, u) if up_row else (u, v))

        for i in range(1, size + 1):
            names += [(row, i, j) for j in range(1, k + 2)]
            for j in range(1, k + 1):
                u, v = (row, i, j), (row, i, j + 1)
                xl.append((u, v))
                yl.append((u, v) if up_row else (v, u))
        if size:
            lower("o", (row, 1, 1))
            lower("o", (row, 1, 2))
            if not drop_y:
                lower((row, size, k), "y")
        for i in range(1, size):
            for j in range(1, k + 1):
                lower((row, i, j), (row, i + 1, j))
                if j < k:
                    lower((row, i, j), (row, i + 1, j + 1))
    xl += [("o", v) for v in names if v != "o"]
    if merge:
        f = lambda v: merge.get(v, v)
        names = [v for v in names if v not in merge]
        xl = [(f(u), f(v)) for u, v in xl]
        yl = [(f(u), f(v)) for u, v in yl]
    else:
        f = lambda v: v
    return k, names, xl, yl, f


def random_extension(rng, names, less, from_top):
    """A random linear order respecting less, or None if the relations have a cycle."""
    if any(u == v for u, v in less):
        return None
    if from_top:
        less = [(v, u) for u, v in less]
    preds = {v: set() for v in names}
    for u, v in less:
        preds[v].add(u)
    order, left = [], set(names)
    while left:
        free = [v for v in names if v in left and not (preds[v] & left)]
        if not free:
            return None
        v = rng.choice(free)
        order.append(v)
        left.remove(v)
    if from_top:
        order.reverse()
    return {v: i for i, v in enumerate(order)}


def all_extensions(names, less):
    if any(u == v for u, v in less):
        return
    preds = {v: set() for v in names}
    for u, v in less:
        preds[v].add(u)
    order, left = [], set(names)

    def rec():
        if not left:
            yield tuple(order)
            return
        for v in names:
            if v in left and not (preds[v] & left):
                left.remove(v)
                order.append(v)
                yield from rec()
                order.pop()
                left.add(v)

    yield from rec()


def lemma_a_eval(a, b, k, names, xr, yr, f):
    """(by how many points (3) is violated in total, conclusion holds, permutation) for one placement; the point set is the pattern itself."""
    K = k + 1
    n = len(names)
    p = [0] * n
    for v in names:
        p[xr[v]] = yr[v]
    up, dn = tables(p)
    X = lambda v: xr[f(v)]
    three = 0
    for i in range(a):
        first = "o" if i == 0 else ("c", i, 1)
        three += max(0, up[X(first)][X(("c", i + 1, K))] - k)
    for i in range(b):
        first = "o" if i == 0 else ("d", i, 1)
        three += max(0, dn[X(first)][X(("d", i + 1, K))] - k)
    o, y = X("o"), X("y")
    concl = up[o][y] >= K or dn[o][y] >= K
    concl = concl or any(X(("c", i, 1)) < y and up[X(("c", i, 1))][y] >= K for i in range(1, a + 1))
    concl = concl or any(X(("d", i, 1)) < y and dn[X(("d", i, 1))][y] >= K for i in range(1, b + 1))
    return three, concl, tuple(p)


def closure(names, less):
    succ = {v: set() for v in names}
    for u, v in less:
        succ[u].add(v)
    out = set()
    for v in names:
        seen, stack = set(), list(succ[v])
        while stack:
            w = stack.pop()
            if w not in seen:
                seen.add(w)
                stack.extend(succ[w])
        out |= {(v, w) for w in seen}
    return out


def lemma_a_walk(a, b, steps, rng, feed):
    """Random walk over placements of the pattern (1), (2): swaps of neighbours in the x-order or the y-order.

    From a random placement it walks (with a little uphill freedom) until (3) holds, then stays among placements with (3);
    the conclusion is tested at each new one.  After 1500 of them it starts again from a new random placement.
    Every 40th such placement, with up to 3 extra points put in, is also given to check_perm (all of section 3).
    """
    k, names, xl, yl, f = lemma_a_pattern(a, b)
    cx, cy = closure(names, xl), closure(names, yl)
    tag = f"D Lemma A, walk over placements with (3), a = {a}, b = {b}"
    state = None
    here = 0
    for step in range(steps):
        if state is None or here >= 1500:
            xr = random_extension(rng, names, xl, rng.random() < 0.5)
            yr = random_extension(rng, names, yl, rng.random() < 0.5)
            xo = sorted(names, key=lambda v: xr[v])
            yo = sorted(names, key=lambda v: yr[v])
            three, concl, p = lemma_a_eval(a, b, k, names, xr, yr, f)
            state = [xo, yo, three]
            here = 0
            NOTE[tag + ": starts"] += 1
            if three == 0:
                ck(tag, concl, (a, b, p))
            continue
        xo, yo, cur = state
        which, cl = (xo, cx) if rng.random() < 0.5 else (yo, cy)
        i = rng.randrange(len(which) - 1)
        if (which[i], which[i + 1]) in cl:
            continue
        which[i], which[i + 1] = which[i + 1], which[i]
        xr = {v: r for r, v in enumerate(xo)}
        yr = {v: r for r, v in enumerate(yo)}
        three, concl, p = lemma_a_eval(a, b, k, names, xr, yr, f)
        if three > cur and (cur == 0 or rng.random() >= 0.15 ** (three - cur)):
            which[i], which[i + 1] = which[i + 1], which[i]
            continue
        state[2] = three
        if three == 0:
            here += 1
            ck(tag, concl, (a, b, p))
            if feed and COUNT[tag][0] % 40 == 0:
                q = list(p)
                for _ in range(rng.randint(0, 3)):  # extra points to the right of o
                    h = rng.randint(0, len(q))
                    q = [v + (v >= h) for v in q]
                    q.insert(rng.randint(1, len(q)), h)
                check_perm(tuple(q), k, rng, cap=6)
                NOTE[f"placements of the Lemma A pattern (a = {a}, b = {b}) given to the section 3 checks"] += 1


def section_lemma_a(budget):
    t0 = time.time()
    # exhaustive, a = b = 1 (k = 3), all placements, with and without one identified pair of points
    merges = [None] + [{("d", 1, j2): ("c", 1, j1)} for j1 in (3, 4) for j2 in (3, 4)]
    for merge in merges:
        k, names, xl, yl, f = lemma_a_pattern(1, 1, merge)
        xs = [dict((v, i) for i, v in enumerate(o)) for o in all_extensions(names, xl)]
        ys = [dict((v, i) for i, v in enumerate(o)) for o in all_extensions(names, yl)]
        tag = "D Lemma A, a = b = 1, all placements" + ("" if merge is None else " with two row points equal")
        NOTE[tag + ": x-orders * y-orders"] += len(xs) * len(ys)
        for xr in xs:
            for yr in ys:
                three, concl, _ = lemma_a_eval(1, 1, k, names, xr, yr, f)
                if three == 0:
                    ck(tag, concl, (merge, xr, yr))
                elif not concl:
                    CONTROL["Lemma A without (3) fails, a = b = 1 (expected > 0)"] += 1
    # random, larger patterns
    rng = random.Random(20261227)
    plan = [(1, 1, 2000), (2, 1, 4000), (1, 2, 4000), (3, 1, 2000), (1, 3, 2000),
            (2, 0, 500), (0, 2, 500), (3, 0, 500), (0, 3, 500), (4, 0, 200), (0, 4, 200), (1, 0, 200), (0, 1, 200), (0, 0, 20)]
    for a, b, tries in plan:
        used = 0
        for it in range(tries):
            if time.time() - t0 > budget:
                NOTE["Lemma A random part stopped by the time budget"] += 1
                break
            merge = None
            if a and b and rng.random() < 0.25:
                k0 = a + b + 1
                merge = {("d", rng.randint(1, b), rng.randint(3, k0 + 1)): ("c", rng.randint(1, a), rng.randint(3, k0 + 1))}
            k, names, xl, yl, f = lemma_a_pattern(a, b, merge)
            xr = random_extension(rng, names, xl, rng.random() < 0.5)
            yr = random_extension(rng, names, yl, rng.random() < 0.5)
            if xr is None or yr is None:
                continue
            three, concl, _ = lemma_a_eval(a, b, k, names, xr, yr, f)
            if three == 0:
                used += 1
                ck(f"D Lemma A, random placements, a = {a}, b = {b}", concl, (a, b, merge, xr, yr))
            elif not concl:
                CONTROL[f"Lemma A without (3) fails, a = {a}, b = {b} (expected > 0 when a, b >= 1)"] += 1
        NOTE[f"Lemma A random a = {a}, b = {b}: placements with (3)"] += used
    for a, b, steps in ((1, 1, 8000), (2, 1, 20000), (1, 2, 20000), (2, 2, 30000), (3, 1, 20000), (1, 3, 20000), (4, 1, 12000), (1, 4, 12000), (3, 2, 14000), (2, 3, 14000)):
        lemma_a_walk(a, b, steps, rng, feed=True)
    # control: without the condition on y
    bad = 0
    for it in range(3000):
        k, names, xl, yl, f = lemma_a_pattern(1, 1, None, drop_y=True)
        xr = random_extension(rng, names, xl, False)
        yr = random_extension(rng, names, yl, False)
        three, concl, _ = lemma_a_eval(1, 1, k, names, xr, yr, f)
        if three == 0 and not concl:
            bad += 1
    CONTROL["Lemma A without the position of y fails, a = b = 1 (expected > 0)"] += bad


# --------------------------------------------------------------------------------------------- equal coordinates


def weak_links(pts, k):
    """k-linked pairs with the weak definition of STATEMENT.md (equal coordinates allowed), as pairs of indices."""
    n = len(pts)
    out = set()
    for sgn in (1, -1):
        order = sorted(range(n), key=lambda i: (pts[i][0], sgn * pts[i][1]))
        for si in range(n):
            s = order[si]
            best = {s: 1}
            for j in order[si + 1:]:
                m = 0
                for r, v in best.items():
                    if pts[r][0] <= pts[j][0] and sgn * (pts[j][1] - pts[r][1]) >= 0 and v > m:
                        m = v
                if m:
                    best[j] = m + 1
                    if m + 1 > k:
                        out.add((min(s, j), max(s, j)))
    return out


def weak_links_listing(pts, k):
    n = len(pts)
    out = set()
    for sub in permutations(range(n), k + 1):
        if sub[0] > sub[-1]:
            continue
        xs = [pts[i][0] for i in sub]
        ys = [pts[i][1] for i in sub]
        mono = lambda s: all(s[i] <= s[i + 1] for i in range(k)) or all(s[i] >= s[i + 1] for i in range(k))
        if mono(xs) and mono(ys):
            out.add((sub[0], sub[-1]))
    return out


def section_grid():
    rng = random.Random(7)
    cells3 = [(x, y) for x in range(3) for y in range(3)]
    cells4 = [(x, y) for x in range(4) for y in range(4)]
    jobs = []
    for n in range(2, 10):
        jobs += [(tuple(s), kk) for s in combinations(cells3, n) for kk in (1, 2, 3)]
    for n, kk, sample in ((5, 2, None), (6, 2, None), (7, 2, None), (9, 2, 1500), (10, 3, 1500), (13, 3, None), (11, 3, 800)):
        subs = list(combinations(cells4, n))
        if sample and len(subs) > sample:
            subs = rng.sample(subs, sample)
        jobs += [(tuple(s), kk) for s in subs]
    for pts, k in jobs:
        n = len(pts)
        links = weak_links(pts, k)
        if n <= 6 and k <= 2 and rng.random() < 0.05:
            ck("B ties: weak links, table against listing of all sequences", links == weak_links_listing(pts, k), (pts, k))
        ck("B ties: Conjecture 1 lower bound for sets with equal coordinates", len(links) >= t_formula(n, k), (pts, k))
        if (n - 1) % k == 0 and (n - 1) // k >= k:
            deg = [0] * n
            for u, v in links:
                deg[u] += 1
                deg[v] += 1
            ck("B ties: Conjecture 2 for sets with equal coordinates", max(deg) >= (n - 1) // k - k + 1, (pts, k))
        # a small move that makes all coordinates different gives no new linked pair
        xo = sorted(range(n), key=lambda i: (pts[i][0], rng.random()))
        yo = sorted(range(n), key=lambda i: (pts[i][1], rng.random()))
        yrank = {v: r for r, v in enumerate(yo)}
        perm = tuple(yrank[i] for i in xo)
        moved = {(min(xo[i], xo[j]), max(xo[i], xo[j])) for i, j in pairs_by_table(perm, k)}
        ck("0: moving points with equal coordinates slightly gives no new linked pair", moved <= links, (pts, k, perm))


# --------------------------------------------------------------------------------------------- random larger sets


def random_perm(rng, n, k):
    mode = rng.randrange(6)
    if mode == 0:
        return tuple(rng.sample(range(n), n))
    if mode == 1:  # the example of the source with a few points moved
        p = list(example(n, k))
        for _ in range(rng.randint(0, 4)):
            i, j = rng.randrange(n), rng.randrange(n)
            p[i], p[j] = p[j], p[i]
        return tuple(p)
    if mode == 2:  # several monotone runs with random sizes and directions, shuffled into each other along x
        parts = rng.randint(2, k + 2)
        vals = []
        for i in range(n):
            c = rng.randrange(parts)
            d = 1 if (c + rng.randrange(3) == 0) or c % 2 else -1
            vals.append((c * 10 + d * i * 9 // n + rng.random() * rng.choice((0, 3, 12)), i))
        rank = {i: r for r, (_, i) in enumerate(sorted(vals))}
        return tuple(rank[i] for i in range(n))
    if mode == 3:  # falling runs stacked upwards, random sizes, then noise
        sizes, left = [], n
        while left:
            s = rng.randint(1, min(left, k + 3))
            sizes.append(s)
            left -= s
        out, base = [], 0
        for s in sizes:
            out += [base + s - 1 - j for j in range(s)]
            base += s
        for _ in range(rng.randint(0, 3)):
            i = rng.randrange(n - 1)
            out[i], out[i + 1] = out[i + 1], out[i]
        if rng.random() < 0.5:
            out = [n - 1 - v for v in out]
        return tuple(out)
    if mode == 4:  # a grid of rising runs that fall, i.e. the Erdos-Szekeres pattern with extra points
        vals = [((i * (k + 1)) % n + rng.random() * 2, i) for i in range(n)]
        rank = {i: r for r, (_, i) in enumerate(sorted(vals))}
        return tuple(rank[i] for i in range(n))
    # mode 5: left half one pattern, right half another
    h = n // 2
    a = rng.sample(range(n), n)
    left_part = sorted(a[:h], reverse=rng.random() < 0.5)
    right_part = sorted(a[h:], reverse=rng.random() < 0.7)
    out = left_part + right_part
    for _ in range(rng.randint(0, 5)):
        i, j = rng.randrange(n), rng.randrange(n)
        out[i], out[j] = out[j], out[i]
    return tuple(out)


# --------------------------------------------------------------------------------------------- main


def main() -> int:
    start = time.time()
    rng = random.Random(20261227)

    # ---- A
    for n in range(1, 8):
        for p in permutations(range(n)):
            tab = tables(p)
            for k in range(1, max(2, n)):
                ck("A: table of linked pairs equals plain listing of all (k+1)-subsets (n <= 7)", pairs_by_table(p, k, tab) == pairs_by_listing(p, k), (p, k))
    for k in range(1, 8):
        for n in range(1, 61):
            ck("A: the example of the source has exactly t(n, k) linked pairs (n <= 60, k <= 7)", len(pairs_by_table(example(n, k), k)) == t_formula(n, k), (n, k))
            if n >= 2:
                m = (n - 1) // k
                if n > k * k:
                    # t(n, k) - t(n - 1, k) = m - k + 1 for mk + 1 <= n <= (m + 1)k, the step of the source (p. 224)
                    ck("A: t(n, k) - t(n-1, k) = m - k + 1 for mk+1 <= n <= (m+1)k, n > k^2", t_formula(n, k) - t_formula(n - 1, k) == m - k + 1, (n, k))
    print(f"[{time.time() - start:6.1f}s] A done", flush=True)

    # ---- B and C, exhaustive
    fmin: dict[tuple[int, int], int] = {}
    hit_tight = defaultdict(int)
    for n in range(1, 10):
        for p in permutations(range(n)):
            tab = tables(p)
            for k in ((1, 2, 3) if n <= 8 else (2, 3)):
                deep = True
                c = len(pairs_by_table(p, k, tab))
                if (n, k) not in fmin or c < fmin[n, k]:
                    fmin[n, k] = c
                check_perm(p, k, rng, cap=30, deep=deep)
                if n <= 7 and k >= 2:
                    # least number of points that are linked from the left to every right end, by brute force
                    K = k + 1
                    up, dn = tab
                    lefts = [frozenset(a for a in range(x) if up[a][x] >= K or dn[a][x] >= K) for x in range(n)]
                    lefts = [s for s in lefts if s]
                    need = 0
                    while not any(all(s & set(c2) for s in lefts) for c2 in combinations(range(n), need)):
                        need += 1
                    ck("Theorem 1 by brute force: at most k points suffice (n <= 7)", need <= k, (p, k))
                    if need == k:
                        hit_tight[k] += 1
        print(f"[{time.time() - start:6.1f}s] exhaustive n = {n} done", flush=True)
    for (n, k), v in sorted(fmin.items()):
        ck("B: f(n, k) = t(n, k) by all permutations, n <= 9, k <= 3 (n = 9: k = 2, 3)", v == t_formula(n, k), (n, k, v))
    for k, v in hit_tight.items():
        CONTROL[f"permutations (n <= 7) that need exactly k = {k} points (so k-1 points do not always suffice; expected > 0)"] += v

    section_grid()
    print(f"[{time.time() - start:6.1f}s] sets with equal coordinates done", flush=True)

    section_lemma_a(budget=70)
    print(f"[{time.time() - start:6.1f}s] Lemma A done", flush=True)

    # ---- C, random larger sets (each also reflected)
    limit = float(sys.argv[1]) if len(sys.argv) > 1 else 270.0
    plan = [(2, 9, 13, 2500), (3, 9, 20, 3500), (4, 14, 28, 1500), (5, 22, 36, 400)]
    done = defaultdict(int)
    rounds = 0
    while time.time() - start < limit and any(done[k] < tot for k, _, _, tot in plan):
        rounds += 1
        for k, lo, hi, tot in plan:
            if done[k] >= tot or time.time() - start > limit:
                continue
            for _ in range(20):
                n = rng.randint(lo, hi)
                p = random_perm(rng, n, k)
                check_perm(p, k, rng, cap=8)
                check_perm(tuple(n - 1 - v for v in p), k, rng, cap=8)
                done[k] += 1
    for k, _, _, _ in plan:
        NOTE[f"random larger sets with k = {k} (each also reflected)"] += done[k]
    print(f"[{time.time() - start:6.1f}s] random larger sets done", flush=True)

    # ---- report
    total = sum(c[0] for c in COUNT.values())
    fails = sum(c[1] for c in COUNT.values())
    print()
    for label in sorted(COUNT):
        c = COUNT[label]
        print(f"{c[0]:>12} checks, {c[1]:>4} failures  {label}")
        if c[1]:
            print(f"      first failure: {FIRST[label][:600]}")
    print()
    for label in sorted(CONTROL):
        print(f"control: {CONTROL[label]:>10}  {label}")
    for label in sorted(NOTE):
        print(f"note:    {NOTE[label]:>10}  {label}")
    print()
    print(f"TOTAL {total} checks, {fails} failures, {time.time() - start:.1f} s")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
