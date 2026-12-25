#!/usr/bin/env python3
"""Review check for problems/isolation_packing_two_trees (account D; reviewer's own code).

Written from the definitions in STATEMENT.md and, for part 3, from the text of PROOF.md.
It imports nothing from problems/, and it never calls the author's programs.  Integers only,
standard library only.  The only files of the problem it reads are data: result.json (the
three lists of profiles and the example graphs) and PROOF.md (the tables printed in section 8).

Parts (each can be run alone: --part 1,2,3,4,5):

  1  Parameters from the definitions (all subsets), and the classes from their definitions:
     counts of the generated classes against counts found a second way.
  2  Theorems A, B, C on every graph of each class up to a bound (C program next to this file;
     its values are recomputed here from the definitions for the small orders), and on random
     members.
  3  Every lemma and displayed formula of PROOF.md that a small case reaches, with both sides
     computed from the definitions of PROOF.md section 2 by going through all vertex subsets:
     Lemma 0, the two tables by hand, Lemmas 1, 2, 3, Lemma 4 (shift), Lemma 6 and the
     decompositions of sections 5 and 6 (carried out on every small graph), the families of
     section 7, the numbers quoted in the proofs.
  4  The finite conditions (A0)-(A2), (B0)-(B3), (C0)-(C2) with the reviewer's own gluing code,
     the tables of section 8 entry by entry, and the induction claims themselves on small
     graphs: every rooted graph that the proofs say is covered by a profile is covered, with
     its tables found from the definitions.
  5  Other statements of RESULT.md and result.json: 3-trees, the connected outerplanar graphs with
     gamma = 2 rho, gamma <= iota + rho on small MOPs, and the 345-vertex MOP by a second method
     (exact flags, no promise states) that is itself compared with the definitions on small MOPs.

The runs reported in the review used larger bounds than the defaults; the C program can also be
called directly (see its header).

Exit status 0 only if every check passed.  A search that finds nothing is reported as
"no counterexample up to <bound>".
"""
import argparse
import itertools
import json
import os
import random
import re
import subprocess
import sys
import time
from math import comb, factorial

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROBLEM = os.path.join(ROOT, "problems", "isolation_packing_two_trees")
CSRC = os.path.join(HERE, "isolation_packing_two_trees_fable_brute.c")

FAILS = []
NOTES = []


