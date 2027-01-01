"""Reviewer's own check of problems/product_prime_automorphisms/PROOF.md (account D, 2027-01-01).

Imports nothing from problems/.  Whole numbers only.

Part 1  The Theorem from the definitions: for every pair of graphs (connected or not) from the list
        of all graphs with at most 5 vertices, with at most 16 vertices in the product, for the
        Cartesian and the strong product: (A) for p = 2, 3, 5 and (B); Corollary 1; the example
        2K1 * 2K1 for p = 3.
Part 2  Section 2 for the strong product: for every connected graph with at most 6 vertices, the
        quotient by closed neighbourhoods with its weights; C is p-free iff some weight-keeping
        p-map s of the quotient has N(s) = 0, and odd-good iff some 2-map has N(s) = 1 (both sides
        by complete search).
Part 3  The Lemma of section 3 in the form that is used: for products T1 x T2 of small weighted
        graphs, every weight-keeping p-map s of the product (complete search over all automorphisms
        of the product, which is more than the coordinate maps of (P2)) against all weight-keeping
        p-maps of the factors: N(s) = 0 forces a factor map with N = 0, and N(s) = 1 forces N = 1
        on both sides.
"""
import sys
from itertools import combinations, permutations, product

CHECKS = 0


def ok(cond, what):
    global CHECKS
    CHECKS += 1
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


# ---------------------------------------------------------------- graphs
def all_graphs(n):
    """One graph from each isomorphism class on n vertices, as frozensets of pairs (i < j)."""
    pairs = list(combinations(range(n), 2))
    seen = set()
    out = []
    perms = list(permutations(range(n)))
    for mask in range(1 << len(pairs)):
        edges = frozenset(pairs[k] for k in range(len(pairs)) if mask >> k & 1)
        if edges in seen:
            continue
        for pm in perms:
            seen.add(frozenset(tuple(sorted((pm[a], pm[b]))) for a, b in edges))
        out.append((n, edges))
    return out


def adjacency(n, edges):
    adj = [[False] * n for _ in range(n)]
    for a, b in edges:
        adj[a][b] = adj[b][a] = True
    return adj


def graph_product(g, h, strong):
    (n1, e1), (n2, e2) = g, h
    a1, a2 = adjacency(n1, e1), adjacency(n2, e2)
    n = n1 * n2
    adj = [[False] * n for _ in range(n)]
    for x1 in range(n1):
        for y1 in range(n2):
            for x2 in range(n1):
                for y2 in range(n2):
                    u, v = x1 * n2 + y1, x2 * n2 + y2
                    if u == v:
                        continue
                    cart = (x1 == x2 and a2[y1][y2]) or (y1 == y2 and a1[x1][x2])
                    diag = a1[x1][x2] and a2[y1][y2]
                    adj[u][v] = cart or (strong and diag)
    return adj


def p_maps(adj, p, weights=None):
    """Yield the number of fixed points pattern of every automorphism f with f^p = 1, as the tuple f.
    Complete backtracking: the least unassigned vertex is fixed or starts a cycle of length p."""
    n = len(adj)
    f = [None] * n

    def consistent(new):
        for a in new:
            for b in range(n):
                if f[b] is not None and a != b:
                    if adj[a][b] != adj[f[a]][f[b]]:
                        return False
        return True

    def rec():
        try:
            v = f.index(None)
        except ValueError:
            yield tuple(f)
            return
        # fixed
        f[v] = v
        if consistent([v]):
            yield from rec()
        f[v] = None
        free = [u for u in range(v + 1, n) if f[u] is None]
        if weights is not None:
            free = [u for u in free if weights[u] == weights[v]]
        for rest in permutations(free, p - 1):
            cyc = (v,) + rest
            for i in range(p):
                f[cyc[i]] = cyc[(i + 1) % p]
            if consistent(cyc):
                yield from rec()
            for c in cyc:
                f[c] = None

    yield from rec()


