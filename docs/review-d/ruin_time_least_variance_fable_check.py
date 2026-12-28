"""Referee's own check of problems/ruin_time_least_variance (PROOF.md). Imports nothing from the checkout.

Parts:
  A  every stationary strategy, N <= 7, exact (Fractions): mean, second moment and variance of T from first-step equations;
     formula (1); Theorem 2 for every M; Theorem 1 (minimum = formula, every closest-pair strategy attains it).
  B  strategies that depend on time and the past, N <= 8: finite-horizon dynamic programming for E[T^2] (exact integers).
  C  N <= 16: formula against result.json (read as data); N <= 14: the two dynamic-programming inequalities in variance form
     and for every M (statements of Lemmas 2 and 3); N <= 10: exact variance of a closest-pair strategy by a linear solve.
  D  the inside of the proofs on small boxes: (2), (3), (4), Lemma 1 (i)-(iv), Lemma 2 (a), (b) with D, J, J',
     Lemma 3 (a) with z, w, Lemma 3 (b) with the bounds on R.
"""

from __future__ import annotations

import json
import sys
import time
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product

FAIL: list[str] = []
COUNT: dict[str, int] = {}


def need(ok: bool, msg: str) -> None:
    if not ok:
        FAIL.append(msg)
        if len(FAIL) <= 30:
            print("FAIL:", msg, flush=True)


def tick(name: str, by: int = 1) -> None:
    COUNT[name] = COUNT.get(name, 0) + by


# ---------------------------------------------------------------- the game


def partitions(n: int, mx: int | None = None):
    if mx is None:
        mx = n
    if n == 0:
        yield ()
        return
    for f in range(min(n, mx), 0, -1):
        for r in partitions(n - f, f):
            yield (f, *r)


def move(a: tuple[int, ...], w: int, l: int) -> tuple[int, ...]:
    """Player at index w wins one unit from the player at index l; zeros are dropped; sorted."""
    h = list(a)
    h[w] += 1
    h[l] -= 1
    return tuple(sorted((v for v in h if v > 0), reverse=True))


def options(a: tuple[int, ...]) -> dict[tuple[int, int], tuple[tuple[int, ...], tuple[int, ...]]]:
    """Pair types (p, q), p >= q, of positive fortunes that may play, with the two next states."""
    out = {}
    for i, j in combinations(range(len(a)), 2):
        key = (a[i], a[j])
        if key not in out:
            out[key] = (move(a, i, j), move(a, j, i))
    return out


def s(M: int, d: int) -> int:
    return (1 if d >= M else 0) + (1 if d >= M + 1 else 0)


def pair_mean(a: tuple[int, ...]) -> int:
    return sum(a[i] * a[j] for i, j in combinations(range(len(a)), 2))


# ---------------------------------------------------------------- the formula of Theorem 1, from its definition


@lru_cache(maxsize=None)
def partition_table(n: int):
    rows = []
    for x in partitions(n):
        pre, t = [], 0
        for v in x:
            t += v
            pre.append(t)
        rows.append((tuple(pre), n * n - sum(v * v for v in x), 2 * sum(i * v for i, v in enumerate(x))))
    return rows


def majorizing(a: tuple[int, ...]):
    n = sum(a)
    pa, t = [], 0
    for v in a:
        t += v
        pa.append(t)
    for pre, sq, lin in partition_table(n):
        ok = True
        for k in range(len(pa)):
            xk = pre[k] if k < len(pre) else n
            if xk < pa[k]:
                ok = False
                break
        if ok:
            yield sq, lin


@lru_cache(maxsize=None)
def C(M: int, a: tuple[int, ...]) -> int:
    return max(sq - M * lin for sq, lin in majorizing(a))


@lru_cache(maxsize=None)
def V(a: tuple[int, ...]) -> int:
    n = sum(a)
    return sum(M * C(M, a) for M in range(1, n + 2))


# ---------------------------------------------------------------- A: all stationary strategies