def check(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL:", what)
    return cond


def say(*a):
    print(*a)
    sys.stdout.flush()


# ----------------------------------------------------------------------------------------
# Graphs: n, and a list adj of open neighbourhoods as bit masks.
# ----------------------------------------------------------------------------------------
def make_adj(n, edges):
    adj = [0] * n
    for u, v in edges:
        assert u != v and 0 <= u < n and 0 <= v < n
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def edges_of(adj):
    return [(u, v) for u in range(len(adj)) for v in range(u + 1, len(adj)) if adj[u] >> v & 1]


def bits(x):
    out = []
    while x:
        low = x & -x
        out.append(low.bit_length() - 1)
        x ^= low
    return out


def closed(adj):
    return [adj[v] | (1 << v) for v in range(len(adj))]


def nb_closed_of_set(cn, S):
    d = 0
    for v in bits(S):
        d |= cn[v]
    return d


def subsets_of_size(n, k):
    for comb_ in itertools.combinations(range(n), k):
        m = 0
        for v in comb_:
            m |= 1 << v
        yield m


def iota(adj):
    """least |S| such that every edge has an end in N[S]"""
    n = len(adj)
    cn = closed(adj)
    E = edges_of(adj)
    for k in range(n + 1):
        for S in subsets_of_size(n, k):
            ns = nb_closed_of_set(cn, S)
            if all((ns >> u & 1) or (ns >> v & 1) for u, v in E):
                return k
    raise AssertionError


def gamma(adj):
    """least |S| with N[S] = V"""
    n = len(adj)
    cn = closed(adj)
    full = (1 << n) - 1
    for k in range(n + 1):
        for S in subsets_of_size(n, k):
            if nb_closed_of_set(cn, S) == full:
                return k
    raise AssertionError


def rho(adj):
    """largest number of vertices with pairwise disjoint closed neighbourhoods"""
    n = len(adj)
    cn = closed(adj)
    best = 0
    for k in range(1, n + 1):
        found = False
        for comb_ in itertools.combinations(range(n), k):
            if all(cn[u] & cn[v] == 0 for u, v in itertools.combinations(comb_, 2)):
                found = True
                break
        if not found:
            break  # a subset of a packing is a packing
        best = k
    return best


def components(adj, allowed=None):
    n = len(adj)
    if allowed is None:
        allowed = (1 << n) - 1
    comps = []
    left = allowed
    while left:
        start = left & -left
        seen = start
        frontier = start
        while frontier:
            v = (frontier & -frontier).bit_length() - 1
            frontier &= frontier - 1
            new = adj[v] & allowed & ~seen
            seen |= new
            frontier |= new
        comps.append(seen)
        left &= ~seen
    return comps


def is_connected(adj):
    return len(adj) <= 1 or len(components(adj)) == 1


def is_chordal(adj):
    """no vertex set of size >= 4 induces a cycle"""
    n = len(adj)
    for S in range(1 << n):
        if bin(S).count("1") < 4:
            continue
        if all(bin(adj[v] & S).count("1") == 2 for v in bits(S)):
            if len(components(adj, S)) == 1:
                return False
    return True


def has_clique(adj, k):
    n = len(adj)
    return any(all(adj[u] >> v & 1 for u, v in itertools.combinations(c, 2)) for c in itertools.combinations(range(n), k))


def induced(adj, mask):
    """induced subgraph on the vertices of mask, relabelled in increasing order; returns (adj, old labels)"""
    old = bits(mask)
    new = {v: i for i, v in enumerate(old)}
    out = [0] * len(old)
    for v in old:
        for w in bits(adj[v] & mask):
            out[new[v]] |= 1 << new[w]
    return out, old


def polygon_order(adj):
    """For a triangulated polygon: the cyclic order, found as the cycle of the edges that lie in exactly one
    triangle; None if the graph is not a triangulated polygon (n >= 3)."""
    n = len(adj)
    E = edges_of(adj)
    if n < 3 or len(E) != 2 * n - 3 or not is_connected(adj):
        return None
    outer = [(u, v) for u, v in E if bin(adj[u] & adj[v]).count("1") == 1]
    inner = [(u, v) for u, v in E if bin(adj[u] & adj[v]).count("1") == 2]
    if len(outer) != n or len(outer) + len(inner) != len(E):
        return None
    oadj = make_adj(n, outer)
    if any(bin(x).count("1") != 2 for x in oadj) or not is_connected(oadj):
        return None
    order = [0]
    prev = -1
    while True:
        nxt = [w for w in bits(oadj[order[-1]]) if w != prev]
        prev = order[-1]
        w = nxt[0]
        if w == order[0]:
            break
        order.append(w)
        if len(order) > n:
            return None
    if len(order) != n:
        return None
    pos = {v: i for i, v in enumerate(order)}
    for (a, b), (c, d) in itertools.combinations(E, 2):
        pa, pb = sorted((pos[a], pos[b]))
        pc, pd = sorted((pos[c], pos[d]))
        if pa < pc < pb < pd or pc < pa < pd < pb:
            return None  # crossing
    return order


def noncrossing_in_order(adj, order):
    pos = {v: i for i, v in enumerate(order)}
    for (a, b), (c, d) in itertools.combinations(edges_of(adj), 2):
        pa, pb = sorted((pos[a], pos[b]))
        pc, pd = sorted((pos[c], pos[d]))
        if pa < pc < pb < pd or pc < pa < pd < pb:
            return False
    return True


def is_sun(adj):
    if len(adj) != 6:
        return False
    for tri in itertools.combinations(range(6), 3):
        rest = [v for v in range(6) if v not in tri]
        for perm in itertools.permutations(rest):
            sides = [(tri[0], tri[1]), (tri[1], tri[2]), (tri[0], tri[2])]
            E = set(sides)
            for (u, v), w in zip(sides, perm):
                E.add(tuple(sorted((u, w))))
                E.add(tuple(sorted((v, w))))
            if E == set(edges_of(adj)):
                return True
    return False


def is_c5(adj):
    return len(adj) == 5 and is_connected(adj) and all(bin(x).count("1") == 2 for x in adj)


# ----------------------------------------------------------------------------------------
# The C program
# ----------------------------------------------------------------------------------------
def build_c(workdir, naive_max=None):
    exe = os.path.join(workdir, "fable_brute" + ("" if naive_max is None else str(naive_max)))
    cmd = ["cc", "-O2", "-o", exe, CSRC]
    if naive_max is not None:
        cmd.insert(2, "-DNAIVE_MAX=%d" % naive_max)
    subprocess.run(cmd, check=True)
    return exe


def run_c(exe, *args):
    t0 = time.time()
    out = subprocess.run([exe] + [str(a) for a in args], check=True, capture_output=True, text=True).stdout
    return out.splitlines(), time.time() - t0


def parse_g(line):
    parts = line.split()
    n, io, ga, rh = (int(x) for x in parts[1:5])
    edges = [tuple(int(t) for t in e.split("-")) for e in parts[5:]]
    return n, edges, io, ga, rh


def fields(line):
    return {k: v for k, v in re.findall(r"([A-Za-z0-9_\-=>()<|,+]+?)[=:](-?\d+)", line)}


def c_params(exe, graphs):
    """iota, gamma, rho of a list of (n, edges) with the C program (naive for n <= NAIVE_MAX and fast, compared there)"""
    text = "".join("%d %s\n" % (n, " ".join("%d-%d" % e for e in edges)) for n, edges in graphs)
    out = subprocess.run([exe, "stdin"], input=text, check=True, capture_output=True, text=True).stdout.split("\n")
    res = []
    for line in out:
        if line.startswith("P "):
            _, n, io, ga, rh = line.split()
            res.append((int(io), int(ga), int(rh)))
    assert len(res) == len(graphs)
    return res


# ----------------------------------------------------------------------------------------
# Part 1: generators against counts found a second way
# ----------------------------------------------------------------------------------------
def triangulations(n):
    """all triangulations of the labelled n-gon 0..n-1, as frozensets of diagonals and sides"""
    def rec(i, j):  # triangulations of the polygon i, i+1, ..., j (edge ij included)
        if j - i < 2:
            return [frozenset()]
        out = []
        for k in range(i + 1, j):
            for left in rec(i, k):
                for right in rec(k, j):
                    out.append(left | right | {(i, k), (k, j)})
        return out
    sides = frozenset((i, i + 1) for i in range(n - 1)) | {(0, n - 1)}
    return [frozenset(tuple(sorted(e)) for e in t) | sides for t in rec(0, n - 1)]


def burnside_mop_count(n):
    """orbits of the dihedral group on the triangulations of the n-gon, by Burnside's lemma"""
    tris = triangulations(n)
    assert len(tris) == comb(2 * (n - 2), n - 2) // (n - 1)  # Catalan(n-2)
    fixed = 0
    for refl in (False, True):
        for s in range(n):
            def g(v):
                return ((-v if refl else v) + s) % n
            for t in tris:
                if frozenset(tuple(sorted((g(u), g(v)))) for u, v in t) == t:
                    fixed += 1
    assert fixed % (2 * n) == 0
    return fixed // (2 * n)


def part1(exe, args):
    say("== Part 1: the classes, counted two ways ==")
    # (a) triangulated polygons
    lines, _ = run_c(exe, "mop", args.py_mop_burnside)
    gen = {}
    for line in lines:
        if line.startswith("MOP") and "generated=" in line:
            f = fields(line)
            gen[int(f["n"])] = (int(f["generated"]), int(f["burnside_formula"]))
    bur = {n: burnside_mop_count(n) for n in range(3, args.py_mop_burnside + 1)}
    check(all(gen[n][0] == bur[n] == gen[n][1] for n in bur), "MOP counts: generator, Burnside over all labelled triangulations, closed formula")
    say("  MOPs up to isomorphism, n=3..%d: %s  (generator = Burnside count over all Catalan(n-2) labelled triangulations = closed formula)"
        % (args.py_mop_burnside, [bur[n] for n in sorted(bur)]))
    NOTES.append("Reviewer's recollection of OEIS A000207 (not opened, no network): 1, 1, 1, 3, 4, 12, 27, 82, 228, 733, 2282, 7528, 24834, 83898, 285357, 983244.")
    # (b) 2-trees: labelled count C(n,2) (2n-3)^(n-4) (Beineke-Pippert), from the generated classes as sum of n!/|Aut|
    lines, _ = run_c(exe, "twotree", args.py_aut, 0, args.py_aut)
    ok = True
    two = {}
    for line in lines:
        if line.startswith("TWOTREE") and "classes=" in line:
            f = fields(line)
            n = int(f["n"])
            two[n] = int(f["classes"])
            want = comb(n, 2) * (2 * n - 3) ** (n - 4) if n >= 4 else (1 if n <= 3 else 0)
            ok &= int(f["labelled"]) == want and int(f["with_2n-3_edges"]) == two[n]
    check(ok, "2-trees: sum of n!/|Aut| over the generated classes equals C(n,2)(2n-3)^(n-4)")
    say("  2-trees up to isomorphism, n=2..%d: %s; labelled count equals C(n,2)(2n-3)^(n-4) for each n" % (args.py_aut, [two[n] for n in sorted(two)]))
    # (c) connected chordal graphs without K4: all labelled graphs of order <= py_filter, here and in C, against the generator
    lab_py = {}
    for n in range(1, args.py_filter + 1):
        pairs = list(itertools.combinations(range(n), 2))
        cnt = 0
        for code in range(1 << len(pairs)):
            adj = make_adj(n, [pairs[i] for i in range(len(pairs)) if code >> i & 1])
            if is_connected(adj) and not has_clique(adj, 4) and is_chordal(adj):
                cnt += 1
        lab_py[n] = cnt
    lines, _ = run_c(exe, "chordal", max(args.py_filter, args.c_filter), 0, max(args.py_filter, args.c_filter))
    lab_gen, cls = {}, {}
    for line in lines:
        if line.startswith("CHORDAL") and "classes=" in line:
            f = fields(line)
            lab_gen[int(f["n"])] = int(f["labelled"])
            cls[int(f["n"])] = int(f["classes"])
    lines, tf = run_c(exe, "filter", args.c_filter)
    lab_c, filt = {}, {}
    for line in lines:
        if line.startswith("FILTER"):
            f = re.search(r"FILTER n=(\d+) .*chordal_K4free=(\d+) connected=(\d+) ", line)
            lab_c[int(f.group(1))] = int(f.group(3))
            filt[int(f.group(1))] = line
        elif line.startswith("VIOL"):
            check(False, "filter: " + line)
    check(all(lab_py[n] == lab_gen[n] == lab_c[n] for n in lab_py), "connected K4-free chordal graphs: labelled counts, Python filter = C filter = generator")
    check(all(lab_c[n] == lab_gen[n] for n in lab_c), "connected K4-free chordal graphs: labelled counts, C filter = generator, n <= %d" % args.c_filter)
    say("  connected K4-free chordal graphs, classes n=1..%d: %s" % (max(cls), [cls[n] for n in sorted(cls)]))
    say("  labelled, n=1..%d: %s (all labelled graphs filtered by the definitions = sum of n!/|Aut| over the generated classes)"
        % (args.c_filter, [lab_c[n] for n in sorted(lab_c)]))
    for n in sorted(filt):
        m = re.search(r"minors_vs_subgraph_of_MOP_mismatches=(\d+)", filt[n])
        check(m and int(m.group(1)) == 0, "outerplanar by forbidden minors = spanning subgraph of a triangulated polygon, n=%d" % n)
        f = re.search(r"violA=(\d+).*violC=(\d+) C5_exceptions\(labelled\)=(\d+)", filt[n])
        check(int(f.group(1)) == 0 and int(f.group(2)) == 0, "filter n=%d: A on all K4-free chordal graphs (disconnected ones too), C on all connected outerplanar graphs" % n)
        check(int(f.group(3)) == (12 if n == 5 else 0), "filter n=%d: the exceptions to C are the 12 labelled 5-cycles" % n)
    say("  all labelled graphs of order <= %d (%.0f s): outerplanar by forbidden minors K4, K2,3 = spanning subgraph of a triangulated polygon;"
        % (args.c_filter, tf))
    say("    A holds on every K4-free chordal graph (connected or not), C on every connected outerplanar graph except the 12 labelled C5")
    last = filt[max(filt)]
    say("    " + last[last.index("chordal_with_K4"):] + "  (the hypotheses are needed)")
    for line in lines:
        if line.startswith(("CHORDAL_WITH_K4", "NONCHORDAL")):
            say("    " + line)


# ----------------------------------------------------------------------------------------
# Part 2: the theorems on every graph of each class, and on random members
# ----------------------------------------------------------------------------------------
def part2(exe, exe_mop, args):
    say("== Part 2: Theorems A, B, C on every graph up to a bound, and on random graphs ==")
    summary = {}

    def scan(tag, lines, dump_bound):
        viol = [l for l in lines if l.startswith(("VIOL", "GAMMA_GT"))]
        suns = [l for l in lines if l.startswith("SUN_EXCEPTION_B")]
        counts = {}
        for l in lines:
            if l.startswith(tag) and " count=" in l:
                f = fields(l)
                counts[int(f["n"])] = int(f["count"])
                check(int(f["violA"]) == 0 and int(f["violB"]) == 0 and int(f["violC"]) == 0, "%s n=%s: violations" % (tag, f["n"]))
        # the values of the C program against the definitions, in Python
        redone = 0
        for l in lines:
            if l.startswith("G "):
                n, edges, io, ga, rh = parse_g(l)
                if n <= dump_bound:
                    adj = make_adj(n, edges)
                    redone += 1
                    if not check((iota(adj), gamma(adj), rho(adj)) == (io, ga, rh), "%s: C values differ from Python definitions: %s" % (tag, l)):
                        break
        return viol, suns, counts, redone

    lines, t = run_c(exe_mop, "mop", args.mop, args.py_dump_mop)
    viol, suns, counts, redone = scan("MOP", lines, args.py_dump_mop)
    check(not viol, "MOP violations: %s" % viol[:3])
    check(len(suns) == 1 and is_sun(make_adj(6, parse_g(suns[0])[1])), "the only MOP with gamma > 2 rho - 1 is the sun")
    ok = all(("MATCH" in l) for l in lines if "generated=" in l)
    check(ok, "MOP generator count equals the Burnside formula for every n")
    say("  MOPs: every one of order 3..%d (%d graphs; %s): A, B, C hold; one exception to B, the sun (gamma 2, rho 1). %d graphs of order <= %d recomputed in Python. %.0f s"
        % (args.mop, sum(counts.values()), "counts match the formula", redone, args.py_dump_mop, t))
    eqB = {}
    for l in lines:
        if l.startswith("MOP") and " count=" in l:
            f = re.search(r"n=(\d+).*gamma=2rho-1:(\d+).*gamma=2rho:(\d+)", l)
            eqB[int(f.group(1))] = (int(f.group(2)), int(f.group(3)))
    say("    MOPs with gamma = 2 rho - 1 per order: %s" % {n: eqB[n][0] for n in sorted(eqB)})
    summary["mop"] = counts

    lines, t = run_c(exe, "chordal", args.chordal, args.py_dump_chordal, min(args.chordal, 9))
    viol, suns, counts, redone = scan("CHORDAL", lines, args.py_dump_chordal)
    check(not [v for v in viol if v.startswith("VIOL")], "chordal violations: %s" % viol[:3])
    say("  connected K4-free chordal graphs: every one of order 1..%d (%d graphs): A holds. %d graphs of order <= %d recomputed in Python. %.0f s"
        % (args.chordal, sum(counts.values()), redone, args.py_dump_chordal, t))
    g2 = [l for l in viol if l.startswith("GAMMA_GT")]
    say("    (gamma > 2 rho occurs in this class: %d graphs)" % len(g2))
    summary["chordal"] = counts

    lines, t = run_c(exe, "twotree", args.twotree, args.py_dump_twotree, min(args.twotree, 10))
    viol, suns, counts, redone = scan("TWOTREE", lines, args.py_dump_twotree)
    check(not [v for v in viol if v.startswith("VIOL")], "2-tree violations: %s" % viol[:3])
    mop_in_2tree = {}
    for l in lines:
        if l.startswith("TWOTREE") and "classes=" in l:
            f = fields(l)
            mop_in_2tree[int(f["n"])] = int(f["outerplanar_2trees"])
    ok = all(mop_in_2tree[n] == summary["mop"].get(n, mop_in_2tree[n]) for n in mop_in_2tree if n >= 3)
    check(ok, "the 2-trees with no edge in three triangles are as many as the MOPs, for each order")
    say("  2-trees: every one of order 2..%d (%d graphs): A holds; those with no edge in 3 triangles are as many as the MOPs (%s). %.0f s"
        % (args.twotree, sum(counts.values()), "checked for the common orders", t))
    summary["twotree"] = counts

    tot = 0
    for part in range(1):
        lines, t = run_c(exe, "outer", 3, args.outer)
        for l in lines:
            if l.startswith("VIOL"):
                check(False, "outer: " + l)
            if l.startswith("OUTER"):
                f = re.search(r"n=(\d+).*tested=(\d+) violC=(\d+) C5_exceptions\(labelled copies\)=(\d+)", l)
                n, tested, v, c5 = (int(x) for x in f.groups())
                tot += tested
                check(v == 0 and c5 == (1 if n == 5 else 0), "outer n=%d: violations %d, C5 copies %d" % (n, v, c5))
    # orders 1 and 2 by hand
    check(iota([0]) == 0 and rho([0]) == 1 and iota(make_adj(2, [(0, 1)])) == 1 and rho(make_adj(2, [(0, 1)])) == 1, "K1 and K2")
    say("  connected outerplanar graphs: every connected spanning subgraph of every MOP of order 3..%d (%d graphs with repetition), K1, K2: C holds; only exception C5. %.0f s"
        % (args.outer, tot, t))

    lines, t = run_c(exe, "random", args.seed, args.random_count, args.random_nmin, args.random_nmax, args.climb)
    for l in lines:
        if l.startswith("VIOL"):
            check(False, "random: " + l)
        if l.startswith("RANDOM"):
            f = re.search(r"RANDOM (\S+) .*graphs_tested=(\d+) violations=(\d+) final_tight=(\d+) exceptions=(\d+) best_objective=(-?\d+)", l)
            check(int(f.group(3)) == 0, "random %s" % f.group(1))
            say("  random %s, order %d..%d: %s graphs (hill climb towards a violation), violations %s, best slack %s (violation iff > 0). "
                % (f.group(1), args.random_nmin, args.random_nmax, f.group(2), f.group(3), f.group(6)))
    say("    random run %.0f s, seed %d" % (t, args.seed))


# ----------------------------------------------------------------------------------------
# Part 3: PROOF.md section 2, tables of a rooted graph, straight from the definitions
# ----------------------------------------------------------------------------------------
S_STATES = "IDPU"
G_STATES = "IDP"
Q_STATES = "MAZ"


def tables(adj, a, b):
    """f, g, r of the rooted graph (H; a, b) as dicts; a missing key means infinity (f, g) or minus infinity (r).
    Follows the text of section 2 literally: all S, all states that may be given, every edge / every non-root."""
    n = len(adj)
    cn = closed(adj)
    E = edges_of(adj)
    f, g, r = {}, {}, {}
    for S in range(1 << n):
        ns = nb_closed_of_set(cn, S)
        size = bin(S).count("1")

        def may(root):
            if S >> root & 1:
                return "I"
            return "PU" + ("D" if adj[root] & S else "")
        for x in may(a):
            for y in may(b):
                def covered(v):
                    if v == a:
                        return x != "U"
                    if v == b:
                        return y != "U"
                    return bool(ns >> v & 1)
                if all(covered(u) or covered(v) for u, v in E):
                    if size < f.get((x, y), 10 ** 9):
                        f[(x, y)] = size
                if x != "U" and y != "U" and all((ns >> v & 1) for v in range(n) if v not in (a, b)):
                    if size < g.get((x, y), 10 ** 9):
                        g[(x, y)] = size
        # packing
        if all(bin(cn[v] & S).count("1") <= 1 for v in range(n)):
            def mayq(root):
                if S >> root & 1:
                    return "M"
                return "A" + ("Z" if cn[root] & S == 0 else "")
            for x in mayq(a):
                for y in mayq(b):
                    if size > r.get((x, y), -10 ** 9):
                        r[(x, y)] = size
    return f, g, r


SPLIT_S = {"I": [("I", "I")], "D": [("D", "P"), ("P", "D")], "P": [("P", "P")], "U": [("U", "U")]}
SPLIT_Q = {"M": [("M", "M")], "A": [("A", "Z"), ("Z", "A")], "Z": [("Z", "Z")]}


def best(values, low):
    values = [v for v in values if v is not None]
    if not values:
        return None
    return min(values) if low else max(values)


def plus(*xs):
    if any(x is None for x in xs):
        return None
    return sum(xs)


def put(d, key, val):
    if val is not None:
        d[key] = val


def union_cost(F1, F2, states=S_STATES):
    out = {}
    for x in states:
        for y in states:
            put(out, (x, y), best([plus(F1.get((x1, y1)), F2.get((x2, y2)), -(x == "I") - (y == "I"))
                                   for x1, x2 in SPLIT_S[x] for y1, y2 in SPLIT_S[y]], True))
    return out


def union_pack(R1, R2):
    out = {}
    for x in Q_STATES:
        for y in Q_STATES:
            put(out, (x, y), best([plus(R1.get((x1, y1)), R2.get((x2, y2)), -(x == "M") - (y == "M"))
                                   for x1, x2 in SPLIT_Q[x] for y1, y2 in SPLIT_Q[y]], False))
    return out


def series_cost(F1, F2, states=S_STATES):
    out = {}
    for x in states:
        for y in states:
            terms = [plus(F1.get((x, "I")), F2.get(("I", y)), -1), plus(F1.get((x, "D")), F2.get(("P", y))), plus(F1.get((x, "P")), F2.get(("D", y)))]
            if "U" in states:
                terms.append(plus(F1.get((x, "U")), F2.get(("U", y))))
            put(out, (x, y), best(terms, True))
    return out


def series_pack(R1, R2):
    out = {}
    for x in Q_STATES:
        for y in Q_STATES:
            put(out, (x, y), best([plus(R1.get((x, "M")), R2.get(("M", y)), -1), plus(R1.get((x, "A")), R2.get(("Z", y))), plus(R1.get((x, "Z")), R2.get(("A", y)))], False))
    return out


def hang_cost(F1, F2):
    out = {}
    for x in S_STATES:
        for y in S_STATES:
            put(out, (x, y), best([plus(F1.get((x1, y)), F2.get((x2, w)), -(x == "I")) for x1, x2 in SPLIT_S[x] for w in "IDU"], True))
    return out


def hang_pack(R1, R2):
    out = {}
    for x in Q_STATES:
        for y in Q_STATES:
            put(out, (x, y), best([plus(R1.get((x1, y)), R2.get((x2, w)), -(x == "M")) for x1, x2 in SPLIT_Q[x] for w in "MAZ"], False))
    return out


def mirror(T):
    return {(y, x): v for (x, y), v in T.items()}


def all_rooted(k):
    """every graph on vertices 0..k-1; the roots are chosen by the caller"""
    pairs = list(itertools.combinations(range(k), 2))
    for code in range(1 << len(pairs)):
        yield [pairs[i] for i in range(len(pairs)) if code >> i & 1]


def glue(n1, e1, map1, n2, e2, map2, total):
    E = set()
    for u, v in e1:
        E.add(tuple(sorted((map1[u], map1[v]))))
    for u, v in e2:
        e = tuple(sorted((map2[u], map2[v])))
        if e in E:
            return None  # a common edge
        E.add(e)
    return make_adj(total, sorted(E))


TABLE_CACHE = {}


def tables_cached(n, edges, a, b):
    key = (n, tuple(sorted(edges)), a, b)
    if key not in TABLE_CACHE:
        TABLE_CACHE[key] = tables(make_adj(n, edges), a, b)
    return TABLE_CACHE[key]


def part3(exe, args):
    say("== Part 3: the lemmas and displayed formulas of PROOF.md, both sides from the definitions ==")
    rng = random.Random(args.seed)
    small = {k: list(all_rooted(k)) for k in range(2, args.lemma_k + 1)}

    # ---- Lemma 0 (lines 71-78), on every graph of order <= lemma0_n and every ordered pair of roots
    cnt = 0
    ok = True
    for n in range(2, args.lemma0_n + 1):
        for edges in all_rooted(n):
            adj = make_adj(n, edges)
            io, ga, rh = iota(adj), gamma(adj), rho(adj)
            for a, b in ((0, 1), (1, 0)) if n > 4 else itertools.permutations(range(n), 2):
                f, g, r = tables_cached(n, edges, a, b)
                cnt += 1
                ok &= io == min(f[k] for k in f if "P" not in k)
                ok &= ga == min(g[k] for k in g if "P" not in k)
                ok &= rh == max(r.values())
                # remarks of section 2: P and U may be given to any root outside S; Z may also be given A
                ok &= all(f.get((x, y), 10 ** 9) >= f.get(("P" if x == "D" else x, "P" if y == "D" else y), 10 ** 9) for x in S_STATES for y in S_STATES)
                ok &= all(r.get((x, y), -10 ** 9) <= r.get(("A" if x == "Z" else x, "A" if y == "Z" else y), -10 ** 9) for x in Q_STATES for y in Q_STATES)
    check(ok, "Lemma 0")
    say("  Lemma 0 (l.71-78): iota = min f over {I,D,U}^2, gamma = min g over {I,D}^2, rho = max r: %d rooted graphs of order <= %d, all agree" % (cnt, args.lemma0_n))

    # ---- the two tables by hand (lines 80-84)
    fO, gO, rO = tables(make_adj(2, []), 0, 1)
    fE, gE, rE = tables(make_adj(2, [(0, 1)]), 0, 1)
    okO = all((fO.get((x, y)) == (None if "D" in (x, y) else (x == "I") + (y == "I"))) for x in S_STATES for y in S_STATES)
    okO &= all((gO.get((x, y)) == (None if "D" in (x, y) else (x == "I") + (y == "I"))) for x in G_STATES for y in G_STATES)
    okO &= all(rO.get((x, y)) == (x == "M") + (y == "M") for x in Q_STATES for y in Q_STATES)

    def hand_fE(x, y, kind):
        if (x, y) == ("U", "U"):
            return None
        if x == "D" and y != "I":
            return None
        if y == "D" and x != "I":
            return None
        return (x == "I") + (y == "I")
    okE = all(fE.get((x, y)) == hand_fE(x, y, "f") for x in S_STATES for y in S_STATES)
    okE &= all(gE.get((x, y)) == hand_fE(x, y, "g") for x in G_STATES for y in G_STATES)
    okE &= all(rE.get((x, y)) == (None if (x, y) in (("M", "M"), ("M", "Z"), ("Z", "M")) else (x == "M") + (y == "M")) for x in Q_STATES for y in Q_STATES)
    check(okO, "tables of O by hand")
    check(okE, "tables of E by hand")
    say("  Two tables by hand (l.80-84): O and E as described: %s, %s" % (okO, okE))

    # ---- Lemma 1 (lines 93-99): union
    def roots_first(k):  # H on 0..k-1 with roots 0, 1
        return small[k]
    cnt = 0
    bad = 0
    t0 = time.time()
    for k1 in range(2, args.lemma_k + 1):
        for k2 in range(2, args.lemma_k + 1):
            total = k1 + k2 - 2
            map1 = list(range(k1))
            map2 = [0, 1] + list(range(k1, total))
            for e1 in small[k1]:
                f1, g1, r1 = tables_cached(k1, e1, 0, 1)
                for e2 in small[k2]:
                    if k1 + k2 > args.lemma_total and rng.randrange(1000) >= args.lemma_sample:
                        continue
                    adj = glue(k1, e1, map1, k2, e2, map2, total)
                    if adj is None:
                        continue
                    f2, g2, r2 = tables_cached(k2, e2, 0, 1)
                    f, g, r = tables(adj, 0, 1)
                    cnt += 1
                    if not (f == union_cost(f1, f2) and g == union_cost(g1, g2, G_STATES) and r == union_pack(r1, r2)):
                        bad += 1
    check(bad == 0, "Lemma 1 (union)")
    say("  Lemma 1 (l.93-99) union, f, g and r: %d gluings (parts of order <= %d, results up to %d vertices), %d disagree. %.0f s" % (cnt, args.lemma_k, 2 * args.lemma_k - 2, bad, time.time() - t0))

    # ---- Lemma 2 (lines 124-130): series; H1 roots (a, c), H2 roots (c, b)
    cnt = bad = 0
    t0 = time.time()
    for k1 in range(2, args.lemma_k + 1):
        for k2 in range(2, args.lemma_k + 1):
            total = k1 + k2 - 1
            # in the result: a = 0, b = 1, c = 2
            map1 = [0, 2] + list(range(3, k1 + 1))
            map2 = [2, 1] + list(range(k1 + 1, total))
            for e1 in small[k1]:
                f1, g1, r1 = tables_cached(k1, e1, 0, 1)
                for e2 in small[k2]:
                    if k1 + k2 > args.lemma_total and rng.randrange(1000) >= args.lemma_sample:
                        continue
                    adj = glue(k1, e1, map1, k2, e2, map2, total)
                    f2, g2, r2 = tables_cached(k2, e2, 0, 1)
                    f, g, r = tables(adj, 0, 1)
                    cnt += 1
                    if not (f == series_cost(f1, f2) and g == series_cost(g1, g2, G_STATES) and r == series_pack(r1, r2)):
                        bad += 1
    check(bad == 0, "Lemma 2 (series)")
    say("  Lemma 2 (l.124-130) series, f, g and r: %d gluings (results up to %d vertices), %d disagree. %.0f s" % (cnt, 2 * args.lemma_k - 1, bad, time.time() - t0))

    # ---- Lemma 3 (lines 139-143): hanging on a, and on b through the mirror image (l.149-150)
    cnt = bad = badb = 0
    t0 = time.time()
    for k1 in range(2, args.lemma_k + 1):
        for k2 in range(2, args.lemma_k + 1):
            total = k1 + k2 - 1
            map1 = list(range(k1))
            map2a = [0] + list(range(k1, total))  # H2 has roots a, z
            map2b = [1] + list(range(k1, total))  # H2 has roots b, z
            for e1 in small[k1]:
                f1, g1, r1 = tables_cached(k1, e1, 0, 1)
                for e2 in small[k2]:
                    if k1 + k2 > args.lemma_total and rng.randrange(1000) >= args.lemma_sample:
                        continue
                    f2, g2, r2 = tables_cached(k2, e2, 0, 1)
                    adj = glue(k1, e1, map1, k2, e2, map2a, total)
                    f, g, r = tables(adj, 0, 1)
                    cnt += 1
                    if not (f == hang_cost(f1, f2) and r == hang_pack(r1, r2)):
                        bad += 1
                    adj = glue(k1, e1, map1, k2, e2, map2b, total)
                    f, g, r = tables(adj, 0, 1)
                    if not (f == mirror(hang_cost(mirror(f1), f2)) and r == mirror(hang_pack(mirror(r1), r2))):
                        badb += 1
    check(bad == 0 and badb == 0, "Lemma 3 (hanging)")
    say("  Lemma 3 (l.139-143) hanging on a, and on b by the mirror image (l.149-150), f and r: %d gluings each, %d and %d disagree. %.0f s" % (cnt, bad, badb, time.time() - t0))
    # the remark in the proof of Lemma 3: for tables of graphs w = Z can be left out
    # (nothing to compute beyond Lemma 0's remark, checked there)

    # ---- Lemma 4 (lines 160-165): the formulas commute with shifts of the tables
    ok = True
    for trial in range(args.lemma4_trials):
        def rand_table(states, lowinf):
            return {(x, y): rng.randint(-3, 4) for x in states for y in states if rng.random() < 0.6}
        s = rng.choice((1, 2))
        t1, t2 = rng.randint(-3, 3), rng.randint(-3, 3)
        F1, F2 = rand_table(S_STATES, True), rand_table(S_STATES, True)
        R1, R2 = rand_table(Q_STATES, False), rand_table(Q_STATES, False)
        sh = lambda T, d: {k: v + d for k, v in T.items()}
        for opc, opp in ((union_cost, union_pack), (series_cost, series_pack), (hang_cost, hang_pack)):
            ok &= opc(sh(F1, s * t1), sh(F2, s * t2)) == sh(opc(F1, F2), s * (t1 + t2))
            ok &= opp(sh(R1, t1), sh(R2, t2)) == sh(opp(R1, R2), t1 + t2)
            # monotone: lowering entries of a cost table (or making them finite) never raises the result
            F1b = dict(F1)
            for k in list(F1b):
                F1b[k] -= rng.randint(0, 2)
            A_, B_ = opc(F1b, F2), opc(F1, F2)
            ok &= all(k in A_ and A_[k] <= B_[k] for k in B_)
            R1b = dict(R1)
            for k in list(R1b):
                R1b[k] += rng.randint(0, 2)
            A_, B_ = opp(R1b, R2), opp(R1, R2)
            ok &= all(k in A_ and A_[k] >= B_[k] for k in B_)
    check(ok, "Lemma 4 (shift and monotonicity)")
    say("  Lemma 4 (l.160-165): shift by s*t1, s*t2 and monotonicity of the three operations on %d random table pairs: %s" % (args.lemma4_trials, ok))

    # ---- statements of section 1 (lines 34-40)
    lines, _ = run_c(exe, "twotree", args.struct_n, args.struct_n, 0)
    cnt = 0
    ok = True
    for l in lines:
        if l.startswith("G "):
            n, edges, io, ga, rh = parse_g(l)
            adj = make_adj(n, edges)
            if n <= 8:
                ok &= is_chordal(adj) and not has_clique(adj, 4)
                cnt += 1
    check(ok, "every 2-tree is chordal and K4-free")
    say("  l.34-35: every 2-tree of order <= 8 is chordal and K4-free (%d graphs)" % cnt)
    lines_mop, _ = run_c(exe, "mop", args.struct_mop, args.struct_mop)
    mops = [parse_g(l) for l in lines_mop if l.startswith("G ")]
    ok = True
    for n, edges, io, ga, rh in mops:
        adj = make_adj(n, edges)
        order = polygon_order(adj)
        ok &= order is not None
        if n >= 4:
            # a triangle with two outer edges: a vertex of degree 2; at least two of them; removing one leaves a MOP
            tips = [v for v in range(n) if bin(adj[v]).count("1") == 2]
            ok &= len(tips) >= 2
            for v in tips:
                sub, _ = induced(adj, ((1 << n) - 1) & ~(1 << v))
                ok &= polygon_order(sub) is not None
    check(ok, "every MOP has two tips whose removal leaves a MOP")
    say("  l.35-37: every MOP of order 4..%d (%d graphs) has at least two vertices of degree 2, and removing one leaves a MOP" % (args.struct_mop, len(mops)))

    data = json.load(open(os.path.join(PROBLEM, "result.json")))
    tt = data["three_tree"]
    adj = make_adj(tt["n"], [tuple(e) for e in tt["edges"]])
    # a 3-tree: K4, then vertices joined to a triangle; found by peeling vertices of degree 3 whose neighbours form a triangle
    left = (1 << tt["n"]) - 1
    peeled = True
    while bin(left).count("1") > 4 and peeled:
        peeled = False
        for v in bits(left):
            nb = bits(adj[v] & left)
            if len(nb) == 3 and all(adj[x] >> y & 1 for x, y in itertools.combinations(nb, 2)):
                left &= ~(1 << v)
                peeled = True
                break
    is3tree = bin(left).count("1") == 4 and all(adj[x] >> y & 1 for x, y in itertools.combinations(bits(left), 2))
    vals = c_params(exe, [(tt["n"], [tuple(e) for e in tt["edges"]])])[0]
    check(is3tree and not has_clique(adj, 5) and is_chordal(adj) and vals[0] == 2 and vals[2] == 1 and iota(adj) == 2 and rho(adj) == 1,
          "the 3-tree of result.json: 3-tree, chordal, K5-free, iota 2, rho 1")
    say("  l.39-40: the graph three_tree of result.json is a 3-tree on %d vertices, chordal, without K5, iota = %d, rho = %d (definitions, Python and C)" % (tt["n"], iota(adj), rho(adj)))

    # ---- Lemma 6 (lines 177-212), carried out on every connected K4-free chordal graph of order 3..struct_n and every edge, both orders
    lines, _ = run_c(exe, "chordal", args.struct_n, args.struct_n, 0)
    graphs = [parse_g(l) for l in lines if l.startswith("G ")]
    cases = {"union": 0, "series": 0, "hang_a": 0, "hang_b": 0}
    ok = True
    chk_cache = {}

    def good_part(sub):
        key = tuple(sub)
        if key not in chk_cache:
            chk_cache[key] = is_connected(sub) and (len(sub) > 8 or (is_chordal(sub) and not has_clique(sub, 4)))
        return chk_cache[key]
    for n, edges, io, ga, rh in graphs:
        if n < 3:
            continue
        adj = make_adj(n, edges)
        full = (1 << n) - 1
        Eset = set(edges)
        for a0, b0 in edges:
            for a, b in ((a0, b0), (b0, a0)):
                comps = components(adj, full & ~(1 << a) & ~(1 << b))
                ok &= len(comps) >= 1

                def nbr_of(C, v):
                    return bool(adj[v] & C)
                ok &= all(nbr_of(C, a) or nbr_of(C, b) for C in comps)
                only_a = [C for C in comps if nbr_of(C, a) and not nbr_of(C, b)]
                only_b = [C for C in comps if nbr_of(C, b) and not nbr_of(C, a)]
                rest = set(Eset) - {tuple(sorted((a, b)))}
                if only_a or only_b:
                    root = a if only_a else b
                    C = (only_a or only_b)[0]
                    m2 = C | (1 << root)
                    m1 = full & ~C
                    g2, _ = induced(adj, m2)
                    g1, _ = induced(adj, m1)
                    e2 = {e for e in Eset if (m2 >> e[0] & 1) and (m2 >> e[1] & 1)}
                    e1 = {e for e in Eset if (m1 >> e[0] & 1) and (m1 >> e[1] & 1)}
                    ok &= good_part(g1) and good_part(g2) and len(g1) < n and len(g2) < n
                    ok &= tuple(sorted((a, b))) in e1 and bool(adj[root] & C) and m1 & m2 == 1 << root
                    ok &= (e1 - {tuple(sorted((a, b)))}) | e2 == rest and not ((e1 - {tuple(sorted((a, b)))}) & e2)
                    cases["hang_a" if only_a else "hang_b"] += 1
                elif len(comps) >= 2:
                    m1 = comps[0] | (1 << a) | (1 << b)
                    m2 = full & ~comps[0]
                    g1, _ = induced(adj, m1)
                    g2, _ = induced(adj, m2)
                    e1 = {e for e in Eset if (m1 >> e[0] & 1) and (m1 >> e[1] & 1)}
                    e2 = {e for e in Eset if (m2 >> e[0] & 1) and (m2 >> e[1] & 1)}
                    ab = tuple(sorted((a, b)))
                    ok &= good_part(g1) and good_part(g2) and len(g1) < n and len(g2) < n and ab in e1 and ab in e2
                    ok &= m1 & m2 == (1 << a) | (1 << b) and (e1 - {ab}) | (e2 - {ab}) == rest and (e1 & e2) == {ab}
                    cases["union"] += 1
                else:
                    C = comps[0]
                    common = adj[a] & adj[b] & C
                    ok &= bin(common).count("1") == 1  # (i) and (ii)
                    if not common:
                        continue
                    c = bits(common)[0]
                    adj2 = list(adj)
                    adj2[a] &= ~(1 << b)
                    adj2[b] &= ~(1 << a)
                    comps2 = components(adj2, full & ~(1 << c))
                    B = [X for X in comps2 if X >> b & 1][0]
                    ok &= not (B >> a & 1)  # (iii)
                    m2 = B | (1 << c)
                    m1 = full & ~B
                    g1, _ = induced(adj, m1)
                    g2, _ = induced(adj, m2)
                    e1 = {e for e in Eset if (m1 >> e[0] & 1) and (m1 >> e[1] & 1)}
                    e2 = {e for e in Eset if (m2 >> e[0] & 1) and (m2 >> e[1] & 1)}
                    ok &= good_part(g1) and good_part(g2) and len(g1) < n and len(g2) < n
                    ok &= m1 & m2 == 1 << c and tuple(sorted((a, c))) in e1 and tuple(sorted((c, b))) in e2
                    ok &= e1 | e2 == rest and not (e1 & e2)
                    cases["series"] += 1
    check(ok, "Lemma 6 (structure)")
    say("  Lemma 6 (l.177-212): the case split carried out on every connected K4-free chordal graph of order 3..%d and every edge in both orders: %s; every case gives parts as stated: %s"
        % (args.struct_n, cases, ok))

    # ---- section 5 (lines 229-237): the decomposition of a MOP at an outer edge, and the five named graphs
    ok = True
    cnt = 0
    for n, edges, io, ga, rh in mops:
        adj = make_adj(n, edges)
        order = polygon_order(adj)
        for i in range(n):
            for a, b in ((order[i], order[(i + 1) % n]), (order[(i + 1) % n], order[i])):
                common = bits(adj[a] & adj[b])
                ok &= len(common) == 1
                c = common[0]
                # polygon vertices from a to c and from c to b, going away from the edge ab
                pa, pb = order.index(a), order.index(b)
                step = 1 if order[(pa + 1) % n] != b else -1
                seq = [order[(pa + step * j) % n] for j in range(n)]  # a ... b
                ic = seq.index(c)
                V1, V2 = seq[: ic + 1], seq[ic:]
                for part, (x, y) in ((V1, (a, c)), (V2, (c, b))):
                    mask = sum(1 << v for v in part)
                    sub, old = induced(adj, mask)
                    if len(part) == 2:
                        ok &= edges_of(sub) == [(0, 1)]
                    else:
                        po = polygon_order(sub)
                        ok &= po is not None
                        if po is not None:
                            ix, iy = po.index(old.index(x)), po.index(old.index(y))
                            ok &= (ix - iy) % len(po) in (1, len(po) - 1)  # xy is an outer edge of the part
                m1 = sum(1 << v for v in V1)
                m2 = sum(1 << v for v in V2)
                e1 = {e for e in edges if (m1 >> e[0] & 1) and (m1 >> e[1] & 1)}
                e2 = {e for e in edges if (m2 >> e[0] & 1) and (m2 >> e[1] & 1)}
                ok &= m1 & m2 == 1 << c and e1 | e2 == set(edges) - {tuple(sorted((a, b)))} and not (e1 & e2)
                cnt += 1
    check(ok, "section 5 decomposition")
    say("  Section 5 (l.229-233): for every MOP of order 3..%d and every outer edge in both orders (%d cases): one triangle abc; M1, M2 are K2 or MOPs with ac, cb outer; M - ab is their series: %s"
        % (args.struct_mop, cnt, ok))

    named = named_b()
    okn = True
    for name, (n, edges) in named.items():
        adj = make_adj(n, edges + [(0, 1)])
        if name == "e":
            okn &= n == 2
        elif name == "T":
            okn &= n == 3 and len(edges) == 2
        elif name == "W":
            okn &= n == 5 and polygon_order(adj) is not None and gamma(adj) == 1 and rho(adj) == 1 and any(bin(x).count("1") == 4 for x in adj)
        else:
            okn &= is_sun(adj) and gamma(adj) == 2 and rho(adj) == 1 and not any(bin(x).count("1") == 5 for x in adj)
    tri = make_adj(3, [(0, 1), (1, 2), (0, 2)])
    okn &= gamma(tri) == 1 and rho(tri) == 1
    sun_adj = make_adj(6, named["X1"][1] + [(0, 1)])
    cnsun = closed(sun_adj)
    okn &= all(cnsun[u] & cnsun[v] for u, v in itertools.combinations(range(6), 2))  # any two at distance <= 2
    check(okn, "named graphs of section 5 and the values quoted at l.249-250")
    say("  Section 5 (l.235-237, 249-250): T, W, X1, X2 built by S(.,.): W + ab is the 5-vertex MOP with a vertex adjacent to all, X1 + ab and X2 + ab are the sun; gamma = rho = 1 for T, W; sun gamma 2, rho 1: %s" % okn)

    # ---- section 6 (lines 258-268): parts
    ok = True
    cnt = 0
    for n, edges, io, ga, rh in mops:
        if n > args.parts_n:
            continue
        adj = make_adj(n, edges)
        order = polygon_order(adj)
        for i in range(n):
            a, b = order[i], order[(i + 1) % n]
            c = bits(adj[a] & adj[b])[0]
            pa = order.index(a)
            step = 1 if order[(pa + 1) % n] != b else -1
            seq = [order[(pa + step * j) % n] for j in range(n)]
            ic = seq.index(c)
            m1 = sum(1 << v for v in seq[: ic + 1])
            m2 = sum(1 << v for v in seq[ic:])
            for code in range(1 << len(edges)):
                sub = [edges[j] for j in range(len(edges)) if code >> j & 1]
                h = make_adj(n, sub)
                comps = components(h)
                if not all((C >> a & 1) or (C >> b & 1) for C in comps):
                    continue  # not a part
                cnt += 1
                h1 = make_adj(n, [e for e in sub if (m1 >> e[0] & 1) and (m1 >> e[1] & 1)])
                h2 = make_adj(n, [e for e in sub if (m2 >> e[0] & 1) and (m2 >> e[1] & 1)])
                c1 = components(h1, m1)
                c2 = components(h2, m2)
                part1_ok = all((C >> a & 1) or (C >> c & 1) for C in c1)
                part2_ok = all((C >> c & 1) or (C >> b & 1) for C in c2)
                l1 = any((C >> a & 1) and (C >> c & 1) for C in c1)
                l2 = any((C >> c & 1) and (C >> b & 1) for C in c2)
                linked = any((C >> a & 1) and (C >> b & 1) for C in comps)
                has_ab = bool(h[a] >> b & 1)
                ok &= part1_ok and part2_ok and (l1 or l2) and linked == (has_ab or (l1 and l2))
    check(ok, "section 6: parts")
    say("  Section 6 (l.258-264): for every part inside a MOP of order 3..%d (%d parts): H1 and H2 are parts, at least one is linked, the series is linked iff both are, with ab always: %s" % (args.parts_n, cnt, ok))
    p3 = make_adj(3, [(0, 1), (1, 2)])
    p4 = make_adj(4, [(0, 1), (1, 2), (2, 3)])
    c5 = make_adj(5, [(i, (i + 1) % 5) for i in range(5)])
    k2 = make_adj(2, [(0, 1)])
    cn5 = closed(c5)
    okv = iota(k2) == rho(k2) == 1 and iota(p3) == rho(p3) == 1 and iota(p4) == 1 and rho(p4) == 2 and iota(c5) == 2 and rho(c5) == 1
    okv &= all(any(not (cn5[v] >> x & 1) and not (cn5[v] >> y & 1) for x, y in edges_of(c5)) for v in range(5))
    okv &= any(all((cn5[u] | cn5[v]) >> x & 1 or (cn5[u] | cn5[v]) >> y & 1 for x, y in edges_of(c5)) for u, v in edges_of(c5))
    okv &= iota([0]) == 0 and rho([0]) == 1
    check(okv, "values quoted at l.281-282")
    say("  Section 6 (l.281-282): K2, P3: iota = rho = 1; P4: iota 1, rho 2; K1: iota 0, rho 1; C5: N[v] misses an edge for every v, two adjacent vertices suffice, iota 2, rho 1: %s" % okv)
    # l.266-268: the six named results
    okr = True
    K2 = (2, [(0, 1)], 0, 1)
    P3 = (3, [(0, 2), (2, 1)], 0, 1)
    P4 = (4, [(0, 2), (2, 3), (3, 1)], 0, 1)

    def series_graph(X, Y, closed_):
        n1, e1, _, _ = X
        n2, e2, _, _ = Y
        total = n1 + n2 - 1
        map1 = [0, 2] + list(range(3, n1 + 1))
        map2 = [2, 1] + list(range(n1 + 1, total))
        adj = glue(n1, e1, map1, n2, e2, map2, total)
        E = edges_of(adj) + ([(0, 1)] if closed_ else [])
        return total, E

    def is_path_with_end_roots(n, E):
        adj = make_adj(n, E)
        deg = [bin(x).count("1") for x in adj]
        return is_connected(adj) and len(E) == n - 1 and deg[0] == 1 and deg[1] == 1 and max(deg) <= 2
    okr &= is_path_with_end_roots(*series_graph(K2, K2, False)) and series_graph(K2, K2, False)[0] == 3
    okr &= is_path_with_end_roots(*series_graph(K2, P3, False)) and is_path_with_end_roots(*series_graph(P3, K2, False))
    for X, Y in ((P3, P3), (K2, P4), (P4, K2)):
        n, E = series_graph(X, Y, True)
        okr &= is_c5(make_adj(n, E)) and (0, 1) in E
    check(okr, "the six named results of section 6")
    say("  Section 6 (l.266-268): open (K2,K2) = P3; open (K2,P3), (P3,K2) = P4; closed (P3,P3), (K2,P4), (P4,K2) = C5 with adjacent roots: %s" % okr)
    # l.284: several components
    okm = True
    pieces = [k2, p3, p4, c5, tri, [0]]
    for A_, B_ in itertools.combinations_with_replacement(range(len(pieces)), 2):
        ga_, gb_ = pieces[A_], pieces[B_]
        n = len(ga_) + len(gb_)
        adj = make_adj(n, edges_of(ga_) + [(u + len(ga_), v + len(ga_)) for u, v in edges_of(gb_)])
        m = (not is_c5(ga_)) + (not is_c5(gb_))
        okm &= iota(adj) == iota(ga_) + iota(gb_) and rho(adj) == rho(ga_) + rho(gb_) and iota(adj) <= 2 * rho(adj) - m
    check(okm, "l.284 and l.221: iota and rho add up over components")
    say("  l.221, l.284: iota and rho add up over components; iota <= 2 rho - m on %d two-component graphs: %s" % (21, okm))

    # ---- section 7: the families
    fam_ok = True
    rows = []
    big = []
    for k in range(1, args.family_k + 1):
        nA, EA, infoA = family_a(k)
        nB, EB, infoB = family_b(k)
        nC, EC, infoC = family_c(k)
        big += [(nA, EA), (nB, EB), (nC, EC)]
        adjA, adjB, adjC = make_adj(nA, EA), make_adj(nB, EB), make_adj(nC, EC)
        cnA, cnB, cnC = closed(adjA), closed(adjB), closed(adjC)
        fam_ok &= nA == 4 * k and nB == 7 * k - 3 and nC == 6 * k - 3
        fam_ok &= polygon_order(adjA) is not None and polygon_order(adjB) is not None
        # family A, l.290-291
        for (x, y, u, w) in infoA:
            fam_ok &= cnA[u] | cnA[w] == sum(1 << v for v in (x, y, u, w))
            fam_ok &= all(cnA[p] & cnA[q] for p, q in itertools.combinations((x, y, u, w), 2))
        # family B, l.300-305
        b, y, z, cs, gad = infoB
        fam_ok &= cnB[z] == sum(1 << v for v in (z, y, b))
        fam_ok &= all(cnB[b] >> v & 1 for v in [b, y, z] + cs)
        for i, (p, q, r_, s_, u, v) in enumerate(gad):
            cprev = cs[i]
            fam_ok &= cnB[u] == sum(1 << t for t in (u, p, s_)) and cnB[v] == sum(1 << t for t in (v, s_, r_)) and cnB[q] == sum(1 << t for t in (q, p, r_, cprev))
            fam_ok &= cnB[u] & cnB[v] & cnB[q] == 0 and cnB[u] & cnB[v] == 1 << s_
            sub, _ = induced(adjB, sum(1 << t for t in (p, q, r_, s_, u, v)))
            fam_ok &= is_sun(sub)
            fam_ok &= all(cnB[x_] & cnB[y_] for x_, y_ in itertools.combinations((p, q, r_, s_, u, v), 2))
        # family C, l.309-316
        h, yy, zz, cyc = infoC
        fam_ok &= is_connected(adjC)
        fam_ok &= (cnC[yy] | cnC[zz]) == sum(1 << t for t in (h, yy, zz))
        for (ci, qi, cyc_v) in cyc:
            setmask = sum(1 << t for t in cyc_v) | (1 << ci)
            cyc_edges = [(cyc_v[j], cyc_v[(j + 1) % 5]) for j in range(5)]
            ends_nb = 0
            for x_, y_ in cyc_edges:
                ends_nb |= cnC[x_] | cnC[y_]
            fam_ok &= ends_nb == setmask
            fam_ok &= all(any(not (cnC[v] >> x_ & 1) and not (cnC[v] >> y_ & 1) for x_, y_ in cyc_edges) for v in bits(setmask))
            fam_ok &= not (adjC[h] & sum(1 << t for t in cyc_v))
            fam_ok &= all(cnC[x_] & cnC[y_] for x_, y_ in itertools.combinations(cyc_v, 2))
        fam_ok &= all(cnC[h] >> v & 1 for v in [h, yy, zz] + [c[0] for c in cyc])
        # outerplanar: every block is an edge, a triangle or a 5-cycle; here checked through an explicit polygon order
        fam_ok &= noncrossing_in_order(adjC, infoC_order(k))
    vals = c_params(exe, big)
    for k in range(1, args.family_k + 1):
        (ia, gaa, ra), (ib, gb, rb), (ic, gc, rc) = vals[3 * (k - 1): 3 * k]
        fam_ok &= ia == ra == k and rb == k and gb == 2 * k - 1 and rc == k and ic == 2 * k - 1
        rows.append("k=%d: A(n=%d) iota=%d rho=%d; B(n=%d) gamma=%d rho=%d; C(n=%d) iota=%d rho=%d" % (k, 4 * k, ia, ra, 7 * k - 3, gb, rb, 6 * k - 3, ic, rc))
        for (n_, E_), (i_, g_, r_) in zip(big[3 * (k - 1): 3 * k], vals[3 * (k - 1): 3 * k]):
            if n_ <= args.family_py_n:
                adj_ = make_adj(n_, E_)
                fam_ok &= (iota(adj_), gamma(adj_), rho(adj_)) == (i_, g_, r_)
    check(fam_ok, "families of section 7")
    say("  Section 7 (l.288-318): families A, B, C for k = 1..%d: orders, MOP / outerplanar, every neighbourhood and distance statement of the text, and the values (C program; Python too for n <= %d): %s"
        % (args.family_k, args.family_py_n, fam_ok))
    for row in rows:
        say("    " + row)


def named_b():
    """the five named rooted graphs of section 5, without the edge ab; roots 0 (a) and 1 (b)"""
    def S(X, Y):
        n1, e1 = X
        n2, e2 = Y
        total = n1 + n2 - 1
        map1 = [0, 2] + list(range(3, n1 + 1))
        map2 = [2, 1] + list(range(n1 + 1, total))
        adj = glue(n1, e1 + [(0, 1)], map1, n2, e2 + [(0, 1)], map2, total)
        return total, edges_of(adj)
    e = (2, [])
    T = S(e, e)
    W = S(T, T)
    return {"e": e, "T": T, "W": W, "X1": S(e, W), "X2": S(W, e)}


def family_a(k):
    # polygon x1, y1, ..., xk, yk triangulated as a fan from x1 (any MOP on these vertices is allowed; for k = 1 the edge)
    xs = [2 * i for i in range(k)]
    ys = [2 * i + 1 for i in range(k)]
    E = set()
    m = 2 * k
    for i in range(m):
        if m > 2 or i == 0:
            E.add(tuple(sorted((i, (i + 1) % m))))
    for j in range(2, m - 1):
        E.add((0, j))
    info = []
    nxt = m
    for i in range(k):
        u, w = nxt, nxt + 1
        nxt += 2
        E |= {(xs[i], u), (ys[i], u), (xs[i], w), (u, w)}
        info.append((xs[i], ys[i], u, w))
    return nxt, sorted(E), info


def family_b(k):
    b, c0, y, z = 0, 1, 2, 3
    E = [(c0, b), (c0, y), (y, b), (y, z), (z, b)]
    cs = [c0]
    gad = []
    nxt = 4
    for i in range(1, k):
        c, p, q, r, s, u, v = range(nxt, nxt + 7)
        nxt += 7
        cp = cs[-1]
        E += [(p, r), (r, s), (p, s), (u, p), (u, s), (v, s), (v, r), (q, p), (q, r), (cp, q), (cp, p), (c, p), (c, cp), (c, b)]
        gad.append((p, q, r, s, u, v))
        cs.append(c)
    return nxt, [tuple(sorted(e)) for e in E], (b, y, z, cs, gad)


def family_c(k):
    h, y, z = 0, 1, 2
    E = [(h, y), (y, z), (h, z)]
    cyc = []
    nxt = 3
    for i in range(1, k):
        cv = list(range(nxt, nxt + 5))
        ci = nxt + 5
        nxt += 6
        E += [(cv[j], cv[(j + 1) % 5]) for j in range(5)] + [(ci, h), (ci, cv[0])]
        cyc.append((ci, cv[0], cv))
    return nxt, [tuple(sorted(e)) for e in E], (h, y, z, cyc)


def infoC_order(k):
    order = [0, 1, 2]
    nxt = 3
    for i in range(1, k):
        cv = list(range(nxt, nxt + 5))
        ci = nxt + 5
        nxt += 6
        order += [ci] + cv
    return order


# ----------------------------------------------------------------------------------------
# Part 4: the finite conditions, the tables of section 8, and the induction claims on small graphs
# ----------------------------------------------------------------------------------------
def load_profiles(data, key, cost_states):
    out = []
    for p in data[key]:
        F = {(x, y): p["cost"][i][j] for i, x in enumerate(cost_states) for j, y in enumerate(cost_states) if p["cost"][i][j] is not None}
        R = {(x, y): p["pack"][i][j] for i, x in enumerate(Q_STATES) for j, y in enumerate(Q_STATES) if p["pack"][i][j] is not None}
        assert len(p["cost"]) == len(cost_states) and len(p["pack"]) == 3
        assert all(isinstance(v, int) and not isinstance(v, bool) for v in list(F.values()) + list(R.values()))
        out.append((F, R, p.get("linked")))
    return out


def covers(profile, F, R, s):
    """is the pair of tables (F, R) s-covered by the profile: an integer t with F <= F_p + s t and R >= R_p + t"""
    Fp, Rp = profile[0], profile[1]
    lo, hi = None, None
    for k, v in Fp.items():
        if k not in F:
            return False
        need = -((v - F[k]) // s)  # least t with F[k] <= v + s t
        lo = need if lo is None else max(lo, need)
    for k, v in Rp.items():
        if k not in R:
            return False
        cap = R[k] - v
        hi = cap if hi is None else min(hi, cap)
    if lo is None or hi is None:
        return True
    return lo <= hi


def covering(profiles, F, R, s, linked=None):
    return [i for i, p in enumerate(profiles) if (linked is None or p[2] == linked) and covers(p, F, R, s)]


E_TABLES = None


def e_tables():
    global E_TABLES
    if E_TABLES is None:
        E_TABLES = tables(make_adj(2, [(0, 1)]), 0, 1)
    return E_TABLES


def plus_e(F, R, states=S_STATES):
    fE, gE, rE = e_tables()
    return union_cost(F, fE if states == S_STATES else gE, states), union_pack(R, rE)


def parse_section8(text):
    """the nine profiles and the four matrices printed in PROOF.md section 8"""
    sec = text[text.index("## 8."):text.index("## 9.")]
    profiles = {}
    for m in re.finditer(r"^\| (\d) \| (.*?) \| (.*?) \|$", sec, re.M):
        F = {(a[0], a[1]): int(b) for a, b in re.findall(r"([IDPU]{2}) (-?\d+)", m.group(2))}
        R = {(a[0], a[1]): int(b) for a, b in re.findall(r"([MAZ]{2}) (-?\d+)", m.group(3))}
        profiles[int(m.group(1))] = (F, R)
    mats = {}
    for title in ("Series", "Union", "Hang at a", "Hang at b"):
        start = sec.index("\n" + title + " (row p, column q)")
        rows = re.findall(r"^\| \*\*(\d)\*\* \|((?: \d \|){9})$", sec[start:], re.M)[:9]
        mats[title] = {int(r): [int(x) for x in re.findall(r"\d", body)] for r, body in rows}
    return profiles, mats


def part4(exe, args):
    say("== Part 4: the finite conditions with the reviewer's gluing code, section 8, and the induction claims on small graphs ==")
    data = json.load(open(os.path.join(PROBLEM, "result.json")))
    PA = load_profiles(data, "certificate_a", S_STATES)
    PB = load_profiles(data, "certificate_b", G_STATES)
    PC = load_profiles(data, "certificate_c", S_STATES)
    say("  lists read from result.json: %d, %d, %d profiles (%d of the last are for linked parts)" % (len(PA), len(PB), len(PC), sum(1 for p in PC if p[2])))
    check(all(p[0] and p[1] for p in PA + PB + PC), "no profile has a table that is infinite everywhere (l.152-153)")
    fO, gO, rO = tables(make_adj(2, []), 0, 1)
    fE, gE, rE = e_tables()

    # ---- section 8 as printed
    text = open(os.path.join(PROBLEM, "PROOF.md")).read()
    printed, mats = parse_section8(text)
    same = len(printed) == 9 and all(printed[i + 1] == (PA[i][0], PA[i][1]) for i in range(9))
    check(same, "the nine profiles printed in section 8 are certificate_a of result.json (state order I, D, P, U and M, A, Z)")
    say("  Section 8 (l.326-336): the nine printed profiles equal certificate_a of result.json: %s" % same)
    PP = [(printed[i][0], printed[i][1], None) for i in range(1, 10)]
    bad = 0
    for title, op in (("Series", "series"), ("Union", "union"), ("Hang at a", "hang_a"), ("Hang at b", "hang_b")):
        for p in range(9):
            for q in range(9):
                F, R = combine_a(PP[p], PP[q], op)
                claimed = mats[title][p + 1][q]
                if not covers(PP[claimed - 1], F, R, 1):
                    bad += 1
    check(bad == 0, "every entry of the four matrices of section 8 names a profile that 1-covers the combination")
    check(covers(PP[4], fO, rO, 1), "O is covered by profile 5 (l.324)")
    say("  Section 8 (l.338-392): all 4 x 81 entries name a profile that 1-covers the combination (reviewer's Lemmas 1-3 code): %d wrong; O is 1-covered by profile 5: %s"
        % (bad, covers(PP[4], fO, rO, 1)))

    # ---- conditions (A), l.214-219
    okA0 = True
    for p in PA:
        F, R = plus_e(p[0], p[1])
        j = best([v for k, v in F.items() if "P" not in k], True)
        kk = best(list(R.values()), False)
        okA0 &= j is not None and kk is not None and j <= kk
    okA1 = bool(covering(PA, fO, rO, 1))
    okA2 = True
    nA2 = 0
    for p in PA:
        for q in PA:
            for op in ("series", "union", "hang_a", "hang_b"):
                F, R = combine_a(p, q, op)
                nA2 += 1
                okA2 &= bool(covering(PA, F, R, 1))
    check(okA0 and okA1 and okA2, "conditions (A0)-(A2)")
    say("  Conditions (A), l.214-219: A0 %s, A1 %s, A2 %s (%d combinations)" % (okA0, okA1, okA2, nA2))

    # ---- conditions (B), l.239-244
    nb = named_b()
    NB = {}
    for name, (n, edges) in nb.items():
        f, g, r = tables(make_adj(n, edges), 0, 1)
        NB[name] = (g, r, None)
    # the named tables also follow from O by the formulas (l.232, 235)

    def S_b(X, Y):
        gx, rx = plus_e(X[0], X[1], G_STATES)
        gy, ry = plus_e(Y[0], Y[1], G_STATES)
        return series_cost(gx, gy, G_STATES), series_pack(rx, ry)
    eT = (gO, rO, None)
    okN = S_b(eT, eT) == NB["T"][:2] and S_b(NB["T"], NB["T"]) == NB["W"][:2] and S_b(eT, NB["W"]) == NB["X1"][:2] and S_b(NB["W"], eT) == NB["X2"][:2]
    check(okN, "tables of T, W, X1, X2 by the formulas equal those from the definitions")
    okB0 = True
    for p in PB:
        F, R = plus_e(p[0], p[1], G_STATES)
        j = best([v for k, v in F.items() if "P" not in k], True)
        kk = best(list(R.values()), False)
        okB0 &= j is not None and kk is not None and j <= 2 * kk - 1
    excepted = {("e", "e"), ("T", "T"), ("e", "W"), ("W", "e")}
    okB1 = okB2 = okB3 = True
    nB = 0
    exc_cov = {}
    for X in NB:
        for Y in NB:
            F, R = S_b(NB[X], NB[Y])
            if (X, Y) in excepted:
                exc_cov[(X, Y)] = bool(covering(PB, F, R, 2))
                continue
            nB += 1
            okB1 &= bool(covering(PB, F, R, 2))
    for X in NB:
        for p in PB:
            for F, R in (S_b(NB[X], p), S_b(p, NB[X])):
                nB += 1
                okB2 &= bool(covering(PB, F, R, 2))
    for p in PB:
        for q in PB:
            F, R = S_b(p, q)
            nB += 1
            okB3 &= bool(covering(PB, F, R, 2))
    check(okB0 and okB1 and okB2 and okB3, "conditions (B0)-(B3)")
    say("  Conditions (B), l.239-244: B0 %s, B1 %s, B2 %s, B3 %s (%d combinations); named tables by formula = by definition: %s" % (okB0, okB1, okB2, okB3, nB, okN))
    say("    the four excepted pairs, covered by a profile anyway? %s (X1, X2 must not be: the sun violates the bound)" % exc_cov)
    check(not exc_cov[("e", "W")] and not exc_cov[("W", "e")], "X1 and X2 are not covered by the list")

    # ---- conditions (C), l.272-277
    K2 = tables(make_adj(2, [(0, 1)]), 0, 1)
    P3 = tables(make_adj(3, [(0, 2), (2, 1)]), 0, 1)
    P4 = tables(make_adj(4, [(0, 2), (2, 3), (3, 1)]), 0, 1)
    C5 = tables(make_adj(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]), 0, 1)
    NC = {"K2": (K2[0], K2[2], True), "P3": (P3[0], P3[2], True), "P4": (P4[0], P4[2], True), "C5": (C5[0], C5[2], True)}
    okC0 = True
    for p in PC:
        if p[2]:
            j = best([v for k, v in p[0].items() if "P" not in k], True)
            kk = best(list(p[1].values()), False)
            okC0 &= j is not None and kk is not None and j <= 2 * kk - 1
    okC1 = bool(covering(PC, fO, rO, 2, linked=False))
    six = {("open", "K2", "K2"), ("open", "K2", "P3"), ("open", "P3", "K2"), ("closed", "P3", "P3"), ("closed", "K2", "P4"), ("closed", "P4", "K2")}
    operands = [(name, t) for name, t in NC.items()] + [(i, p) for i, p in enumerate(PC)]
    okC2 = True
    nC = 0
    six_cov = {}
    for nx, X in operands:
        for ny, Y in operands:
            if not X[2] and not Y[2]:
                continue
            Fo, Ro = series_cost(X[0], Y[0]), series_pack(X[1], Y[1])
            Fc, Rc = union_cost(Fo, fE), union_pack(Ro, rE)
            for kind, F, R, linked in (("open", Fo, Ro, bool(X[2] and Y[2])), ("closed", Fc, Rc, True)):
                cov = bool(covering(PC, F, R, 2, linked=linked))
                if (kind, nx, ny) in six:
                    six_cov[(kind, nx, ny)] = cov
                    continue
                nC += 1
                if not cov:
                    okC2 = False
    check(okC0 and okC1 and okC2, "conditions (C0)-(C2)")
    say("  Conditions (C), l.272-277: C0 %s, C1 %s, C2 %s (%d combinations)" % (okC0, okC1, okC2, nC))
    say("    the six excepted results, covered anyway? %s" % six_cov)
    check(not any(six_cov[k] for k in six_cov if k[0] == "closed"), "C5 is not covered by the list")

    # ---- the induction claims themselves, tables from the definitions
    # A: (G - ab; a, b) is 1-covered by a profile of certificate_a, for every connected K4-free chordal graph and every edge, both orders
    t0 = time.time()
    lines, _ = run_c(exe, "chordal", args.ind_a, args.ind_a, 0)
    cnt = bad = 0
    for l in lines:
        if not l.startswith("G "):
            continue
        n, edges, io, ga, rh = parse_g(l)
        if n < 2:
            continue
        for a0, b0 in edges:
            rest = [e for e in edges if e != (a0, b0)]
            for a, b in ((a0, b0), (b0, a0)):
                f, g, r = tables(make_adj(n, rest), a, b)
                cnt += 1
                if not covering(PA, f, r, 1):
                    bad += 1
    check(bad == 0, "induction claim of Theorem A on small graphs")
    say("  Theorem A, induction claim (l.222-223): (G - ab; a, b) is 1-covered by a profile, tables from the definitions: %d rooted graphs (all connected K4-free chordal G of order 2..%d, every edge, both orders), %d not covered. %.0f s"
        % (cnt, args.ind_a, bad, time.time() - t0))

    # B: (M - ab; a, b) is a named graph or 2-covered by a profile of certificate_b
    t0 = time.time()
    lines, _ = run_c(exe, "mop", args.ind_b, args.ind_b)
    cnt = bad = named_seen = 0
    named_tabs = {name: NB[name][:2] for name in NB}
    for l in lines:
        if not l.startswith("G "):
            continue
        n, edges, io, ga, rh = parse_g(l)
        adj = make_adj(n, edges)
        order = polygon_order(adj)
        for i in range(n):
            a0, b0 = order[i], order[(i + 1) % n]
            rest = [e for e in edges if e != tuple(sorted((a0, b0)))]
            for a, b in ((a0, b0), (b0, a0)):
                f, g, r = tables(make_adj(n, rest), a, b)
                cnt += 1
                is_named = n in (3, 5, 6) and rooted_iso_named(n, rest, a, b, nb)
                if is_named:
                    named_seen += 1
                    continue
                if not covering(PB, g, r, 2):
                    bad += 1
    check(bad == 0, "induction claim of Theorem B on small graphs")
    say("  Theorem B, induction claim (l.246-248): (M - ab; a, b) is named or 2-covered, g and r from the definitions: %d rooted graphs (all MOPs of order 3..%d, every outer edge, both orders), %d named, %d not covered. %.0f s"
        % (cnt, args.ind_b, named_seen, bad, time.time() - t0))

    # C: every part is named or 2-covered by a profile with the right flag
    t0 = time.time()
    lines, _ = run_c(exe, "mop", args.ind_c, args.ind_c)
    cnt = bad = named_seen = 0
    seen = set()
    # order 2: K2 and O
    check(bool(covering(PC, fO, rO, 2, linked=False)), "O covered (not linked)")
    for l in lines:
        if not l.startswith("G "):
            continue
        n, edges, io, ga, rh = parse_g(l)
        adj = make_adj(n, edges)
        order = polygon_order(adj)
        for i in range(n):
            a0, b0 = order[i], order[(i + 1) % n]
            for code in range(1 << len(edges)):
                sub = tuple(edges[j] for j in range(len(edges)) if code >> j & 1)
                h = make_adj(n, sub)
                comps = components(h)
                if not all((C >> a0 & 1) or (C >> b0 & 1) for C in comps):
                    continue
                linked = any((C >> a0 & 1) and (C >> b0 & 1) for C in comps)
                for a, b in ((a0, b0), (b0, a0)):
                    key = (n, sub, a, b)
                    if key in seen:
                        continue
                    seen.add(key)
                    cnt += 1
                    if is_named_part(n, sub, a, b):
                        named_seen += 1
                        continue
                    f, g, r = tables(h, a, b)
                    if not covering(PC, f, r, 2, linked=linked):
                        bad += 1
    check(bad == 0, "induction claim of Theorem C on small graphs")
    say("  Theorem C, induction claim (l.279-280): every part is named or 2-covered by a profile with the right linked flag, f and r from the definitions: %d parts (inside all MOPs of order 3..%d, every outer edge, both orders), %d named, %d not covered. %.0f s"
        % (cnt, args.ind_c, named_seen, bad, time.time() - t0))

    # ---- the other example graphs of result.json
    od = data["outerplanar_double"]
    adj = make_adj(od["n"], [tuple(e) for e in od["edges"]])
    okd = is_connected(adj) and noncrossing_in_order(adj, od["order"]) and sorted(od["order"]) == list(range(od["n"])) and gamma(adj) == 4 and rho(adj) == 2
    check(okd, "outerplanar_double")
    say("  result.json outerplanar_double: connected, drawn without crossings on the given cyclic order, n = %d, gamma = %d, rho = %d (definitions): %s" % (od["n"], gamma(adj), rho(adj), okd))
    expr = data["large_mop"]
    if isinstance(expr, dict):
        expr = expr.get("expr") or expr.get("expression") or expr.get("tree")
    val = eval_mop_expr(expr)
    say("  result.json large_mop: read as S(.,.) expression over e: n = %d, gamma = %d, iota = %d, rho = %d by the reviewer's Lemma 0-2 code (formulas, NOT the definitions; the order is too large for subsets)"
        % val)
    check(val == (345, 101, 35, 65), "large_mop: 345 vertices, gamma 101, iota 35, rho 65")


def part5(exe, exe_mop, args):
    say("== Part 5: other statements of RESULT.md and result.json ==")
    lines, t = run_c(exe, "threetree", args.three)
    cls = {}
    bad = {}
    for l in lines:
        if l.startswith("THREETREE") and "classes=" in l:
            f = fields(l)
            cls[int(f["n"])] = int(f["classes"])
        if l.startswith("THREETREE_iota>rho"):
            n = int(l.split()[1])
            bad[n] = bad.get(n, 0) + 1
    say("  3-trees of order 3..%d up to isomorphism: %s; with iota > rho: %s" % (args.three, [cls[n] for n in sorted(cls)], bad))
    if args.three >= 11:
        check(cls.get(11) == 1505 and bad == {11: 2}, "RESULT.md: 1,505 3-trees of order 11, iota > rho for none of order <= 10 and for 2 of order 11")
    lines, t = run_c(exe, "outerclasses", args.outer_classes)
    oc = {}
    for l in lines:
        if l.startswith("VIOL"):
            check(False, l)
        if l.startswith("OUTERCLASSES"):
            f = re.search(r"n=(\d+) classes=(\d+) violC=(\d+) C5=(\d+) gamma>2rho=(\d+) gamma=2rho_with_rho>=2=(\d+) gamma=2rho_with_rho=1=(\d+)", l)
            oc[int(f.group(1))] = tuple(int(x) for x in f.groups()[1:])
    say("  connected outerplanar graphs up to isomorphism, order 3..%d: classes %s; with gamma = 2 rho >= 4: %s; with gamma > 2 rho: %s. %.0f s"
        % (args.outer_classes, [oc[n][0] for n in sorted(oc)], {n: oc[n][4] for n in sorted(oc)}, {n: oc[n][3] for n in sorted(oc)}, t))
    check(all(oc[n][1] == 0 and oc[n][2] == (1 if n == 5 else 0) for n in oc), "C on the connected outerplanar graphs up to isomorphism")
    check(all(oc[n][4] == 0 for n in oc if n <= 9), "RESULT.md: no connected outerplanar graph of order <= 9 has gamma = 2 rho >= 4")
    if 9 in oc:
        check(1 + sum(oc[n][0] for n in range(3, 10)) == 4799, "RESULT.md: 4,799 connected outerplanar graphs with 2 to 9 vertices")
    if 10 in oc:
        check(oc[10][4] == 10, "RESULT.md: 10 connected outerplanar graphs of order 10 with gamma = 2 rho >= 4")
    if 11 in oc:
        check(oc[11][0] == 111604, "RESULT.md: 111,604 connected outerplanar graphs of order 11")
    # gamma <= iota + rho on small MOPs (RESULT.md: holds up to order 15)
    lines, t = run_c(exe_mop, "mop", args.mop)
    worst = {}
    for l in lines:
        if l.startswith("MOP") and "hist(" in l:
            n = int(re.search(r"n=(\d+)", l).group(1))
            worst[n] = max(int(g) - int(i) - int(r) for i, g, r, c in re.findall(r" (\d+),(\d+),(\d+):(\d+)", l))
    check(all(w <= 0 for w in worst.values()), "gamma <= iota + rho for the MOPs listed")
    say("  gamma <= iota + rho for every MOP of order 3..%d (largest gamma - iota - rho per order: %s); RESULT.md says it fails at order 345" % (args.mop, worst))
    # the 345-vertex MOP by a second method that does not use the tables of PROOF.md
    cnt, badf = check_flag_dp(args)
    data = json.load(open(os.path.join(PROBLEM, "result.json")))
    val = flag_dp(parse_expr(data["large_mop"]))
    say("  exact-flag method (no promise states, no splitting rules): equals the definitions on %d random MOPs of order <= %d (%d differ); large_mop: n = %d, gamma = %d, iota = %d, rho = %d"
        % ((cnt, args.flag_n, badf) + val))
    check(val == (345, 101, 35, 65), "large_mop by the exact-flag method: 345 vertices, gamma 101, iota 35, rho 65")
    check(val == eval_mop_expr(data["large_mop"]), "large_mop: the two methods agree")
    # a fan with one more vertex on each path edge: iota = 1, gamma grows
    rows = []
    for m in (3, 5, 7, 9):
        # hub 0, path 1..m, ears m+1..2m-1 on the path edges
        E = [(0, i) for i in range(1, m + 1)] + [(i, i + 1) for i in range(1, m)] + [(i, m + i) for i in range(1, m)] + [(i + 1, m + i) for i in range(1, m)]
        adj = make_adj(2 * m, E)
        check(polygon_order(adj) is not None and iota(adj) == 1, "fan with ears: MOP with iota 1")
        rows.append((2 * m, iota(adj), gamma(adj)))
    say("  fan with one more vertex on each path edge (n, iota, gamma): %s" % rows)
    # two 4-cycles joined by an edge (RESULT.md's description of G'_2; the paper itself was not opened by the reviewer)
    E = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4)]
    adj = make_adj(8, E)
    say("  two 4-cycles joined by one edge: gamma = %d, rho = %d (RESULT.md: gamma 3, not 4 = 2 rho)" % (gamma(adj), rho(adj)))
    check(gamma(adj) == 3 and rho(adj) == 2, "two 4-cycles joined by an edge have gamma 3, rho 2")


