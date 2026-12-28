"""Reviewer's check of three frozen Lean statements against their sources (account A). Lean is not needed, standard library only.

    python3 docs/review-a/lean_statements_check_2.py            # about 1 minute
    python3 docs/review-a/lean_statements_check_2.py --wrong    # six wrong variants of the definitions; each must be noticed

The definitions of the three files in ConjectureLab/Challenges/ are written out again here, and what they give is compared with statements
of the sources, mostly ones that the author's own tests (lean_definitions_check.py in each folder) do not use, and with other descriptions of
the same thing.

1. OrientationDistancePaths. For all graphs with at most 6 vertices up to isomorphism: Do(G) from IsOrientation, Iso, Reversal. Against
   Goddard and Kanakadandi: Theorem 1 (bipartite cases), Theorem 2 (the cube of an asymmetric graph), Theorem 6, Theorem 11 (caterpillars),
   Theorem 12 (disjoint unions), Theorem 13. For at most 4 vertices every relation and every bijection is tried, as the file is written.
   Both parts of Claim: P_6, P_8, P_10; every graph with at most 6 vertices.
2. FractionalDefectTwoColours. D(G, 2) exactly: the least of finitely many linear programs, one for each order of the vertices by their usage
   (the source, p. 3 and p. 15), solved with fractions. Against Propositions 1, 2, 3, 7 and Lemma 9 and the Hajos graph. Outerplanar against
   "no K_4 minor and no K_2,3 minor". First part of Claim: every maximal outerplanar graph with at most 7 vertices.
3. RookTotalDomination. gammaT by row sets with column counts, against Table 1 of Carballosa and Wisby (k = 2), (19) (k = 3) and
   Proposition 2.9; f against Table 1 for all boards up to 60 x 60; both parts of Claim on the boards computed.
"""

from __future__ import annotations

import sys
from fractions import Fraction as Fr
from itertools import combinations, combinations_with_replacement, permutations, product

WRONG = ""  # the name of a wrong variant, for --wrong
bad: list[str] = []


def report(ok: bool, text: str) -> None:
    if not ok:
        bad.append(text)
    if not WRONG:
        print(("ok   " if ok else "FAIL ") + text, flush=True)


# ---- graphs up to isomorphism ----

Edge = tuple[int, int]


def all_graphs(n: int) -> list[tuple[Edge, ...]]:
    """One graph of each isomorphism class on 0, ..., n - 1."""
    pairs = list(combinations(range(n), 2))
    index = {p: i for i, p in enumerate(pairs)}
    maps = [[index[min(s[a], s[b]), max(s[a], s[b])] for a, b in pairs] for s in permutations(range(n))]
    seen = bytearray(1 << len(pairs))
    out = []
    for x in range(1 << len(pairs)):
        if not seen[x]:
            bits = [i for i in range(len(pairs)) if x >> i & 1]
            for m in maps:
                seen[sum(1 << m[i] for i in bits)] = 1
            out.append(tuple(pairs[i] for i in bits))
    return out


def automorphisms(n: int, edges: tuple[Edge, ...]) -> list[tuple[int, ...]]:
    adj = {*edges, *((b, a) for a, b in edges)}
    found: list[tuple[int, ...]] = []

    def go(s: tuple[int, ...]) -> None:
        if len(s) == n:
            found.append(s)
            return
        for y in range(n):
            if y not in s and all(((y, s[u]) in adj) == ((len(s), u) in adj) for u in range(len(s))):
                go((*s, y))

    go(())
    return found


def connected(n: int, edges: tuple[Edge, ...]) -> bool:
    reach = {0}
    while True:
        more = {b for a, b in edges if a in reach} | {a for a, b in edges if b in reach}
        if more <= reach:
            return len(reach) == n
        reach |= more


# ---- 1. orientation distance graphs ----