def solve_many(A: list[list[Fraction]], rhs: list[list[Fraction]]) -> list[list[Fraction]]:
    """Solve A y = r for several r (columns of rhs given as rows-of-values per equation). Gauss-Jordan, exact."""
    n = len(A)
    m = [A[i][:] + rhs[i][:] for i in range(n)]
    width = len(m[0])
    for c in range(n):
        piv = next(r for r in range(c, n) if m[r][c] != 0)
        m[c], m[piv] = m[piv], m[c]
        pv = m[c][c]
        if pv != 1:
            m[c] = [v / pv for v in m[c]]
        rowc = m[c]
        nz = [k for k in range(c, width) if rowc[k] != 0]
        for r in range(n):
            if r != c:
                f = m[r][c]
                if f != 0:
                    rr = m[r]
                    for k in nz:
                        rr[k] -= f * rowc[k]
    return [row[n:] for row in m]


def part_a(largest: int) -> None:
    t0 = time.time()
    total_strategies = 0
    for n in range(2, largest + 1):
        states = [a for a in partitions(n)]
        live = [a for a in states if len(a) > 1]
        idx = {a: k for k, a in enumerate(live)}
        opts = {a: options(a) for a in live}
        keys = {a: sorted(opts[a]) for a in live}
        best_var: dict[tuple[int, ...], Fraction] = {}
        best_s: dict[tuple[int, tuple[int, ...]], Fraction] = {}
        n_strat = 0
        Ms = list(range(1, n + 1))
        for choice in product(*[keys[a] for a in live]):
            n_strat += 1
            pick = dict(zip(live, choice))
            size = len(live)
            A = [[Fraction(0)] * size for _ in range(size)]
            for a in live:
                r = idx[a]
                A[r][r] += 1
                for nxt in opts[a][pick[a]]:
                    if nxt in idx:
                        A[r][idx[nxt]] -= Fraction(1, 2)
            # first pass: mean, sum of d^2, sum of s_M
            rhs = []
            for a in live:
                d = pick[a][0] - pick[a][1]
                rhs.append([Fraction(1), Fraction(d * d)] + [Fraction(s(M, d)) for M in Ms])
            sol = solve_many(A, rhs)
            m1 = {a: sol[idx[a]][0] for a in live}
            for a in live:
                need(m1[a] == pair_mean(a), f"A mean {a} {pick}")
            # second pass: second moment from E[(1 + T')^2] = 1 + 2 E T' + E T'^2
            rhs2 = []
            for a in live:
                x, y = opts[a][pick[a]]
                rhs2.append([1 + m1.get(x, Fraction(0)) + m1.get(y, Fraction(0))])
            sol2 = solve_many(A, rhs2)
            closest_everywhere = all(pick[a][0] - pick[a][1] == min(p - q for p, q in keys[a]) for a in live)
            if closest_everywhere:
                tick("A closest-pair strategies")
            for a in live:
                var = sol2[idx[a]][0] - m1[a] ** 2
                need(var == sol[idx[a]][1], f"A formula (1) fails at {a} for {pick}")
                need(var >= V(a), f"A Theorem 1: {a} has variance {var} < {V(a)} for {pick}")
                if closest_everywhere:
                    need(var == V(a), f"A Theorem 1: closest pair gives {var} != {V(a)} at {a}")
                if a not in best_var or var < best_var[a]:
                    best_var[a] = var
                for t, M in enumerate(Ms):
                    val = sol[idx[a]][2 + t]
                    need(val >= C(M, a), f"A Theorem 2: M={M} {a} {val} < {C(M, a)} for {pick}")
                    if closest_everywhere:
                        need(val == C(M, a), f"A Theorem 2 equality: M={M} {a}")
                    if (M, a) not in best_s or val < best_s[M, a]:
                        best_s[M, a] = val
        for a in live:
            need(best_var[a] == V(a), f"A min over stationary strategies at {a}: {best_var[a]} vs {V(a)}")
            for M in Ms:
                need(best_s[M, a] == C(M, a), f"A min of s_M sums at {a}, M={M}")
        total_strategies += n_strat
        print(f"A: N={n}: {len(states)} states, {n_strat} stationary strategies", flush=True)
    print(f"A done: {total_strategies} strategies, {COUNT.get('A closest-pair strategies', 0)} of them closest-pair; {time.time() - t0:.1f} s", flush=True)


# ---------------------------------------------------------------- B: strategies that may depend on time and the past


