"""Reviewer's check of problems/neighbourhood_realization_posets (PROOF.md, Theorems 1 and 2).

Run from the repository root:
    uv run python docs/review-d/neighbourhood_realization_posets_fable_check.py

Nothing is imported from the repository. The recorded result.json is read as data only. All work is with whole numbers.

Theorem 1. The digraph G is built here from the words of the construction in PROOF.md: G_p* is G_p with a new vertex * that
no arc enters and that has the out-neighbours of a fixed vertex; the vertices of G are the tuples; y[p,u] has coordinate p equal
to u, coordinate q equal to * for all q < p, the rest as in y; the arcs are y -> y[p,u] for u an out-neighbour of y_p.
For every y the program takes the out-neighbours of y, reads off the arcs between them from G, and tests with its own
isomorphism test (checked against a search over all bijections) that this digraph is isomorphic to P[H_p].
It also checks the three steps of the proof as they are stated (no loops, no double arcs, the arcs are exactly those named)
and the remark on opposite arcs.

Theorem 2. This program does NOT search over digraphs G. It checks every intermediate statement of the proof on the digraph H
(the list of pairs without an arc, (i), the induced paths, (ii)), and it runs its own version of the local argument: for an arc
j -> k it lists every way the out-neighbourhoods of v, y and x could fit together and finds that none does. That the local
argument is a necessary condition is a derivation by hand; the program checks each step of that derivation on real realizations.

Wrong variants (a changed rule, a swapped poset, a changed H) must be noticed; one that is not noticed counts as a failure.
Last line: number of checks and failures. Exit code 1 on any failure.
"""

from __future__ import annotations

import json
import random
import sys
import time
from itertools import combinations, permutations, product

STAR = "*"
RECORD = "problems/neighbourhood_realization_posets/result.json"

CHECKS = 0
FAILURES = 0
NEIGHBOURHOODS = [0]
NOTICED: list[str] = []


def check(condition, label):
    global CHECKS, FAILURES
    CHECKS += 1
    if not condition:
        FAILURES += 1
        print("FAIL: " + label, flush=True)
    else:
        print("   ok: " + label, flush=True)
    return bool(condition)


def noticed(wrong_claim_passes, label):
    """A wrong variant: the check passes only if the wrong claim was refused."""
    global CHECKS, FAILURES
    CHECKS += 1
    if wrong_claim_passes:
        FAILURES += 1
        print("FAIL: wrong variant NOT noticed: " + label, flush=True)
    else:
        NOTICED.append(label)


# ---------------------------------------------------------------- small digraphs on 0..n-1


def signature(n, arcs):
    out, inn, both, loop = [0] * n, [0] * n, [0] * n, [0] * n
    for a, b in arcs:
        if a == b:
            loop[a] += 1
            continue
        out[a] += 1
        inn[b] += 1
        if (b, a) in arcs:
            both[a] += 1
    return [(out[i], inn[i], both[i], loop[i]) for i in range(n)]


def iso_map(n, first, second):
    """A bijection f of 0..n-1 with (a,b) in first <=> (f(a),f(b)) in second, or None. Backtracking."""
    if len(first) != len(second):
        return None
    s1, s2 = signature(n, first), signature(n, second)
    if sorted(s1) != sorted(s2):
        return None
    order = sorted(range(n), key=lambda i: (sum(1 for t in s1 if t == s1[i]), s1[i]))
    image: dict[int, int] = {}
    used: set[int] = set()

    def go(i):
        if i == n:
            return True
        a = order[i]
        for b in range(n):
            if b in used or s2[b] != s1[a]:
                continue
            good = True
            for c in order[:i]:
                d = image[c]
                if ((a, c) in first) != ((b, d) in second) or ((c, a) in first) != ((d, b) in second):
                    good = False
                    break
            if good:
                image[a] = b
                used.add(b)
                if go(i + 1):
                    return True
                del image[a]
                used.discard(b)
        return False

    return dict(image) if go(0) else None


def iso_brute(n, first, second):
    pairs = [(a, b) for a in range(n) for b in range(n)]
    return any(all(((a, b) in first) == ((p[a], p[b]) in second) for a, b in pairs) for p in permutations(range(n)))


def transitive(arcs):
    return all((a, d) in arcs for a, b in arcs for c, d in arcs if b == c)


def is_strict_order(n, arcs):
    return all(a != b and 0 <= a < n and 0 <= b < n for a, b in arcs) and transitive(arcs)


def acyclic(n, arcs):
    left = set(range(n))
    while left:
        sinks = {v for v in left if not any(a == v and b in left for a, b in arcs)}
        if not sinks:
            return False
        left -= sinks
    return True


def height(n, arcs):
    """Largest number of arcs in a directed path of an acyclic digraph."""
    best = {}

    def longest(v):
        if v not in best:
            best[v] = max([1 + longest(b) for a, b in arcs if a == v], default=0)
        return best[v]

    return max([longest(v) for v in range(n)], default=0)


def weakly_connected(n, arcs):
    if n == 0:
        return False
    seen = {0}
    grew = True
    while grew:
        grew = False
        for a, b in arcs:
            if (a in seen) != (b in seen):
                seen |= {a, b}
                grew = True
    return len(seen) == n


