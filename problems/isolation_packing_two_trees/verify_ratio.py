"""Check RATIO.md: the least order of a maximal outerplanar graph (MOP), other than the sun, with 2 gamma > 3 rho.

Run from the repo root:
    uv run python problems/isolation_packing_two_trees/verify_ratio.py            # the recorded ratio.json
    uv run python problems/isolation_packing_two_trees/verify_ratio.py PATH       # another input, e.g. a control

gamma is the domination number and rho the packing number. Integers only, standard library only; nothing is shared with verify.py
(whose tables leave the edge between the roots out; the ones here keep it in).

1. Tables. Every triangulation of a polygon with one side ab marked is an edge, or a triangle abc with such a triangulation on ac
   and one on cb. `glue` gets the tables of the whole from those of the two parts. For all 196 marked triangulations with at most
   8 corners the tables are compared with tables found by running over all vertex subsets.
2. Count. By that recursion, the triangulations of an n-gon with labelled corners are counted by (rho, gamma) for n <= least_order.
   Below the least order the only ones with 2 gamma > 3 rho are the two labellings of the sun.
3. List. The recorded graphs of the least order are triangulated polygons with 2 gamma > 3 rho by exhaustive search. No two agree
   after a rotation or reflection of the polygon, and their labellings add up to the count of step 2, so the list is complete.
   (Isomorphic MOPs differ by a rotation or reflection, because a MOP has only one Hamilton cycle.)
4. Family. For k = 2, 3, 4 the graph of RATIO.md, section 1, on 7k - 4 vertices is a MOP; the sets used there to show gamma >= 2k - 1
   and rho <= k have the stated properties; and gamma = 2k - 1, rho = k by exhaustive search.

Exit 0 only if everything holds.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path

RECORDED = Path(__file__).with_name("ratio.json")
INF = 10**6
MAX_ORDER = 18  # more would take minutes
SUN = 6, 2  # order of the sun, and its number of labellings

# State of a root, domination: 0 nothing asked, 1 not chosen but dominated inside the part, 2 chosen.
# State of a root, packing: 0 not chosen and no chosen neighbour, 1 not chosen and exactly one chosen neighbour, 2 chosen.
Table = tuple[tuple[int, ...], ...]
Part = tuple[Table, Table]
EDGE: Part = (
    ((0, INF, 1), (INF, INF, 1), (1, 1, 2)),
    ((0, -INF, -INF), (-INF, -INF, 1), (-INF, 1, -INF)),
)


class Rejected(Exception):
    """The input does not establish the claims."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Rejected(message)


def clean(rows: list[list[int]]) -> Table:
    """Sums with an infinite term back to plus or minus INF."""
    half = INF // 2
    return tuple(tuple(INF if v > half else -INF if v < -half else v for v in row) for row in rows)


def glue(left: Part, right: Part) -> Part:
    """The part with roots a, b made of the triangle abc, `left` with roots a, c and `right` with roots c, b."""
    (dl, pl), (dr, pr) = left, right
    dom = [[INF] * 3 for _ in range(3)]
    for a, b in product(range(3), repeat=2):
        x = 0 if (a, b) == (1, 2) else a  # b is chosen, so the edge ab dominates a
        y = 0 if (a, b) == (2, 1) else b
        dom[a][b] = min(dl[x][2] + dr[2][y] - 1, dl[x][1] + dr[0][y], dl[x][0] + dr[1][y])
    pack = [[-INF] * 3 for _ in range(3)]
    for a, b in product(range(3), repeat=2):
        if 2 in (a, b) and (a, b) not in ((1, 2), (2, 1)):
            continue  # a chosen root is itself the one chosen neighbour of the other root
        x = 0 if b == 2 else a
        y = 0 if a == 2 else b
        pack[a][b] = max(pl[x][2] + pr[2][y] - 1, pl[x][1] + pr[0][y], pl[x][0] + pr[1][y], pl[x][0] + pr[0][y])
    return clean(dom), clean(pack)


def values(part: Part) -> tuple[int, int]:
    """(rho, gamma) of the whole graph."""
    dom, pack = part
    return max(map(max, pack)), min(dom[a][b] for a in (1, 2) for b in (1, 2))


def count(last: int) -> dict[int, Counter]:
    """For each order n: how many triangulations of a labelled n-gon have each (rho, gamma)."""
    parts = {2: Counter({EDGE: 1})}
    out = {}
    for n in range(3, last + 1):
        parts[n] = Counter()
        for k in range(2, n):
            for (x, i), (y, j) in product(parts[k].items(), parts[n + 1 - k].items()):
                parts[n][glue(x, y)] += i * j
        out[n] = Counter()
        for part, i in parts[n].items():
            out[n][values(part)] += i
    return out


# ---------------------------------------------------------------- from the definitions


