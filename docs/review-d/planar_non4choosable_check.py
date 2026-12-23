"""Review by account D: separate checks for planar_non4choosable_small, the "any lists" step.

Shares no code with problems/planar_non4choosable_small. Subcommands:

  exact    compare docs/review-d/planar_ns_check.c (count mode) with an exact expansion of the
           graph polynomial on every small pair (needs plantri and the compiled checker)
  compare  compare the uncertified pairs of my rerun with gadget_search/ns_uncertified.txt
  pairs    decide every uncertified pair exactly, with no SAT solver (see below)
  cnf      write one CNF per uncertified pair for a proof-logged SAT run (a second method)
  graph63  re-check the recorded 63-vertex graph and its lists, with near misses

How `pairs` decides a disk Q (lists of size f = 3 on the boundary, 4 inside).
Hubs: the vertices with more neighbours than colours. In all 19 disks every other vertex has
exactly f(v) neighbours, and Q minus the hubs is a union of triangles. Colour the hubs first by
phi. A triangle vertex u with h(u) hub neighbours keeps at least f(u) - h(u) = 2 colours. A
triangle whose three lists have at least 2 colours each has no colouring only if the three lists
are one and the same 2-set (if one list has 3 colours colour it last; if two 2-lists differ start
with a colour of one that is not in the other). So the triangle is blocked by phi exactly when
L(u) = S + phi(hub neighbours of u) for one 2-set S, phi being injective on those neighbours.
Lemma, proved in RESULT.md and re-checked here by brute force (`lemma`): for the two shapes that
occur, hub sets ({x}, {y}, {x,y}) and ({x,y}, {x,w}, {y,w}), fixed lists are blocked by at most
one pattern of values on the hubs involved. Hence Q has a bad list assignment if and only if
there are hub lists and one pattern per triangle such that every proper colouring phi of the hubs
from their lists agrees with the pattern of some triangle. Colours are interchangeable, so hub
lists only matter up to renaming: a system is given by how many colours lie in exactly the lists
of each non-empty set of hubs. All systems are enumerated; for each, a search picks an uncovered
phi and tries each unused triangle with the one pattern that would block it.
"""

from __future__ import annotations

import argparse
import itertools
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
THEIRS = REPO / "problems" / "planar_non4choosable_small" / "gadget_search" / "ns_uncertified.txt"


# ------------------------------------------------------------------ reading
def parse_pair(line: str):
    """(n, edges, boundary) of a disk from an UNCERTIFIED line."""
    edges = [tuple(int(x) for x in e.split("-")) for e in line.split("edges=")[1].split(" ")[0].strip(",").split(",")]
    boundary = sorted(int(x) for x in line.split("boundary=")[1].strip().strip(",").split(","))
    n = 1 + max(max(e) for e in edges)
    return n, sorted(edges), boundary


def read_pairs(path: Path):
    return [parse_pair(line) for line in path.read_text().splitlines() if line.startswith("UNCERTIFIED")]


def read_planar_code(data: bytes):
    """Rotation systems (lists of neighbour lists, 0-based) from plantri's planar code."""
    assert data[:15] == b">>planar_code<<", "not planar code"
    pos, graphs = 15, []
    while pos < len(data):
        n = data[pos]
        pos += 1
        rot = []
        for _ in range(n):
            nb = []
            while data[pos] != 0:
                nb.append(data[pos] - 1)
                pos += 1
            pos += 1
            rot.append(nb)
        graphs.append(rot)
    return graphs


