# MODEL: claude-fable-5-2
"""Audit of the orbit arguments and of the Cayley screen in problems/regular_induced_six_lower.

Auditor: account D, model claude-fable-5-2, 2027-01-01.  Run from the checkout root:
    uv run --no-sync python <this file> OUTDIR
OUTDIR holds the two compiled programs (made beforehand with gcc -O3):
    regular_induced_six_lower_audit_fable_own   (my own screen, from ..._own.c)
    cayley_folder_copy                           (the folder's cayley.c, unchanged)

Parts:
 1. C_5[C_5] from the definition of the lexicographic product; equal to the folder's two
    constructions; the recorded 24-vertex base is C_5[C_5] minus a vertex.
 2. Orbits.  Generators of D_5 wr D_5 are automorphisms (checked); union-find gives the
    orbits on vertices, pairs and triples; compared with RESULT.md's representatives.
    Independent of any automorphism: every C_5[C_5] - D (|D| = 1, 2, 3) is isomorphic
    (networkx VF2) to C_5[C_5] - R for a listed representative R.
    Planted: a generator that is no automorphism; a list of representatives with one missing.
 3. The 8 recorded graphs: which contain C_5[C_5] induced (all 25-subsets, structural test,
    the test itself checked against VF2); the 8 and their complements pairwise non-isomorphic.
 4. Groups of search.py: full group axioms, isomorphism type by invariants, against groups
    built here in another way.
 5. The screen: my program in mode `full` (every 6-set, the definition) and `v0` (6-sets
    through vertex 0) on my groups, and the folder's cayley.c on the folder's groups, for
    every group of orders 16..28 that the folder lists.  Planted: `v0123` (6-sets through four fixed
    vertices only); graphs that are not vertex-transitive (`ffull` against `fv0`: vertex 0
    joined to all; `sfull` against `sv0`), where the reduction to vertex 0 must not be trusted.
"""

from __future__ import annotations

import importlib.util
import itertools
import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import networkx as nx

ROOT = Path.cwd()
OUT = Path(sys.argv[1])
FOLDER = ROOT / "problems/regular_induced_six_lower"