# ---- a second way to get gamma, iota, rho of a MOP given as an expression, without the tables of PROOF.md:
# exact flags instead of promises.  A part is the subgraph on one side of a diagonal ab, with the edge ab.
# For every choice of which roots are in the set and of what the non-root vertices do to the roots (exactly),
# the best number of non-root vertices in the set.  The third vertex c of the triangle on ab is then settled
# by going through all cases.
def parse_expr(expr):
    pos = 0

    def rec():
        nonlocal pos
        if expr[pos] == "e":
            pos += 1
            return "e"
        assert expr[pos] == "("
        pos += 1
        x = rec()
        y = rec()
        assert expr[pos] == ")"
        pos += 1
        return (x, y)
    tree = rec()
    assert pos == len(expr)
    return tree


def expr_graph(tree):
    edges = []
    count = [2]

    def rec(t, a, b):
        edges.append((a, b))
        if t == "e":
            return
        c = count[0]
        count[0] += 1
        rec(t[0], a, c)
        rec(t[1], c, b)
    # iterative version is not needed for the small test graphs; the large one is handled by flag_dp only
    rec(tree, 0, 1)
    return count[0], edges


def flag_dp(tree):
    """(n, gamma, iota, rho) of the MOP of an expression (or K2 for "e"), by exact-flag tables; no recursion limit problems (explicit stack)"""
    # post-order
    order, stack = [], [tree]
    while stack:
        t = stack.pop()
        order.append(t)
        if t != "e":
            stack.append(t[0])
            stack.append(t[1])
    memo = {}
    for t in reversed(order):
        if id(t) in memo and t != "e":
            continue
        if t == "e":
            dom = {(ia, ib, 0, 0): 0 for ia in (0, 1) for ib in (0, 1)}
            iso = {(ia, ib, 0, 0, 0, 0): 0 for ia in (0, 1) for ib in (0, 1)}
            pak = {(qa, qb, 0, 0): 0 for qa in (0, 1) for qb in (0, 1)}
            memo[id(t)] = (2, dom, iso, pak)
            continue
        nx, domx, isox, pakx = memo[id(t[0])]  # roots a, c
        ny, domy, isoy, paky = memo[id(t[1])]  # roots c, b
        dom, iso, pak = {}, {}, {}
        # domination: key (in S: a, b; has a non-root neighbour in S: a, b)
        for (ia, ic, da, dcx), vx in domx.items():
            for (ic2, ib, dcy, db), vy in domy.items():
                if ic != ic2:
                    continue
                if not (ic or dcx or dcy or ia or ib):
                    continue  # c is not dominated and never will be
                key = (ia, ib, 1 if (da or ic) else 0, 1 if (db or ic) else 0)
                val = vx + vy + ic
                if val < dom.get(key, 10 ** 9):
                    dom[key] = val
        # isolation: key (in S: a, b; non-root neighbour in S: a, b; has a non-root neighbour outside N[S]: a, b)
        for (ia, ic, da, dcx, ua, ucx), vx in isox.items():
            for (ic2, ib, dcy, db, ucy, ub), vy in isoy.items():
                if ic != ic2:
                    continue
                c_cov = ic or dcx or dcy or ia or ib
                if not c_cov and (ucx or ucy):
                    continue  # an edge at c with both ends outside N[S]
                key = (ia, ib, 1 if (da or ic) else 0, 1 if (db or ic) else 0, 1 if (ua or not c_cov) else 0, 1 if (ub or not c_cov) else 0)
                val = vx + vy + ic
                if val < iso.get(key, 10 ** 9):
                    iso[key] = val
        # packing: key (in Q: a, b; number of non-root neighbours in Q: a, b)
        for (qa, qc, ca, ccx), vx in pakx.items():
            for (qc2, qb, ccy, cb), vy in paky.items():
                if qc != qc2:
                    continue
                if qc + ccx + ccy + qa + qb > 1:
                    continue  # two members of Q in N[c]
                key = (qa, qb, ca + qc, cb + qc)
                if key[2] > 1 or key[3] > 1:
                    continue
                val = vx + vy + qc
                if val > pak.get(key, -1):
                    pak[key] = val
        memo[id(t)] = (nx + ny - 1, dom, iso, pak)
    n, dom, iso, pak = memo[id(tree)]
    gam = min(v + ia + ib for (ia, ib, da, db), v in dom.items() if (ia or da or ib) and (ib or db or ia))
    best_i = 10 ** 9
    for (ia, ib, da, db, ua, ub), v in iso.items():
        a_cov = ia or da or ib
        b_cov = ib or db or ia
        if not a_cov and (ua or not b_cov):
            continue
        if not b_cov and (ub or not a_cov):
            continue
        best_i = min(best_i, v + ia + ib)
    rh = max(v + qa + qb for (qa, qb, ca, cb), v in pak.items() if qa + ca + qb <= 1 and qb + cb + qa <= 1)
    return n, gam, best_i, rh


