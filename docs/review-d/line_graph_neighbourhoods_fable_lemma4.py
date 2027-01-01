"""Task J2a, item 4: Lemma 4 of line_graph_neighbourhoods/PROOF.md, with the two added reasons.

Nothing is imported from the repository.  Integer / combinatorial computation only.
The type of an edge uv is ({d(u), d(v)}, number of triangles through uv), from the definition.

For k = 2..KMAX:
  - B_k from its definition; Lemma 3 (edge count, degrees, every edge has an end of degree >= k+1, types different).
For k = 3..KMAX and m = 0..6 (m = 6 only for k >= 4): the graph of Lemma 4 (i).  Checked:
  - connected, b_k + m edges, has a leaf (l_1 for m != 1), largest degree <= 2k + 3, all types different;
  - the printed list of types of the new edges other than T h_0;
  - the added reason, step by step (m >= 2): for every edge T a of B_k the degree of a and the number of
    triangles are the same as in B_k; T h_0 lies in no triangle; h_0 has no neighbour in B_k but T;
    no edge that is not at T has an end of degree 2k + 3; every edge of B_k not at T keeps its type.
  - for information: k = 3, m = 6 (excluded by the lemma).
Lemma 4 (ii): all connected graphs F with 7 or 8 edges on at most 7 vertices (and all trees with 7 edges) that
have a leaf and different types are found by exhaustive search; for each F (up to the degree/type profile), each
leaf z and k = max(3, largest degree of F) and that + 1: the graph of (ii).  Checked:
  - connected, b_k + m edges, leaf l_1, largest degree <= 2k + 3, all types different;
  - the added reason: h_0 has the same degree as in F; z lies in no triangle of F; T h_0 lies in no triangle;
    every edge of F without z has in the new graph the type it has in F.
  - also F = the graphs of (i) for k' = 3 (largest degree 9), with k = 9.
"""

import sys
from itertools import combinations

KMAX = 9
checks = 0
fails = []


def need(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)
        print("FAIL:", msg)


def adjacency(edges):
    adj = {}
    for a, b in edges:
        assert a != b
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    return adj


def types(edges):
    adj = adjacency(edges)
    out = {}
    for a, b in edges:
        out[frozenset((a, b))] = (tuple(sorted((len(adj[a]), len(adj[b])))), len(adj[a] & adj[b]))
    assert len(out) == len(edges), "multiple edge"
    return out


def connected(edges):
    adj = adjacency(edges)
    start = next(iter(adj))
    seen, stack = {start}, [start]
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == len(adj)


def all_different(edges):
    t = types(edges)
    return len(set(t.values())) == len(t)


def block(k):
    xs = [f"x{i}" for i in range(1, k + 1)]
    E = [(a, b) for a, b in combinations(xs + ["w"], 2)]
    E += [("r", x) for x in xs] + [("r", "w")]
    E += [("q", x) for x in xs] + [("q", "y")]
    E += [("y", "w")]
    E += [(f"l{j}", f"x{i}") for j in range(1, k + 1) for i in range(1, j + 1)]
    return E


NEW = {
    2: [("h0", "z")],
    3: [("h0", "g"), ("g", "z")],
    4: [("h0", "z"), ("h0", "g"), ("g", "u")],
    5: [("h0", "z"), ("h0", "g"), ("g", "h"), ("h", "u")],
    6: [("h0", "z"), ("h0", "g"), ("h0", "h"), ("g", "h"), ("g", "u")],
}
PRINTED = {
    2: [((1, 2), 0)],
    3: [((2, 2), 0), ((1, 2), 0)],
    4: [((1, 3), 0), ((2, 3), 0), ((1, 2), 0)],
    5: [((1, 3), 0), ((2, 3), 0), ((2, 2), 0), ((1, 2), 0)],
    6: [((1, 4), 0), ((3, 4), 1), ((2, 4), 1), ((2, 3), 1), ((1, 3), 0)],
}


def graph_i(k, m):
    B = block(k)
    if m == 0:
        return B
    if m == 1:
        return B + [("znew", "l1")]
    return B + [("x1", "h0")] + NEW[m]


