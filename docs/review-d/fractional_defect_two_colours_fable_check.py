"""Referee's own test of PROOF.md (fractional defect, two colours). Imports nothing from the problem folder.

Usage: python referee_check.py [N_EXHAUSTIVE=8] [BOARD_TO=13]
Exact arithmetic only (int, Fraction).
"""

import random
import sys
import time
from fractions import Fraction as F
from itertools import combinations

T0 = time.time()
FAILS = []


def fail(msg):
    FAILS.append(msg)
    if len(FAILS) <= 20:
        print("FAIL:", msg, flush=True)


# ---------------------------------------------------------------- definitions (source, eq. (1), k = 2)
def defect_def(adj, r, v):
    """sum over neighbours w and both colours of the smaller share."""
    return sum(min(r[v], r[w]) + min(1 - r[v], 1 - r[w]) for w in adj[v])


# sanity of my reading of the definition against the source: Lemma 10 board has defect 38/13
def board_adj(m, n):
    cells = [(i, j) for i in range(m) for j in range(n)]
    return {c: [d for d in cells if d != c and (d[0] == c[0] or d[1] == c[1])] for c in cells}


def board_max_defect(M):
    m, n = len(M), len(M[0])
    adj = board_adj(m, n)
    r = {(i, j): M[i][j] for i in range(m) for j in range(n)}
    return max(defect_def(adj, r, c) for c in adj)


SRC = [[0, F(8, 13), 0], [0, 0, F(8, 13)], [1, F(11, 13), 0], [1, 0, F(11, 13)], [F(6, 13), 1, 1]]
if board_max_defect(SRC) != F(38, 13):
    fail(f"source Lemma 10 board: my defect {board_max_defect(SRC)} != 38/13")
# source Prop. 2 fan colouring: defect 2k/(k+1), k = floor(n/3)
for n in range(3, 13):
    k = n // 3
    x = F(2, k + 1)
    adj = {i: [j for j in (i - 1, i + 1) if 1 <= j <= n] + [0] for i in range(1, n + 1)}
    adj[0] = list(range(1, n + 1))
    r = {0: F(1)} | {i: (x if i % 3 == 0 else F(0)) for i in range(1, n + 1)}
    if max(defect_def(adj, r, v) for v in adj) != F(2 * k, k + 1):
        fail(f"source fan F_{n}")
print("definition sanity (source Lemma 10 board = 38/13, source fans): done", flush=True)


# ---------------------------------------------------------------- section 1
def cross(e, f):
    (a, b), (c, d) = e, f
    return a < c < b < d or c < a < d < b


def bfs(n, adj):
    d = {0: 0}
    queue = [0]
    for x in queue:
        for y in adj[x]:
            if y not in d:
                d[y] = d[x] + 1
                queue.append(y)
    return d


STAT = {"graphs": 0, "full": 0, "tie": 0, "max_gap_num": None, "l3_child_between": 0, "tiebreak_needed": 0}