def planar_code_from_faces(n: int, faces) -> bytes:
    """Planar code of a sphere triangulation given by its triangles (any orientation)."""
    faces = [tuple(f) for f in faces]
    by_edge: dict = {}
    for i, f in enumerate(faces):
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            by_edge.setdefault(frozenset((a, b)), []).append(i)
    assert all(len(v) == 2 for v in by_edge.values()), "an edge is not in exactly two triangles"
    oriented: dict = {0: faces[0]}
    todo = [0]
    while todo:
        i = todo.pop()
        f = oriented[i]
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            j = next(k for k in by_edge[frozenset((a, b))] if k != i)
            if j in oriented:
                continue
            g = faces[j]
            c = next(v for v in g if v not in (a, b))
            oriented[j] = (b, a, c)  # the neighbour runs along the edge the other way
            todo.append(j)
    assert len(oriented) == len(faces)
    nxt = [dict() for _ in range(n)]
    for f in oriented.values():
        for v, a, b in ((f[0], f[1], f[2]), (f[1], f[2], f[0]), (f[2], f[0], f[1])):
            assert a not in nxt[v]
            nxt[v][a] = b
    out = bytearray(b">>planar_code<<")
    out.append(n)
    for v in range(n):
        start = min(nxt[v])
        cyc, a = [start], nxt[v][start]
        while a != start:
            cyc.append(a)
            a = nxt[v][a]
        assert len(cyc) == len(nxt[v]), "the triangles at a vertex do not form one cycle"
        out.extend(x + 1 for x in cyc)
        out.append(0)
    return bytes(out)


def mirzakhani_block():
    """The 17-vertex block (boundary 0..11) and, as vertex 17, the apex. Returns (disk, faces)."""
    edges = {(i, (i + 1) % 12) for i in range(12)}
    faces = [(17, i, (i + 1) % 12) for i in range(12)]
    corners = [0, 3, 6, 9]
    for k, c in enumerate(corners):
        d = corners[(k + 1) % 4]
        edges.add((c, d))
        edges.add((12, c))
        faces.append((12, c, d))
        hub = 13 + k
        quad = [c, c + 1, c + 2, d]
        for q in quad:
            edges.add((hub, q))
        faces += [(hub, quad[0], quad[1]), (hub, quad[1], quad[2]), (hub, quad[2], quad[3]), (hub, quad[3], quad[0])]
    edges = sorted(tuple(sorted(e)) for e in edges)
    return (17, edges, list(range(12))), faces


# ------------------------------------------------------------------ exact expansion
def exact_counts(rot, z):
    """Numbers of monomials of P_Q with a nonzero coefficient, by kind of lowering (3; 2,1; 1,1,1)."""
    big = len(rot)
    loc = {v: i for i, v in enumerate(v for v in range(big) if v != z)}
    n = big - 1
    cap = [0] * n
    for v in range(big):
        if v != z:
            cap[loc[v]] = 2 if z in rot[v] else 3
    edges = sorted({(min(loc[u], loc[v]), max(loc[u], loc[v])) for u in range(big) for v in rot[u] if z not in (u, v)})
    assert len(edges) == sum(cap) - 3
    poly = {(0,) * n: 1}
    for u, v in edges:
        new: dict = {}
        for mon, c in poly.items():
            for w, s in ((u, 1), (v, -1)):
                if mon[w] < cap[w]:
                    m = mon[:w] + (mon[w] + 1,) + mon[w + 1:]
                    new[m] = new.get(m, 0) + s * c
        poly = {m: c for m, c in new.items() if c}
    counts = {(3,): 0, (1, 2): 0, (1, 1, 1): 0}
    for mon in poly:
        counts[tuple(sorted(cap[i] - mon[i] for i in range(n) if cap[i] != mon[i]))] += 1
    return counts[(3,)], counts[(1, 2)], counts[(1, 1, 1)]


