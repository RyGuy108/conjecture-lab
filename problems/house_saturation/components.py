"""Finite enumeration behind Lemma 5.3 and Lemma 6.4 of PROOF.md.

    python3 components.py            # a few seconds

A component K of the third layer is described by a connected graph on its vertices, by the number
k_o(x) of neighbours outside W in the second layer for each x, and by the sets T of children in K of
the vertices of W that touch K. PROOF.md gives

    2 net(K) = sum_x 2 k_o(x) - |K| - 2 + 2 cyc(K) + sum_T (2 |T| - 1).

Conditions used: every x has an upper neighbour; every degree is at least 2; and an x with
k_o(x) = 0 lies in a triangle with some w in W, so that some T holds x and a neighbour of x, and then
d(x) >= 3 (Case 3 has no vertex of degree 2 in a triangle).
Why finite: an x with k_o(x) = 0 lies in a set T with |T| >= 2, so with z such vertices these sets
add at least 3z/2 to the sum, and 2 net >= 2(|K| - z) - |K| - 2 + 3z/2 = |K| - z/2 - 2 >= |K|/2 - 2.
Hence |K| <= 4 net + 4: at most 6 vertices for net <= 1/2 and at most 8 for net <= 1.
For the second list only components with some k_o(x) >= 2 are wanted; there the same count gives
2 net >= |K|/2 - 2 + 2, so |K| <= 4 net = 4.
"""

from __future__ import annotations

from itertools import combinations, permutations

Shape = tuple[tuple[tuple[int, int], ...], tuple[int, ...], tuple[tuple[int, ...], ...]]


def connected_graphs(n: int, extra: int) -> list[tuple[tuple[int, int], ...]]:
    """Connected graphs on 0..n-1 with at most n - 1 + extra edges, one per isomorphism class."""
    pairs = list(combinations(range(n), 2))
    out: dict = {}
    for m in range(n - 1, min(len(pairs), n - 1 + extra) + 1):
        for edges in combinations(pairs, m):
            reach = {0}
            while True:
                more = {b for e in edges for a, b in (e, e[::-1]) if a in reach} - reach
                if not more:
                    break
                reach |= more
            if len(reach) == n:
                degree = sorted((sum(v in e for e in edges), v) for v in range(n))
                if [v for _, v in degree] != list(range(n)):
                    continue  # each class has a member with vertices sorted by degree
                out.setdefault(canon(n, edges), edges)
    return list(out.values())


def canon(n: int, edges: tuple[tuple[int, int], ...], ko: tuple[int, ...] = (), sets: tuple = ()) -> tuple:
    best = None
    for p in permutations(range(n)):
        image = (
            tuple(sorted(tuple(sorted((p[a], p[b]))) for a, b in edges)),
            tuple(k for _, k in sorted((p[v], k) for v, k in enumerate(ko))),
            tuple(sorted(tuple(sorted(p[v] for v in t)) for t in sets)),
        )
        if best is None or image < best:
            best = image
    return best


def shapes(limit: int, sizes: range, some_two: bool) -> list[tuple[int, Shape]]:
    """All shapes with 2 net <= limit."""
    found = {}
    for n in sizes:
        subsets = [t for r in range(1, n + 1) for t in combinations(range(n), r)]
        for edges in connected_graphs(n, (limit + 4) // 2):
            cyc = len(edges) - n + 1
            nbrs = [{b for e in edges for a, b in (e, e[::-1]) if a == v} for v in range(n)]
            budget = limit + n + 2 - 2 * cyc

            def leaf(ko: list[int], sets: list[tuple[int, ...]], left: int) -> None:
                kw = [sum(v in t for t in sets) for v in range(n)]
                for v in range(n):
                    if ko[v] + kw[v] == 0 or ko[v] + kw[v] + len(nbrs[v]) < 2:
                        return
                    if ko[v] == 0 and not any(v in t and nbrs[v] & set(t) for t in sets):
                        return
                    if ko[v] == 0 and kw[v] + len(nbrs[v]) < 3:
                        return
                if some_two and max(ko) < 2:
                    return
                found.setdefault(canon(n, edges, tuple(ko), tuple(sets)), limit - left)

            def choose_sets(ko: list[int], sets: list[tuple[int, ...]], start: int, left: int) -> None:
                leaf(ko, sets, left)
                for i in range(start, len(subsets)):
                    if 2 * len(subsets[i]) - 1 <= left:
                        choose_sets(ko, [*sets, subsets[i]], i, left - 2 * len(subsets[i]) + 1)

            def choose_ko(ko: list[int], left: int) -> None:
                if len(ko) == n:
                    choose_sets(ko, [], 0, left)
                    return
                for k in range(left // 2 + 1):
                    choose_ko([*ko, k], left - 2 * k)

            choose_ko([], budget)
    return sorted((value, shape) for shape, value in found.items())


def main() -> None:
    print("2 net <= 1:   (edges of K), (k_o), (sets T)")
    for value, shape in shapes(1, range(1, 7), False):
        print(value, *shape)
    print("2 net <= 2 with some k_o >= 2 and a vertex x with k_o(x) >= 2 and d(x) >= 3:")
    for value, (edges, ko, sets) in shapes(2, range(1, 5), True):
        for x, k in enumerate(ko):
            if k >= 2 and k + sum(x in t for t in sets) + sum(x in e for e in edges) >= 3:
                print(value, edges, ko, sets)
                break


if __name__ == "__main__":
    main()
