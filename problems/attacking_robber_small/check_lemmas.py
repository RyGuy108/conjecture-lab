"""Checks of the statements of PROOF.md on small cases, from the definitions.

Added by the reviewer (account D, 2026-12-25). It uses nothing from verify.py, search.py or recount.py: the game is
solved here by its own program, written from the rules in STATEMENT.md, and the graphs are generated here by a
program of another design than PROOF.md, Section 4 (no marks; a graph is dropped before it is finished only by a
condition that no later edge can undo, and a finished graph is tested against Lemma 2 as it is stated).

For every numbered statement of PROOF.md the two sides are computed separately. Where a lemma says "then cc(G) <= k",
the test is sharper than the conclusion, which is true for every small graph: it plays the game from the position
of the proof, with the cops that the proof leaves in place allowed to move only when that move catches the robber.

    python3 check_lemmas.py             all statements (about one minute)
    python3 check_lemmas.py --self-test  each wrong version of a statement must be noticed
    python3 check_lemmas.py --order 13   the generation for order 13 as well (slow; not run in CI)

Exit code 0 if no statement failed. This is a test on finitely many cases, not a proof.
"""

from __future__ import annotations

import itertools
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MUT: set[str] = set()  # names of wrong statements that are switched on (self-test)

G12 = "K?ABEagE`gH_"
G13 = "L?ABEagE`gH``c"
OTHER_CUBIC_GIRTH5 = "K?`@E`gEcKE_"
CAGE19 = [
    [1, 4, 7, 18], [0, 2, 9, 12], [1, 3, 6, 14], [2, 4, 8, 11], [0, 3, 5, 15], [4, 6, 13, 17], [2, 5, 7, 10],
    [0, 6, 8, 16], [3, 7, 9, 13], [1, 8, 10, 17], [6, 9, 11, 15], [3, 10, 12, 18], [1, 11, 13, 16], [5, 8, 12, 14],
    [2, 13, 15, 18], [4, 10, 14, 16], [7, 12, 15, 17], [5, 9, 16, 18], [0, 11, 14, 17],
]  # fmt: skip


class Tally:
    def __init__(self) -> None:
        self.rows: dict[str, list[int]] = {}

    def check(self, name: str, cond: bool) -> None:
        row = self.rows.setdefault(name, [0, 0])
        row[0] += 1
        if not cond:
            row[1] += 1

    def failures(self) -> int:
        return sum(r[1] for r in self.rows.values())

    def cases(self) -> int:
        return sum(r[0] for r in self.rows.values())


# ---------------------------------------------------------------------------------------------------------------
# graphs as tuples of adjacency bitmasks


def parse_graph6(text: str) -> tuple[int, ...]:
    data = [ord(c) - 63 for c in text]
    n = data[0]
    bits = [(d >> (5 - i)) & 1 for d in data[1:] for i in range(6)]
    adj = [0] * n
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            k += 1
    return tuple(adj)


def from_edges(n: int, edges) -> tuple[int, ...]:
    adj = [0] * n
    for a, b in edges:
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return tuple(adj)


def bits(mask: int) -> list[int]:
    out = []
    while mask:
        low = mask & -mask
        out.append(low.bit_length() - 1)
        mask ^= low
    return out


def closed(adj, v: int) -> int:
    return adj[v] | 1 << v


def ball(adj, vertices) -> int:
    """N[D]."""
    m = 0
    for v in vertices:
        m |= adj[v] | 1 << v
    return m


def components(adj, mask: int) -> list[int]:
    """Connected components of the subgraph induced on mask, as bitmasks."""
    out = []
    while mask:
        comp = mask & -mask
        while True:
            grow = comp
            for v in bits(comp):
                grow |= adj[v] & mask
            if grow == comp:
                break
            comp = grow
        out.append(comp)
        mask &= ~comp
    return out


def connected(adj) -> bool:
    n = len(adj)
    return n > 0 and len(components(adj, (1 << n) - 1)) == 1


def low_mask(adj) -> int:
    """Vertices of degree at most 2."""
    return sum(1 << v for v in range(len(adj)) if adj[v].bit_count() <= 2)


def domination_number(adj, target: int | None = None) -> int:
    """Least number of vertices whose closed neighbourhoods cover target (default: everything)."""
    n = len(adj)
    if target is None:
        target = (1 << n) - 1
    if target == 0:
        return 0
    balls = [closed(adj, v) for v in range(n)]
    for size in range(1, n + 1):
        for combo in itertools.combinations(balls, size):
            m = 0
            for b in combo:
                m |= b
            if m & target == target:
                return size
    raise AssertionError


def girth(adj) -> int:
    n = len(adj)
    best = n + 1
    for s in range(n):
        dist = {s: 0}
        parent = {s: -1}
        queue = [s]
        for v in queue:
            for u in bits(adj[v]):
                if u not in dist:
                    dist[u] = dist[v] + 1
                    parent[u] = v
                    queue.append(u)
                elif parent[v] != u:
                    best = min(best, dist[u] + dist[v] + 1)
    return best


def distances(adj) -> list[list[int]]:
    n = len(adj)
    out = []
    for s in range(n):
        dist = [n] * n
        dist[s] = 0
        queue = [s]
        for v in queue:
            for u in bits(adj[v]):
                if dist[u] == n:
                    dist[u] = dist[v] + 1
                    queue.append(u)
        out.append(dist)
    return out