def cmd_exact(args) -> int:
    total = 0
    for mode, sizes in (("m4", range(6, args.max_n + 1)), ("deg3", range(5, args.max_n + 1))):
        for big in sizes:
            opts = ["-m4"] if mode == "m4" else []
            data = subprocess.run([args.plantri, *opts, str(big)], capture_output=True, check=True).stdout
            out = subprocess.run([args.checker, mode, "count"], input=data, capture_output=True, check=True).stdout.decode()
            mine = {}
            for line in out.splitlines():
                if line.startswith("COUNT"):
                    parts = dict(p.split("=") for p in line.split()[1:])
                    mine[(int(parts["graph"]), int(parts["z"]))] = tuple(int(x) for x in parts["monomials"].split(","))
            graphs = read_planar_code(data)
            pairs = 0
            for g, rot in enumerate(graphs, 1):
                degs = [len(nb) for nb in rot]
                for z in range(big):
                    if mode == "deg3" and not (degs[z] == 3 and sum(1 for d in degs if d < 4) == 1):
                        continue
                    want = exact_counts(rot, z)
                    assert mine.get((g, z)) == want, f"{mode} N={big} graph {g} z={z}: exact {want}, C program {mine.get((g, z))}"
                    pairs += 1
            assert pairs == len(mine), f"{mode} N={big}: {pairs} pairs here, {len(mine)} in the C program"
            total += pairs
            print(f"exact: {mode} N={big}: {len(graphs)} graphs, {pairs} pairs, counts of nonzero coefficients agree")
    print(f"exact: ok, {total} pairs")
    return 0


# ------------------------------------------------------------------ comparing the two lists
def canonical_disk(pair):
    """A label-independent form of (disk, boundary): smallest edge list over all relabellings that
    extend a walk round... kept simple: refine by degrees, then try all orders within classes."""
    n, edges, boundary = pair
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    bset = set(boundary)
    colour = [(v in bset, len(adj[v])) for v in range(n)]
    for _ in range(n):  # colour refinement
        new = [(colour[v], tuple(sorted(colour[u] for u in adj[v]))) for v in range(n)]
        ids = {c: i for i, c in enumerate(sorted(set(new)))}
        new = [ids[c] for c in new]
        if len(set(new)) == len(set(colour)):
            colour = new
            break
        colour = new
    classes: dict = {}
    for v in range(n):
        classes.setdefault(colour[v], []).append(v)
    groups = [classes[c] for c in sorted(classes)]
    best = None
    for perms in itertools.product(*[itertools.permutations(g) for g in groups]):
        order = [v for p in perms for v in p]
        pos = {v: i for i, v in enumerate(order)}
        key = tuple(sorted((min(pos[a], pos[b]), max(pos[a], pos[b])) for a, b in edges))
        if best is None or key < best:
            best = key
    return n, tuple(len(g) for g in groups), tuple(sorted(colour[v] for v in boundary)), best


def cmd_compare(args) -> int:
    mine = [p for f in sorted(Path(args.mine).glob("*.unc")) for p in read_pairs(f)]
    theirs = read_pairs(THEIRS)
    a = sorted(canonical_disk(p) for p in mine)
    b = sorted(canonical_disk(p) for p in theirs)
    print(f"compare: my rerun left {len(mine)} pairs uncertified, the record lists {len(theirs)}")
    print(f"compare: distinct disks up to isomorphism: {len(set(a))} and {len(set(b))}")
    assert a == b, "the two lists differ as multisets of disks up to isomorphism"
    print("compare: ok, the same disks with the same multiplicities")
    return 0


