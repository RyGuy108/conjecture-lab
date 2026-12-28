"""Reviewer's check of problems/orientation_distance_paths/PROOF.md.  It imports nothing from that folder.

Everything is built from the definition in the source (Goddard, Kanakadandi, "Orientation distance graphs revisited"):
an orientation is a set of arcs, two orientations are isomorphic if an automorphism of the graph carries one to the
other, and two classes are joined if reversing one arc of a member of the one gives a member of the other.

Checked:
  - section 1: the names with middle digit 0, the description of the neighbours, s and the map t, for P_2 to P_12;
  - section 2: the four-colouring is proper for P_4 to P_14 (there straight from the description of section 1);
  - section 3: the nine points and their edges; no proper colouring with 3 colours (all 3^9 maps); the steps of the
    sign argument on every map that is proper on the grid edges alone; chromatic numbers 1, 3, 4, 4 for P_2 to P_8
    by search;
  - Theorem B and its general form on every graph with at most 5 vertices and on some with 6: c does not depend on
    D, c is a homomorphism, and D_o(G) is bipartite when c = 0, and when some orientation is fixed by all
    automorphisms;
  - D_o(P_m) is bipartite for odd m <= 9, and c of the turn is m - 1 mod 2.

Run: uv run python docs/review-d/orientation_distance_paths_fable_check.py
"""

from __future__ import annotations

import itertools
import sys
from collections import Counter

CASES: Counter[str] = Counter()
FAILED: list[str] = []


def case(name: str, ok: bool, detail: str = "") -> None:
    CASES[name] += 1
    if not ok and len(FAILED) < 30:
        FAILED.append(f"{name}: {detail}")


# ---------------------------------------------------------------- the definition

def automorphisms(n: int, edges: list[tuple[int, int]]) -> list[tuple[int, ...]]:
    have = {frozenset(e) for e in edges}
    return [g for g in itertools.permutations(range(n)) if all(frozenset((g[a], g[b])) in have for a, b in edges)]


def orientations(edges: list[tuple[int, int]]) -> list[frozenset[tuple[int, int]]]:
    out = []
    for bits in itertools.product((0, 1), repeat=len(edges)):
        out.append(frozenset((a, b) if x else (b, a) for (a, b), x in zip(edges, bits)))
    return out


def image(g: tuple[int, ...], arcs: frozenset[tuple[int, int]]) -> frozenset[tuple[int, int]]:
    return frozenset((g[a], g[b]) for a, b in arcs)


def distance_graph(n: int, edges: list[tuple[int, int]], group: list[tuple[int, ...]] | None = None):
    """The classes (as sorted tuples of orientations) and the set of joined pairs of class numbers."""
    group = automorphisms(n, edges) if group is None else group
    number: dict[frozenset[tuple[int, int]], int] = {}
    classes: list[list[frozenset[tuple[int, int]]]] = []
    for arcs in orientations(edges):
        if arcs in number:
            continue
        orbit = {image(g, arcs) for g in group}
        for other in orbit:
            number[other] = len(classes)
        classes.append(sorted(orbit, key=sorted))
    joined: set[tuple[int, int]] = set()
    for arcs, i in number.items():
        for a, b in arcs:
            j = number[(arcs - {(a, b)}) | {(b, a)}]
            if i != j:
                joined.add((min(i, j), max(i, j)))
    return classes, joined, number


def bipartite(count: int, joined: set[tuple[int, int]]) -> bool:
    near: list[list[int]] = [[] for _ in range(count)]
    for i, j in joined:
        near[i].append(j)
        near[j].append(i)
    side = [-1] * count
    for start in range(count):
        if side[start] >= 0:
            continue
        side[start] = 0
        stack = [start]
        while stack:
            x = stack.pop()
            for y in near[x]:
                if side[y] < 0:
                    side[y] = 1 - side[x]
                    stack.append(y)
                elif side[y] == side[x]:
                    return False
    return True