def test_graph(n, edges):
    adj = {v: [] for v in range(n)}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    d = bfs(n, adj)
    if len(d) < n:
        return False
    STAT["graphs"] += 1
    # Lemma 1
    for a, b in edges:
        lo, hi = min(a, b), max(a, b)
        for x in range(lo + 1, hi):
            if d[x] < min(d[a], d[b]) + 1:
                fail(f"Lemma 1 {edges} edge {(a, b)} x={x}")
    child = {v: [x for x in adj[v] if d[x] == d[v] + 1] for v in range(n)}
    same = {v: [x for x in adj[v] if d[x] == d[v]] for v in range(n)}
    # Lemma 2
    for v in range(n):
        lower = [x for x in same[v] if x < v]
        upper = [x for x in same[v] if x > v]
        if len(lower) > 1 or len(upper) > 1:
            fail(f"Lemma 2 count {edges} v={v}")
        if upper and any(x >= upper[0] for x in child[v]):
            fail(f"Lemma 2 upper {edges} v={v}")
        if lower and any(x <= lower[0] for x in child[v]):
            fail(f"Lemma 2 lower {edges} v={v}")
    key = {y: min([y] + child[y]) for y in range(n)}
    order = sorted(range(n), key=lambda y: (key[y], y))
    rk = {y: i + 1 for i, y in enumerate(order)}
    D = max(len(adj[v]) for v in range(n))
    K = 2 * D + 2
    s = {y: F(1, 4 * D * K ** (n - rk[y])) for y in range(n)}
    if not all(0 < s[y] <= F(1, 4 * D) for y in s):
        fail("(2) range")
    r = {y: (s[y] if d[y] % 2 == 0 else 1 - s[y]) for y in range(n)}
    for a, b in edges:
        ov = min(r[a], r[b]) + min(1 - r[a], 1 - r[b])
        if ov != 1 - abs(r[a] - r[b]):
            fail("(1)")
        want = 1 - abs(s[a] - s[b]) if d[a] == d[b] else s[a] + s[b]
        if abs(d[a] - d[b]) > 1 or ov != want:
            fail(f"overlap formula {edges}")
    for v in range(n):
        df = defect_def(adj, r, v)
        if not df < 2:
            fail(f"THEOREM 1 colouring: defect {df} >= 2 at v={v}, {edges}")
        if len(same[v]) < 2:
            if df > F(3, 2):
                fail(f"non-full bound 3/2 {edges} v={v}")
            continue
        STAT["full"] += 1
        u, w = sorted(same[v])
        if not u < v < w:
            fail("full shape")
        other = [x for x in adj[v] if d[x] != d[v]]
        # Lemma 3 as stated: v << w and x << w
        for x in [v] + other:
            if not (key[x], x) < (key[w], w):
                fail(f"Lemma 3 {edges} v={v} x={x} w={w}")
            if key[x] == key[w]:
                STAT["tie"] += 1
                if x > w:
                    fail("tie with x > w")
        # the step 'key(w) > v' and 'no child of w strictly between v and x'
        if not key[w] > v:
            fail(f"key(w) > v {edges}")
        for x in child[v]:
            if v < x < w:
                STAT["l3_child_between"] += 1
                if any(v < y < x for y in child[w]):
                    fail("child of w between v and x")
        b = len(other)
        if b > D - 2:
            fail("b <= D-2")
        if any(s[x] > s[w] / K for x in [v] + other):
            fail("s <= s(w)/K")
        mid = 1 + (1 - s[w] + s[v]) + sum(s[v] + s[x] for x in other)
        bound = 2 - s[w] * (1 - F(1 + 2 * b, K))
        if not (df <= mid <= bound < 2):
            fail(f"(3) {edges} v={v}")
    return True


def noncrossing_graphs(n):
    chords = list(combinations(range(n), 2))

    def rec(i, chosen):
        if i == len(chords):
            yield list(chosen)
            return
        yield from rec(i + 1, chosen)
        e = chords[i]
        if not any(cross(e, f) for f in chosen):
            chosen.append(e)
            yield from rec(i + 1, chosen)
            chosen.pop()

    yield from rec(0, [])


N_EX = int(sys.argv[1]) if len(sys.argv) > 1 else 8
for n in range(2, N_EX + 1):
    tot = con = 0
    for edges in noncrossing_graphs(n):
        tot += 1
        con += test_graph(n, edges)
    print(f"n={n}: {tot} non-crossing chord graphs, {con} connected, all tested  [{time.time() - T0:.1f}s]", flush=True)

rng = random.Random(11)


def random_triangulation(points):
    if len(points) < 3:
        return []
    t = rng.randrange(1, len(points) - 1)
    return [(points[0], points[t]), (points[t], points[-1])] + random_triangulation(points[: t + 1]) + random_triangulation(points[t:])


def fan_like(n):
    # hub somewhere, path around: stresses many full vertices
    h = rng.randrange(n)
    es = {(min(i, (i + 1) % n), max(i, (i + 1) % n)) for i in range(n)}
    es |= {(min(h, i), max(h, i)) for i in range(n) if i != h}
    return sorted(es)