def neighbourhoods(n: int, edges) -> list[int]:
    closed = [1 << v for v in range(n)]
    for u, v in edges:
        closed[u] |= 1 << v
        closed[v] |= 1 << u
    return closed


def by_subsets(n: int, edges, a: int, b: int) -> Part:
    """The two tables of a graph with roots a, b, by running over all vertex subsets."""
    closed = neighbourhoods(n, edges)
    dom = [[INF] * 3 for _ in range(3)]
    pack = [[-INF] * 3 for _ in range(3)]
    inner = [v for v in range(n) if v not in (a, b)]
    for s in range(1 << n):
        size = s.bit_count()
        hits = [(c & s).bit_count() for c in closed]
        if all(hits[v] for v in inner):

            def states(r: int) -> tuple[int, ...]:
                return (2,) if s >> r & 1 else (0, 1) if hits[r] else (0,)

            for x, y in product(states(a), states(b)):
                dom[x][y] = min(dom[x][y], size)
        if max(hits) <= 1:
            x, y = (2 if s >> r & 1 else hits[r] for r in (a, b))
            pack[x][y] = max(pack[x][y], size)
    return clean(dom), clean(pack)


def triangulations(a: int, b: int):
    """All triangulations of the polygon a, a+1, ..., b with the side ab marked: (diagonals and sides, tables)."""
    if b == a + 1:
        yield [(a, b)], EDGE
        return
    for c in range(a + 1, b):
        for (e, x), (f, y) in product(list(triangulations(a, c)), list(triangulations(c, b))):
            yield [*e, *f, (a, b)], glue(x, y)


def control() -> int:
    seen = 0
    for n in range(3, 9):
        for edges, part in triangulations(0, n - 1):
            need(by_subsets(n, edges, 0, n - 1) == part, f"glue gives other tables than the definition for {edges}")
            seen += 1
    return seen


def gamma(closed: list[int]) -> int:
    """Domination number: try all sets by size, branching on who dominates the first vertex left."""
    full = (1 << len(closed)) - 1

    def covers(done: int, left: int) -> bool:
        if done == full:
            return True
        if left == 0:
            return False
        first = next(v for v in range(len(closed)) if not done >> v & 1)
        return any(covers(done | closed[w], left - 1) for w in range(len(closed)) if closed[first] >> w & 1)

    return next(k for k in range(len(closed) + 1) if covers(0, k))


def rho(closed: list[int], start: int = 0, used: int = 0) -> int:
    """Packing number: all sets of vertices with disjoint closed neighbourhoods."""
    return max(
        (1 + rho(closed, v + 1, used | closed[v]) for v in range(start, len(closed)) if not closed[v] & used),
        default=0,
    )


def is_polygon_triangulation(n: int, edges) -> bool:
    """All sides of the polygon 0, 1, ..., n-1, and n - 3 diagonals of which no two cross."""
    chords = {tuple(sorted(e)) for e in edges}
    sides = {(i, i + 1) for i in range(n - 1)} | {(0, n - 1)}
    if n < 3 or len(edges) != 2 * n - 3 or len(chords) != len(edges) or not sides <= chords:
        return False
    if not all(0 <= u < v < n for u, v in chords):
        return False
    return not any(a < c < b < d or c < a < d < b for (a, b), (c, d) in combinations(chords, 2))


def labellings(n: int, edges) -> set[frozenset]:
    """The triangulations that rotations and reflections of the polygon make of this one."""
    return {frozenset(frozenset(((s * u + t) % n, (s * v + t) % n)) for u, v in edges) for s in (1, -1) for t in range(n)}


# ---------------------------------------------------------------- the family of RATIO.md, section 1


def family(k: int):
    """(polygon order, edges, the k - 1 blocks (c', p, q, r, s, u, v), (b, y, z)) for k >= 2, on 7k - 4 vertices."""
    b, c, y, z = "b", "c0", "y", "z"
    edges = [(c, b), (c, y), (y, b), (y, z), (z, b)]
    tail, blocks = [], []  # the polygon read from b: z, y, c0, then block by block
    for i in range(1, k):
        p, q, r, s, u, v = (f"{x}{i}" for x in "pqrsuv")
        edges += [(p, r), (r, s), (s, p), (u, p), (u, s), (v, s), (v, r), (q, p), (q, r), (c, q), (c, p)]
        tail += [c, q, r, v, s, u, p]
        blocks.append((c, p, q, r, s, u, v))
        if i < k - 1:
            new = f"c{i}"
            edges += [(new, p), (new, c), (new, b)]
            c = new
        else:
            edges += [(p, b)]
    return [b, z, y, *tail], edges, blocks, (b, y, z)