def has_map(adj, p, fixed):
    """Is there an automorphism f with f^p = 1 and exactly `fixed` fixed vertices?"""
    n = len(adj)
    if (n - fixed) % p:
        return False
    for f in p_maps(adj, p):
        if sum(1 for i in range(n) if f[i] == i) == fixed:
            return True
    return False


def has_map_fast(adj, p, fixed):
    """The same by a search that stops a branch as soon as it has too many fixed vertices."""
    n = len(adj)
    if (n - fixed) % p:
        return False
    f = [None] * n

    def consistent(new):
        for a in new:
            for b in range(n):
                if f[b] is not None and a != b and adj[a][b] != adj[f[a]][f[b]]:
                    return False
        return True

    def rec(left):
        try:
            v = f.index(None)
        except ValueError:
            return left == 0
        if left > 0:
            f[v] = v
            if consistent([v]) and rec(left - 1):
                f[v] = None
                return True
            f[v] = None
        free = [u for u in range(v + 1, n) if f[u] is None]
        for rest in permutations(free, p - 1):
            cyc = (v,) + rest
            for i in range(p):
                f[cyc[i]] = cyc[(i + 1) % p]
            good = consistent(cyc) and rec(left)
            for c in cyc:
                f[c] = None
            if good:
                return True
        return False

    return rec(fixed)


# ---------------------------------------------------------------- Part 1
def part1():
    graphs = [g for n in range(1, 6) for g in all_graphs(n)]
    ok(len(graphs) == 1 + 2 + 4 + 11 + 34, "number of graphs with at most 5 vertices")
    free = {}
    oddgood = {}
    for i, (n, e) in enumerate(graphs):
        adj = adjacency(n, e)
        for p in (2, 3, 5):
            free[(i, p)] = has_map_fast(adj, p, 0)
            if n <= 4:
                ok(free[(i, p)] == has_map(adj, p, 0), "two searches agree")
        oddgood[i] = has_map_fast(adj, 2, 1)
    cnt = 0
    for i, g in enumerate(graphs):
        for j, h in enumerate(graphs):
            if j < i or g[0] * h[0] > 16:
                continue
            for strong in (False, True):
                adj = graph_product(g, h, strong)
                n = len(adj)
                for p in (2, 3, 5):
                    if p == 2 or n <= 12 or n % p:
                        ok(has_map_fast(adj, p, 0) == (free[(i, p)] or free[(j, p)]),
                           f"(A) p={p} graphs {g} {h} strong={strong}")
                        cnt += 1
                og = has_map_fast(adj, 2, 1)
                ok(og == (oddgood[i] and oddgood[j]), f"(B) graphs {g} {h} strong={strong}")
                pal = has_map_fast(adj, 2, n % 2)
                pg = free[(i, 2)] if g[0] % 2 == 0 else oddgood[i]
                ph = free[(j, 2)] if h[0] % 2 == 0 else oddgood[j]
                ok(pal == ((pg and ph) or (pg and g[0] % 2 == 0) or (ph and h[0] % 2 == 0)), f"Corollary 1 {g} {h}")
                cnt += 2
    two_k1 = (2, frozenset())
    ok(has_map_fast(graph_product(two_k1, two_k1, False), 3, 1) and not has_map_fast(adjacency(2, frozenset()), 3, 1),
       "the example 2K1 * 2K1 for p = 3")
    print(f"part 1: (A) for p = 2, 3, 5, (B) and Corollary 1 on all pairs of graphs with at most 5 vertices and "
          f"at most 16 vertices in the product, both products: {cnt} checks")


# ---------------------------------------------------------------- Part 2
def connected(n, adj):
    seen = {0}
    todo = [0]
    while todo:
        v = todo.pop()
        for u in range(n):
            if adj[v][u] and u not in seen:
                seen.add(u)
                todo.append(u)
    return len(seen) == n


def quotient(adj):
    n = len(adj)
    closed = [frozenset([v] + [u for u in range(n) if adj[v][u]]) for v in range(n)]
    classes = {}
    for v in range(n):
        classes.setdefault(closed[v], []).append(v)
    cl = list(classes.values())
    m = len(cl)
    q = [[False] * m for _ in range(m)]
    for a in range(m):
        for b in range(m):
            if a != b:
                q[a][b] = adj[cl[a][0]][cl[b][0]]
    return q, [len(c) for c in cl]