def part_b(largest: int, horizon: int) -> None:
    """W(a, t) = least mean of sum_{t <= r < min(T, horizon)} (2r + 1) from state a at time t, over ALL strategies
    (finite-horizon problem with a cost that depends on time: backward induction is optimal among all strategies that
    use the past and extra randomness). W(a, 0) <= E[T^2] for every strategy. Scaled by 2^(horizon - t)."""
    t0 = time.time()
    worst = Fraction(0)
    for n in range(2, largest + 1):
        states = list(partitions(n))
        opts = {a: list(options(a).values()) for a in states if len(a) > 1}
        W = dict.fromkeys(states, 0)
        for t in range(horizon - 1, -1, -1):
            scale = 1 << (horizon - t)
            new = {}
            for a in states:
                if len(a) == 1:
                    new[a] = 0
                else:
                    new[a] = (2 * t + 1) * scale + min(W[x] + W[y] for x, y in opts[a])
            W = new
        for a in states:
            target = (V(a) + pair_mean(a) ** 2) << horizon
            gap = target - W[a]
            need(gap >= 0, f"B: a strategy beats the formula at {a}")
            worst = max(worst, Fraction(gap, 1 << horizon))
    need(worst < Fraction(1, 10**30), f"B: gap too large {float(worst)}")
    print(f"B done: N <= {largest}, horizon {horizon}: least E[T^2] over all strategies is within {float(worst):.3e} below formula + mean^2; {time.time() - t0:.1f} s", flush=True)


# ---------------------------------------------------------------- C: larger N


def part_c(record_path: str | None) -> None:
    t0 = time.time()
    if record_path:
        rec = json.load(open(record_path))
        seen = 0
        for entry in rec:
            n = entry["total"]
            given = {tuple(r[0]): r[1] for r in entry["least"]}
            need(set(given) == set(partitions(n)), f"C record: states of {n}")
            for a, v in given.items():
                need(v == V(a), f"C record: {a} has {v}, formula {V(a)}")
                seen += 1
        print(f"C: result.json: {seen} values compared with my formula values", flush=True)
    others = 0
    by_players: dict[int, int] = {}
    for n in range(2, 15):
        for a in partitions(n):
            if len(a) == 1:
                need(V(a) == 0, f"C final {a}")
                continue
            opt = options(a)
            g = min(p - q for p, q in opt)
            for (p, q), (x, y) in opt.items():
                d = p - q
                lhs, rhs = 2 * V(a), V(x) + V(y) + 2 * d * d
                need(lhs <= rhs, f"C variance inequality {a} {p},{q}")
                if d == g:
                    need(lhs == rhs, f"C variance equality {a} {p},{q}")
                elif lhs == rhs:
                    others += 1
                    by_players[len(a)] = by_players.get(len(a), 0) + 1
                for M in range(1, n + 1):
                    l2, r2 = 2 * C(M, a), C(M, x) + C(M, y) + 2 * s(M, d)
                    need(l2 <= r2, f"C Lemma 2 statement M={M} {a} {p},{q}")
                    if d == g:
                        need(l2 == r2, f"C Lemma 3 statement M={M} {a} {p},{q}")
            tick("C states")
    need(V((2, 2, 1)) == 22, "C V(2,2,1)")
    need(V((4, 3, 1, 1)) == 270, "C V(4,3,1,1)")
    x, y = options((4, 3, 1, 1))[(4, 3)]
    print(f"C: (4,3,1,1): V=270? {V((4, 3, 1, 1))}; playing 4 v 3 gives {Fraction(V(x) + V(y), 2) + 1}", flush=True)
    print(f"C: N <= 14, {COUNT['C states']} states: inequalities hold; non-closest pairs that are also optimal: {others}, by number of players {dict(sorted(by_players.items()))}", flush=True)
    # exact variance of one closest-pair strategy and of the two-smallest strategy by a linear solve
    for n in range(2, 11):
        live = [a for a in partitions(n) if len(a) > 1]
        idx = {a: k for k, a in enumerate(live)}
        for name in ("closest", "closest-other-tiebreak", "two smallest"):
            A = [[Fraction(0)] * len(live) for _ in live]
            nxt = {}
            for a in live:
                opt = options(a)
                g = min(p - q for p, q in opt)
                if name == "closest":
                    key = min(k for k in opt if k[0] - k[1] == g)
                elif name == "closest-other-tiebreak":
                    key = max(k for k in opt if k[0] - k[1] == g)
                else:
                    key = (a[-2], a[-1])
                nxt[a] = opt[key]
                A[idx[a]][idx[a]] += 1
                for z in nxt[a]:
                    if z in idx:
                        A[idx[a]][idx[z]] -= Fraction(1, 2)
            m1 = [r[0] for r in solve_many(A, [[Fraction(1)] for _ in live])]
            mm = {a: m1[idx[a]] for a in live}
            rhs = [[1 + mm.get(nxt[a][0], 0) + mm.get(nxt[a][1], 0)] for a in live]
            m2 = [r[0] for r in solve_many(A, rhs)]
            worse = 0
            for a in live:
                var = m2[idx[a]] - mm[a] ** 2
                if name.startswith("closest"):
                    need(var == V(a), f"C exact closest {name} {a}: {var} vs {V(a)}")
                else:
                    need(var >= V(a), f"C two smallest below formula at {a}")
                    worse += var > V(a)
                    if a == (2, 2, 1):
                        need(var == 24, f"C two smallest at (2,2,1) gives {var}")
            if name == "two smallest" and n == 10:
                print(f"C: N=10: two-smallest strategy is strictly worse at {worse} of {len(live)} states", flush=True)
    print(f"C done; {time.time() - t0:.1f} s", flush=True)