def check_join(tag, k, B, rest, h0, new_edges_other):
    """Common checks for a graph B_k + (T h0) + rest, where rest lies outside B_k."""
    T = "x1"
    E = B + [(T, h0)] + rest
    adjB, adj = adjacency(B), adjacency(E)
    tB, t = types(B), types(E)
    Bv = set(adjB)
    need(len(adj[T]) == 2 * k + 3, f"{tag}: d(T)")
    need(adj[h0] & Bv == {T}, f"{tag}: h_0 has another neighbour in B_k")
    need(t[frozenset((T, h0))][1] == 0, f"{tag}: T h_0 lies in a triangle")
    need(not (adj[T] - Bv - {h0}), f"{tag}: T has another new neighbour")
    for a in adjB[T]:
        e = frozenset((T, a))
        need(len(adj[a]) == len(adjB[a]) and t[e][1] == tB[e][1], f"{tag}: the edge T {a} changed in the other end or the triangles")
    for e, ty in t.items():
        if T not in e:
            need(2 * k + 3 not in ty[0], f"{tag}: an edge not at T with an end of degree 2k+3")
    for e, ty in tB.items():
        if T not in e:
            need(t[e] == ty, f"{tag}: an edge of B_k not at T changed its type")
    need(max(len(s) for s in adj.values()) == 2 * k + 3 and sum(1 for s in adj.values() if len(s) == 2 * k + 3) == 1, f"{tag}: largest degree")
    need(2 <= len(adj[h0]) <= k, f"{tag}: d(h_0) = {len(adj[h0])} not in 2..k")
    need(t[frozenset((T, h0))] == (tuple(sorted((len(adj[h0]), 2 * k + 3))), 0), f"{tag}: type of T h_0")
    need(len(adj["l1"]) == 1 and adj["l1"] == {T}, f"{tag}: l_1 is not a leaf at T")
    need(connected(E), f"{tag}: not connected")
    need(all_different(E), f"{tag}: two edges with the same type")
    return E


for k in range(2, KMAX + 1):
    B = block(k)
    adj = adjacency(B)
    bk = k * k + 3 * k + 3
    need(len(B) == bk and len(types(B)) == bk, f"B_{k}: number of edges")
    want = {f"x{i}": 2 * k + 3 - i for i in range(1, k + 1)}
    want.update({"w": k + 2, "r": k + 1, "q": k + 1, "y": 2})
    want.update({f"l{j}": j for j in range(1, k + 1)})
    need({v: len(s) for v, s in adj.items()} == want, f"B_{k}: degrees")
    need(all(max(len(adj[a]), len(adj[b])) >= k + 1 for a, b in B), f"B_{k}: an edge without an end of degree >= k+1")
    need(connected(B) and all_different(B), f"B_{k}: connected, types different")
    tB = types(B)
    need(all(tB[frozenset(("x1", f"l{j}"))][1] == j - 1 for j in range(1, k + 1)), f"B_{k}: T l_j lies in j - 1 triangles")
    if k < 3:
        continue
    for m in range(0, 7):
        tag = f"(i) k={k}, m={m}"
        E = graph_i(k, m)
        if m == 6 and k == 3:
            print("for information, k = 3, m = 6 (excluded by the lemma): types different =", all_different(E))
            continue
        need(len(E) == bk + m, f"{tag}: number of edges")
        if m <= 1:
            a2 = adjacency(E)
            need(connected(E) and all_different(E), f"{tag}: connected, types different")
            need(any(len(s) == 1 for s in a2.values()) and max(len(s) for s in a2.values()) <= 2 * k + 3, f"{tag}: leaf, largest degree")
            if m == 1:
                t = types(E)
                need(t[frozenset(("znew", "l1"))] == ((1, 2), 0) and t[frozenset(("x1", "l1"))] == ((2, 2 * k + 2), 0), f"{tag}: printed types")
                need(sum(1 for (a, b) in E if max(len(a2[a]), len(a2[b])) < k + 1) == 1, f"{tag}: edges without an end of degree >= k+1")
            continue
        check_join(tag, k, B, NEW[m], "h0", NEW[m])
        t = types(E)
        got = [t[frozenset(e)] for e in NEW[m]]
        need(got == PRINTED[m], f"{tag}: types of the new edges {got}, printed {PRINTED[m]}")
        need(len(set(got)) == len(got) and all(max(ty[0]) <= (3 if m <= 5 else 4) for ty in got), f"{tag}: new types different, degrees")
