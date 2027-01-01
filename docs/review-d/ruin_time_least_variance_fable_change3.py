"""Task H1b, part 3: ruin_time_least_variance, the changed sentences.

Own code, exact arithmetic (int, fractions.Fraction).  Nothing is imported from
the repository.  Everything is computed from the rules of the game and the
definitions of PROOF_CONVEX.md (r_h, closest pair, tight pair, the groups).

  A. Lemma 1 on states that are NOT sorted (player by player): going down from
     the largest Q, r_g Phi(x + c) is the same for every closest pair c; where
     the case g = 0 compares two states that are the same multiset but different
     vectors, the symmetry of Phi at larger Q is what is used; Phi is symmetric.
  B. Section 4: f_t = E min(T*, t) from the rule of one round, the same for
     every closest pair; f_(t+1) = 1 + max_p D_p f_t / 2 (this is (6));
     E min(T, t) <= f_t for strategies that use the round, the past and a coin,
     by the induction step (condition on the first round) and, separately, by
     going through all coin sequences; linearity between whole numbers.
  C. Case E2 (both sides of the mirror image): every step is g-tight, the
     difference below j is >= g always and >= g + 1 for m >= 2, the paths end
     where the text says, and the formulas for Phi(y), B and E_p(x) hold.
  D. PROOF.md, section 1: E[(Q_(t+1) - 2(t+1))^2 | past] = (Q_t - 2t)^2 + 4 d^2,
     which is (3) of the source as read in the authors' offprint.
"""
import itertools
import sys
import time
from fractions import Fraction

T0 = time.time()
checks = 0
fails = 0


def ok(cond, msg):
    global checks, fails
    checks += 1
    if not cond:
        fails += 1
        if fails <= 20:
            print("FAIL:", msg)


US = (Fraction(2), Fraction(3, 2), Fraction(7, 3))      # values of e^theta


def C(k):
    return tuple((u ** k + u ** (-k)) / 2 for u in US)


def r(h):
    a, b = C(h), C(h + 2)
    return tuple(x / y for x, y in zip(a, b))