# ---------------------------------------------------------------- D: inside the proofs


def heights(a):
    b = [0]
    for v in a:
        b.append(b[-1] + v)
    return tuple(b)


def Hf(M: int, x) -> int:
    n = x[-1]
    K = len(x) - 1
    return n * n - 2 * M * sum(n - x[k] for k in range(1, K)) - sum((x[k] - x[k - 1]) ** 2 for k in range(1, K + 1))


def step(x, k):
    return x[k] - x[k - 1]


def bend(x, k):
    return 2 * x[k] - x[k - 1] - x[k + 1]


def in_box(x, b) -> bool:
    n = b[-1]
    return len(x) == len(b) and x[0] == 0 and x[-1] == n and all(b[k] <= x[k] <= n for k in range(len(b)))


def box(b):
    n = b[-1]
    K = len(b) - 1
    for mid in product(*[range(b[k], n + 1) for k in range(1, K)]):
        yield (0, *mid, n)


@lru_cache(maxsize=None)
def best(M: int, b):
    top, arg = None, []
    for x in box(b):
        h = Hf(M, x)
        if top is None or h > top:
            top, arg = h, [x]
        elif h == top:
            arg.append(x)
    return top, arg


def shift(x, places, by):
    return tuple(v + by if k in places else v for k, v in enumerate(x))


def runs(places) -> int:
    return sum(1 for k in places if k - 1 not in places)


def padded_states(K: int, n: int):
    for a in partitions(n):
        if len(a) <= K:
            yield a + (0,) * (K - len(a))


def C_K(M: int, a) -> int:
    """C_M from its definition with exactly K = len(a) parts x_1 >= ... >= x_K >= 0."""
    n, K = sum(a), len(a)
    pa = heights(a)
    top = None
    for x in partitions(n):
        if len(x) > K:
            continue
        x = x + (0,) * (K - len(x))
        px = heights(x)
        if all(px[k] >= pa[k] for k in range(K + 1)):
            val = n * n - sum(v * v for v in x) - 2 * M * sum(i * v for i, v in enumerate(x))
            top = val if top is None else max(top, val)
    return top


def play_sorted(a, w, l):
    h = list(a)
    h[w] += 1
    h[l] -= 1
    return tuple(sorted(h, reverse=True))