def random_expr(rng, leaves):
    if leaves == 1:
        return "e"
    k = rng.randint(1, leaves - 1)
    return (random_expr(rng, k), random_expr(rng, leaves - k))


def check_flag_dp(args):
    rng = random.Random(args.seed + 5)
    bad = cnt = 0
    for trial in range(args.flag_trials):
        tree = random_expr(rng, rng.randint(1, args.flag_n - 1))
        n, edges = expr_graph(tree)
        adj = make_adj(n, sorted(set(edges)))
        cnt += 1
        if flag_dp(tree) != (n, gamma(adj), iota(adj), rho(adj)):
            bad += 1
    check(bad == 0, "the exact-flag method agrees with the definitions on random small MOPs")
    return cnt, bad


def combine_a(p, q, op):
    fE, gE, rE = e_tables()
    Fq, Rq = union_cost(q[0], fE), union_pack(q[1], rE)
    if op == "series":
        Fp, Rp = union_cost(p[0], fE), union_pack(p[1], rE)
        return series_cost(Fp, Fq), series_pack(Rp, Rq)
    if op == "union":
        return union_cost(p[0], q[0]), union_pack(p[1], q[1])
    if op == "hang_a":
        return hang_cost(p[0], Fq), hang_pack(p[1], Rq)
    if op == "hang_b":
        return mirror(hang_cost(mirror(p[0]), Fq)), mirror(hang_pack(mirror(p[1]), Rq))
    raise ValueError(op)