# ------------------------------------------------------------------ the exact decision
def hub_structure(pair, sizes=None):
    """Hubs, hub edges and the components of Q minus the hubs, with every assumption asserted."""
    n, edges, boundary = pair
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    if sizes is None:
        sizes = [3 if v in set(boundary) else 4 for v in range(n)]
    hubs = [v for v in range(n) if len(adj[v]) > sizes[v]]
    hubset = set(hubs)
    assert all(len(adj[v]) == sizes[v] for v in range(n) if v not in hubset), "a vertex with spare colours"
    hub_edges = [(i, j) for i, a in enumerate(hubs) for j, b in enumerate(hubs) if i < j and b in adj[a]]
    seen, comps = set(), []
    for s in range(n):
        if s in hubset or s in seen:
            continue
        comp, todo = [], [s]
        seen.add(s)
        while todo:
            u = todo.pop()
            comp.append(u)
            for w in adj[u] - hubset:
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
        nbrs = [tuple(sorted(hubs.index(h) for h in adj[u] & hubset)) for u in comp]
        if len(comp) == 1:
            comps.append(("single", comp, nbrs))
            continue
        assert len(comp) == 3 and all(len(adj[u] & set(comp)) == 2 for u in comp), "a component that is not a triangle"
        shape = sorted(nbrs, key=lambda t: (len(t), t))
        union = sorted(set().union(*map(set, nbrs)))
        side = len(union) == 2 and shape == [(union[0],), (union[1],), tuple(union)]
        centre = len(union) == 3 and shape == [(union[0], union[1]), (union[0], union[2]), (union[1], union[2])]
        assert side or centre, f"a triangle of a shape the lemma does not cover: {shape}"
        comps.append(("triangle", comp, nbrs))
    return {"n": n, "edges": edges, "sizes": sizes, "hubs": hubs, "hub_edges": hub_edges, "comps": comps}


def hub_list_systems(hub_sizes):
    """Every system of hub lists up to renaming colours: for each non-empty set A of hubs, the
    number of colours that lie in the lists of exactly the hubs of A."""
    h = len(hub_sizes)
    types = list(range(1, 1 << h))

    def rec(i, left, chosen):
        if i == len(types):
            if not any(left):
                yield list(chosen)
            return
        mask = types[i]
        members = [x for x in range(h) if mask >> x & 1]
        for m in range(min(left[x] for x in members) + 1):
            for x in members:
                left[x] -= m
            chosen.append(m)
            yield from rec(i + 1, left, chosen)
            chosen.pop()
            for x in members:
                left[x] += m

    for mult in rec(0, list(hub_sizes), []):
        lists, colour = [set() for _ in range(h)], 0
        for mask, m in zip(types, mult):
            for _ in range(m):
                for x in range(h):
                    if mask >> x & 1:
                        lists[x].add(colour)
                colour += 1
        yield lists


def pattern(comp, phi):
    """The one pattern with which this component could block phi, or None if it cannot."""
    kind, _, nbrs = comp
    involved = sorted(set().union(*map(set, nbrs)))
    if kind == "single":
        vals = [phi[x] for x in nbrs[0]]
        return frozenset(vals) if len(set(vals)) == len(vals) else None
    for t in nbrs:  # each vertex must lose one colour per hub neighbour
        if len({phi[x] for x in t}) < len(t):
            return None
    return tuple((x, phi[x]) for x in involved)


def cover(phis, comps):
    if not phis:
        return []
    phi = phis[0]
    for i, comp in enumerate(comps):
        key = pattern(comp, phi)
        if key is None:
            continue
        rest = [p for p in phis if pattern(comp, p) != key]
        sub = cover(rest, comps[:i] + comps[i + 1:])
        if sub is not None:
            return [(comp, key)] + sub
    return None


def decide(st):
    """None if Q is colourable from every list assignment, else (hub lists, blocked patterns)."""
    hub_sizes = [st["sizes"][v] for v in st["hubs"]]
    systems = 0
    for lists in hub_list_systems(hub_sizes):
        systems += 1
        phis = [phi for phi in itertools.product(*[sorted(l) for l in lists])
                if all(phi[a] != phi[b] for a, b in st["hub_edges"])]
        found = cover(phis, st["comps"])
        if found is not None:
            return lists, found, systems
    st["systems"] = systems
    return None


