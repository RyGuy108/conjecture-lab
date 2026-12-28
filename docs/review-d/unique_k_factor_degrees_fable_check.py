#!/usr/bin/env python3
"""Independent check of problems/unique_k_factor_degrees/PROOF.md (review copy, account D).

Imports nothing from the repository. Everything is computed from the definitions:
k-factors and f-factors are counted by exhaustive search, alternating closed trails are searched
as trails, the constructions of sections 5 and 6 are built from the text of the proof (not from
search.py) and their degrees and factors are counted.  Arithmetic is exact (int, Fraction).
networkx is used only for (a) the atlas of graphs with at most 7 vertices, (b) bridges of large
graphs, (c) a perfect-matching test in Tutte's gadget graph as a second way to decide whether a
k-factor avoiding a given edge exists.

Run:  uv run python docs/review-d/unique_k_factor_degrees_fable_check.py [path to another record]
"""

from __future__ import annotations

import json
import random
import sys
import time
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

import networkx as nx

sys.setrecursionlimit(200000)
T0 = time.time()
CHECKS = 0
FAILS: list[str] = []
NOTES: list[str] = []


def ok(cond: bool, msg: str) -> bool:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        if len(FAILS) <= 60:
            print("  FAIL:", msg, flush=True)
    return bool(cond)


def note(msg: str) -> None:
    NOTES.append(msg)
    print("  note:", msg, flush=True)


def stamp(title: str) -> None:
    print(f"[{time.time() - T0:7.1f}s] {title}   (checks so far {CHECKS}, failures {len(FAILS)})", flush=True)


# ---------------------------------------------------------------- coloured graphs

R, B = "R", "B"
Adj = list  # list of dicts: neighbour -> colour


def new_graph(n: int = 0) -> Adj:
    return [dict() for _ in range(n)]


def new_vertex(adj: Adj) -> int:
    adj.append({})
    return len(adj) - 1


def add(adj: Adj, u: int, v: int, c: str) -> None:
    if u == v or v in adj[u]:
        raise AssertionError(f"edge {u}-{v} would be a loop or a double edge")
    adj[u][v] = c
    adj[v][u] = c


def cut(adj: Adj, u: int, v: int) -> None:
    del adj[u][v]
    del adj[v][u]


def clone(adj: Adj) -> Adj:
    return [dict(a) for a in adj]


def red(adj: Adj, v: int) -> int:
    return sum(1 for c in adj[v].values() if c == R)


def blue(adj: Adj, v: int) -> int:
    return sum(1 for c in adj[v].values() if c == B)


def colours(adj: Adj, v: int) -> set:
    return set(adj[v].values())


def edge_list(adj: Adj) -> list:
    return [(u, v, c) for u in range(len(adj)) for v, c in adj[u].items() if u < v]


def induced(adj: Adj, verts) -> tuple[Adj, list]:
    verts = sorted(verts)
    pos = {v: i for i, v in enumerate(verts)}
    out = new_graph(len(verts))
    for v in verts:
        for w, c in adj[v].items():
            if w in pos:
                out[pos[v]][pos[w]] = c
    return out, verts


def component_of(adj: Adj, start: int, banned_edge=None) -> set:
    seen = {start}
    stack = [start]
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if w not in seen and banned_edge not in ((v, w), (w, v)):
                seen.add(w)
                stack.append(w)
    return seen


def components(adj: Adj) -> list:
    seen: set = set()
    out = []
    for v in range(len(adj)):
        if v not in seen:
            c = component_of(adj, v)
            seen |= c
            out.append(c)
    return out


def bridges_naive(adj: Adj) -> list:
    """Definition: an edge whose removal separates its ends."""
    return [(u, v) for u, v, _ in edge_list(adj) if v not in component_of(adj, u, banned_edge=(u, v))]


def bridges_any(adj: Adj) -> list:
    if len(adj) <= 40:
        return bridges_naive(adj)
    g = nx.Graph()
    g.add_edges_from((u, v) for u, v, _ in edge_list(adj))
    return list(nx.bridges(g))


def eliminate(adj: Adj) -> int:
    """(E): delete, again and again, bridges and vertices that see only one colour. Number of edges left."""
    adj = clone(adj)
    changed = True
    while changed:
        changed = False
        stack = [v for v in range(len(adj)) if len(colours(adj, v)) == 1]
        while stack:
            v = stack.pop()
            if len(colours(adj, v)) == 1:
                for w in list(adj[v]):
                    cut(adj, v, w)
                    stack.append(w)
                changed = True
        for u, v in bridges_any(adj):
            cut(adj, u, v)
            changed = True
    return sum(len(a) for a in adj) // 2


# ---------------------------------------------------------------- factors, from the definition


class Budget(Exception):
    pass


def count_factors(n: int, edges: list, f: list, cap: int = 2) -> int:
    """Number of sets of edges with exactly f(v) edges at every vertex v, counted one by one, at most cap."""
    order = sorted(edges)
    need = list(f)
    avail = [0] * n
    for u, v in order:
        avail[u] += 1
        avail[v] += 1
    if any(need[v] < 0 or need[v] > avail[v] for v in range(n)):
        return 0
    m = len(order)
    count = 0

    def rec(i: int) -> None:
        nonlocal count
        if count >= cap:
            return
        if i == m:
            count += 1
            return
        u, v = order[i]
        avail[u] -= 1
        avail[v] -= 1
        if need[u] <= avail[u] and need[v] <= avail[v]:
            rec(i + 1)
        if count < cap and need[u] >= 1 and need[v] >= 1:
            need[u] -= 1
            need[v] -= 1
            if need[u] <= avail[u] and need[v] <= avail[v]:
                rec(i + 1)
            need[u] += 1
            need[v] += 1
        avail[u] += 1
        avail[v] += 1

    rec(0)
    return count


def count_factors_prop(n: int, edges: list, f: list, cap: int = 2, budget: int = 400000):
    """The same number, by search with forced moves (a vertex that needs none or all of its open edges).
    Returns (count, nodes); raises Budget when the search is too long."""
    m = len(edges)
    inc = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        inc[u].append(i)
        inc[v].append(i)
    status = [-1] * m
    need = list(f)
    avail = [len(x) for x in inc]
    trail: list = []
    count = 0
    nodes = 0

    def assign(i: int, val: int) -> None:
        status[i] = val
        trail.append(i)
        u, v = edges[i]
        avail[u] -= 1
        avail[v] -= 1
        if val:
            need[u] -= 1
            need[v] -= 1

    def undo(to: int) -> None:
        while len(trail) > to:
            i = trail.pop()
            val = status[i]
            status[i] = -1
            u, v = edges[i]
            avail[u] += 1
            avail[v] += 1
            if val:
                need[u] += 1
                need[v] += 1

    def propagate(queue: list) -> bool:
        while queue:
            v = queue.pop()
            if need[v] < 0 or need[v] > avail[v]:
                return False
            if avail[v] == 0:
                continue
            if need[v] == 0:
                val = 0
            elif need[v] == avail[v]:
                val = 1
            else:
                continue
            for i in inc[v]:
                if status[i] == -1:
                    assign(i, val)
                    a, b = edges[i]
                    queue.append(b if a == v else a)
        return True

    def parity_ok() -> bool:
        # in every connected part of the open edges the numbers still needed have an even sum
        seen = [False] * n
        for s in range(n):
            if seen[s] or avail[s] == 0:
                continue
            total = 0
            seen[s] = True
            stack = [s]
            while stack:
                v = stack.pop()
                total += need[v]
                for i in inc[v]:
                    if status[i] == -1:
                        a, b = edges[i]
                        w = b if a == v else a
                        if not seen[w]:
                            seen[w] = True
                            stack.append(w)
            if total % 2:
                return False
        return True

    def rec() -> None:
        nonlocal count, nodes
        nodes += 1
        if nodes > budget:
            raise Budget()
        if not parity_ok():
            return
        best, size = -1, 10**9
        for v in range(n):
            if 0 < avail[v] < size:
                best, size = v, avail[v]
        if best == -1:
            if all(x == 0 for x in need):
                count += 1
            return
        i = next(j for j in inc[best] if status[j] == -1)
        for val in (1, 0):
            mark = len(trail)
            assign(i, val)
            u, w = edges[i]
            if propagate([u, w]):
                rec()
            undo(mark)
            if count >= cap:
                return

    if not propagate(list(range(n))):
        return 0, nodes
    rec()
    return count, nodes


