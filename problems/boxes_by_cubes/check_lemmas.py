"""Test the statements of PROOF.md on small cases, from the definition of a tiling.

The only source of tilings here is `tile`, a SAT encoding of "every unit cell lies in exactly one cube of side >= 2".
Regions, projections and row counts are read off the tilings it returns; no formula of the proof is used to make them.
"""

from __future__ import annotations

import sys
from collections import defaultdict
from itertools import combinations, product
from math import gcd
from pathlib import Path

from pysat.solvers import Cadical153

HERE = Path(__file__).parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import verify

Cube = tuple[int, int, int, int]  # side, then the lowest corner


def tile(x: int, y: int, z: int, sides: list[int] | None = None, forced: tuple[Cube, ...] = ()) -> list[Cube] | None:
    """One tiling of the box x, y, z by cubes of the given sides (all sides >= 2 if none are given), or None."""
    cubes: list[Cube] = []
    over = defaultdict(list)
    for s in sides or range(2, min(x, y, z) + 1):
        for a, b, c in product(range(x - s + 1), range(y - s + 1), range(z - s + 1)):
            cubes.append((s, a, b, c))
            for d in product(range(s), repeat=3):
                over[a + d[0], b + d[1], c + d[2]].append(len(cubes))
    if len(over) < x * y * z:
        return None
    top = len(cubes)
    with Cadical153() as solver:
        for where in over.values():
            solver.add_clause(where)
            if len(where) <= 5:
                solver.append_formula([[-p, -q] for p, q in combinations(where, 2)])
                continue
            first = top + 1  # sequential counter for "at most one"
            top += len(where)
            for i, v in enumerate(where):
                solver.add_clause([-v, first + i])
                if i:
                    solver.add_clause([-(first + i - 1), first + i])
                    solver.add_clause([-v, -(first + i - 1)])
        for cube in forced:
            solver.add_clause([cubes.index(cube) + 1])
        if not solver.solve():
            return None
        model = {v for v in solver.get_model() if v > 0}
    chosen = [cube for i, cube in enumerate(cubes, 1) if i in model]
    seen = set()
    for s, a, b, c in chosen:
        for d in product(range(s), repeat=3):
            cell = (a + d[0], b + d[1], c + d[2])
            assert cell not in seen
            seen.add(cell)
    assert len(seen) == x * y * z
    return chosen


