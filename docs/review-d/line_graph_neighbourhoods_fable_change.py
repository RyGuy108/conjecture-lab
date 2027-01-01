"""Task J2a, item 3: the new example in the remark of section 2 of line_graph_neighbourhoods/PROOF.md.

Nothing is imported from the repository.  Integer / combinatorial computation only.

Deciding "is a line graph" (two independent ways, neither uses Lemma 2):
  K. Krausz: a graph is a line graph iff its edges can be partitioned into complete subgraphs so that every
     vertex lies in at most two of them (backtracking search here).
  R. Root search: for the graph at hand, go through all graphs R' with the right number of edges and try to
     map edges of R' to vertices (only used for small cases and for validating K).
Validation of K: (1) K agrees with R on all graphs with at most 5 vertices; (2) the minimal graphs that fail K
(every vertex-deleted subgraph passes), up to isomorphism, with at most 6 vertices are 1 + 2 + 6 = 9 in number
with 4, 5, 6 vertices (Beineke's nine forbidden induced subgraphs), and (3) networkx.inverse_line_graph agrees
on the graphs of the example.

Then the example: R = triangle xyz with two leaves at z, u = xy, U = L(R), G and H as in the proof of
Theorem A.  Checked: N_U(u) = K_2; x, y are not leaves; in no root of U is the vertex u an edge at a leaf;
G is not a line graph; the adjacencies named in the printed reason; and as a control the same construction
with u an edge at a leaf (R = paths with 2..5 edges, and this same R with u a leaf edge) gives a line graph G
and a non-line graph H.
"""

import sys
from itertools import combinations, permutations

checks = 0
fails = []


def need(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)
        print("FAIL:", msg)


def norm(edges):
    return {frozenset(e) for e in edges}


def line_graph(redges):
    """Vertices = indices of the edges of R; adjacency = common end."""
    redges = [tuple(e) for e in redges]
    n = len(redges)
    return n, {frozenset((i, j)) for i in range(n) for j in range(i + 1, n) if set(redges[i]) & set(redges[j])}


def is_line_krausz(n, edges):
    """Krausz partition by backtracking.  Isolated vertices are allowed (edges with a private pair of ends)."""
    adj = {v: set() for v in range(n)}
    for e in edges:
        a, b = tuple(e)
        adj[a].add(b)
        adj[b].add(a)
    elist = sorted(tuple(sorted(e)) for e in edges)
    used = {v: 0 for v in range(n)}

    def rec(uncovered):
        if not uncovered:
            return True
        a, b = min(uncovered)
        if used[a] >= 2 or used[b] >= 2:
            return False
        # cliques containing a, b whose edges are all uncovered
        cand = [w for w in adj[a] & adj[b] if used[w] < 2 and (min(a, w), max(a, w)) in uncovered and (min(b, w), max(b, w)) in uncovered]
        for size in range(len(cand), -1, -1):
            for extra in combinations(cand, size):
                cl = (a, b) + extra
                ce = {(min(p, q), max(p, q)) for p, q in combinations(cl, 2)}
                if all(e in uncovered for e in ce):
                    for v in cl:
                        used[v] += 1
                    if rec(uncovered - ce):
                        for v in cl:
                            used[v] -= 1
                        return True
                    for v in cl:
                        used[v] -= 1
        return False

    return rec(frozenset(elist))


def roots(n, edges, maxv=None):
    """All (R', bijection) with L(R') = the graph: assign to each vertex a pair of ends.  Brute force, small n."""
    maxv = maxv or n + 1  # a connected graph with n edges has at most n + 1 vertices
    found = []
    pairs = list(combinations(range(maxv), 2))
    E = norm(edges)

    def rec(i, assign):
        if i == n:
            found.append(tuple(assign))
            return
        for p in pairs:
            if p in assign:
                continue
            ok = True
            for j in range(i):
                share = bool(set(p) & set(assign[j]))
                if share != (frozenset((i, j)) in E):
                    ok = False
                    break
            if ok:
                assign.append(p)
                rec(i + 1, assign)
                assign.pop()

    rec(0, [])
    return found


def is_line_roots(n, edges):
    # components may need more root vertices: allow 2n
    return bool(first_root(n, edges))


