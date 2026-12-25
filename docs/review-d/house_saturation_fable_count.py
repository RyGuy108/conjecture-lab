"""Third count of the labelled house-saturated graphs on n <= 7 vertices (account D, claude-fable-5-2, 2026-12-25).
Written by the reviewer without the helper's or the author's code; integers only, nothing loaded from problems/.

    python3 docs/review-d/house_saturation_fable_count.py N        (N = 5, 6, 7; N = 7 takes about a minute)

The house test is a table of every labelled house on N vertices as a set of pairs, built from the definition (a
5-cycle with one chord): 60 for each 5-set. A graph is house-saturated if it contains none of them and every pair
that is not an edge completes one. All labelled house-free graphs are walked pair by pair; nothing is assumed
about connectivity or isomorphism. Expected: least number of edges 5, 8, 9, and
  N = 5: {5: 12, 6: 15, 7: 30}; N = 6: {8: 540, 9: 85}; N = 7: {9: 2835, 10: 5880, 11: 651, 12: 105}.
For N = 7 the five graphs of Theorem B have 48, 8, 6, 12, 6 automorphisms (T(2,0,0), T(1,1,0), K(0), B(0), F), and
7!/48 + 7!/8 + 7!/6 + 7!/12 + 7!/6 = 105 + 630 + 840 + 420 + 840 = 2835.
"""
import sys
from itertools import combinations, permutations
n = int(sys.argv[1])
pairs = list(combinations(range(n), 2)); idx = {p: i for i, p in enumerate(pairs)}
bit = lambda a, b: 1 << idx[(a, b) if a < b else (b, a)]
houses = set()
for five in combinations(range(n), 5):
    for c in permutations(five):
        cyc = 0
        for i in range(5): cyc |= bit(c[i], c[(i + 1) % 5])
        houses.add(cyc | bit(c[0], c[2]))
houses = sorted(houses)
by_pair = [[h for h in houses if h >> i & 1] for i in range(len(pairs))]
assert len(houses) == 60 * len(list(combinations(range(n), 5)))
counts = {}; free = 0
def has(g, i):  # g gained pair i: any house through it?
    return any(h & g == h for h in by_pair[i])
def walk(i, g, e):
    global free
    if i == len(pairs):
        free += 1
        for j in range(len(pairs)):
            if not g >> j & 1 and not has(g | 1 << j, j): return
        counts[e] = counts.get(e, 0) + 1
        return
    walk(i + 1, g, e)
    if not has(g | 1 << i, i): walk(i + 1, g | 1 << i, e + 1)
sys.setrecursionlimit(10000); walk(0, 0, 0)
print(f"n={n}: house-free labelled graphs {free}; house-saturated by edges: {dict(sorted(counts.items()))}")
