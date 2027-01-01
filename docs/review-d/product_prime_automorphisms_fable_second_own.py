"""Reviewer's own check of problems/product_prime_automorphisms (account D, 2027-01-01).

Imports nothing from problems/. Integers only. networkx is used for one thing: the list of all graphs
with at most 7 vertices (nx.graph_atlas_g); for n <= 6 that list is compared with an own enumeration.

Parts (each prints how many checks it made):
  atlas     the list of graphs: counts for n <= 7, complete and without repeats for n <= 6
  search    the two ways to decide "has an automorphism f with f^p = 1 and exactly c fixed vertices" agree
  theorem   (A) for p = 2, 3, 5, 7 and (B), for all pairs of graphs in the size table below, Cartesian and strong,
            K_1 included, connected or not; Corollary 1 on the same pairs
  families  the same on unions a0*K1 + a1*Q + a2*(Q*Q) (coefficients can cancel modulo p), on products with repeated
            factors (G*G, G*(G*G)), on disjoint unions with multiplicities, and on graphs with many vertices of the
            same closed neighbourhood
  section2  PROOF.md section 2 from the definitions: classes, quotient, weights, N(s), both directions
  p2lemma   (P2) on explicit products of prime graphs (all automorphisms computed), and the main lemma of
            section 3 on them for all small weights: t1, t2 keep the weights, the functions b_O, the counts
  section4  PROOF.md section 4 (i) and (iii) on all graphs with at most 7 vertices
  wrong     deliberately wrong variants; each one must be noticed
  more      (only when named) the Theorem for the sizes (3,7) and (4,6); for other sizes see more_by_size.py

Run:  python product_prime_automorphisms_fable_own.py            (all parts)
      python product_prime_automorphisms_fable_own.py theorem    (one part)
Exit code 0 only if every part passes.
"""

from __future__ import annotations

import sys
import time
from collections import Counter
from itertools import combinations, permutations, product

import networkx as nx

CHECKS = 0


class Failure(Exception):
    pass


def check(condition: bool, message: str) -> None:
    global CHECKS
    CHECKS += 1
    if not condition:
        raise Failure(message)


# ---------------------------------------------------------------- graphs as lists of bit masks


def bits(mask: int):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def from_edges(n: int, edges) -> list[int]:
    adj = [0] * n
    for a, b in edges:
        assert a != b
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return adj


def edge_count(adj: list[int]) -> int:
    return sum(x.bit_count() for x in adj) // 2


def colours(adj: list[int], start: list[int] | None = None) -> list[int]:
    """Colour refinement; any automorphism that keeps `start` keeps these colours."""
    n = len(adj)
    col = list(start) if start is not None else [0] * n
    rank = {c: i for i, c in enumerate(sorted(set(col)))}
    col = [rank[c] for c in col]
    while True:
        sig = [(col[v], tuple(sorted(col[u] for u in bits(adj[v])))) for v in range(n)]
        rank = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [rank[s] for s in sig]
        if len(rank) == len(set(col)):
            return new
        col = new


def automorphisms(adj: list[int], start: list[int] | None = None, cap: int | None = None):
    """All automorphisms (as tuples) that keep the colouring `start`. Raises OverflowError after `cap` of them."""
    n = len(adj)
    col = colours(adj, start)
    size = Counter(col)
    order: list[int] = []
    left = set(range(n))
    while left:  # small classes first, then vertices tied to what is already placed
        v = min(left, key=lambda u: (size[col[u]], -sum(1 for w in order if adj[u] >> w & 1), u))
        order.append(v)
        left.discard(v)
    img = [-1] * n
    found = 0

    def rec(i: int, used: int):
        nonlocal found
        if i == n:
            found += 1
            if cap is not None and found > cap:
                raise OverflowError
            yield tuple(img)
            return
        v = order[i]
        nv = adj[v]
        for w in range(n):
            if col[w] != col[v] or used >> w & 1:
                continue
            nw = adj[w]
            if all((nv >> u & 1) == (nw >> img[u] & 1) for u in order[:i]):
                img[v] = w
                yield from rec(i + 1, used | 1 << w)
                img[v] = -1

    yield from rec(0, 0)


def power_is_identity(f, p: int) -> bool:
    for v in range(len(f)):
        x = v
        for _ in range(p):
            x = f[x]
        if x != v:
            return False
    return True


def kinds_by_group(adj: list[int], primes, cap: int | None = None) -> set[tuple[int, int]]:
    """All (p, c) such that some automorphism f has f^p = 1 and exactly c fixed vertices. Whole group listed."""
    out = set()
    for f in automorphisms(adj, cap=cap):
        c = sum(f[v] == v for v in range(len(f)))
        for p in primes:
            if (p, c) not in out and power_is_identity(f, p):
                out.add((p, c))
    return out


def has_map(adj: list[int], p: int, fixed: int, budget: int = 3_000_000) -> bool:
    """Is there an automorphism f with f^p = 1 and exactly `fixed` fixed vertices? Built cycle by cycle."""
    n = len(adj)
    if fixed > n or (n - fixed) % p:
        return False
    if n > 1 and len(components(adj)) == 1:
        # the complement has the same automorphisms; if it falls into pieces, search there (the search works piece by piece)
        other = [~adj[v] & ((1 << n) - 1) & ~(1 << v) for v in range(n)]
        if len(components(other)) > 1:
            adj = other
    col = colours(adj)
    # a colour class is a union of orbits, so its fixed vertices number (its size) modulo p at least
    if sum(s % p for s in Counter(col).values()) > fixed:
        return False
    f = [-1] * n
    state = {"dom": 0, "img": 0, "nodes": 0}
    comp_masks = [sum(1 << v for v in c) for c in components(adj)]
    comp_of = [next(c for c in comp_masks if c >> v & 1) for v in range(n)]
    dead: set[tuple[int, int]] = set()  # (assigned whole components, fixed vertices left) from which no completion exists

    def ok(a: int, b: int) -> bool:
        if col[a] != col[b] or state["img"] >> b & 1:
            return False
        na, nb = adj[a], adj[b]
        return all((na >> u & 1) == (nb >> f[u] & 1) for u in bits(state["dom"]))

    def put(a: int, b: int) -> None:
        f[a] = b
        state["dom"] |= 1 << a
        state["img"] |= 1 << b

    def take(a: int) -> None:
        b = f[a]
        f[a] = -1
        state["dom"] ^= 1 << a
        state["img"] ^= 1 << b

    def solve(left: int) -> bool:
        state["nodes"] += 1
        if state["nodes"] > budget:
            raise OverflowError
        free = [u for u in range(n) if f[u] < 0]
        if not free:
            return left == 0
        dom = state["dom"]
        # When the assigned vertices are whole components mapped onto themselves, what is left does not depend on how
        # they were mapped (no edges run between them and the rest), so a failure from here is remembered.
        key = None
        if dom == state["img"] and all(c & dom in (0, c) for c in comp_masks):
            key = (dom, left)
            if key in dead:
                return False
        count = Counter(col[u] for u in free)
        # stay inside a component that is already partly assigned; there, the smallest colour class first
        v = min(free, key=lambda u: (not comp_of[u] & dom, count[col[u]], u))
        if left and ok(v, v):
            put(v, v)
            if solve(left - 1):
                return True
            take(v)
        if count[col[v]] >= p and chain(v, v, 1, left):
            return True
        if key is not None:
            dead.add(key)
        return False

    def chain(v: int, cur: int, length: int, left: int) -> bool:
        if length == p:
            if not ok(cur, v):
                return False
            put(cur, v)
            if solve(left):
                return True
            take(cur)
            return False
        for w in range(n):
            if f[w] < 0 and w != v and ok(cur, w):
                put(cur, w)
                if chain(v, w, length + 1, left):
                    return True
                take(cur)
        return False

    return solve(fixed)