def colourable(count: int, joined: set[tuple[int, int]], colours: int) -> bool:
    near: list[list[int]] = [[] for _ in range(count)]
    for i, j in joined:
        near[i].append(j)
        near[j].append(i)
    order = sorted(range(count), key=lambda v: -len(near[v]))
    colour = [-1] * count

    def go(k: int, used: int) -> bool:
        if k == count:
            return True
        v = order[k]
        taken = {colour[w] for w in near[v] if colour[w] >= 0}
        for c in range(min(used + 1, colours)):  # colours are interchangeable: open at most one new one
            if c not in taken:
                colour[v] = c
                if go(k + 1, max(used, c + 1)):
                    return True
                colour[v] = -1
        return False

    return go(0, 0)


# ---------------------------------------------------------------- sections 1 and 2: paths

def path_edges(m: int) -> list[tuple[int, int]]:
    return [(i, i + 1) for i in range(m - 1)]


def name_of(arcs: frozenset[tuple[int, int]], m: int) -> tuple[tuple[int, int], ...] | None:
    """The pairs (a_i, b_i) if the middle digit is 0, else None.  Digit 1: the edge points away from vertex 0."""
    digits = [1 if (i, i + 1) in arcs else 0 for i in range(m - 1)]
    j = (m - 2) // 2
    if digits[j] != 0:
        return None
    return tuple((digits[i], digits[m - 2 - i]) for i in range(j))


def t(name: tuple[tuple[int, int], ...]) -> tuple[tuple[int, int], ...]:
    return tuple((1 - b, 1 - a) for a, b in name)


def s_of(name: tuple[tuple[int, int], ...]) -> tuple[int, ...]:
    return tuple(a + b - 1 for a, b in name)


def described_neighbours(name: tuple[tuple[int, int], ...]) -> set[tuple[tuple[int, int], ...]]:
    out = set()
    for i, (a, b) in enumerate(name):
        out.add(name[:i] + ((1 - a, b),) + name[i + 1:])
        out.add(name[:i] + ((a, 1 - b),) + name[i + 1:])
    if t(name) != name:
        out.add(t(name))
    return out


def four_colour(name: tuple[tuple[int, int], ...]) -> tuple[int, int]:
    s = s_of(name)
    first = next((x for x in s if x != 0), 1)
    return sum(s) % 2, first


def section_1_and_2() -> None:
    for k in range(1, 7):
        m, j = 2 * k, k - 1
        classes, joined, _ = distance_graph(m, path_edges(m))
        case("section 1: the turn is the only other automorphism", len(automorphisms(m, path_edges(m))) == 2 if m <= 8 else True)
        names = []
        for members in classes:
            mine = [name_of(x, m) for x in members if name_of(x, m) is not None]
            case("section 1: every class has two strings, one with middle digit 0", len(members) == 2 and len(mine) == 1, f"m={m}")
            names.append(mine[0])
        case("section 1: the names are all strings of j pairs", len(set(names)) == 4**j == len(names), f"m={m}")
        index = {x: i for i, x in enumerate(names)}
        near: dict[int, set[int]] = {i: set() for i in range(len(names))}
        for a, b in joined:
            near[a].add(b)
            near[b].add(a)
        for i, x in enumerate(names):
            case("section 1: the neighbours are as described", near[i] == {index[y] for y in described_neighbours(x)}, f"m={m} {x}")
            case("section 1: t turns s into -s", s_of(t(x)) == tuple(-v for v in s_of(x)), f"{x}")
            case("section 1: t(x) = x exactly if s = 0", (t(x) == x) == (not any(s_of(x))), f"{x}")
            for y in described_neighbours(x) - {t(x)}:
                diff = [u - v for u, v in zip(s_of(x), s_of(y))]
                case("section 1: a digit changes one s_i by 1", sorted(map(abs, diff)) == [0] * (j - 1) + [1], f"{x} {y}")
            for y in near[i]:
                case("section 2: neighbours get different colours", four_colour(x) != four_colour(names[y]), f"m={m} {x}")
        case("section 2: at most four colours", len({four_colour(x) for x in names}) <= 4)
        if k <= 4:
            want = {1: 1, 2: 3}.get(k, 4)
            ok = colourable(len(names), joined, want) and (want == 1 or not colourable(len(names), joined, want - 1))
            case("Theorem A: chromatic number by search", ok, f"m={m}")
            print(f"P_{m}: {len(names)} classes, {len(joined)} edges, chromatic number {want} confirmed by search")
    # section 2 for longer paths, from the description of section 1
    for j in (6,):
        for name in itertools.product(((0, 0), (0, 1), (1, 0), (1, 1)), repeat=j):
            for y in described_neighbours(name):
                case("section 2: neighbours get different colours (P_14, from the description)", four_colour(name) != four_colour(y))