def do_as_written(n: int, edges: tuple[Edge, ...]) -> list[set[int]]:
    """Do(G) from the words of the file: every relation on the vertices, every bijection, every pair of orientations."""
    adj = {*edges, *((b, a) for a, b in edges)}
    cells = [(u, v) for u in range(n) for v in range(n)]
    found = []
    for bits in range(1 << (n * n)):
        d = {c for i, c in enumerate(cells) if bits >> i & 1}
        if all((((u, v) in d or (v, u) in d) == ((u, v) in adj)) and not ((u, v) in d and (v, u) in d) for u, v in cells):
            found.append(d)
    perms = list(permutations(range(n)))
    cls: list[int] = []
    for d in found:
        same = [cls[i] for i in range(len(cls)) if any(all(((u, v) in d) == ((s[u], s[v]) in found[i]) for u, v in cells) for s in perms)]
        cls.append(same[0] if same else max(cls, default=-1) + 1)
    near: list[set[int]] = [set() for _ in range(max(cls) + 1)]
    for i, d in enumerate(found):
        for j, e in enumerate(found):
            back = any(all(((a, b) in e) == (((a, b) in d and (a, b) != (u, v)) or (a, b) == (v, u)) for a, b in cells) for u, v in d)
            if back and cls[i] != cls[j]:
                near[cls[i]].add(cls[j])
                near[cls[j]].add(cls[i])
    return near


def do_graph(n: int, edges: tuple[Edge, ...], maps: list[tuple[int, ...]] | None = None) -> tuple[list[set[int]], list[int]]:
    """Do(G) with orientations as bit strings (bit i: edge i points from its larger end), and the sizes of the classes."""
    index = {e: i for i, e in enumerate(edges)}
    moves = []
    for s in automorphisms(n, edges) if maps is None else maps:
        moves.append([(index[min(s[a], s[b]), max(s[a], s[b])], int(s[a] > s[b])) for a, b in edges])
    if WRONG == "labelled":
        moves = moves[:1]
    m = len(edges)
    name = [-1] * (1 << m)
    size = []
    for x in range(1 << m):
        if name[x] < 0:
            orbit = {sum(((x >> i & 1) ^ f) << j for i, (j, f) in enumerate(move)) for move in moves}
            for y in orbit:
                name[y] = len(size)
            size.append(len(orbit))
    near: list[set[int]] = [set() for _ in size]
    for x in range(1 << m):
        flips = [1 << i for i in range(m)] if WRONG != "two arcs" else [1 << i | 1 << j for i, j in combinations(range(m), 2)]
        for f in flips:
            if name[x] != name[x ^ f]:
                near[name[x]].add(name[x ^ f])
    return near, size


def bipartite(near: list[set[int]]) -> bool:
    side: dict[int, int] = {}
    for start in range(len(near)):
        if start in side:
            continue
        side[start] = 0
        todo = [start]
        while todo:
            x = todo.pop()
            for y in near[x]:
                if y not in side:
                    side[y] = 1 - side[x]
                    todo.append(y)
                elif side[y] == side[x]:
                    return False
    return True


def colourable(near: list[set[int]], colours: int) -> bool:
    """Backtracking; the next vertex is one with the fewest colours left."""
    left = [(1 << colours) - 1] * len(near)
    done: set[int] = set()

    def go(used: int) -> bool:
        if len(done) == len(near):
            return True
        x = min((y for y in range(len(near)) if y not in done), key=lambda y: (left[y].bit_count(), -len(near[y])))
        done.add(x)
        for c in range(min(colours, used + 1)):
            if left[x] >> c & 1:
                hit = [y for y in near[x] if y not in done and left[y] >> c & 1]
                for y in hit:
                    left[y] ^= 1 << c
                if all(left[y] for y in hit) and go(max(used, c + 1)):
                    return True
                for y in hit:
                    left[y] ^= 1 << c
        done.discard(x)
        return False

    sys.setrecursionlimit(10000)
    return go(0)


def same_graph(a: list[set[int]], b: list[set[int]]) -> bool:
    """Isomorphism of two connected graphs, by extending a map along a search order."""
    if sorted(map(len, a)) != sorted(map(len, b)):
        return False
    order, seen = [0], {0}
    for x in order:
        for y in sorted(a[x]):
            if y not in seen:
                seen.add(y)
                order.append(y)
    if len(order) != len(a):
        return False
    image: dict[int, int] = {}

    def go(i: int) -> bool:
        if i == len(order):
            return True
        x = order[i]
        back = [image[y] for y in a[x] if y in image]
        for y in set.intersection(*(b[z] for z in back)) if back else range(len(b)):
            if y not in image.values() and len(a[x]) == len(b[y]) and sum(z in b[y] for z in image.values()) == len(back):
                image[x] = y
                if go(i + 1):
                    return True
                del image[x]
        return False

    return go(0)