def red_factor_count(adj: Adj, cap: int = 2) -> int:
    """Number of f-factors for f = red degree (so at least 1), small graphs."""
    return count_factors(len(adj), [(u, v) for u, v, _ in edge_list(adj)], [red(adj, v) for v in range(len(adj))], cap)


def has_act(adj: Adj) -> bool:
    """Definition of section 1: a closed walk without repeated edge that changes colour at every step, also at its start."""
    edges = edge_list(adj)
    inc = [[] for _ in adj]
    for i, (u, v, c) in enumerate(edges):
        inc[u].append((i, v, c))
        inc[v].append((i, u, c))
    used = [False] * len(edges)

    def walk(start: int, cur: int, first: str, last: str) -> bool:
        for i, w, c in inc[cur]:
            if used[i] or c == last:
                continue
            if w == start and c != first:
                return True
            used[i] = True
            found = walk(start, w, first, c)
            used[i] = False
            if found:
                return True
        return False

    for s in range(len(adj)):
        for i, w, c in inc[s]:
            used[i] = True
            found = walk(s, w, c, c)
            used[i] = False
            if found:
                return True
    return False


def has_factor_by_matching(n: int, edges: list, f: list) -> bool:
    """Tutte's gadget: an f-factor exists iff the gadget graph has a perfect matching (networkx blossom)."""
    inc = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        inc[u].append(i)
        inc[v].append(i)
    if any(f[v] < 0 or f[v] > len(inc[v]) for v in range(n)):
        return False
    g = nx.Graph()
    for i, (u, v) in enumerate(edges):
        g.add_edge(("e", i, u), ("e", i, v))
    for v in range(n):
        for j in range(len(inc[v]) - f[v]):
            for i in inc[v]:
                g.add_edge(("d", v, j), ("e", i, v))
    if g.number_of_nodes() == 0:
        return True
    match = nx.max_weight_matching(g, maxcardinality=True)
    return 2 * len(match) == g.number_of_nodes()


# ---------------------------------------------------------------- section 1 and 2 on small graphs


def two_edge_connected(adj: Adj) -> bool:
    return len(component_of(adj, 0)) == len(adj) and not bridges_naive(adj)


def leaf_blocks(adj: Adj, comp: set) -> list:
    """Leaf blocks of a component, from the definition: classes of 'joined by a path without bridge' that are
    joined to the rest by exactly one edge.  Returns (block, x', y, colour of e)."""
    br = {(u, v) for u, v in bridges_naive(adj) if u in comp} | {(v, u) for u, v in bridges_naive(adj) if u in comp}
    seen: set = set()
    out = []
    for s in sorted(comp):
        if s in seen:
            continue
        block = {s}
        stack = [s]
        while stack:
            v = stack.pop()
            for w in adj[v]:
                if w not in block and (v, w) not in br:
                    block.add(w)
                    stack.append(w)
        seen |= block
        leaving = [(v, w) for v in block for w in adj[v] if w not in block]
        if len(leaving) == 1:
            x, y = leaving[0]
            out.append((block, x, y, adj[x][y]))
    return out


def check_leaf_blocks(adj: Adj, comp: set, where: str) -> int:
    """Section 2, second paragraph, for a connected coloured graph without alternating closed trail in which every
    vertex sees both colours.  Returns the number of leaf blocks."""
    blocks = leaf_blocks(adj, comp)
    ok(len(blocks) >= 2, f"{where}: fewer than two leaf blocks")
    for block, x, y, c in blocks:
        ok(len(block) > 1, f"{where}: leaf block with one vertex")
        sub, verts = induced(adj, block)
        pos = {v: i for i, v in enumerate(verts)}
        ok(not bridges_naive(sub) and len(component_of(sub, 0)) == len(sub), f"{where}: leaf block not connected and bridgeless")
        ok(all(len(colours(sub, pos[v])) == 2 for v in block if v != x), f"{where}: a vertex of B other than x' does not see both colours in B")
        inside = colours(sub, pos[x])
        ok(len(inside) == 1, f"{where}: x' sees {inside} in B")
        if c == R:
            ok(red(adj, x) == 1 and inside == {B}, f"{where}: type (R) fails")
        else:
            ok(inside == {R} and all(red(sub, pos[v]) == red(adj, v) for v in block), f"{where}: type (B) fails")
    return len(blocks)


def all_colourings(n: int):
    pairs = list(combinations(range(n), 2))
    for cols in product((None, R, B), repeat=len(pairs)):
        adj = new_graph(n)
        for (u, v), c in zip(pairs, cols):
            if c:
                adj[u][v] = c
                adj[v][u] = c
        yield adj


def w(q: Fraction, r: int) -> Fraction:
    """w(r) = q + q^2 + ... + q^r, from the definition."""
    return sum((q**i for i in range(1, r + 1)), Fraction(0))


QTABLE = {6: "1.6", 7: "1.82", 8: "1.7", 9: "1.8", 10: "1.8", 11: "1.9", 12: "1.9", 13: "1.9", 14: "1.95", 15: "1.97"}
QTABLE = {k: Fraction(v) for k, v in QTABLE.items()}
WCACHE: dict = {}


def wk(k: int, r: int) -> Fraction:
    if (k, r) not in WCACHE:
        WCACHE[(k, r)] = w(QTABLE[k], r)
    return WCACHE[(k, r)]


STATS = {"lemmaB": 0, "lemmaC": 0, "lemmaB_tight": 0, "lemmaC_min": 10**9, "leaf": 0, "jw": 0}


def lemma_instances(adj: Adj, x: int) -> bool:
    """Hypotheses of Lemma B on (H, x), except the bound on the red degrees and 'no alternating closed trail'."""
    return red(adj, x) >= 1 and blue(adj, x) == 0 and all(blue(adj, v) >= 1 for v in range(len(adj)) if v != x)


def check_lemmas_on(adj: Adj, where: str, ks=(6, 7, 8, 9), lemma_c: bool = True) -> None:
    """Lemma B (for the k given, q from the table) and Lemma C for every admissible x.  adj must have no alternating closed trail."""
    n = len(adj)
    reds = [red(adj, v) for v in range(n)]
    top = max(reds, default=0)
    for x in range(n):
        if not lemma_instances(adj, x):
            continue
        if lemma_c and top <= 4:
            t = sum(4 - r for r in reds)
            STATS["lemmaC"] += 1
            STATS["lemmaC_min"] = min(STATS["lemmaC_min"], t)
            ok(t >= 4 and t % 2 == 0, f"{where}: Lemma C fails, T(H) = {t}, x = {x}, graph {edge_list(adj)}")
        for k in ks:
            if top > k:
                continue
            total = sum(wk(k, k - reds[v]) for v in range(n) if v != x)
            STATS["lemmaB"] += 1
            STATS["lemmaB_tight"] += total == wk(k, k - 1)
            ok(total >= wk(k, k - 1), f"{where}: Lemma B fails for k = {k}, x = {x}, graph {edge_list(adj)}")