def mul(a, b):
    return tuple(x * y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def power(a, e):
    out = ONE
    for _ in range(e):
        out = mul(out, a)
    return out


ONE = tuple(Fraction(1) for _ in US)
TWO_C2 = tuple(2 * c for c in C(2))
ok(r(-1) == ONE and r(0) == tuple(1 / c for c in C(2)) and r(-2) == C(2), "r_(-1), r_0, r_(-2)")


def alive(x):
    return [u for u in range(len(x)) if x[u] > 0]


def is_final(x):
    return len(alive(x)) <= 1


def m_of(x):
    al = alive(x)
    return min(abs(x[a] - x[b]) for a in al for b in al if a != b)


def closest_pairs(x):
    """Ordered pairs (u, v), richer first (both orders if equal)."""
    g = m_of(x)
    al = alive(x)
    return g, [(u, v) for u in al for v in al if u != v and x[u] - x[v] == g]


def play(x, u, v):
    y = list(x)
    y[u] += 1
    y[v] -= 1
    return tuple(y)


def Qsum(x):
    return sum(a * a for a in x)


def compositions(N, K):
    if K == 1:
        yield (N,)
        return
    for a in range(N + 1):
        for rest in compositions(N - a, K - 1):
            yield (a,) + rest


# ---------------------------------------------------------------- A
print("A. Lemma 1 on unsorted states")
tot_states = 0
tot_pairs = 0
sym_used = 0          # g = 0, same fortune, x + c and x + c' different as vectors
four_players = 0
for K, N in [(2, 9), (3, 9), (4, 8), (5, 7), (6, 6)]:
    states = sorted(compositions(N, K), key=Qsum, reverse=True)
    Phi = {}
    good = True
    for x in states:
        if is_final(x):
            Phi[x] = ONE
            continue
        # induction hypothesis: Phi is defined at every state with a larger Q, and
        # it is symmetric there
        g, cps = closest_pairs(x)
        vals = set()
        for (u, v) in cps:
            nx = play(x, u, v)
            good &= Qsum(nx) >= Qsum(x) + 2 and nx in Phi
            good &= Phi[nx] == Phi[tuple(sorted(nx, reverse=True))]     # symmetric at larger Q
            vals.add(mul(r(g), Phi[nx]))
        good &= len(vals) == 1
        if g == 0:
            for (u, v), (u2, v2) in itertools.combinations(cps, 2):
                if x[u] == x[u2]:
                    a, b = play(x, u, v), play(x, u2, v2)
                    good &= sorted(a) == sorted(b)
                    if a != b:
                        sym_used += 1
                else:
                    four_players += 1
                    good &= len({u, v, u2, v2}) == 4
                    # c' has the difference 0 in x + c, and the other way round
                    a, b = play(x, u, v), play(x, u2, v2)
                    good &= play(a, u2, v2) == play(b, u, v)
                    good &= (u2, v2) in closest_pairs(a)[1] and (u, v) in closest_pairs(b)[1]
        tot_pairs += len(cps)
        Phi[x] = next(iter(vals))
        tot_states += 1
    # Phi is symmetric everywhere
    for x in states:
        good &= Phi[x] == Phi[tuple(sorted(x, reverse=True))]
    # (5) for every closest pair
    for x in states:
        if not is_final(x):
            g, cps = closest_pairs(x)
            for (u, v) in cps:
                good &= add(Phi[play(x, u, v)], Phi[play(x, v, u)]) == mul(TWO_C2, Phi[x])
    ok(good, f"Lemma 1, K={K}, N={N}")
print(f"  {tot_states} states that are not final (K = 2..6, N = 6..9, players numbered), {tot_pairs} closest pairs:")
print(f"  one value of r_g Phi(x + c) at each; g = 0 with equal fortunes and x + c != x + c' as vectors"
      f" (symmetry needed): {sym_used} pairs of pairs; g = 0 with four players: {four_players}")
ok(sym_used > 0 and four_players > 0, "both kinds of the case g = 0 occur")

# a wrong rule must be noticed: pairs with the difference g + 1 counted as closest too
bad = 0
for K, N in [(3, 7), (4, 7)]:
    states = sorted(compositions(N, K), key=Qsum, reverse=True)
    Phi = {}
    for x in states:
        if is_final(x):
            Phi[x] = ONE
            continue
        g = m_of(x)
        al = alive(x)
        vals = {mul(r(x[u] - x[v]), Phi[play(x, u, v)]) for u in al for v in al
                if u != v and 0 <= x[u] - x[v] <= g + 1}
        bad += len(vals) > 1
        Phi[x] = sorted(vals)[0]
ok(bad > 0, "the wrong rule is noticed")
print(f"  wrong rule (pairs with the difference g + 1 taken as closest too): {bad} states with two values, as it must be")

# ---------------------------------------------------------------- sorted states
def norm(x):
    return tuple(sorted((a for a in x if a > 0), reverse=True))


def partitions(N, maxpart=None):
    if maxpart is None:
        maxpart = N
    if N == 0:
        yield ()
        return
    for a in range(min(N, maxpart), 0, -1):
        for rest in partitions(N - a, a):
            yield (a,) + rest


PHI = {}


def build_phi(N):
    good = True
    for x in sorted(partitions(N), key=Qsum, reverse=True):
        if len(x) == 1:
            PHI[x] = ONE
            continue
        g, cps = closest_pairs(x)
        vals = {mul(r(g), PHI[norm(play(x, u, v))]) for (u, v) in cps}
        good &= len(vals) == 1
        PHI[x] = next(iter(vals))
    return good


def phi(x):
    return PHI[norm(x)]


# ---------------------------------------------------------------- B
print("B. Section 4: the induction on t")
NMAX_B = 11
TMAX = 60
all_states = [x for N in range(2, NMAX_B + 1) for x in partitions(N)]
f = [{x: Fraction(0) for x in all_states}]
good_f = True
good_6 = True
for t in range(TMAX):
    prev = f[-1]
    cur = {}
    for x in all_states:
        if len(x) == 1:
            cur[x] = Fraction(0)
            continue
        g, cps = closest_pairs(x)
        vals = {1 + (prev[norm(play(x, u, v))] + prev[norm(play(x, v, u))]) / 2 for (u, v) in cps}
        good_f &= len(vals) == 1
        cur[x] = next(iter(vals))
        best = max(1 + (prev[norm(play(x, u, v))] + prev[norm(play(x, v, u))]) / 2
                   for u in range(len(x)) for v in range(u + 1, len(x)))
        good_6 &= best == cur[x]              # f_(t+1) = 1 + max_p D_p f_t / 2, i.e. (6)
    f.append(cur)
ok(good_f, "f_(t+1) = 1 + D_c f_t / 2 for every closest pair")
ok(good_6, "(6): the closest pair has the largest D_p f_t")
ok(all(f[0][x] == 0 for x in all_states), "base case f_0 = 0")
ok(all(f[t][x] == 0 for t in range(TMAX + 1) for x in all_states if len(x) == 1), "f_t = 0 at final states")
print(f"  {len(all_states)} states with 2 to {NMAX_B} units, t <= {TMAX}: f_(t+1) from every closest pair,"
      f" and f_(t+1) = 1 + max_p D_p f_t / 2")


# strategies: a function (state, round, memory) -> list of (probability, (u, v)),
# and the memory after the round.  The state is kept sorted; the pair is given by
# places in the sorted state.
def s_closest(x, rnd, mem):
    g, cps = closest_pairs(x)
    return [(Fraction(1), cps[0])]


def s_largest(x, rnd, mem):
    return [(Fraction(1), (0, 1))]


def s_smallest(x, rnd, mem):
    return [(Fraction(1), (len(x) - 2, len(x) - 1))]


def s_farthest(x, rnd, mem):
    return [(Fraction(1), (0, len(x) - 1))]


def s_parity(x, rnd, mem):          # uses the number of the round
    return s_closest(x, rnd, mem) if rnd % 2 == 0 else s_largest(x, rnd, mem)


def s_lastcoin(x, rnd, mem):        # uses the past: the last flip
    return s_largest(x, rnd, mem) if mem == 1 else s_closest(x, rnd, mem)


def s_count(x, rnd, mem):           # uses the past: how often the richer one has won so far
    return s_smallest(x, rnd, mem) if mem % 3 == 2 else s_closest(x, rnd, mem)


def s_coin(x, rnd, mem):            # extra randomness
    g, cps = closest_pairs(x)
    pairs = [(u, v) for u in range(len(x)) for v in range(u + 1, len(x))]
    out = [(Fraction(1, 3), cps[0])]
    out += [(Fraction(2, 3) / len(pairs), p) for p in pairs]
    return out


def mem_none(mem, richer_won):
    return 0


def mem_last(mem, richer_won):
    return 1 if richer_won else 0


def mem_count(mem, richer_won):
    return mem + (1 if richer_won else 0)


STRATS = [("largest two", s_largest, mem_none), ("smallest two", s_smallest, mem_none),
          ("richest against poorest", s_farthest, mem_none), ("by the parity of the round", s_parity, mem_none),
          ("by the last flip", s_lastcoin, mem_last), ("by a count over the past", s_count, mem_count),
          ("with a coin", s_coin, mem_none)]


def value(strat, memf, x0, t):
    """E min(T, t) by conditioning on the first round, again and again."""
    cache = {}

    def val(rnd, x, mem):
        if len(x) == 1 or rnd == t:
            return Fraction(0)
        key = (rnd, x, mem)
        if key in cache:
            return cache[key]
        tot = Fraction(1)
        for prob, (u, v) in strat(x, rnd, mem):
            up = norm(play(x, u, v))
            dn = norm(play(x, v, u))
            tot += prob * (val(rnd + 1, up, memf(mem, True)) + val(rnd + 1, dn, memf(mem, False))) / 2
        cache[key] = tot
        return tot

    return val(0, x0, 0)


small_states = [x for N in range(2, 9) for x in partitions(N) if len(x) >= 2]
for name, strat, memf in STRATS:
    good = True
    strict = 0
    for x in small_states:
        for t in (1, 2, 3, 5, 8, 13, 21):
            v = value(strat, memf, x, t)
            good &= v <= f[t][x]
            strict += v < f[t][x]
    ok(good, f"E min(T, t) <= f_t for the strategy '{name}'")
    print(f"  strategy {name}: E min(T, t) <= f_t at {len(small_states)} states and 7 values of t"
          f" (smaller in {strict} cases)")
ok(all(value(s_closest, mem_none, x, t) == f[t][x] for x in small_states for t in (1, 4, 9, 20)),
   "the closest pair gives f_t")


# straight from the rules: all coin sequences
def brute(strat_det, memf, x0, t):
    tot = 0
    for coins in itertools.product((0, 1), repeat=t):
        x, mem, played = x0, 0, 0
        for rnd in range(t):
            if len(x) == 1:
                break
            (u, v) = strat_det(x, rnd, mem)[0][1]
            richer_won = coins[rnd] == 1
            x = norm(play(x, u, v) if richer_won else play(x, v, u))
            mem = memf(mem, richer_won)
            played += 1
        tot += played
    return Fraction(tot, 2 ** t)


good = True
cnt = 0
for x in [(2, 2, 1), (3, 2, 1), (2, 2, 2), (4, 2, 1, 1), (3, 3, 2), (5, 2, 1), (2, 2, 2, 2), (4, 3, 1, 1)]:
    for t in (3, 6, 10):
        good &= brute(s_closest, mem_none, x, t) == f[t][x]
        for name, strat, memf in STRATS[:6]:
            b = brute(strat, memf, x, t)
            good &= b == value(strat, memf, x, t) and b <= f[t][x]
            cnt += 1
ok(good, "all coin sequences")
print(f"  all coin sequences of the lengths 3, 6, 10 from 8 states: the same numbers ({cnt} cases)")

# between whole numbers: E min(T*, k + 1/2) = (f_k + f_(k+1))/2
good = True
for x in [(2, 2, 1), (3, 3, 2), (4, 2, 1, 1)]:
    for k in (2, 5, 9):
        tot = Fraction(0)
        for coins in itertools.product((0, 1), repeat=k + 1):
            y, played = x, 0
            for rnd in range(k + 1):
                if len(y) == 1:
                    break
                (u, v) = s_closest(y, rnd, 0)[0][1]
                y = norm(play(y, u, v) if coins[rnd] else play(y, v, u))
                played += 1
            # T >= played; T = played if the game is over, else T >= k + 1
            tot += min(Fraction(played) if len(y) == 1 or played <= k else Fraction(k + 1), Fraction(2 * k + 1, 2))
        good &= tot / 2 ** (k + 1) == (f[k][x] + f[k + 1][x]) / 2
ok(good, "linear between whole numbers")
print("  E min(T*, k + 1/2) = (f_k + f_(k+1))/2 at 9 cases")

# ---------------------------------------------------------------- C
print("C. Case E2 of Lemma 5")
NMAX_C = 20
good_phi = all(build_phi(N) for N in range(1, NMAX_C + 1))
ok(good_phi, "Phi on sorted states")


def tight(s, u, v, h):
    if s[u] - s[v] != h:
        return False
    al = alive(s)
    if any(abs(s[a] - s[b]) < h for a in al for b in al if a != b):
        return False
    if h >= 0 and not (s[u] > 0 and s[v] > 0):
        return False
    return True


def E_p(x, i, j):
    return sub(add(phi(play(x, i, j)), phi(play(x, j, i))), mul(TWO_C2, phi(x)))


stats = {}


def bump(key):
    stats[key] = stats.get(key, 0) + 1


def classify(x, i, j):
    """Returns (case, data).  x is a vector with positive entries, x_i >= x_j."""
    K = len(x)
    g = m_of(x)
    q = x[i] - x[j]
    if q == g:
        return "closest", None
    _, cps = closest_pairs(x)
    if g >= 1:
        for l in range(K):
            if x[j] < x[l] < x[i] and (x[i] - x[l] == g or x[l] - x[j] == g):
                return "A", None
    if g == 0:
        R1 = [w for w in range(K) if w != i and x[w] == x[i]]
        R2 = [v for v in range(K) if v != j and x[v] == x[j]]
    else:
        R1, R2 = [], []
        k = 1
        while True:
            nxt = [w for w in range(K) if x[w] == x[i] + k * g]
            if not nxt:
                break
            R1.append(nxt[0])
            k += 1
        k = 1
        while x[j] - k * g >= 1:
            nxt = [v for v in range(K) if x[v] == x[j] - k * g]
            if not nxt:
                break
            R2.append(nxt[0])
            k += 1
    G1, G2 = {i} | set(R1), {j} | set(R2)
    for (a, b) in cps:
        if a not in G1 | G2 and b not in G1 | G2:
            return "B", None
    inside = all(({a, b} <= G1) or ({a, b} <= G2) for (a, b) in cps)
    if q == g + 1:
        return "C", (inside,)
    if len(R1) >= 2 or len(R2) >= 2:
        return "D", (inside,)
    mid = sorted((l for l in range(K) if x[j] < x[l] < x[i]), key=lambda l: -x[l])
    chain = [i] + mid + [j]
    y = play(x, j, i)
    e = [None] + [y[chain[k - 1]] - y[chain[k]] for k in range(1, len(chain))]
    return "E", (inside, R1, R2, chain, e, y, g)


def below_j(s, x, j):
    vals = [s[b] for b in range(len(x)) if b != j and x[b] <= x[j] and s[b] > 0]
    return None if not vals else s[j] - max(vals)


def above_i(s, x, i):
    vals = [s[a] for a in range(len(x)) if a != i and x[a] >= x[i] and s[a] > 0]
    return None if not vals else min(vals) - s[i]


def neighbours_not_smaller(s, y, skip):
    """No difference of neighbours (in the order of y) is smaller in s than in y,
    except for the pairs in skip."""
    order = sorted(alive(y), key=lambda a: -y[a])
    for a, b in zip(order, order[1:]):
        if (a, b) in skip or (b, a) in skip:
            continue
        if s[a] - s[b] < y[a] - y[b]:
            return False
    return True


def e2_here(x, i, j, data, chosen=True):
    inside, R1, R2, chain, e, y, g = data
    m = len(chain) - 1
    w = R1[0]
    good = True
    tag = "here" if chosen else "not chosen"
    if chosen and m >= 2:
        good &= not R2                       # "For m >= 2, R2 is empty by the choice of the side"
    xp = play(x, w, i)                       # x' = x + e_w - e_i
    rg, rg1 = r(g), r(g - 1)
    # the difference below j in y: g + 1 if R2 is not empty, at least g + 2 if it is empty
    bj = below_j(y, x, j)
    if bj is not None:
        good &= (bj == g + 1) if R2 else (bj >= g + 2)
    # bullet 1: from y play (l_(m-1), l_m), ..., (l_0, l_1)
    s = y
    ge1 = True
    for k in range(m, 0, -1):
        a, b = chain[k - 1], chain[k]
        if k < m:
            good &= s == play(y, chain[k], j)            # y + e_(l_k) - e_j
            good &= s[a] - s[b] == e[k] - 1 == g
            d = below_j(s, x, j)
            if d is not None:
                good &= d >= g                           # the new sentence
                ge1 &= d >= g + 1
            nb = [b2 for b2 in range(len(x)) if b2 != j and x[b2] <= x[j] and s[b2] > 0]
            skip = {(a, b)} | {(j, b2) for b2 in nb}
            good &= neighbours_not_smaller(s, y, skip)
        good &= tight(s, a, b, g)
        s = play(s, a, b)
    good &= s == x
    if chosen and m >= 2:
        good &= ge1                                       # ">= g + 1 after that", R2 empty
    good &= tight(x, w, i, g)
    good &= phi(x) == mul(rg, phi(xp))
    good &= phi(y) == mul(power(rg, m + 1), phi(xp))
    # bullet 2: the same pairs from y + c, c = (w, i)
    s = play(y, w, i)
    B = phi(s)
    good2 = True
    for k in range(m, 0, -1):
        a, b = chain[k - 1], chain[k]
        good2 &= tight(s, a, b, g - 1 if k == 1 else g)
        s = play(s, a, b)
    good2 &= s == xp
    good2 &= B == mul(mul(power(rg, m - 1), rg1), phi(xp))
    A = phi(play(xp, i, j))
    formula = E_p(x, i, j) == add(mul(rg, E_p(xp, i, j)),
                                  mul(sub(rg1, rg), sub(A, mul(power(rg, m), phi(xp)))))
    bump((tag, "m=1" if m == 1 else "m>=2", "g=0" if g == 0 else "g>=1", "R2" if R2 else "no R2"))
    return good, good2, formula, ge1


def e2_mirror(x, i, j, data):
    inside, R1, R2, chain, e, y, g = data
    m = len(chain) - 1
    v = R2[0]
    good = True
    if m >= 2:
        good &= not R1
    xp = play(x, j, v)                       # x' = x + e_j - e_v
    rg, rg1 = r(g), r(g - 1)
    ai = above_i(y, x, i)
    if ai is not None:
        good &= (ai == g + 1) if R1 else (ai >= g + 2)
    s = y
    ge1 = True
    for k in range(1, m + 1):
        a, b = chain[k - 1], chain[k]
        if k > 1:
            good &= s == play(y, i, chain[k - 1])        # y + e_i - e_(l_(k-1))
            good &= s[a] - s[b] == e[k] - 1 == g
            d = above_i(s, x, i)
            if d is not None:
                good &= d >= g
                ge1 &= d >= g + 1
        good &= tight(s, a, b, g)
        s = play(s, a, b)
    good &= s == x
    if m >= 2:
        good &= ge1
    good &= tight(x, j, v, g)
    good &= phi(x) == mul(rg, phi(xp))
    good &= phi(y) == mul(power(rg, m + 1), phi(xp))
    s = play(y, j, v)
    B = phi(s)
    for k in range(1, m + 1):
        a, b = chain[k - 1], chain[k]
        good &= tight(s, a, b, g - 1 if k == m else g)
        s = play(s, a, b)
    good &= s == xp
    good &= B == mul(mul(power(rg, m - 1), rg1), phi(xp))
    A = phi(play(xp, i, j))
    good &= E_p(x, i, j) == add(mul(rg, E_p(xp, i, j)),
                                mul(sub(rg1, rg), sub(A, mul(power(rg, m), phi(xp)))))
    bump(("mirror", "m=1" if m == 1 else "m>=2", "g=0" if g == 0 else "g>=1", "R1" if R1 else "no R1"))
    return good


cases = {}
good_all = True
good_inside = True
nc = {"n": 0, "bullet1": 0, "ge1": 0, "bullet2": 0, "formula": 0}
for N in range(3, NMAX_C + 1):
    for x in partitions(N):
        K = len(x)
        if K < 2:
            continue
        for i in range(K):
            for j in range(K):
                if i == j or x[i] < x[j] or (x[i] == x[j] and i > j):
                    continue
                case, data = classify(x, i, j)
                if case in ("C", "D", "E"):
                    good_inside &= data[0]
                if case != "E":
                    cases[case] = cases.get(case, 0) + 1
                    continue
                inside, R1, R2, chain, e, y, g = data
                m = len(chain) - 1
                n1, l1 = len(R1), len(R2)
                good_inside &= (n1 >= 1 or l1 >= 1)
                if n1 == 1 and l1 == 1:
                    side = "mirror" if (e[m] == g and e[1] >= g + 1) else "here"
                elif n1 == 1:
                    side = "here"
                else:
                    side = "mirror"
                if side == "here":
                    if m >= 2 and e[1] == g:
                        sub_case = "E1"
                    elif e[m] == g and all(e[k] == g + 1 for k in range(1, m)):
                        sub_case = "E2"
                    else:
                        sub_case = "E3"
                else:
                    if m >= 2 and e[m] == g:
                        sub_case = "E1"
                    elif e[1] == g and all(e[k] == g + 1 for k in range(2, m + 1)):
                        sub_case = "E2"
                    else:
                        sub_case = "E3"
                cases[sub_case + " " + side] = cases.get(sub_case + " " + side, 0) + 1
                if sub_case == "E2":
                    if side == "here":
                        a1, a2, a3, _ = e2_here(x, i, j, data)
                        good_all &= a1 and a2 and a3
                    else:
                        good_all &= e2_mirror(x, i, j, data)
                # for information: the side that was NOT chosen
                if n1 == 1 and l1 == 1 and side == "mirror":
                    if e[m] == g and all(e[k] == g + 1 for k in range(1, m)) and not (m >= 2 and e[1] == g):
                        a1, a2, a3, ge1 = e2_here(x, i, j, data, chosen=False)
                        nc["n"] += 1
                        nc["bullet1"] += a1
                        nc["ge1"] += ge1
                        nc["bullet2"] += a2
                        nc["formula"] += a3
ok(good_inside, "outside A and B every closest pair lies in one of the two groups")
ok(good_all, "Case E2, both sides")
print(f"  states with 3 to {NMAX_C} units, every pair (i, j): cases {dict(sorted(cases.items()))}")
for key in sorted(stats):
    print(f"    E2 {key}: {stats[key]}")
ok(all(any(k[0] == side and k[1] == "m>=2" and k[2] == gg for k in stats)
       for side in ("here", "mirror") for gg in ("g=0", "g>=1"))
   and any(k[0] == "here" and k[3] == "R2" for k in stats), "E2 with m >= 2 (g = 0 and g >= 1) and with R2 occurs")
print(f"  for information, the side that is not chosen (R1 and R2 one player each, e_m = g, e_1 >= g + 1), E2 as written:"
      f" {nc['n']} cases; bullet 1 with 'below j >= g' holds in {nc['bullet1']}; 'below j >= g + 1' in {nc['ge1']};"
      f" bullet 2 in {nc['bullet2']}; the final formula in {nc['formula']}")

# ---------------------------------------------------------------- D
print("D. PROOF.md, section 1: (3) of the source")
good = True
cnt = 0
for N in range(2, 10):
    for x in partitions(N):
        if len(x) < 2:
            continue
        for u in range(len(x)):
            for v in range(u + 1, len(x)):
                for t in (0, 1, 7):
                    q0 = Qsum(x) - 2 * t
                    up = Qsum(play(x, u, v)) - 2 * (t + 1)
                    dn = Qsum(play(x, v, u)) - 2 * (t + 1)
                    d = x[u] - x[v]
                    good &= Fraction(up * up + dn * dn, 2) == q0 * q0 + 4 * d * d     # (3) of the source
                    good &= Fraction(up + dn, 2) == q0                                 # martingale
                    good &= {up - q0, dn - q0} == {2 * d, -2 * d}                      # the step
                    cnt += 1
ok(good, "(3) of the source")
# (4) of the source: E T = (N^2 - sum x_i^2)/2 = sum of x_i x_j; here through f_t for large t is
# not exact, so compare with the sum of (g + 1) along the path of Theorem 2 instead
good = True
for N in range(2, 12):
    for x in partitions(N):
        tot, y = 0, x
        while len(y) > 1:
            g, cps = closest_pairs(y)
            tot += g + 1
            y = norm(play(y, *cps[0]))
        good &= 2 * tot == N * N - Qsum(x) == 2 * sum(x[a] * x[b] for a in range(len(x)) for b in range(a + 1, len(x)))
ok(good, "(4) of the source")
print(f"  mean square of Q_(t+1) - 2(t+1) = (Q_t - 2t)^2 + 4 d^2 at {cnt} cases; E T = (N^2 - Q)/2")

print(f"{checks} checks, {fails} failures, {time.time() - T0:.1f} s")
print("OK" if fails == 0 else "FAIL")
sys.exit(0 if fails == 0 else 1)
