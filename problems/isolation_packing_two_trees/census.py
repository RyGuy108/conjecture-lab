"""Exhaustive census of small graphs in the three classes, independent of the gluing formulas (off CI).

    uv run python problems/isolation_packing_two_trees/census.py CLASS N

CLASS is `chordal` (connected K4-free chordal), `mop` (maximal outerplanar), `outerplanar` (connected
outerplanar) or `three` (3-trees). Every graph of the class with at most N vertices is built, once up to
isomorphism (canonical labels from nauty's labelg, which must be installed as `nauty-labelg` or `labelg`),
and iota, rho and gamma are found by exhaustive search. Prints, for each order, the number of graphs, the
largest iota - rho, gamma - 2 rho, iota - 2 rho and gamma - iota - rho, and the graph6 codes of the graphs at the bounds
gamma = 2 rho (mop), iota = 2 rho (outerplanar) and iota > rho (all classes but outerplanar); last the number of
graphs with gamma = 2 rho >= 4.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from itertools import combinations


def encode(n: int, edges) -> str:
    present = {(min(e), max(e)) for e in edges}
    bits = [int((i, j) in present) for j in range(1, n) for i in range(j)]
    bits += [0] * (-len(bits) % 6)
    return chr(63 + n) + "".join(chr(63 + int("".join(map(str, bits[i : i + 6])), 2)) for i in range(0, len(bits), 6))


def decode(code: str) -> tuple[int, list[tuple[int, int]]]:
    n = ord(code[0]) - 63
    bits = "".join(f"{ord(c) - 63:06b}" for c in code[1:])
    pairs = [(i, j) for j in range(1, n) for i in range(j)]
    return n, [p for p, bit in zip(pairs, bits) if bit == "1"]


def canonical(codes: set[str]) -> list[str]:
    tool = shutil.which("nauty-labelg") or shutil.which("labelg")
    if tool is None:
        raise SystemExit("nauty's labelg is not installed")
    out = subprocess.run([tool, "-q"], input="\n".join(sorted(codes)) + "\n", capture_output=True, text=True, check=True)
    return sorted(set(out.stdout.split()))


def grow(name: str, n: int, edges) -> list[list[tuple[int, int]]]:
    """All ways to add vertex n."""
    if name == "chordal":
        return [edges + [(v, n)] for v in range(n)] + [edges + [(u, n), (v, n)] for u, v in edges]
    adj = {v: set() for v in range(n)}
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    if name == "mop":  # on an edge in at most one triangle
        return [edges + [(u, n), (v, n)] for u, v in edges if len(adj[u] & adj[v]) <= 1]
    return [edges + [(u, n), (v, n), (w, n)] for u, v in edges for w in adj[u] & adj[v] if w > v]


def connected(n: int, edges) -> bool:
    parent = list(range(n))

    def find(v: int) -> int:
        while parent[v] != v:
            v = parent[v]
        return v

    for u, v in edges:
        parent[find(u)] = find(v)
    return len({find(v) for v in range(n)}) == 1


def spanning(codes: list[str]) -> list[str]:
    """All connected spanning subgraphs of the given graphs, up to isomorphism, by removing edges one at a time."""
    found, layer = set(codes), set(codes)
    while layer:
        nxt = set()
        for code in layer:
            n, edges = decode(code)
            for e in edges:
                rest = [f for f in edges if f != e]
                if connected(n, rest):
                    nxt.add(encode(n, rest))
        layer = set(canonical(nxt)) - found if nxt else set()
        found |= layer
    return sorted(found)


def values(n: int, edges) -> tuple[int, int, int]:
    closed = [1 << v for v in range(n)]
    for u, v in edges:
        closed[u] |= 1 << v
        closed[v] |= 1 << u
    full = (1 << n) - 1
    iota = gamma = None
    for k in range(n + 1):
        for chosen in combinations(closed, k):
            m = 0
            for c in chosen:
                m |= c
            if iota is None and all((m >> u | m >> v) & 1 for u, v in edges):
                iota = k
            if m == full:
                gamma = k
                break
        if gamma is not None:
            break
    rho = 1
    while any(sum(c.bit_count() for c in s) == _union(s).bit_count() for s in combinations(closed, rho + 1)):
        rho += 1
    return iota, rho, gamma


def _union(sets) -> int:
    m = 0
    for s in sets:
        m |= s
    return m


def main() -> int:
    name, last = sys.argv[1], int(sys.argv[2])
    base = "mop" if name == "outerplanar" else name
    n, layer = (4, [encode(4, list(combinations(range(4), 2)))]) if name == "three" else (2, [encode(2, [(0, 1)])])
    while True:
        graphs = spanning(layer) if name == "outerplanar" else layer
        worst = [-n, -2 * n, -2 * n, -2 * n]
        tight = []
        double = []  # gamma = 2 rho with rho >= 2
        for code in graphs:
            iota, rho, gamma = values(*decode(code))
            worst = [max(worst[0], iota - rho), max(worst[1], gamma - 2 * rho), max(worst[2], iota - 2 * rho), max(worst[3], gamma - iota - rho)]
            hit = {"mop": gamma == 2 * rho or iota > rho, "outerplanar": iota == 2 * rho}.get(name, iota > rho)
            if gamma == 2 * rho >= 4:
                double.append(code)
            if hit:
                tight.append(code)
        shown = " ".join(tight[:6])
        print(f"{name} n={n}: {len(graphs)} graphs, max iota-rho {worst[0]}, gamma-2rho {worst[1]}, iota-2rho {worst[2]}, gamma-iota-rho {worst[3]}; hits {len(tight)} {shown}; gamma = 2 rho >= 4: {len(double)}", flush=True)
        if n == last:
            return 0
        layer = canonical({encode(n + 1, new) for code in layer for new in grow(base, *decode(code))})
        n += 1


if __name__ == "__main__":
    raise SystemExit(main())