def section_small() -> None:
    stamp("sections 1, 2: all coloured graphs with at most 5 vertices; (1), (E), (JW), Lemmas B and C")
    counted = 0
    for n in (2, 3, 4, 5):
        for adj in all_colourings(n):
            counted += 1
            unique = red_factor_count(adj) == 1
            left = eliminate(adj)
            # (1): unique f-factor (f = red degree) iff no alternating closed trail; the trail search itself for n <= 4
            # and for a sample of n = 5 (it is the slow part)
            if n <= 4 or counted % 7 == 0:
                ok(unique == (not has_act(adj)), f"(1) fails on {edge_list(adj)}")
            # (E): emptied => unique.   Converse (uses (JW)): unique => emptied.
            ok(left > 0 or unique, f"(E) fails on {edge_list(adj)}")
            ok(left == 0 or not unique, f"converse of (E), which follows from (JW), fails on {edge_list(adj)}")
            # (JW) in the coloured form
            if all(len(colours(adj, v)) == 2 for v in range(n)) and two_edge_connected(adj):
                STATS["jw"] += 1
                ok(not unique, f"(JW) fails on {edge_list(adj)}")
            if unique:
                check_lemmas_on(adj, f"all graphs, n = {n}")
    note(f"{counted} coloured graphs with 2..5 vertices; (JW) applied to {STATS['jw']} of them")


def grow(rng: random.Random, size: int, cap: int, p_red: float) -> Adj:
    """A coloured graph that (E) empties, built by the deletions of (E) in reverse; red degrees at most cap."""
    adj = new_graph()
    comp: list = []
    while len(adj) < size:
        parts = sorted(set(comp))
        if len(parts) >= 2 and rng.random() < 0.3:
            a, b = rng.sample(parts, 2)
            c = R if rng.random() < p_red else B
            ua = [v for v in range(len(adj)) if comp[v] == a and (c == B or red(adj, v) < cap)]
            ub = [v for v in range(len(adj)) if comp[v] == b and (c == B or red(adj, v) < cap)]
            if ua and ub:
                add(adj, rng.choice(ua), rng.choice(ub), c)  # a bridge at the time it is added
                comp = [a if x == b else x for x in comp]
                continue
        c = R if rng.random() < p_red else B
        cand = [v for v in range(len(adj)) if c == B or red(adj, v) < cap]
        most = min(len(cand), cap if c == R else 5)
        chosen = rng.sample(cand, rng.randint(0, most))
        v = new_vertex(adj)
        comp.append(v)
        for u in chosen:
            add(adj, v, u, c)
            old = comp[u]
            comp = [v if x == old else x for x in comp]
        comp[v] = v
    return adj


def grow_nested(rng: random.Random, cap: int, p_red: float, limit: int = 26) -> Adj:
    """As grow, but nested: several parts are joined by bridges into a tree, then vertices that see one colour are
    added on top (which may close cycles through the bridges), and so on.  The order of building, reversed, is an
    order of deletions for (E)."""
    adj = new_graph()

    def colour_for(vs: list) -> str:
        return R if rng.random() < p_red else B

    def free(vs: list, c: str) -> list:
        return [v for v in vs if c == B or red(adj, v) < cap]

    def compound(depth: int) -> list:
        if depth == 0 or len(adj) >= limit:
            return [new_vertex(adj)]
        parts = [compound(depth - 1) for _ in range(rng.randint(1, 3))]
        verts = list(parts[0])
        for part in parts[1:]:
            c = colour_for(verts)
            a, b = free(verts, c), free(part, c)
            if a and b:
                add(adj, rng.choice(a), rng.choice(b), c)  # a bridge now
            verts += part
        for _ in range(rng.randint(0, 3)):
            if len(adj) >= limit:
                break
            c = colour_for(verts)
            cand = free(verts, c)
            chosen = rng.sample(cand, rng.randint(0, min(len(cand), 4 if c == B else min(cap, 4))))
            v = new_vertex(adj)
            for u in chosen:
                add(adj, v, u, c)
            verts.append(v)
        return verts

    compound(rng.randint(2, 4))
    return adj


def section_random() -> None:
    stamp("sections 1 to 4: random graphs (6 to 8 vertices by definition; grown graphs up to 16 vertices)")
    rng = random.Random(20261227)
    # (a) random coloured graphs with 6, 7, 8 vertices: everything from the definition
    done = 0
    for _ in range(26000):
        n = rng.choice((6, 6, 7, 7, 8))
        density = rng.choice((0.25, 0.35, 0.5, 0.7))
        adj = new_graph(n)
        for u, v in combinations(range(n), 2):
            if rng.random() < density:
                add(adj, u, v, R if rng.random() < 0.5 else B)
        if len(edge_list(adj)) > 16:
            continue
        done += 1
        unique = red_factor_count(adj) == 1
        left = eliminate(adj)
        ok(left > 0 or unique, f"(E) fails on {edge_list(adj)}")
        ok(left == 0 or not unique, f"converse of (E) (from (JW)) fails on {edge_list(adj)}")
        if done % 5 == 0:
            ok(unique == (not has_act(adj)), f"(1) fails on {edge_list(adj)}")
        for comp in components(adj):
            if len(comp) > 1 and all(len(colours(adj, v)) == 2 for v in comp):
                sub, _ = induced(adj, comp)
                if not bridges_naive(sub):
                    STATS["jw"] += 1
                    ok(red_factor_count(sub) >= 2, f"(JW) fails on {edge_list(sub)}")
                elif unique:
                    STATS["leaf"] += 1
                    check_leaf_blocks(adj, comp, "random graph")
        if unique:
            check_lemmas_on(adj, "random graph")
    note(f"{done} random graphs with 6..8 vertices and at most 16 edges")
    # (b) grown graphs: no alternating closed trail by construction (checked again by (E) and, when small, by counting)
    for round_ in range(9000):
        cap = rng.choice((4, 4, 6, 7, 8, 9))
        adj = grow(rng, rng.randint(5, 16), cap, rng.choice((0.5, 0.65, 0.8)))
        ok(eliminate(adj) == 0, "a grown graph is not emptied by (E)")
        if len(edge_list(adj)) <= 18:
            ok(red_factor_count(adj) == 1, f"a grown graph has a second factor: {edge_list(adj)}")
        for comp in components(adj):
            if len(comp) > 1 and all(len(colours(adj, v)) == 2 for v in comp):
                STATS["leaf"] += 1
                check_leaf_blocks(adj, comp, "grown graph")
        # Lemma B / C on the largest admissible induced subgraph around each x
        for x in range(len(adj)):
            if red(adj, x) == 0 or blue(adj, x) > 0:
                continue
            keep = set(range(len(adj)))
            while True:
                drop = {v for v in keep if v != x and not any(c == B and u in keep for u, c in adj[v].items())}
                if not drop:
                    break
                keep -= drop
            sub, verts = induced(adj, keep)
            px = verts.index(x)
            if lemma_instances(sub, px):
                reds = [red(sub, v) for v in range(len(sub))]
                if cap == 4:
                    t = sum(4 - r for r in reds)
                    STATS["lemmaC"] += 1
                    STATS["lemmaC_min"] = min(STATS["lemmaC_min"], t)
                    ok(t >= 4 and t % 2 == 0, f"grown graph: Lemma C fails, T = {t}: {edge_list(sub)}")
                else:
                    total = sum(wk(cap, cap - reds[v]) for v in range(len(sub)) if v != px)
                    STATS["lemmaB"] += 1
                    STATS["lemmaB_tight"] += total == wk(cap, cap - 1)
                    ok(total >= wk(cap, cap - 1), f"grown graph: Lemma B fails for k = {cap}: {edge_list(sub)}")
    # (c) cores: delete, again and again, vertices that do not see both colours (the rest is a subgraph, so it has no
    #     alternating closed trail); its components are the graphs C of section 2.  Also the two statements that the
    #     proofs of (i) draw from the leaf blocks: W(C) >= 2 w(k - 1), and for k = 4 the sum of 4 - red is at least 6.
    cores = 0
    for round_ in range(60000):
        cap = rng.choice((4, 4, 6, 7, 8))
        adj = grow_nested(rng, cap, rng.choice((0.45, 0.6, 0.75)))
        if round_ % 50 == 0:
            ok(eliminate(adj) == 0, "a nested grown graph is not emptied by (E)")
        keep = set(range(len(adj)))
        while True:
            drop = {v for v in keep if len({c for u, c in adj[v].items() if u in keep}) < 2}
            if not drop:
                break
            keep -= drop
        if not keep:
            continue
        sub, _ = induced(adj, keep)
        for comp in components(sub):
            cores += 1
            STATS["leaf"] += 1
            nb = check_leaf_blocks(sub, comp, "core of a grown graph")
            STATS["blocks"] = STATS.get("blocks", 0) + nb
            for block, x, y, c in leaf_blocks(sub, comp):
                STATS["type" + c] = STATS.get("type" + c, 0) + 1
            reds = [red(sub, v) for v in comp]
            if cap == 4:
                t = sum(4 - r for r in reds)
                STATS["core4_min"] = min(STATS.get("core4_min", 10**9), t)
                ok(t >= 6, f"core, k = 4: the sum of 4 - red over C is {t} < 6")
            else:
                total = sum(wk(cap, cap - r) for r in reds)
                STATS["coreB"] = STATS.get("coreB", 0) + 1
                ok(total >= 2 * wk(cap, cap - 1), f"core, k = {cap}: W(C) < 2 w(k - 1)")
    note(f"{cores} components C (connected, every vertex sees both colours, no alternating closed trail): {STATS.get('blocks', 0)} leaf blocks, "
         f"{STATS.get('typeR', 0)} of type (R) and {STATS.get('typeB', 0)} of type (B); least sum of 4 - red for k = 4: {STATS.get('core4_min')}")
    # (d) Lemma B with equality: x - v red, v joined in blue to a red complete graph on k + 1 vertices
    for k in QTABLE:
        adj = new_graph(k + 3)
        add(adj, 0, 1, R)
        for u in range(2, k + 3):
            add(adj, 1, u, B)
        for u, v in combinations(range(2, k + 3), 2):
            add(adj, u, v, R)
        ok(eliminate(adj) == 0 and lemma_instances(adj, 0), f"tight example for Lemma B, k = {k}: hypotheses")
        total = sum(wk(k, k - red(adj, v)) for v in range(1, k + 3))
        ok(total == wk(k, k - 1), f"tight example for Lemma B, k = {k}: the sum is not w(k - 1)")
    note(f"leaf-block paragraph checked on {STATS['leaf']} components; Lemma B on {STATS['lemmaB']} pairs (H, x), "
         f"{STATS['lemmaB_tight']} with equality; Lemma C on {STATS['lemmaC']} pairs, least T(H) seen {STATS['lemmaC_min']}")