def times(one: list[int], two: list[int], strong: bool) -> list[int]:
    """Cartesian or strong product; vertex (a, b) has number a * len(two) + b."""
    n, m = len(one), len(two)
    out = [0] * (n * m)
    for a in range(n):
        for b in range(m):
            mask = 0
            for d in bits(two[b]):
                mask |= 1 << (a * m + d)
            for c in bits(one[a]):
                mask |= 1 << (c * m + b)
                if strong:
                    for d in bits(two[b]):
                        mask |= 1 << (c * m + d)
            out[a * m + b] = mask
    return out


def union(parts: list[list[int]]) -> list[int]:
    out: list[int] = []
    for g in parts:
        shift = len(out)
        out.extend(x << shift for x in g)
    return out


def components(adj: list[int]) -> list[list[int]]:
    n = len(adj)
    seen = 0
    out = []
    for s in range(n):
        if seen >> s & 1:
            continue
        comp, stack = 1 << s, [s]
        while stack:
            for w in bits(adj[stack.pop()] & ~comp):
                comp |= 1 << w
                stack.append(w)
        seen |= comp
        out.append(list(bits(comp)))
    return out


def induced(adj: list[int], verts: list[int]) -> list[int]:
    place = {v: i for i, v in enumerate(verts)}
    return [sum(1 << place[w] for w in bits(adj[v]) if w in place) for v in verts]


def is_connected(adj: list[int]) -> bool:
    return len(adj) > 0 and len(components(adj)) == 1


_CANON: dict[tuple[int, ...], tuple[int, ...]] = {}


def canon(adj: list[int]) -> tuple[int, ...]:
    """Least adjacency list over all renumberings (at most 7 vertices)."""
    key = tuple(adj)
    if key not in _CANON:
        n = len(adj)
        assert n <= 7
        best = None
        for perm in permutations(range(n)):
            new = [0] * n
            for v in range(n):
                new[perm[v]] = sum(1 << perm[w] for w in bits(adj[v]))
            t = tuple(new)
            if best is None or t < best:
                best = t
        _CANON[key] = best
    return _CANON[key]


# ---------------------------------------------------------------- the list of graphs

ATLAS: dict[int, list[list[int]]] = {}


def load_atlas() -> None:
    if ATLAS:
        return
    for g in nx.graph_atlas_g():
        n = g.number_of_nodes()
        if n >= 1:
            ATLAS.setdefault(n, []).append(from_edges(n, g.edges()))


def part_atlas() -> None:
    load_atlas()
    check([len(ATLAS[n]) for n in range(1, 8)] == [1, 2, 4, 11, 34, 156, 1044], "numbers of graphs with 1..7 vertices")
    for n in range(1, 7):  # own enumeration: orbits of edge sets under all renumberings
        pairs = list(combinations(range(n), 2))
        index = {e: i for i, e in enumerate(pairs)}
        moves = [[index[tuple(sorted((q[a], q[b])))] for a, b in pairs] for q in permutations(range(n))]
        seen = bytearray(1 << len(pairs))
        reps = set()
        for mask in range(1 << len(pairs)):
            if seen[mask]:
                continue
            on = [i for i in range(len(pairs)) if mask >> i & 1]
            orbit = {sum(1 << mv[i] for i in on) for mv in moves}
            for m2 in orbit:
                seen[m2] = 1
            reps.add(min(orbit))
        mine = set()
        for adj in ATLAS[n]:
            mask = sum(1 << index[(a, b)] for a in range(n) for b in bits(adj[a]) if a < b)
            mine.add(min(sum(1 << mv[i] for i in range(len(pairs)) if mask >> i & 1) for mv in moves))
        check(mine == reps and len(mine) == len(ATLAS[n]), f"the list of graphs with {n} vertices is complete and has no repeats")


PRIMES = (2, 3, 5, 7)
_PROPS: dict[tuple[int, ...], set[tuple[int, int]]] = {}


def props(adj: list[int]) -> set[tuple[int, int]]:
    """For a small graph: all (p, c), from the whole automorphism group."""
    key = tuple(adj)
    if key not in _PROPS:
        _PROPS[key] = kinds_by_group(adj, PRIMES)
    return _PROPS[key]


# ---------------------------------------------------------------- part: the two searches agree


def part_search() -> None:
    load_atlas()
    for n in range(1, 7):
        for adj in ATLAS[n]:
            got = props(adj)
            for p in (2, 3, 5):
                for c in (0, 1, 2):
                    check(has_map(adj, p, c) == ((p, c) in got), f"searches differ, n = {n}, p = {p}, c = {c}, graph {adj}")
    for adj in ATLAS[7][::9]:
        got = props(adj)
        for p in (2, 3, 7):
            for c in (0, 1):
                check(has_map(adj, p, c) == ((p, c) in got), f"searches differ, n = 7, p = {p}, c = {c}, graph {adj}")


# ---------------------------------------------------------------- part: the Theorem on all small pairs