def split(cubes: list[Cube]) -> list[Cube]:
    """Lemma 1: replace each cube by cubes whose side is its least prime factor."""
    out = []
    for s, a, b, c in cubes:
        p = next(k for k in range(2, s + 1) if s % k == 0)
        out += [(p, a + p * i, b + p * j, c + p * k) for i, j, k in product(range(s // p), repeat=3)]
    return out


def strip_sum(n: int, p: int, q: int) -> bool:
    return any((n - p * a) % q == 0 for a in range(n // p + 1))


def s_condition(p: int, q: int, y: int, z: int) -> bool:
    return (
        (y % p == 0 and z % p == 0)
        or (y % q == 0 and z % q == 0)
        or (y % (p * q) == 0 and strip_sum(z, p, q))
        or (z % (p * q) == 0 and strip_sum(y, p, q))
    )


def rule(h: int, y: int, z: int) -> bool:
    """Theorem 1."""
    if h in (2, 4):
        return y % 2 == 0 and z % 2 == 0
    if h == 3:
        return y % 3 == 0 and z % 3 == 0
    return s_condition(*{5: (5, 6), 6: (2, 3), 8: (2, 15)}[h], y, z)


def value_at_roots(cells: set[tuple[int, int]], p: int, q: int) -> bool:
    """Is the sum of u^i v^j over the cells 0 at primitive roots u, v of orders p and q? Exact, p and q distinct primes.

    The sum depends on i mod p and j mod q only. The monomials satisfy 1 + u + ... + u^(p-1) = 0 and the same for v, and no other
    relation, so the sum is 0 exactly when the table t[i][j] is r[i] + c[j] for some r, c.
    """
    t = [[0] * q for _ in range(p)]
    for i, j in cells:
        t[i % p][j % q] += 1
    return all(t[i][j] - t[0][j] == t[i][0] - t[0][0] for i in range(p) for j in range(q))


def regions(h: int, cubes: list[Cube]) -> tuple[dict[tuple[int, int], str], dict[str, set[tuple[int, int]]]]:
    line = defaultdict(list)
    for s, a, b, c in cubes:
        for i, j in product(range(s), repeat=2):
            line[b + i, c + j].append((a, s))
    kind = {cell: "".join(str(s) for _, s in sorted(run)) for cell, run in line.items()}
    by_kind = defaultdict(set)
    for cell, word in kind.items():
        by_kind[word].add(cell)
    assert all(sum(map(int, word)) == h for word in by_kind)
    return kind, by_kind


# the table (*) of section 2 and its analogues: (side, height) -> the kinds of lines it covers
TABLES = {
    5: {(5, 0): ["5"], (2, 0): ["23"], (3, 2): ["23"], (3, 0): ["32"], (2, 3): ["32"]},
    6: {(2, 0): ["222"], (2, 2): ["222"], (2, 4): ["222"], (3, 0): ["33"], (3, 3): ["33"]},
    8: {
        (2, 0): ["233", "2222"], (2, 2): ["2222"], (2, 3): ["323"], (2, 4): ["2222"], (2, 6): ["332", "2222"],
        (3, 0): ["323", "332", "35"], (3, 2): ["233"], (3, 3): ["332"], (3, 5): ["233", "323", "53"],
        (5, 0): ["53"], (5, 3): ["35"],
    },
}  # fmt: skip


def check_regions(h: int, y: int, z: int, cubes: list[Cube]) -> set[str]:
    _, by_kind = regions(h, cubes)
    table = TABLES[h]
    assert set(by_kind) <= {k for kinds in table.values() for k in kinds}
    shadow = defaultdict(list)
    for s, a, b, c in cubes:
        shadow[s, a] += [(b + i, c + j) for i, j in product(range(s), repeat=2)]
    assert set(shadow) <= set(table)
    for key, kinds in table.items():
        want = set().union(*(by_kind.get(k, set()) for k in kinds))
        assert len(shadow[key]) == len(set(shadow[key])) and set(shadow[key]) == want, (h, y, z, key)
    face = set(product(range(y), range(z)))
    zero = lambda kinds, p, q: all(value_at_roots(by_kind.get(k, set()), p, q) for k in kinds)
    if h == 5:
        assert all(zero(["5", "23", "32"], 5, q) for q in (2, 3))
        assert value_at_roots(face, 5, 2) and value_at_roots(face, 5, 3)
    if h == 6:
        assert zero(["222", "33"], 2, 3) and value_at_roots(face, 2, 3)
    if h == 8:
        assert zero(["2222", "233", "323", "332"], 2, 3) and zero(["2222", "233", "323", "332"], 2, 5)
        assert zero(["35", "53"], 2, 3) and zero(["35", "53"], 2, 5)
        assert value_at_roots(face, 2, 3) and value_at_roots(face, 2, 5)
    # numbers of cells in the four border rows
    border = [[(i, j) for j in range(z)] for i in (0, y - 1)] + [[(i, j) for i in range(y)] for j in (0, z - 1)]
    for row in border:
        n = {k: sum(cell in cells for cell in row) for k, cells in by_kind.items()}
        g = lambda k: n.get(k, 0)  # noqa: B023
        if h == 5:
            assert g("5") % 5 == 0 and g("23") % 6 == 0 and g("32") % 6 == 0
        if h == 8:
            assert all(g(k) % 2 == 0 for k in ("2222", "233", "323", "332"))
            assert g("233") % 3 == 0 and g("332") % 3 == 0 and g("35") % 5 == 0 and g("53") % 5 == 0
            assert (g("323") + g("35")) % 3 == 0 and (g("323") + g("53")) % 3 == 0
    return set(by_kind)


def check_theorem_1() -> None:
    count = 0
    limits = {2: 9, 3: 9, 4: 9, 5: 12, 6: 11, 8: 10}
    for h, top in limits.items():
        for y in range(2, top + 1):
            for z in range(y, top + 1):
                found = tile(h, y, z)
                assert (found is not None) == rule(h, y, z), (h, y, z)
                count += 1
                if found and h in TABLES:
                    check_regions(h, y, z, split(found))
    for y, z in ((15, 15), (11, 15), (13, 15), (14, 15)):  # the first box of thickness 8 with an odd side, and three misses
        assert (tile(8, y, z) is not None) == rule(8, y, z), (8, y, z)
        count += 1
    print(f"Theorem 1 agrees with the solver on {count} boxes")
    # tilings that use many kinds of lines at once: a cube is forced at the corner
    kinds = set()
    for box, forced in (
        ((5, 11, 30), (5, 0, 0, 0)),
        ((5, 11, 30), (3, 0, 0, 0)),
        ((5, 17, 30), (2, 0, 0, 0)),
        ((6, 12, 13), (3, 0, 0, 0)),
        ((8, 17, 30), (5, 0, 0, 0)),
        ((8, 17, 30), (3, 0, 0, 0)),
        ((8, 18, 18), (3, 2, 0, 0)),
        ((8, 18, 18), (2, 3, 0, 0)),
    ):
        found = tile(*box, sides=[2, 3, 5], forced=(forced,))
        assert found is not None, (box, forced)
        kinds |= check_regions(*box, found)
    print("table (*), roots of unity and border rows hold; kinds of lines seen:", *sorted(kinds))


def check_lemmas_1_2() -> None:
    for s in range(2, 13):
        parts = split([(s, 0, 0, 0)])
        assert sum(p**3 for p, *_ in parts) == s**3 and all(verify.is_prime(p) for p, *_ in parts)
        cells = {(a + i, b + j, c + k) for p, a, b, c in parts for i, j, k in product(range(p), repeat=3)}
        assert cells == set(product(range(s), repeat=3))
    for p, q in ((2, 3), (2, 5), (3, 5), (5, 2), (5, 3), (3, 7)):
        for m, n in product(range(1, 16), repeat=2):  # Lemma 2 for rectangles m x n
            zero = value_at_roots(set(product(range(m), range(n))), p, q)
            assert zero == (m % p == 0 or n % q == 0), (p, q, m, n)
    print("Lemmas 1 and 2 hold on the small cases")


def check_theorem_2() -> None:
    count = 0
    for x, y, z in product(range(5, 11), repeat=3):
        if x % 2 and y % 3 and z % 5:
            assert tile(x, y, z, sides=[s for s in range(2, 11) if gcd(s, 30) > 1]) is None, (x, y, z)
            count += 1
    print(f"Theorem 2: {count} boxes have no tiling by cubes whose sides share a factor with 30")


def check_pinwheels() -> None:
    import json

    data = json.loads((HERE / "result.json").read_text())
    for h, y, z, a, b, c, d in data["pinwheels"][:200] + data["small_cubes"]["pinwheels"][:50]:
        cells = defaultdict(int)
        sizes = []
        for y0, y1, z0, z1 in ((0, a, 0, b), (a, y, 0, c), (d, y, c, z), (0, d, b, z), (a, d, c, b)):
            sizes.append((h, y1 - y0, z1 - z0))
            for cell in product(range(y0, y1), range(z0, z1)):
                cells[cell] += 1
        assert set(cells) == set(product(range(y), range(z))) and set(cells.values()) == {1}
        assert sizes == [(h, a, b), (h, y - a, c), (h, y - d, z - c), (h, d, z - b), (h, d - a, b - c)]
        assert sizes == verify.pinwheel_parts([h, y, z, a, b, c, d])
    print("pinwheels cover their rectangles cell by cell")


def check_lemma_3() -> None:
    """The slice graph of verify.py and the solver give the same lengths."""
    count = 0
    for h, y, top in ((5, 6, 13), (6, 7, 13), (7, 7, 14), (7, 10, 13), (7, 12, 13), (8, 8, 10), (8, 9, 12), (9, 9, 12), (9, 10, 11), (10, 10, 10)):
        graph = verify.slice_graph(h, y)
        at: list[set[int]] = [set() for _ in range(top + 1)]
        at[0].add(0)
        for t in range(top + 1):
            for k in at[t]:
                for step, m in graph[k]:
                    if t + step <= top:
                        at[t + step].add(m)
        for z in range(2, top + 1):
            assert (0 in at[z]) == (tile(h, y, z) is not None), (h, y, z)
            count += 1
    print(f"Lemma 3: slice graph and solver agree on {count} boxes")


def main() -> int:
    check_lemmas_1_2()
    check_pinwheels()
    check_theorem_1()
    check_theorem_2()
    check_lemma_3()
    return 0


if __name__ == "__main__":
    sys.exit(main())