# ---------------------------------------------------------------- section 3: the numbers


def floor_log2(k: int) -> int:
    s = 0
    while 2 ** (s + 1) <= k:
        s += 1
    return s


def iroot(x: int, s: int) -> int:
    """Largest integer a with a^s <= x."""
    lo, hi = 0, 1
    while hi**s <= x:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid**s <= x:
            lo = mid
        else:
            hi = mid
    return lo


def section_numbers() -> None:
    stamp("section 3: the identity for w, convexity, the table of q, and (2) for k >= 16")
    for q in (Fraction(3, 2), Fraction(8, 5), Fraction(197, 100), Fraction(11, 10)):
        for r in range(0, 12):
            ok(q**r == 1 + (1 - 1 / q) * w(q, r), f"q^r = 1 + (1 - 1/q) w(r) fails for q = {q}, r = {r}")
            if r >= 1:
                ok(w(q, r) - w(q, r - 1) == q**r, "w(r) - w(r - 1) = q^r fails")
                ok(w(q, r) == q * (q**r - 1) / (q - 1), "closed form of w fails")
        for d in range(1, 12):
            for r in range(0, d + 1):
                ok(w(q, r) <= Fraction(r, d) * w(q, d), f"w(r) <= (r/d) w(d) fails for q = {q}, r = {r}, d = {d}")
    rows = []
    for k, q in QTABLE.items():
        s = floor_log2(k)
        first = (2 / q - 1) * w(q, k - 1)
        left, right = k * w(q, k - 1 - s), 2 * w(q, k - 1)
        ok(1 < q < 2, f"table: q out of range for k = {k}")
        ok(first >= k, f"table, first part of (2) fails for k = {k}: {float(first):.4f} < {k}")
        ok(left < right, f"table, second part of (2) fails for k = {k}")
        # the bound that the pair (2) gives is sharp in the sense of the proof: with d = k - s it must not work
        rows.append(f"k={k} q={q} s={s}: (2/q-1)w(k-1)={float(first):.3f}>={k}; k*w(k-1-s)={float(left):.2f} < 2w(k-1)={float(right):.2f}")
    for row in rows:
        print("    " + row)
    # k >= 16, q = (k/2)^(1/s) is irrational in general: enclose it between a = A/2^P and b = (A+1)/2^P
    big = list(range(16, 401)) + [511, 512, 513, 1000, 1023, 1024, 1025]
    for k in big:
        s = floor_log2(k)
        ok(s >= 4 and 2**s <= k <= 2 ** (s + 1) - 1, f"range of s for k = {k}")
        P = k + 48
        A = iroot(k << (s * P - 1), s)  # A^s <= (k/2) 2^(sP) < (A+1)^s
        Bq = A + 1
        ok(A**s * 2 <= (k << (s * P)) < Bq**s * 2, f"enclosure of q for k = {k}")
        one = 1 << P
        ok(one < A and Bq <= 2 * one, f"1 < q < 2 for k = {k}")
        # 2^(3/4) <= 2^(1 - 1/s) <= q:  a^(4s) >= 2^(3s) is implied by q^s = k/2 >= 2^(s-1) and s >= 4; check q^4 >= 8 directly
        ok(k**4 >= 8**s * 2**4, f"q >= 2^(3/4) for k = {k}")  # (k/2)^4 >= 8^s  <=>  q^(4s) >= 2^(3s)
        # 2 - q >= 1/(sk)   <=>   (2 - 1/(sk))^s >= k/2
        ok(Fraction(2 * s * k - 1, s * k) ** s >= Fraction(k, 2), f"2 - q >= 1/(sk) fails for k = {k}")

        def scaled_w(num: int, r: int) -> int:
            """w(r) * 2^(P r) for q = num / 2^P (Horner, integers)."""
            h = 0
            for i in range(r):
                h = num * ((1 << (P * i)) + h)
            return h

        wa_big = scaled_w(A, k - 1)  # lower bound of w(k - 1), scale 2^(P(k-1))
        wb_small = scaled_w(Bq, k - 1 - s)  # upper bound of w(k - 1 - s), scale 2^(P(k-1-s))
        # second part of (2): k w(k-1-s) < 2 w(k-1)
        ok((k * wb_small) << (P * s) < 2 * wa_big, f"second part of (2) fails for k = {k}")
        # first part of (2): (2/q - 1) w(k-1) >= k; lower bound (2 - b)/b * w_a(k-1)
        ok((2 * one - Bq) * wa_big >= (k * Bq) << (P * (k - 1)), f"first part of (2) fails for k = {k}")
    for k in range(16, 5001):
        s = floor_log2(k)
        # the chain of the proof: q^(k-1) >= 2^(3(k-1)/4) >= k^2 log k + 1 >= s k^2 + 1, with log k < s + 1
        ok(2 ** (3 * (k - 1)) >= ((s + 1) * k * k + 1) ** 4, f"2^(3(k-1)/4) >= k^2 log k + 1 fails for k = {k}")
    ok(2435**4 <= 2**45 < 2436**4, "2^(45/4) is not between 2435 and 2436")
    ok(16 * 16 * 4 + 1 == 1025, "k^2 log k + 1 for k = 16")
    ok(168**4 < 2**3 * 100**4, "2^(3/4) > 1.68")
    note(f"(2) checked with exact enclosures of q for {len(big)} values of k from 16 to 1025")


