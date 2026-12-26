"""Reviewer's check of family B of problems/isolation_packing_two_trees (account D, model claude-fable-5-2, 2026-12-26).

    uv run python docs/review-d/isolation_packing_family_b_fable_check.py          # k = 1, 2, 3, 4; about 2 s
    uv run python docs/review-d/isolation_packing_family_b_fable_check.py --self-test

The graph is typed in here from the words of PROOF.md, section 7, and nothing is imported from problems/.

  Start with b, c0, y, z and the edges c0 b, c0 y, y b, y z, z b. For i = 1, ..., k-1 add ci, pi, qi, ri, si, ui, vi;
  with c' = c(i-1) the new edges are the triangle p r s, u joined to p and s, v joined to s and r, q joined to p and
  r, c' joined to q and p, and c joined to p, c' and b.

For each k the program checks, by going through subsets and not by any lemma:

  - 7k - 3 vertices and 2n - 3 edges;
  - maximal outerplanar: the graph has exactly one cycle through all vertices, and with the vertices placed on a
    circle in the order of that cycle no two of the other edges cross. Such a drawing has all vertices on the outer
    face, and an outerplanar graph on n vertices has at most 2n - 3 edges, so no edge can be added;
  - domination number: no set of fewer than 2k - 1 vertices dominates, and one of 2k - 1 does;
  - packing number (most vertices with pairwise disjoint closed neighbourhoods): no k + 1 such vertices, and k exist.
"""
from __future__ import annotations

import sys
from itertools import combinations


class Failed(Exception):
    pass


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Failed(message)


def family_b(k: int) -> tuple[list[str], list[tuple[str, str]]]:
    names = ["b", "c0", "y", "z"]
    edges = [("c0", "b"), ("c0", "y"), ("y", "b"), ("y", "z"), ("z", "b")]
    for i in range(1, k):
        c, p, q, r, s, u, v = (f"{letter}{i}" for letter in "cpqrsuv")
        before = f"c{i - 1}"
        names += [c, p, q, r, s, u, v]
        edges += [(p, r), (r, s), (p, s), (u, p), (u, s), (v, s), (v, r), (q, p), (q, r), (before, q), (before, p), (c, p), (c, before), (c, "b")]
    return names, edges


def closed_neighbourhoods(names: list[str], edges: list[tuple[str, str]]) -> list[int]:
    where = {name: j for j, name in enumerate(names)}
    need(len(where) == len(names), "a vertex is named twice")
    out = [1 << j for j in range(len(names))]
    seen = set()
    for a, b in edges:
        need(a != b and frozenset((a, b)) not in seen, f"the edge {a} {b} is a loop or is listed twice")
        seen.add(frozenset((a, b)))
        out[where[a]] |= 1 << where[b]
        out[where[b]] |= 1 << where[a]
    return out


def cycles_through_all(nb: list[int]) -> list[list[int]]:
    """Every cycle through all vertices, once each: it starts at vertex 0 and its second vertex is smaller than its last."""
    n = len(nb)
    found = []
    path = [0]

    def extend(used: int) -> None:
        last = path[-1]
        if len(path) == n:
            if nb[last] & 1 and path[1] < last:
                found.append(path[:])
            return
        for w in range(1, n):
            if nb[last] >> w & 1 and not used >> w & 1:
                path.append(w)
                extend(used | 1 << w)
                path.pop()

    extend(1)
    return found


def is_maximal_outerplanar(nb: list[int], edges: int) -> bool:
    n = len(nb)
    if n < 3 or edges != 2 * n - 3:
        return False
    cycles = cycles_through_all(nb)
    if len(cycles) != 1:
        return False
    place = {v: j for j, v in enumerate(cycles[0])}
    chords = []
    for a in range(n):
        for b in range(a + 1, n):
            if nb[a] >> b & 1:
                i, j = sorted((place[a], place[b]))
                if j - i not in (1, n - 1):
                    chords.append((i, j))
    if len(chords) != n - 3:
        return False
    return not any(a < c < b < d or c < a < d < b for (a, b), (c, d) in combinations(chords, 2))