def check_family(k: int) -> None:
    order, names, blocks, (b, y, z) = family(k)
    # with a next block, c(i) is joined to c(i-1) by a diagonal round the block, so the polygon has to be found
    place = polygon(order, names)
    n = len(place)
    edges = [(place[u], place[v]) for u, v in names]
    need(n == 7 * k - 4 and is_polygon_triangulation(n, edges), f"family, k = {k}: not a MOP on 7k - 4 vertices")
    closed = neighbourhoods(n, edges)
    ball = {x: {w for w in place if closed[place[x]] >> place[w] & 1} for x in place}
    used: set[str] = set()
    for c, p, q, r, s, u, v in blocks:
        need(ball[u] == {u, p, s} and ball[v] == {v, s, r} and ball[q] == {q, p, r, c}, f"family, k = {k}: N[u], N[v], N[q]")
        need(not ball[u] & ball[v] & ball[q], f"family, k = {k}: one vertex dominates u, v and q")
        union = ball[u] | ball[v] | ball[q]
        need(not union & used, f"family, k = {k}: the sets of two blocks meet")
        used |= union
        need(all(ball[x] & ball[w] for x, w in combinations((p, q, r, s, u, v), 2)), f"family, k = {k}: a packing in a block")
    need(ball[z] == {z, y, b} and not ball[z] & used, f"family, k = {k}: N[z]")
    inside = {x for block in blocks for x in block[1:]}
    need(set(place) - inside <= ball[b], f"family, k = {k}: the other vertices are not all in N[b]")
    need((rho(closed), gamma(closed)) == (k, 2 * k - 1), f"family, k = {k}: rho = k and gamma = 2k - 1 fail")


def polygon(vertices, edges) -> dict[str, int]:
    """Places of the vertices of a MOP on its outer cycle: the edges in just one triangle."""
    near: dict[str, set[str]] = {v: set() for v in vertices}
    for u, v in edges:
        near[u].add(v)
        near[v].add(u)
    side: dict[str, list[str]] = {v: [] for v in near}
    for u, v in edges:
        if len(near[u] & near[v]) == 1:
            side[u].append(v)
            side[v].append(u)
    need(all(len(x) == 2 for x in side.values()), "the outer edges are no cycle")
    walk = [next(iter(near))]
    while True:
        new = [w for w in side[walk[-1]] if w not in walk]
        if not new:
            break
        walk.append(new[0])
    need(len(walk) == len(near), "the outer edges are more than one cycle")
    return {v: i for i, v in enumerate(walk)}


# ---------------------------------------------------------------- the record

STATEMENTS = {
    "least_order": "least order of a maximal outerplanar graph other than the sun with 2 gamma > 3 rho = {}",
    "how_many": "number of maximal outerplanar graphs of order 17 with 2 gamma > 3 rho = {}",
}


def integer(x) -> bool:
    return type(x) is int


def check(record) -> list[str]:
    need(type(record) is dict and set(record) == {"least_order", "how_many", "graphs"}, "keys of the record")
    least, many, graphs = record["least_order"], record["how_many"], record["graphs"]
    need(integer(least) and integer(many) and 7 <= least <= MAX_ORDER, "least_order or how_many")
    need(type(graphs) is list and len(graphs) == many > 0, "how_many is not the number of graphs")
    counts = count(least)
    for n, table in counts.items():
        high = sum(i for (r, g), i in table.items() if 2 * g > 3 * r)
        if n < least:
            need(high == (SUN[1] if n == SUN[0] else 0), f"order {n} has {high} labelled graphs with 2 gamma > 3 rho")
    high = sum(i for (r, g), i in counts[least].items() if 2 * g > 3 * r)
    need(high > 0, f"order {least} has no graph with 2 gamma > 3 rho")
    seen: set[frozenset] = set()
    for i, diagonals in enumerate(graphs):
        good = type(diagonals) is list and all(type(e) is list and len(e) == 2 and all(map(integer, e)) for e in diagonals)
        need(good, f"graph {i}: a list of pairs of integers is needed")
        edges = [tuple(e) for e in diagonals] + [(v, v + 1) for v in range(least - 1)] + [(0, least - 1)]
        need(is_polygon_triangulation(least, edges), f"graph {i} is not a triangulated polygon")
        closed = neighbourhoods(least, edges)
        need(2 * gamma(closed) > 3 * rho(closed), f"graph {i} does not have 2 gamma > 3 rho")
        turned = labellings(least, edges)
        need(not turned & seen, f"graph {i} is isomorphic to an earlier one")
        seen |= turned
    need(len(seen) == high, f"the graphs have {len(seen)} labellings, but there are {high}")
    return [STATEMENTS["least_order"].format(least), STATEMENTS["how_many"].format(many)]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        lines = check(json.loads(path.read_text(encoding="utf-8")))
        compared = control()
        for k in (2, 3, 4):
            check_family(k)
    except (Rejected, OSError, ValueError, KeyError, TypeError) as error:
        print(f"REJECTED {path}: {error}")
        return 1
    print(f"tables = definition on {compared} marked triangulations; family checked for k = 2, 3, 4")
    for line in lines:
        print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