def N_values(q, w, p):
    """All values N(s) over weight-keeping p-maps s of the weighted graph."""
    out = set()
    for s in p_maps(q, p, weights=w):
        out.add(sum(1 for x in range(len(q)) if s[x] == x and w[x] % p))
    return out


def part2():
    cnt = 0
    for n in range(1, 7):
        for (nn, e) in all_graphs(n):
            adj = adjacency(nn, e)
            if not connected(nn, adj):
                continue
            q, w = quotient(adj)
            # no two vertices of the quotient have the same closed neighbourhood
            q2, w2 = quotient(q)
            ok(len(q2) == len(q), "the quotient is thin")
            for p in (2, 3):
                ok(has_map_fast(adj, p, 0) == (0 in N_values(q, w, p)), f"section 2, p-free, p={p}, {e}")
                cnt += 1
            ok(has_map_fast(adj, 2, 1) == (1 in N_values(q, w, 2)), f"section 2, odd-good, {e}")
            cnt += 1
    print(f"part 2: section 2 (strong product) for every connected graph with at most 6 vertices: {cnt} checks")


# ---------------------------------------------------------------- Part 3
def part3():
    small = []
    for n in range(1, 5):
        for (nn, e) in all_graphs(n):
            adj = adjacency(nn, e)
            if connected(nn, adj):
                small.append(adj)
    weight_sets = {1: [(1,), (2,), (3,)], 2: [(1, 1), (1, 2), (2, 2), (1, 3), (2, 3), (3, 3), (2, 4), (3, 6)],
                   3: [(1, 1, 1), (1, 2, 1), (2, 1, 1), (2, 2, 1), (3, 1, 3), (2, 2, 2), (1, 3, 1), (2, 6, 3)],
                   4: [(1, 1, 1, 1), (1, 2, 1, 2), (2, 1, 1, 2), (3, 1, 1, 3), (1, 2, 2, 1), (2, 2, 3, 3)]}
    cnt = 0
    for strong in (False, True):
        for t1 in small:
            for t2 in small:
                n1, n2 = len(t1), len(t2)
                if n1 > n2 or n1 * n2 > 12:
                    continue
                # the Lemma is about quotients: for the strong product no two vertices of a factor
                # have the same closed neighbourhood (K2 x K2 = K4 with p = 3 shows it is needed)
                if strong and (len(quotient(t1)[0]) < n1 or len(quotient(t2)[0]) < n2):
                    continue
                g = (n1, frozenset((a, b) for a in range(n1) for b in range(a + 1, n1) if t1[a][b]))
                h = (n2, frozenset((a, b) for a in range(n2) for b in range(a + 1, n2) if t2[a][b]))
                T = graph_product(g, h, strong)
                for w1 in weight_sets[n1]:
                    for w2 in weight_sets[n2]:
                        w = [w1[x] * w2[y] for x in range(n1) for y in range(n2)]
                        for p in (2, 3):
                            Ns = N_values(T, w, p)
                            A = N_values(t1, list(w1), p)
                            B = N_values(t2, list(w2), p)
                            if 0 in Ns:
                                ok(0 in A or 0 in B, f"Lemma, N(s) = 0, p={p}, {g} {h} {w1} {w2} strong={strong}")
                            if 1 in Ns:
                                ok(1 in A and 1 in B, f"Lemma, N(s) = 1, p={p}, {g} {h} {w1} {w2} strong={strong}")
                            # and the easy direction
                            if 0 in A or 0 in B:
                                ok(0 in Ns, "product of maps, N = 0")
                            if 1 in A and 1 in B:
                                ok(1 in Ns, "product of maps, N = 1")
                            cnt += 1
    print(f"part 3: the Lemma of section 3 as it is used, on {cnt} weighted products (all automorphisms of the "
          f"product that keep the weights, p = 2, 3)")


if __name__ == "__main__":
    part2()
    part3()
    part1()
    print(f"all parts passed: {CHECKS} checks")