def domination_number(nb: list[int]) -> tuple[int, tuple[int, ...]]:
    n = len(nb)
    everything = (1 << n) - 1
    for size in range(1, n + 1):
        for chosen in combinations(range(n), size):
            covered = 0
            for v in chosen:
                covered |= nb[v]
            if covered == everything:
                return size, chosen
    raise Failed("no dominating set")


def packing_number(nb: list[int]) -> tuple[int, tuple[int, ...]]:
    n = len(nb)
    best: tuple[int, ...] = ()
    for size in range(1, n + 1):
        witness = None
        for chosen in combinations(range(n), size):
            covered, good = 0, True
            for v in chosen:
                if covered & nb[v]:
                    good = False
                    break
                covered |= nb[v]
            if good:
                witness = chosen
                break
        if witness is None:
            return size - 1, best
        best = witness
    return n, best


def check(k: int) -> str:
    names, edges = family_b(k)
    nb = closed_neighbourhoods(names, edges)
    n = len(names)
    need(n == 7 * k - 3 and len(edges) == 2 * n - 3, f"k = {k}: the numbers of vertices and edges")
    need(is_maximal_outerplanar(nb, len(edges)), f"k = {k}: not a maximal outerplanar graph")
    gamma, dominating = domination_number(nb)
    rho, packing = packing_number(nb)
    need(gamma == 2 * k - 1 and rho == k, f"k = {k}: gamma = {gamma}, rho = {rho}")
    return (
        f"k = {k}: {n} vertices, {len(edges)} edges, maximal outerplanar; gamma = {gamma} "
        f"({' '.join(names[v] for v in dominating)}); rho = {rho} ({' '.join(names[v] for v in packing)}); "
        f"2 gamma = {2 * gamma}, 3 rho = {3 * rho}"
    )


def self_test() -> None:
    names, edges = family_b(3)
    count = 0

    def expect(what: str, value: bool) -> None:
        nonlocal count
        need(value, f"self-test: {what}")
        count += 1

    for j in range(len(edges)):
        nb = closed_neighbourhoods(names, edges[:j] + edges[j + 1 :])
        expect(f"one edge fewer ({edges[j]}) is not maximal outerplanar", not is_maximal_outerplanar(nb, len(edges) - 1))
    crossing = edges[:-1] + [("c2", "y")]  # the same number of edges, but c2 y crosses c0 b and c1 b
    expect("an edge moved across the polygon", not is_maximal_outerplanar(closed_neighbourhoods(names, crossing), len(crossing)))
    # known values: a path on 7 vertices has gamma 3 and rho 3; the sun has gamma 2 and rho 1; C5 has gamma 2, rho 1
    path = closed_neighbourhoods(list("abcdefg"), [(a, b) for a, b in zip("abcdef", "bcdefg")])
    expect("path on 7 vertices", (domination_number(path)[0], packing_number(path)[0]) == (3, 3))
    sun = closed_neighbourhoods(list("abcxyz"), [("a", "b"), ("b", "c"), ("a", "c"), ("x", "a"), ("x", "b"), ("y", "b"), ("y", "c"), ("z", "a"), ("z", "c")])
    expect("the sun", (domination_number(sun)[0], packing_number(sun)[0]) == (2, 1) and is_maximal_outerplanar(sun, 9))
    c5 = closed_neighbourhoods(list("abcde"), [(a, b) for a, b in zip("abcde", "bcdea")])
    expect("the 5-cycle", (domination_number(c5)[0], packing_number(c5)[0]) == (2, 1) and not is_maximal_outerplanar(c5, 5))
    k4 = closed_neighbourhoods(list("abcd"), list(combinations("abcd", 2)))
    expect("K4 is not outerplanar", not is_maximal_outerplanar(k4, 6))
    print(f"SELF-TEST PASSED: {count} cases")


if __name__ == "__main__":
    try:
        if "--self-test" in sys.argv[1:]:
            self_test()
        else:
            for k in (1, 2, 3, 4):
                print(check(k))
            print("ALL CHECKS PASSED")
    except Failed as error:
        print(f"FAILED: {error}")
        sys.exit(1)