def canonical(adj) -> tuple:
    """A canonical form: least edge list over the labellings found by refinement with individualisation."""
    n = len(adj)
    nbrs = [bits(a) for a in adj]
    best: list = [None]

    def refine(colors: list[int]) -> list[int]:
        while True:
            sig = [(colors[v], tuple(sorted(colors[u] for u in nbrs[v]))) for v in range(n)]
            rank = {s: i for i, s in enumerate(sorted(set(sig)))}
            new = [rank[s] for s in sig]
            if new == colors:
                return new
            colors = new

    def rec(colors: list[int]) -> None:
        colors = refine(colors)
        cells: dict[int, list[int]] = {}
        for v, c in enumerate(colors):
            cells.setdefault(c, []).append(v)
        target = None
        for c in sorted(cells):
            if len(cells[c]) > 1:
                target = cells[c]
                break
        if target is None:
            key = tuple(sorted((min(colors[u], colors[v]), max(colors[u], colors[v]))
                               for u in range(n) for v in nbrs[u] if u < v))
            if best[0] is None or key < best[0]:
                best[0] = key
            return
        for v in target:
            new = [2 * c + 1 for c in colors]
            new[v] -= 1
            rec(new)

    rec([0] * n)
    return (n, best[0])


# ---------------------------------------------------------------------------------------------------------------
# the game, from the rules of STATEMENT.md


def solve(adj, k: int, attacking: bool = True, frozen: tuple[int, ...] = ()) -> dict:
    """For every position with the cops to move, whether the cops can force a win.

    A cops' position is (mobile, still): a sorted tuple of the vertices of the cops that may move, and a sorted
    tuple of the vertices of the cops that stay where they are (they still catch a robber who is on their vertex
    or next to it, and can be removed). Returns {position: bitmask of robber vertices from which the cops win},
    for all positions with k cops whose still part is `frozen` and all positions reachable from them.
    """
    n = len(adj)
    nb = [closed(adj, v) for v in range(n)]
    nb_list = [bits(m) for m in nb]
    cache: dict = {}

    def table(num_mobile: int, still: tuple[int, ...]) -> dict:
        key = (num_mobile, still)
        if key in cache:
            return cache[key]
        still_mask = sum(1 << v for v in set(still))
        still_reach = ball(adj, still)  # a still cop catches a robber on these vertices at once
        configs = list(itertools.combinations_with_replacement(range(n), num_mobile))
        succ = {}
        for c in configs:
            options = {tuple(sorted(move)) for move in itertools.product(*(nb_list[v] for v in c))}
            succ[c] = list(options)
        win = {}
        for c in configs:
            # the cops win at once if the robber is on a cop or next to one: some cop steps onto him
            win[c] = still_reach | ball(adj, c)
        while True:
            # robber to move, cops on c2: the vertices where the robber may end his move and still lose
            lose_after = {}
            for c2 in configs:
                good = win[c2]
                occupied = still_mask | sum(1 << v for v in set(c2))
                for v in bits(occupied):
                    count = c2.count(v) + still.count(v)
                    if not attacking or count >= 2:
                        good |= 1 << v  # caught: a cop is still on his vertex
                    elif v in c2:
                        rest = list(c2)
                        rest.remove(v)
                        if table(num_mobile - 1, still)[tuple(rest)] >> v & 1:
                            good |= 1 << v
                        else:
                            good &= ~(1 << v)
                    else:
                        rest_still = list(still)
                        rest_still.remove(v)
                        if table(num_mobile, tuple(rest_still))[c2] >> v & 1:
                            good |= 1 << v
                        else:
                            good &= ~(1 << v)
                # the robber, on r and not caught, loses if every vertex he can end on is a losing one
                lost = 0
                for r in range(n):
                    if nb[r] & ~good == 0:
                        lost |= 1 << r
                lose_after[c2] = lost | occupied
            changed = False
            for c in configs:
                new = win[c]
                for c2 in succ[c]:
                    new |= lose_after[c2]
                if new != win[c]:
                    win[c] = new
                    changed = True
            if not changed:
                break
        cache[key] = win
        return win

    result = table(k - len(frozen), tuple(sorted(frozen)))
    return result


_SOLVED: dict = {}


def win_table(adj, k: int, attacking: bool = True) -> dict:
    key = (adj, k, attacking)
    if key not in _SOLVED:
        _SOLVED[key] = solve(adj, k, attacking)
    return _SOLVED[key]


def cops_win(adj, k: int, attacking: bool = True) -> bool:
    """k cops can force a win: some placement wins against every placement of the robber."""
    full = (1 << len(adj)) - 1
    return any(m == full for m in win_table(adj, k, attacking).values())


def number(adj, attacking: bool = True, limit: int = 6) -> int:
    """cc(G) if attacking, c(G) otherwise."""
    for k in range(1, limit + 1):
        if cops_win(adj, k, attacking):
            return k
    raise AssertionError


def wins_from(adj, start, still=(), robber_in: int | None = None) -> bool:
    """The cops on `start` (those on `still` do not move) win against every robber placed in robber_in."""
    full = (1 << len(adj)) - 1
    mobile = list(start)
    for v in still:
        mobile.remove(v)
    table = solve(adj, len(start), True, tuple(still))
    got = table[tuple(sorted(mobile))]
    want = full if robber_in is None else robber_in
    return got & want == want