def witness_lists(st, lists, found):
    """A full list assignment from a positive answer of decide()."""
    fresh = itertools.count(1000)
    full = {v: set(lists[i]) for i, v in enumerate(st["hubs"])}
    used = {id(comp): key for comp, key in found}
    for comp in st["comps"]:
        kind, verts, nbrs = comp
        key = used.get(id(comp))
        if kind == "single":
            full[verts[0]] = set(key) if key is not None else {next(fresh) for _ in range(st["sizes"][verts[0]])}
            continue
        if key is None:
            for u in verts:
                full[u] = {next(fresh) for _ in range(st["sizes"][u])}
            continue
        value = dict(key)
        s = {next(fresh), next(fresh)}
        for u, t in zip(verts, nbrs):
            full[u] = s | {value[x] for x in t}
    assert all(len(full[v]) == st["sizes"][v] for v in range(st["n"]))
    return full


def colourable(n, edges, lists) -> bool:
    """Plain backtracking, most constrained vertices first."""
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    order = sorted(range(n), key=lambda v: -len(adj[v]))
    col: dict = {}

    def rec(i):
        if i == n:
            return True
        v = order[i]
        for c in lists[v]:
            if all(col.get(u) != c for u in adj[v]):
                col[v] = c
                if rec(i + 1):
                    return True
                del col[v]
        return False

    return rec(0)


def lemma() -> None:
    """At most one blocked pattern for each triangle shape, by direct colouring of the triangle."""
    def blocked(lists, removed):
        la, lb, lc = (lists[i] - removed[i] for i in range(3))
        return not any(x != y and x != z and y != z for x in la for y in lb for z in lc)

    # side: a sees x, b sees y, c sees x and y; lists of sizes 3, 3, 4. Colours outside the lists
    # change nothing, and a blocked pattern has p in L(a), q in L(b), both in L(c), p != q.
    worst = 0
    lc = frozenset(range(4))
    for j in range(4):
        for inter in itertools.combinations(range(4), j):
            la = frozenset(inter) | frozenset(range(4, 4 + 3 - j))
            for lb in map(frozenset, itertools.combinations(range(10), 3)):
                count = sum(blocked((la, lb, lc), ({p}, {q}, {p, q})) for p in range(10) for q in range(10))
                worst = max(worst, count)
    assert worst == 1, worst
    # centre: a sees x, y; b sees x, w; c sees y, w; lists of size 4.
    worst = 0
    la = frozenset(range(4))
    for j in range(5):
        for inter in itertools.combinations(range(4), j):
            lb = frozenset(inter) | frozenset(range(4, 4 + 4 - j))
            for lc in map(frozenset, itertools.combinations(range(12), 4)):
                count = 0
                for p in la & lb:  # a blocked pattern leaves every list with exactly 2 colours
                    for q in la & lc:
                        for r in lb & lc:
                            count += blocked((la, lb, lc), ({p, q}, {p, r}, {q, r}))
                worst = max(worst, count)
    assert worst == 1, worst
    # the pruning used for the centre shape: a pattern that leaves some list with 3 colours never blocks
    for sizes in ((3, 2, 2), (2, 3, 2), (2, 2, 3)):
        for ls in itertools.product(*[map(frozenset, itertools.combinations(range(6), s)) for s in sizes]):
            assert not blocked(ls, (set(), set(), set()))
    print("lemma: each triangle shape is blocked by at most one pattern (brute force over lists)")