rand = 0
for trial in range(3000):
    n = rng.randrange(9, 41)
    if trial % 10 == 0:
        edges = fan_like(n)
    else:
        edges = sorted(set(random_triangulation(list(range(n))) + [(0, n - 1)]))
        keep = (1.0, 0.95, 0.85, 0.7)[trial % 4]
        edges = [e for e in edges if rng.random() < keep]
    rand += test_graph(n, edges)
print(f"random: {rand} connected graphs with 9..40 vertices tested  [{time.time() - T0:.1f}s]", flush=True)
print("section 1 stats:", STAT, flush=True)

# ---------------------------------------------------------------- section 2
H = F(1, 2)


def sums(M):
    return [sum(row) for row in M], [sum(col) for col in zip(*M)]


def prop_P(M):
    m, n = len(M), len(M[0])
    if any(not 0 <= x <= 1 for row in M for x in row):
        return False
    rho, sig = sums(M)
    a = board_max_defect(M) < F(m + n, 2) - 1
    b = all(abs(x - F(n, 2)) < F(3, 2) for x in rho) and all(abs(x - F(m, 2)) < F(3, 2) for x in sig)
    c = sum(abs(x - F(n, 2)) < H for x in rho) >= (m + 1) // 2 and sum(abs(x - F(m, 2)) < H for x in sig) >= (n + 1) // 2
    return a and b and c


BASE = [[F(x, 69) for x in row] for row in ([1, 69, 1, 4, 69], [69, 1, 69, 11, 28], [0, 0, 0, 69, 69])]
rho, sig = sums(BASE)
print("Lemma 4: max defect", board_max_defect(BASE), "| row sums*69", [x * 69 for x in rho], "| col sums*69", [x * 69 for x in sig])
print("  balanced rows (1-based):", [i + 1 for i, x in enumerate(rho) if abs(x - F(5, 2)) < H],
      "| balanced cols:", [j + 1 for j, x in enumerate(sig) if abs(x - F(3, 2)) < H], "| P(3,5):", prop_P(BASE))
if board_max_defect(BASE) != F(206, 69) or not prop_P(BASE):
    fail("Lemma 4")
if [x * 69 for x in rho] != [144, 178, 138] or [x * 69 for x in sig] != [70, 70, 70, 84, 166]:
    fail("Lemma 4 sums")

L5 = {"applications": 0, "max_halvings": 0, "plain_already_P": 0}