def part_d(ranges) -> None:
    t0 = time.time()
    for d in range(0, 60):
        need(d * d == sum(M * s(M, d) for M in range(1, 80)), f"D d^2 split at {d}")
    for K, top_n in ranges:
        for n in range(2, top_n + 1):
            sts = list(padded_states(K, n))
            hs = {a: heights(a) for a in sts}
            # formulas (2), (3), (4) on every x of every box (monotone or not), every D
            if n <= 6:
                subsets = [set(c) for r in range(1, K) for c in combinations(range(1, K), r)]
                for a in sts:
                    for x in box(hs[a]):
                        for M in (1, 2, 3):
                            for D in subsets:
                                r = runs(D)
                                sb = sum(bend(x, k) for k in D)
                                need(Hf(M, shift(x, D, 1)) - Hf(M, x) == 2 * M * len(D) - 2 * sb - 2 * r, f"D (2) {x} {D}")
                                need(Hf(M, shift(x, D, -1)) - Hf(M, x) == -2 * M * len(D) + 2 * sb - 2 * r, f"D (3) {x} {D}")
                                tick("D (2),(3) cases")
            for M in range(1, n + 1):
                for a in sts:
                    b = hs[a]
                    c, maxi = best(M, b)
                    m = sum(1 for v in a if v > 0)
                    # ---- Lemma 1
                    need(c == C_K(M, a), f"D L1(ii) c(b)=C_M {a} M={M}")
                    need(C_K(M, a) == C(M, tuple(v for v in a if v)), f"D C_M does not depend on zeros {a}")
                    for x in maxi:
                        tick("D maximizers")
                        for k in range(1, K):
                            need(bend(x, k) >= 0, f"D L1(i) bend>=0 {x}")
                            if x[k] < n:
                                need(bend(x, k) >= M - 1, f"D L1(i) {a} M={M} {x} k={k}")
                            if x[k] == b[k]:
                                need(bend(x, k) <= bend(b, k), f"D L1(iii) {x}")
                        st = [step(x, k) for k in range(1, K + 1)]
                        need(all(st[k] >= st[k + 1] for k in range(K - 1)) and st[-1] >= 0, f"D L1(ii) steps {x}")
                    for a2 in sts:
                        if all(u <= v for u, v in zip(b, hs[a2])):
                            need(c >= best(M, hs[a2])[0], f"D L1(iv) {a} {a2}")
                    if m < 2:
                        need(c == 0, f"D final state C=0 {a}")
                        continue
                    # ---- pairs
                    pos = [v for v in a if v > 0]
                    vals = sorted(set(pos), reverse=True)
                    types = [(p, q) for p in vals for q in vals if p > q] + [(p, p) for p in vals if pos.count(p) >= 2]
                    g = min(p - q for p, q in types)
                    for p, q in types:
                        d = p - q
                        # places, 1-based
                        i = a.index(p) + 1
                        i2 = i + a.count(p) - 1
                        j2 = a.index(q) + 1
                        j = j2 + a.count(q) - 1
                        I = set(range(i, j))
                        bp = heights(play_sorted(a, i - 1, j - 1))
                        bm = heights(play_sorted(a, j - 1, i - 1))
                        need(bp == shift(b, I, 1), f"D sec3 b+ {a} {p},{q}")
                        I2 = set(range(i2, j2))
                        if d >= 2:
                            need(bm == shift(b, I2, -1) and I2 and I2 <= I, f"D sec3 b- {a} {p},{q}")
                        elif d == 1:
                            need(bm == b, f"D sec3 d=1 {a}")
                        else:
                            need(bm == bp, f"D sec3 d=0 {a}")
                        need(all(b[k] < n for k in I) and sum(bend(b, k) for k in I) == d, f"D sec3 bends {a}")
                        cp, cm = best(M, bp)[0], best(M, bm)[0]
                        need(2 * c <= cp + cm + 2 * s(M, d), f"D Lemma 2 {a} M={M} {p},{q}")
                        tick("D Lemma 2 cases")
                        for x in maxi:
                            if d <= M:
                                D = {k for k in I if x[k] == b[k]}
                                if not D:
                                    need(in_box(x, bp), f"D L2(a) D empty {x}")
                                else:
                                    xs = shift(x, D, 1)
                                    need(in_box(xs, bp), f"D L2(a) x+1_D {x}")
                                    diff = Hf(M, xs) - Hf(M, x)
                                    need(diff >= 2 * M * len(D) - 2 * d - 2 * runs(D) >= 2 * (M - 1) - 2 * d, f"D L2(a) chain {a} M={M} {x}")
                                    need(diff >= -2 * s(M, d), f"D L2(a) end {x}")
                                    tick("D L2(a) with contacts")
                            else:
                                need(d >= 2 and s(M, d) == 2, "D L2(b) start")
                                J = {k for k in I if x[k] < n}
                                if not J:
                                    need(in_box(x, bp), f"D L2(b) J empty {x}")
                                    need(cp >= c and cm >= c, f"D L2(b) J empty values {x}")
                                    tick("D L2(b) J empty")
                                    continue
                                qq = max(J) + 1
                                need(J == set(range(i, qq)) and i <= qq <= j, f"D L2(b) J interval {x}")
                                need(in_box(shift(x, J, 1), bp), f"D L2(b) x+1_J {x}")
                                left = [k for k in range(i, i2) if x[k] == b[k]]
                                if left:
                                    tick("D L2(b) contact among equal fortunes at i")
                                    need(M == 1, f"D L2(b) left contact needs M=1 {a} {x}")
                                    need(all(x[k] == b[k] for k in range(i - 1, i2 + 1)), f"D L2(b) x=b on i-1..i' {x}")
                                    need(step(x, i) == step(x, i2) and x[i2] < n and qq > i2, f"D L2(b) left consequences {x}")
                                    p1 = i2
                                else:
                                    p1 = i
                                right = [k for k in range(j2, j) if x[k] == b[k]]
                                if right:
                                    tick("D L2(b) contact among equal fortunes at j")
                                    need(M == 1, f"D L2(b) right contact needs M=1 {a} {x}")
                                    need(all(x[k] == b[k] for k in range(j2 - 1, j + 1)), f"D L2(b) x=b on j'-1..j {x}")
                                    need(step(x, j2) == step(x, j) and qq == j, f"D L2(b) right consequences {x}")
                                    q1 = j2
                                else:
                                    q1 = qq
                                J2 = set(range(p1, q1))
                                need(bool(J2) and J2 <= J, f"D L2(b) J' {a} {x}")
                                xm = shift(x, J2, -1)
                                need(in_box(xm, bm), f"D L2(b) x-1_J' in X(b-) {a} M={M} {x} J'={J2}")
                                need(sum(bend(x, k) for k in J) == step(x, i) - step(x, qq) == sum(bend(x, k) for k in J2), f"D L2(b) bends {x}")
                                tot = Hf(M, shift(x, J, 1)) + Hf(M, xm) - 2 * Hf(M, x)
                                need(tot == 2 * M * (len(J) - len(J2)) - 4 and tot >= -4, f"D L2(b) identity {a} M={M} {x}")
                                tick("D L2(b) J non-empty")
                                if J2 != J:
                                    tick("D L2(b) J' smaller than J")
                        # ---- Lemma 3
                        if d != g:
                            continue
                        need(2 * c == cp + cm + 2 * s(M, g), f"D Lemma 3 {a} M={M} {p},{q}")
                        tick("D Lemma 3 cases")
                        if g <= M - 1:
                            if g <= 1:
                                need(all(u in (b, shift(b, I, 1)) for u in (bp, bm)), f"D L3(a) g<=1 {a}")
                            else:
                                need(len(set(pos)) == len(pos) and j == i + 1, f"D L3(a) neighbours {a}")
                                k = i
                                need(bp == shift(b, {k}, 1) and bm == shift(b, {k}, -1), f"D L3(a) b+- {a}")
                                for y in best(M, bp)[1]:
                                    for y2 in best(M, bm)[1]:
                                        z = tuple(-((-(u + v)) // 2) for u, v in zip(y, y2))
                                        w = tuple((u + v) // 2 for u, v in zip(y, y2))
                                        need(in_box(z, b) and in_box(w, b), f"D L3(a) z,w in X(b) {a} {y} {y2}")
                                        need(all(abs(step(z, l) - step(w, l)) <= 1 for l in range(1, K + 1)), f"D L3(a) steps differ {y} {y2}")
                                        need(Hf(M, y) + Hf(M, y2) <= Hf(M, z) + Hf(M, w) <= 2 * c, f"D L3(a) chain {a} {y} {y2}")
                                        tick("D L3(a) pairs y, y'")
                                        if z != w:
                                            tick("D L3(a) pairs with real rounding")
                        else:
                            need(len(set(pos)) == len(pos) and j == i + 1, f"D L3(b) neighbours {a}")
                            need(all(pos[l] - pos[l + 1] >= g for l in range(m - 1)) and all(b[l] == n for l in range(m, K + 1)), f"D L3(b) shape {a}")
                            k = i
                            need(k + 1 <= m, "D L3(b) k+1<=m")
                            need(c == Hf(M, b), f"D L3(b) c(b)=H(b) {a} M={M}")
                            need(bend(b, k) == g, "D L3(b) bend_k = g")

                            def hk(h, l):
                                return h[l] if 0 <= l <= K else 0

                            def four(bs, x):
                                h = tuple(u - v for u, v in zip(x, bs))
                                rhs = 2 * sum(h[l] * (M - bend(bs, l)) for l in range(1, K)) - sum((h[l] - h[l - 1]) ** 2 for l in range(1, K + 1))
                                R = Hf(M, x) - Hf(M, bs)
                                need(R == rhs, f"D (4) {bs} {x}")
                                need(sum((h[l] - h[l - 1]) ** 2 for l in range(1, k)) >= h[k - 1], "D squares left")
                                need(sum((h[l] - h[l - 1]) ** 2 for l in range(k + 2, K + 1)) >= hk(h, k + 1), "D squares right")
                                return R, h

                            # the richer wins
                            for x in box(bp):
                                R, h = four(bp, x)
                                u, v = h[k - 1] - h[k], hk(h, k + 1) - h[k]
                                bound = 2 * h[k - 1] + 2 * hk(h, k + 1) - 4 * h[k] - h[k - 1] - hk(h, k + 1) - u * u - v * v
                                need(R <= bound == -2 * h[k] + (u - u * u) + (v - v * v) <= 0, f"D L3(b) richer {a} M={M} {x}")
                                tick("D L3(b) h tested")
                            need(cp == Hf(M, bp) == Hf(M, b) + 2 * M - 2 * g - 2, f"D L3(b) c(b+) {a} M={M}")
                            if g >= M + 1:
                                for x in box(bm):
                                    R, h = four(bm, x)
                                    u, v = h[k] - h[k - 1], h[k] - hk(h, k + 1)
                                    bound = 2 * h[k] - 2 * h[k - 1] - 2 * hk(h, k + 1) - h[k - 1] - hk(h, k + 1) - u * u - v * v
                                    need(R <= bound <= (u - u * u) + (v - v * v) <= 0, f"D L3(b) poorer g>M {a} M={M} {x}")
                                    tick("D L3(b) h tested")
                                need(cm == Hf(M, bm) == Hf(M, b) - 2 * M + 2 * g - 2, f"D L3(b) c(b-) {a}")
                                need(cp + cm == 2 * c - 4, "D L3(b) sum g>M")
                            elif g >= 2:  # g = M >= 2
                                for x in box(bm):
                                    R, h = four(bm, x)
                                    u, v = h[k] - h[k - 1], h[k] - hk(h, k + 1)
                                    bound = 4 * h[k] - 2 * h[k - 1] - 2 * hk(h, k + 1) - u * u - v * v
                                    need(R <= bound == (2 * u - u * u) + (2 * v - v * v) <= 2, f"D L3(b) poorer g=M {a} M={M} {x}")
                                    tick("D L3(b) h tested")
                                need(cm <= Hf(M, bm) + 2 == Hf(M, b), f"D L3(b) g=M c(b-) {a}")
                                if cm == Hf(M, bm) + 2:
                                    tick("D L3(b) g=M: c(b-) = H(b-) + 2 (b- is not a maximizer)")
                                need(cp == Hf(M, b) - 2, "D L3(b) g=M c(b+)")
                            else:  # g = M = 1
                                need(bm == b and cp == Hf(M, b) - 2, f"D L3(b) g=M=1 {a}")
                            if bp[k] == n:
                                tick("D L3(b) loser had one unit (b+_k = N)")
            print(f"D: K={K}, N={n} done ({time.time() - t0:.0f} s)", flush=True)
    print(f"D done; {time.time() - t0:.1f} s", flush=True)


def main() -> int:
    t0 = time.time()
    record = sys.argv[1] if len(sys.argv) > 1 else None
    part_c(record)
    part_b(8, 1500)
    part_a(7)
    part_d(((2, 12), (3, 16), (4, 10), (5, 8), (6, 6)))
    print("counts:")
    for k in sorted(COUNT):
        print(f"  {k}: {COUNT[k]}")
    print(f"failures: {len(FAIL)}; total {time.time() - t0:.1f} s")
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