def cube(m: int) -> list[set[int]]:
    return [{x ^ 1 << i for i in range(m)} for x in range(1 << m)]


def path(n: int) -> tuple[Edge, ...]:
    return tuple((i, i + 1) for i in range(n - 1))


def times(a: list[set[int]], b: list[set[int]]) -> list[set[int]]:
    return [{x * len(b) + z for z in b[y]} | {w * len(b) + y for w in a[x]} for x in range(len(a)) for y in range(len(b))]


def part1(most: int) -> None:
    graphs = [(n, g) for n in range(1, most + 1) for g in all_graphs(n)]
    data = {}
    for n, g in graphs:
        maps = automorphisms(n, g)
        data[n, g] = (maps, *do_graph(n, g, maps))
    small = [(n, g) for n, g in graphs if n <= (4 if not WRONG else 3)]
    report(all(same_as_classes(do_as_written(n, g), data[n, g][1]) for n, g in small), f"Do(G) as written (all relations, all bijections) on the {len(small)} graphs with at most {small[-1][0]} vertices")

    one = asym = thirteen = 0
    ok1 = ok2 = ok13 = True
    for (n, g), (maps, near, _) in data.items():
        side = bipartition(n, g)
        if side is not None and connected(n, g) and (2 * sum(side) != n or len(g) % 2 == 0):
            one += 1
            ok1 &= bipartite(near)
        if len(maps) == 1:
            asym += 1
            ok2 &= same_graph(near, cube(len(g)))
        if len(maps) == 2:
            moved = [v for v in range(n) if maps[1][v] != v]
            if len(moved) == 2 and (moved[0], moved[1]) not in g:
                thirteen += 1
                ok13 &= bipartite(near)
    report(ok1 and one > 0, f"source, Theorem 1: Do(G) is bipartite for the {one} connected bipartite graphs with parts of different sizes or an even number of edges")
    report(ok2 and asym > 0, f"source, Theorem 2: Do(G) is the cube for the {asym} asymmetric graphs")
    report(ok13 and thirteen > 0, f"source, Theorem 13: Do(G) is bipartite for the {thirteen} graphs whose only non-trivial automorphism exchanges two non-adjacent vertices")

    ladder = tuple([(0, 1), (1, 2), (2, 3)] + [(i, i + 4) for i in range(4)])
    p8 = do_graph(8, path(8))[0]
    report(same_graph(do_graph(8, ladder)[0], p8), "source, Theorem 11: Do(I_4) is isomorphic to Do(P_8)")
    ok = True
    for (n1, g1), (n2, g2) in (((3, path(3)), (2, path(2))), ((4, path(4)), (3, path(3))), ((4, path(4)), (3, ((0, 1), (0, 2), (1, 2)))), ((4, ((0, 1), (0, 2), (0, 3))), (4, path(4)))):
        union = g1 + tuple((a + n1, b + n1) for a, b in g2)
        ok &= same_graph(do_graph(n1 + n2, union)[0], times(do_graph(n1, g1)[0], do_graph(n2, g2)[0]))
    report(ok, "source, Theorem 12: Do of a disjoint union of two different connected graphs is the product (four unions)")
    ok = True
    for k in (2, 3, 4):
        near = do_graph(2 * k, path(2 * k))[0]
        ok &= len(near) == 4 ** (k - 1) and sum(map(len, near)) // 2 >= (2 * k - 2) * 4 ** (k - 1) // 2
    report(ok, "source, Theorem 6: Do(P_2k) has 2^(2k-2) vertices and at least the edges of the cube, k = 2, 3, 4")

    for k in (3, 4, 5) if not WRONG else (3,):
        near = do_graph(2 * k, path(2 * k))[0]
        report(colourable(near, 4) and not colourable(near, 3), f"Claim, first part, k = {k}: Do(P_{2 * k}) has chromatic number 4")
    fixed = [key for key, (_, _, size) in data.items() if 1 in size]
    report(all(bipartite(data[key][1]) for key in fixed), f"Claim, second part: Do(G) is bipartite for the {len(fixed)} of {len(data)} graphs that have an orientation isomorphic to no other")
    if not WRONG:
        rest = [key for key in data if key not in fixed]
        print(f"     (of the other {len(rest)} graphs, {sum(not bipartite(data[key][1]) for key in rest)} have an odd cycle in Do(G), so the hypothesis matters)")