def closure(arcs):
    arcs = set(arcs)
    grew = True
    while grew:
        grew = False
        for a, b in list(arcs):
            for c, d in list(arcs):
                if b == c and (a, d) not in arcs:
                    arcs.add((a, d))
                    grew = True
    return arcs


def labelled_orders(n):
    """All strict partial orders on 0..n-1 (every labelling)."""
    pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
    for bits in product((0, 1), repeat=len(pairs)):
        arcs = frozenset(p for p, bit in zip(pairs, bits) if bit)
        if transitive(arcs):  # with no loops, a transitive relation has no two opposite arcs
            yield arcs


def order_classes(n):
    """One strict partial order from each isomorphism class (each has a numbering with all arcs upwards)."""
    pairs = list(combinations(range(n), 2))
    kept: dict[tuple, list[frozenset]] = {}
    for bits in product((0, 1), repeat=len(pairs)):
        arcs = frozenset(p for p, bit in zip(pairs, bits) if bit)
        if not transitive(arcs):
            continue
        key = tuple(sorted(signature(n, arcs)))
        bucket = kept.setdefault(key, [])
        if not any(iso_map(n, arcs, other) is not None for other in bucket):
            bucket.append(arcs)
    return [arcs for bucket in kept.values() for arcs in bucket]


def automorphisms(n, arcs):
    return sum(1 for p in permutations(range(n)) if all((p[a], p[b]) in arcs for a, b in arcs))


def factorial(n):
    out = 1
    for i in range(2, n + 1):
        out *= i
    return out


# ---------------------------------------------------------------- big digraphs: vertex -> list of out-neighbours


def neighbourhood(out, outset, v):
    """The out-neighbours of v (each once) and the arcs between them, read from the digraph."""
    nbl = list(dict.fromkeys(out[v]))
    arcs = frozenset((i, j) for i, a in enumerate(nbl) for j, b in enumerate(nbl) if b in outset[a])
    return nbl, arcs


def realizes(out, n, arcs):
    """From the definition: for every vertex the out-neighbours induce a digraph isomorphic to (n, arcs)."""
    if not out:
        return False  # a digraph has at least one vertex
    outset = {v: frozenset(x) for v, x in out.items()}
    if any(z not in outset for x in out.values() for z in x):
        return False
    memo: dict[frozenset, bool] = {}
    for v in out:
        nbl, found = neighbourhood(out, outset, v)
        if len(nbl) != n or len(nbl) != len(out[v]):
            return False
        answer = memo.get(found)
        if answer is None:
            answer = memo[found] = iso_map(n, arcs, found) is not None
        if not answer:
            return False
        NEIGHBOURHOODS[0] += 1
    return True


def has_opposite(out):
    outset = {v: frozenset(x) for v, x in out.items()}
    return any(v in outset[z] for v, x in out.items() for z in x)


def cayley(m, jumps):
    return {v: tuple((v + s) % m for s in jumps) for v in range(m)}


# ---------------------------------------------------------------- Theorem 1, from the text


def theorem1(points, less, real, fixed, rule="text"):
    """The digraph G of Theorem 1. real[p] is G_p, fixed[p] the vertex whose out-neighbours * gets.

    Returns vertex -> list of (p, u, y[p,u]). `rule` other than "text" gives a wrong variant.
    """
    parts = {}
    mark = {}
    for p in points:
        g = {v: tuple(x) for v, x in real[p].items()}
        assert STAR not in g
        if rule == "old vertex":  # no new vertex: the fixed vertex is used where the text has *
            mark[p] = fixed[p]
        else:
            mark[p] = STAR
            g[STAR] = () if rule == "star without arcs" else tuple(real[p][fixed[p]])
            if rule == "star entered":
                g[fixed[p]] = g[fixed[p]] + (STAR,)
        parts[p] = g
    place = {p: i for i, p in enumerate(points)}

    def below(q, p):
        if rule == "nothing reset":
            return False
        if rule == "reset above":
            return (p, q) in less
        if rule == "reset comparable":
            return (p, q) in less or (q, p) in less
        if rule == "reset all others":
            return q != p
        if rule == "reset only covered":
            return (q, p) in less and not any((q, s) in less and (s, p) in less for s in points)
        return (q, p) in less

    lower = {p: [place[q] for q in points if below(q, p)] for p in points}
    out = {}
    for y in product(*[list(parts[p]) for p in points]):
        rows = []
        for p in points:
            i = place[p]
            for u in parts[p][y[i]]:
                z = list(y)
                z[i] = u
                for k in lower[p]:
                    z[k] = mark[points[k]]
                rows.append((p, u, tuple(z)))
        out[y] = rows
    return out, parts


def plain(rows_by_vertex):
    return {y: [z for _, _, z in rows] for y, rows in rows_by_vertex.items()}


def composition(points, less, shapes):
    """P[H_p] from its definition: the disjoint union of the H_p and all arcs from H_p to H_q for p < q."""
    start, total = {}, 0
    for p in points:
        start[p] = total
        total += shapes[p][0]
    arcs = set()
    for p in points:
        for a, b in shapes[p][1]:
            arcs.add((start[p] + a, start[p] + b))
        for q in points:
            if (p, q) in less:
                arcs |= {(start[p] + a, start[q] + b) for a in range(shapes[p][0]) for b in range(shapes[q][0])}
    return total, frozenset(arcs)