# ---------------------------------------------------------------- a graph with given degrees


def havel_hakimi(deg: list):
    left = {v: d for v, d in enumerate(deg) if d > 0}
    if any(d < 0 for d in deg):
        return None
    out = []
    while left:
        v = max(left, key=lambda u: (left[u], u))
        d = left.pop(v)
        rest = sorted(left, key=lambda u: (-left[u], u))
        if len(rest) < d:
            return None
        for u in rest[:d]:
            out.append((v, u))
            left[u] -= 1
            if left[u] == 0:
                del left[u]
    return out


def realised(deg: list, edges) -> bool:
    if edges is None:
        return False
    got = [0] * len(deg)
    seen = set()
    for u, v in edges:
        if u == v or (min(u, v), max(u, v)) in seen:
            return False
        seen.add((min(u, v), max(u, v)))
        got[u] += 1
        got[v] += 1
    return got == list(deg)


def section_degree_sequences() -> None:
    stamp("section 5: 'p numbers between 0 and p - 1 with at most two neighbouring values and an even sum are degrees of a graph'")
    cases = 0
    for p in range(1, 41):
        for low in range(0, p):
            for a in range(0, p + 1):  # a entries equal to low + 1
                if a and low + 1 > p - 1:
                    continue
                seq = [low + 1] * a + [low] * (p - a)
                if sum(seq) % 2:
                    continue
                cases += 1
                ok(realised(seq, havel_hakimi(seq)), f"no graph found with degrees {seq}")
    note(f"{cases} sequences with p <= 40, each realised by a graph whose degrees were counted")


# ---------------------------------------------------------------- section 5, built from the text


def fill_set(adj: Adj, k: int, senders: list, hub: int, where: str) -> list:
    """A new set Q, all of it joined to hub in blue; senders = [(vertex, number of red edges into Q)];
    the ends are spread evenly, going round; inside, a red graph brings every red degree of Q to k."""
    senders = [(x, c) for x, c in senders if c > 0]
    m = sum(c for _, c in senders)
    p = max([k + 1] + [c for _, c in senders])
    while True:
        got = [0] * p
        place = 0
        targets = []
        for x, c in senders:
            for i in range(c):
                targets.append((x, (place + i) % p))
                got[(place + i) % p] += 1
            place += c
        needed = [k - g for g in got]
        if (p * k - m) % 2 == 0 and min(needed) >= 0:
            break
        p += 1
    # the claims of the paragraph "Such a graph exists"
    ok(len(set(needed)) <= 2 and max(needed) - min(needed) <= 1, f"{where}: needed degrees {sorted(set(needed))} are not two neighbouring values")
    ok(max(needed) <= k <= p - 1 and min(needed) >= 0, f"{where}: needed degrees out of range")
    ok(sum(needed) == p * k - m and sum(needed) % 2 == 0, f"{where}: sum of needed degrees")
    if k % 2 == 0:
        ok(m % 2 == 0, f"{where}: k even but m = {m} is odd")
    inner = havel_hakimi(needed)
    ok(realised(needed, inner), f"{where}: no red graph inside Q")
    q = [new_vertex(adj) for _ in range(p)]
    for a, b in inner or []:
        add(adj, q[a], q[b], R)
    for x, i in targets:
        add(adj, x, q[i], R)
    for v in q:
        add(adj, hub, v, B)
    return q