# (vertices of G, vertices of H): all pairs of graphs of these sizes are taken
SIZES = [(1, n) for n in range(1, 8)] + [(2, n) for n in range(2, 8)] + [(3, 3), (3, 4), (3, 5), (3, 6), (4, 4), (4, 5), (5, 5)]
GROUP_CAP = 3000  # products with at most this many automorphisms are also decided from the whole group


UNDECIDED = 0


def statement(g: list[int], h: list[int], strong: bool, primes, variant: str = "", group: bool = False) -> None:
    global UNDECIDED
    try:
        statement_inner(g, h, strong, primes, variant, group)
    except OverflowError:  # a search went over its budget: counted, and the part fails at its end
        UNDECIDED += 1


def statement_inner(g: list[int], h: list[int], strong: bool, primes, variant: str = "", group: bool = False) -> None:
    pg, ph = (props(g) if len(g) <= 7 else None), (props(h) if len(h) <= 7 else None)

    def has(x, px, p, c):
        return ((p, c) in px) if px is not None else has_map(x, p, c)

    big = times(g, h, strong)
    whole = None
    if group:
        try:
            whole = kinds_by_group(big, primes, cap=GROUP_CAP)
        except OverflowError:
            whole = None
    name = "strong" if strong else "Cartesian"
    for p in primes:
        a, b = has(g, pg, p, 0), has(h, ph, p, 0)
        wanted = (a and b) if variant == "A with and" else (a or b)
        got = has_map(big, p, 0)
        if whole is not None:
            check(got == ((p, 0) in whole), f"searches differ on a {name} product, p = {p}: {g} {h}")
        check(got == wanted, f"(A) fails, p = {p}, {name}: {g} {h}")
    a, b = has(g, pg, 2, 1), has(h, ph, 2, 1)
    wanted = (a or b) if variant == "B with or" else (a and b)
    got = has_map(big, 2, 1)
    if whole is not None:
        check(got == ((2, 1) in whole), f"searches differ on a {name} product, one fixed vertex: {g} {h}")
    check(got == wanted, f"(B) fails, {name}: {g} {h}")
    # Corollary 1, from the definition of palindromic
    def pal(x, px):
        return has(x, px, 2, len(x) % 2)

    cor = (pal(g, pg) and pal(h, ph)) or (pal(g, pg) and len(g) % 2 == 0) or (pal(h, ph) and len(h) % 2 == 0)
    check(has_map(big, 2, len(big) % 2) == cor, f"Corollary 1 fails, {name}: {g} {h}")
    if variant == "B for p = 3":
        check(has_map(big, 3, 1) == (has(g, pg, 3, 1) and has(h, ph, 3, 1)), f"(B) with p = 3 fails, {name}: {g} {h}")


MORE_SIZES = [(3, 7), (4, 6)]


def part_more() -> None:
    """Larger pairs; not part of the default run (about four minutes). more_by_size.py runs any size alone, with timing."""
    part_theorem(MORE_SIZES)


def part_theorem(sizes=None, variant: str = "") -> None:
    global UNDECIDED
    UNDECIDED = 0
    load_atlas()
    pairs = 0
    in_folder = 0
    for n, m in sizes or SIZES:
        first, second = ATLAS[n], ATLAS[m]
        for i, g in enumerate(first):
            for h in second[i if n == m else 0 :]:
                pairs += 1
                in_folder += n >= 2 and n * m <= 12
                for strong in (False, True):
                    statement(g, h, strong, [p for p in PRIMES if (n * m) % p == 0 or p == 2], variant, group=n * m <= 12)
    check(UNDECIDED == 0, f"{UNDECIDED} products were not decided within the search budget")
    if sizes is None:
        check(in_folder == 467, f"the folder's range has {in_folder} pairs, not 467")
        print(f"   {pairs} pairs of graphs, each with both products; the folder's 467 pairs are among them")
    elif not variant:
        print(f"   {pairs} pairs of graphs with sizes {sizes}, each with both products")


# ---------------------------------------------------------------- part: families


def blow_up(base: list[int], weights: list[int]) -> list[int]:
    """Each vertex v of base becomes a clique of weights[v] vertices with the same closed neighbourhood."""
    where = []
    for v, w in enumerate(weights):
        where.extend([v] * w)
    n = len(where)
    return [sum(1 << b for b in range(n) if b != a and (where[a] == where[b] or base[where[a]] >> where[b] & 1)) for a in range(n)]


