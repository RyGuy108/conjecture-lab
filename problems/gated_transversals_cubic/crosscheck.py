"""Checks outside CI that use neither PROOF.md nor verify.py; they need python-sat and nauty's geng.

    nauty-geng -cq -D3 N | python3 crosscheck.py all            every connected claw-free subcubic graph on N vertices
    python3 crosscheck.py random COUNT SEED                     random connected claw-free subcubic graphs, 13 to 36 vertices
    python3 crosscheck.py listed                                the graphs of result.json, and all graphs made from one
                                                                by deleting a vertex or an edge

A graph is tested straight from the definition of a (1,1,3,3,4)-packing colouring with five colours, by CaDiCaL.
"""

from __future__ import annotations

import json
import random
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

from pysat.solvers import Cadical153

PACKING = (1, 1, 3, 3, 4)


def has_packing_colouring(nbrs: list[set[int]]) -> bool:
    n = len(nbrs)
    solver = Cadical153()
    for v in range(n):
        solver.add_clause([5 * v + c + 1 for c in range(5)])
        ball, layer = {v: 0}, [v]
        for d in range(1, 5):
            layer = [y for x in layer for y in nbrs[x]]
            layer = [y for y in dict.fromkeys(layer) if y not in ball]
            ball.update(dict.fromkeys(layer, d))
        for w, d in ball.items():
            if w > v:
                for c in range(5):
                    if d <= PACKING[c]:
                        solver.add_clause([-(5 * v + c + 1), -(5 * w + c + 1)])
    answer = solver.solve()
    solver.delete()
    return bool(answer)


def decode(line: str) -> list[set[int]]:
    n = ord(line[0]) - 63
    nbrs: list[set[int]] = [set() for _ in range(n)]
    k = 0
    for j in range(n):
        for i in range(j):
            if (ord(line[1 + k // 6]) - 63) >> (5 - k % 6) & 1:
                nbrs[i].add(j)
                nbrs[j].add(i)
            k += 1
    return nbrs


def claw_free(nbrs: list[set[int]]) -> bool:
    return all(len(a) < 3 or any(y in nbrs[x] for x, y in combinations(a, 2)) for a in nbrs)


def connected(nbrs: list[set[int]]) -> bool:
    seen, stack = {0}, [0]
    while stack:
        for y in nbrs[stack.pop()] - seen:
            seen.add(y)
            stack.append(y)
    return len(seen) == len(nbrs)


def random_graph(rng: random.Random) -> list[set[int]]:
    """Random triangles, diamonds and path vertices, linked at random and grown to one component."""
    while True:
        target = rng.randint(13, 36)
        nbrs: list[set[int]] = []
        ports: list[int] = []
        weights = rng.choice([(1, 1, 1), (6, 1, 1), (12, 1, 1), (6, 0, 1), (6, 1, 0)])
        while len(nbrs) < target:
            n = len(nbrs)
            kind = rng.choices("tDp", weights)[0]
            size = {"t": 3, "D": 4, "p": 1}[kind]
            if n + size > target:
                kind, size = "p", 1
            nbrs += [set() for _ in range(size)]
            inner = {"t": ((0, 1), (0, 2), (1, 2)), "D": ((0, 1), (0, 2), (1, 2), (1, 3), (2, 3)), "p": ()}[kind]
            for a, b in inner:
                nbrs[n + a].add(n + b)
                nbrs[n + b].add(n + a)
            ports += [n + i for i in {"t": (0, 1, 2), "D": (0, 3), "p": (0, 0)}[kind]]
        rng.shuffle(ports)
        for a, b in zip(ports[::2], ports[1::2], strict=False):
            if a != b and rng.random() < 0.97:
                nbrs[a].add(b)
                nbrs[b].add(a)
        if connected(nbrs) and claw_free(nbrs) and max(map(len, nbrs)) <= 3:
            return nbrs


def main() -> int:
    mode = sys.argv[1]
    if mode == "all":
        total, bad = 0, []
        for line in sys.stdin:
            nbrs = decode(line.strip())
            if claw_free(nbrs):
                total += 1
                if not has_packing_colouring(nbrs):
                    bad.append(line.strip())
        print(f"claw-free: {total}; without a colouring: {len(bad)} {bad}")
    elif mode == "random":
        rng = random.Random(int(sys.argv[3]))
        orders: Counter[int] = Counter()
        bad = []
        for _ in range(int(sys.argv[2])):
            nbrs = random_graph(rng)
            orders[len(nbrs)] += 1
            if not has_packing_colouring(nbrs):
                bad.append([sorted(a) for a in nbrs])
        print(f"orders: {sorted(orders.items())}; without a colouring: {len(bad)}, of orders {[len(b) for b in bad]}")
    else:
        for line in json.loads(Path(__file__).with_name("result.json").read_text())["graphs"]:
            nbrs = decode(line)
            edges = [(a, b) for a in range(len(nbrs)) for b in nbrs[a] if a < b]
            cut = [v for v in range(len(nbrs)) if not has_packing_colouring([a - {v} if u != v else set() for u, a in enumerate(nbrs)])]
            drop = []
            for a, b in edges:
                less = [set(x) for x in nbrs]
                less[a].discard(b)
                less[b].discard(a)
                if not has_packing_colouring(less):
                    drop.append((a, b))
            print(
                f"{len(nbrs)} vertices, {len(edges)} edges, colouring: {has_packing_colouring(nbrs)}; "
                f"still none after deleting vertices {cut} or edges {drop}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