def proof_steps(rows_by_vertex, parts, less):
    """The steps of the proof as stated: no loops, no double arcs, and y[p,u] -> y[q,w] exactly if p < q, or p = q and u -> w."""
    outset = {y: frozenset(z for _, _, z in rows) for y, rows in rows_by_vertex.items()}
    for y, rows in rows_by_vertex.items():
        if y in outset[y] or len(outset[y]) != len(rows):
            return False
        for p, u, first in rows:
            if first not in outset:
                return False
            ahead = outset[first]
            for q, w, second in rows:
                wanted = (p, q) in less or (p == q and w in parts[p][u])
                if (second in ahead) != wanted:
                    return False
    return True


TRIANGLE = {0: (1,), 1: (2,), 2: (0,)}


def with_points(n, less, rule="text"):
    points = list(range(n))
    rows, parts = theorem1(points, less, {p: TRIANGLE for p in points}, {p: 0 for p in points}, rule)
    return rows, parts


def shape_of(out):
    """(n, arcs) of the out-neighbourhood of the first vertex."""
    outset = {v: frozenset(x) for v, x in out.items()}
    nbl, arcs = neighbourhood(out, outset, next(iter(out)))
    return len(nbl), arcs


# ---------------------------------------------------------------- the local argument for "no realization"


def embeddings(points, arcs, n):
    """All one-to-one maps of `points` into 0..n-1 that keep arcs and non-arcs of the digraph `arcs`."""
    points = list(points)
    found = []
    image: dict[int, int] = {}

    def go(i):
        if i == len(points):
            found.append(dict(image))
            return
        a = points[i]
        taken = set(image.values())
        for b in range(n):
            if b in taken:
                continue
            if all(((a, c) in arcs) == ((b, image[c]) in arcs) and ((c, a) in arcs) == ((image[c], b) in arcs) for c in points[:i]):
                image[a] = b
                go(i + 1)
                del image[a]

    go(0)
    return found


def fits(n, arcs, j, k, first_only=False):
    """How the neighbourhoods of v, y = role j, x = role k could fit: the number of (e, F, M) of the local argument.

    e: roles in N+(y) of the common out-neighbours of v and y. F, M: roles in N+(x) of its out-neighbours that lie in N+(v),
    resp. N+(y). A vertex in both must get one role; different vertices get different roles.
    """
    succ = {v: [w for w in range(n) if (v, w) in arcs] for v in range(n)}
    both = [w for w in succ[k] if w in succ[j]]
    known: dict[int, list] = {}

    def ways(v):
        if v not in known:
            known[v] = embeddings(succ[v], arcs, n)
        return known[v]

    count = 0
    for e in ways(j):
        for F in ways(k):
            apart = {F[w] for w in succ[k] if w not in both}
            for M in ways(e[k]):
                if all(M[e[w]] == F[w] for w in both) and not (apart & set(M.values())):
                    count += 1
                    if first_only:
                        return count
    return count


def excluded(n, arcs):
    """True if for some arc the local argument leaves no way: then the digraph has no realization."""
    return any(fits(n, arcs, j, k, True) == 0 for j, k in sorted(arcs))


def derivation_holds(out, n, arcs):
    """Each step of the local argument, on a real realization `out` of (n, arcs)."""
    outset = {v: frozenset(x) for v, x in out.items()}
    succ = {v: [w for w in range(n) if (v, w) in arcs] for v in range(n)}

    known = {}

    def roles(v):
        if v not in known:
            nbl, found = neighbourhood(out, outset, v)
            f = iso_map(n, arcs, found)
            known[v] = None if f is None else {a: nbl[f[a]] for a in range(n)}
        return known[v]

    def keeps(points, m):
        points = list(points)
        return len(set(m[a] for a in points)) == len(points) and all(((a, b) in arcs) == ((m[a], m[b]) in arcs) for a in points for b in points if a != b)

    for v in out:
        f = roles(v)
        if f is None:
            return False
        for j, k in arcs:
            y, x = f[j], f[k]
            g, h = roles(y), roles(x)
            if g is None or h is None:
                return False
            g_back = {z: a for a, z in g.items()}
            h_back = {z: a for a, z in h.items()}
            if outset[v] & outset[y] != {f[w] for w in succ[j]}:
                return False
            e = {w: g_back[f[w]] for w in succ[j]}
            if not keeps(succ[j], e):
                return False
            if outset[x] & outset[v] != {f[w] for w in succ[k]} or outset[x] & outset[y] != {g[u] for u in succ[e[k]]}:
                return False
            both = [w for w in succ[k] if w in succ[j]]
            if {f[w] for w in succ[k]} & {g[u] for u in succ[e[k]]} != {f[w] for w in both}:
                return False
            F = {w: h_back[f[w]] for w in succ[k]}
            M = {u: h_back[g[u]] for u in succ[e[k]]}
            if not keeps(succ[k], F) or not keeps(succ[e[k]], M):
                return False
            if not all(M[e[w]] == F[w] for w in both) or {F[w] for w in succ[k] if w not in both} & set(M.values()):
                return False
    return True