def bipartition(n: int, g: tuple[Edge, ...]) -> list[int] | None:
    for bits in product((0, 1), repeat=n):
        if all(bits[a] != bits[b] for a, b in g):
            return list(bits)
    return None


def same_as_classes(a: list[set[int]], b: list[set[int]]) -> bool:
    """Isomorphism of small graphs, connected or not."""
    if len(a) != len(b) or sorted(map(len, a)) != sorted(map(len, b)):
        return False
    return len(a) == 1 or same_graph([s | {len(a)} for s in a] + [set(range(len(a)))], [s | {len(b)} for s in b] + [set(range(len(b)))])


# ---- 2. fractional defect ----


def defect(near: list[set[int]], usage: list[tuple[Fr, ...]], v: int) -> Fr:
    pick = max if WRONG == "max" else min
    return sum((pick(a, b) for w in near[v] for a, b in zip(usage[v], usage[w], strict=True)), Fr(0))


def simplex(rows: list[list[Fr]], right: list[Fr], goal: list[Fr]) -> tuple[Fr, list[Fr]]:
    """The largest goal.x over x >= 0, rows x <= right, with right >= 0 (Bland's rule)."""
    m, n = len(rows), len(goal)
    table = [[*r, *(Fr(int(i == j)) for j in range(m)), b] for i, (r, b) in enumerate(zip(rows, right, strict=True))]
    last = [*(-g for g in goal), *(Fr(0) for _ in range(m + 1))]
    base = [n + i for i in range(m)]
    while (c := next((j for j in range(n + m) if last[j] < 0), None)) is not None:
        r = min((i for i in range(m) if table[i][c] > 0), key=lambda i: (table[i][-1] / table[i][c], base[i]))
        p = table[r][c]
        table[r] = [x / p for x in table[r]]
        for i in range(m):
            if i != r and table[i][c]:
                q = table[i][c]
                table[i] = [x - q * y if y else x for x, y in zip(table[i], table[r], strict=True)]
        q = last[c]
        last = [x - q * y if y else x for x, y in zip(last, table[r], strict=True)]
        base[r] = c
    x = [Fr(0)] * (n + m)
    for i, b in enumerate(base):
        x[b] = table[i][-1]
    return last[-1], x[:n]


def least_defect(near: list[set[int]], maps: list[tuple[int, ...]]) -> Fr:
    """D(G, 2). For a fixed order v_1, ..., v_n of the vertices by their usage r of the first colour, r(v_i) = d_1 + ... + d_i with d >= 0 and
    sum d <= 1, and the defect of v is deg(v) - sum over neighbours of |r(v) - r(w)|, which is linear in d. The best colouring of each program is
    put into the definition of the defect again."""
    n = len(near)
    top = max(map(len, near))
    best: Fr | None = None
    for order in permutations(range(n)):
        if any(tuple(s[v] for v in order) < order or tuple(s[v] for v in reversed(order)) < order for s in maps):
            continue  # a symmetry, or the exchange of the two colours, gives an earlier order
        place = {v: i for i, v in enumerate(order)}
        rows, right = [[Fr(0)] + [Fr(1)] * n], [Fr(1)]
        for v in range(n):
            row = [Fr(1)] + [Fr(0)] * n
            for w in near[v]:
                for i in range(min(place[v], place[w]) + 1, max(place[v], place[w]) + 1):
                    row[i + 1] -= 1
            rows.append(row)
            right.append(Fr(top - len(near[v])))
        value, x = simplex(rows, right, [Fr(1)] + [Fr(0)] * n)
        if best is None or top - value < best:
            best = top - value
            red = {v: sum(x[1 : i + 2], Fr(0)) for v, i in place.items()}
            usage = [(red[v], 1 - red[v]) for v in range(n)]
            if max(defect(near, usage, v) for v in range(n)) != best:
                return Fr(-1)  # the definition and the program disagree
    assert best is not None
    return best


def neighbours(n: int, edges: tuple[Edge, ...]) -> list[set[int]]:
    near: list[set[int]] = [set() for _ in range(n)]
    for a, b in edges:
        near[a].add(b)
        near[b].add(a)
    return near


