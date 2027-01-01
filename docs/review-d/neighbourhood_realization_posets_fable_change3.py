"""Helper H1a, neighbourhood_realization_posets: the changed sentences of PROOF.md.

Nothing is imported from the repository.  A digraph is (vertices, set of arcs (u, v)).
Part 1  "Different vertices" in Theorem 1: the y[p,u] differ from y and from each other, N+(y) has one vertex
        for each point of P[H_p]; and N+(y) induces P[H_p] under the named correspondence.
Part 2  Theorem 2: (i), (ii), and the map to which (ii) is applied, on digraphs G that contain two copies of H
        glued as in the proof (a local test; there is no realization G to test it on).
Part 3  The convention "at least one vertex".
"""
import itertools
import random
import sys

random.seed(20270101)
FAIL = []


def check(name, ok, detail=""):
    print(("ok   " if ok else "FAIL ") + name + (" : " + detail if detail else ""))
    if not ok:
        FAIL.append(name)


def out(arcs, v):
    return {b for a, b in arcs if a == v}


def realizes_by_definition(verts, arcs, h_verts, h_arcs):
    """For every vertex the induced subgraph on N+(v) is isomorphic to H (brute force over bijections)."""
    if not verts:
        return False
    for v in verts:
        nb = sorted(out(arcs, v))
        if len(nb) != len(h_verts):
            return False
        ind = {(a, b) for a, b in arcs if a in nb and b in nb}
        if len(ind) != len(h_arcs):
            return False
        if not any(all(((f[a], f[b]) in ind) for a, b in h_arcs)
                   for perm in itertools.permutations(nb) for f in [dict(zip(h_verts, perm))]):
            return False
    return True


def circulant(n, conn):
    return list(range(n)), {(i, (i + s) % n) for i in range(n) for s in conn}


PARTS = {
    "point": (([0], set()), circulant(3, [1])),              # the directed triangle
    "arc": (([0, 1], {(0, 1)}), circulant(5, [1, 2])),
    "two points": (([0, 1], set()), circulant(7, [1, 3])),
}


def posets(n):
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
    for bits in itertools.product((0, 1), repeat=len(pairs)):
        rel = {p for p, b in zip(pairs, bits) if b}
        if any((j, i) in rel for i, j in rel):
            continue
        if any((i, k) not in rel for i, j in rel for j2, k in rel if j == j2):
            continue
        yield rel


def build(n, less, parts):
    """The digraph G of the proof of Theorem 1.  parts[p] = name in PARTS."""
    star = "*"
    gstar = []
    for p in range(n):
        (hv, ha), (gv, ga) = PARTS[parts[p]]
        nb = {u: out(ga, u) for u in gv}
        nb[star] = set(nb[gv[0]])           # * has the out-neighbours of a fixed vertex; no arc enters *
        gstar.append(nb)
    verts = list(itertools.product(*[list(g) for g in gstar]))
    arcs = {}
    for y in verts:
        for p in range(n):
            for u in gstar[p][y[p]]:
                z = tuple(u if q == p else (star if (q, p) in less else y[q]) for q in range(n))
                arcs.setdefault(y, []).append(((p, u), z))
    return gstar, verts, arcs


def part1():
    cases = bad_diff = bad_count = bad_arcs = bad_loop = 0
    nverts_ok = True
    jobs = []
    for n in range(0, 5):
        for less in posets(n):
            jobs.append((n, less, ["point"] * n))
    for n in (1, 2, 3):
        for less in posets(n):
            for names in itertools.product(PARTS, repeat=n):
                if set(names) != {"point"} and (n < 3 or random.random() < 0.12):
                    jobs.append((n, less, list(names)))
    for n, less, names in jobs:
        gstar, verts, arcs = build(n, less, names)
        cases += 1
        if set(names) <= {"point"}:
            nverts_ok &= len(verts) == 4 ** n
        arcset = {(y, z) for y in verts for _, z in arcs.get(y, [])}
        points = sum(len(PARTS[nm][0][0]) for nm in names)
        for y in verts:
            lab = arcs.get(y, [])
            zs = [z for _, z in lab]
            if any(z == y for z in zs):
                bad_loop += 1
            if len(set(zs)) != len(zs):
                bad_diff += 1
            if len(set(zs)) != points or len(lab) != points:
                bad_count += 1
            # arcs inside N+(y): y[p,u] -> y[q,w] exactly if p < q, or p = q and u -> w
            for (p, u), z1 in lab:
                for (q, w), z2 in lab:
                    want = ((p, q) in less) or (p == q and w in gstar[p][u])
                    if ((z1, z2) in arcset) != want:
                        bad_arcs += 1
    check("1-1 cases built from the text", cases > 300, "%d cases: all posets with <= 4 points and one-point parts, "
          "and posets with <= 3 points with other parts" % cases)
    check("1-2 y[p,u] is never y (no loops)", bad_loop == 0)
    check("1-3 different (p,u) give different vertices", bad_diff == 0)
    check("1-4 N+(y) has one vertex for each point of P[H_p]", bad_count == 0)
    check("1-5 N+(y) induces P[H_p] under y[p,u] <-> point u of the copy N+(y_p)", bad_arcs == 0)
    check("1-6 4^n vertices for one-point parts", nverts_ok)
    # the parts used really are realizations, from the definition
    check("1-7 the three parts are realized by their digraphs (definition)",
          all(realizes_by_definition(gv, ga, hv, ha) for (hv, ha), (gv, ga) in PARTS.values()))