def first_root(n, edges):
    E = norm(edges)
    maxv = 2 * n
    pairs = list(combinations(range(maxv), 2))
    res = []

    def rec(i, assign, top):
        if i == n:
            res.append(tuple(assign))
            return True
        for p in pairs:
            if p[1] > top + 2 or p[0] > top + 1:  # new root vertices are introduced in order (symmetry breaking)
                continue
            if p in assign:
                continue
            if all(bool(set(p) & set(assign[j])) == (frozenset((i, j)) in E) for j in range(i)):
                assign.append(p)
                if rec(i + 1, assign, max(top, p[1])):
                    return True
                assign.pop()
        return False

    rec(0, [], -1)
    return res


def induced(n, edges, keep):
    idx = {v: i for i, v in enumerate(keep)}
    return len(keep), {frozenset((idx[a], idx[b])) for a, b in map(tuple, edges) if a in idx and b in idx}


def canon(n, edges):
    best = None
    E = [tuple(e) for e in edges]
    for perm in permutations(range(n)):
        key = tuple(sorted(tuple(sorted((perm[a], perm[b]))) for a, b in E))
        if best is None or key < best:
            best = key
    return best


# ---- validation of the Krausz test
for n in range(1, 6):
    pairs = list(combinations(range(n), 2))
    for code in range(1 << len(pairs)):
        E = {frozenset(pairs[i]) for i in range(len(pairs)) if code >> i & 1}
        a, b = is_line_krausz(n, E), is_line_roots(n, E)
        if a != b:
            need(False, f"Krausz and root search differ on {sorted(map(sorted, E))}")
checks += 1
# every line graph of a graph with at most 5 vertices passes
pairs5 = list(combinations(range(5), 2))
for code in range(1 << 10):
    redges = [pairs5[i] for i in range(10) if code >> i & 1]
    n, E = line_graph(redges)
    if not is_line_krausz(n, E):
        need(False, f"L(R) fails the Krausz test, R = {redges}")
checks += 1
minimal = {4: set(), 5: set(), 6: set()}
status = {}
for n in range(1, 7):
    pairs = list(combinations(range(n), 2))
    for code in range(1 << len(pairs)):
        E = frozenset(frozenset(pairs[i]) for i in range(len(pairs)) if code >> i & 1)
        status[(n, E)] = is_line_krausz(n, E)
for (n, E), ok in status.items():
    if not ok and n >= 4:
        if all(status[(n - 1, frozenset(induced(n, E, [v for v in range(n) if v != x])[1]))] for x in range(n)):
            minimal[n].add(canon(n, E))
counts = {n: len(s) for n, s in minimal.items()}
need(counts == {4: 1, 5: 2, 6: 6}, f"minimal non-line graphs with 4, 5, 6 vertices: {counts}, Beineke: 1, 2, 6")
need(minimal[4] == {canon(4, norm([(0, 1), (0, 2), (0, 3)]))}, "the minimal one with 4 vertices is the claw")
print("validation: Krausz test = root search for all graphs with <= 5 vertices; minimal non-line graphs:", counts)
beineke = [(n, norm(key)) for n in (4, 5, 6) for key in sorted(minimal[n])]


def find_forbidden(n, edges):
    for m, F in beineke:
        cF = canon(m, F)
        for keep in combinations(range(n), m):
            k, sub = induced(n, edges, list(keep))
            if len(sub) == len(F) and canon(k, sub) == cF:
                return m, keep
    return None


def build(redges, u_edge):
    """U = L(R) with the five new vertices, in the two ways of the proof of Theorem A.  Returns names, G, H."""
    redges = [tuple(e) for e in redges]
    names = ["".join(e) for e in redges]
    n, E = line_graph(redges)
    u = redges.index(tuple(u_edge))
    ix = {}

    def idx(name):
        if name not in ix:
            ix[name] = n + len(ix)
        return ix[name]

    G = set(E)
    for a, b in [("u", "g"), ("u", "c"), ("g", "c"), ("c", "a"), ("c", "b"), ("a", "b"), ("a", "e"), ("b", "e")]:
        G.add(frozenset((u if a == "u" else idx(a), u if b == "u" else idx(b))))
    gnames = names + [None] * 5
    for k, v in ix.items():
        gnames[v] = k
    ix2 = {}

    def idx2(name):
        if name not in ix2:
            ix2[name] = n + len(ix2)
        return ix2[name]

    H = set(E)
    for a, b in [("u", "a"), ("u", "b"), ("a", "b"), ("a", "d"), ("b", "d"), ("d", "e"), ("d", "g"), ("e", "g")]:
        H.add(frozenset((u if a == "u" else idx2(a), u if b == "u" else idx2(b))))
    return n, u, E, gnames, G, H