def controls() -> None:
    # K_{2,4} with 2 colours everywhere is not 2-choosable, K_{2,3} is: the single-vertex rule
    for leaves, expect_bad in ((4, True), (3, False)):
        n = 2 + leaves
        edges = [(h, 2 + i) for h in (0, 1) for i in range(leaves)]
        st = hub_structure((n, edges, []), sizes=[2] * n)
        res = decide(st)
        assert (res is not None) == expect_bad, f"K_(2,{leaves})"
        if res:
            assert not colourable(n, edges, witness_lists(st, res[0], res[1]))
    print("controls: K_{2,4} has a bad 2-list assignment (found, and it has no colouring); K_{2,3} has none")
    # Mirzakhani's block is a forcing disk, so the search must find a bad assignment
    disk, _ = mirzakhani_block()
    st = hub_structure(disk)
    res = decide(st)
    assert res is not None, "Mirzakhani's block was declared colourable from every list assignment"
    full = witness_lists(st, res[0], res[1])
    assert not colourable(disk[0], disk[1], full), "the bad assignment found for Mirzakhani's block has a colouring"
    print(f"controls: Mirzakhani's block: a bad list assignment found ({len(st['hubs'])} hubs, hub lists "
          f"{[sorted(l) for l in res[0]]}); plain backtracking confirms it has no colouring")
    # near misses: a real bad assignment with one colour changed must be colourable again
    changed = 0
    for v in range(disk[0]):
        for c in sorted(full[v]):
            trial = {u: set(s) for u, s in full.items()}
            trial[v] = (trial[v] - {c}) | {5000}
            assert colourable(disk[0], disk[1], trial), "a changed list is still bad: the lists found are not tight"
            changed += 1
    print(f"controls: each of the {changed} single-colour changes to that assignment makes the block colourable")


def cmd_pairs(args) -> int:
    lemma()
    controls()
    pairs = read_pairs(Path(args.file) if args.file else THEIRS)
    assert len(pairs) == args.expect, f"{len(pairs)} pairs, expected {args.expect}"
    for i, pair in enumerate(pairs):
        st = hub_structure(pair)
        res = decide(st)
        assert res is None, f"pair {i}: a bad list assignment exists: {res}"
        kinds = [k for k, _, _ in st["comps"]]
        print(f"pairs: {i:2d}: {pair[0]} vertices, boundary {len(pair[2])}, {len(st['hubs'])} hubs, "
              f"{kinds.count('triangle')} triangles, {kinds.count('single')} single vertices, "
              f"{st['systems']} hub list systems: colourable from every list assignment")
    # near miss: with one colour fewer at one hub, the same search must be able to say "bad"
    flipped = 0
    for pair in pairs:
        base = hub_structure(pair)
        for hub in base["hubs"]:
            sizes = list(base["sizes"])
            sizes[hub] -= 1
            st = hub_structure(pair, sizes=sizes)
            res = decide(st)
            if res is not None:
                assert not colourable(pair[0], pair[1], witness_lists(st, res[0], res[1]))
                flipped += 1
    print(f"pairs: near misses (one hub with one colour fewer): {flipped} become bad, each bad assignment "
          "confirmed by backtracking")
    assert flipped > 0
    print("pairs: ok")
    return 0


# ------------------------------------------------------------------ the recorded 63-vertex graph
def list_colouring(n, adj, lists):
    """A proper list colouring or None: smallest remaining list first, with forward checking."""
    dom = [set(l) for l in lists]
    col: dict = {}

    def rec():
        if len(col) == n:
            return True
        v = min((u for u in range(n) if u not in col), key=lambda u: len(dom[u]))
        for c in sorted(dom[v]):
            touched = [u for u in adj[v] if u not in col and c in dom[u]]
            if any(len(dom[u]) == 1 for u in touched):
                continue
            for u in touched:
                dom[u].discard(c)
            col[v] = c
            if rec():
                return True
            del col[v]
            for u in touched:
                dom[u].add(c)
        return False

    return dict(col) if rec() else None


