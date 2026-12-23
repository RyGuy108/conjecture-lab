"""Independently re-check the recorded planar (almost) hypohamiltonian graphs.

Run from the repo root:
    uv run python problems/planar_hypohamiltonian_35/verify.py            # the recorded result
    uv run python problems/planar_hypohamiltonian_35/verify.py PATH       # another input, e.g. a control

Input JSON: {"graphs": [{"name", "n", "faces", "f4", "f5", "kind", "exceptional"}, ...]}.
kind is "hypohamiltonian" (exceptional must be null) or "almost" (exceptional is the one
vertex w with G - w non-Hamiltonian).

Checks for every graph, all exact and by exhaustive search only:
1. The faces (oriented vertex cycles) form a map on the sphere with vertex set 0..n-1:
   every directed edge lies in exactly one face, its reverse in exactly one other, the faces
   round each vertex form a single cycle, and V - E + F = 2. So the graph is planar.
2. The faces are f4 quadrilaterals and f5 pentagons and nothing else; the graph is simple,
   has minimum degree 3 and is 3-connected (every pair of vertices removed leaves it
   connected).
3. G has no Hamiltonian cycle (exhaustive backtracking).
4. For every vertex v other than the exceptional one, G - v has a Hamiltonian cycle; the
   cycle found is checked edge by edge. For an "almost" graph, G - w has none (exhaustive).
Exit 0 only if every check passes for every graph.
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


def sphere_map(n: int, faces: list) -> dict[int, set[int]] | None:
    directed: set[tuple[int, int]] = set()
    for f in faces:
        if not (isinstance(f, list) and len(f) >= 3 and all(is_int(v) and 0 <= v < n for v in f)):
            return None
        if len(set(f)) != len(f):
            return None
        for k in range(len(f)):
            e = (f[k], f[(k + 1) % len(f)])
            if e in directed:
                return None
            directed.add(e)
    for a, b in directed:
        if (b, a) not in directed:
            return None
    # rotation at v: for a face ... a, v, b ... map a -> b
    succ: dict[int, dict[int, int]] = {v: {} for v in range(n)}
    for f in faces:
        m = len(f)
        for k in range(m):
            a, v, b = f[k - 1], f[k], f[(k + 1) % m]
            if a in succ[v]:
                return None
            succ[v][a] = b
    for v in range(n):
        s = succ[v]
        if not s:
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
    edges = {(min(a, b), max(a, b)) for a, b in directed}
    if n - len(edges) + len(faces) != 2:
        return None
    adj: dict[int, set[int]] = {v: set() for v in range(n)}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj


def connected(adj: dict[int, set[int]], keep: set[int]) -> bool:
    if not keep:
        return True
    start = next(iter(keep))
    seen = {start}
    stack = [start]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y in keep and y not in seen:
                seen.add(y)
                stack.append(y)
    return seen == keep


def three_connected(adj: dict[int, set[int]]) -> bool:
    vs = sorted(adj)
    for i, a in enumerate(vs):
        for b in vs[i + 1:]:
            if not connected(adj, set(vs) - {a, b}):
                return False
    return True


def ham_cycle(adj: dict[int, set[int]], keep: set[int]) -> list[int] | None:
    """Exhaustive search for a Hamiltonian cycle of the subgraph induced on keep."""
    nbr = {v: adj[v] & keep for v in keep}
    if any(len(nbr[v]) < 2 for v in keep):
        return None
    start = min(keep, key=lambda v: (len(nbr[v]), v))
    total = len(keep)
    path = [start]
    on = {start}

    def ok_rest(end: int) -> bool:
        # every vertex off the path needs two neighbours that are off the path or path ends
        for y in keep:
            if y in on:
                continue
            c = 0
            for z in nbr[y]:
                if z not in on or z == end or z == start:
                    c += 1
            if c < 2:
                return False
        return True

    def rec(x: int) -> bool:
        if len(path) == total:
            return start in nbr[x]
        if not ok_rest(x):
            return False
        for y in sorted(nbr[x], key=lambda z: (len(nbr[z]), z)):
            if y not in on:
                on.add(y)
                path.append(y)
                if rec(y):
                    return True
                path.pop()
                on.discard(y)
        return False

    return list(path) if rec(start) else None


def check_cycle(adj: dict[int, set[int]], keep: set[int], cyc: list[int]) -> bool:
    if len(cyc) != len(keep) or set(cyc) != keep:
        return False
    return all(cyc[(i + 1) % len(cyc)] in adj[cyc[i]] for i in range(len(cyc)))


def check_graph(g: dict) -> str | None:
    n, faces = g.get("n"), g.get("faces")
    if not is_int(n) or not isinstance(faces, list):
        return "bad n or faces"
    adj = sphere_map(n, faces)
    if adj is None:
        return "faces are not a map on the sphere"
    sizes = [len(f) for f in faces]
    f4, f5 = g.get("f4"), g.get("f5")
    if not (is_int(f4) and is_int(f5)):
        return "bad f4/f5"
    if sizes.count(4) != f4 or sizes.count(5) != f5 or len(sizes) != f4 + f5:
        return "face sizes do not match f4/f5"
    if min(len(adj[v]) for v in adj) < 3:
        return "a vertex has degree < 3"
    if not three_connected(adj):
        return "not 3-connected"
    allv = set(range(n))
    if ham_cycle(adj, allv) is not None:
        return "G is Hamiltonian"
    kind, w = g.get("kind"), g.get("exceptional")
    if kind == "hypohamiltonian":
        if w is not None:
            return "hypohamiltonian graph with an exceptional vertex"
    elif kind == "almost":
        if not (is_int(w) and 0 <= w < n):
            return "bad exceptional vertex"
        if ham_cycle(adj, allv - {w}) is not None:
            return f"G - {w} is Hamiltonian"
    else:
        return "unknown kind"
    for v in range(n):
        if v == w:
            continue
        keep = allv - {v}
        cyc = ham_cycle(adj, keep)
        if cyc is None or not check_cycle(adj, keep, cyc):
            return f"G - {v} has no Hamiltonian cycle"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return fail(f"cannot read {path}: {e}")
    graphs = data.get("graphs") if isinstance(data, dict) else None
    if not isinstance(graphs, list) or not graphs:
        return fail("no graphs")
    for g in graphs:
        if not isinstance(g, dict):
            return fail("graph entry is not an object")
        err = check_graph(g)
        if err:
            return fail(f"{g.get('name')}: {err}")
        print(f"verify.py: {g.get('name')}: n={g['n']} {g['kind']} OK")
    print(f"verify.py: all {len(graphs)} graphs pass")
    kinds = {"hypohamiltonian": "hypohamiltonian", "almost": "almost hypohamiltonian"}
    for kind, n in sorted({(g["kind"], g["n"]) for g in graphs}):
        print(f"CLAIM: there is a planar {kinds[kind]} graph on {n} vertices")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