# ---------------------------------------------------------------- the sections


def section_tools(rng):
    print("== the tools of this program", flush=True)
    agree = True
    for n in range(0, 4):
        pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
        graphs = [frozenset(p for p, bit in zip(pairs, bits) if bit) for bits in product((0, 1), repeat=len(pairs))]
        for first in graphs:
            for second in graphs:
                agree = agree and (iso_map(n, first, second) is not None) == iso_brute(n, first, second)
    check(agree, "isomorphism test agrees with the search over all bijections, all pairs of digraphs with at most 3 points")
    agree, yes = True, 0
    for _ in range(1500):
        n = rng.choice((4, 5))
        pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
        first = frozenset(p for p in pairs if rng.randrange(100) < 35)
        if rng.randrange(2):
            perm = list(range(n))
            rng.shuffle(perm)
            second = frozenset((perm[a], perm[b]) for a, b in first)
            if rng.randrange(3) == 0 and second:  # move one arc: same number of arcs, often not isomorphic
                gone = rng.choice(sorted(second))
                new = rng.choice([p for p in pairs if p not in second] or [gone])
                second = (second - {gone}) | {new}
        else:
            second = frozenset(p for p in pairs if rng.randrange(100) < 35)
        answer = iso_map(n, first, second) is not None
        yes += answer
        agree = agree and answer == iso_brute(n, first, second)
    check(agree and 100 < yes < 1400, f"isomorphism test agrees with the search over all bijections, 1500 random pairs with 4 or 5 points ({yes} isomorphic)")

    labelled = [sum(1 for _ in labelled_orders(n)) for n in range(5)]
    check(labelled == [1, 1, 3, 19, 219], f"number of strict partial orders on n labelled points, n = 0..4: {labelled}")
    classes = {n: order_classes(n) for n in range(7)}
    counts = [len(classes[n]) for n in range(7)]
    check(counts == [1, 1, 2, 5, 16, 63, 318], f"number of posets up to isomorphism, n = 0..6: {counts}")
    orbit = [sum(factorial(n) // automorphisms(n, arcs) for arcs in classes[n]) for n in range(6)]
    check(orbit == [1, 1, 3, 19, 219, 4231], f"the classes give the right number of labelled orders, n = 0..5: {orbit}")
    return classes


def section_theorem1_points(classes, rng):
    print("== Theorem 1 with one-point parts (the corollary), from the text", flush=True)
    for n in range(5):
        good, opposite, size, steps, how_many = True, False, True, True, 0
        for less in labelled_orders(n):
            rows, parts = with_points(n, less)
            out = plain(rows)
            how_many += 1
            size = size and len(out) == 4**n
            good = good and realizes(out, n, less)
            steps = steps and proof_steps(rows, parts, less)
            opposite = opposite or has_opposite(out)
        check(good, f"n = {n}: G realizes P by the definition, all {how_many} labelled posets")
        check(steps, f"n = {n}: no loops, no double arcs, arcs exactly as in the proof, all {how_many} labelled posets")
        check(size and not opposite, f"n = {n}: 4^n vertices and no two opposite arcs, all {how_many} labelled posets")
    good, steps, opposite = True, True, False
    for less in classes[5]:
        rows, parts = with_points(5, less)
        out = plain(rows)
        good = good and len(out) == 1024 and realizes(out, 5, less)
        steps = steps and proof_steps(rows, parts, less)
        opposite = opposite or has_opposite(out)
    check(good, "n = 5: G realizes P by the definition, all 63 posets up to isomorphism")
    check(steps and not opposite, "n = 5: steps of the proof and no opposite arcs, all 63 posets up to isomorphism")

    def relabelled(n, less):
        perm = list(range(n))
        rng.shuffle(perm)
        return frozenset((perm[a], perm[b]) for a, b in less)

    good, steps = True, True
    for less in rng.sample(classes[5], 12):
        less = relabelled(5, less)
        rows, parts = with_points(5, less)
        good = good and realizes(plain(rows), 5, less)
        steps = steps and proof_steps(rows, parts, less)
    check(good and steps, "n = 5: 12 posets with a random numbering (arcs not all upwards)")
    good, steps, opposite = True, True, False
    for less in classes[6]:
        rows, parts = with_points(6, less)
        out = plain(rows)
        good = good and len(rows) == 4096 and realizes(out, 6, less)
        steps = steps and proof_steps(rows, parts, less)
        opposite = opposite or has_opposite(out)
    check(good, "n = 6: G realizes P by the definition, all 318 posets up to isomorphism, 4096 vertices each")
    check(steps and not opposite, "n = 6: steps of the proof and no opposite arcs, all 318 posets up to isomorphism")
    good, steps = True, True
    for less in rng.sample(classes[6], 6):
        less = relabelled(6, less)
        rows, parts = with_points(6, less)
        good = good and len(rows) == 4096 and realizes(plain(rows), 6, less)
        steps = steps and proof_steps(rows, parts, less)
    check(good and steps, "n = 6: 6 posets with a random numbering (arcs not all upwards)")
    good = True
    for _ in range(3):
        pairs = list(combinations(range(7), 2))
        less = frozenset(closure(p for p in pairs if rng.randrange(100) < 22))
        less = relabelled(7, less)
        rows, parts = with_points(7, less)
        good = good and is_strict_order(7, less) and len(rows) == 16384 and realizes(plain(rows), 7, less) and proof_steps(rows, parts, less)
    check(good, "n = 7: 3 random posets with a random numbering, 16384 vertices each")

    # the corollary: height at most 1 means transitive; a component is again a realization
    good, how_many = True, 0
    for n in range(1, 5):
        pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
        for bits in product((0, 1), repeat=len(pairs)):
            arcs = frozenset(p for p, bit in zip(pairs, bits) if bit)
            if acyclic(n, arcs) and height(n, arcs) <= 1:
                how_many += 1
                good = good and transitive(arcs)
    check(good and how_many > 100, f"every acyclic digraph of height at most 1 with at most 4 labelled points is transitive ({how_many} digraphs)")
    good, pieces = True, 0
    for n in range(1, 5):
        for less in classes[n]:
            if not weakly_connected(n, less):
                continue
            out = plain(with_points(n, less)[0])
            touch = {v: set(x) for v, x in out.items()}
            for v, x in out.items():
                for z in x:
                    touch[z].add(v)
            left = set(out)
            while left:
                start = next(iter(left))
                part, stack = {start}, [start]
                while stack:
                    for z in touch[stack.pop()]:
                        if z not in part:
                            part.add(z)
                            stack.append(z)
                good = good and all(set(out[v]) <= part for v in part) and realizes({v: out[v] for v in part}, n, less)
                pieces += 1
                left -= part
    check(good, f"connected posets with at most 4 points: every component of G is a realization ({pieces} components)")


def catalogue(rng):
    """Digraphs G_p that realize something, each checked from the definition, with the digraph H_p they realize."""
    arc_big = plain(with_points(2, frozenset({(0, 1)}))[0])
    number = {v: i for i, v in enumerate(arc_big)}
    named = {
        "point (triangle)": dict(TRIANGLE),
        "point (5-cycle)": cayley(5, (1,)),
        "no point (one vertex)": {0: ()},
        "two points": cayley(7, (1, 3)),
        "arc": cayley(5, (1, 2)),
        "arc (Theorem 1, 16 vertices)": {number[v]: tuple(number[z] for z in x) for v, x in arc_big.items()},
        "both arcs": cayley(3, (1, 2)),
        "path of two arcs": cayley(9, (1, 2, 5)),
    }
    for _ in range(14):
        m = rng.randrange(4, 9)
        jumps = tuple(sorted(rng.sample(range(1, m), rng.randrange(1, 4))))
        named[f"Z_{m} with jumps {jumps}"] = cayley(m, jumps)
    out = []
    good = True
    for name, g in named.items():
        n, arcs = shape_of(g)
        good = good and realizes(g, n, arcs) and all(v not in x and len(set(x)) == len(x) for v, x in g.items())
        out.append((name, g, (n, arcs)))
    check(good, f"the {len(out)} parts used below realize their digraphs (by the definition)")
    wanted = {"arc": (2, {(0, 1)}), "both arcs": (2, {(0, 1), (1, 0)}), "two points": (2, set()), "path of two arcs": (3, {(0, 1), (1, 2)})}
    good = all(any(nm == name and shape[0] == n and iso_map(n, frozenset(arcs), shape[1]) is not None for nm, _, shape in out) for name, (n, arcs) in wanted.items())
    check(good, "the named parts realize: an arc, two opposite arcs, two points without arc, a path of two arcs")
    return out


def section_theorem1_parts(parts_list, rng):
    print("== Theorem 1 with other parts, from the text", flush=True)
    orders = [(n, less) for n in range(4) for less in labelled_orders(n)]
    done, with_opposite, good, steps, remark, biggest = 0, 0, True, True, True, 0
    tries = 0
    forced = [("both arcs",), ("no point (one vertex)",), ("arc (Theorem 1, 16 vertices)",), ("path of two arcs",)]
    while done < 170 and tries < 5000:
        tries += 1
        n, less = orders[rng.randrange(len(orders))] if done >= 30 else orders[done % len(orders)]
        chosen = [parts_list[rng.randrange(len(parts_list))] for _ in range(n)]
        if n and tries <= 400 and tries % 3 == 0:
            want = forced[tries % len(forced)][0]
            chosen[rng.randrange(n)] = next(t for t in parts_list if t[0] == want)
        size = 1
        for _, g, _ in chosen:
            size *= len(g) + 1
        if size > 2500 or sum(shape[0] for _, _, shape in chosen) > 9:
            continue
        points = list(range(n))
        real = {p: chosen[p][1] for p in points}
        fixed = {p: rng.choice(sorted(real[p])) for p in points}
        rows, parts = theorem1(points, less, real, fixed)
        out = plain(rows)
        total, target = composition(points, less, {p: chosen[p][2] for p in points})
        good = good and len(out) == size and realizes(out, total, target)
        steps = steps and proof_steps(rows, parts, less)
        if any(has_opposite(real[p]) for p in points):
            with_opposite += 1
        else:
            remark = remark and not has_opposite(out)
        biggest = max(biggest, size)
        done += 1
    check(done == 170 and good, f"G realizes P[H_p] by the definition: {done} cases, posets with at most 3 points (every labelling), random parts and random fixed vertex, up to {biggest} vertices")
    check(steps, f"no loops, no double arcs, arcs exactly as in the proof: the same {done} cases")
    check(remark and 20 < with_opposite < done - 20, f"remark: no opposite arcs in G when no part has them ({done - with_opposite} cases; {with_opposite} more cases have a part with opposite arcs)")


def section_wrong_theorem1(parts_list, classes, rng):
    print("== wrong variants of Theorem 1 (each must be noticed)", flush=True)
    chain2 = frozenset({(0, 1)})
    chain3 = frozenset({(0, 1), (0, 2), (1, 2)})
    vee = frozenset({(0, 1), (0, 2)})
    wedge = frozenset({(0, 2), (1, 2)})
    enn = frozenset({(0, 2), (1, 2), (1, 3)})
    for rule, n, less in [
        ("nothing reset", 2, chain2),
        ("reset above", 3, vee),
        ("reset comparable", 3, chain3),
        ("reset all others", 2, chain2),
        ("star without arcs", 2, chain2),
        ("star entered", 2, chain2),
    ]:
        rows, _ = with_points(n, less, rule)
        noticed(realizes(plain(rows), n, less), f"rule '{rule}', poset {sorted(less)}")
    # the cover relation in place of the order: the path 0 -> 1 -> 2 as "poset"
    path = frozenset({(0, 1), (1, 2)})
    rows, _ = with_points(3, path)
    noticed(realizes(plain(rows), 3, path), "the relation of covers 0 -> 1 -> 2 used in place of the order, target the path")
    noticed(realizes(plain(rows), 3, chain3), "the relation of covers 0 -> 1 -> 2 used in place of the order, target the chain")
    rows, _ = with_points(3, chain3, "reset only covered")
    noticed(realizes(plain(rows), 3, chain3), "rule 'reset only the points covered by p', chain with 3 points")
    # no new vertex, with a part that has opposite arcs
    digon = next(t for t in parts_list if t[0] == "both arcs")
    point = next(t for t in parts_list if t[0] == "point (triangle)")
    rows, _ = theorem1([0, 1], chain2, {0: point[1], 1: digon[1]}, {0: 0, 1: 0}, "old vertex")
    total, target = composition([0, 1], chain2, {0: point[2], 1: digon[2]})
    noticed(realizes(plain(rows), total, target), "rule 'an old vertex in place of *', a point below two opposite arcs")
    # a poset swapped for another
    good_rows = {name: plain(with_points(n, less)[0]) for name, n, less in [("chain2", 2, chain2), ("vee", 3, vee), ("chain3", 3, chain3), ("enn", 4, enn)]}
    noticed(realizes(good_rows["chain2"], 2, frozenset()), "G of the chain with 2 points claimed for 2 points without arc")
    noticed(realizes(good_rows["vee"], 3, wedge), "G of 0 < 1, 0 < 2 claimed for its dual 0 < 2, 1 < 2")
    noticed(realizes(good_rows["chain3"], 3, path), "G of the chain with 3 points claimed for the path 0 -> 1 -> 2 (cover relation)")
    noticed(realizes(good_rows["enn"], 4, frozenset({(0, 2), (0, 3), (1, 2), (1, 3)})), "G of a -> c, b -> c, b -> d claimed for all arcs from 2 points to 2 points")
    noticed(realizes(good_rows["enn"], 4, frozenset({(0, 2), (1, 2), (1, 3), (0, 3), (0, 1)})), "G of a -> c, b -> c, b -> d claimed for a poset with 5 arcs")
    # one arc of G removed, added, or turned to another vertex
    base = good_rows["enn"]
    vertices = list(base)
    v = vertices[rng.randrange(len(vertices))]
    less_one = dict(base)
    less_one[v] = base[v][1:]
    noticed(realizes(less_one, 4, enn), "one arc of G removed")
    extra = next(z for z in vertices if z != v and z not in base[v])
    more = dict(base)
    more[v] = base[v] + [extra]
    noticed(realizes(more, 4, enn), "one arc of G added")
    turned = dict(base)
    turned[v] = base[v][:-1] + [extra]
    noticed(realizes(turned, 4, enn), "one arc of G turned to another vertex")
    loop = dict(base)
    loop[v] = base[v][:-1] + [v]
    noticed(realizes(loop, 4, enn), "one arc of G replaced by a loop")
    noticed(realizes({}, 4, enn), "the digraph without vertices as a realization")
    # the steps of the proof on a wrong rule
    rows, parts = with_points(3, chain3, "reset comparable")
    noticed(proof_steps(rows, parts, chain3), "steps of the proof under the rule 'reset comparable'")

    # Not a wrong variant, only reported: an old vertex in place of * when no part has opposite arcs.
    still, cases = True, 0
    for n in range(1, 5):
        for less in classes[n]:
            rows, _ = with_points(n, less, "old vertex")
            still = still and len(rows) == 3**n and realizes(plain(rows), n, less)
            cases += 1
    print(f"   note (no check): with triangles as parts and an old vertex in place of *, G still realizes P in {'all' if still else 'NOT all'} {cases} posets with at most 4 points", flush=True)


def section_record(classes):
    print("== the recorded result.json, read as data", flush=True)
    try:
        with open(RECORD, encoding="utf-8") as handle:
            record = json.load(handle)
    except (OSError, ValueError) as error:
        check(False, f"cannot read {RECORD} (run from the repository root): {error}")
        return None
    entries = record.get("posets", [])
    check(sorted(record) == ["none", "posets"] and len(entries) == 15, "the record has 15 posets and a list 'none'")
    good, same, connected, seen = True, True, True, {n: [] for n in range(8)}
    for entry in entries:
        n = entry["poset"]["points"]
        less = frozenset((a, b) for a, b in entry["poset"]["arcs"])
        big = entry["realization"]
        whole = type(n) is int and all(type(w) is int for x in big for w in x)
        out = {v: list(x) for v, x in enumerate(big)}
        good = good and whole and is_strict_order(n, less) and realizes(out, n, less)
        connected = connected and weakly_connected(n, less)
        seen[n].append(less)
        mine = plain(with_points(n, less)[0])
        number = {y: i for i, y in enumerate(mine)}
        same = same and len(mine) == len(big) and all(sorted(number[z] for z in mine[y]) == sorted(big[number[y]]) for y in mine)
    check(good, "each recorded digraph realizes its poset (by the definition, own isomorphism test)")
    check(same, "each recorded digraph is the digraph of Theorem 1 built here from the text (triangles, vertices numbered in the order of the product)")
    complete = connected
    for n in range(1, 5):
        wanted = [less for less in classes[n] if weakly_connected(n, less)]
        complete = complete and len(seen[n]) == len(wanted) and all(sum(1 for got in seen[n] if iso_map(n, got, w) is not None) == 1 for w in wanted)
    check(complete and [len(seen[n]) for n in range(1, 5)] == [1, 1, 3, 10], "the recorded posets are the connected posets with 1 to 4 points, each once: 1, 1, 3, 10")
    return record


def section_theorem2(record, classes, rng):
    print("== Theorem 2: the statements of the proof, on the digraph H", flush=True)
    names = ["j", "k", "k'", "a", "b", "c"]
    j, k, k2, a, b, c = range(6)
    text = {"j": ["k", "k'", "a", "b"], "k": ["a", "b", "c"], "k'": ["b", "c"]}
    H = frozenset((names.index(s), names.index(t)) for s, ts in text.items() for t in ts)
    n = 6
    check(len(H) == 9 and acyclic(n, H) and height(n, H) == 2 and not transitive(H) and not any((y, x) in H for x, y in H), "H has 6 points and 9 arcs, is acyclic of height 2, not transitive, no opposite arcs")
    if record is not None:
        none = record.get("none", [])
        check(len(none) == 1 and none[0].get("points") == 6 and frozenset(tuple(x) for x in none[0].get("arcs", [])) == H, "the recorded digraph 'none' is H with j, k, k', a, b, c = 0..5")

    def apart(arcs):
        return {frozenset(p) for p in combinations(range(n), 2) if p not in arcs and p[::-1] not in arcs}

    free = apart(H)
    check(free == {frozenset(p) for p in [(j, c), (k, k2), (k2, a), (a, b), (a, c), (b, c)]}, "the pairs without an arc are jc, kk', k'a, ab, ac, bc")

    def triples(arcs):
        gap = apart(arcs)
        return [t for t in combinations(range(n), 3) if all(frozenset(p) in gap for p in combinations(t, 2))]

    check(triples(H) == [(a, b, c)], "(i): {a, b, c} is the only set of three points without arcs")
    D = [k, k2, a, b]
    inside = {(x, y) for x, y in H if x in D and y in D}
    check(inside == {(k, a), (k, b), (k2, b)}, "D has the arcs k -> a, k -> b, k' -> b")
    check({frozenset(p) for p in combinations(D, 2) if frozenset(p) in free} == {frozenset((k, k2)), frozenset((k2, a)), frozenset((a, b))}, "the pairs without an arc in D form the path k, k', a, b")

    def induced_paths():
        found = []
        for xs in permutations(range(n), 4):
            edges = {frozenset(p) for p in combinations(xs, 2) if frozenset(p) in free}
            if edges == {frozenset((xs[0], xs[1])), frozenset((xs[1], xs[2])), frozenset((xs[2], xs[3]))}:
                found.append(xs)
        return found

    paths = induced_paths()
    check(sorted(paths) == sorted([(k, k2, a, b), (k, k2, a, c), (k2, a, c, j), (b, a, k2, k), (c, a, k2, k), (j, c, a, k2)]), "the induced paths with four points in the graph of pairs without an arc are k k' a b, k k' a c, k' a c j and their reversals")
    fine = [xs for xs in paths if (xs[0], xs[2]) in H and (xs[0], xs[3]) in H and (xs[1], xs[3]) in H]
    check(sorted(fine) == [(k, k2, a, b), (k, k2, a, c)], "of these, only k k' a b and k k' a c have x1 -> x3, x1 -> x4, x2 -> x4")
    check((k2, j) not in H and (c, k2) not in H and not any(x in (b, c) for x, _ in H), "the reasons given: no arc k' -> j, no arc c -> k', b and c have no out-neighbours")
    maps = embeddings(D, H, n)
    by_all = [dict(zip(D, im)) for im in permutations(range(n), 4) if all(((x, y) in H) == ((im[D.index(x)], im[D.index(y)]) in H) for x in D for y in D if x != y)]
    check(len(maps) == 2 and sorted(sorted(m.items()) for m in maps) == sorted(sorted(m.items()) for m in by_all) and all(m[k] == k for m in maps), "(ii): the maps of D into H that keep arcs and non-arcs are 2 in number (all 360 one-to-one maps tried) and send k to k")
    succ = {v: {w for w in range(n) if (v, w) in H} for v in range(n)}
    check(succ[j] == set(D) and succ[k] == {a, b, c} and c not in succ[j] and (j, k) in H, "the roles used: N+(j) = {k, k', a, b}, N+(k) = {a, b, c}, no arc j -> c, arc j -> k")
    # the last step, in numbers: for every e of (ii), the roles a, b, c in N+(v) and in N+(y) give two sets of three vertices
    # in N+(x) without arcs; they share exactly the common out-neighbours of j and k, which are 2, so they are different.
    check(all(m[k] == k and len(succ[j] & succ[k]) == 2 for m in maps) and len(triples(H)) == 1, "the two sets of three in N+(x) share only the roles a, b of N+(v), so they differ, while a copy of H has one such set")
    check(fits(n, H, j, k) == 0, "own version of the local argument: for the arc j -> k the three neighbourhoods fit in no way")
    stuck = [(names[x], names[y]) for x, y in sorted(H) if fits(n, H, x, y) == 0]
    print(f"   note: arcs of H for which the local argument leaves no way: {stuck}", flush=True)

    print("== Theorem 2: the local argument must not exclude digraphs that have realizations", flush=True)
    wrongly = sum(1 for m in range(1, 6) for less in classes[m] if less and excluded(m, less))
    check(wrongly == 0, "the local argument excludes no poset with at most 5 points (all have realizations by Theorem 1)")
    good, cases = True, 0
    for m in range(2, 5):
        for less in classes[m]:
            if less:
                good = good and derivation_holds(plain(with_points(m, less)[0]), m, less)
                cases += 1
    check(good, f"each step of the local argument holds in the realizations of Theorem 1, every vertex and every arc ({cases} posets with at most 4 points)")
    path = frozenset({(0, 1), (1, 2)})
    walk = cayley(9, (1, 2, 5))
    check(realizes(walk, 3, path) and derivation_holds(walk, 3, path) and not excluded(3, path), "the same for the path 0 -> 1 -> 2 (not transitive) and its realization on Z_9")
    count, hit = 0, 0
    for m in range(1, 6):
        pairs = list(combinations(range(m), 2))
        for bits in product((0, 1), repeat=len(pairs)):
            arcs = frozenset(p for p, bit in zip(pairs, bits) if bit)
            count += 1
            hit += bool(arcs) and excluded(m, arcs)
    check(hit == 0, f"RESULT.md, 'excludes none with fewer than 6 points': all {count} acyclic digraphs with at most 5 points and arcs upwards, none excluded")

    print("== wrong variants of Theorem 2 (each must be noticed)", flush=True)
    noticed(transitive(H), "H is transitive")
    noticed(height(n, H) == 1, "H has height 1")
    noticed(triples(H - {(k2, b)}) == [(a, b, c)], "(i) for H without the arc k' -> b")
    noticed(all(m[b] == b for m in maps), "(ii) with b in place of k: every map sends b to b")
    noticed(sorted(paths) == sorted([(k, k2, a, b), (k, k2, a, c), (b, a, k2, k), (c, a, k2, k)]), "the list of induced paths without k' a c j")
    plus = H | {(j, c)}
    noticed(not transitive(plus) or excluded(n, plus), "H with the arc j -> c added (a poset) has no realization")
    noticed(excluded(4, frozenset({(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)})), "the chain with 4 points has no realization")
    noticed(excluded(4, frozenset({(0, 2), (1, 2), (1, 3)})), "the poset a -> c, b -> c, b -> d has no realization")
    swapped = frozenset((5 - y, 5 - x) for x, y in H)
    noticed(iso_map(n, H, swapped) is not None, "H swapped for its reverse (all arcs turned)")


def main():
    begin = time.monotonic_ns()
    rng = random.Random(20261228)
    classes = section_tools(rng)
    section_theorem1_points(classes, rng)
    parts_list = catalogue(rng)
    section_theorem1_parts(parts_list, rng)
    section_wrong_theorem1(parts_list, classes, rng)
    record = section_record(classes)
    section_theorem2(record, classes, rng)
    seconds = (time.monotonic_ns() - begin) // 10**9
    print(f"wrong variants noticed ({len(NOTICED)}):")
    for label in NOTICED:
        print("   - " + label)
    print(f"out-neighbourhoods compared with the definition: {NEIGHBOURHOODS[0]}; run time about {seconds} s")
    print(f"checks: {CHECKS}, failures: {FAILURES}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
