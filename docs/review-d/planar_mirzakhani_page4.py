"""Compare the figure on page 4 of Mirzakhani's paper with the recorded 63-vertex graph.

    python3 docs/review-d/planar_mirzakhani_page4.py                 # compare, and check the stored control
    python3 docs/review-d/planar_mirzakhani_page4.py --write         # write the control file again

The lists below were typed in from an image of a preprint scan (M. Mirzakhani, "A small non-4-choosable
planar graph", 1996, preprint page 4; read 2026-12-23). The figure shows four blocks in a column, and
consecutive blocks share one edge. A block has a square with a hub in it, four squares with a hub on its
sides, and the outer 12-cycle; every outer vertex is joined to the apex, whose list is 2345.
Integers only, standard library only. Exit 0 if every comparison below comes out as RESULT.md says.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from itertools import permutations
from pathlib import Path

PROBLEM = Path(__file__).resolve().parents[2] / "problems/planar_non4choosable_small"
CONTROL = PROBLEM / "controls/verify/good/mirzakhani_1996_page4.json"

# apex colour that the block forbids, list of its five hubs, upper row, lower row (left to right)
BLOCKS = [
    (5, "1234", "1245 2345 1345 1235", "1345 1235 1245 2345"),
    (4, "1235", "1354 1234 1254 2354", "1254 2354 1354 1234"),
    (2, "1345", "1542 3452 1352 1342", "1352 1342 1542 3452"),
    (3, "1245", "1253 1243 1453 4523", "1453 4523 1253 1243"),
]
# the edges above, between and below the blocks
LINKS = ["1245 1235", "1345 2345", "1524 1324", "1523 4523", "1453 1243"]
APEX_LIST = "2345"


def figure() -> dict:
    lists = [sorted(map(int, APEX_LIST))]

    def new(text: str) -> int:
        lists.append(sorted(map(int, text)))
        return len(lists) - 1

    links = [[new(t) for t in pair.split()] for pair in LINKS]
    faces, scenario, blocks = [], {}, []
    for i, (colour, hub, top, bottom) in enumerate(BLOCKS):
        t, b = [new(x) for x in top.split()], [new(x) for x in bottom.split()]
        (s0, s1), (u0, u1) = links[i], links[i + 1]
        # each square is listed clockwise in the drawing
        squares = [(s0, s1, t[2], t[1]), (t[0], t[1], b[1], b[0]), (t[1], t[2], b[2], b[1]),
                   (t[2], t[3], b[3], b[2]), (b[1], b[2], u1, u0)]
        hubs = [new(hub) for _ in squares]
        for h, square in zip(hubs, squares):
            faces += [[x, y, h] for x, y in zip(square, square[1:] + square[:1])]
        cycle = [s0, s1, t[2], t[3], b[3], b[2], u1, u0, b[1], b[0], t[0], t[1]]
        scenario[str(colour)] = sorted(cycle + hubs)
        blocks.append((colour, cycle, hubs))
    # the outer boundary of the column: directed edges whose reverse is in no face yet
    directed = {(f[k], f[(k + 1) % 3]) for f in faces for k in range(3)}
    faces += [[y, x, 0] for x, y in sorted(directed) if (y, x) not in directed]
    return {"n": len(lists), "apex": 0, "lists": lists, "faces": faces, "scenario_blocks": scenario}


def edges(d: dict) -> set[frozenset[int]]:
    return {frozenset((f[k], f[(k + 1) % 3])) for f in d["faces"] for k in range(3)}


def degrees(d: dict) -> dict[int, int]:
    count = Counter(v for e in edges(d) for v in e)
    return dict(sorted(Counter(count.values()).items()))


def parts(d: dict, colour: str) -> tuple[list[int], dict[int, set[int]]]:
    """The outer cycle of a block in order, starting at a corner of the inner square, and the block's graph."""
    block = set(d["scenario_blocks"][colour])
    adj = {v: set() for v in block}
    apex_nbrs = set()
    for x, y in map(tuple, edges(d)):
        if x in block and y in block:
            adj[x].add(y)
            adj[y].add(x)
        if d["apex"] in (x, y):
            apex_nbrs.add(x + y - d["apex"])
    hubs = [v for v in block if v not in apex_nbrs]
    centre = next(h for h in hubs if all(len(adj[v]) == 7 for v in adj[h]))
    corners = adj[centre]
    # the outer cycle runs through the edges of the block that lie in only one of its triangles
    faces = [f for f in d["faces"] if set(f) <= block]
    seen = Counter(frozenset((f[k], f[(k + 1) % 3])) for f in faces for k in range(3))
    rim = {v: [w for w in adj[v] if seen[frozenset((v, w))] == 1] for v in block if v not in hubs}
    start = min(corners)
    cycle, previous = [start], None
    while len(cycle) < 12:
        step = next(w for w in rim[cycle[-1]] if w != previous)
        previous = cycle[-1]
        cycle.append(step)
    return cycle, adj


