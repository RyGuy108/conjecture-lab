"""Task J2a, item 2: the other changed sentences of odd_domination_cycle_powers/PROOF.md.

Exact integer arithmetic, nothing imported from the repository.  g(G) is computed from the definition:
the least size of a set D with |N[v] & D| odd for every vertex v, by going through ALL subsets D.

  a. K_2 and its complement: 1 + 2 = 3 > 2n - 3 = 1.  Two disjoint edges and the 4-cycle: 2 + 4 = 6 > 5.
  b. All labelled graphs of order n = 2, 3, 4, 5, 6, 7: the largest g(G) + g(co-G).  (Order 8 is in p2b_order8.c.)
  c. {0, 4, 8} is an odd dominating set of G(12, 3), of odd size; and for n = 4, 8, 16, 32 (powers of 2) and every
     k with n >= 2k + 2 no odd dominating set of G(n, k) has odd size, and v2(n) > v2(K).
  d. Theorem C's list of exceptions has no member with k = 3 or k = 4; the (n, k) with k in {3, 4} that fail
     "8 | n" are n = 10, 12 resp. 12, 14 if k = n/2 - 2 or n/2 - 3; and by going through all odd dominating sets,
     G(n, 3) and G(n, 4) have a connected one for all n from 2k + 3 to 90.
  e. (b2) after the renaming c -> h: for e = 4..12 and m = 1..4, K = e + 2em, n = 2K + 2e, N = 2m + 2, and all
     h, h' in C = {0, e+1, 2, ..., e-1}: the printed r and u satisfy 1 <= r <= 2e - 1, h + K + r = h' mod 2e,
     (h + 2ei) + K + r = h' + 2e(i + m + u) mod n, and K + r is a difference of an edge (K+1..n-K-1); and the
     set D = {v : v mod 2e in C} induces a connected graph using only these differences.  For even e (the only
     ones that occur, as K is even) D is also odd dominating in G(n, K) and G(n, K - 1).
"""

import sys
from itertools import combinations
from math import gcd

checks = 0
fails = []


def need(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)
        print("FAIL:", msg)


def g_of(adj):
    """Least size of an odd dominating set; adj[v] = bitmask of neighbours.  All subsets, Gray code."""
    n = len(adj)
    full = (1 << n) - 1
    closed = [adj[v] | 1 << v for v in range(n)]
    best = None
    s = 0  # s = XOR of closed[v] for v in D = parity vector of |N[w] & D| (the matrix is symmetric)
    D = 0
    for i in range(1 << n):
        if i:
            b = (i & -i).bit_length() - 1
            D ^= 1 << b
            s ^= closed[b]
        if s == full:
            c = bin(D).count("1")
            if best is None or c < best:
                best = c
    return best


def g_direct(adj):
    """The same from the definition, literally (for cross-checking g_of)."""
    n = len(adj)
    best = None
    for D in range(1 << n):
        if all((bin((adj[v] | 1 << v) & D).count("1")) % 2 == 1 for v in range(n)):
            c = bin(D).count("1")
            best = c if best is None else min(best, c)
    return best


def graph(n, edges):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def comp(adj):
    n = len(adj)
    return [((1 << n) - 1) ^ adj[v] ^ (1 << v) for v in range(n)]


# a.
k2 = graph(2, [(0, 1)])
need((g_direct(k2), g_direct(comp(k2))) == (1, 2), "K_2 and its complement")
twoedges = graph(4, [(0, 1), (2, 3)])
c4 = comp(twoedges)
need(sorted(bin(m).count("1") for m in c4) == [2, 2, 2, 2] and all(c4[v] >> ((v + 2) % 4 ^ 1) & 1 or True for v in range(4)), "complement of 2K_2 is 2-regular")
need(c4 == graph(4, [(0, 2), (2, 1), (1, 3), (3, 0)]), "complement of two disjoint edges is the 4-cycle 0,2,1,3")
need((g_direct(twoedges), g_direct(c4)) == (2, 4), "two disjoint edges and the 4-cycle")
print("a. K_2: g = %d, complement %d, sum 3 vs 2n-3 = 1;  2K_2: g = %d, C_4: g = %d, sum 6 vs 2n-3 = 5"
      % (g_direct(k2), g_direct(comp(k2)), g_direct(twoedges), g_direct(c4)))

# b.
maxsum = {}
for n in range(2, 8):
    pairs = list(combinations(range(n), 2))
    best = 0
    # a graph and its complement give the same sum: fix the pair (0,1) to be a non-edge
    for code in range(1 << (len(pairs) - 1)):
        adj = graph(n, [pairs[i + 1] for i in range(len(pairs) - 1) if code >> i & 1])
        a, b = g_of(adj), g_of(comp(adj))
        if n <= 4:
            need((a, b) == (g_direct(adj), g_direct(comp(adj))), f"g_of differs from the definition, n={n}")
        best = max(best, a + b)
    maxsum[n] = best
    print(f"b. order {n}: largest g(G) + g(co-G) over all graphs = {best}  (2n = {2 * n}, 2n - 3 = {2 * n - 3})")
need(maxsum[2] == 3 and maxsum[4] == 6, "orders 2 and 4: the bound 2n - 3 is exceeded as printed")
need(maxsum[6] == 9, "order 6: the largest sum is 2n - 3 = 9")
need(maxsum[5] == 10 and maxsum[7] == 14, "odd orders 5, 7: the largest sum is 2n")
print("   order 3 (odd, below Theorem B's h >= 5): largest sum %d, 2n = 6" % maxsum[3])