def naive_cops_win(adj, k: int, attacking: bool) -> bool:
    """A second solution of the game, by counting moves over the explicit list of positions (small graphs only)."""
    n = len(adj)
    nbl = [bits(closed(adj, v)) for v in range(n)]
    cop_sets = [c for j in range(0, k + 1) for c in itertools.combinations_with_replacement(range(n), j)]
    # positions: (cops, robber, side); side 0 = cops to move, 1 = robber to move
    won = set()
    for c in cop_sets:
        for r in range(n):
            if r in c:
                won.add((c, r, 0))
                won.add((c, r, 1))
    changed = True
    while changed:
        changed = False
        for c in cop_sets:
            if not c:
                continue
            moves = {tuple(sorted(m)) for m in itertools.product(*(nbl[v] for v in c))}
            for r in range(n):
                if (c, r, 0) not in won and any((c2, r, 1) in won for c2 in moves):
                    won.add((c, r, 0))
                    changed = True
                if (c, r, 1) not in won:
                    lost = True
                    for r2 in nbl[r]:
                        if r2 in c:
                            if not attacking:
                                continue
                            rest = list(c)
                            rest.remove(r2)
                            nxt = (tuple(rest), r2, 0)
                        else:
                            nxt = (c, r2, 0)
                        if nxt not in won:
                            lost = False
                            break
                    if lost:
                        won.add((c, r, 1))
                        changed = True
    return any(all((c, r, 0) in won for r in range(n)) for c in cop_sets if len(c) == k)


# ---------------------------------------------------------------------------------------------------------------
# the hypotheses of the lemmas, as they are stated


def lemma2_kinds(adj, dset) -> list | None:
    """None if D does not satisfy Lemma 2; otherwise a list of (component, kind, witness)."""
    n = len(adj)
    full = (1 << n) - 1
    dom = ball(adj, dset)
    low = low_mask(adj)
    out = []
    for comp in components(adj, full & ~dom):
        if comp & ~low == 0 and "lemma2_no_low" not in MUT:
            out.append((comp, "a", None))
            continue
        if "lemma2_no_low" in MUT and comp & (comp - 1):
            out.append((comp, "a", None))
            continue
        if comp & (comp - 1) == 0:
            u = comp.bit_length() - 1
            found = None
            for d in dset:
                rest = [x for x in dset if x != d]
                cover = ball(adj, dset) | sum(1 << x for x in dset) if "lemma2_b_all" in MUT else ball(adj, rest)
                if adj[u] & ~cover == 0:
                    found = d
                    break
            if found is not None:
                out.append((comp, "b", found))
                continue
        return None
    return out


def resistant(adj, k: int = 3) -> bool:
    """Lemma 2 with k cops applies to no set D of k vertices."""
    return all(lemma2_kinds(adj, d) is None for d in itertools.combinations(range(len(adj)), k))


def lemma3_set(adj, k: int):
    """A set of at most k vertices dominating all high vertices, or None."""
    n = len(adj)
    high = ((1 << n) - 1) & ~low_mask(adj)
    for size in range(0, k + 1):
        for combo in itertools.combinations(range(n), size):
            if high & ~ball(adj, combo) == 0:
                return combo
    return None


def lemma4_pairs(adj, v: int):
    """All (x, y), x <= y, in A + R that satisfy the hypothesis of Lemma 4 for this v."""
    n = len(adj)
    full = (1 << n) - 1
    rmask = full & ~closed(adj, v)
    low = low_mask(adj)
    others = [x for x in range(n) if x != v]
    rx = {x: closed(adj, x) & rmask for x in others}
    out = []
    for x, y in itertools.combinations_with_replacement(others, 2):
        left = rmask & ~(rx[x] | rx[y])
        good = True
        for comp in components(adj, left):
            if comp & ~low == 0:
                continue
            if comp & (comp - 1) == 0:
                u = comp.bit_length() - 1
                nh = adj[u] & rmask
                if nh & ~rx[x] == 0 or nh & ~rx[y] == 0:
                    continue
                if "lemma4_union" in MUT and nh & ~(rx[x] | rx[y]) == 0:
                    continue
            good = False
            break
        if good:
            out.append((x, y))
    return out


def settles(adj_h, x_closed: int, comp: int) -> bool:
    """R(x) settles the union of components comp of H: every vertex of comp - R(x) has all H-neighbours in R(x)."""
    return all(adj_h[u] & ~x_closed == 0 for u in bits(comp & ~x_closed))


def kind_b_pair(adj_h, rx: int, ry: int) -> bool:
    """Every vertex of H outside rx | ry has all its H-neighbours in rx, or all in ry."""
    left = ((1 << len(adj_h)) - 1) & ~(rx | ry)
    return all(adj_h[u] & ~rx == 0 or adj_h[u] & ~ry == 0 for u in bits(left))


# ---------------------------------------------------------------------------------------------------------------
# all graphs with few vertices, and random connected graphs


def graphs_up_to_iso(n: int, max_degree: int | None = None) -> list[tuple[int, ...]]:
    """One graph from each isomorphism class of graphs on n vertices (with maximum degree at most max_degree)."""
    level: dict = {canonical(()): ()}
    for size in range(n):
        nxt: dict = {}
        for adj in level.values():
            for nbh in range(1 << size):
                if max_degree is not None:
                    if nbh.bit_count() > max_degree:
                        continue
                    if any(adj[u].bit_count() >= max_degree for u in bits(nbh)):
                        continue
                new = tuple(a | ((nbh >> i & 1) << size) for i, a in enumerate(adj)) + (nbh,)
                nxt.setdefault(canonical(new), new)
        level = nxt
    return list(level.values())