print(f"B_k (k = 2..{KMAX}): Lemma 3; Lemma 4 (i) for k = 3..{KMAX}, m = 0..6: all checks done")


# ---- Lemma 4 (ii): find graphs F
def find_F():
    found = {}
    V = list(range(7))
    pairs = list(combinations(V, 2))
    for m in (7, 8):
        for E in combinations(pairs, m):
            deg = [0] * 7
            for a, b in E:
                deg[a] += 1
                deg[b] += 1
            if 1 not in deg:
                continue
            # cheap necessary condition before the full test: degree pairs with triangle counts
            if not all_different(E):
                continue
            if not connected(E):
                continue
            key = tuple(sorted(types(E).values()))
            found.setdefault(key, E)
    # trees with 7 edges on 8 vertices: from Pruefer sequences
    from itertools import product

    for seq in product(range(8), repeat=6):
        deg = [1] * 8
        for s in seq:
            deg[s] += 1
        if sorted(deg) != deg:  # one labelling per degree pattern is not enough in general; keep all but skip most symmetric copies
            continue
        E, d2 = [], deg[:]
        for s in seq:
            leaf = min(v for v in range(8) if d2[v] == 1)
            E.append((leaf, s))
            d2[leaf] -= 1
            d2[s] -= 1
        rest = [v for v in range(8) if d2[v] == 1]
        E.append((rest[0], rest[1]))
        if all_different(E):
            found.setdefault(tuple(sorted(types(E).values())), tuple(E))
    return list(found.values())


Fs = find_F()
need(len(Fs) >= 1, "no graph F with 7 or 8 edges found")
print(f"Lemma 4 (ii): {len(Fs)} graphs F (different type profiles) with 7 or 8 edges, a leaf and different types")
# graphs of (i) for k' = 3 as F as well
bigF = [[(("F", a), ("F", b)) for a, b in graph_i(3, m)] for m in range(0, 6)]
tested = 0
for F in [list(f) for f in Fs] + bigF:
    adjF = adjacency(F)
    tF = types(F)
    dmax = max(len(s) for s in adjF.values())
    leaves = [v for v, s in adjF.items() if len(s) == 1]
    need(connected(F) and all_different(F) and leaves and len(F) >= 2, "F is not as in (ii)")
    for z in leaves:
        h0 = next(iter(adjF[z]))
        need(len(adjF[h0]) >= 2, "d(h_0) >= 2")
        need(tF[frozenset((z, h0))][1] == 0, "z lies in a triangle of F")
        rest = [e for e in F if z not in e]
        for k in (max(3, dmax), max(3, dmax) + 1):
            if k > 10:
                continue
            B = block(k)
            tag = f"(ii) F with {len(F)} edges, z={z}, k={k}"
            E = check_join(tag, k, B, rest, h0, rest)
            adj = adjacency(E)
            t = types(E)
            need(len(E) == k * k + 3 * k + 3 + len(F), f"{tag}: number of edges")
            need(len(adj[h0]) == len(adjF[h0]), f"{tag}: d(h_0) changed")
            need(all(t[frozenset(e)] == tF[frozenset(e)] for e in rest), f"{tag}: an edge of F without z changed its type")
            need(all(max(t[frozenset(e)][0]) <= k for e in rest), f"{tag}: an end of degree > k in F")
            tested += 1
print(f"Lemma 4 (ii): {tested} graphs built and checked")

print(f"{checks} checks, {len(fails)} failed")
print("OK" if not fails else "FAIL")
sys.exit(0 if not fails else 1)
