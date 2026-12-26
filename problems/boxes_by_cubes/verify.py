"""Re-check result.json: which boxes are tiled by cubes of side at least 2 (exact integers only).

1. Existence. Starting from nothing but the cubes of prime side up to `largest_cube`, the script builds every box that
   follows by gluing two boxes along equal faces, or by one of the recorded pinwheels, whose five parts must have been
   built before. It then checks the finite ranges behind PROOF.md, Theorem 3 (all sides at least `all_sides`) and
   Theorem 4 (two sides at least `faces[h]` for thickness h). The entry `small_cubes` is the same for cubes of side at most 7.
2. Exact lists. For the cross-sections listed in `strips` with "ci": true it explores the slice graph again, with other code
   than strip.cpp and without its symmetries, and checks that the possible lengths z are exactly the semigroup
   of the recorded generators, for all z. The other entries of `strips` are only checked for their form.
"""

from __future__ import annotations

import json
import sys
from math import gcd
from pathlib import Path

RESULT = Path(__file__).with_name("result.json")


def is_int(x: object, low: int = 1) -> bool:
    return isinstance(x, int) and not isinstance(x, bool) and x >= low


def is_prime(n: int) -> bool:
    return n > 1 and all(n % k for k in range(2, n) if k * k <= n)


# ---------------------------------------------------------------- existence


class Built:
    """rows[x][y] has bit z set when the box x, y, z has been built; every order of the sides is stored."""

    def __init__(self, size: int) -> None:
        self.rows = [[0] * (size + 1) for _ in range(size + 1)]

    def has(self, x: int, y: int, z: int) -> bool:
        return bool(self.rows[x][y] >> z & 1)

    def add(self, x: int, y: int, z: int) -> None:
        for a, b, c in {(x, y, z), (x, z, y), (y, x, z), (y, z, x), (z, x, y), (z, y, x)}:
            self.rows[a][b] |= 1 << c


def pinwheel_parts(p: list[int]) -> list[tuple[int, int, int]]:
    """Five boxes of thickness h over the pieces of the rectangle [0,Y] x [0,Z]; see PROOF.md, section 4."""
    h, y, z, a, b, c, d = p
    if not (0 < a < d < y and 0 < c < b < z):
        raise ValueError(f"not a pinwheel: {p}")
    pieces = [(0, a, 0, b), (a, y, 0, c), (d, y, c, z), (0, d, b, z), (a, d, c, b)]
    area = sum((y1 - y0) * (z1 - z0) for y0, y1, z0, z1 in pieces)
    apart = all(
        q[1] <= r[0] or r[1] <= q[0] or q[3] <= r[2] or r[3] <= q[2]
        for i, q in enumerate(pieces)
        for r in pieces[:i]
    )
    if area != y * z or not apart:
        raise ValueError(f"the pieces do not fill the rectangle: {p}")
    return [(h, y1 - y0, z1 - z0) for y0, y1, z0, z1 in pieces]