def random_connected(rng: random.Random, n: int, extra: float) -> tuple[int, ...]:
    """A random tree with extra edges; sparse, so that low vertices occur."""
    edges = set()
    for v in range(1, n):
        edges.add((rng.randrange(v), v))
    for a, b in itertools.combinations(range(n), 2):
        if rng.random() < extra:
            edges.add((a, b))
    return from_edges(n, edges)


def subdivided(rng: random.Random, n: int) -> tuple[int, ...]:
    """A small dense core with paths of low vertices attached between its vertices."""
    core = rng.randrange(4, 7)
    edges = {(a, b) for a, b in itertools.combinations(range(core), 2) if rng.random() < 0.6}
    edges |= {(rng.randrange(v), v) for v in range(1, core)}
    v = core
    while v < n:
        length = min(n - v, rng.randrange(1, 4))
        a, b = rng.randrange(core), rng.randrange(core)
        chain = [a] + list(range(v, v + length)) + ([b] if rng.random() < 0.7 else [])
        edges |= {(min(p, q), max(p, q)) for p, q in zip(chain, chain[1:]) if p != q}
        v += length
    return from_edges(n, edges)


# ---------------------------------------------------------------------------------------------------------------
# the generation of all graphs to which Lemma 2 does not apply


def generate_resistant(n: int, stats: dict | None = None) -> dict:
    """Canonical forms of all connected graphs of order n to which Lemma 2 with k = 3 applies to no D.

    Vertex 0 has maximum degree top, A = 1..top are its neighbours, R the rest. H = G[R] runs through all graphs
    on R up to isomorphism with degrees at most top. H, and then each neighbourhood in R of a vertex of A, is
    dropped when two of the sets R(x) chosen so far leave only vertices u with N_H(u) inside one of the two
    (Lemma 4 with single vertices only; no later choice changes H or these sets). When all neighbourhoods in R are
    chosen, the degrees in R are final and Lemma 4 is tested as stated. Then all sets of edges inside A are tried
    and each finished graph is tested against Lemma 2 itself.
    """
    found: dict = {}
    counts = {"H": 0, "H kept": 0, "masks kept": 0, "finished": 0}
    for top in range(3, n):
        r = n - 1 - top
        if r == 0:
            continue
        for h in graphs_up_to_iso(r, top):
            counts["H"] += 1
            rsets = [closed(h, x) for x in range(r)]
            if any(kind_b_pair(h, a, b) for a, b in itertools.combinations_with_replacement(rsets, 2)):
                continue
            counts["H kept"] += 1
            hdeg = [a.bit_count() for a in h]
            hcomps = components(h, (1 << r) - 1)
            options = [m for m in range(1 << r) if m.bit_count() <= top - 1]

            def extend(masks: list[int], deg: list[int], start: int) -> None:
                if len(masks) == top:
                    finish(masks, deg)
                    return
                for idx in range(start, len(options)):
                    m = options[idx]
                    if any(deg[u] >= top for u in bits(m)):
                        continue
                    chosen = rsets + masks + [m]
                    if any(kind_b_pair(h, m, s) for s in chosen):
                        continue
                    deg2 = list(deg)
                    for u in bits(m):
                        deg2[u] += 1
                    extend(masks + [m], deg2, idx)

            def finish(masks: list[int], deg: list[int]) -> None:
                union = 0
                for m in masks:
                    union |= m
                if any(comp & union == 0 for comp in hcomps):
                    return  # not connected
                low = sum(1 << u for u in range(r) if deg[u] <= 2)
                chosen = rsets + masks
                for a, b in itertools.combinations_with_replacement(chosen, 2):
                    left = ((1 << r) - 1) & ~(a | b)
                    if all(comp & ~low == 0 or (comp & (comp - 1) == 0 and (
                            h[comp.bit_length() - 1] & ~a == 0 or h[comp.bit_length() - 1] & ~b == 0))
                           for comp in components(h, left)):
                        return
                counts["masks kept"] += 1
                pairs = list(itertools.combinations(range(top), 2))
                base = [0] * n
                for i in range(top):
                    base[0] |= 1 << (i + 1)
                    base[i + 1] |= 1
                    for u in bits(masks[i]):
                        base[i + 1] |= 1 << (top + 1 + u)
                        base[top + 1 + u] |= 1 << (i + 1)
                for u in range(r):
                    base[top + 1 + u] |= h[u] << (top + 1)
                for chosen_pairs in range(1 << len(pairs)):
                    adj = list(base)
                    for j, (a, b) in enumerate(pairs):
                        if chosen_pairs >> j & 1:
                            adj[a + 1] |= 1 << (b + 1)
                            adj[b + 1] |= 1 << (a + 1)
                    if any(adj[a + 1].bit_count() > top for a in range(top)):
                        continue
                    counts["finished"] += 1
                    g = tuple(adj)
                    if resistant(g):
                        found.setdefault(canonical(g), g)

            extend([], hdeg, 0)
    if stats is not None:
        stats.update(counts)
    return found


# ---------------------------------------------------------------------------------------------------------------
# the statements