def rooted_iso_named(n, edges, a, b, nb):
    Eset = {tuple(sorted(e)) for e in edges}
    for name, (m, ne) in nb.items():
        if m != n or len(ne) != len(Eset):
            continue
        others = [v for v in range(n) if v not in (a, b)]
        for perm in itertools.permutations(others):
            mp = {0: a, 1: b}
            for i, v in enumerate(perm):
                mp[i + 2] = v
            if {tuple(sorted((mp[u], mp[v]))) for u, v in ne} == Eset:
                return name
    return None


def is_named_part(n, edges, a, b):
    adj = make_adj(n, edges)
    deg = [bin(x).count("1") for x in adj]
    if n == 2:
        return len(edges) == 1
    if n in (3, 4):
        return is_connected(adj) and len(edges) == n - 1 and max(deg) <= 2 and deg[a] == 1 and deg[b] == 1
    if n == 5:
        return is_c5(adj) and bool(adj[a] >> b & 1)
    return False


def eval_mop_expr(expr):
    """expression over e with (XY) = S(X, Y); returns (n, gamma, iota, rho) of the MOP = result + edge ab"""
    fO, gO, rO = tables(make_adj(2, []), 0, 1)
    pos = 0

    def parse():
        nonlocal pos
        if expr[pos] == "e":
            pos += 1
            return (2, fO, gO, rO)
        assert expr[pos] == "("
        pos += 1
        X = parse()
        Y = parse()
        assert expr[pos] == ")"
        pos += 1
        fx, rx = plus_e(X[1], X[3])
        gx, _ = plus_e(X[2], X[3], G_STATES)
        fy, ry = plus_e(Y[1], Y[3])
        gy, _ = plus_e(Y[2], Y[3], G_STATES)
        return (X[0] + Y[0] - 1, series_cost(fx, fy), series_cost(gx, gy, G_STATES), series_pack(rx, ry))
    n, f, g, r = parse()
    assert pos == len(expr)
    f2, r2 = plus_e(f, r)
    g2, _ = plus_e(g, r, G_STATES)
    return (n, min(v for k, v in g2.items() if "P" not in k), min(v for k, v in f2.items() if "P" not in k), max(r2.values()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", default="1,2,3,4,5")
    ap.add_argument("--workdir", default=os.environ.get("TMPDIR", "/tmp"))
    ap.add_argument("--seed", type=int, default=20261224)
    # part 1
    ap.add_argument("--py-mop-burnside", type=int, default=11)
    ap.add_argument("--py-aut", type=int, default=10)
    ap.add_argument("--py-filter", type=int, default=5)
    ap.add_argument("--c-filter", type=int, default=6)
    # part 2
    ap.add_argument("--mop", type=int, default=15)
    ap.add_argument("--chordal", type=int, default=11)
    ap.add_argument("--twotree", type=int, default=12)
    ap.add_argument("--outer", type=int, default=8)
    ap.add_argument("--py-dump-mop", type=int, default=10)
    ap.add_argument("--py-dump-chordal", type=int, default=8)
    ap.add_argument("--py-dump-twotree", type=int, default=9)
    ap.add_argument("--random-count", type=int, default=300)
    ap.add_argument("--random-nmin", type=int, default=14)
    ap.add_argument("--random-nmax", type=int, default=26)
    ap.add_argument("--climb", type=int, default=20)
    # part 3
    ap.add_argument("--lemma0-n", type=int, default=5)
    ap.add_argument("--lemma-k", type=int, default=4)
    ap.add_argument("--lemma-total", type=int, default=8, help="k1 + k2 above which gluings are sampled")
    ap.add_argument("--lemma-sample", type=int, default=1000, help="of 1000 gluings above --lemma-total, how many are tested")
    ap.add_argument("--lemma4-trials", type=int, default=300)
    ap.add_argument("--struct-n", type=int, default=8)
    ap.add_argument("--struct-mop", type=int, default=10)
    ap.add_argument("--parts-n", type=int, default=6)
    ap.add_argument("--family-k", type=int, default=4)
    ap.add_argument("--family-py-n", type=int, default=13)
    # part 4
    ap.add_argument("--ind-a", type=int, default=8)
    ap.add_argument("--ind-b", type=int, default=10)
    ap.add_argument("--three", type=int, default=11)
    ap.add_argument("--flag-trials", type=int, default=400)
    ap.add_argument("--flag-n", type=int, default=13)
    ap.add_argument("--outer-classes", type=int, default=9)
    ap.add_argument("--ind-c", type=int, default=6)
    args = ap.parse_args()
    t0 = time.time()
    exe = build_c(args.workdir)
    exe_mop = build_c(args.workdir, 15)
    parts = set(args.part.split(","))
    if "1" in parts:
        part1(exe, args)
    if "2" in parts:
        part2(exe, exe_mop, args)
    if "3" in parts:
        part3(exe, args)
    if "4" in parts:
        part4(exe, args)
    if "5" in parts:
        part5(exe, exe_mop, args)
    for note in NOTES:
        say("NOTE: " + note)
    say("total %.0f s" % (time.time() - t0))
    if FAILS:
        say("FAILED CHECKS (%d):" % len(FAILS))
        for f in FAILS:
            say("  - " + f)
        return 1
    say("ALL CHECKS PASSED (no counterexample in the ranges above; this is evidence for the theorems, and a test of the proof's formulas, not a proof)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