def part_families() -> None:
    global UNDECIDED
    UNDECIDED = 0
    load_atlas()
    done = 0
    # "polynomials": a0*K1 + a1*Q + a2*(Q*Q) against b0*K1 + b1*Q + b2*(Q*Q), where coefficients can cancel modulo p
    for q, top, limit in ((from_edges(2, [(0, 1)]), 3, 40), (from_edges(3, [(0, 1), (1, 2)]), 2, 36), (from_edges(3, [(0, 1), (0, 2), (1, 2)]), 2, 36)):
        for strong in (False, True):
            qq = times(q, q, strong)
            polys = []
            for a in product(range(top + 1), repeat=3):
                if sum(a) and (len(q) == 2 or a[2] <= 1):
                    polys.append(union([[0]] * a[0] + [q] * a[1] + [qq] * a[2]))
            for i, g in enumerate(polys):
                for h in polys[i:]:
                    if len(g) * len(h) <= limit:
                        primes = [p for p in (2, 3, 5) if (len(g) * len(h)) % p == 0 or p == 2]
                        statement(g, h, strong, primes)
                        done += 1
    print(f"   unions of K1, Q, Q*Q: {done} products", flush=True)
    # repeated factors: G * G and G * (G * G), and G * (G * H)
    for n in (2, 3):
        for g in ATLAS[n]:
            for strong in (False, True):
                gg = times(g, g, strong)
                statement(g, gg, strong, (2, 3), group=False)
                done += 1
                if n == 2:
                    ggg = times(g, gg, strong)
                    statement(g, ggg, strong, (2,))
                    statement(gg, gg, strong, (2,))
                    done += 2
                for h in ATLAS[2] + ATLAS[3]:
                    if len(h) * n * n <= 18:
                        statement(g, times(g, h, strong), strong, (2, 3))
                        statement(h, gg, strong, (2, 3))
                        done += 2
    for g in ATLAS[4]:
        for strong in (False, True):
            statement(g, g, strong, (2, 3))
            done += 1
    for g in ATLAS[5][::2]:
        for strong in (False, True):
            statement(g, g, strong, (2, 5))
            done += 1
    # disjoint unions with multiplicities a*C + b*D against small graphs
    small = [g for n in (1, 2, 3) for g in ATLAS[n] if is_connected(g)]
    unions = []
    for c, d in combinations(range(len(small)), 2):
        for a in range(1, 6):
            for b in range(0, 4):
                g = union([small[c]] * a + [small[d]] * b)
                if 2 <= len(g) <= 10:
                    unions.append(g)
    others = ATLAS[2] + ATLAS[3]
    for g in unions:
        for h in others:
            if len(g) * len(h) <= 24:
                primes = [p for p in (2, 3, 5) if (len(g) * len(h)) % p == 0 or p == 2]
                for strong in (False, True):
                    statement(g, h, strong, primes)
                    done += 1
    for i, g in enumerate(unions):
        for h in unions[i::7]:
            if len(g) * len(h) <= 25:
                primes = [p for p in (2, 3, 5) if (len(g) * len(h)) % p == 0 or p == 2]
                for strong in (False, True):
                    statement(g, h, strong, primes)
                    done += 1
    # many vertices with the same closed neighbourhood (strong product is where it matters; both are run)
    bases = [from_edges(1, []), from_edges(2, [(0, 1)]), from_edges(3, [(0, 1), (1, 2)]), from_edges(4, [(0, 1), (1, 2), (2, 3)]),
             from_edges(4, [(0, 1), (0, 2), (0, 3)])]
    twins = []
    for base in bases:
        for weights in product((1, 2, 3, 4), repeat=len(base)):
            if 2 <= sum(weights) <= 8:
                twins.append(blow_up(base, list(weights)))
    for i, g in enumerate(twins):
        for h in twins[i:]:
            if len(g) * len(h) <= 24:
                primes = [p for p in (2, 3, 5) if (len(g) * len(h)) % p == 0 or p == 2]
                for strong in (False, True):
                    statement(g, h, strong, primes)
                    done += 1
    check(UNDECIDED == 0, f"{UNDECIDED} products were not decided within the search budget")
    print(f"   {done} products of the four families")


# ---------------------------------------------------------------- part: section 2


def s_classes(adj: list[int]) -> tuple[list[list[int]], list[int]]:
    """Classes of "same closed neighbourhood" and the quotient graph on them."""
    n = len(adj)
    closed = [adj[v] | 1 << v for v in range(n)]
    groups: dict[int, list[int]] = {}
    for v in range(n):
        groups.setdefault(closed[v], []).append(v)
    classes = list(groups.values())
    of = {v: i for i, cl in enumerate(classes) for v in cl}
    quotient = [0] * len(classes)
    for v in range(n):
        for w in bits(adj[v]):
            if of[v] != of[w]:
                quotient[of[v]] |= 1 << of[w]
    return classes, quotient


