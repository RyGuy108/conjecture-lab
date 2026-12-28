"""Build the graphs of PROOF.md, sections 5 and 6, with their only k-factor in red, for verify.py.

Run from the repo root: uv run python problems/unique_k_factor_degrees/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

SHARP = (4, 6, 7, 8)  # values of k for the graphs of section 5
MERGES = {
    3: "2+2=11 11+2=1 1+11=",
    5: "4+4=33 33+4=322 322+4=3211 3211+4=321 321+33=2221 2221+4=3111 3111+4=32 32+321=2211 2211+4=311 311+32=221 221+32=2111 2111+4=31 31+221=211 "
    "211+31=21 21+211=11 31+311=22 211+22=111 11+111=",
}


class Graph:
    def __init__(self) -> None:
        self.near: list[dict[int, str]] = []

    def new(self) -> int:
        self.near.append({})
        return len(self.near) - 1

    def join(self, v: int, w: int, colour: str) -> None:
        if v == w or w in self.near[v]:
            raise ValueError(f"edge {v} {w} cannot be added")
        self.near[v][w] = self.near[w][v] = colour


def realise(degrees: list[int]) -> list[tuple[int, int]] | None:
    """A simple graph with these degrees (Havel and Hakimi), or None."""
    left = {v: d for v, d in enumerate(degrees) if d}
    edges = []
    while left:
        v = max(left, key=lambda u: (left[u], -u))
        d = left.pop(v)
        others = sorted(left, key=lambda u: (-left[u], u))[:d]
        if len(others) < d:
            return None
        for w in others:
            edges.append((v, w))
            left[w] -= 1
            if not left[w]:
                del left[w]
    return edges


def fill(g: Graph, k: int, hub: int, wanted: Counter[int]) -> None:
    """Add a set Q, all of it joined to hub in blue, that gives wanted[x] red edges to each x and has red degree k everywhere."""
    size = max([k + 1, *wanted.values()])
    total = sum(wanted.values())
    while True:
        if (k * size - total) % 2 == 0:
            ends, place = [], 0
            for x in sorted(wanted, key=lambda u: (-wanted[u], u)):
                ends += [(x, (place + i) % size) for i in range(wanted[x])]
                place += wanted[x]
            used = Counter(q for _, q in ends)
            inner = realise([k - used[q] for q in range(size)])
            if inner is not None:
                break
        size += 1
    q = [g.new() for _ in range(size)]
    for a, b in inner:
        g.join(q[a], q[b], "red")
    for x, i in ends:
        g.join(x, q[i], "red")
    for v in q:
        g.join(hub, v, "blue")


def sharp(k: int) -> Graph:
    """Section 5: k - floor(log2 k) vertices of degree k."""
    g = Graph()
    s = k.bit_length() - 1
    ends = [g.new() for _ in range(2**s)]
    wanted: list[Counter[int]] = [Counter() for _ in ends]
    for j in range(s):
        size = 2**j
        row = []
        for start in range(0, 2**s, size):
            x = g.new()
            row.append(x)
            for w in ends[start : start + size]:
                g.join(x, w, "red")
            if j == 1:
                wanted[start][x] += 1
                wanted[start + 1][x] += k - 3
            else:
                wanted[start][x] += k - size
        for a, b in zip(row[::2], row[1::2], strict=True):
            g.join(a, b, "blue")
    for _ in range(k - s):
        x = g.new()
        for w in ends:
            g.join(x, w, "red")
        wanted[0][x] += k - 2**s
    for w, c in zip(ends, wanted, strict=True):
        fill(g, k, w, +c)
    return g


def lowered(before: Counter[int], after: Counter[int]) -> list[int]:
    """How many of each value v (index) are lowered by 1 to come from the one multiset to the other."""
    top = max(before)
    out = [0] * (top + 2)
    for v in range(top, 0, -1):
        out[v] = before[v] + out[v + 1] - after[v]
        if not 0 <= out[v] <= before[v]:
            raise ValueError("no such step")
    return out


def merged(k: int) -> Graph:
    """Section 6: no vertex of degree k. The types are built from their list of steps."""
    g = Graph()
    steps = {}
    for step in MERGES[k].split():
        parts, result = step.split("=")
        steps[result] = parts.split("+")
    wanted: dict[int, Counter[int]] = {}

    def piece(kind: str) -> tuple[int, dict[int, int], int]:
        """The root, the open vertices with their missing red degrees, and a hub."""
        if kind == str(k - 1):
            x, w = g.new(), g.new()
            g.join(x, w, "red")
            wanted[w] = Counter({x: k - 1})
            return x, {w: k - 1}, w
        (r1, open1, hub), (r2, open2, _) = (piece(part) for part in steps[kind])
        g.join(r1, r2, "blue")
        x = g.new()
        missing = {**open1, **open2}
        serve = lowered(Counter(missing.values()), Counter(map(int, kind)))
        chosen = []
        for v in range(1, len(serve)):
            chosen += [w for w in missing if missing[w] == v][: serve[v]]
        if len(chosen) > k:
            raise ValueError("the root would have too many red edges")
        for w in chosen:
            g.join(x, w, "red")
            missing[w] -= 1
        wanted[hub][x] += k - len(chosen)
        return x, {w: v for w, v in missing.items() if v}, hub

    roots = [piece("")[0] for _ in range(2)]
    g.join(roots[0], roots[1], "blue")
    for w, c in wanted.items():
        fill(g, k, w, +c)
    return g


def entry(k: int, g: Graph) -> dict[str, object]:
    lists = {c: [sorted(w for w, d in x.items() if w > v and d == c) for v, x in enumerate(g.near)] for c in ("red", "blue")}
    return {"k": k, "vertices": len(g.near), "degree_k": sum(len(x) == k for x in g.near), **lists}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = sorted((entry(k, merged(k) if k in MERGES else sharp(k)) for k in (*MERGES, *SHARP)), key=lambda e: e["k"])
    for e in record:
        print(f"k = {e['k']}: {e['vertices']} vertices, {e['degree_k']} of degree k")
    out.write_text(json.dumps(record, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