def part_rules(t: Tally) -> None:
    """The solver against a second solution of the game, and the two remarks of Section 0."""
    small = [g for n in range(1, 6) for g in graphs_up_to_iso(n) if connected(g)]
    for g in small:
        for k in (1, 2):
            for attacking in (True, False):
                t.check("the two solutions of the game agree (connected graphs on at most 5 vertices, 1 and 2 cops)",
                        cops_win(g, k, attacking) == naive_cops_win(g, k, attacking))
    rng = random.Random(1)
    for _ in range(12):
        g = random_connected(rng, 6, 0.15)
        t.check("the two solutions of the game agree (random graphs on 6 vertices, 3 cops)",
                cops_win(g, 3, True) == naive_cops_win(g, 3, True))
    for n in range(3, 10):
        cyc = from_edges(n, [(i, (i + 1) % n) for i in range(n)])
        t.check("c(C_n) = 2 for n >= 4, and cc(C_n) = 2 for 4 <= n <= 6, 3 for 7 <= n <= 9 (STATEMENT.md: C_7 is a smallest graph with cc = 3)",
                number(cyc, False) == (1 if n == 3 else 2) and number(cyc) == (1 if n == 3 else 2 if n <= 6 else 3))
    petersen = from_edges(10, [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)]
                          + [(5 + i, 5 + (i + 2) % 5) for i in range(5)])
    t.check("Petersen graph: c = 3 and cc = 3 (STATEMENT.md)", number(petersen, False) == 3 and number(petersen) == 3)
    six = [g for g in graphs_up_to_iso(6) if connected(g)]
    for g in small + six:
        cc, c = number(g), number(g, False)
        t.check("c <= cc <= min(gamma, 2c) (Bonato et al., Theorem 1, quoted in STATEMENT.md)",
                c <= cc <= min(domination_number(g), 2 * c))
        t.check("all connected graphs on at most six vertices have cc <= 2 (STATEMENT.md)",
                cc <= (2 if "six_one" not in MUT else 1))
        t.check("(R2) more cops do not hurt", all(cops_win(g, k + 1) for k in (1, 2) if cops_win(g, k)))
        # (R1): a robber who ends his turn on or next to a remaining cop has lost
        table = win_table(g, 2)
        t.check("(R1) with the cops to move, a robber on or next to a cop is caught",
                all(m & ball(g, c) == ball(g, c) for c, m in table.items()))


def proof_game(adj, dset, kinds) -> bool:
    """The game from the position of the proof of Lemma 2, with the cops the proof leaves in place kept there."""
    for comp, kind, witness in kinds:
        if kind == "b":
            rest = list(dset)
            rest.remove(witness)
            if not wins_from(adj, dset, tuple(rest), comp):
                return False
        else:
            # some cop stays for the whole game (the one on d in Case A, the one on d2 in Case B)
            if not any(wins_from(adj, dset, (d,), comp) for d in dset):
                return False
    return True


def part_lemma2(t: Tally) -> None:
    rng = random.Random(2)
    pool = [random_connected(rng, rng.randrange(7, 11), 0.08) for _ in range(40)]
    pool += [subdivided(rng, rng.randrange(8, 12)) for _ in range(40)]
    seen = 0
    for g in pool:
        n = len(g)
        full = (1 << n) - 1
        for dset in itertools.combinations(range(n), 3):
            t.check("Lemma 1: a robber placed in N[D] is caught in the first turn",
                    win_table(g, 3)[dset] & ball(g, dset) == ball(g, dset))
            kinds = lemma2_kinds(g, dset)
            if kinds is None or not kinds:
                continue
            if seen % 7 == 0:  # the restricted games are slow; every seventh set
                t.check("Lemma 2: from D the cops win, the cops that the proof leaves in place moving only to catch",
                        proof_game(g, dset, kinds))
            seen += 1
            t.check("Lemma 2: the cops standing on D win against every placement of the robber",
                    win_table(g, 3)[dset] == full)
            for comp, kind, _ in kinds:
                if kind == "a":
                    inner = [v for v in bits(comp)]
                    degs = sorted((g[v] & comp).bit_count() for v in inner)
                    outside = sum((g[v] & ~comp).bit_count() for v in inner)
                    border = 0
                    for v in inner:
                        border |= g[v] & ~comp
                    t.check("Lemma 2, kind (a): K induces a path, at most two edges leave it, and |B| <= 2",
                            degs in ([0], [1, 1] + [2] * (len(inner) - 2)) and outside <= 2
                            and 1 <= border.bit_count() <= 2)
                    t.check("Lemma 2: every vertex of B is guarded by a cop on D and is not in D",
                            all(g[b] & sum(1 << d for d in dset) for b in bits(border))
                            and border & sum(1 << d for d in dset) == 0)
    # four cops
    for g in pool[:10]:
        n = len(g)
        for dset in list(itertools.combinations(range(n), 4))[::9]:
            kinds = lemma2_kinds(g, dset)
            if kinds:
                t.check("Lemma 2 with k = 4: the cops standing on D win", win_table(g, 4)[dset] == (1 << n) - 1)