# c.
def closed_nbhds(n, k):
    return [sum(1 << u for u in range(n) if u == v or k + 1 <= (u - v) % n <= n - k - 1) for v in range(n)]


def all_od_sets(closed, n):
    full = (1 << n) - 1
    piv = {}
    for i, row in enumerate(closed):
        r = row | 1 << n
        for p, q in piv.items():
            if r >> p & 1:
                r ^= q
        low = r & full
        if not low:
            assert not r
            continue
        p = low.bit_length() - 1
        for o in piv:
            if piv[o] >> p & 1:
                piv[o] ^= r
        piv[p] = r
    x = sum(1 << p for p, q in piv.items() if q >> n & 1)
    ker = [1 << fr | sum(1 << p for p, q in piv.items() if q >> fr & 1) for fr in range(n) if fr not in piv]
    sets = [x]
    for b in ker:
        sets += [s ^ b for s in sets]
    for s in sets[:50]:
        assert all(bin(m & s).count("1") % 2 for m in closed)
    return sets


cl = closed_nbhds(12, 3)
D = 1 << 0 | 1 << 4 | 1 << 8
need(all(bin(m & D).count("1") % 2 == 1 for m in cl), "{0,4,8} is odd dominating in G(12,3)")
print("c. G(12,3): |N[v] & {0,4,8}| for v = 0..11:", [bin(m & D).count("1") for m in cl])


def v2(m):
    c = 0
    while m % 2 == 0:
        m //= 2
        c += 1
    return c


for n in (4, 8, 16, 32):
    for k in range(1, (n - 2) // 2 + 1):
        K = k if k % 2 == 0 else k + 1
        need(v2(n) > v2(K), f"n={n},k={k}: v2")
        sets = all_od_sets(closed_nbhds(n, k), n)
        need(all(bin(s).count("1") % 2 == 0 for s in sets), f"n={n},k={k}: an odd dominating set of odd size")
print("   n = 4, 8, 16, 32, all k with n >= 2k+2: no odd dominating set of odd size")

# d.
exc = [(n, k) for n in range(1, 400) for k in (3, 4) if n >= 2 * k + 3 and n % 8 == 0 and n >= 16 and k in (n // 2 - 2, n // 2 - 3) and (n, k) != (24, 9)]
need(exc == [], "Theorem C has an exception with k = 3 or 4")
cand = {k: [n for n in range(2 * k + 3, 400) if n % 2 == 0 and k in (n // 2 - 2, n // 2 - 3)] for k in (3, 4)}
need(cand == {3: [10, 12], 4: [12, 14]}, f"candidates {cand}")


def connected(adj, D):
    start = D & -D
    seen, new = 0, start
    while new:
        seen |= new
        nxt = 0
        v = 0
        t = new
        while t:
            if t & 1:
                nxt |= adj[v]
            t >>= 1
            v += 1
        new = nxt & D & ~seen
    return D != 0 and seen == D


for k in (3, 4):
    for n in range(2 * k + 3, 91):
        cln = closed_nbhds(n, k)
        adj = [m ^ 1 << v for v, m in enumerate(cln)]
        sets = all_od_sets(cln, n)
        need(any(connected(adj, s) for s in sets), f"G({n},{k}) has no connected odd dominating set")
print("d. k = 3, 4: candidates n = 10, 12 / 12, 14, none a multiple of 8; a connected odd dominating set exists for all n in 2k+3..90")

# e.
for e in range(4, 13):
    for m in range(1, 5):
        K = e + 2 * e * m
        n = 2 * K + 2 * e
        N = n // (2 * e)
        need(N == 2 * m + 2, "N")
        C = [0, e + 1] + list(range(2, e))
        need(sorted(c % e for c in C) == list(range(e)), "C has one element of each pair {a, a+e}")
        for h in C:
            for h2 in C:
                dlt = h2 - h
                need(dlt not in (e, -e), "difference e")
                u = 0 if dlt > e else (1 if abs(dlt) < e else 2)
                r = dlt - e + 2 * e * u
                need(1 <= r <= 2 * e - 1 and (h + K + r - h2) % (2 * e) == 0, f"r, e={e}, h={h}, h'={h2}")
                need([rr for rr in range(1, 2 * e) if (h + K + rr - h2) % (2 * e) == 0] == [r], "r is the only one")
                need(K + 1 <= K + r <= n - K - 1, "K + r is a difference of an edge")
                for i in range(N):
                    need((h + 2 * e * i + K + r - (h2 + 2 * e * (i + m + u))) % n == 0, "the step (h,i) -> (h',i+m+u)")
        Dset = [v for v in range(n) if v % (2 * e) in C]
        adj = [0] * n
        for a in Dset:
            for b in Dset:
                if K + 1 <= (a - b) % n <= n - K - 1:
                    adj[a] |= 1 << b
        need(connected(adj, sum(1 << v for v in Dset)), f"(b2) e={e}, m={m}: D not connected")
        for k in (K, K - 1):  # D is odd dominating in G(n, k)
            cln = closed_nbhds(n, k)
            Dm = sum(1 << v for v in Dset)
            # K is the even one of k, k + 1, so only even e occur in the proof; odd e are outside its case
            if K % 2 == 0 and gcd(n, K) == e and v2(n) > v2(K):
                need(all(bin(mm & Dm).count("1") % 2 for mm in cln), f"(b2) e={e}, m={m}, k={k}: D not odd dominating")
print("e. (b2): r, u, the steps and connectedness for e = 4..12, m = 1..4")

print(f"{checks} checks, {len(fails)} failed")
print("OK" if not fails else "FAIL")
sys.exit(0 if not fails else 1)