def load(name):
    spec = importlib.util.spec_from_file_location(name, FOLDER / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


search = load("search")
verify = load("verify")
FAILS = []
T0 = time.time()


def check(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL:", what)


# ---------------------------------------------------------------- part 1

def c5_adj(x, y):
    return (x - y) % 5 in (1, 4)


def lex_c5c5():
    """G[H]: (a,b) ~ (c,d) iff a ~ c in G, or a = c and b ~ d in H.  Vertex 5a + b."""
    return [[int(u != v and (c5_adj(u // 5, v // 5) or (u // 5 == v // 5 and c5_adj(u % 5, v % 5))))
             for v in range(25)] for u in range(25)]


def my_decode(s):
    n = ord(s[0]) - 63
    bits = []
    for ch in s[1:]:
        x = ord(ch) - 63
        bits += [(x >> sh) & 1 for sh in (5, 4, 3, 2, 1, 0)]
    adj = [[0] * n for _ in range(n)]
    pos = 0
    for j in range(1, n):
        for i in range(j):
            adj[i][j] = adj[j][i] = bits[pos]
            pos += 1
    assert not any(bits[pos:]) and len(s) == 1 + (n * (n - 1) // 2 + 5) // 6
    return adj


def sub(adj, keep):
    return [[adj[i][j] for j in keep] for i in keep]


def to_nx(adj):
    g = nx.Graph()
    g.add_nodes_from(range(len(adj)))
    g.add_edges_from((i, j) for i in range(len(adj)) for j in range(i) if adj[i][j])
    return g


def part1():
    print("1. C_5[C_5]")
    C = lex_c5c5()
    check(C == search.c5c5(), "search.c5c5 differs from the lexicographic product")
    n, rows = verify.lex_c5c5()
    check(n == 25 and [[(rows[i] >> j) & 1 for j in range(25)] for i in range(25)] == C,
          "verify.lex_c5c5 differs from the lexicographic product")
    check(all(sum(r) == 12 for r in C), "not 12-regular")
    rec = json.loads((FOLDER / "result.json").read_text())
    base = my_decode(rec["refutations"][1]["base"]["graph6"])
    check(rec["refutations"][1]["lrat"] == "proofs/c5c5_minus1_plus4_n28.lrat.gz", "which refutation")
    eq = base == sub(C, list(range(24)))
    check(len(base) == 24 and eq, "recorded 24-vertex base is not C_5[C_5] minus vertex 24")
    print(f"   folder's two constructions equal mine: True; recorded base = C_5[C_5] - vertex 24 exactly: {eq}")
    comp = [[int(i != j and not C[i][j]) for j in range(25)] for i in range(25)]
    print("   C_5[C_5] is isomorphic to its complement (VF2):", nx.is_isomorphic(to_nx(C), to_nx(comp)))
    return C


# ---------------------------------------------------------------- part 2

def is_aut(adj, p):
    n = len(adj)
    return sorted(p) == list(range(n)) and all(adj[p[i]][p[j]] == adj[i][j] for i in range(n) for j in range(n))


def orbits(points, gens, act):
    parent = {p: p for p in points}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for p in points:
        for g in gens:
            a, b = find(p), find(act(g, p))
            if a != b:
                parent[a] = b
    cls = {}
    for p in points:
        cls.setdefault(find(p), []).append(p)
    return list(cls.values())


def invariant(adj):
    n = len(adj)
    deg = [sum(r) for r in adj]
    tri = [sum(adj[v][a] and adj[v][b] and adj[a][b] for a in range(n) for b in range(a)) for v in range(n)]
    return tuple(sorted((deg[v], tri[v], tuple(sorted(deg[w] for w in range(n) if adj[v][w]))) for v in range(n)))


def part2(C):
    print("2. Orbits under D_5 wr D_5")
    gens = {
        "outer rotation": [5 * ((v // 5 + 1) % 5) + v % 5 for v in range(25)],
        "outer reflection": [5 * ((-(v // 5)) % 5) + v % 5 for v in range(25)],
        "inner rotation in block 0": [(v + 1) % 5 if v < 5 else v for v in range(25)],
        "inner reflection in block 0": [(-v) % 5 if v < 5 else v for v in range(25)],
    }
    for name, p in gens.items():
        check(is_aut(C, p), f"{name} is not an automorphism")
    print("   the 4 generators are automorphisms of C_5[C_5]:", all(is_aut(C, p) for p in gens.values()))
    # group order by orbit-stabiliser is not needed; orbit sizes are reported instead
    G = list(gens.values())
    act = lambda g, D: tuple(sorted(g[v] for v in D))
    want = {1: [(24,)], 2: [(0, 1), (0, 2), (0, 5), (0, 10)],
            3: [(0, 1, 2), (0, 1, 3), (0, 1, 5), (0, 1, 10), (0, 2, 5), (0, 2, 10), (0, 5, 10), (0, 5, 15)]}
    reps_nx = {}
    for d in (1, 2, 3):
        pts = list(itertools.combinations(range(25), d))
        orbs = orbits(pts, G, act)
        where = {p: k for k, o in enumerate(orbs) for p in o}
        hit = [where[r] for r in want[d]]
        ok = len(orbs) == len(want[d]) and sorted(hit) == list(range(len(orbs)))
        check(ok, f"orbits on {d}-sets: {len(orbs)} orbits, representatives hit {sorted(hit)}")
        sizes = sorted(len(o) for o in orbs)
        check(sum(sizes) == len(pts), "orbits do not partition")
        print(f"   {d}-sets: {len(pts)} sets, {len(orbs)} orbits of sizes {sizes}; RESULT.md lists "
              f"{len(want[d])} representatives, one in each orbit: {ok}")
        # independent of automorphisms: isomorphism of the subgraphs, by VF2
        t = time.time()
        reps = [(r, sub(C, [v for v in range(25) if v not in r])) for r in want[d]]
        rinv = [invariant(a) for _, a in reps]
        rg = [to_nx(a) for _, a in reps]
        pairwise = [nx.is_isomorphic(rg[i], rg[j]) for i in range(len(reps)) for j in range(i)]
        matched = Counter()
        unmatched = []
        for D in pts:
            a = sub(C, [v for v in range(25) if v not in D])
            inv = invariant(a)
            g = to_nx(a)
            m = [k for k in range(len(reps)) if rinv[k] == inv and nx.is_isomorphic(g, rg[k])]
            if m:
                matched[m[0]] += 1
            else:
                unmatched.append(D)
        check(not unmatched, f"{d}-sets whose deletion is isomorphic to no listed representative: {unmatched[:5]}")
        print(f"   VF2: each of the {len(pts)} graphs C_5[C_5] - D is isomorphic to a listed representative: "
              f"{not unmatched}; counts per representative {[matched[k] for k in range(len(reps))]}; "
              f"representatives pairwise non-isomorphic: {not any(pairwise)}  [{time.time() - t:.1f} s]")
        check(sorted(matched.values()) == sizes or any(pairwise), "VF2 classes differ from the orbits")
        reps_nx[d] = (reps, rinv, rg)
        # planted: drop the last representative
        lost = 0
        for D in pts:
            a = sub(C, [v for v in range(25) if v not in D])
            inv = invariant(a)
            if not any(rinv[k] == inv and nx.is_isomorphic(to_nx(a), rg[k]) for k in range(len(reps) - 1)):
                lost += 1
        if d > 1:
            print(f"   planted (last representative left out): {lost} sets are covered by no representative")
            check(lost > 0, "planted missing representative not caught")
    # planted: a transposition that is no automorphism merges orbits
    bad = list(range(25))
    bad[0], bad[5] = 5, 0
    check(not is_aut(C, bad), "the planted transposition passed the automorphism test")
    orbs = orbits(list(itertools.combinations(range(25), 2)), G + [bad], act)
    print(f"   planted (transposition (0 5) added as a generator): refused as automorphism: {not is_aut(C, bad)}; "
          f"it would give {len(orbs)} orbits of pairs instead of 4")
    check(len(orbs) < 4, "planted generator did not merge orbits")
    # the 25 translations, for the claim that uses vertex-transitivity
    ok = True
    for v in range(25):
        a, b = divmod(v, 5)
        p = [5 * ((u // 5 + (4 - a)) % 5) + (u % 5 + (4 - b)) % 5 for u in range(25)]
        ok &= is_aut(C, p) and p[v] == 24
    check(ok, "translations")
    print("   for each vertex v a translation that is an automorphism sends v to 24:", ok)


# ---------------------------------------------------------------- part 3

def is_c5c5(adj):
    """Structural test on a 25-vertex graph: blocks = classes of 'at least 10 common
    neighbours or equal' (in C_5[C_5]: 10 or 11 inside a block, 4 or 5 across blocks)."""
    n = len(adj)
    if n != 25 or any(sum(r) != 12 for r in adj):
        return False
    rows = [sum(adj[i][j] << j for j in range(n)) for i in range(n)]
    block = {}
    blocks = []
    for v in range(n):
        if v in block:
            continue
        b = [w for w in range(n) if w == v or bin(rows[v] & rows[w]).count("1") >= 10]
        if len(b) != 5 or any(w in block for w in b):
            return False
        for w in b:
            block[w] = len(blocks)
        blocks.append(b)
    if len(blocks) != 5:
        return False

    def is_c5(vs):
        return all(sum(adj[v][w] for w in vs) == 2 for v in vs) and _connected(adj, vs)
    if not all(is_c5(b) for b in blocks):
        return False
    q = [[0] * 5 for _ in range(5)]
    for i in range(5):
        for j in range(5):
            if i != j:
                vals = {adj[v][w] for v in blocks[i] for w in blocks[j]}
                if len(vals) != 1:
                    return False
                q[i][j] = vals.pop()
    return all(sum(r) == 2 for r in q) and _connected(q, range(5))


def _connected(adj, vs):
    vs = list(vs)
    seen = {vs[0]}
    todo = [vs[0]]
    while todo:
        v = todo.pop()
        for w in vs:
            if adj[v][w] and w not in seen:
                seen.add(w)
                todo.append(w)
    return len(seen) == len(vs)


def part3(C):
    print("3. The recorded graphs of order 27")
    import random
    rng = random.Random(1)
    gC = to_nx(C)
    ok = True
    for trial in range(200):
        p = list(range(25))
        rng.shuffle(p)
        a = [[C[p[i]][p[j]] for j in range(25)] for i in range(25)]
        ok &= is_c5c5(a)
        i, j = rng.sample(range(25), 2)
        # a 2-switch keeps the graph 12-regular: the structural test must follow VF2
        e = [(x, y) for x in range(25) for y in range(x) if a[x][y]]
        (x, y), (z, w) = rng.sample(e, 2)
        if len({x, y, z, w}) == 4 and not a[x][z] and not a[y][w]:
            a[x][y] = a[y][x] = a[z][w] = a[w][z] = 0
            a[x][z] = a[z][x] = a[y][w] = a[w][y] = 1
            ok &= is_c5c5(a) == nx.is_isomorphic(to_nx(a), gC)
    # 12-regular Cayley graphs of Z_25 (not C_5[C_5]): the test must follow VF2
    cnt = 0
    for S in itertools.combinations(range(1, 13), 6):
        a = [[int(i != j and min((i - j) % 25, (j - i) % 25) in S) for j in range(25)] for i in range(25)]
        if cnt < 300:
            ok &= is_c5c5(a) == nx.is_isomorphic(to_nx(a), gC)
            cnt += 1
    check(ok, "the structural test for C_5[C_5] disagrees with VF2")
    print(f"   structural test for C_5[C_5] agrees with VF2 on 200 relabellings, their 2-switches and {cnt} circulants: {ok}")
    graphs = [my_decode(s) for s in (FOLDER / "known_r6_27.g6").read_text().split()]
    rec = json.loads((FOLDER / "result.json").read_text())
    check([g["graph6"] for g in rec["graphs"]] == (FOLDER / "known_r6_27.g6").read_text().split(), "result.json graphs")
    check([r["base"].get("graph6") for r in rec["refutations"][2:]] == [g["graph6"] for g in rec["graphs"]],
          "refutation bases 3..10 are not the 8 recorded graphs")
    res = []
    for k, a in enumerate(graphs):
        hits = []
        for D in itertools.combinations(range(27), 2):
            keep = [v for v in range(27) if v not in D]
            if is_c5c5(sub(a, keep)):
                hits.append(D)
        if hits:
            keep = [v for v in range(27) if v not in hits[0]]
            check(nx.is_isomorphic(to_nx(sub(a, keep)), gC), "VF2 does not confirm an induced C_5[C_5]")
        res.append(len(hits))
        print(f"   graph {k + 1}: {sum(map(sum, a)) // 2} edges; 25-subsets inducing C_5[C_5]: {len(hits)}"
              + (f", for example without {hits[0]}" if hits else ""))
    check(all(res), "a recorded graph has no induced C_5[C_5]")
    both = graphs + [[[int(i != j and not a[i][j]) for j in range(27)] for i in range(27)] for a in graphs]
    gs = [to_nx(a) for a in both]
    iv = [invariant(a) for a in both]
    iso = [(i, j) for i in range(16) for j in range(i) if iv[i] == iv[j] and nx.is_isomorphic(gs[i], gs[j])]
    check(not iso, f"isomorphic pairs among the 8 graphs and their complements: {iso}")
    print(f"   the 8 graphs and their 8 complements are pairwise non-isomorphic: {not iso}; "
          f"edge counts {sorted(sum(map(sum, a)) // 2 for a in both)}")


# ---------------------------------------------------------------- part 4

def closure(gens, mul, ident):
    els = [ident]
    seen = {ident}
    i = 0
    while i < len(els):
        for g in gens:
            x = mul(els[i], g)
            if x not in seen:
                seen.add(x)
                els.append(x)
        i += 1
    return els


def table_of(els, mul):
    idx = {e: i for i, e in enumerate(els)}
    return [[idx[mul(a, b)] for b in els] for a in els]


def axioms(t):
    n = len(t)
    if any(sorted(r) != list(range(n)) for r in t):
        return False
    if any(sorted(t[i][j] for i in range(n)) != list(range(n)) for j in range(n)):
        return False
    e = [i for i in range(n) if all(t[i][j] == j and t[j][i] == j for j in range(n))]
    if len(e) != 1:
        return False
    return all(t[t[a][b]][c] == t[a][t[b][c]] for a in range(n) for b in range(n) for c in range(n))


def group_invariant(t):
    n = len(t)
    e = next(i for i in range(n) if all(t[i][j] == j for j in range(n)))
    orders = []
    for g in range(n):
        x, k = g, 1
        while x != e:
            x = t[x][g]
            k += 1
        orders.append(k)
    abelian = all(t[a][b] == t[b][a] for a in range(n) for b in range(n))
    centre = sum(all(t[a][b] == t[b][a] for b in range(n)) for a in range(n))
    return abelian, centre, tuple(sorted(Counter(orders).items()))


def matmul(p):
    def mul(A, B):
        k = len(A)
        return tuple(tuple(sum(A[i][l] * B[l][j] for l in range(k)) % p for j in range(k)) for i in range(k))
    return mul


def my_groups():
    def cyc(n):
        return closure([1], lambda a, b: (a + b) % n, 0), lambda a, b: (a + b) % n

    def prod(m1, m2):
        mul = lambda x, y: ((x[0] + y[0]) % m1, (x[1] + y[1]) % m2)
        return closure([(1, 0), (0, 1)], mul, (0, 0)), mul

    def affine(m, mults):
        # the maps x -> u x + c on Z_m, u in the subgroup generated by mults; composition
        mul = lambda f, g: ((f[0] * g[0]) % m, (f[0] * g[1] + f[1]) % m)
        return closure([(u, 0) for u in mults] + [(1, 1)], mul, (1, 0)), mul

    def heis():
        mul = matmul(3)
        I = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
        return closure([((1, 1, 0), (0, 1, 0), (0, 0, 1)), ((1, 0, 0), (0, 1, 1), (0, 0, 1))], mul, I), mul

    def z3cubed():
        mul = lambda x, y: tuple((a + b) % 3 for a, b in zip(x, y))
        return closure([(1, 0, 0), (0, 1, 0), (0, 0, 1)], mul, (0, 0, 0)), mul

    def dic7():
        # in GL_2(29): a = diag(z, 1/z) with z of order 14, x = [[0, 1], [-1, 0]]
        z = next(z for z in range(2, 29) if pow(z, 14, 29) == 1 and pow(z, 7, 29) != 1 and pow(z, 2, 29) != 1)
        mul = matmul(29)
        a = ((z, 0), (0, pow(z, 27, 29)))
        x = ((0, 1), (28, 0))
        return closure([a, x], mul, ((1, 0), (0, 1))), mul

    G = {n: [(f"Z{n}", cyc(n))] for n in range(16, 29)}
    G[21].append(("Z7:Z3", affine(7, [2])))
    G[25].append(("Z5xZ5", prod(5, 5)))
    G[26].append(("D13", affine(13, [12])))
    G[27] += [("Z9xZ3", prod(9, 3)), ("Z3^3", z3cubed()), ("Heis3", heis()), ("Z9:Z3", affine(9, [4]))]
    G[28] += [("Z14xZ2", prod(14, 2)), ("D14", affine(14, [13])), ("Dic7", dic7())]
    return G


def part4():
    print("4. The groups")
    mine = my_groups()
    theirs = {}
    all_ok = True
    for order in sorted(search.GROUPS):
        tinv = {}
        for name, make in search.GROUPS[order]:
            els, mul = make()
            t = table_of(els, mul)
            ok = len(els) == order and axioms(t)
            check(ok, f"search.py group {name} fails the group axioms")
            tinv[name] = group_invariant(t)
            theirs[order, name] = (els, mul)
        minv = {}
        for name, (els, mul) in mine[order]:
            t = table_of(els, mul)
            check(len(els) == order and axioms(t), f"my group {name} fails the group axioms")
            minv[name] = group_invariant(t)
        same = tinv == minv
        distinct = len(set(tinv.values())) == len(tinv)
        check(same and distinct, f"order {order}: invariants differ or repeat: {tinv} / {minv}")
        all_ok &= same and distinct
        if order in (21, 25, 26, 27, 28):
            for name in tinv:
                ab, cen, orders = tinv[name]
                print(f"   order {order} {name}: abelian {ab}, centre {cen}, element orders {dict(orders)}")
    counts = {o: len(search.GROUPS[o]) for o in (21, 25, 26, 27, 28)}
    check(counts == {21: 2, 25: 2, 26: 2, 27: 5, 28: 4}, f"numbers of groups {counts}")
    print(f"   all {sum(len(v) for v in search.GROUPS.values())} groups of search.py satisfy all group axioms (every triple), "
          f"have the same invariants as the groups built here, and differ pairwise within an order: {all_ok}")
    print(f"   groups listed for orders 21, 25, 26, 27, 28: {counts} (the numbers of groups of these orders are 2, 2, 2, 5, 4)")
    return mine


# ---------------------------------------------------------------- part 5

def run(exe, arg, text):
    t = time.time()
    r = subprocess.run([str(exe), arg], input=text, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"{exe} {arg}: exit {r.returncode}: {r.stderr}")
    lines = r.stdout.split("\n")
    passes = [int(l.split()[1]) for l in lines if l.startswith("PASS")]
    summ = next(l for l in lines if l.startswith("SUMMARY")).split()
    assert int(summ[3]) == len(passes)
    return int(summ[2]), passes, time.time() - t


def part5(mine, C):
    print("5. The screen")
    own = OUT / "regular_induced_six_lower_audit_fable_own"
    folder = OUT / "cayley_folder_copy"
    total_sets = 0
    planted_v01 = planted_sum = 0
    gC = to_nx(C)
    for order in range(16, 29):
        for (name, (els, mul)), (tname, tmake) in zip(mine[order], search.GROUPS[order]):
            assert name == tname
            t = table_of(els, mul)
            text = f"{order}\n" + "\n".join(" ".join(map(str, r)) for r in t) + "\n"
            k, p_full, s_full = run(own, "full", text)
            k2, p_v0, s_v0 = run(own, "v0", text)
            tels, tmul = tmake()
            classes, table = search.class_table(tels, tmul)
            ftext = f"{order} {len(classes)}\n" + "\n".join(" ".join(map(str, r)) for r in table) + "\n"
            k3, p_folder, s_folder = run(folder, "6", ftext)
            inv_count = sum(1 for g in range(order) if t[g][g] == next(i for i in range(order) if t[i][i] == i) and True) - 1
            kk = (order - 1 + inv_count) // 2
            check(k == k2 == k3 == kk, f"{name}: numbers of inverse classes {k}, {k2}, {k3}, formula {kk}")
            check(p_full == p_v0, f"{name}: vertex-0 reduction changes the result")
            check(len(p_full) == len(p_folder), f"{name}: my count {len(p_full)}, cayley.c {len(p_folder)}")
            total_sets += 2 ** k
            line = (f"   order {order} {name}: {k} inverse classes, {2 ** k} connection sets; in R_6: mine, every 6-set: "
                    f"{len(p_full)} ({s_full:.1f} s); mine, through vertex 0: {len(p_v0)}; folder's cayley.c: "
                    f"{len(p_folder)} ({s_folder:.1f} s)")
            if p_full:
                # the passing graphs of both programs, up to isomorphism, with the definition in Python
                e = next(i for i in range(order) if t[i][i] == i)
                inv = [next(b for b in range(order) if t[a][b] == e) for a in range(order)]
                cl, c = {}, 0
                for a in range(order):
                    if a != e and a not in cl:
                        cl[a] = cl[inv[a]] = c
                        c += 1
                my_graphs = [[[int(i != j and (m >> cl[t[inv[i]][j]]) & 1) for j in range(order)] for i in range(order)]
                             for m in p_full]
                their_graphs = [search.from_graph6(search.cayley_graph6(table, m)) for m in p_folder]
                for a in my_graphs + their_graphs:
                    rows = [sum(a[i][j] << j for j in range(order)) for i in range(order)]
                    check(verify.check_r6(order, rows) is None and my_r6(a), f"{name}: a passing graph has a regular 6-set")
                mi = Counter(invariant(a) for a in my_graphs)
                ti = Counter(invariant(a) for a in their_graphs)
                check(mi == ti, f"{name}: passing graphs differ by invariant")
                ng = [to_nx(a) for a in my_graphs]
                match = all(any(nx.is_isomorphic(to_nx(b), g) for g in ng) for b in their_graphs)
                check(match, f"{name}: a passing graph of cayley.c is isomorphic to none of mine")
                nc = sum(is_c5c5(a) for a in my_graphs) if order == 25 else 0
                line += f"; passing graphs agree up to isomorphism: {match}"
                if order == 25 and name == "Z5xZ5":
                    g125 = search.from_graph6(search.cayley_graph6(table, 125))
                    line += f"; C_5[C_5] among mine: {nc}; folder's mask 125 is C_5[C_5]: {125 in p_folder and is_c5c5(g125)}"
                    check(125 in p_folder and is_c5c5(g125), "mask 125")
            print(line, flush=True)
            if order in (17, 20, 21, 25):
                _, p_bad, _ = run(own, "v0123", text)
                planted_v01 += len(p_bad) != len(p_full)
                _, pf_full, _ = run(own, "ffull", text)
                _, pf_v0, _ = run(own, "fv0", text)
                _, ps_full, _ = run(own, "sfull", text)
                _, ps_v0, _ = run(own, "sv0", text)
                planted_sum += (pf_full != pf_v0) + (ps_full != ps_v0)
                print(f"      planted: 6-sets through vertices 0, 1, 2, 3 only: {len(p_bad)} pass (right: {len(p_full)}); "
                      f"graph with vertex 0 joined to all: every 6-set {len(pf_full)} pass, through vertex 0 only "
                      f"{len(pf_v0)}; graph 'g h in S': {len(ps_full)} and {len(ps_v0)}")
    print(f"   connection sets in all: {total_sets}")
    check(planted_v01 > 0, "planted v0123 variant was never wrong")
    check(planted_sum > 0, "planted non-transitive graphs: the vertex-0 reduction was never wrong")
    # mode g of the folder's program on the orders where it can matter
    for order, name in [(17, "Z17"), (21, "Z21"), (21, "Z7:Z3")]:
        tmake = dict(search.GROUPS[order])[name]
        tels, tmul = tmake()
        classes, table = search.class_table(tels, tmul)
        ftext = f"{order} {len(classes)}\n" + "\n".join(" ".join(map(str, r)) for r in table) + "\n"
        _, pg, s = run(folder, "g", ftext)
        print(f"   folder's cayley.c, mode g (6 or more vertices), {name}: {len(pg)} pass ({s:.1f} s)")


def my_r6(adj):
    n = len(adj)
    rows = [sum(adj[i][j] << j for j in range(n)) for i in range(n)]
    for S in itertools.combinations(range(n), 6):
        m = sum(1 << v for v in S)
        if len({bin(rows[v] & m).count("1") for v in S}) == 1:
            return False
    return True


if __name__ == "__main__":
    C = part1()
    for f in (lambda: part2(C), lambda: part3(C)):
        t = time.time()
        f()
        print(f"   [{time.time() - t:.1f} s]")
    t = time.time()
    mine = part4()
    print(f"   [{time.time() - t:.1f} s]")
    t = time.time()
    part5(mine, C)
    print(f"   [{time.time() - t:.1f} s]")
    print(f"total {time.time() - T0:.1f} s")
    if FAILS:
        print(f"AUDIT PROGRAM: {len(FAILS)} FAILURES")
        sys.exit(1)
    print("AUDIT PROGRAM: all checks passed")
