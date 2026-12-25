"""Find a forest colouring for every graph H[w] of order at most 36 (PROOF.md, Lemma 9).

Run from the repo root: uv run python problems/gated_transversals_cubic/search.py

Reads multigraphs.txt (made by nauty: see RESULT.md) and writes colourings.txt.gz, one line for each instance in the
order in which verify.py lists them: a digit per vertex (0, 1, 2 for the 3-packings A, B and the 4-packing C, 3 for the
other vertices), or "-" when no forest colouring exists. The graphs with "-" other than T(K4) go to result.json.
A "-" here is only a search result; verify.py proves that those graphs have no colouring.
"""

from __future__ import annotations

import gzip
import json
import random
from pathlib import Path

from problems.gated_transversals_cubic.verify import (
    MAX_ORDER,
    canonical,
    expand,
    instances,
    read_multigraphs,
    triangle_partition_uncolourable,
)

HERE = Path(__file__).parent
T = (3, 3, 4)


def forest_colouring(adj: list[list[int]], rng: random.Random) -> str | None:
    """Depth-first search in breadth-first order from a random vertex, restarted with a doubled budget."""
    n = len(adj)
    near = []
    for v in range(n):
        dist = {v: 0}
        queue = [v]
        for x in queue:
            if dist[x] < 4:
                for y in adj[x]:
                    if y not in dist:
                        dist[y] = dist[x] + 1
                        queue.append(y)
        near.append([[y for y in dist if y != v and dist[y] <= t] for t in T])
    budget = 200
    while True:
        order = [rng.randrange(n)]
        for x in order:
            nbrs = [y for y in adj[x] if y not in order]
            rng.shuffle(nbrs)
            order += nbrs
        label = [-1] * n
        tree = [-1] * n  # component of a free vertex
        nodes = 0

        def rec(i: int) -> bool | None:
            nonlocal nodes, tree
            if i == n:
                return True
            nodes += 1
            if nodes > budget:
                return None
            v = order[i]
            free = [tree[y] for y in adj[v] if label[y] == 3]
            if len(set(free)) == len(free):
                old = tree
                tree = [v if c in free and c >= 0 else c for c in tree]
                tree[v] = v
                label[v] = 3
                r = rec(i + 1)
                if r is not False:
                    return r
                tree = old
            for k in (0, 1, 2):
                if all(label[y] != k for y in near[v][k]):
                    label[v] = k
                    r = rec(i + 1)
                    if r is not False:
                        return r
            label[v] = -1
            return False

        r = rec(0)
        if r is True:
            return "".join(map(str, label))
        if r is False:
            return None
        budget *= 2
        if 10_000 < budget <= 20_000 and all(any(y in adj[x] for x in a for y in a) for a in adj):
            # every vertex is in a triangle; if the triangles are disjoint the search over one vertex in each is short
            if len({frozenset((v, x, y)) for v, a in enumerate(adj) for x in a for y in a if y in adj[x]}) * 3 == n:
                if triangle_partition_uncolourable(adj):
                    return None


def graph6(adj: list[list[int]]) -> str:
    n = len(adj)
    bits = [int(i in adj[j]) for j in range(1, n) for i in range(j)]
    bits += [0] * (-len(bits) % 6)
    values = [n] + [int("".join(map(str, bits[i : i + 6])), 2) for i in range(0, len(bits), 6)]
    return "".join(chr(63 + x) for x in values)


def main() -> int:
    rng = random.Random(36)
    lines, listed = [], []
    for n, graphs in sorted(read_multigraphs(HERE / "multigraphs.txt").items()):
        for graph in graphs:
            for words in instances(n, graph, canonical(n, graph)[1]):
                adj = expand(n, graph, words)
                found = forest_colouring(adj, rng)
                lines.append(found or "-")
                if found is None and len(adj) > 12:
                    listed.append(graph6(adj))
        print(n, len(lines), listed, flush=True)
    with open(HERE / "colourings.txt.gz", "wb") as raw, gzip.GzipFile("", "wb", 9, raw, mtime=0) as handle:
        handle.write("".join(x + "\n" for x in lines).encode())
    result = {
        "min_order": min((ord(g[0]) - 63 for g in listed), default=0),
        "graphs_at_min_order": len(listed),
        "searched_up_to": MAX_ORDER,
        "graphs": listed,
        "multigraphs": "multigraphs.txt",
        "colourings": "colourings.txt.gz",
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