def nx_is_line(n, edges):
    import networkx as nx

    g = nx.Graph()
    g.add_nodes_from(range(n))
    g.add_edges_from(tuple(e) for e in edges)
    try:
        nx.inverse_line_graph(g)
        return True
    except nx.NetworkXError:
        return False


# ---- the example
R = [("x", "y"), ("x", "z"), ("y", "z"), ("z", "w1"), ("z", "w2")]
deg = {}
for a, b in R:
    deg[a] = deg.get(a, 0) + 1
    deg[b] = deg.get(b, 0) + 1
need(deg == {"x": 2, "y": 2, "z": 4, "w1": 1, "w2": 1}, "degrees of R")
n, u, E, gnames, G, H = build(R, ("x", "y"))
nb = [v for v in range(n) if frozenset((u, v)) in E]
need(len(nb) == 2 and frozenset(nb) in E, "N_U(u) is K_2")
need(deg["x"] > 1 and deg["y"] > 1, "u = xy is not an edge at a leaf of R")
# all roots of U (5 edges, connected, so at most 6 vertices): in none of them is u an edge at a leaf
allroots = roots(n, E, maxv=6)
leafy = 0
for assign in allroots:
    d = {}
    for p in assign:
        for t in p:
            d[t] = d.get(t, 0) + 1
    if 1 in (d[assign[u][0]], d[assign[u][1]]):
        leafy += 1
    if sorted(d.values()) != [1, 1, 2, 2, 4]:
        need(False, f"a root of U with another degree sequence: {assign}")
need(len(allroots) > 0 and leafy == 0, f"roots of U: {len(allroots)} labelled, u at a leaf in {leafy}")
print(f"example: N_U(u) = K_2; U has {len(allroots)} labelled roots on 6 points, u is an edge at a leaf in {leafy} of them")
N = n + 5
kG, kH = is_line_krausz(N, G), is_line_krausz(N, H)
need(kG is False, "G of the example is a line graph by the Krausz test")
need(nx_is_line(N, G) is False, "G of the example is a line graph by networkx")
need(not first_root(N, G), "G of the example has a root (root search)")
fb = find_forbidden(N, G)
need(fb is not None, "G has none of the nine minimal non-line graphs as induced subgraph")
print("example: G is not a line graph (Krausz: %s, networkx: %s, root search: none); induced forbidden subgraph on %s"
      % (kG, nx_is_line(N, G), [gnames[v] for v in fb[1]] if fb else None))
print("example: is H a line graph? Krausz: %s, networkx: %s (the proof claims nothing about this H)" % (kH, nx_is_line(N, H)))
# the printed reason
name = {nm: i for i, nm in enumerate(gnames)}
p, p2, q, q2, uu, g = name["xz"], name["yz"], name["zw1"], name["zw2"], name["xy"], name["g"]
adjG = lambda a, b: frozenset((a, b)) in G
need(adjG(p, p2) and adjG(p, uu) and adjG(p2, uu), "p p' u is a triangle")
need(adjG(p, p2) and adjG(p, q) and adjG(p2, q), "p p' q is a triangle")
need(uu != q and not adjG(uu, q), "u and q are not adjacent")
need(adjG(g, uu) and not adjG(g, p) and not adjG(g, p2), "g is adjacent to u and not to p, p'")
need(adjG(q2, p) and adjG(q2, p2) and adjG(q2, q), "q' is adjacent to p, p' and q")
need(g not in (p, p2, uu) and q2 not in (p, p2, q), "g is outside p p' u and q' outside p p' q")

# ---- controls: u at a leaf
controls = [([(str(i), str(i + 1)) for i in range(m)], ("0", "1")) for m in range(2, 6)]
controls.append((R, ("z", "w1")))
for redges, ue in controls:
    n, u, E, gnames, G, H = build(redges, ue)
    N = n + 5
    need(is_line_krausz(N, G) and nx_is_line(N, G), f"control {redges}: G should be a line graph")
    need(not is_line_krausz(N, H) and not nx_is_line(N, H), f"control {redges}: H should not be a line graph")
print("controls (u an edge at a leaf): G is a line graph and H is not, for paths with 2..5 edges and for this R with u = z w1")

print(f"{checks} checks, {len(fails)} failed")
print("OK" if not fails else "FAIL")
sys.exit(0 if not fails else 1)