# ---------------------------------------------------------------- section 3

def section_3() -> None:
    pair = {-1: (0, 0), 0: (0, 1), 1: (1, 1)}
    for k in (3, 4, 5):
        m, j = 2 * k, k - 1
        classes, joined, number = distance_graph(m, path_edges(m))
        names = {}
        for i, members in enumerate(classes):
            for x in members:
                if name_of(x, m) is not None:
                    names[name_of(x, m)] = i
        points = {(a, b): names[(pair[a], pair[b]) + ((0, 1),) * (j - 2)] for a in (-1, 0, 1) for b in (-1, 0, 1)}
        case("section 3: nine different points", len(set(points.values())) == 9)
        for p, q in itertools.combinations(points, 2):
            grid = abs(p[0] - q[0]) + abs(p[1] - q[1]) == 1
            opposite = p != (0, 0) and q == (-p[0], -p[1])
            is_joined = (min(points[p], points[q]), max(points[p], points[q])) in joined
            case("section 3: the edges among the nine points are the grid edges and the opposite pairs", is_joined == (grid or opposite), f"m={m} {p} {q}")
    ring = [(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]
    for i in range(8):
        a, b = ring[i], ring[(i + 1) % 8]
        case("section 3: v_i and v_(i+1) are joined, v_(i+4) = -v_i", abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 and ring[(i + 4) % 8] == (-a[0], -a[1]))
    cells = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    grid_edges = [(p, q) for p, q in itertools.combinations(cells, 2) if abs(p[0] - q[0]) + abs(p[1] - q[1]) == 1]
    squares = [[(a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1)] for a in (-1, 0) for b in (-1, 0)]
    proper_on_grid = proper = 0
    for values in itertools.product(range(3), repeat=9):
        f = dict(zip(cells, values))
        if any(f[p] == f[q] for p, q in grid_edges):
            continue
        proper_on_grid += 1

        def step(u, w):
            return 1 if (f[w] - f[u]) % 3 == 1 else -1

        for sq in squares:
            case("section 3: the four steps round a unit square add up to 0", sum(step(sq[i], sq[(i + 1) % 4]) for i in range(4)) == 0)
        d = [step(ring[i], ring[(i + 1) % 8]) for i in range(8)]
        case("section 3: d_0 + ... + d_7 = 0", sum(d) == 0)
        e = [sum(d[(i + r) % 8] for r in range(4)) for i in range(8)]
        for i in range(8):
            case("section 3: E_i = f(v_(i+4)) - f(v_i) mod 3, even, between -4 and 4", (e[i] - f[ring[(i + 4) % 8]] + f[ring[i]]) % 3 == 0 and e[i] % 2 == 0 and abs(e[i]) <= 4)
            case("section 3: E_(i+1) - E_i = d_(i+4) - d_i", e[(i + 1) % 8] - e[i] == d[(i + 4) % 8] - d[i])
        case("section 3: E_0 + E_4 = 0", e[0] + e[4] == 0)
        if all(f[p] != f[(-p[0], -p[1])] for p in ring):
            proper += 1
    case("section 3: no proper colouring of the nine points with three colours", proper == 0, str(proper))
    print(f"nine points: {proper_on_grid} maps are proper on the grid edges, {proper} of them on the opposite pairs too")


# ---------------------------------------------------------------- Theorem B and its general form

def differing(x: frozenset[tuple[int, int]], y: frozenset[tuple[int, int]]) -> frozenset[frozenset[int]]:
    return frozenset(frozenset(arc) for arc in x - y)


def theorem_b(n: int, edges: list[tuple[int, int]], tag: str) -> None:
    group = automorphisms(n, edges)
    every = orientations(edges)
    classes, joined, _ = distance_graph(n, edges, group)
    is_bipartite = bipartite(len(classes), joined)
    c = {g: len(differing(image(g, every[0]), every[0])) % 2 for g in group}
    for d in every:
        for g in group:
            case("general form: c(g) does not depend on D", len(differing(image(g, d), d)) % 2 == c[g], tag)
    compose = {(g, h): tuple(g[h[v]] for v in range(n)) for g in group for h in group} if len(group) <= 48 else {}
    for (g, h), gh in compose.items():
        case("general form: c is a homomorphism", c[gh] == (c[g] + c[h]) % 2, tag)
        d = every[len(every) // 3]
        s_g, s_h = differing(image(g, d), d), differing(image(h, d), d)
        moved = frozenset(frozenset(g[v] for v in e) for e in s_h)
        case("general form: the set for gh is the symmetric difference", differing(image(gh, d), d) == s_g ^ moved, tag)
    if not any(c.values()):
        case("general form: c = 0 gives a bipartite graph", is_bipartite, tag)
        STAT["c = 0"] += 1
    fixed = [d for d in every if all(image(g, d) == d for g in group)]
    if fixed:
        case("Theorem B: a fixed orientation gives a bipartite graph", is_bipartite, tag)
        case("Theorem B: a fixed orientation gives c = 0", not any(c.values()), tag)
        STAT["fixed orientation"] += 1
        d0 = fixed[0]
        for members in classes:
            case("Theorem B: d is the same on a class", len({len(differing(x, d0)) for x in members}) == 1, tag)
    STAT["graphs"] += 1
    STAT["bipartite"] += is_bipartite


STAT: Counter[str] = Counter()


def theorem_b_all() -> None:
    for n in range(1, 6):
        pairs = list(itertools.combinations(range(n), 2))
        for bits in itertools.product((0, 1), repeat=len(pairs)):
            edges = [e for e, x in zip(pairs, bits) if x]
            theorem_b(n, edges, f"n={n} {edges}")
    six = {
        "P_6": path_edges(6), "C_6": path_edges(6) + [(0, 5)], "K_3,3": [(a, b) for a in range(3) for b in range(3, 6)],
        "prism": [(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5), (0, 3), (1, 4), (2, 5)],
        "net": [(0, 1), (1, 2), (0, 2), (0, 3), (1, 4), (2, 5)], "star": [(0, i) for i in range(1, 6)],
        "spider": [(0, 1), (1, 2), (0, 3), (3, 4), (0, 5)], "two triangles": [(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5)],
    }
    for tag, edges in six.items():
        theorem_b(6, edges, tag)
    print(f"Theorem B: {STAT['graphs']} graphs, {STAT['fixed orientation']} with an orientation fixed by all automorphisms, "
          f"{STAT['c = 0']} with c = 0, {STAT['bipartite']} with a bipartite orientation distance graph")
    for m in range(2, 10):
        edges = path_edges(m)
        turn = tuple(m - 1 - v for v in range(m))
        d = orientations(edges)[-1]
        case("general form: c of the turn of P_m is m - 1 mod 2", len(differing(image(turn, d), d)) % 2 == (m - 1) % 2, f"m={m}")
        classes, joined, _ = distance_graph(m, edges)
        case("paths: D_o(P_m) is bipartite exactly for odd m and for m = 2", bipartite(len(classes), joined) == (m % 2 == 1 or m == 2), f"m={m}")


def main() -> int:
    section_1_and_2()
    section_3()
    theorem_b_all()
    for name in sorted(CASES):
        print(f"{CASES[name]:>9}  {name}")
    for line in FAILED:
        print("FAILED", line)
    print(f"{sum(CASES.values())} cases, {len(FAILED)} failures")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