def part_lemma3_and_a(t: Tally, hard: list) -> None:
    rng = random.Random(3)
    pool = [random_connected(rng, rng.randrange(6, 11), 0.1) for _ in range(30)]
    pool += [subdivided(rng, rng.randrange(8, 12)) for _ in range(30)]
    seven = [g for g in graphs_up_to_iso(7) if connected(g)]
    for g in pool + seven:
        n = len(g)
        s = lemma3_set(g, 3)
        if s is not None:
            t.check("Lemma 3: if at most three vertices dominate all high vertices, cc <= 3", cops_win(g, 3))
            if n > 3:
                big = list(s) + [v for v in range(n) if v not in s][: 3 - len(s)]
                t.check("Lemma 3: the enlarged set satisfies Lemma 2 with (a)",
                        lemma2_kinds(g, tuple(sorted(big))) is not None)
        high = ((1 << n) - 1) & ~low_mask(g)
        t.check("Theorem A: at most floor(3n/8) vertices dominate all high vertices",
                domination_number(g, high) <= (3 * n // 8 if "a_quarter" not in MUT else n // 4))
        t.check("Theorem A: cc(G) <= max(3, floor(3n/8))", number(g) <= max(3, 3 * n // 8))
    for g in seven[::40] + pool[:12]:
        n = len(g)
        if n > 6:
            continue
        low = low_mask(g)
        big = [0] * (4 * n)
        for copy in range(4):
            for v in range(n):
                big[copy * n + v] |= g[v] << (copy * n)
                if low >> v & 1:
                    for other in range(4):
                        if other != copy:
                            big[copy * n + v] |= 1 << (other * n + v)
        hbig = tuple(big)
        t.check("Theorem A: in H (four copies, the copies of each low vertex joined) all degrees are at least 3",
                all(a.bit_count() >= 3 for a in hbig))
        t.check("Theorem A: gamma(H) <= 3 |H| / 8 (Reed's theorem, cited) on these H",
                8 * domination_number(hbig) <= 3 * 4 * n)
    for g in hard:
        n = len(g)
        t.check("Theorem A on the graphs of order 12 and 13 with cc = 4: 4 <= max(3, floor(3n/8))",
                4 <= max(3, 3 * n // 8))
        t.check("Lemmas 2 to 4 apply to no three vertices of a graph with cc >= 4",
                resistant(g) and lemma3_set(g, 3) is None and not any(lemma4_pairs(g, v) for v in range(n)))
    for k in range(4, 9):
        least = next(n for n in range(1, 100) if max(3, 3 * n // 8) >= k)
        t.check("after Theorem A: cc >= k >= 4 needs at least 8k/3 vertices", 3 * least >= 8 * k > 3 * (least - 1))
    t.check("after Theorem A: cc - c >= 3 needs cc >= 6, so at least 16 vertices",
            min(cc for c in range(1, 9) for cc in range(c + 3, 2 * c + 1)) == 6 and -(-8 * 6 // 3) == 16)


def part_section3(t: Tally) -> None:
    rng = random.Random(4)
    pool = [random_connected(rng, rng.randrange(7, 11), 0.1) for _ in range(25)]
    pool += [subdivided(rng, rng.randrange(8, 12)) for _ in range(25)]
    seen = 0
    for g in pool:
        n = len(g)
        for v in range(n):
            pairs = lemma4_pairs(g, v)
            if pairs:
                t.check("Lemma 4: cc(G) <= 3", cops_win(g, 3))
            for x, y in pairs:
                if x == y:
                    continue
                seen += 1
                if seen % 5:
                    continue
                dset = tuple(sorted((v, x, y)))
                kinds = lemma2_kinds(g, dset)
                t.check("Lemma 4, x != y: D = {v, x, y} satisfies Lemma 2, and the cops on D win",
                        kinds is not None and win_table(g, 3)[dset] == (1 << n) - 1)
            rmask = ((1 << n) - 1) & ~closed(g, v)
            comps_h = components(g, rmask)
            for comp in comps_h:
                if comp.bit_count() == 2:
                    a, b = bits(comp)
                    amask = g[v]
                    if g[a].bit_count() >= 3 or g[b].bit_count() >= 3:
                        t.check("Lemma 6.1: a K2 component of H with a high vertex has neighbours in two vertices of A",
                                sum(1 for x in bits(amask) if g[x] & comp) >= 2)
                    for x in bits(amask):
                        if g[x] & comp:
                            h_adj = tuple(a_ & rmask for a_ in g)
                            t.check("Lemma 6.2: a vertex of A with a neighbour in a K2 component settles it",
                                    settles(h_adj, closed(g, x) & rmask, comp))
    # one vertex settles K1, K2, P3, K3, P4, C4, P5 and not C5
    def path(m):
        return from_edges(m, [(i, i + 1) for i in range(m - 1)])

    def cycle(m):
        return from_edges(m, [(i, (i + 1) % m) for i in range(m)])

    named = {"K1": (path(1), 0), "K2": (path(2), 0), "P3": (path(3), 1), "K3": (cycle(3), 0), "P4": (path(4), 1),
             "C4": (cycle(4), 0), "P5": (path(5), 2)}
    for name, (h, x) in named.items():
        t.check("Lemma 5: the named vertex settles K1, K2, P3, K3, P4, C4, P5",
                settles(h, closed(h, x), (1 << len(h)) - 1))
    c5 = cycle(5)
    t.check("Lemma 5: no vertex settles C5", not any(settles(c5, closed(c5, x), 31) for x in range(5))
            if "c5_settled" not in MUT else any(settles(c5, closed(c5, x), 31) for x in range(5)))
    for h in (cycle(5), path(6), cycle(6)):
        t.check("Lemma 5: C5, P6 and C6 are dominated by two vertices", domination_number(h) <= 2)
    p7 = path(7)
    t.check("Lemma 5: in P7 the vertices 2 and 5 leave only 7, whose neighbour 6 is a neighbour of 5",
            kind_b_pair(p7, closed(p7, 1), closed(p7, 4)) and 127 & ~(closed(p7, 1) | closed(p7, 4)) == 1 << 6)
    # the lists of Lemma 5: graphs H with no pair x, y in R as in Lemma 4 (single vertices only)
    survivors: dict[int, list] = {}
    for r in range(1, 8):
        for h in graphs_up_to_iso(r):
            rsets = [closed(h, x) for x in range(r)]
            ok = any(kind_b_pair(h, a, b) for a, b in itertools.combinations_with_replacement(rsets, 2))
            # (P), with x of maximum degree in H
            if r:
                x = max(range(r), key=lambda u: h[u].bit_count())
                left = ((1 << r) - 1) & ~closed(h, x)
                comps = [c for c in components(h, left) if c & (c - 1)]
                if len(comps) <= 1 and all(any(closed(h, y) & c == c for y in bits(c)) for c in comps):
                    t.check("Lemma 5, (P): the pair x, y of the proof satisfies Lemma 4", ok)
            if not ok:
                survivors.setdefault(r, []).append(h)

    def shape(h):
        return sorted((c.bit_count(), sum(h[u].bit_count() for u in bits(c)) // 2)
                      for c in components(h, (1 << len(h)) - 1))

    want6 = [[(2, 1)] * 3]
    want7 = sorted([[(1, 0)] + [(2, 1)] * 3, [(2, 1), (2, 1), (3, 2)], [(2, 1), (2, 1), (3, 3)], [(2, 1), (5, 5)],
                    [(7, 7)]])
    if "lemma5_list" in MUT:
        want7 = want7[:-1]
    t.check("Lemma 5: no graph H on at most 5 vertices is left", not any(survivors.get(r) for r in range(1, 6)))
    t.check("Lemma 5: on 6 vertices only 3K2 is left", [shape(h) for h in survivors.get(6, [])] == want6)
    got7 = sorted(shape(h) for h in survivors.get(7, []))
    t.check("Lemma 5: on 7 vertices 3K2 + K1, P3 + 2K2, K3 + 2K2, C5 + K2 and C7 are left", got7 == want7
            and all(max(a.bit_count() for a in h) <= 2 for h in survivors.get(7, [])))
    # Theorem B on all small graphs
    for n in range(1, 7):
        for g in graphs_up_to_iso(n):
            if any(closed(g, v) == (1 << n) - 1 for v in range(n)):
                t.check("Lemma 5: if R is empty, one cop on v wins", cops_win(g, 1))
    for n in range(1, 8):
        for g in graphs_up_to_iso(n):
            if connected(g):
                t.check("Theorem B: every connected graph on at most 7 vertices has cc <= 3", cops_win(g, 3))
    for g in pool:
        t.check("Theorem B: cc <= 3 on random connected graphs with 7 to 11 vertices", cops_win(g, 3))


def part_g12(t: Tally) -> list:
    g12 = parse_graph6(G12)
    g13 = parse_graph6(G13)
    other = parse_graph6(OTHER_CUBIC_GIRTH5)
    t.check("G_12 is cubic of girth 5 on 12 vertices", len(g12) == 12 and all(a.bit_count() == 3 for a in g12)
            and girth(g12) == 5 and connected(g12))
    t.check("Theorem C: three cops lose on G_12 and four win, so cc(G_12) = 4",
            (not cops_win(g12, 3) and cops_win(g12, 4)) if "g12_three" not in MUT else cops_win(g12, 3))
    t.check("Theorem C: c(G_12) = 3", number(g12, False) == 3)
    t.check("gamma(G_12) = 4", domination_number(g12) == 4)
    dist = distances(g12)
    far = from_edges(12, [(a, b) for a, b in itertools.combinations(range(12), 2) if dist[a][b] >= 3])
    four = [0, 9, 5, 6]
    eight = [1, 8, 3, 11, 2, 7, 4, 10]
    want = from_edges(12, [(four[i], four[(i + 1) % 4]) for i in range(4)]
                      + [(eight[i], eight[(i + 1) % 8]) for i in range(8)])
    t.check("Theorem C: vertices of G_12 at distance at least 3 form the 4-cycle 0 9 5 6 and the 8-cycle 1 8 3 11 2 7 4 10",
            far == want)
    t.check("Theorem C: that graph has no triangle", girth(far) >= 4)
    t.check("the other cubic graph of girth 5 on 12 vertices has domination number 3 (RESULT.md)",
            len(other) == 12 and all(a.bit_count() == 3 for a in other) and girth(other) == 5
            and domination_number(other) == 3 and canonical(other) != canonical(g12))
    t.check("Corollary D: the graph of order 13 has c = 2 and cc = 4",
            number(g13, False) == 2 and not cops_win(g13, 3) and cops_win(g13, 4) and connected(g13) and len(g13) == 13)
    t.check("Corollary D: cc - c = 1 for G_12", number(g12) - number(g12, False) == 1)
    cage = from_edges(19, [(i, j) for i, row in enumerate(CAGE19) for j in row])
    t.check("Section 6: the graph on 19 vertices is 4-regular of girth 5 with domination number 5",
            all(a.bit_count() == 4 for a in cage) and girth(cage) == 5 and domination_number(cage) == 5)
    t.check("Section 6: with Theorem A, cc >= 5 needs at least 14 vertices",
            next(n for n in range(1, 99) if max(3, 3 * n // 8) >= 5) == 14)
    with open(os.path.join(HERE, "order13.json")) as handle:
        rec = json.load(handle)
    listed = [parse_graph6(row[0]) for row in rec["graphs_cc_c"]]
    return [g12] + listed


def part_generation(t: Tally, orders: list[int], hard13: list) -> None:
    g12 = parse_graph6(G12)
    for n in orders:
        stats: dict = {}
        t0 = time.time()
        found = generate_resistant(n, stats)
        print(f"  order {n}: {stats}, kept {len(found)}  [{time.time() - t0:.0f} s]", flush=True)
        if n <= 11:
            t.check("Section 3, [program]: for n <= 11 the generation keeps no graph", len(found) == 0)
        if n == 12:
            degs = sorted(max(a.bit_count() for a in g) for g in found.values())
            t.check("Section 4: for n = 12 six graphs are kept, two cubic and four with maximum degree 4",
                    degs == ([3, 3, 4, 4, 4, 4] if "six_kept" not in MUT else [3, 4, 4, 4, 4]))
            losers = [g for g in found.values() if not cops_win(g, 3)]
            t.check("Section 4: three cops win on five of them and lose on G_12 only",
                    len(losers) == 1 and canonical(losers[0]) == canonical(g12))
        if n == 13:
            losers = {c: g for c, g in found.items() if not cops_win(g, 3)}
            t.check("Section 5: for n = 13 the generation keeps 1,469 graphs", len(found) == 1469)
            t.check("Section 5: exactly 26 of them have cc >= 4, the graphs of order13.json",
                    set(losers) == {canonical(g) for g in hard13} and len(losers) == 26)


def part_order13_list(t: Tally, hard: list) -> None:
    with open(os.path.join(HERE, "order13.json")) as handle:
        rec = json.load(handle)
    t.check("order13.json lists 26 graphs, pairwise not isomorphic", rec["count"] == 26 == len(rec["graphs_cc_c"])
            and len({canonical(parse_graph6(row[0])) for row in rec["graphs_cc_c"]}) == 26)
    gap = 0
    for text, cc, c in rec["graphs_cc_c"][:: 1 if "--order" in sys.argv else 5]:
        g = parse_graph6(text)
        t.check("order 13: a listed graph is connected, has maximum degree 4, and three cops lose on it",
                connected(g) and len(g) == 13 and max(a.bit_count() for a in g) == 4 and not cops_win(g, 3))
        t.check("order 13: the recorded c of a listed graph", number(g, False) == c and cc == 4)
    for text, cc, c in rec["graphs_cc_c"]:
        gap += cc - c >= 2
        t.check("order 13: four vertices dominate a listed graph, so cc <= 4 (cc <= gamma)",
                domination_number(parse_graph6(text)) <= 4)
    t.check("order 13: exactly one listed graph has cc - c >= 2, and it is the graph of Corollary D",
            gap == 1 == rec["count_gap_two"] and [canonical(parse_graph6(row[0])) for row in rec["graphs_cc_c"]
                                                  if row[1] - row[2] >= 2] == [canonical(parse_graph6(G13))])


MUTANTS = {
    "lemma2_no_low": ("Lemma 2 with any component with at least two vertices allowed as kind (a)", "lemma2"),
    "lemma2_b_all": ("Lemma 2, kind (b), with N(u) inside N[D] in place of N[D - d]", "lemma2"),
    "lemma4_union": ("Lemma 4 with N_H(u) inside R(x) + R(y)", "section3"),
    "a_quarter": ("Theorem A with n/4 in place of 3n/8", "theorem_a"),
    "c5_settled": ("one vertex settles C5", "section3"),
    "lemma5_list": ("Lemma 5 without C7", "section3"),
    "g12_three": ("three cops win on G_12", "g12"),
    "six_kept": ("five graphs kept for n = 12", "generation"),
    "six_one": ("all connected graphs on at most six vertices have cc = 1", "rules"),
}


def run_part(name: str) -> Tally:
    """One part of the checks, for the self-test."""
    t = Tally()
    _SOLVED.clear()
    if name == "rules":
        part_rules(t)
    elif name == "g12":
        part_g12(t)
    elif name == "lemma2":
        part_lemma2(t)
    elif name == "theorem_a":
        part_lemma3_and_a(t, [])
    elif name == "section3":
        part_section3(t)
    elif name == "generation":
        part_generation(t, [12], [])
    else:
        raise AssertionError(name)
    return t


def run(orders: list[int]) -> Tally:
    t = Tally()
    _SOLVED.clear()
    part_rules(t)
    hard = part_g12(t)
    part_order13_list(t, hard)
    part_lemma2(t)
    part_lemma3_and_a(t, hard)
    part_section3(t)
    part_generation(t, orders, hard[1:])
    return t


def main(argv: list[str]) -> int:
    t0 = time.time()
    if "--self-test" in argv:
        missed = []
        for name, (text, part) in MUTANTS.items():
            MUT.clear()
            MUT.add(name)
            t = run_part(part)
            if t.failures() == 0:
                missed.append(name)
            print(f"{'noticed' if t.failures() else 'NOT NOTICED'}: {text}", flush=True)
        MUT.clear()
        print(f"{len(MUTANTS)} wrong statements, {len(missed)} not noticed  [{time.time() - t0:.0f} s]")
        return 1 if missed else 0
    orders = list(range(4, 13))
    if "--order" in argv:
        orders.append(int(argv[argv.index("--order") + 1]))
    t = run(orders)
    for name, (cases, bad) in t.rows.items():
        print(f"{cases:7d} {'ok  ' if not bad else 'FAIL'} {name}" + (f"  ({bad} failures)" if bad else ""))
    print(f"{len(t.rows)} statements, {t.cases()} cases, {t.failures()} failures  [{time.time() - t0:.0f} s]")
    return 1 if t.failures() else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
