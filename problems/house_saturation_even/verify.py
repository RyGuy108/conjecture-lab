"""Re-check result.json for house_saturation_even from the definition.

    uv run python problems/house_saturation_even/verify.py [PATH]            # a few seconds

The house has the vertices p, q, r, s, t and the six edges pq, qr, pr, pt, ts, sr (a triangle p q r
and a path p t s r). A graph is house-saturated if no five of its vertices carry these six edges and
every pair that is not an edge would complete such a copy.

What is recomputed:
  small     for n = 6, 8: every connected house-free graph with at most (3n - 2)/2 edges is built by
            adding one vertex at a time. The house-saturated ones with exactly (3n - 2)/2 edges are, up
            to isomorphism, the recorded ones, and `fewer` is the number with fewer edges.
            (Connected is enough: a house has no bridge, so a graph with two components is never
            house-saturated. One vertex at a time is enough: a connected graph has a vertex whose
            removal leaves it connected, and house-free graphs stay house-free.)
  names     every recorded graph with the name of a family member is isomorphic to that member, built
            here from the description in PROOF.md; N1 and N2 are no family members.
  listed    for n = 10, 12, 14: each recorded graph is house-saturated with (3n - 2)/2 edges, none is
            recorded twice, and the list is the list of family members on n vertices.
            That no other graph with that many edges is house-saturated is NOT checked here
            (n = 10: check_lemmas.py; n = 12, 14: off-CI enumeration, RESULT.md).
  families  for even n = 6..families_to: the graphs D(i,j), Q(i,j), R(i,j), B'(i) of PROOF.md are
            house-saturated with (3n - 2)/2 edges, pairwise non-isomorphic, and number family_counts.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
Graph = list[set[int]]
EXHAUSTIVE = (6, 8)
LISTED = (10, 12, 14)


class Bad(Exception):
    pass


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Bad(message)


def natural(value: object, what: str) -> int:
    need(type(value) is int and value >= 0, f"{what} is not a natural number")
    return value  # type: ignore[return-value]


def graph(n: int, pairs: object) -> Graph:
    need(isinstance(pairs, list), "edges are not a list")
    g: Graph = [set() for _ in range(n)]
    for pair in pairs:  # type: ignore[union-attr]
        need(isinstance(pair, list) and len(pair) == 2, "an edge is not a pair")
        a, b = pair
        need(type(a) is int and type(b) is int and 0 <= a < n and 0 <= b < n and a != b, "an edge is out of range")
        need(b not in g[a], "an edge is given twice")
        g[a].add(b)
        g[b].add(a)
    return g


def from_graph6(code: object) -> Graph:
    need(isinstance(code, str) and len(code) >= 2, "graph6 code is not a string")
    n = ord(code[0]) - 63  # type: ignore[index]
    need(1 <= n <= 62, "graph6 order out of range")
    stream = []
    for ch in code[1:]:  # type: ignore[index]
        need(63 <= ord(ch) <= 126, "graph6 character out of range")
        stream += [(ord(ch) - 63) >> s & 1 for s in (5, 4, 3, 2, 1, 0)]
    need(len(code) - 1 == (n * (n - 1) // 2 + 5) // 6, "graph6 code has the wrong length")  # type: ignore[arg-type]
    g: Graph = [set() for _ in range(n)]
    k = 0
    for j in range(1, n):
        for i in range(j):
            if stream[k]:
                g[i].add(j)
                g[j].add(i)
            k += 1
    return g


def size(g: Graph) -> int:
    return sum(len(nb) for nb in g) // 2


def has_house(g: Graph) -> bool:
    """A triangle p q r and a path p t s r on two more vertices."""
    for p in range(len(g)):
        for r in g[p]:
            for q in g[p] & g[r]:
                for t in g[p]:
                    if t == q or t == r:
                        continue
                    for s in g[t] & g[r]:
                        if s != p and s != q:
                            return True
    return False


def is_saturated(g: Graph) -> bool:
    if has_house(g):
        return False
    for a, b in combinations(range(len(g)), 2):
        if b in g[a]:
            continue
        g[a].add(b)
        g[b].add(a)
        found = has_house(g)
        g[a].discard(b)
        g[b].discard(a)
        if not found:
            return False
    return True


def profile(g: Graph) -> list[tuple]:
    return [(len(g[v]), tuple(sorted(len(g[w]) for w in g[v]))) for v in range(len(g))]


def same(g: Graph, h: Graph) -> bool:
    """Isomorphic? Vertices are matched one at a time among those with the same profile."""
    n = len(g)
    if n != len(h):
        return False
    pg, ph = profile(g), profile(h)
    if sorted(pg) != sorted(ph):
        return False
    order = sorted(range(n), key=lambda v: (-len(g[v]), v))
    image: list[int] = [-1] * n
    taken = [False] * n

    def extend(i: int) -> bool:
        if i == n:
            return True
        v = order[i]
        for w in range(n):
            if taken[w] or ph[w] != pg[v]:
                continue
            if all((order[j] in g[v]) == (image[order[j]] in h[w]) for j in range(i)):
                image[v] = w
                taken[w] = True
                if extend(i + 1):
                    return True
                taken[w] = False
                image[v] = -1
        return False

    return extend(0)


def merge(graphs: list[Graph]) -> list[Graph]:
    out: list[Graph] = []
    for g in graphs:
        if not any(same(g, h) for h in out):
            out.append(g)
    return out


def house_free(n: int, most: int) -> list[Graph]:
    """All connected house-free graphs on n vertices with at most `most` edges, up to isomorphism."""
    level: list[Graph] = [[set()]]
    for k in range(1, n):
        cap = most - (n - k - 1)
        grown: dict[tuple, list[Graph]] = {}
        for g in level:
            room = cap - size(g)
            for r in range(1, min(k, room) + 1):
                for nbrs in combinations(range(k), r):
                    h = [set(nb) for nb in g] + [set(nbrs)]
                    for v in nbrs:
                        h[v].add(k)
                    if has_house(h):
                        continue
                    bucket = grown.setdefault(tuple(sorted(profile(h))), [])
                    if not any(same(h, other) for other in bucket):
                        bucket.append(h)
        level = [g for bucket in grown.values() for g in bucket]
    return level


# ---- the families of PROOF.md, Section 1 ----

BASES = {
    # h, g, r1, r2, r3, l: edges hg, h r_k, g r_k, r1 l; triangles at h and g
    "D": (6, [[0, 1], [0, 2], [0, 3], [0, 4], [1, 2], [1, 3], [1, 4], [2, 5]], (0, 1)),
    # K_4 on z1..z4 with a leaf at z1 and at z2; triangles at z3 and z4
    "Q": (6, [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3], [0, 4], [1, 5]], (2, 3)),
    # p, q, c1, c2, y1, y2: edges pq, p c1, p c2, q c1, q c2, c1 y1, y1 y2, y2 c2; triangles at p and q
    "R": (6, [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 4], [4, 5], [5, 3]], (0, 1)),
    # w, y, h1..h4, x1, x2: edges w h_k, y h_k, w x1, x1 x2, x2 y; triangles at h1
    "B'": (8, [[0, 2], [0, 3], [0, 4], [0, 5], [1, 2], [1, 3], [1, 4], [1, 5], [0, 6], [6, 7], [7, 1]], (2, 2)),
}


def member(name: str, i: int, j: int) -> Graph:
    n, pairs, hubs = BASES[name]
    g = graph(n, pairs)
    for hub, count in ((hubs[0], i), (hubs[1], j)):
        for _ in range(count):
            s = len(g)
            g += [{hub, s + 1}, {hub, s}]
            g[hub] |= {s, s + 1}
    return g


def family(n: int) -> dict[str, Graph]:
    out = {}
    total = (n - 6) // 2
    for name in ("D", "Q", "R"):
        for j in range(total // 2 + 1):
            out[f"{name}({total - j},{j})"] = member(name, total - j, j)
    if n >= 8:
        out[f"B'({(n - 8) // 2})"] = member("B'", (n - 8) // 2, 0)
    return out


def count_formula(n: int) -> int:
    return 3 * ((n - 6) // 4 + 1) + (1 if n >= 8 else 0)


def check(record: object) -> list[str]:
    need(isinstance(record, dict), "record is not an object")
    assert isinstance(record, dict)
    need(set(record) == {"small_to", "small", "listed", "families_to", "family_counts"}, "unexpected keys")
    need(record["small_to"] == EXHAUSTIVE[-1] and type(record["small_to"]) is int, "small_to is not 8")
    families_to = natural(record["families_to"], "families_to")
    need(16 <= families_to <= 20 and families_to % 2 == 0, "families_to is not an even number from 16 to 20")
    lines = []

    counts = record["family_counts"]
    orders = list(range(6, families_to + 1, 2))
    need(isinstance(counts, list) and len(counts) == len(orders), "family_counts has the wrong length")
    members: dict[int, dict[str, Graph]] = {}
    for n, count in zip(orders, counts):
        natural(count, "a family count")
        members[n] = family(n)
        need(count == len(members[n]) == count_formula(n), f"n = {n}: the number of family members is not {count}")
        graphs = list(members[n].values())
        for name, g in members[n].items():
            need(len(g) == n and 2 * size(g) == 3 * n - 2, f"{name} has the wrong order or size")
            need(is_saturated(g), f"{name} is not house-saturated")
        need(len(merge(graphs)) == len(graphs), f"n = {n}: two family members are isomorphic")
    lines.append(f"numbers of family members for even n = 6..{families_to}: {counts}")
    lines.append("CLAIM: every graph D(i,j), Q(i,j), R(i,j), B'(i) of PROOF.md on n vertices is house-saturated with (3n - 2)/2 "
                 f"edges, and no two on the same n are isomorphic, for every even n from 6 to {families_to}")

    small = record["small"]
    numbers = []
    need(isinstance(small, list) and len(small) == len(EXHAUSTIVE), "small has the wrong length")
    for n, row in zip(EXHAUSTIVE, small):
        need(isinstance(row, dict) and set(row) == {"n", "edges", "fewer", "graphs"}, "a small row has unexpected keys")
        need(row["n"] == n and type(row["n"]) is int, f"small row for n = {n} is missing")
        e = natural(row["edges"], "edges")
        need(2 * e == 3 * n - 2, f"n = {n}: edges is not (3n - 2)/2")
        fewer = natural(row["fewer"], "fewer")
        need(isinstance(row["graphs"], list), "graphs is not a list")
        recorded = []
        for item in row["graphs"]:
            need(isinstance(item, dict) and set(item) == {"name", "edges"}, "a graph has unexpected keys")
            g = graph(n, item["edges"])
            need(size(g) == e, f"n = {n}: a recorded graph does not have {e} edges")
            name = item["name"]
            need(isinstance(name, str), "a name is not a string")
            if name in members[n]:
                need(same(g, members[n][name]), f"n = {n}: the graph named {name} is not {name}")
            else:
                need(n == 8 and name in ("N1", "N2"), f"n = {n}: unknown name {name!r}")
                need(not any(same(g, h) for h in members[n].values()), f"{name} is a family member")
            recorded.append(g)
        need(len(merge(recorded)) == len(recorded), f"n = {n}: a graph is recorded twice")
        found = [g for g in house_free(n, e) if is_saturated(g)]
        exact = [g for g in found if size(g) == e]
        need(len(found) - len(exact) == fewer, f"n = {n}: {len(found) - len(exact)} house-saturated graphs have fewer edges")
        need(len(exact) == len(recorded) and all(any(same(g, h) for h in recorded) for g in exact),
             f"n = {n}: the house-saturated graphs with {e} edges are not the recorded ones")
        need(all(any(same(g, h) for h in recorded) for g in members[n].values()), f"n = {n}: a family member is missing")
        numbers.append(len(exact))
        lines.append(f"n = {n}: exactly {len(exact)} house-saturated graphs with {e} edges, the recorded ones; "
                     f"{fewer} with fewer edges")
    lines.append(f"CLAIM: up to isomorphism the house-saturated graphs on n vertices with (3n - 2)/2 edges are {numbers[0]} graphs "
                 f"for n = 6 and {numbers[1]} graphs for n = 8, the recorded ones, by an enumeration of all connected house-free "
                 f"graphs with at most that many edges, for n = 6 and {record['small_to']}")

    listed = record["listed"]
    need(isinstance(listed, list) and len(listed) == len(LISTED), "listed has the wrong length")
    for n, row in zip(LISTED, listed):
        need(isinstance(row, dict) and set(row) == {"n", "edges", "graph6"}, "a listed row has unexpected keys")
        need(row["n"] == n and type(row["n"]) is int, f"listed row for n = {n} is missing")
        e = natural(row["edges"], "edges")
        need(2 * e == 3 * n - 2, f"n = {n}: edges is not (3n - 2)/2")
        need(isinstance(row["graph6"], list), "graph6 is not a list")
        graphs = [from_graph6(code) for code in row["graph6"]]
        for g in graphs:
            need(len(g) == n and size(g) == e, f"n = {n}: a listed graph has the wrong order or size")
            need(is_saturated(g), f"n = {n}: a listed graph is not house-saturated")
        need(len(merge(graphs)) == len(graphs), f"n = {n}: a graph is listed twice")
        need(len(graphs) == len(members[n]) and all(any(same(g, h) for h in graphs) for g in members[n].values()),
             f"n = {n}: the listed graphs are not the family members")
        lines.append(f"n = {n}: the {len(graphs)} listed graphs are house-saturated with {e} edges and are the "
                     f"family members (that there is no other is not checked here)")
    lines.append("CLAIM: the recorded graphs on n vertices are house-saturated with (3n - 2)/2 edges and are exactly the graphs "
                 f"D(i,j), Q(i,j), R(i,j), B'(i) on n vertices, for n = 10, 12 and {listed[-1]['n']}")
    return lines


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(), parse_float=lambda text: (_ for _ in ()).throw(Bad("a float in the record")))
        lines = check(record)
    except (Bad, ValueError, KeyError, TypeError, OSError) as err:
        print(f"REJECTED {path.name}: {err}", file=sys.stderr)
        return 1
    for line in lines:
        print(line)
    print(f"OK {path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