H_V = ["j", "k", "k'", "a", "b", "c"]
H_A = {("j", x) for x in ("k", "k'", "a", "b")} | {("k", x) for x in "abc"} | {("k'", x) for x in "bc"}


def part2():
    nonarc = {frozenset(p) for p in itertools.combinations(H_V, 2) if (p[0], p[1]) not in H_A and (p[1], p[0]) not in H_A}
    check("2-1 the six pairs without an arc", nonarc == {frozenset(x) for x in
          (("j", "c"), ("k", "k'"), ("k'", "a"), ("a", "b"), ("a", "c"), ("b", "c"))})
    ind = [t for t in itertools.combinations(H_V, 3) if all(frozenset(p) in nonarc for p in itertools.combinations(t, 2))]
    check("2-2 (i): {a, b, c} is the only set of three points without arcs", ind == [("a", "b", "c")])
    d_v = ["k", "k'", "a", "b"]
    d_a = {(u, v) for u, v in H_A if u in d_v and v in d_v}
    check("2-3 D has the arcs k -> a, k -> b, k' -> b", d_a == {("k", "a"), ("k", "b"), ("k'", "b")})
    good = []
    for img in itertools.permutations(H_V, 4):
        f = dict(zip(d_v, img))
        if all(((f[u], f[v]) in H_A) == ((u, v) in d_a) for u in d_v for v in d_v if u != v):
            good.append(f)
    check("2-4 (ii): every one-to-one map D -> H that keeps arcs and non-arcs sends k to k",
          len(good) > 0 and all(f["k"] == "k" for f in good), "%d such maps of 360" % len(good))
    autos = [f for perm in itertools.permutations(H_V) for f in [dict(zip(H_V, perm))]
             if all(((f[u], f[v]) in H_A) == ((u, v) in H_A) for u in H_V for v in H_V)]
    check("2-5 H has only the identity automorphism, so 'the role' of a vertex in a copy is unique", len(autos) == 1)
    check("2-6 the out-neighbours of j are k, k', a, b (the domain of the map), and c is not one",
          out(H_A, "j") == set(d_v))
    # The map of the text on every way to lay a copy of H on N+(y) when N+(v) is a copy of H:
    # v has out-neighbours v_j, .., v_c (roles by alpha_v).  y = v_j.  N+(y) must contain v_k, v_k', v_a, v_b,
    # must not contain v_c, and has two more vertices n1, n2.  We run over all bijections beta: H -> N+(y)
    # and all sets of arcs on N+(y) u {v_c} that agree with both copies, and test the statements of the paragraph.
    tested = kept = 0
    ok_map = ok_k = True
    nplus_y = ["k", "k'", "a", "b", "n1", "n2"]       # names of the vertices: roles in N+(v), or new
    for perm in itertools.permutations(nplus_y):
        beta = dict(zip(H_V, perm))                    # role in N+(y) -> vertex
        role_y = {v: r for r, v in beta.items()}
        # arcs among k, k', a, b are fixed by the copy N+(v) (induced); the copy N+(y) is induced too
        consistent = all(((role_y[u], role_y[v]) in H_A) == ((u, v) in H_A) for u in d_v for v in d_v if u != v)
        tested += 1
        f = {r: role_y[r] for r in d_v}               # the map of the text: role in N+(v) -> role in N+(y)
        one_to_one = len(set(f.values())) == 4
        keeps = all(((f[u], f[v]) in H_A) == ((u, v) in d_a) for u in d_v for v in d_v if u != v)
        ok_map &= one_to_one and (keeps == consistent)
        if consistent:
            kept += 1
            ok_k &= f["k"] == "k"
    check("2-7 the map 'role in N+(v) -> role in N+(y)' is one-to-one, and keeps arcs and non-arcs exactly when "
          "both copies are induced in one digraph", ok_map, "%d placements of H on N+(y)" % tested)
    check("2-8 in every consistent placement x has the role k in N+(y)", ok_k and kept > 0, "%d consistent" % kept)


def part3():
    # the digraph without vertices satisfies the condition "for every vertex" for every H; the convention excludes it
    vac = all(False for _ in [])  # no vertex: nothing to test
    check("3-1 without the convention the empty digraph would realize every H (so Theorem 2 needs it)", vac is True)
    check("3-2 with the convention it does not", realizes_by_definition([], set(), H_V, H_A) is False)
    # Theorem 1 with the convention: the product of non-empty vertex sets is non-empty, also for the empty poset
    _, verts, _ = build(0, set(), [])
    check("3-3 G of Theorem 1 has a vertex, also for the empty poset", len(verts) == 1)


part1()
part2()
part3()
print("FAIL" if FAIL else "OK")
sys.exit(1 if FAIL else 0)