def outerplanar(n: int, edges: tuple[Edge, ...]) -> bool:
    """Outerplanar of the file: a numbering e with no edges ab, cd and e a < e c < e b < e d. Vertices are given the numbers 0, 1, ... in turn."""
    near = neighbours(n, edges)

    def crosses(p: int, q: int, r: int, s: int) -> bool:
        p, q, r, s = min(p, q), max(p, q), min(r, s), max(r, s)
        if WRONG == "nested":
            return p < r < s < q or r < p < q < s
        return p < r < q < s or r < p < s < q

    def go(at: list[int], chords: list[Edge]) -> bool:
        if len(at) == n:
            return True
        for v in range(n):
            if v not in at:
                new = [(i, len(at)) for i, u in enumerate(at) if u in near[v]]
                if not any(crosses(*x, *y) for x in new for y in chords + new) and go([*at, v], chords + new):
                    return True
        return False

    return go([], [])


def has_minor(n: int, edges: tuple[Edge, ...]) -> bool:
    """A K_4 or K_2,3 minor, by contracting edges in every way."""
    seen: set[frozenset[frozenset[int]]] = set()

    def go(g: frozenset[frozenset[int]]) -> bool:
        if g in seen:
            return False
        seen.add(g)
        near: dict[int, set[int]] = {}
        for e in g:
            a, b = tuple(e)
            near.setdefault(a, set()).add(b)
            near.setdefault(b, set()).add(a)
        if any(len(near[a] & near[b] - {a, b}) >= 3 for a, b in combinations(near, 2)):
            return True
        if any(all(b in near[a] for a, b in combinations(q, 2)) for q in combinations(near, 4)):
            return True
        for e in g:
            a, b = tuple(e)
            if go(frozenset(frozenset(a if x == b else x for x in f) for f in g if f != e)):
                return True
        return False

    return go(frozenset(frozenset(e) for e in edges))


