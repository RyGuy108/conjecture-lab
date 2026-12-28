"""Reviewer's own check of problems/neighbourhood_realization_posets/PROOF.md (account D).

Run from the repo root:
    uv run python docs/review-d/neighbourhood_realization_posets_fable_own.py

Nothing is imported from the problem folder. Everything is computed from the definitions:
a digraph G realizes H if for every vertex v the out-neighbours of v induce a copy of H.

1. Theorem 1 with one-point parts, for every transitive acyclic digraph on at most 4 points whose
   arcs go from a smaller to a larger number (every poset is isomorphic to one of these), and with
   a part of two points for the chain of three points.
2. The Remark: no two opposite arcs.
3. Two wrong variants of the construction, which must fail for some poset.
4. Theorem 2: the list of pairs without an arc, (i) and (ii), by trying all maps.
5. The recorded realizations in result.json.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations, permutations, product
from pathlib import Path

RECORD = Path("problems/neighbourhood_realization_posets/result.json")
STAR = "*"
failures = 0
checks = 0


def report(name: str, good: bool) -> None:
    global failures, checks
    checks += 1
    if not good:
        failures += 1
    print(("ok   " if good else "FAIL ") + name)


def isomorphic(n: int, arcs_a: set, arcs_b: set) -> bool:
    """Brute force: is there a renumbering of 0..n-1 that turns arcs_a into arcs_b?"""
    if len(arcs_a) != len(arcs_b):
        return False
    for perm in permutations(range(n)):
        if all((perm[i], perm[j]) in arcs_b for (i, j) in arcs_a):
            return True
    return False


def induced(vertices: list, arcs: set) -> set:
    index = {v: i for i, v in enumerate(vertices)}
    return {(index[a], index[b]) for (a, b) in arcs if a in index and b in index}


def realizes(out: dict, n: int, arcs_h: set) -> bool:
    """out: vertex -> set of out-neighbours. Checks the definition at every vertex."""
    all_arcs = {(v, w) for v in out for w in out[v]}
    for v in out:
        if v in out[v] or len(out[v]) != n:
            return False
        if not isomorphic(n, induced(sorted(out[v], key=repr), all_arcs), arcs_h):
            return False
    return True


def posets(n: int):
    """All transitive sets of arcs i -> j with i < j on 0..n-1."""
    pairs = list(combinations(range(n), 2))
    for mask in range(1 << len(pairs)):
        arcs = {pairs[i] for i in range(len(pairs)) if mask >> i & 1}
        if all((a, d) in arcs for (a, b) in arcs for (c, d) in arcs if b == c):
            yield arcs


def with_star(out: dict) -> dict:
    """G_p*: one more vertex *, which no arc enters, with the out-neighbours of the first vertex."""
    first = sorted(out, key=repr)[0]
    bigger = {v: set(ws) for v, ws in out.items()}
    bigger[STAR] = set(out[first])
    return bigger


def build(n: int, less: set, parts: list, variant: str = "proof") -> dict:
    """The digraph G of Theorem 1. parts[p] is a realization G_p (vertex -> out-neighbours)."""
    starred = [with_star(g) for g in parts]
    out = {}
    for y in product(*[sorted(g, key=repr) for g in starred]):
        out[y] = set()
        for p in range(n):
            for u in starred[p][y[p]]:
                z = list(y)
                z[p] = u
                for q in range(n):
                    if variant == "proof" and (q, p) in less:
                        z[q] = STAR
                    if variant == "above" and (p, q) in less:
                        z[q] = STAR
                out[y].add(tuple(z))
    return out


def blow_up(n: int, less: set, sizes: list, inner: list) -> tuple:
    """P[H_p]: the disjoint union of the H_p with all arcs from H_p to H_q for p < q."""
    offset = [sum(sizes[:p]) for p in range(n)]
    arcs = set()
    for p in range(n):
        arcs |= {(offset[p] + a, offset[p] + b) for (a, b) in inner[p]}
        for q in range(n):
            if (p, q) in less:
                arcs |= {(offset[p] + a, offset[q] + b) for a in range(sizes[p]) for b in range(sizes[q])}
    return sum(sizes), arcs


TRIANGLE = {0: {1}, 1: {2}, 2: {0}}

# 1 and 2: Theorem 1 with one-point parts, and the Remark.
count = 0
for n in range(1, 5):
    for less in posets(n):
        g = build(n, less, [TRIANGLE] * n)
        good = len(g) == 4**n and realizes(g, n, less)
        opposite = any(v in g[w] for v in g for w in g[v])
        count += 1
        if not good or opposite:
            report(f"Theorem 1 and Remark, n = {n}, arcs {sorted(less)}", False)
report(f"Theorem 1 with one-point parts: all {count} transitive digraphs with at most 4 points, 4^n vertices, no opposite arcs", True)

# A part with two points: P is the chain 0 < 1, H_0 is one arc, H_1 one point; the result is the chain of 3.
arc_realization = build(2, {(0, 1)}, [TRIANGLE] * 2)
report("the realization of one arc has 16 vertices", len(arc_realization) == 16 and realizes(arc_realization, 2, {(0, 1)}))
size, target = blow_up(2, {(0, 1)}, [2, 1], [{(0, 1)}, set()])
g = build(2, {(0, 1)}, [arc_realization, TRIANGLE])
report("Theorem 1 with a two-point part below: 17 * 4 vertices, realizes the chain of 3", len(g) == 68 and target == {(0, 1), (0, 2), (1, 2)} and realizes(g, size, target))
size, target = blow_up(2, {(0, 1)}, [1, 2], [set(), {(0, 1)}])
g = build(2, {(0, 1)}, [TRIANGLE, arc_realization])
report("Theorem 1 with a two-point part above", len(g) == 68 and realizes(g, size, target))
size, target = blow_up(2, set(), [2, 1], [{(0, 1)}, set()])
g = build(2, set(), [arc_realization, TRIANGLE])
report("Theorem 1 with two parts that are not comparable: one arc and one point", realizes(g, size, target))

# 3: wrong variants must fail somewhere.
for variant, text in (("none", "no coordinate is set to *"), ("above", "the coordinates above p are set to *")):
    bad = [less for n in range(1, 4) for less in posets(n) if not realizes(build(n, less, [TRIANGLE] * n, variant), n, less)]
    report(f"wrong variant noticed ({text}): fails for {len(bad)} of the digraphs with at most 3 points", len(bad) > 0)
cover = {(0, 1), (1, 2)}
g = build(3, cover, [TRIANGLE] * 3)
report("wrong variant noticed (the path of two arcs in place of the chain of 3 points)", not realizes(g, 3, cover))

# 4: Theorem 2.
names = ["j", "k", "k'", "a", "b", "c"]
J, K, K2, A, B, C = range(6)
arcs_h = {(J, K), (J, K2), (J, A), (J, B), (K, A), (K, B), (K, C), (K2, B), (K2, C)}
no_arc = {frozenset(pair) for pair in combinations(range(6), 2) if tuple(pair) not in arcs_h and tuple(reversed(pair)) not in arcs_h}
expected = {frozenset(pair) for pair in ((J, C), (K, K2), (K2, A), (A, B), (A, C), (B, C))}
report("Theorem 2: the pairs without an arc are jc, kk', k'a, ab, ac, bc", no_arc == expected)
triples = [t for t in combinations(range(6), 3) if all(frozenset(pair) in no_arc for pair in combinations(t, 2))]
report("Theorem 2 (i): {a, b, c} is the only set of three points without arcs", triples == [(A, B, C)])
d_points = [K, K2, A, B]
d_arcs = {(K, A), (K, B), (K2, B)}
images_of_k = set()
maps = 0
for image in permutations(range(6), 4):
    f = dict(zip(d_points, image))
    if all(((f[x], f[y]) in arcs_h) == ((x, y) in d_arcs) for x in d_points for y in d_points if x != y):
        maps += 1
        images_of_k.add(f[K])
report(f"Theorem 2 (ii): {maps} one-to-one maps keep arcs and non-arcs, and all send k to k", maps >= 1 and images_of_k == {K})
height = max(len(path) - 1 for size in range(1, 7) for path in permutations(range(6), size) if all((path[i], path[i + 1]) in arcs_h for i in range(size - 1)))
report("H has height 2 and is not transitive (j -> k -> c without j -> c)", height == 2 and (J, C) not in arcs_h)
turned = {(b, a) for (a, b) in arcs_h}
images = {dict(zip(d_points, im))[K] for im in permutations(range(6), 4) if all(((dict(zip(d_points, im))[x], dict(zip(d_points, im))[y]) in turned) == ((x, y) in d_arcs) for x in d_points for y in d_points if x != y)}
report("wrong variant noticed: (ii) is not true of H with all arcs turned", images != {K})

# 5: the record.
if RECORD.exists():
    record = json.loads(RECORD.read_text())
    good = True
    for entry in record["posets"]:
        n = entry["poset"]["points"]
        less = {tuple(arc) for arc in entry["poset"]["arcs"]}
        out = {v: set(ws) for v, ws in enumerate(entry["realization"])}
        good = good and all(len(ws) == len(set(ws)) for ws in entry["realization"]) and realizes(out, n, less)
    report(f"result.json: the {len(record['posets'])} recorded digraphs realize their posets", good and len(record["posets"]) == 15)
    none = record["none"][0]
    recorded = {tuple(arc) for arc in none["arcs"]}
    report("result.json: the digraph recorded as having no realization is H of Theorem 2", none["points"] == 6 and isomorphic(6, recorded, arcs_h))
else:
    report("result.json found (run from the repo root)", False)

print(f"checks: {checks}, failures: {failures}")
sys.exit(1 if failures else 0)
