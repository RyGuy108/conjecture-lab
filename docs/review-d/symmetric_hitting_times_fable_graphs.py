"""Reviewer's check for problems/symmetric_hitting_times (account D, claude-fable-5-2): two graphs built from the text.

The graph with 24 vertices is built from the words of PROOF.md section 5, and the graph with 72 vertices from Theorem 2 and
Theorem 3 with a = 4. For each one the hitting times are solved from the definition with fractions, checked to be symmetric,
and the graph is compared with the graph6 string of result.json by a search for an isomorphism. One edge of the first graph
is then moved, and the times must stop being symmetric. Imports nothing from the repository; result.json is read as data.

Run: uv run python docs/review-d/symmetric_hitting_times_fable_graphs.py
"""
import json
import sys
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations

def g6(text):
    d = [ord(c) - 63 for c in text]
    if d[0] < 63: n, d = d[0], d[1:]
    else: n, d = (d[1] * 64 + d[2]) * 64 + d[3], d[4:]
    bits = [x >> s & 1 for x in d for s in (5, 4, 3, 2, 1, 0)]
    e, at = set(), 0
    for v in range(n):
        for u in range(v):
            if bits[at]: e.add((u, v))
            at += 1
    return n, e

def hitting(n, edges):
    nb = [[] for _ in range(n)]
    for u, v in edges: nb[u].append(v); nb[v].append(u)
    H = [[F(0)] * n for _ in range(n)]
    for v in range(n):
        idx = [u for u in range(n) if u != v]
        pos = {u: i for i, u in enumerate(idx)}
        M = [[F(0)] * n for _ in idx]          # (n-1) x (n-1) system, last column the right side
        for u in idx:
            r = M[pos[u]]
            r[pos[u]] = F(len(nb[u])); r[n - 1] = F(len(nb[u]))
            for w in nb[u]:
                if w != v: r[pos[w]] -= 1
        m = n - 1
        for c in range(m):
            p = next(i for i in range(c, m) if M[i][c] != 0)
            M[c], M[p] = M[p], M[c]
            inv = 1 / M[c][c]
            M[c] = [x * inv for x in M[c]]
            for i in range(m):
                if i != c and M[i][c] != 0:
                    f = M[i][c]; M[i] = [a - f * b for a, b in zip(M[i], M[c])]
        for u in idx: H[u][v] = M[pos[u]][m]
    return nb, H

def diameter(n, nb):
    best = 0
    for s in range(n):
        dist = {s: 0}; q = [s]
        for x in q:
            for y in nb[x]:
                if y not in dist: dist[y] = dist[x] + 1; q.append(y)
        assert len(dist) == n
        best = max(best, max(dist.values()))
    return best

def iso(n, e1, e2):
    """Backtracking search for an isomorphism; returns True or False."""
    a1 = [set() for _ in range(n)]; a2 = [set() for _ in range(n)]
    for u, v in e1: a1[u].add(v); a1[v].add(u)
    for u, v in e2: a2[u].add(v); a2[v].add(u)
    def sig(a, v): return (len(a[v]), tuple(sorted(len(a[w]) for w in a[v])), sum(len(a[v] & a[w]) for w in a[v]))
    s1 = [sig(a1, v) for v in range(n)]; s2 = [sig(a2, v) for v in range(n)]
    if sorted(s1) != sorted(s2): return False
    order = []
    seen = set()
    for s in range(n):                      # breadth-first order keeps the search small
        if s in seen: continue
        seen.add(s); q = [s]
        for x in q:
            order.append(x)
            for y in sorted(a1[x]):
                if y not in seen: seen.add(y); q.append(y)
    img = {}; used = set()
    sys.setrecursionlimit(10000)
    def go(i):
        if i == n: return True
        v = order[i]
        for c in range(n):
            if c in used or s2[c] != s1[v]: continue
            if all((img[w] in a2[c]) == (w in a1[v]) for w in img):
                img[v] = c; used.add(c)
                if go(i + 1): return True
                del img[v]; used.discard(c)
        return False
    return go(0)

RECORD = Path(__file__).resolve().parents[2] / "problems" / "symmetric_hitting_times" / "result.json"
rec = json.loads(Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else RECORD.read_text())
# 24 vertices (s,x): text of section 5
FAILED = []


def say(text, **facts):
    """Print the facts; every one must be True."""
    print(text, facts)
    FAILED.extend(f"{text}: {name}" for name, value in facts.items() if value is not True)


E = set()
V = lambda s, x: 12 * s + x % 12
for x in range(12):
    for d in (2, 3): E.add(tuple(sorted((V(0, x), V(0, x + d)))))
    for d in (2, 4): E.add(tuple(sorted((V(1, x), V(1, x + d)))))
    E.add(tuple(sorted((V(1, x), V(1, x + 6)))))
    for d in (0, 4, 8): E.add((V(0, x), V(1, x + d)))
nb, H = hitting(24, E)
pairs24 = list(combinations(range(24), 2))
say("24 vertices, built from the text of section 5",
    edges_90=len(E) == 90,
    degrees_7_and_8_twelve_each=sorted(len(x) for x in nb) == [7] * 12 + [8] * 12,
    diameter_3=diameter(24, nb) == 3,
    symmetric=all(H[u][v] == H[v][u] for u, v in pairs24))
n2, E2 = g6(rec[1]["graph"])
nb2, H2 = hitting(24, E2)
vals = sorted({H2[u][v] for u, v in pairs24})
say("  the graph6 string of the record",
    isomorphic_to_the_text=n2 == 24 and iso(24, E, E2),
    times_equal_the_recorded_list=[x * rec[1]["denominator"] for x in vals] == rec[1]["times"],
    symmetric=all(H2[u][v] == H2[v][u] for u, v in pairs24))
# break it: one edge moved, the times must stop being symmetric (so the test can fail)
E3 = set(E); E3.discard((V(0, 0), V(0, 2))); E3.add((V(0, 0), V(0, 1)))
_, H3 = hitting(24, E3)
say("  one edge moved", not_symmetric=not all(H3[u][v] == H3[v][u] for u, v in pairs24))
# 72 vertices: Theorem 3 with a = 4, b = p = 2, q = 7, X = K_{4x2} (8 vertices, complete 4-partite with parts of size 2);
# Theorem 2: q copies of X, and for each vertex of X p further vertices, each joined to all q copies of that vertex.
a, b, p, q = 4, 2, 2, 7
N = a * b
adjX = lambda x, y: x != y and x // b != y // b
copy = lambda j, x: j * N + x
further = lambda i, x: q * N + i * N + x
E7 = set()
for j in range(q):
    for x in range(N):
        for y in range(x + 1, N):
            if adjX(x, y): E7.add((copy(j, x), copy(j, y)))
        for i in range(p): E7.add((copy(j, x), further(i, x)))
nb7, H7 = hitting(72, E7)
say("72 vertices, built from Theorem 2 and Theorem 3 with a = 4",
    edges_280=len(E7) == 280,
    degrees_7_sixteen_times_and_8=sorted(len(x) for x in nb7) == [7] * 16 + [8] * 56,
    diameter_4=diameter(72, nb7) == 4,
    symmetric=all(H7[u][v] == H7[v][u] for u, v in combinations(range(72), 2)))
n3, E8 = g6(rec[2]["graph"])
say("  the graph6 string of the record", isomorphic_to_the_text=n3 == 72 and iso(72, E7, E8))
print("failures", len(FAILED), FAILED)
sys.exit(1 if FAILED else 0)