def build_section5(k: int):
    s = floor_log2(k)
    N = 2**s
    adj = new_graph()
    term = [new_vertex(adj) for _ in range(N)]
    D = [new_vertex(adj) for _ in range(k - s)]
    for d in D:
        for t in term:
            add(adj, d, t, R)
    senders = [[] for _ in range(N)]
    xs = []  # xs[j][b] = the vertex of block b of level j
    for j in range(s):
        size = 2**j
        row = []
        for b in range(N // size):
            x = new_vertex(adj)
            row.append(x)
            for t in term[b * size : (b + 1) * size]:
                add(adj, x, t, R)
            if j == 1:
                senders[b * size].append((x, 1))
                senders[b * size + 1].append((x, k - 3))
            else:
                senders[b * size].append((x, k - size))
        for b in range(0, len(row), 2):
            add(adj, row[b], row[b + 1], B)
        xs.append(row)
    for d in D:
        senders[0].append((d, k - N))
    Q = [fill_set(adj, k, senders[i], term[i], f"section 5, k = {k}, terminal {i}") for i in range(N)]
    return adj, term, D, xs, Q


def check_section5(k: int, heavy: bool) -> Adj:
    s = floor_log2(k)
    adj, term, D, xs, Q = build_section5(k)
    n = len(adj)
    where = f"section 5, k = {k}"
    ok(all(red(adj, v) == k for v in range(n)), f"{where}: not all red degrees are k")
    deg = [len(a) for a in adj]
    ok(sorted(v for v in range(n) if deg[v] == k) == sorted(D), f"{where}: the vertices of degree k are not exactly D")
    ok(deg.count(k) == k - s and min(deg) == k and max(deg) > k, f"{where}: n_k = {deg.count(k)}, expected {k - s}")
    ok(all(blue(adj, v) == 0 for v in D) and all(blue(adj, v) >= 1 for v in range(n) if v not in set(D)), f"{where}: who sees blue")
    ok(all(blue(adj, x) == 1 for row in xs for x in row), f"{where}: an x has not exactly one blue edge")
    # the deletions, in the order of the text; every statement of the paragraph "Uniqueness" is tested when it is used
    g = clone(adj)

    def remove_vertex(v: int) -> None:
        for u in list(g[v]):
            cut(g, v, u)

    for d in D:
        ok(colours(g, d) <= {R}, f"{where}: a vertex of D sees blue when deleted")
        remove_vertex(d)

    def level(j: int, b: int) -> None:
        """The block b of size 2^(j+1): its two vertices x of level j."""
        a, c = xs[j][2 * b], xs[j][2 * b + 1]
        ok(g[a].get(c) == B, f"{where}: no blue edge between the two x of level {j}")
        ok(c not in component_of(g, a, banned_edge=(a, c)), f"{where}: the blue edge of level {j}, block {b} is not a bridge when its turn comes")
        cut(g, a, c)
        for x in (a, c):
            ok(colours(g, x) == {R}, f"{where}: an x of level {j} does not see only red when deleted")
            remove_vertex(x)
        if j > 0:
            level(j - 1, 2 * b)
            level(j - 1, 2 * b + 1)

    level(s - 1, 0)
    for i, t in enumerate(term):
        ok(colours(g, t) == {B}, f"{where}: a terminal does not see only blue after all levels")
        remove_vertex(t)
        ok(all(colours(g, v) <= {R} for v in Q[i]), f"{where}: Q_w is not all red after its terminal")
        for v in Q[i]:
            remove_vertex(v)
    ok(sum(len(a) for a in g) == 0, f"{where}: edges are left after the deletions of the text")
    if heavy:
        ok(eliminate(adj) == 0, f"{where}: (E) in any order does not empty the graph")
    return adj


def uniqueness_by_search(adj: Adj, k: int, where: str, budget: int = 400000) -> str:
    """Count the k-factors themselves (definition).  Returns a word for the report."""
    edges = [(u, v) for u, v, _ in edge_list(adj)]
    try:
        count, nodes = count_factors_prop(len(adj), edges, [k] * len(adj), cap=2, budget=budget)
    except Budget:
        return "search too long"
    ok(count == 1, f"{where}: {count} k-factors found by search (0 or at least 2)")
    return f"exactly {count} k-factor by search ({nodes} nodes)"


def uniqueness_by_matching(adj: Adj, k: int, where: str, limit_seconds: float) -> str:
    """For every red edge e: is there a k-factor without e?  (Tutte gadget, perfect matching.)"""
    start = time.time()
    edges = [(u, v) for u, v, _ in edge_list(adj)]
    reds = [(u, v) for u, v, c in edge_list(adj) if c == R]
    ok(has_factor_by_matching(len(adj), edges, [k] * len(adj)), f"{where}: the matching test finds no k-factor at all")
    done = 0
    for e in reds:
        if time.time() - start > limit_seconds:
            return f"matching test stopped after {done} of {len(reds)} red edges (time)"
        rest = [x for x in edges if x != e]
        ok(not has_factor_by_matching(len(adj), rest, [k] * len(adj)), f"{where}: a k-factor without the red edge {e} exists")
        done += 1
    return f"no k-factor avoids any of the {done} red edges (matching test)"


def section_five() -> list:
    stamp("section 5: the graphs with n_k = k - floor(log k), built from the text, k = 4..24 and 31, 32, 33, 40")
    built = {}
    sizes = []
    for k in list(range(4, 25)) + [31, 32, 33, 40]:
        adj = check_section5(k, heavy=k <= 12 or k in (16, 17, 32))
        sizes.append((k, len(adj), len(edge_list(adj))))
        if k <= 12:
            built[k] = adj
    print("    (k, vertices, edges): " + ", ".join(str(x) for x in sizes))
    return [built, sizes]


def section_five_factors(built: dict) -> None:
    stamp("section 5: k-factors of these graphs counted from the definition (k = 4, 5, 6, 7), matching test (k = 4)")
    for k in (4, 5, 6, 7):
        print(f"    k = {k}: " + uniqueness_by_search(built[k], k, f"section 5, k = {k}"), flush=True)
    print("    k = 4: " + uniqueness_by_matching(built[4], 4, "section 5, k = 4", 40.0), flush=True)
    # Lemma B and Lemma C on the parts of these graphs under one x (H = x and everything below it)
    for k, adj in built.items():
        s = floor_log2(k)
        _, term, D, xs, Q = build_section5(k)  # same numbering (the construction is deterministic)
        # the two bounds for W in the proof of (i), on G' = G - D with d = k - s (where they must not contradict)
        rest, _ = induced(adj, set(range(len(adj))) - set(D))
        d = k - s
        lacking = [k - red(rest, v) for v in range(len(rest))]
        ok(max(lacking) <= d and sum(lacking) <= k * d, f"section 5, k = {k}: the numbers k - red in G - D")
        if k in QTABLE:
            W = sum(wk(k, r) for r in lacking)
            ok(2 * wk(k, k - 1) <= W <= k * wk(k, d), f"section 5, k = {k}: 2w(k-1) <= W <= k w(d) fails on G - D")
        if k == 4:
            ok(sum(lacking) >= 8, "section 5, k = 4: the sum of 4 - red over G - D is below 8")
        if k <= 7:
            # G - D is a graph C of section 2: connected, every vertex sees both colours; its leaf blocks
            ok(len(components(rest)) == 1 and all(len(colours(rest, v)) == 2 for v in range(len(rest))), f"section 5, k = {k}: G - D")
            nb = check_leaf_blocks(rest, set(range(len(rest))), f"section 5, k = {k}, G - D")
            ok(nb == 2 and all(c == B for _, _, _, c in leaf_blocks(rest, set(range(len(rest))))), f"section 5, k = {k}: G - D should have two leaf blocks of type (B)")
        for j in range(s):
            size = 2**j
            for b, x in enumerate(xs[j]):
                verts = {x}
                for i in range(b * size, (b + 1) * size):
                    verts.add(term[i])
                    verts |= set(Q[i])
                for jj in range(j):
                    verts |= set(xs[jj][b * size // 2**jj : (b + 1) * size // 2**jj])
                sub, vs = induced(adj, verts)
                px = vs.index(x)
                ok(lemma_instances(sub, px), f"section 5, k = {k}: the part under an x of level {j} does not fit Lemma B")
                reds = [red(sub, v) for v in range(len(sub))]
                if k == 4:
                    t = sum(4 - r for r in reds)
                    STATS["lemmaC"] += 1
                    STATS["lemmaC_min"] = min(STATS["lemmaC_min"], t)
                    ok(t >= 4 and t % 2 == 0, f"Lemma C fails on a part of the graph for k = 4 (T = {t})")
                elif k in QTABLE:
                    total = sum(wk(k, k - reds[v]) for v in range(len(sub)) if v != px)
                    STATS["lemmaB"] += 1
                    STATS["lemmaB_tight"] += total == wk(k, k - 1)
                    ok(total >= wk(k, k - 1), f"Lemma B fails on a part of the graph for k = {k}, level {j}")


# ---------------------------------------------------------------- section 6, built from the text

STEPS = {
    3: "2+2>11 11+2>1 1+11>",
    5: "4+4>33 33+4>322 322+4>3211 3211+4>321 321+33>2221 2221+4>3111 3111+4>32 32+321>2211 2211+4>311 311+32>221 "
    "221+32>2111 2111+4>31 31+221>211 211+31>21 21+211>11 31+311>22 211+22>111 11+111>",
}


def multiset(text: str) -> tuple:
    return tuple(sorted((int(c) for c in text), reverse=True))


def lowering(before: list, after: tuple, k: int):
    """All ways to lower some of the numbers (each by exactly 1, each number at most once) and to leave out zeros
    so that 'after' arises; returns the positions for one of them, or None."""
    for t in range(0, min(k, len(before)) + 1):
        for chosen in combinations(range(len(before)), t):
            new = [before[i] - (1 if i in chosen else 0) for i in range(len(before))]
            if tuple(sorted((x for x in new if x > 0), reverse=True)) == after:
                return list(chosen)
    return None


class Piece:
    def __init__(self, root, opened, hub, verts, parts=None, extra=None):
        self.root, self.opened, self.hub, self.verts = root, opened, hub, verts
        self.parts = parts  # None for a start piece, else (first, second)
        self.extra = extra or []  # the set Q (start) or Q' (merge)


def build_section6(k: int):
    adj = new_graph()
    plan = {}
    for step in STEPS[k].split():
        left, result = step.split(">")
        a, b = left.split("+")
        ok(multiset(result) not in plan, f"section 6, k = {k}: type {result!r} is made twice")
        plan[multiset(result)] = (multiset(a), multiset(b))
    start = (k - 1,)
    hub_sets: dict = {}
    first_of_type: dict = {}
    order_made = []

    def start_piece() -> Piece:
        x, wv = new_vertex(adj), new_vertex(adj)
        add(adj, x, wv, R)
        q = [new_vertex(adj) for _ in range(k + 1)]
        for a, b in combinations(q, 2):
            ia, ib = q.index(a), q.index(b)
            matched = ia % 2 == 0 and ib == ia + 1 and ib <= k - 2  # perfect matching on q[0..k-2]
            if not matched:
                add(adj, a, b, R)
        for v in q[: k - 1]:
            add(adj, x, v, R)
        for v in q:
            add(adj, wv, v, B)
        hub_sets.setdefault(wv, []).append(q)
        return Piece(x, {wv: k - 1}, wv, [x, wv, *q], None, q)

    def make(kind: tuple) -> Piece:
        if kind == start:
            piece = start_piece()
        else:
            ok(kind in plan, f"section 6, k = {k}: type {kind} is used but never made")
            p1, p2 = make(plan[kind][0]), make(plan[kind][1])
            opened = list(p1.opened.items()) + list(p2.opened.items())
            chosen = lowering([d for _, d in opened], kind, k)
            ok(chosen is not None, f"section 6, k = {k}: step {plan[kind]} -> {kind} is not a lowering of at most k numbers by 1")
            chosen = chosen or []
            t = len(chosen)
            ok(t <= k, f"section 6, k = {k}: step to {kind} lowers {t} numbers")
            add(adj, p1.root, p2.root, B)
            x = new_vertex(adj)
            new_open = dict(opened)
            for i in chosen:
                v = opened[i][0]
                add(adj, x, v, R)
                new_open[v] -= 1
            new_open = {v: d for v, d in new_open.items() if d > 0}
            q = []
            if k - t > 0:
                q = fill_set(adj, k, [(x, k - t)], p1.hub, f"section 6, k = {k}, set Q' for type {kind}")
                hub_sets[p1.hub].append(q)
            piece = Piece(x, new_open, p1.hub, [x, *q, *p1.verts, *p2.verts], (p1, p2), q)
        if kind not in first_of_type:
            first_of_type[kind] = piece
            order_made.append(kind)
            check_piece(adj, piece, kind, k, hub_sets)
        return piece

    a, b = make(()), make(())
    add(adj, a.root, b.root, B)
    return adj, a, b, hub_sets, order_made


def empty_piece(g: Adj, piece: Piece, hub_sets: dict, where: str, own: set) -> None:
    """The deletions of the text for a piece.  'own' = vertices of the outermost piece being emptied (sets that hang on
    a hub but belong to a larger piece are left alone, as they are not there when the piece is taken by itself)."""

    def remove_vertex(v: int) -> None:
        for u in list(g[v]):
            cut(g, v, u)

    x = piece.root
    ok(colours(g, x) == {R}, f"{where}: a root does not see only red when deleted")
    remove_vertex(x)
    if piece.parts is None:
        hub = piece.hub
        ok(colours(g, hub) == {B}, f"{where}: the vertex w of a start piece (a hub) does not see only blue when deleted")
        remove_vertex(hub)
        for q in hub_sets[hub]:
            if q and q[0] in own:
                ok(all(colours(g, v) <= {R} for v in q), f"{where}: a set that hung on a hub is not all red after the hub")
                for v in q:
                    remove_vertex(v)
    else:
        p1, p2 = piece.parts
        ok(g[p1.root].get(p2.root) == B, f"{where}: no blue edge between the old roots")
        ok(p2.root not in component_of(g, p1.root, banned_edge=(p1.root, p2.root)), f"{where}: the blue edge between the old roots is not a bridge after the new root is deleted")
        cut(g, p1.root, p2.root)
        empty_piece(g, p1, hub_sets, where, own)
        empty_piece(g, p2, hub_sets, where, own)


def check_piece(adj: Adj, piece: Piece, kind: tuple, k: int, hub_sets: dict) -> None:
    """The definition of 'piece of type S', on the subgraph that the piece is."""
    where = f"section 6, k = {k}, piece of type {kind}"
    sub, verts = induced(adj, piece.verts)
    pos = {v: i for i, v in enumerate(verts)}
    ok(len(set(piece.verts)) == len(piece.verts), f"{where}: a vertex is listed twice")
    root = pos[piece.root]
    ok(red(sub, root) == k and blue(sub, root) == 0, f"{where}: the root")
    ok(all(blue(sub, v) >= 1 for v in range(len(sub)) if v != root), f"{where}: a vertex other than the root sees no blue")
    lacking = sorted((k - red(sub, v) for v in range(len(sub)) if red(sub, v) != k), reverse=True)
    ok(tuple(lacking) == kind, f"{where}: the missing red degrees are {lacking}")
    ok(sorted(piece.opened.values(), reverse=True) == lacking and all(k - red(sub, pos[v]) == d for v, d in piece.opened.items()), f"{where}: the open vertices")
    ok(all(1 <= d <= k - 1 for d in lacking), f"{where}: a number outside 1..k-1")
    ok(piece.hub in pos, f"{where}: the hub is not in the piece")
    g = clone(sub)
    renamed = rename_piece(piece, pos)
    sets = {pos[h]: [[pos[v] for v in q if v in pos] for q in qs] for h, qs in hub_sets.items() if h in pos}
    empty_piece(g, renamed, sets, where, set(range(len(sub))))
    ok(sum(len(a) for a in g) == 0, f"{where}: not emptied by the deletions of the text")
    if len(sub) <= 400:
        ok(eliminate(sub) == 0, f"{where}: not emptied by (E)")
    if len(edge_list(sub)) <= 60:
        cnt, _ = count_factors_prop(len(sub), [(u, v) for u, v, _ in edge_list(sub)], [red(sub, v) for v in range(len(sub))], cap=2, budget=10**6)
        ok(cnt == 1, f"{where}: {cnt} factors with the red degrees (by search)")


def rename_piece(piece: Piece, pos: dict) -> Piece:
    parts = None if piece.parts is None else (rename_piece(piece.parts[0], pos), rename_piece(piece.parts[1], pos))
    return Piece(pos[piece.root], {pos[v]: d for v, d in piece.opened.items()}, pos[piece.hub], [pos[v] for v in piece.verts], parts, [pos[v] for v in piece.extra])


def section_six() -> dict:
    stamp("section 6: the pieces and the final graphs for k = 3 and k = 5, built from the text")
    out = {}
    for k in (3, 5):
        adj, a, b, hub_sets, made = build_section6(k)
        where = f"section 6, k = {k}, final graph"
        n = len(adj)
        deg = [len(x) for x in adj]
        ok(all(red(adj, v) == k for v in range(n)), f"{where}: red degrees")
        ok(all(blue(adj, v) >= 1 for v in range(n)), f"{where}: a vertex sees no blue")
        ok(deg.count(k) == 0 and min(deg) == k + 1, f"{where}: least degree {min(deg)}, n_k = {deg.count(k)}")
        g = clone(adj)
        ok(b.root not in component_of(g, a.root, banned_edge=(a.root, b.root)), f"{where}: the last blue edge is not a bridge")
        cut(g, a.root, b.root)
        everything = set(range(n))
        empty_piece(g, a, hub_sets, where, everything)
        empty_piece(g, b, hub_sets, where, everything)
        ok(sum(len(x) for x in g) == 0, f"{where}: not emptied by the deletions of the text")
        ok(eliminate(adj) == 0, f"{where}: not emptied by (E)")
        most_sets = max(len(v) for v in hub_sets.values())
        print(f"    k = {k}: {len(made)} types made, in the order {[''.join(map(str, t)) or '{}' for t in made]}")
        print(f"    k = {k}: final graph with {n} vertices, {len(edge_list(adj))} edges, least degree {min(deg)}, n_k = {deg.count(k)}; a hub carries up to {most_sets} sets")
        out[k] = adj
    return out


# ---------------------------------------------------------------- the Theorem, part (i), on all small graphs


def paths_and_cycles(n: int, top: int):
    """All graphs on n vertices with all degrees at most 2, up to isomorphism (top = largest component allowed)."""

    def parts(left: int, most: int):
        if left == 0:
            yield []
            return
        for size in range(min(left, most), 0, -1):
            for rest in parts(left - size, size):
                yield [size, *rest]

    for sizes in parts(n, top):
        for closed in product((False, True), repeat=len(sizes)):
            if any(c and s < 3 for s, c in zip(sizes, closed)):
                continue
            if any(sizes[i] == sizes[i + 1] and closed[i] < closed[i + 1] for i in range(len(sizes) - 1)):
                continue
            edges, start = [], 0
            for s, c in zip(sizes, closed):
                edges += [(start + i, start + i + 1) for i in range(s - 1)]
                if c:
                    edges.append((start, start + s - 1))
                start += s
            yield edges


def degree3_graphs_8():
    """Every graph on 8 vertices with all degrees at most 3 (with repetitions): a graph of the atlas on 7 vertices
    with degrees at most 3 and one more vertex with at most 3 neighbours."""
    for g in nx.graph_atlas_g():
        if g.number_of_nodes() != 7 or max((d for _, d in g.degree()), default=0) > 3:
            continue
        base = [tuple(sorted(e)) for e in g.edges()]
        deg = [g.degree(v) for v in range(7)]
        for t in range(0, 4):
            for nb in combinations(range(7), t):
                if all(deg[v] < 3 for v in nb):
                    yield base + [(v, 7) for v in nb]


def section_theorem() -> None:
    stamp("Theorem (i) on all graphs with few vertices: k = 4 (n = 6, 7, 8), k = 6 (n = 8, 9), k = 7 (n = 9, 10), k = 8 (n = 10, 11); k = 3, 5 for contrast")
    for k, n, source in ((4, 6, "pc"), (4, 7, "pc"), (4, 8, "atlas"), (6, 8, "pc"), (6, 9, "pc"), (7, 9, "pc"), (7, 10, "pc"), (8, 10, "pc"), (8, 11, "pc"),
                         (3, 5, "pc"), (3, 6, "pc"), (5, 7, "pc"), (5, 8, "pc")):
        s = floor_log2(k)
        graphs = paths_and_cycles(n, 2 if n == k + 2 else n) if source == "pc" else degree3_graphs_8()
        seen = unique = 0
        least = None
        for missing in graphs:
            gone = set(missing)
            edges = [e for e in combinations(range(n), 2) if e not in gone]
            deg = [0] * n
            for u, v in edges:
                deg[u] += 1
                deg[v] += 1
            if min(deg) < k or max(deg) == k:
                continue
            seen += 1
            # k-factors of G correspond one to one to their complements in G; count the k-factors themselves
            if count_factors(n, edges, [k] * n, cap=2) != 1:
                continue
            unique += 1
            nk = deg.count(k)
            least = nk if least is None else min(least, nk)
            if k not in (1, 2, 3, 5):
                ok(nk >= k - s, f"Theorem (i) fails: k = {k}, n = {n}, n_k = {nk}, missing edges {missing}")
            else:
                ok(True, "")
        print(f"    k = {k}, n = {n}: {seen} graphs that are not k-regular with least degree >= k, {unique} with exactly one k-factor, least n_k = {least} (bound {k - s})", flush=True)


# ---------------------------------------------------------------- the record of the repository, as data


CLAIMED = [(3, 72, 161, 4, 0), (4, 32, 87, 4, 2), (5, 4668, 15311, 6, 0), (6, 42, 157, 6, 4), (7, 48, 204, 7, 5), (8, 99, 475, 8, 5)]


def section_record(path: Path) -> None:
    stamp(f"the recorded graphs ({path.name}, read as data), with this file's own code")
    record = json.loads(path.read_text())
    rows = []
    for entry in record:
        k, n = entry["k"], entry["vertices"]
        adj = new_graph(n)
        for c, key in ((R, "red"), (B, "blue")):
            for v, later in enumerate(entry[key]):
                for u in later:
                    add(adj, v, u, c)
        where = f"record, k = {k}"
        deg = [len(a) for a in adj]
        ok(all(red(adj, v) == k for v in range(n)), f"{where}: red degrees")
        ok(deg.count(k) == entry["degree_k"], f"{where}: degree_k")
        ok(eliminate(adj) == 0, f"{where}: not emptied by (E)")
        rows.append((k, n, sum(deg) // 2, min(deg), deg.count(k)))
        word = ""
        if n <= 50:
            word = uniqueness_by_search(adj, k, where)
        if k == 3:
            word = uniqueness_by_search(adj, k, where) + "; " + uniqueness_by_matching(adj, k, where, 60.0)
        if word:
            print(f"    k = {k}: {word}", flush=True)
        if k in (3, 5):
            hubs = [v for v in range(n) if blue(adj, v) > 1]
            print(f"    k = {k}: {n} vertices; vertices with more than one blue edge: {len(hubs)}, with blue degrees {sorted(set(blue(adj, v) for v in hubs))}")
    ok(rows == CLAIMED, f"the record gives {rows}, claims.toml says {CLAIMED}")


def self_test() -> None:
    stamp("self-test of this file's tools (they must be able to fail)")
    # K4 with a red perfect matching: three perfect matchings, so not unique
    k4 = new_graph(4)
    for u, v in combinations(range(4), 2):
        add(k4, u, v, R if (u, v) in ((0, 1), (2, 3)) else B)
    ok(red_factor_count(k4, cap=10) == 3, "self-test: K4 has 3 perfect matchings")
    ok(has_act(k4), "self-test: K4 has an alternating closed trail")
    ok(eliminate(k4) > 0, "self-test: (E) must not empty K4")
    ok(count_factors_prop(4, [(u, v) for u, v, _ in edge_list(k4)], [1] * 4, cap=10)[0] == 3, "self-test: search with forced moves on K4")
    ok(count_factors(6, list(combinations(range(6), 2)), [4] * 6, cap=100) == 15, "self-test: K6 has 15 four-factors")
    ok(count_factors_prop(6, list(combinations(range(6), 2)), [4] * 6, cap=100)[0] == 15, "self-test: search with forced moves on K6")
    ok(has_factor_by_matching(6, list(combinations(range(6), 2)), [4] * 6), "self-test: matching test on K6")
    ok(not has_factor_by_matching(5, list(combinations(range(5), 2)), [3] * 5), "self-test: K5 has no 3-factor")
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(3, 7)
        edges = [e for e in combinations(range(n), 2) if rng.random() < 0.6]
        f = [rng.randint(0, 3) for _ in range(n)]
        a = count_factors(n, edges, f, cap=50)
        ok(a == count_factors_prop(n, edges, f, cap=50)[0], "self-test: the two counters differ")
        ok((a > 0) == has_factor_by_matching(n, edges, f), "self-test: the matching test differs from counting")
    path = new_graph(4)
    add(path, 0, 1, R)
    add(path, 1, 2, B)
    add(path, 2, 3, R)
    ok(sorted(bridges_naive(path)) == [(0, 1), (1, 2), (2, 3)] and eliminate(path) == 0 and not has_act(path), "self-test: a path")
    ok(lowering([4, 4], (3, 3), 5) is not None and lowering([4, 4], (2, 4), 5) is None and lowering([1] * 6, (), 5) is None, "self-test: lowering")
    ok(not realised([3, 3, 1, 1], havel_hakimi([3, 3, 1, 1])), "self-test: 3,3,1,1 is not graphic")


def main() -> int:
    record = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "problems" / "unique_k_factor_degrees" / "result.json"
    self_test()
    section_numbers()
    section_degree_sequences()
    section_small()
    section_random()
    built, _ = section_five()
    section_five_factors(built)
    six = section_six()
    print("    k = 3 (text of section 6): " + uniqueness_by_search(six[3], 3, "section 6, k = 3, final graph"), flush=True)
    print("    k = 3 (text of section 6): " + uniqueness_by_matching(six[3], 3, "section 6, k = 3, final graph", 60.0), flush=True)
    section_theorem()
    if record.exists():
        section_record(record)
    else:
        note(f"no record at {record}")
    note(f"Lemma B on {STATS['lemmaB']} pairs (H, x) in all, {STATS['lemmaB_tight']} with equality; Lemma C on {STATS['lemmaC']}, least T(H) = {STATS['lemmaC_min']}")
    stamp("done")
    print(f"\nCHECKS: {CHECKS}   FAILURES: {len(FAILS)}   time: {time.time() - T0:.1f} s")
    for f in FAILS[:40]:
        print("  FAILED:", f)
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