def check_graph63(path: Path) -> str | None:
    """None if the file holds a sphere triangulation with 4-lists and no list colouring."""
    import json

    try:
        data = json.loads(path.read_text(), parse_float=lambda x: (_ for _ in ()).throw(ValueError("float")))
        n, lists, faces = data["n"], data["lists"], data["faces"]
        if type(n) is not int or len(lists) != n:
            return "n and the lists do not match"
        for l in lists:
            if len(l) != 4 or len(set(l)) != 4 or any(type(c) is not int for c in l):
                return f"{l} is not a list of 4 distinct integers"
        edges = set()
        for f in faces:
            if len(f) != 3 or len(set(f)) != 3 or any(type(v) is not int or not 0 <= v < n for v in f):
                return f"{f} is not a triangle on the vertex set"
            edges |= {frozenset((f[0], f[1])), frozenset((f[1], f[2])), frozenset((f[0], f[2]))}
        if n - len(edges) + len(faces) != 2:
            return "V - E + F is not 2"
        planar_code_from_faces(n, faces)  # each edge in two triangles, one cycle of triangles per vertex
    except (KeyError, TypeError, ValueError, AssertionError, StopIteration) as exc:
        return f"not a sphere triangulation with lists: {exc!r}"
    try:
        return _blocks_uncolourable(data, n, lists, edges)
    except (KeyError, TypeError, ValueError) as exc:
        return f"unreadable blocks: {exc!r}"


def _blocks_uncolourable(data, n, lists, edges) -> str | None:
    adj = [set() for _ in range(n)]
    for e in edges:
        a, b = tuple(e)
        adj[a].add(b)
        adj[b].add(a)
    seen, todo = {0}, [0]
    while todo:
        for u in adj[todo.pop()] - seen:
            seen.add(u)
            todo.append(u)
    if len(seen) != n:
        return "not connected"
    # For each colour c of the apex, the recorded block (a set of vertices; any set would do) must
    # have no colouring once the apex's neighbours lose c. That shows the whole graph has none.
    apex = data["apex"]
    for c in lists[apex]:
        block = data["scenario_blocks"][str(c)]
        if len(set(block)) != len(block) or any(type(v) is not int or not 0 <= v < n or v == apex for v in block):
            return f"the block for apex colour {c} is not a set of non-apex vertices"
        idx = {v: i for i, v in enumerate(block)}
        sub_adj = [{idx[u] for u in adj[v] if u in idx} for v in block]
        sub_lists = [[x for x in lists[v] if not (x == c and apex in adj[v])] for v in block]
        found = list_colouring(len(block), sub_adj, sub_lists)
        if found is not None:
            assert all(found[i] in sub_lists[i] and all(found[i] != found[j] for j in sub_adj[i]) for i in range(len(block)))
            return f"with the apex coloured {c}, its block has a proper colouring"
    return None


def cmd_graph63(args) -> int:
    folder = REPO / "problems" / "planar_non4choosable_small"
    if args.file:
        err = check_graph63(Path(args.file))
        print("FAIL: " + err if err else "OK")
        return 1 if err else 0
    err = check_graph63(folder / "result.json")
    assert err is None, err
    print("graph63: result.json is a sphere triangulation on 63 vertices with 4-lists and no list colouring "
          "(for each apex colour the recorded block has none)")
    import json
    data = json.loads((folder / "result.json").read_text())
    flips = 0
    for v in range(1, data["n"]):  # near misses: a colour no list uses, put in place of one colour
        trial = json.loads(json.dumps(data))
        trial["lists"][v][0] = 99
        tmp = Path(args.tmp) / "near_miss.json"
        tmp.write_text(json.dumps(trial))
        flips += (check_graph63(tmp) or "").endswith("its block has a proper colouring")
    print(f"graph63: replacing the first colour of one list by a new colour is rejected (a block becomes "
          f"colourable) for {flips} of {data['n'] - 1} non-apex vertices")
    assert flips > 0
    # The repository's controls. One bad control only reverses the orientation of a stored face; this
    # checker orients the triangles itself, so for it that file is still the same triangulation.
    differ = []
    for kind, want in (("good", True), ("bad", False)):
        for f in sorted((folder / "controls" / "verify" / kind).iterdir()):
            if (check_graph63(f) is None) != want:
                differ.append(f.name)
    assert differ == ["face_flipped.json"], differ
    print("graph63: this checker accepts the repository's good controls and rejects its bad ones, except "
          "face_flipped.json (same set of triangles, one stored the other way round), which it accepts")
    return 0