def same_block(a: dict, ca: str, b: dict, cb: str) -> int:
    """Number of colour maps for which some symmetry of the 12-cycle carries block a to block b with its lists."""
    cycle_a, adj_a = parts(a, ca)
    cycle_b, adj_b = parts(b, cb)
    hubs_a = {frozenset(adj_a[h]): h for h in adj_a if h not in cycle_a}
    hubs_b = {frozenset(adj_b[h]): h for h in adj_b if h not in cycle_b}
    good = set()
    for shift in range(12):
        for sign in (1, -1):
            to = {cycle_a[i]: cycle_b[(shift + sign * i) % 12] for i in range(12)}
            if {frozenset(to[v] for v in s) for s in hubs_a} != set(hubs_b):
                continue
            to |= {h: hubs_b[frozenset(to[v] for v in s)] for s, h in hubs_a.items()}
            if any({to[w] for w in adj_a[v]} != adj_b[to[v]] for v in adj_a):
                continue
            for p in permutations(range(1, 6)):
                if p[int(ca) - 1] == int(cb) and all(
                    sorted(p[c - 1] for c in a["lists"][v]) == sorted(b["lists"][to[v]]) for v in adj_a
                ):
                    good.add(p)
    return len(good)


def gluing(d: dict) -> list[str]:
    """Where each shared edge lies on a block: the far side of a side square, or an edge at an inner corner."""
    found = []
    for c in d["scenario_blocks"]:
        cycle, _ = parts(d, c)
        for e, other in d["scenario_blocks"].items():
            shared = [k for k in range(12) if e != c and cycle[k] in other]
            if shared:
                # corners of the inner square are at positions 0, 3, 6, 9
                found.append("corner" if any(k % 3 == 0 for k in shared) else "far side")
    return found


def main(argv: list[str]) -> int:
    fig = figure()
    if "--write" in argv:
        CONTROL.write_text(json.dumps(fig) + "\n", encoding="utf-8")
    rec = json.loads((PROBLEM / "result.json").read_text(encoding="utf-8"))
    print("vertices, edges: figure", fig["n"], len(edges(fig)), " record", rec["n"], len(edges(rec)))
    print("degrees (degree: count): figure", degrees(fig), " record", degrees(rec))
    maps = {(a, b): same_block(fig, a, rec, b) for a in fig["scenario_blocks"] for b in rec["scenario_blocks"]}
    print("colour maps that carry a figure block to a recorded block:", sorted(set(maps.values())))
    print("where the shared edges lie: figure", gluing(fig), " record", gluing(rec))
    ok = (
        (fig["n"], len(edges(fig))) == (rec["n"], len(edges(rec))) == (63, 183)
        and degrees(fig) != degrees(rec)  # so the graphs are not isomorphic, whatever the lists
        and all(maps.values())
        and gluing(fig) == ["far side"] * 6
        and gluing(rec) == ["corner"] * 6
        and json.loads(CONTROL.read_text(encoding="utf-8")) == fig
    )
    print("the four blocks agree up to colour names; the graphs differ" if ok else "UNEXPECTED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