def build(size: int, largest_cube: int, pinwheels: list[list[int]]) -> Built:
    wheels: dict[tuple[int, ...], list[int]] = {}
    for p in pinwheels:
        if len(p) != 7 or not all(is_int(v) for v in p):
            raise ValueError(f"malformed pinwheel {p}")
        wheels[tuple(sorted(p[:3]))] = p
    built = Built(size)
    for x in range(2, size + 1):
        for y in range(x, size + 1):
            # boxes x, y, z with z >= y that are cut across x or across y
            row = 0
            for k in range(1, x // 2 + 1):
                row |= built.rows[k][y] & built.rows[x - k][y]
            for k in range(1, y // 2 + 1):
                row |= built.rows[x][k] & built.rows[x][y - k]
            for z in range(y, size + 1):
                ok = bool(row >> z & 1) or (x == z and x <= largest_cube and is_prime(x))
                if not ok:  # cut across z
                    have = built.rows[x][y]
                    ok = any(have >> k & 1 and have >> (z - k) & 1 for k in range(1, z // 2 + 1))
                if not ok and (x, y, z) in wheels:
                    parts = pinwheel_parts(wheels[x, y, z])
                    if not all(built.has(*part) for part in parts):
                        raise ValueError(f"a part of the pinwheel {wheels[x, y, z]} was not built")
                    ok = True
                if ok:
                    built.add(x, y, z)
    return built


def check_cube_range(built: Built, n: int) -> None:
    for x in range(n, 2 * n):
        for y in range(x, 2 * n):
            for z in range(y, 2 * n):
                if not built.has(x, y, z):
                    raise ValueError(f"box {x} x {y} x {z} was not built")


def check_existence(data: dict) -> None:
    n, faces, size = data["all_sides"], data["faces"], data["size"]
    if not (is_int(n, 2) and is_int(size, 2) and is_int(data["largest_cube"], 2)):
        raise ValueError("malformed bounds")
    if [f["h"] for f in faces] != [7, *range(9, n)]:
        raise ValueError("faces must list the thicknesses 7 and 9 to all_sides - 1")
    if not all(is_int(f["from"], 2) for f in faces):
        raise ValueError("malformed face bound")
    if size < max([2 * n - 1] + [2 * f["from"] - 1 for f in faces]):
        raise ValueError("size is too small for the ranges that have to be checked")
    built = build(size, data["largest_cube"], data["pinwheels"])
    check_cube_range(built, n)
    small = data["small_cubes"]
    if small["largest_cube"] != 7 or not is_int(small["size"], 2 * small["all_sides"] - 1):
        raise ValueError("small_cubes: malformed")
    check_cube_range(build(small["size"], 7, small["pinwheels"]), small["all_sides"])
    for f in faces:
        h, m = f["h"], f["from"]
        for y in range(m, 2 * m):
            for z in range(y, 2 * m):
                if not built.has(h, y, z):
                    raise ValueError(f"box {h} x {y} x {z} was not built")


# ---------------------------------------------------------------- exact lists


def slices(h: int, y: int, free: frozenset[tuple[int, int]], sides: list[int]) -> list[dict[tuple[int, int], int]]:
    """Every way to cover the free cells of an h x y slice by squares of the given sides."""
    if not free:
        return [{}]
    i, j = min(free)
    ways = []
    for s in sides:
        square = [(i + a, j + b) for a in range(s) for b in range(s)]
        if all(cell in free for cell in square):
            for rest in slices(h, y, free - frozenset(square), sides):
                ways.append({**rest, **dict.fromkeys(square, s)})
    return ways


def slice_graph(h: int, y: int) -> list[list[tuple[int, int]]]:
    """Nodes: how far the cube through each cell of a slice still reaches; node 0 is the empty slice."""
    sides = [s for s in range(2, min(h, y) + 1) if is_prime(s)]
    cells = [(i, j) for i in range(h) for j in range(y)]
    start = (0,) * len(cells)
    index, nodes, graph = {start: 0}, [start], []
    cache: dict[frozenset, list] = {}
    for node in nodes:  # grows while it is read
        free = frozenset(c for c, r in zip(cells, node, strict=True) if r == 0)
        if free not in cache:
            cache[free] = slices(h, y, free, sides)
        edges = set()
        for way in cache[free]:
            full = [way.get(c, r) for c, r in zip(cells, node, strict=True)]
            step = min(full)
            nxt = tuple(r - step for r in full)
            if nxt not in index:
                index[nxt] = len(nodes)
                nodes.append(nxt)
            edges.add((step, index[nxt]))
        graph.append(sorted(edges))
    return graph


def check_lengths(graph: list[list[tuple[int, int]]], gens: list[int]) -> None:
    """The closed walks at node 0 have exactly the lengths in the semigroup of `gens` (0 included)."""
    d = gcd(*gens) if gens else 1
    top = (max(gens) // d) ** 2 * d + max(gens) if gens else 1  # beyond the Frobenius number (Schur's bound)
    member = [t == 0 for t in range(top + d)]
    for t in range(1, top + d):
        member[t] = any(t >= g and member[t - g] for g in gens)
    if gens and not all(member[t] for t in range(top - top % d - max(gens), top + d) if t % d == 0):
        raise ValueError("the periodic part of the semigroup was not reached")
    # masks[k]: classes t (t < top as they are, later ones modulo d) of the walks from node 0 to node k
    masks = [0] * len(graph)
    masks[0] = 1
    low = (1 << top) - 1
    todo, waiting = [0], {0}
    while todo:
        k = todo.pop()
        waiting.discard(k)
        for step, m in graph[k]:
            moved = masks[k] << step
            new, over = moved & low, moved >> top
            r = 0
            while over:
                if over & 1:
                    new |= 1 << (top + r % d)
                over >>= 1
                r += 1
            if new & ~masks[m]:
                masks[m] |= new
                if m not in waiting:
                    waiting.add(m)
                    todo.append(m)
    for t in range(top + d):
        if masks[0] >> t & 1 and not member[t]:
            raise ValueError(f"the length {t} (or {t} modulo {d}) occurs and is not in the semigroup of {gens}")
    # each generator occurs as a length; sums then occur by repeating walks
    largest = max(gens, default=0)
    at: list[set[int]] = [set() for _ in range(largest + 1)]
    at[0].add(0)
    for t in range(largest + 1):
        for k in at[t]:
            for step, m in graph[k]:
                if t + step <= largest:
                    at[t + step].add(m)
    for g in gens:
        if 0 not in at[g]:
            raise ValueError(f"no tiling of length {g}")


def check_strips(strips: list[dict]) -> int:
    done = 0
    for s in strips:
        h, y, gens = s["h"], s["y"], s["generators"]
        if not (is_int(h, 2) and is_int(y, h) and is_int(s["states"]) and all(is_int(g, 2) for g in gens)):
            raise ValueError(f"malformed strip {s}")
        if gens != sorted(set(gens)):
            raise ValueError(f"generators out of order in {s}")
        for g in gens:  # least generators: none is a sum of the others
            sums = {0}
            for t in range(1, g + 1):
                if any(t - o in sums for o in gens if o < g):
                    sums.add(t)
            if g in sums:
                raise ValueError(f"{g} is superfluous in {s}")
        if s["ci"] is True:
            check_lengths(slice_graph(h, y), gens)
            done += 1
        elif s["ci"] is not False:
            raise ValueError(f"malformed strip {s}")
    if not done:
        raise ValueError("no strip is checked")
    return done


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else RESULT
    try:
        data = json.loads(path.read_text())
        check_existence(data)
        done = check_strips(data["strips"])
        full = [s["y"] for s in data["strips"] if s["h"] == 7 and s["ci"]]
        if data["seven_to"] != max(full) or full != list(range(7, max(full) + 1)):
            raise ValueError("seven_to does not match the strips of thickness 7 that are checked here")
    except (ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
        print(f"REJECTED: {error}")
        return 1
    n, m = data["all_sides"], data["small_cubes"]["all_sides"]
    print(f"built from {len(data['pinwheels'])} pinwheels and gluing; exact lists checked for {done} of {len(data['strips'])} cross-sections")
    print(f"CLAIM: least n such that every box with three sides at least n is tiled by cubes of side at least 2 <= {n}")
    print(f"CLAIM: least n such that every box with three sides at least n is tiled by cubes of sides 2, 3, 5 and 7 <= {m}")
    print(
        "CLAIM: for h = 7 and for every h >= 9, all boxes h x y x z with y and z at least a bound N_h are tileable; "
        f"checked are the recorded N_h for h = 7 and h = 9 to {n - 1}"
    )
    print(
        "CLAIM: the tileable boxes 7 x y x z are exactly those with z in the semigroup of the recorded generators, "
        f"for every z and every y from 7 to {data['seven_to']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
