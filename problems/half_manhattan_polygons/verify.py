"""Re-check the recorded counts of self-avoiding polygons on the half-Manhattan lattice
(OEIS A336742).

Run from the repo root:
    uv run python problems/half_manhattan_polygons/verify.py          # the recorded result
    uv run python problems/half_manhattan_polygons/verify.py PATH     # another input, e.g. a control

The record holds, for each n, the values computed by two or three programs (one conventional
value for n = 0, 1). This script checks
that: the record has the right shape and every value is a positive int (n >= 2); the
programs agree on every n; the published terms a(0..22) equal OEIS A336742 (hard-coded
below, read 2026-12-21); every term beyond them has values from two or three programs; a(2..LIMIT)
equal a recount by plain depth-first search on the directed lattice itself (row y one-way,
eastward iff y is even; columns two-way), following each cycle in its street direction from
its lowest, then leftmost vertex; and a(2..RECOUNT) equal a recount by a transfer matrix
written here, which shares no code with the C++ programs. So the new terms up to a(RECOUNT)
are recomputed, not only compared; for the terms after a(RECOUNT) this script checks the
agreement of the recorded values and nothing else, and it prints that.
Exact arithmetic only.

THE TRANSFER MATRIX.
WHAT IS COUNTED. Row y is one-way, east iff y is even; columns are two-way. A cycle that follows the streets
goes east along its lowest row if that row is even, so it is counterclockwise; then a horizontal edge goes east
iff the interior is above it. On a vertical line X = x + 1/2 the edges crossed, listed upward, have the interior
above, below, above, ... . So a polygon with even lowest row is a street cycle iff

    (rule)  on every line X = x + 1/2 the crossed edges, listed upward, lie on rows of parity 0, 1, 0, 1, ...

(and the rule itself makes the lowest row even). a(n) = number of polygons with 2n edges that obey the rule, up
to horizontal translations and vertical translations by an even number.

THE CUT. Order the vertices of Z^2 by (x, y), column by column, upward in each column. A polygon with 2n edges
has 2n vertices; cut it after its n-th vertex. The half turn (x, y) -> (-x, -1 - y) reverses the order and keeps
the rule (it swaps even and odd rows and reverses each list, and the lists have even length), so it sends the
last n vertices of one polygon to the first n vertices of another. One table of "first n vertices" serves for both
halves, and a(n) = number of pairs of halves that fit (join).

A STATE describes the first w vertices ("done"), the last of them being (x, y-1): the cut edges, those that join a
done vertex to a vertex still to come, and how the done paths join them in pairs. The cut edges are, in this order,
  lo:   horizontal edges from (x, r) to (x+1, r), r < y;
  open: the vertical edge from (x, y-1) to (x, y), if present;
  hi:   horizontal edges from (x-1, r) to (x, r), r >= y.
The done paths are disjoint and lie on one side of the cut line, so the pairs nest: each edge is '(' = 1 or ')' = 2.
W holds two bits per row for lo and hi (they use different rows), o is 0, 1 or 2 for the open edge. States are
shifted down by an even number so that the lower of y and the lowest row used is 0 or 1. A dict maps each state to
the number of ways to reach it. Every closed loop is dropped: a finished polygon is counted at its own cut.

THE BOUND (vertices_to_come). Let b be the number of cut edges and R the part still to come. Every vertex of R has
degree 2, so #vertices(R) = #edges inside R + b/2. R consists of paths that join the outer ends of the cut edges in
pairs; those ends lie in rows r (lo, hi) and y (open), which increase weakly along the cut. Take a level between two
rows g and g+1 with ends below and above it.
  * If the number of ends below is odd, some path of R crosses the level: at least 1 vertical edge of R.
  * If it is even and no done path joins an end below to an end above, R must join the two sides (the polygon is one
    loop), and it crosses the level an even number of times (even number of ends below): at least 2 vertical edges.
The same argument for the line X = x + 1/2, which separates the ends of lo from the other ends, gives 1 or 2
horizontal edges of R. In terms of nesting depth d after the ends below: d odd -> 1, d = 0 -> 2, else 0. These edges
are all different, so their number plus b/2 is a lower bound for #vertices(R). A state after w vertices is used only
for polygons with at most 2N vertices, so it is dropped only if w + bound > 2N; no polygon counted here is lost.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
OEIS = [
    1, 0, 1, 1, 2, 6, 17, 49, 156, 520, 1762, 6110, 21713, 78469, 287393, 1065951,
    3998286, 15140500, 57817817, 222478829, 861952579, 3360043843, 13171307962,
]
LIMIT = 13
RECOUNT = 25  # about a minute; about 1.9 times more per further term
LAST = 38  # the record holds a(0..LAST)


def count_cycles(nmax: int) -> list[int]:
    """a(n) for n <= nmax: directed cycles whose lowest row is y = 0 and whose leftmost
    vertex in that row is the origin. Row 0 is eastward, so such a cycle leaves the
    origin east and comes back down the edge from (0, 1)."""
    lmax = 2 * nmax
    counts = [0] * (lmax + 1)
    on = {(0, 0)}

    def dfs(x: int, y: int, length: int) -> None:
        east = 1 if y % 2 == 0 else -1
        for nx, ny in ((x + east, y), (x, y + 1), (x, y - 1)):
            if ny < 0 or (ny == 0 and nx < 0):
                continue
            if (nx, ny) == (0, 0):
                if length + 1 >= 4:
                    counts[length + 1] += 1
                continue
            if (nx, ny) in on:
                continue
            if abs(nx) + ny > lmax - length - 1:
                continue
            on.add((nx, ny))
            dfs(nx, ny, length + 1)
            on.remove((nx, ny))

    on.add((1, 0))
    dfs(1, 0, 1)
    return [1, 0] + [counts[2 * n] for n in range(2, nmax + 1)]


def vertices_to_come(W: int, y: int, o: int) -> int:
    """The lower bound THE BOUND for the state (W, y, o)."""
    total = ends = depth = 0
    last = -1  # row of the previous end
    row = 0
    turned = False  # True once the walk along the cut has left lo
    while True:
        if W:
            skip = ((W & -W).bit_length() - 1) >> 1
            row += skip
            W >>= 2 * skip
        if not turned and (not W or row >= y):
            turned = True
            if ends and (o or W):
                total += 1 if depth & 1 else 0 if depth else 2
            if o:
                if ends:
                    total += (y - last) * (1 if depth & 1 else 0 if depth else 2)
                last = y
                ends += 1
                depth += 1 if o == 1 else -1
        if not W:
            return total + (ends >> 1)
        if ends:
            total += (row - last) * (1 if depth & 1 else 0 if depth else 2)
        last = row
        ends += 1
        depth += 1 if W & 3 == 1 else -1
        W >>= 2
        row += 1


def flip_partner(W: int, r: int, up: bool) -> int:
    """Swap '(' and ')' at the partner of an edge that sits just below (up) or above row r.
    The search starts at row r+1 upward (partner is ')') or r-1 downward (partner is '(')."""
    step, same, other = (1, 1, 2) if up else (-1, 2, 1)
    depth = 1
    while depth:
        r += step
        s = (W >> (2 * r)) & 3
        if s == same:
            depth += 1
        elif s == other:
            depth -= 1
    return W ^ (3 << (2 * r))


def next_layer(layer: dict, w: int, N: int) -> dict:
    """All states after w + 1 vertices, from those after w vertices."""
    budget = 2 * N - (w + 1)
    new: dict = {}
    ones = (1 << (8 * N)) // 3  # binary ...010101 (floor division of ints)

    def put(W: int, y: int, o: int, count: int) -> None:
        shift = min(y, ((W & -W).bit_length() - 1) >> 1) & ~1
        key = (W >> (2 * shift), y - shift, o)
        if key in new:
            new[key] += count
        elif vertices_to_come(*key) <= budget:
            new[key] = count

    for (W, y, o), count in layer.items():
        lo = W & ((1 << (2 * y)) - 1)
        parity = ((lo | (lo >> 1)) & ones).bit_count() & 1  # the row parity the next edge of this line needs
        if o:  # the next vertex is (x, y)
            s = (W >> (2 * y)) & 3
            if not s:
                put(W, y + 1, o, count)  # go on up
                if y & 1 == parity:
                    put(W | (o << (2 * y)), y + 1, 0, count)  # turn right
            elif (o, s) != (1, 2):  # join the open edge and the edge from the left; (1, 2) would close a loop
                rest = W & ~(3 << (2 * y))
                if o == s:
                    rest = flip_partner(rest, y, up=o == 1)
                put(rest, y + 1, 0, count)
            continue
        hi = W >> (2 * y)
        if hi:  # the next vertex is a new corner below the lowest edge of hi, or the end of that edge
            r0 = y + (((hi & -hi).bit_length() - 1) >> 1)
            for r in range(y + ((y & 1) ^ parity), r0, 2):
                put(W | (1 << (2 * r)), r + 1, 2, count)
            if r0 & 1 == parity:
                put(W, r0 + 1, 0, count)  # straight on
            put(W & ~(3 << (2 * r0)), r0 + 1, (W >> (2 * r0)) & 3, count)  # turn up
            continue
        # only lo is left: a new corner higher up in this column (at distance k above the top edge the bound is
        # at least 2k) or the first vertex of the next column, whose edges from the left are lo (lowest row 0)
        top = (W.bit_length() - 1) >> 1
        r = y + ((y & 1) ^ parity)
        while 2 * (r - top) <= budget:
            put(W | (1 << (2 * r)), r + 1, 2, count)
            r += 2
        for k in range(2, (budget >> 1) + 1, 2):  # a corner k rows below row 0; the bound is at least 2k
            put((W << (2 * k)) | 1, 1, 2, count)
        put(W, 1, 0, count)
        put(W & ~3, 1, W & 3, count)
    return new


def cut_edges(W: int, y: int, o: int) -> tuple[list[int], list[int], int]:
    """Rows of the outer ends in cut order, the partner index of each cut edge, and the number of edges in lo."""
    lo, hi, r = [], [], 0
    while W:
        if W & 3:
            (lo if r < y else hi).append((r, W & 3))
        W >>= 2
        r += 1
    edges = lo + ([(y, o)] if o else []) + hi
    partner, stack = [0] * len(edges), []
    for i, (_, s) in enumerate(edges):
        if s == 1:
            stack.append(i)
        else:
            j = stack.pop()
            partner[i], partner[j] = j, i
    return [r for r, _ in edges], partner, len(lo)


def join(layer: dict) -> int:
    """a(n) from the states after n vertices: pairs (first half, second half turned by the half turn).

    Both halves are described by their cut edges in the original frame, up to an even vertical shift: the rows, how
    many of them are lo edges, and whether an open edge is present. If lo and hi are both present, or an open edge,
    the column x of the cut is the same for both halves. If only horizontal edges between two columns c and c+1 are
    cut, the last done vertex may lie in column c (all edges lo) or c+1 (all hi), and the first vertex to come may
    too; so the column (0 or 1) is stored with the vertex. The halves fit iff the cut edges agree, the last vertex of
    the first half comes before the first vertex of the second in the order, and the paths of both close to one loop.
    """
    groups: dict = {}
    for (W, y, o), count in layer.items():
        rows, partner, below = cut_edges(W, y, o)
        size = len(rows)
        flat = not o and below in (0, size)
        # as a first half: last done vertex in row y - 1
        base = rows[0] & ~1
        key = (o > 0, -1 if flat else below, tuple([r - base for r in rows]))
        groups.setdefault(key, ([], []))[0].append((flat and below == 0, y - 1 - base, partner, count))
        # as a second half: row r becomes -1 - r and the order is reversed; the vertex (x, y-1) becomes the first
        # vertex to come, in row -y, and it is the outer end of the open edge
        turned = [-1 - r for r in rows]
        if o:
            turned[below] = -y
        turned.reverse()
        base = turned[0] & ~1
        above = size - below - (o > 0)
        key = (o > 0, -1 if flat else above, tuple([r - base for r in turned]))
        partner = [size - 1 - j for j in reversed(partner)]
        groups.setdefault(key, ([], []))[1].append((flat and below > 0, -y - base, partner, count))
    total = 0
    for firsts, seconds in groups.values():
        for column1, last, p, count1 in firsts:
            for column2, first, q, count2 in seconds:
                if (column1, last) < (column2, first):
                    i, steps = q[p[0]], 2
                    while i:
                        i = q[p[i]]
                        steps += 2
                    if steps == len(p):
                        total += count1 * count2
    return total


def polygon_counts(N: int) -> list[int]:
    """[a(2), ..., a(N)]"""
    layer = {(1, 1, 2): 1}  # the first vertex, in row 0: '(' to the right, ')' upward
    out = []
    for n in range(2, N + 1):
        layer = next_layer(layer, n - 1, N)
        out.append(join(layer))
    return out


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return fail(f"cannot read {path}: {e}")
    terms = data.get("terms") if isinstance(data, dict) else None
    if not isinstance(terms, list) or not RECOUNT < len(terms) <= LAST + 1:
        return fail(f"record needs a list 'terms' from a(0) to at least a({RECOUNT}) and at most a({LAST})")
    for i, t in enumerate(terms):
        if not isinstance(t, dict) or type(t.get("n")) is not int or t["n"] != i:
            return fail(f"term {i} missing or out of order")
        vals = t.get("values")
        if not isinstance(vals, list) or not vals:
            return fail(f"a({i}) has no values")
        for v in vals:
            if type(v) is not int or v < 0 or (i >= 2 and v == 0):
                return fail(f"a({i}) value {v!r} is not a valid count")
        if len(set(vals)) != 1:
            return fail(f"a({i}) programs disagree: {vals}")
        if i < len(OEIS):
            if vals[0] != OEIS[i]:
                return fail(f"a({i}) = {vals[0]} differs from OEIS {OEIS[i]}")
        elif len(vals) not in (2, 3):
            return fail(f"new term a({i}) needs values from two or three programs")
    for i, c in enumerate(count_cycles(LIMIT)):
        if terms[i]["values"][0] != c:
            return fail(f"a({i}) recorded {terms[i]['values'][0]}, recount gives {c}")
    for i, c in enumerate(polygon_counts(RECOUNT), start=2):
        if terms[i]["values"][0] != c:
            return fail(f"a({i}) recorded {terms[i]['values'][0]}, transfer-matrix recount gives {c}")
    print(f"A336742: a(2..{LIMIT}) recounted by direct search, a(2..{RECOUNT}) by a transfer matrix; OEIS terms ok")
    if len(terms) > RECOUNT + 1:
        print(f"not recounted here, only equal in the recorded programs: a({RECOUNT + 1})..a({len(terms) - 1})")
    low = ", ".join(str(t["values"][0]) for t in terms[: RECOUNT + 1])
    print(f"CLAIM: A336742: a(n) = {low} for every n from 0 to {RECOUNT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