def rook(n: int, m: int) -> tuple[Edge, ...]:
    """The product of two complete graphs; the cell (i, j) has the number i m + j."""
    return tuple((x, y) for x, y in combinations(range(n * m), 2) if (x // m == y // m) != (x % m == y % m))


def part2(most: int) -> None:
    def value(n: int, edges: tuple[Edge, ...]) -> Fr:
        return least_defect(neighbours(n, edges), automorphisms(n, edges))

    def complete(n: int) -> tuple[Edge, ...]:
        return tuple(combinations(range(n), 2))

    def fan(n: int) -> tuple[Edge, ...]:
        return tuple([(0, i) for i in range(1, n + 1)] + [(i, i + 1) for i in range(1, n)])

    def parts(a: int, b: int, c: int) -> tuple[Edge, ...]:
        of = [0] * a + [1] * b + [2] * c
        return tuple((x, y) for x, y in combinations(range(a + b + c), 2) if of[x] != of[y])

    report(all(value(n, complete(n)) == (n + 1) // 2 - 1 for n in range(1, 7)), "source, Proposition 1: D(K_n, 2) = ceil(n/2) - 1, n = 1..6")
    report(value(2, fan(1)) == 0 and value(3, fan(2)) == 1 and all(value(n + 1, fan(n)) == Fr(2 * (n // 3), n // 3 + 1) for n in range(3, 7)), "source, Proposition 2: D of the fans F_1 to F_6")
    report(all(value(n + 1, (*fan(n), (1, n))) == Fr(2 * -(-n // 3), 1 - (-n // 3)) for n in range(3, 7 if not WRONG else 5)), "source, Proposition 3: D of the wheels")
    triples = [(1, 1, 1), (1, 1, 2), (1, 2, 2), (1, 2, 3), (2, 2, 2), (1, 1, 4), (2, 2, 3)][: 7 if not WRONG else 4]
    report(all(value(a + b + c, parts(a, b, c)) == Fr(b * c, b + c - a) for a, b, c in triples), f"source, Proposition 7: D(K_a,b,c) = bc/(b + c - a) for {len(triples)} triples")
    hajos = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (1, 4), (2, 4), (0, 5), (2, 5))
    report(value(6, hajos) == Fr(4, 3), "source, p. 2: D of the Hajos graph is 4/3")
    if not WRONG:
        report(value(9, rook(3, 3)) == 2, "source, Lemma 9: D(K_3 [] K_3, 2) = 2, so the condition mn > 9 is needed")
        least = [value(n, g) for n in range(2, 6) for g in all_graphs(n) if g]
        report(all(x == 0 or x >= 1 for x in least), f"source, Lemma 3: D(G, 2) is 0 or at least 1 ({len(least)} graphs)")

    graphs = [(n, g) for n in range(1, most + 1) for g in all_graphs(n)]
    mine = [outerplanar(n, g) for n, g in graphs]
    report(mine == [not has_minor(n, g) for n, g in graphs], f"Outerplanar is 'no K_4 minor and no K_2,3 minor' on all {len(graphs)} graphs with at most {most} vertices ({sum(mine)} outerplanar)")
    if WRONG:
        return
    # A graph with 7 vertices is maximal outerplanar exactly if it is a triangulated heptagon.
    full = {(n, g) for (n, g), yes in zip(graphs, mine, strict=True) if yes and n >= 3 and len(g) == 2 * n - 3}
    seven = set()
    for n, g in [x for x in full if x[0] == 6]:
        for a, b in g:
            if outerplanar(7, (*g, (a, 6), (b, 6))):
                seven.add((7, (*g, (a, 6), (b, 6))))
    values = [value(n, g) for n, g in sorted(full | seven)]
    report(max(values) < 2, f"Claim, first part: D(G, 2) < 2 for {len(values)} triangulated polygons with 3 to 7 vertices (every maximal outerplanar graph; more edges never lower D); largest {max(values)}")
    b = Fr(1, 13)
    boards = (
        (3, 5, Fr(38, 13), (0, 8 * b, 0, 0, 0, 8 * b, 1, 11 * b, 0, 1, 0, 11 * b, 6 * b, 1, 1)),
        (3, 7, Fr(42, 11), tuple(Fr(x, 11) for x in (11, 0, 11, 4, 11, 11, 0, 8, 0, 11, 11, 4, 1, 0, 11, 0, 8, 0, 11, 0, 1))),
        (3, 9, Fr(14, 3), tuple(Fr(x, 3) for x in (2, 0, 0, 0, 2, 0, 0, 0, 2, 0, 3, 3, 0, 3, 3, 3, 0, 3, 3, 0, 3, 3, 3, 0, 3, 3, 0))),
    )
    ok = True
    for m, n, printed, red in boards:
        near = neighbours(n * m, rook(n, m))
        ok &= max(defect(near, [(Fr(r), 1 - r) for r in red], v) for v in range(n * m)) == printed < (m + 1) // 2 + (n + 1) // 2 - 2
    report(ok, "source, p. 15 and 16: the matrices for K_3 [] K_5, K_7, K_9 have defects 38/13, 42/11, 14/3, below the bound (Claim, second part)")
    ok = all(((m + 1) // 2 + (n + 1) // 2 - 2 == Fr(m + n, 2) - 1) == (m * n % 2 == 1) for m in range(3, 30) for n in range(3, 30))
    report(ok, "the bound of the source, ceil(m/2) + ceil(n/2) - 2, is (m + n)/2 - 1 exactly for odd mn")


# ---- 3. rook's graph ----


def gammas(n: int, m: int, most: int) -> dict[int, int]:
    """gammaT(rook n m, k) for k = 1, ..., most, over all sets up to the order of the rows. The number of neighbours of a cell in S is counted
    in its row and in its column, itself left out. 0 if there is no set, as in the file."""
    best = dict.fromkeys(range(1, most + 1), 0)
    masks = [[x >> j & 1 for j in range(m)] for x in range(1 << m)]
    for rows in combinations_with_replacement(range(1 << m), n):
        size = sum(r.bit_count() for r in rows)
        if all(best[k] and best[k] <= size for k in best):
            continue
        column = [sum(c) for c in zip(*(masks[r] for r in rows), strict=True)]
        own = 1 if WRONG == "closed" else 2
        k = min(r.bit_count() + c - own * x for r in set(rows) for c, x in zip(column, masks[r], strict=True))
        for j in range(1, min(k, most) + 1):
            if not best[j] or size < best[j]:
                best[j] = size
    return best


def f(n: int, m: int, k: int) -> int:
    """The formula of the file: the least T with Admissible n m a (k - a) T, then the least over a = 0, ..., k."""
    up = 1 if WRONG == "round up" else 0

    def part(a: int, b: int) -> int:
        t = max(a * n, b * m)
        while t + a * ((t - a * n + up) // 2) + b * ((t - b * m + up) // 2) < a * n + b * m:
            t += 1
        return t

    return min(part(a, k - a) for a in range(k + 1))


# Table 1 of the source: gamma_2t(K_n [] K_m) = min(6 floor(n/8) + 6 floor(m/8) + entry, 2n) for 2 <= n <= m.
TABLE = [
    (0, 1, 2, 3, 4, 4, 5, 6),
    (1, 2, 3, 3, 4, 5, 6, 7),
    (2, 3, 4, 4, 5, 6, 6, 7),
    (3, 3, 4, 5, 6, 7, 7, 8),
    (4, 4, 5, 6, 6, 7, 8, 9),
    (4, 5, 6, 7, 7, 8, 9, 9),
    (5, 6, 6, 7, 8, 9, 10, 10),
    (6, 7, 7, 8, 9, 9, 10, 11),
]


def table1(n: int, m: int) -> int:
    return min(6 * (n // 8) + 6 * (m // 8) + TABLE[n % 8][m % 8], 2 * n)


def part3() -> None:
    boards = [(2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (3, 3), (3, 4), (3, 5), (3, 6), (4, 4), (4, 5)]
    if not WRONG:
        boards += [(2, 7), (3, 7), (3, 8), (4, 6), (5, 5)]
    value = {(n, m): gammas(n, m, 6) for n, m in boards}
    report(all(v[2] == table1(n, m) for (n, m), v in value.items()), f"source, Theorem 3.12 and Table 1: gamma_2t on {len(boards)} boards")
    three = {4: 10, 5: 12}
    report(all(value[n, n][3] == three[n] for n in three if (n, n) in value), "source, (19): gamma_3t(K_4 [] K_4) = 10" + ("" if WRONG else " and gamma_3t(K_5 [] K_5) = 12"))
    report(all(value[k + 2, k + 2][k] == 2 * -(-k // 2) * (k + 2 + (-k // 2)) for k in (2, 3) if (k + 2, k + 2) in value), "source, Proposition 2.9: K_(k+2) [] K_(k+2), k = 2, 3")
    report(all(f(n, m, 2) == table1(n, m) for n in range(2, 61) for m in range(n, 61)), "f(n, m, 2) is the value of Table 1 for all 2 <= n <= m <= 60")
    printed = dict(zip(range(4, 14), (10, 12, 14, 16, 18, 21, 22, 25, 28, 29), strict=True))
    report(all(f(n, n, 3) <= v for n, v in printed.items()), "f(n, n, 3) is at most the value of (19), n = 4..13: " + ", ".join(f"{f(n, n, 3)}/{v}" for n, v in printed.items()))
    pairs = [(n, m, k, v) for (n, m), vs in value.items() for k, v in vs.items() if v]
    report(all(f(n, m, k) <= v for n, m, k, v in pairs) and all(f(m, n, k) == f(n, m, k) for n, m, k, _ in pairs), f"Claim, first part: f <= gamma on {len(pairs)} boards with a k, in both orders of n and m")
    long = [(n, m, k, vs[k]) for (n, m), vs in value.items() for k in vs if k <= m and (2 * k + 1) * n <= 3 * m]
    report(len(long) > 5 and all(v == k * n == f(n, m, k) for n, m, k, v in long), f"Claim, second part: gamma = f = kn on {len(long)} long boards")


def main() -> int:
    global WRONG
    if "--wrong" not in sys.argv:
        part1(6)
        part2(6)
        part3()
        print("failures:", len(bad))
        return 1 if bad else 0
    missed = 0
    for name, run in (("labelled", lambda: part1(4)), ("two arcs", lambda: part1(4)), ("max", lambda: part2(4)), ("nested", lambda: part2(5)), ("closed", part3), ("round up", part3)):
        WRONG = name
        bad.clear()
        try:
            run()
        except (AssertionError, ValueError, KeyError) as error:
            bad.append(repr(error))
        print(f"{'ok   noticed' if bad else 'FAIL not noticed'}: {name} ({len(bad)} checks fail)")
        missed += not bad
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