# ------------------------------------------------------------------ CNF for a proof-logged run
def cmd_cnf(args) -> int:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    pairs = read_pairs(Path(args.file) if args.file else THEIRS)
    disk, _ = mirzakhani_block()
    for name, pair in [(f"pair{i:02d}", p) for i, p in enumerate(pairs)] + [("control_mirzakhani", disk)]:
        st = hub_structure(pair)
        hub_sizes = [st["sizes"][v] for v in st["hubs"]]
        h, k = len(hub_sizes), sum(hub_sizes)
        ids: dict = {}

        def var(*key):
            return ids.setdefault(key, len(ids) + 1)

        clauses = []
        for x in range(h):  # exactly hub_sizes[x] colours in the list of hub x
            lits = [var("L", x, c) for c in range(k)]
            for sub in itertools.combinations(lits, hub_sizes[x] + 1):
                clauses.append([-v for v in sub])
            for sub in itertools.combinations(lits, k - hub_sizes[x] + 1):
                clauses.append(list(sub))
        for t, comp in enumerate(st["comps"]):
            if comp[0] == "single":  # its list: at most f colours among the hub colours
                lits = [var("S", t, c) for c in range(k)]
                for sub in itertools.combinations(lits, st["sizes"][comp[1][0]] + 1):
                    clauses.append([-v for v in sub])
                continue
            for x in sorted(set().union(*map(set, comp[2]))):  # one value per hub in the pattern
                lits = [var("P", t, x, c) for c in range(k)]
                clauses.append(lits)
                clauses += [[-a, -b] for a, b in itertools.combinations(lits, 2)]
        for phi in itertools.product(range(k), repeat=h):
            if any(phi[a] == phi[b] for a, b in st["hub_edges"]):
                continue
            clause = [-var("L", x, phi[x]) for x in range(h)]
            for t, comp in enumerate(st["comps"]):
                key = pattern(comp, phi)
                if key is None:
                    continue
                if ("M", t, key) not in ids:
                    m = var("M", t, key)
                    if comp[0] == "single":
                        clauses += [[-m, var("S", t, c)] for c in key]
                    else:
                        clauses += [[-m, var("P", t, x, c)] for x, c in key]
                clause.append(var("M", t, key))
            clauses.append(clause)
        with open(out / f"{name}.cnf", "w") as f:
            f.write(f"p cnf {len(ids)} {len(clauses)}\n")
            for cl in clauses:
                f.write(" ".join(map(str, cl)) + " 0\n")
        print(f"cnf: {name}: {h} hubs, {k} colours, {len(ids)} variables, {len(clauses)} clauses")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("exact")
    p.add_argument("--plantri", required=True)
    p.add_argument("--checker", required=True)
    p.add_argument("--max-n", type=int, default=10)
    p = sub.add_parser("compare")
    p.add_argument("--mine", required=True, help="folder with the *.unc files of my rerun")
    p = sub.add_parser("pairs")
    p.add_argument("--file")
    p.add_argument("--expect", type=int, default=19)
    p = sub.add_parser("cnf")
    p.add_argument("--file")
    p.add_argument("--out", required=True)
    p = sub.add_parser("graph63")
    p.add_argument("--file")
    p.add_argument("--tmp", default="/tmp")
    p = sub.add_parser("mirzakhani-code")
    p.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.cmd == "exact":
        return cmd_exact(args)
    if args.cmd == "compare":
        return cmd_compare(args)
    if args.cmd == "pairs":
        return cmd_pairs(args)
    if args.cmd == "cnf":
        return cmd_cnf(args)
    if args.cmd == "graph63":
        return cmd_graph63(args)
    _, faces = mirzakhani_block()
    Path(args.out).write_bytes(planar_code_from_faces(18, faces))
    print(f"wrote the planar code of Mirzakhani's block plus apex (apex = vertex 17) to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
