"""Independently re-check a planar graph with 4-lists that has no proper list colouring.

Run from the repo root:
    uv run python problems/planar_non4choosable_small/verify.py            # the recorded result
    uv run python problems/planar_non4choosable_small/verify.py PATH       # another input, e.g. a control

Input JSON: n (vertices 0..n-1), apex, lists (n lists of 4 distinct integer colours), faces
(oriented triangles), scenario_blocks (for each colour c of the apex's list, a vertex set S).

Checks, all exact:
1. Every list has exactly 4 distinct integer colours.
2. The faces are a triangulation of the sphere: each directed edge occurs in exactly one face,
   its reverse in exactly one other, the faces round each vertex form a single cycle, the
   graph is connected, and V - E + F = 2. The graph checked below is the set of face edges, so it is planar.
3. For each colour c in the apex's list, the subgraph induced on S (apex not in S) has no proper
   colouring from the lists, where every neighbour of the apex in S loses c. Any list colouring
   of the whole graph with the apex coloured c would restrict to one, so none exists.
Exhaustive backtracking only; no SAT solver, no floats. Exit 0 only if every check passes.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def is_int(x: object) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def sphere_triangulation(n: int, faces: list) -> set[tuple[int, int]] | None:
    """Return the undirected edge set if faces triangulate the sphere on vertices 0..n-1."""
    directed: dict[tuple[int, int], int] = {}
    for i, f in enumerate(faces):
        if not (isinstance(f, list) and len(f) == 3 and all(is_int(v) and 0 <= v < n for v in f)):
            return None
        if len(set(f)) != 3:
            return None
        for k in range(3):
            e = (f[k], f[(k + 1) % 3])
            if e in directed:
                return None
            directed[e] = i
    for (a, b) in directed:
        if (b, a) not in directed:
            return None
    edges = {(min(a, b), max(a, b)) for (a, b) in directed}
    # the faces round each vertex form one cycle
    succ: dict[int, dict[int, int]] = {v: {} for v in range(n)}
    for f in faces:
        for k in range(3):
            v, a, b = f[k], f[(k + 1) % 3], f[(k + 2) % 3]
            if a in succ[v]:
                return None
            succ[v][a] = b
    for v in range(n):
        s = succ[v]
        if len(s) < 3:
            return None
        start = next(iter(s))
        x, steps = start, 0
        while True:
            x = s.get(x)
            steps += 1
            if x is None or steps > len(s):
                return None
            if x == start:
                break
        if steps != len(s):
            return None
    # connected: without this, a sphere beside a torus also has V - E + F = 2
    reached, todo = {0}, [0]
    while todo:
        for b in succ[todo.pop()]:
            if b not in reached:
                reached.add(b)
                todo.append(b)
    if len(reached) != n or n - len(edges) + len(faces) != 2:
        return None
    return edges


def colourable(vertices: list[int], adj: dict[int, set[int]], lists: dict[int, list[int]]) -> bool:
    vset = set(vertices)
    vs = sorted(vertices, key=lambda v: (len(lists[v]), -len(adj[v] & vset), v))
    col: dict[int, int] = {}

    def rec(i: int) -> bool:
        if i == len(vs):
            return True
        v = vs[i]
        for c in lists[v]:
            if all(col.get(u) != c for u in adj[v]):
                col[v] = c
                if rec(i + 1):
                    return True
                del col[v]
        return False

    return rec(0)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return fail(f"cannot read {path}: {e}")
    if not isinstance(data, dict):
        return fail("input is not a JSON object")
    n, apex, lists, faces, blocks = (data.get(k) for k in ("n", "apex", "lists", "faces", "scenario_blocks"))
    if not (is_int(n) and n >= 4 and is_int(apex) and 0 <= apex < n):
        return fail("bad n or apex")
    if not (isinstance(lists, list) and len(lists) == n):
        return fail("need one list per vertex")
    for v, L in enumerate(lists):
        if not (isinstance(L, list) and len(L) == 4 and all(is_int(c) for c in L) and len(set(L)) == 4):
            return fail(f"list of vertex {v} is not 4 distinct integers")
    if not isinstance(faces, list):
        return fail("faces missing")
    edges = sphere_triangulation(n, faces)
    if edges is None:
        return fail("faces are not a triangulation of the sphere")
    adj: dict[int, set[int]] = {v: set() for v in range(n)}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    if not isinstance(blocks, dict):
        return fail("scenario_blocks missing")
    for c in lists[apex]:
        S = blocks.get(str(c))
        if not (isinstance(S, list) and all(is_int(v) and 0 <= v < n for v in S) and len(set(S)) == len(S)):
            return fail(f"no valid vertex set for apex colour {c}")
        if apex in S:
            return fail("a scenario block contains the apex")
        sub = {v: [x for x in lists[v] if not (x == c and v in adj[apex])] for v in S}
        if colourable(list(S), adj, sub):
            return fail(f"apex colour {c}: its block can be coloured")
    print(f"verify.py: OK: planar triangulation on {n} vertices, {len(edges)} edges, with 4-lists "
          f"and no proper list colouring (checked for all {len(lists[apex])} apex colours)")
    print(f"CLAIM: min order of a planar graph that is not 4-choosable <= {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