def lemma5_all(M, limit=None):
    """Apply the construction of Lemma 5 for every admissible R and every perturbed row; return the list of results."""
    m, n = len(M), len(M[0])
    assert prop_P(M)
    rho, _ = sums(M)
    bal = [i for i in range(m) if abs(rho[i] - F(n, 2)) < H]
    out = []
    choices = list(combinations(bal, (m + 1) // 2))
    if limit and len(choices) > limit:
        choices = rng.sample(choices, limit)
    for R in choices:
        plain = [row + [F(int(i in R)), F(int(i not in R))] for i, row in enumerate(M)]
        adj = board_adj(m, n + 2)
        r = {(i, j): plain[i][j] for i in range(m) for j in range(n + 2)}
        adj0 = board_adj(m, n)
        r0 = {(i, j): M[i][j] for i in range(m) for j in range(n)}
        bound = F(m + n, 2)
        for i in range(m):
            for j in range(n):
                if defect_def(adj, r, (i, j)) != defect_def(adj0, r0, (i, j)) + 1:
                    fail("Lemma 5 old cell + 1")
            inR = i in R
            d1 = defect_def(adj, r, (i, n))
            d2 = defect_def(adj, r, (i, n + 1))
            w1 = rho[i] + F(m + 1, 2) - 1 if inR else n - rho[i] + F(m - 1, 2) - 1
            w2 = n - rho[i] + F(m + 1, 2) - 1 if inR else rho[i] + F(m - 1, 2) - 1
            if (d1, d2) != (w1, w2):
                fail(f"Lemma 5 four defects m={m} n={n} R={R} i={i}")
            if not (d1 < bound and d2 < bound):
                fail("Lemma 5 new defects below bound")
        r2, s2 = sums(plain)
        if s2[n:] != [F(m + 1, 2), F(m - 1, 2)]:
            fail("Lemma 5 new column sums")
        if prop_P(plain):
            L5["plain_already_P"] += 1
        rows_to_perturb = R if limit is None else [rng.choice(R)]
        for i0 in rows_to_perturb:
            e, k = H, 1
            while True:
                Mp = [row[:] for row in plain]
                Mp[i0][n], Mp[i0][n + 1] = 1 - e, e
                if prop_P(Mp):
                    break
                e /= 2
                k += 1
                if k > 200:
                    fail(f"Lemma 5: no e found m={m} n={n} R={R} row={i0}")
                    break
            L5["applications"] += 1
            L5["max_halvings"] = max(L5["max_halvings"], k)
            out.append(Mp)
    return out


def T(M):
    return [list(c) for c in zip(*M)]


BOARD_TO = int(sys.argv[2]) if len(sys.argv) > 2 else 13
have = {(3, 5): [BASE]}
frontier = [(3, 5)]
while frontier:
    m, n = frontier.pop(0)
    for M in have[(m, n)][:2]:
        full = (m * n <= 35)
        res = lemma5_all(M, limit=None if full else 3)
        if n + 2 <= BOARD_TO:
            if (m, n + 2) not in have:
                have[(m, n + 2)] = []
                frontier.append((m, n + 2))
            have[(m, n + 2)] += res[:3]
        # transpose route: P(m,n) -> P(n,m) -> P(n, m+2) -> transpose -> P(m+2, n)
        Mt = T(M)
        if not prop_P(Mt):
            fail("transpose keeps P")
        if m + 2 <= BOARD_TO:
            res2 = [T(X) for X in lemma5_all(Mt, limit=None if full else 3)]
            for X in res2:
                if not prop_P(X):
                    fail("transpose of Lemma 5 result")
            if (m + 2, n) not in have:
                have[(m + 2, n)] = []
                frontier.append((m + 2, n))
            have[(m + 2, n)] += res2[:3]
want = {(m, n) for m in range(3, BOARD_TO + 1, 2) for n in range(5, BOARD_TO + 1, 2)}
if set(have) != want:
    fail(f"induction does not reach {sorted(want - set(have))}")
for (m, n), Ms in sorted(have.items()):
    for M in Ms:
        if not (prop_P(M) and board_max_defect(M) < F(m + n, 2) - 1 and board_max_defect(T(M)) < F(m + n, 2) - 1):
            fail(f"Theorem 2 at {(m, n)}")
print(f"Theorem 2: boards with P(m,n) built for all odd 3<=m<={BOARD_TO}, 5<=n<={BOARD_TO} ({len(have)} sizes; transposes give n=3, m>=5)")

# Lemma 5 on perturbed P-matrices (hypothesis used only through P)
pert = 0
pool = [M for Ms in have.values() for M in Ms if len(M) * len(M[0]) <= 45]
for trial in range(4000):
    M = [row[:] for row in rng.choice(pool)]
    for _ in range(rng.randrange(1, 6)):
        i, j = rng.randrange(len(M)), rng.randrange(len(M[0]))
        M[i][j] = min(F(1), max(F(0), M[i][j] + F(rng.randrange(-40, 41), 400)))
    if prop_P(M):
        pert += 1
        lemma5_all(M, limit=2)
print(f"Lemma 5 on {pert} randomly perturbed matrices that still have P: done")
print("Lemma 5 stats:", L5)
print(f"TOTAL FAILS: {len(FAILS)}   run time {time.time() - T0:.1f}s")
sys.exit(1 if FAILS else 0)
