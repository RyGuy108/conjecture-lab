"""Reviewer's checks for problems/isolation_packing_two_trees/RATIO.md (account D, model claude-fable-5-2, 2026-12-26).

    uv run python docs/review-d/isolation_packing_ratio_fable_check.py              # about 2 minutes
    uv run python docs/review-d/isolation_packing_ratio_fable_check.py --more       # also 18 corners, about 5 more minutes
    uv run python docs/review-d/isolation_packing_ratio_fable_check.py --self-test  # wrong inputs are noticed

Nothing is imported from problems/. The only file of the problem that is read is data: ratio.json (the 15 graphs).
gamma is the least size of a set that meets every closed neighbourhood, rho the largest size of a set whose closed
neighbourhoods are pairwise disjoint; a MOP is a triangulated polygon.

  A  For 3 to 11 corners: gamma and rho of every triangulation by going through all vertex subsets, in Python, with the
     triangulations made in a second way for at most 9 corners (all sets of n - 3 diagonals that do not cross). The
     numbers of triangulations for each pair (rho, gamma) equal those of the C program next to this file.
  B  The C program for 3 to 17 corners (all 9,694,845 triangulations of the 17-gon): which triangulations have
     gamma > (3/2) rho. Up to 16 corners only the two of the hexagon that give the sun. With 17 corners: how many, their
     classes under the rotations and reflections of the polygon, gamma and rho of one graph of each class again by
     subsets, and its Hamilton cycles (one, so the classes are the isomorphism classes).
  C  ratio.json: its graphs are triangulations of the 17-gon, and they are exactly the classes found in B.
  D  The family of RATIO.md, section 1, typed from the text, for k = 2, ..., 7: a MOP on 7k - 4 vertices; the
     neighbourhoods and the disjoint sets used in the two bounds; gamma = 2k - 1 and rho = k (by subsets for k <= 4,
     by branching for all k); for k = 3 it is one of the 15 graphs.
  E  From the numbers of B: the least order with rho = 2, gamma = 3 is 10, with rho = 3, gamma = 5 it is 17; up to 16
     corners gamma = (3/2) rho happens only with rho = 2, gamma = 3, from 10 corners on.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from itertools import combinations
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "isolation_packing_ratio_fable_census.c"
RATIO = HERE.parent.parent / "problems" / "isolation_packing_two_trees" / "ratio.json"


class Failed(Exception):
    pass


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Failed(message)


# ---------------------------------------------------------------- graphs on 0..n-1, as lists of neighbour bit masks

def masks(n: int, edges) -> list[int]:
    adj = [0] * n
    for a, b in edges:
        need(a != b and 0 <= a < n and 0 <= b < n, f"bad edge {a} {b}")
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return adj


def polygon(n: int, diagonals) -> list[int]:
    return masks(n, [(v, (v + 1) % n) for v in range(n)] + list(diagonals))


def edge_set(adj: list[int]) -> frozenset:
    return frozenset((a, b) for a in range(len(adj)) for b in range(a + 1, len(adj)) if adj[a] >> b & 1)


def by_subsets(adj: list[int]) -> tuple[int, int]:
    """(rho, gamma), by going through the vertex subsets in order of size."""
    n = len(adj)
    closed = [adj[v] | 1 << v for v in range(n)]
    full = (1 << n) - 1
    gamma = None
    for size in range(1, n + 1):
        for chosen in combinations(range(n), size):
            covered = 0
            for v in chosen:
                covered |= closed[v]
            if covered == full:
                gamma = size
                break
        if gamma:
            break
    rho = 0
    for size in range(1, n + 1):
        found = False
        for chosen in combinations(range(n), size):
            seen = 0
            for v in chosen:
                if seen & closed[v]:
                    break
                seen |= closed[v]
            else:
                found = True
                break
        if not found:
            break
        rho = size
    return rho, gamma


def by_branching(adj: list[int]) -> tuple[int, int]:
    n = len(adj)
    closed = [adj[v] | 1 << v for v in range(n)]
    full = (1 << n) - 1
    conflict = [sum(1 << w for w in range(n) if closed[v] & closed[w]) for v in range(n)]

    def dominate(dominated: int, left: int) -> bool:
        if dominated == full:
            return True
        if left == 0:
            return False
        u = (~dominated & full).bit_length() - 1
        rest = closed[u]
        while rest:
            w = rest.bit_length() - 1
            rest ^= 1 << w
            if dominate(dominated | closed[w], left - 1):
                return True
        return False

    best = 0

    def pack(allowed: int, size: int) -> None:
        nonlocal best
        best = max(best, size)
        if size + allowed.bit_count() <= best:
            return
        v = allowed.bit_length() - 1
        pack(allowed & ~conflict[v], size + 1)
        pack(allowed & ~(1 << v), size)

    gamma = 1
    while not dominate(0, gamma):
        gamma += 1
    pack(full, 0)
    return best, gamma


def crossing(d: tuple[int, int], e: tuple[int, int]) -> bool:
    (a, b), (c, f) = sorted(d), sorted(e)
    return a < c < b < f or c < a < f < b


def triangulations_by_diagonals(n: int):
    diagonals = [(a, b) for a in range(n) for b in range(a + 2, n) if (a, b) != (0, n - 1)]
    for chosen in combinations(diagonals, n - 3):
        if not any(crossing(d, e) for d, e in combinations(chosen, 2)):
            yield chosen


def triangulations_by_apex(n: int):
    def inside(i: int, j: int):
        if j - i < 2:
            yield ()
            return
        for k in range(i + 1, j):
            new = tuple(e for e in ((i, k), (k, j)) if e[1] - e[0] >= 2)
            for left in inside(i, k):
                for right in inside(k, j):
                    yield new + left + right

    yield from inside(0, n - 1)


def canonical(n: int, edges) -> tuple:
    best = None
    for shift in range(n):
        for sign in (1, -1):
            image = tuple(sorted(tuple(sorted(((shift + sign * a) % n, (shift + sign * b) % n))) for a, b in edges))
            if best is None or image < best:
                best = image
    return best


def hamilton_cycles(adj: list[int]) -> list[tuple[int, ...]]:
    """Every Hamilton cycle once: it starts at 0 and its second vertex is smaller than its last."""
    n = len(adj)
    found = []

    def extend(path: list[int], used: int) -> None:
        last = path[-1]
        if len(path) == n:
            if adj[last] & 1 and path[1] < last:
                found.append(tuple(path))
            return
        rest = adj[last] & ~used
        while rest:
            v = rest.bit_length() - 1
            rest ^= 1 << v
            path.append(v)
            extend(path, used | 1 << v)
            path.pop()

    extend([0], 1)
    return found


def is_mop(adj: list[int]) -> bool:
    """A triangulated polygon: one Hamilton cycle, and with it n - 3 chords, no two of which cross."""
    n = len(adj)
    edges = edge_set(adj)
    if n < 3 or len(edges) != 2 * n - 3:
        return False
    cycles = hamilton_cycles(adj)
    if len(cycles) != 1:
        return False
    place = {v: t for t, v in enumerate(cycles[0])}
    chords = [(place[a], place[b]) for a, b in edges if (place[a] - place[b]) % n not in (1, n - 1)]
    return len(chords) == n - 3 and not any(crossing(d, e) for d, e in combinations(chords, 2))


# ---------------------------------------------------------------- the C program

def census(top: int, folder: Path) -> tuple[dict, dict]:
    binary = folder / "census"
    subprocess.run(["cc", "-O2", "-o", str(binary), str(SOURCE)], check=True)
    tally, over = {}, {}
    for n in range(3, top + 1):
        done = subprocess.run([str(binary), str(n)], capture_output=True, text=True)
        need(done.returncode == 0, f"the C program failed for {n} corners: {done.stderr.strip()}")
        tally[n], over[n] = {}, []
        for line in done.stdout.splitlines():
            part = line.split()
            if part[0] == "T":
                tally[n][int(part[2]), int(part[3])] = int(part[4])
            else:
                need(part[0] == "X" and int(part[1]) == n and len(part) == 4 + n, f"unexpected line {line}")
                over[n].append((int(part[2]), int(part[3]), [int(x, 16) for x in part[4:]]))
        need(sum(tally[n].values()) == comb(2 * n - 4, n - 2) // (n - 1), f"not a Catalan number of triangulations for {n} corners")
    return tally, over


# ---------------------------------------------------------------- the family of RATIO.md, section 1

def family(k: int):
    """Names and edges as in the text: b, c0, y, z; then for i = 1..k-1 a block p, q, r, s, u, v and, before the last block, c<i>."""
    need(k >= 2, "k >= 2")
    edges = [("c0", "b"), ("c0", "y"), ("y", "b"), ("y", "z"), ("z", "b")]
    for i in range(1, k):
        p, q, r, s, u, v = (f"{x}{i}" for x in "pqrsuv")
        before = f"c{i - 1}"
        edges += [(p, r), (r, s), (p, s), (u, p), (u, s), (v, s), (v, r), (q, p), (q, r), (before, q), (before, p)]
        if i < k - 1:
            edges += [(f"c{i}", p), (f"c{i}", before), (f"c{i}", "b")]
        else:
            edges.append((p, "b"))
    names = sorted({x for e in edges for x in e})
    return names, edges


def check_family(k: int, subsets: bool, wrong: str = "") -> list[int]:
    names, edges = family(k)
    if wrong == "one edge less":
        edges = edges[:-1]
    if wrong == "crossing":
        edges = [e for e in edges if e != ("p1", "s1")] + [("u1", "r1")]
    index = {x: t for t, x in enumerate(names)}
    n = len(names)
    adj = masks(n, [(index[a], index[b]) for a, b in edges])
    need(n == 7 * k - 4, f"k = {k}: {n} vertices")
    need(len(set(map(frozenset, edges))) == len(edges) == 2 * n - 3, f"k = {k}: the number of edges")
    need(is_mop(adj), f"k = {k}: not a MOP")

    def closed(x: str) -> set:
        return {names[w] for w in range(n) if adj[index[x]] >> w & 1} | {x}

    unions = []
    for i in range(1, k):
        p, q, r, s, u, v = (f"{x}{i}" for x in "pqrsuv")
        before = f"c{i - 1}"
        need(closed(u) == {u, p, s} and closed(v) == {v, s, r} and closed(q) == {q, p, r, before}, f"k = {k}: the neighbourhoods in block {i}")
        need(not closed(u) & closed(v) & closed(q), f"k = {k}: a common vertex in block {i}")
        unions.append(closed(u) | closed(v) | closed(q))
        need(unions[-1] == {u, v, q, p, r, s, before}, f"k = {k}: the union in block {i}")
        block = [p, q, r, s, u, v]
        need(all(closed(a) & closed(b) for a, b in combinations(block, 2)), f"k = {k}: two vertices of block {i} far apart")
        induced = sorted(sorted(e) for e in edges if e[0] in block and e[1] in block)
        need(len(induced) == 9 and sorted(len([e for e in induced if x in e]) for x in block) == [2, 2, 2, 4, 4, 4], f"k = {k}: block {i} is not a sun")
    unions.append(closed("z"))
    need(closed("z") == {"z", "y", "b"}, f"k = {k}: N[z]")
    need(all(not a & b for a, b in combinations(unions, 2)), f"k = {k}: the unions are not disjoint")
    outside = {"b", "y", "z"} | {f"c{j}" for j in range(k - 1)}
    need(outside <= closed("b") and len(outside) + 6 * (k - 1) == n, f"k = {k}: the vertices outside the blocks")
    dominating = {"b"} | {f"{x}{i}" for x in "rs" for i in range(1, k)}
    need(set().union(*(closed(x) for x in dominating)) == set(names), f"k = {k}: b, r_i, s_i do not dominate")
    packing = ["z"] + [f"v{i}" for i in range(1, k)]
    need(all(not closed(a) & closed(b) for a, b in combinations(packing, 2)), f"k = {k}: z, v_i is not a packing")
    rho, gamma = by_branching(adj)
    need((rho, gamma) == (k, 2 * k - 1), f"k = {k}: rho = {rho}, gamma = {gamma}")
    if subsets:
        need(by_subsets(adj) == (rho, gamma), f"k = {k}: subsets and branching differ")
    return adj


def cycle_form(adj: list[int]) -> tuple:
    """The graph of a MOP, relabelled along its Hamilton cycle, in canonical form."""
    cycle = hamilton_cycles(adj)[0]
    place = {v: t for t, v in enumerate(cycle)}
    return canonical(len(adj), [(place[a], place[b]) for a, b in edge_set(adj)])


# ---------------------------------------------------------------- the parts

def part_a(tally: dict, top: int = 11) -> str:
    total = 0
    for n in range(3, top + 1):
        mine = {}
        seen = set()
        for diagonals in triangulations_by_apex(n):
            adj = polygon(n, diagonals)
            seen.add(edge_set(adj))
            pair = by_subsets(adj)
            if n <= 9:
                need(pair == by_branching(adj), f"subsets and branching differ at {n} corners")
            mine[pair] = mine.get(pair, 0) + 1
            total += 1
        need(len(seen) == comb(2 * n - 4, n - 2) // (n - 1), f"{n} corners: the triangulations are not all different")
        if n <= 9:
            need({edge_set(polygon(n, d)) for d in triangulations_by_diagonals(n)} == seen, f"{n} corners: two ways to list the triangulations differ")
        need(mine == tally[n], f"{n} corners: by subsets {mine}, the C program {tally[n]}")
    return f"A  {total} triangulations with 3 to {top} corners: (rho, gamma) by subsets, the same numbers as the C program"


def part_b(tally: dict, over: dict, top: int) -> tuple[str, set]:
    for n in range(3, min(top, 16) + 1):
        if n == 6:
            need(len(over[6]) == 2 and all((rho, gamma) == (1, 2) for rho, gamma, _ in over[6]), "the hexagon")
            for _, _, adj in over[6]:
                need(sorted(bin(x).count("1") for x in adj) == [2, 2, 2, 4, 4, 4], "the hexagon: not the sun")
        else:
            need(not over[n], f"{n} corners: a triangulation with gamma > (3/2) rho")
    classes = {}
    for rho, gamma, adj in over[17]:
        need((rho, gamma) == (3, 5), f"17 corners: rho = {rho}, gamma = {gamma}")
        need(all(adj[v] >> (v + 1) % 17 & 1 for v in range(17)), "17 corners: a side is missing")
        classes.setdefault(canonical(17, edge_set(adj)), []).append(adj)
    sizes = sorted(len(members) for members in classes.values())
    for form in classes:
        adj = masks(17, form)
        need(by_subsets(adj) == (3, 5), "17 corners: gamma and rho by subsets")
        need(hamilton_cycles(adj) == [tuple(range(17))] and is_mop(adj), "17 corners: more than one Hamilton cycle")
    need(len(over[17]) == 510 and len(classes) == 15 and sizes == [34] * 15, f"17 corners: {len(over[17])} triangulations in classes of sizes {sizes}")
    text = (
        f"B  the C program, 3 to 17 corners, {sum(sum(t.values()) for t in tally.values())} triangulations: gamma > (3/2) rho only for the 2 "
        f"triangulations of the hexagon that give the sun and for {len(over[17])} of the 17-gon, all with rho = 3 and gamma = 5; these fall into "
        f"{len(classes)} classes of 34 under rotation and reflection; each class again by subsets, each graph with one Hamilton cycle"
    )
    return text, set(classes)


def part_c(classes: set) -> str:
    if not RATIO.exists():
        return "C  ratio.json is not in this checkout: skipped"
    record = json.loads(RATIO.read_text())
    need(record["least_order"] == 17 and record["how_many"] == 15 and len(record["graphs"]) == 15, "ratio.json: the numbers")
    forms = []
    for diagonals in record["graphs"]:
        chosen = [tuple(d) for d in diagonals]
        need(len(set(chosen)) == 14 and all(0 <= a < b <= 16 and 2 <= b - a <= 15 for a, b in chosen), "ratio.json: not 14 diagonals")
        need(not any(crossing(d, e) for d, e in combinations(chosen, 2)), "ratio.json: two diagonals cross")
        forms.append(canonical(17, edge_set(polygon(17, chosen))))
    need(set(forms) == classes and len(set(forms)) == 15, "ratio.json: its graphs are not the 15 classes")
    return "C  ratio.json: 15 triangulations of the 17-gon, pairwise not isomorphic, and exactly the 15 classes of part B"


def part_d(classes: set, top: int = 7) -> str:
    where = None
    for k in range(2, top + 1):
        adj = check_family(k, subsets=k <= 4)
        if k == 3:
            form = cycle_form(adj)
            need(form in classes, "the graph with k = 3 is not among the 15")
            if RATIO.exists():
                listed = [canonical(17, edge_set(polygon(17, [tuple(d) for d in g]))) for g in json.loads(RATIO.read_text())["graphs"]]
                where = listed.index(form) + 1
    place = f"; for k = 3 it is graph {where} of ratio.json" if where else "; for k = 3 it is one of the 15 classes"
    return f"D  the family for k = 2..{top}: a MOP on 7k - 4 vertices, the sets of the two bounds as stated, gamma = 2k - 1, rho = k{place}"


def part_e(tally: dict, top: int) -> str:
    first = {}
    for n in range(3, top + 1):
        for pair in tally[n]:
            first.setdefault(pair, n)
    need(first.get((2, 3)) == 10 and first.get((3, 5)) == 17, f"least orders: {first.get((2, 3))}, {first.get((3, 5))}")
    equal = sorted({pair for n in range(3, 17) for pair in tally[n] if 2 * pair[1] == 3 * pair[0]})
    need(equal == [(2, 3)], f"equality up to 16 corners: {equal}")
    return "E  least order with rho = 2, gamma = 3: 10; with rho = 3, gamma = 5: 17; up to 16 corners gamma = (3/2) rho only for (2, 3)"


def run(more: bool) -> None:
    start = time.time()
    with tempfile.TemporaryDirectory() as folder:
        top = 18 if more else 17
        tally, over = census(top, Path(folder))
    print(part_a(tally), flush=True)
    text, classes = part_b(tally, over, top)
    print(text, flush=True)
    print(part_c(classes), flush=True)
    print(part_d(classes), flush=True)
    print(part_e(tally, 17), flush=True)
    if more:
        found = {canonical(18, edge_set(adj)) for _, _, adj in over[18]}
        pairs = sorted({(rho, gamma) for rho, gamma, _ in over[18]})
        print(f"F  18 corners: {len(over[18])} triangulations with gamma > (3/2) rho, in {len(found)} classes, with (rho, gamma) in {pairs}", flush=True)
    for n in sorted(tally):
        print(f"   {n} corners:", " ".join(f"({r},{g}):{c}" for (r, g), c in sorted(tally[n].items())))
    print(f"ALL CHECKS PASSED in {time.time() - start:.0f} s")


def self_test() -> None:
    count = 0

    def expect_failure(name, action):
        nonlocal count
        try:
            action()
        except Failed as error:
            print(f"rejected as it should be: {name} ({str(error)[:70]})")
            count += 1
        else:
            raise Failed(f"self-test: {name} was accepted")

    sun = polygon(6, [(0, 2), (2, 4), (0, 4)])
    fan = polygon(6, [(0, 2), (0, 3), (0, 4)])
    need(by_subsets(sun) == (1, 2) == by_branching(sun) and by_subsets(fan) == (1, 1) == by_branching(fan), "the sun and the fan")
    need(is_mop(sun) and is_mop(fan), "the sun and the fan are MOPs")
    need(not is_mop(masks(6, list(edge_set(sun) - {(0, 2)}))), "a MOP with a diagonal removed")
    need(not is_mop(masks(4, [(0, 1), (1, 2), (2, 3), (0, 3), (0, 2), (1, 3)])), "K4")
    need(canonical(6, edge_set(sun)) != canonical(6, edge_set(fan)), "the sun and the fan in one class")
    need(canonical(6, edge_set(polygon(6, [(1, 3), (3, 5), (1, 5)]))) == canonical(6, edge_set(sun)), "the two suns in two classes")
    count += 6
    expect_failure("the family with one edge less", lambda: check_family(3, False, "one edge less"))
    expect_failure("the family with a diagonal flipped", lambda: check_family(3, False, "crossing"))
    expect_failure("a wrong number for the hexagon", lambda: part_a({n: {} for n in range(3, 7)}, 6))
    wrong_classes = {canonical(17, edge_set(polygon(17, [(0, k) for k in range(2, 16)])))}
    expect_failure("the fan on 17 vertices in place of the 15 graphs", lambda: part_d(wrong_classes, 3))
    print(f"SELF-TEST PASSED: {count} cases")


if __name__ == "__main__":
    try:
        if "--self-test" in sys.argv[1:]:
            self_test()
        else:
            run("--more" in sys.argv[1:])
    except Failed as error:
        print(f"FAILED: {error}")
        sys.exit(1)