def part_section2(variant: str = "", top: int = 7) -> None:
    load_atlas()
    graphs = 0
    for n in range(1, top + 1):
        for adj in ATLAS[n][:: (3 if n == 7 else 1)]:
            if not is_connected(adj):
                continue
            graphs += 1
            classes, quo = s_classes(adj)
            weight = [len(c) for c in classes]
            k = len(classes)
            of = {v: i for i, cl in enumerate(classes) for v in cl}
            check(len({quo[x] | 1 << x for x in range(k)}) == k, "the quotient has two vertices with the same closed neighbourhood")
            group = list(automorphisms(adj))
            quotient_maps = list(automorphisms(quo, start=weight))
            quotient_set = set(quotient_maps)
            mine = props(adj) if n <= 7 else None
            for p in (2, 3, 5):
                # a p-map of C moves classes to classes, keeps the weights, and fixes w(X) mod p vertices of a fixed class
                for f in group:
                    if not power_is_identity(f, p):
                        continue
                    s = [of[f[cl[0]]] for cl in classes]
                    check(all(of[f[v]] == s[x] for x, cl in enumerate(classes) for v in cl), "a class is not mapped to a class")
                    check(tuple(s) in quotient_set, "the induced map is not a weight-keeping automorphism of the quotient")
                    for x, cl in enumerate(classes):
                        if s[x] == x:
                            check((sum(f[v] == v for v in cl) - weight[x]) % p == 0, "fixed vertices in a fixed class")
                counts = set()
                for s in quotient_maps:
                    if not power_is_identity(s, p):
                        continue
                    if variant == "all fixed classes":
                        ns = sum(s[x] == x for x in range(k))
                    else:
                        ns = sum(s[x] == x and weight[x] % p != 0 for x in range(k))
                    counts.add(ns)
                    if variant == "" and (ns == 0 or (p == 2 and ns == 1)):
                        # the lift of the proof: bijections around the cycles, cycles of length p inside fixed classes
                        f = [-1] * n
                        for x in range(k):
                            if s[x] == x:
                                cl = classes[x]
                                rest = cl
                                if weight[x] % p:  # only p = 2 with ns = 1 gets here: one fixed vertex, the rest in pairs
                                    f[cl[0]] = cl[0]
                                    rest = cl[1:]
                                    if len(rest) % p:
                                        raise Failure("lift: a class whose weight is not 0 or 1 modulo p")
                                for i in range(0, len(rest), p):
                                    cyc = rest[i : i + p]
                                    for a, b in zip(cyc, cyc[1:] + cyc[:1]):
                                        f[a] = b
                            else:
                                for i, a in enumerate(classes[x]):
                                    f[a] = classes[s[x]][i]
                        check(sorted(f) == list(range(n)), "lift is not a bijection")
                        check(all((adj[a] >> b & 1) == (adj[f[a]] >> f[b] & 1) for a in range(n) for b in range(n)), "lift is not an automorphism")
                        check(power_is_identity(f, p), "lift: f^p is not the identity")
                        check(sum(f[v] == v for v in range(n)) == ns, "lift: number of fixed vertices")
                free = (p, 0) in mine
                check((0 in counts) == free, f"section 2: p-free and N(s) = 0 differ, p = {p}, graph {adj}")
                if p == 2:
                    check((1 in counts) == ((2, 1) in mine), f"section 2: odd-good and N(s) = 1 differ, graph {adj}")
    # the quotient of a strong product
    conn = [g for n in range(1, 5) for g in ATLAS[n] if is_connected(g)]
    for i, g in enumerate(conn):
        for h in conn[i:]:
            m = len(h)
            cg, qg = s_classes(g)
            ch, qh = s_classes(h)
            big = times(g, h, True)
            cb, qb = s_classes(big)
            want = {frozenset(a * m + b for a in x for b in y): (i1, i2) for i1, x in enumerate(cg) for i2, y in enumerate(ch)}
            check({frozenset(c) for c in cb} == set(want), "classes of a strong product")
            name = [want[frozenset(c)] for c in cb]
            qprod = times(qg, qh, True)
            for x in range(len(cb)):
                check(len(cb[x]) == len(cg[name[x][0]]) * len(ch[name[x][1]]), "weights of a strong product")
                got = {name[y] for y in bits(qb[x])}
                exp = {(z // len(ch), z % len(ch)) for z in bits(qprod[name[x][0] * len(ch) + name[x][1]])}
                check(got == exp, "quotient of a strong product")
    print(f"   {graphs} connected graphs")


# ---------------------------------------------------------------- part: (P2) and the main lemma

K2 = from_edges(2, [(0, 1)])
K3 = from_edges(3, [(0, 1), (0, 2), (1, 2)])
P3 = from_edges(3, [(0, 1), (1, 2)])
P4 = from_edges(4, [(0, 1), (1, 2), (2, 3)])
STAR3 = from_edges(4, [(0, 1), (0, 2), (0, 3)])
C5 = from_edges(5, [(i, (i + 1) % 5) for i in range(5)])


def many(factors: list[list[int]], strong: bool):
    """Product of several graphs, from the definition. Returns the tuples and the adjacency masks."""
    verts = list(product(*[range(len(q)) for q in factors]))
    place = {x: i for i, x in enumerate(verts)}
    adj = [0] * len(verts)
    for x in verts:
        for y in verts:
            if x == y:
                continue
            diff = [i for i in range(len(factors)) if x[i] != y[i]]
            edges = all(factors[i][x[i]] >> y[i] & 1 for i in diff)
            if edges and (strong or len(diff) == 1):
                adj[place[x]] |= 1 << place[y]
    return verts, place, adj


def coordinate_form(factors, verts, place, s):
    """(P2): pi and the maps s_i with s(x)_pi(i) = s_i(x_i), or None if s has no such form."""
    k = len(factors)
    pi, maps = [], []
    for i in range(k):
        hit = None
        for j in range(k):
            table: dict[int, int] = {}
            good = True
            for x in verts:
                y = verts[s[place[x]]]
                if table.setdefault(x[i], y[j]) != y[j]:
                    good = False
                    break
            if good and len(set(table.values())) == len(factors[j]) == len(factors[i]):
                hit = (j, table)
                break
        if hit is None:
            return None
        j, table = hit
        if any((factors[i][a] >> b & 1) != (factors[j][table[a]] >> table[b] & 1) for a in table for b in table):
            return None
        pi.append(j)
        maps.append(table)
    if sorted(pi) != list(range(k)):
        return None
    return pi, maps


def kept_pairs(values, n1: int, n2: int, moved, part1, part2):
    """All (w1, w2) with entries in `values` such that w1 * w2 is the same at a and b for every (a, b) in `moved`.

    Same set as trying every pair, found faster: for each w1 the equations w2[y] * w1[y'] = w2[x] * w1[x'] fix w2 on each
    connected piece of T2 up to its value at one vertex, which runs through `values`.
    """
    allowed = set(values)
    links: dict[int, list[tuple[int, int, int]]] = {x: [] for x in range(n2)}
    for a, b in moved:
        links[part2[a]].append((part2[b], part1[a], part1[b]))
        links[part2[b]].append((part2[a], part1[b], part1[a]))
    pieces, seen = [], set()
    for x in range(n2):
        if x in seen:
            continue
        piece, stack = [x], [x]
        seen.add(x)
        while stack:
            for y, _, _ in links[stack.pop()]:
                if y not in seen:
                    seen.add(y)
                    piece.append(y)
                    stack.append(y)
        pieces.append(piece)
    for w1 in product(values, repeat=n1):
        options = []
        for piece in pieces:
            found = []
            for root in values:
                w2 = {piece[0]: root}
                stack, good = [piece[0]], True
                while stack and good:
                    x = stack.pop()
                    for y, x1, y1 in links[x]:
                        top = w2[x] * w1[x1]
                        if top % w1[y1]:
                            good = False
                            break
                        value = top // w1[y1]
                        if y in w2:
                            if w2[y] != value:
                                good = False
                                break
                        elif value in allowed:
                            w2[y] = value
                            stack.append(y)
                        else:
                            good = False
                            break
                if good:
                    found.append(w2)
            options.append(found)
        for choice in product(*options):
            merged: dict[int, int] = {}
            for part in choice:
                merged.update(part)
            yield w1, tuple(merged[x] for x in range(n2))


SEEN = {"kl": Counter(), "class size": Counter(), "orbits of classes": Counter(), "outside part not empty, with a mixed cycle": 0,
        "m": Counter(), "a side with all weights divisible by p": 0, "N(s)": Counter()}


def lemma_case(factors, side, strong: bool, p: int, values, variant: str = "", every: int = 1, given=None, fast: bool = False) -> tuple[int, int, int]:
    """Main lemma of section 3 for T1 = product of the factors with side 1, T2 = those with side 2.

    For every automorphism s of T: (P2). For every s with s^p = 1 and all weights w1, w2 with the given values
    such that s keeps w1 * w2: t1 and t2 as defined in the proof are p-maps that keep w1 and w2, the functions
    b_E agree around each orbit of classes, v1 = a1 + sum of b_E, and the three counts have the stated form.
    """
    k = len(factors)
    verts, place, adj = many(factors, strong)
    idx = {1: [i for i in range(k) if side[i] == 1], 2: [i for i in range(k) if side[i] == 2]}
    sub = {}
    for t in (1, 2):
        v, pl, ad = many([factors[i] for i in idx[t]], strong)
        sub[t] = (v, pl, ad)
    pmaps = []
    if given is None:
        source = automorphisms(adj)
    else:  # a few automorphisms written down by hand, for products too large to list the whole group
        source = [tuple(place[g(x)] for x in verts) for g in given]
        for s in source:
            check(sorted(s) == list(range(len(verts))) and all((adj[a] >> b & 1) == (adj[s[a]] >> s[b] & 1) for a in range(len(verts)) for b in range(len(verts))),
                  "a given map is not an automorphism")
    for s in source:
        form = coordinate_form(factors, verts, place, s)
        check(form is not None, f"(P2) fails: an automorphism of the {'strong' if strong else 'Cartesian'} product of {factors} does not permute coordinates")
        if power_is_identity(s, p):
            pmaps.append((s, form))
    used = mixed_used = 0
    for number, (s, (pi, maps)) in enumerate(pmaps):
        if number % every:
            continue
        check(all(x in (1, p) for x in cycle_lengths(pi)), "a cycle of pi has a length other than 1 and p")
        # mixed cycles, K, the classes of ~ and their orbits
        orbit = {}
        for i in range(k):
            o, j = [i], pi[i]
            while j != i:
                o.append(j)
                j = pi[j]
            orbit[i] = o
        K = [i for i in range(k) if len({side[j] for j in orbit[i]}) == 2]
        for i in K:
            check(len(orbit[i]) == p, "a mixed cycle of length other than p")
        pattern = {i: tuple(side[j] for j in orbit[i]) for i in K}
        classes = {}
        for i in K:
            classes.setdefault(pattern[i], []).append(i)
        class_list = [tuple(c) for c in classes.values()]
        for c in class_list:
            check(len({side[i] for i in c}) == 1, "a class of ~ on both sides")
        J = {t: [i for i in idx[t] if i not in K] for t in (1, 2)}
        # t1, t2: s on the coordinates outside K, the identity on those in K
        tmap = {}
        for t in (1, 2):
            v_t, pl_t, ad_t = sub[t]
            pos = {i: n for n, i in enumerate(idx[t])}
            f = []
            for x in v_t:
                y = list(x)
                for i in J[t]:
                    y[pos[pi[i]]] = maps[i][x[pos[i]]]
                f.append(pl_t[tuple(y)])
            check(sorted(f) == list(range(len(v_t))), "t is not a bijection")
            check(all((ad_t[a] >> b & 1) == (ad_t[f[a]] >> f[b] & 1) for a in range(len(v_t)) for b in range(len(v_t))), "t is not an automorphism")
            check(power_is_identity(f, p), "t^p is not the identity")
            tmap[t] = f
        v1s, pl1, _ = sub[1]
        v2s, pl2, _ = sub[2]
        part1 = [pl1[tuple(x[i] for i in idx[1])] for x in verts]
        part2 = [pl2[tuple(x[i] for i in idx[2])] for x in verts]
        fixed_s = [n for n in range(len(verts)) if s[n] == n]
        moved = [(n, s[n]) for n in range(len(verts)) if s[n] != n]
        if fast:
            pairs = kept_pairs(values, len(v1s), len(v2s), moved, part1, part2)
        else:
            pairs = product(product(values, repeat=len(v1s)), product(values, repeat=len(v2s)))
        for w1, w2 in pairs:
            if True:
                kept = all(w1[part1[a]] * w2[part2[a]] == w1[part1[b]] * w2[part2[b]] for a, b in moved)
                if not kept and variant != "weights not kept":
                    continue
                used += 1
                mixed_used += bool(K)
                w = {1: w1, 2: w2}
                for t in (1, 2):
                    check(all(w[t][tmap[t][a]] == w[t][a] for a in range(len(sub[t][0]))), f"t{t} does not keep the weights")
                n_s = sum((w1[part1[a]] * w2[part2[a]]) % p != 0 for a in fixed_s)
                n_t = {t: sum(tmap[t][a] == a and w[t][a] % p != 0 for a in range(len(sub[t][0]))) for t in (1, 2)}
                if n_s == 0:
                    check(n_t[1] == 0 or n_t[2] == 0, "N(s) = 0 but N(t1) and N(t2) are not 0")
                if n_s == 1:
                    check(n_t[1] == 1 and n_t[2] == 1, "N(s) = 1 but not N(t1) = N(t2) = 1")
                # the form of v = exponent of p in the weight, and the counting formula
                val = {t: [exponent(x, p) for x in w[t]] for t in (1, 2)}
                b_of = {}
                a_of = {}
                for t in (1, 2):
                    v_t, pl_t, _ = sub[t]
                    pos = {i: n for n, i in enumerate(idx[t])}
                    low = min(val[t])
                    mine = [c for c in class_list if side[c[0]] == t]
                    for c in mine:
                        table: dict[tuple[int, ...], int] = {}
                        for n, x in enumerate(v_t):
                            key = tuple(x[pos[i]] for i in c)
                            table[key] = min(table.get(key, 10**9), val[t][n])
                        b_of[c] = {key: x - low for key, x in table.items()}
                    a_table: dict[tuple[int, ...], int] = {}
                    for n, x in enumerate(v_t):
                        key = tuple(x[pos[i]] for i in J[t])
                        a_table[key] = min(a_table.get(key, 10**9), val[t][n])
                    a_of[t] = a_table
                    for n, x in enumerate(v_t):
                        total = a_table[tuple(x[pos[i]] for i in J[t])] + sum(b_of[c][tuple(x[pos[i]] for i in c)] for c in mine)
                        check(total == val[t][n], f"v{t} is not a(u) + sum of b(x_E)")
                # one function b_O for all classes of an orbit: b_{pi(E)}(s_E(x_E)) = b_E(x_E)
                for c in class_list:
                    image = tuple(pi[i] for i in c)
                    target = next(d for d in class_list if set(d) == set(image))
                    for key, x in b_of[c].items():
                        moved_key = {pi[i]: maps[i][key[n]] for n, i in enumerate(c)}
                        check(b_of[target][tuple(moved_key[i] for i in target)] == x, "b differs between two classes of an orbit")
                # counts
                n_side = {}
                for t in (1, 2):
                    pos = {i: n for n, i in enumerate(idx[t])}
                    count = 0
                    for key, a in a_of[t].items():
                        moved_key = {pi[i]: maps[i][key[n]] for n, i in enumerate(J[t])}
                        if tuple(moved_key[i] for i in J[t]) == key and a == 0:
                            count += 1
                    n_side[t] = count
                seen_orbits = set()
                prod_m = prod_k = prod_l = 1
                for c in class_list:
                    orb = []
                    d = c
                    while True:
                        orb.append(d)
                        image = {pi[i] for i in d}
                        d = next(e for e in class_list if set(e) == image)
                        if d == c:
                            break
                    key = frozenset(orb)
                    if key in seen_orbits:
                        continue
                    seen_orbits.add(key)
                    check(len(orb) == p, "an orbit of classes of length other than p")
                    kk = sum(side[e[0]] == 1 for e in orb)
                    ll = p - kk
                    check(kk >= 1 and ll >= 1, "k or l is 0")
                    if variant == "exponents exchanged":
                        kk, ll = ll, kk
                    m = sum(x == 0 for x in b_of[c].values())
                    check(m >= 1, "m = 0")
                    if not variant:
                        SEEN["kl"][p, kk, ll] += 1
                        SEEN["class size"][len(c)] += 1
                        SEEN["m"][m] += 1
                    prod_m *= m
                    prod_k *= m**kk
                    prod_l *= m**ll
                if K and not variant:
                    SEEN["orbits of classes"][len(seen_orbits)] += 1
                    SEEN["outside part not empty, with a mixed cycle"] += bool(J[1] or J[2])
                    SEEN["a side with all weights divisible by p"] += min(val[1]) > 0 or min(val[2]) > 0
                    SEEN["N(s)"][min(n_s, 2)] += 1
                check(n_s == n_side[1] * n_side[2] * prod_m, f"N(s) = {n_s} is not N1 N2 prod m = {n_side[1]}*{n_side[2]}*{prod_m}")
                check(n_t[1] == n_side[1] * prod_k, f"N(t1) = {n_t[1]} is not N1 prod m^k = {n_side[1]}*{prod_k}")
                check(n_t[2] == n_side[2] * prod_l, f"N(t2) = {n_t[2]} is not N2 prod m^l = {n_side[2]}*{prod_l}")
    return len(pmaps), used, mixed_used


def cycle_lengths(pi) -> list[int]:
    out, seen = [], set()
    for i in range(len(pi)):
        if i in seen:
            continue
        n, j = 0, i
        while j not in seen:
            seen.add(j)
            j = pi[j]
            n += 1
        out.append(n)
    return out


def exponent(x: int, p: int) -> int:
    n = 0
    while x % p == 0:
        x //= p
        n += 1
    return n


def part_p2lemma() -> None:
    # the factors are prime for both products: 2, 3 or 5 vertices, or 4 vertices and 3 edges (K2*K2 has 4 or 6 edges)
    for q in (K2, K3, P3, C5):
        check(len(q) in (2, 3, 5), "prime number of vertices")
    for q in (P4, STAR3):
        check(len(q) == 4 and edge_count(q) == 3, "4 vertices, 3 edges")
    # for the strong product: no two vertices with the same closed neighbourhood
    for q in (P3, P4, STAR3, C5):
        check(len({q[v] | 1 << v for v in range(len(q))}) == len(q), "thin")
    # (P2) alone, on products too large for the weights
    for factors, strong in [
        ([K2] * 5, False), ([K3, K3], False), ([K3, K3, K2], False), ([P3, P3, K2], False), ([C5, C5], False), ([P4, STAR3], False),
        ([K3, K2, K2], False), ([P3, P3, P3], True), ([P3, P4], True), ([C5, P3], True), ([STAR3, P3], True), ([C5, C5], True),
        ([P4, P4], True), ([STAR3, STAR3], True),
    ]:
        verts, place, adj = many(factors, strong)
        count = 0
        for s in automorphisms(adj):
            count += 1
            check(coordinate_form(factors, verts, place, s) is not None, f"(P2) fails for {factors}, strong = {strong}")
        print(f"   (P2): {'strong' if strong else 'Cartesian'} product of {len(factors)} prime graphs with {len(verts)} vertices: {count} automorphisms, all permute coordinates")
    cases = [
        ("strong P3 | P3, p=2", [P3, P3], [1, 2], True, 2, (1, 2, 3, 4), 1),
        ("strong P3 P3 | P3, p=3", [P3, P3, P3], [1, 1, 2], True, 3, (1, 3), 1),
        ("strong P3 P3 | P3, p=2", [P3, P3, P3], [1, 1, 2], True, 2, (1, 2), 1),
        ("Cartesian K2 | K2, p=2", [K2, K2], [1, 2], False, 2, (1, 2, 3, 4, 6, 8), 1),
        ("Cartesian K2 K2 | K2, p=3", [K2, K2, K2], [1, 1, 2], False, 3, (1, 3, 9), 1),
        ("Cartesian K2 K2 | K2, p=2", [K2, K2, K2], [1, 1, 2], False, 2, (1, 2, 4), 1),
        ("Cartesian K2 K2 | K2 K2, p=2", [K2, K2, K2, K2], [1, 1, 2, 2], False, 2, (1, 2), 1),
        ("Cartesian K2 K2 | K2 K2, p=3", [K2, K2, K2, K2], [1, 1, 2, 2], False, 3, (1, 3), 1),
        ("Cartesian K2 K3 | K2 K3, p=2", [K2, K3, K2, K3], [1, 1, 2, 2], False, 2, (1, 2), 5),
        ("Cartesian K3 | K3, p=2", [K3, K3], [1, 2], False, 2, (1, 2, 4), 1),
        ("Cartesian K3 K3 | K3, p=3", [K3, K3, K3], [1, 1, 2], False, 3, (1, 3), 40),
        ("Cartesian K2 K2 K2 | K2 K2, p=5", [K2] * 5, [1, 1, 1, 2, 2], False, 5, (1, 5), 24),
    ]
    for name, factors, side, strong, p, values, every in cases:
        maps, used, mixed = lemma_case(factors, side, strong, p, values, every=every)
        check(mixed > 0, f"{name}: no case with a mixed cycle")
        print(f"   lemma, {name}, weights in {values}: {maps} p-maps (every {every}th used), {used} kept weightings, {mixed} of them with a mixed cycle")
    # two mixed cycles with different patterns (two orbits of classes): K2^6, coordinates 0, 1, 2 in T1 and 3, 4, 5 in T2,
    # pi = (0 1 3)(2 4 5), so k = 2 for one orbit and k = 1 for the other; plain shift, its square, and a shift with two flips
    def shift(x):
        y = [0] * 6
        for i, j in ((0, 1), (1, 3), (3, 0), (2, 4), (4, 5), (5, 2)):
            y[j] = x[i]
        return tuple(y)

    def flipped(x):
        y = list(shift(x))
        y[1] ^= 1  # s_0 = flip
        y[3] ^= 1  # s_1 = flip; around the cycle: flip, flip, identity
        return tuple(y)

    # the faster way to list the kept weightings gives the same list as trying every pair
    for factors, side, p, values in (([K2, K2, K2], [1, 1, 2], 3, (1, 3, 9)), ([K2, K2], [1, 2], 2, (1, 2, 3, 4, 6, 8)), ([K3, K3], [1, 2], 2, (1, 2, 4))):
        a = lemma_case(factors, side, False, p, values)
        b = lemma_case(factors, side, False, p, values, fast=True)
        check(a == b, f"the two ways to list kept weightings differ: {a} {b}")
    maps, used, mixed = lemma_case([K2] * 6, [1, 1, 1, 2, 2, 2], False, 3, (1, 3, 9), given=[shift, lambda x: shift(shift(x)), flipped], fast=True)
    check(maps == 3 and mixed > 0, "K2^6: the three given maps are not all 3-maps with mixed cycles")
    print(f"   lemma, Cartesian K2 K2 K2 | K2 K2 K2, p=3, two mixed cycles of different patterns, weights in (1, 3, 9): 3 given 3-maps, {used} kept weightings")
    print("   reached in the cases with a mixed cycle:")
    print(f"      (p, k, l): {dict(sorted(SEEN['kl'].items()))}")
    print(f"      indices in a class of ~: {dict(sorted(SEEN['class size'].items()))}; orbits of classes per case: {dict(sorted(SEEN['orbits of classes'].items()))}")
    print(f"      m_O: {dict(sorted(SEEN['m'].items()))}; N(s) (2 stands for 2 or more): {dict(sorted(SEEN['N(s)'].items()))}")
    print(f"      J1 or J2 not empty: {SEEN['outside part not empty, with a mixed cycle']}; a side with all weights divisible by p: {SEEN['a side with all weights divisible by p']}")
    check(all(SEEN["N(s)"][x] > 0 for x in (0, 1, 2)) and SEEN["m"][1] > 0 and max(SEEN["m"]) > 1, "the lemma cases do not reach N(s) = 0, 1, more, m = 1 and m > 1")
    check(max(SEEN["class size"]) > 1 and SEEN["outside part not empty, with a mixed cycle"] > 0, "no class with two indices, or no case with J not empty")
    check(SEEN["orbits of classes"][2] > 0, "no case with two orbits of classes")
    check({(3, 1, 2), (3, 2, 1), (5, 3, 2), (2, 1, 1)} <= set(SEEN["kl"]), "exponents (k, l) not all reached")


# ---------------------------------------------------------------- part: section 4


def part_section4(variant: str = "") -> None:
    load_atlas()
    graphs = 0
    for n in range(1, 8):
        for adj in ATLAS[n]:
            comps = [induced(adj, c) for c in components(adj)]
            if len(comps) == 1:
                continue
            graphs += 1
            kinds = Counter(canon(c) for c in comps)
            mine = props(adj)
            info = {t: props(list(t)) for t in kinds}
            for p in (2, 3, 5, 7):
                wanted = all((p, 0) in info[t] or (m % p == 0 and variant != "multiples forgotten") for t, m in kinds.items())
                check(((p, 0) in mine) == wanted, f"section 4 (i) fails, p = {p}, graph {adj}")
            left = [t for t, m in kinds.items() if (2, 0) not in info[t] and m % 2 == 1]
            wanted = len(left) == 1 and ((2, 1) in info[left[0]] or variant == "any single component")
            check(((2, 1) in mine) == wanted, f"section 4 (iii) fails, graph {adj}")
    print(f"   {graphs} disconnected graphs with at most 7 vertices")


# ---------------------------------------------------------------- part: wrong variants must be noticed


def expect_failure(name: str, run) -> None:
    global CHECKS
    try:
        run()
    except Failure as error:
        CHECKS += 1
        print(f"   noticed: {name}: {str(error)[:110]}")
        return
    raise Failure(f"the wrong variant {name!r} was NOT noticed")


def part_wrong() -> None:
    load_atlas()
    small = [(1, 2), (2, 2), (2, 3), (2, 4)]
    expect_failure("(A) with 'and' in place of 'or'", lambda: part_theorem(small, "A with and"))
    expect_failure("(B) with 'or' in place of 'and'", lambda: part_theorem(small, "B with or"))
    expect_failure("(B) for p = 3", lambda: part_theorem([(2, 2)], "B for p = 3"))
    expect_failure("section 2, all fixed classes counted", lambda: part_section2("all fixed classes", top=5))
    expect_failure("section 3, weights that s does not keep", lambda: lemma_case([P3, P3], [1, 2], True, 2, (1, 2), "weights not kept"))
    expect_failure("section 3, exponents k and l exchanged", lambda: lemma_case([K2, K2, K2], [1, 1, 2], False, 3, (1, 3, 9), "exponents exchanged"))
    expect_failure("(P2) for a strong product with equal closed neighbourhoods (K2 x K2)", lambda: lemma_case([K2, K2], [1, 2], True, 2, (1,)))
    expect_failure("(P2) for a Cartesian product with a factor that is not prime (C4 x K2)",
                   lambda: lemma_case([from_edges(4, [(0, 1), (1, 2), (2, 3), (0, 3)]), K2], [1, 2], False, 2, (1,)))
    expect_failure("section 4 (i), multiplicities forgotten", lambda: part_section4("multiples forgotten"))
    expect_failure("section 4 (iii), any single component", lambda: part_section4("any single component"))


EXTRA = {"more": part_more}

PARTS = {
    "atlas": part_atlas,
    "search": part_search,
    "theorem": part_theorem,
    "families": part_families,
    "section2": part_section2,
    "p2lemma": part_p2lemma,
    "section4": part_section4,
    "wrong": part_wrong,
}


def main(argv: list[str]) -> int:
    global CHECKS
    names = argv or list(PARTS)
    total = 0
    start = time.time()
    for name in names:
        CHECKS = 0
        t0 = time.time()
        print(f"{name}:", flush=True)
        try:
            {**PARTS, **EXTRA}[name]()
        except Failure as error:
            print(f"FAIL in {name}: {error}")
            return 1
        print(f"   ok, {CHECKS} checks, {time.time() - t0:.1f} s", flush=True)
        total += CHECKS
    print(f"ALL PARTS PASS: {total} checks in {time.time() - start:.0f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
