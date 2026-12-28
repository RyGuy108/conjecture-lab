"""Independently re-check least odd dominating sets of complements of cycle powers, and three related statements, for small orders.

Run from the repo root:
    uv run python problems/odd_domination_cycle_powers/verify.py            # result.json
    uv run python problems/odd_domination_cycle_powers/verify.py PATH       # another record, e.g. a control

A set D of vertices is odd dominating if every vertex v has an odd number of elements of D among itself and its neighbours. G(n, k) is the graph
on 0, ..., n - 1 in which two vertices are joined if their distance round the cycle is more than k. This script goes through all sets of
vertices, so nothing rests on linear algebra. It checks
  1. "powers": for each recorded (n, k) the least size of an odd dominating set of G(n, k), and whether one of them induces a connected graph;
  2. "pairs": for each recorded graph on n vertices the least sizes for the graph and for its complement;
  3. "periods": for each k the largest period of a 0-1 sequence with q(j) + q(j+k) + q(j+k+1) + q(j+2k+1) even for all j, over all starts.
For larger orders this is the written proof. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LARGEST = 16
LARGEST_K = 5


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


def odd_dominating(near: list[int]) -> list[int]:
    """All odd dominating sets as bit masks; near[v] holds the neighbours of v."""
    closed = [m | 1 << v for v, m in enumerate(near)]
    return [d for d in range(2 ** len(near)) if all((m & d).bit_count() & 1 for m in closed)]


def connected(near: list[int], d: int) -> bool:
    reached = d & -d
    while True:
        more = reached
        for v, m in enumerate(near):
            if reached >> v & 1:
                more |= m & d
        if more == reached:
            return reached == d and d > 0
        reached = more


def check_powers(entries: object) -> str:
    need(type(entries) is list and len(entries) >= 1, "powers must be a non-empty list")
    seen = []
    for e in entries:
        need(type(e) is dict and set(e) == {"n", "k", "least", "connected"}, "powers: wrong keys")
        n, k, least, joined = e["n"], e["k"], e["least"], e["connected"]
        need(whole(n) and whole(k) and whole(least) and type(joined) is bool, "powers: wrong types")
        need(k >= 1 and 2 * k + 2 <= n <= LARGEST, "powers: n or k out of range")
        near = [sum(1 << w for w in range(n) if min((v - w) % n, (w - v) % n) > k) for v in range(n)]
        sets = odd_dominating(near)
        need(min(d.bit_count() for d in sets) == least, f"G({n}, {k}): the least odd dominating set does not have {least} elements")
        need(any(connected(near, d) for d in sets) == joined, f"G({n}, {k}): wrong on connected sets")
        seen.append((n, k, least, joined))
    need([x[:2] for x in seen] == sorted({x[:2] for x in seen}), "powers: entries must be different and in order")
    return "least odd dominating sets of the complement of the k-th power of an n-cycle, as (n, k, size, some odd dominating set is connected): " + ", ".join(
        f"({n}, {k}, {g}, {'yes' if joined else 'no'})" for n, k, g, joined in seen
    )


def check_pairs(entries: object) -> str:
    need(type(entries) is list and len(entries) >= 1, "pairs must be a non-empty list")
    seen = []
    for e in entries:
        need(type(e) is dict and set(e) == {"n", "edges", "least", "least_complement"}, "pairs: wrong keys")
        n, edges, least, other = e["n"], e["edges"], e["least"], e["least_complement"]
        need(whole(n) and 1 <= n <= LARGEST and whole(least) and whole(other), "pairs: a number is out of range")
        need(type(edges) is list and all(type(x) is list and len(x) == 2 and all(whole(v) for v in x) and 0 <= x[0] < x[1] < n for x in edges), "pairs: bad edges")
        need(len({tuple(x) for x in edges}) == len(edges), "pairs: an edge is given twice")
        near = [0] * n
        for v, w in edges:
            near[v] |= 1 << w
            near[w] |= 1 << v
        complement = [2**n - 1 - m - (1 << v) for v, m in enumerate(near)]
        for name, graph, size in (("graph", near, least), ("complement", complement, other)):
            need(min(d.bit_count() for d in odd_dominating(graph)) == size, f"{n} vertices, {name}: the least odd dominating set does not have {size} elements")
        seen.append((n, least + other))
    need(seen == sorted(set(seen)), "pairs: entries must be different and in order")
    return "graphs whose least odd dominating set and that of the complement have together s elements, as (vertices, s): " + ", ".join(f"({n}, {s})" for n, s in seen)


def check_periods(entries: object) -> str:
    need(type(entries) is list and len(entries) >= 1, "periods must be a non-empty list")
    for k, e in enumerate(entries, 1):
        need(type(e) is int and k <= LARGEST_K, "periods: whole numbers for k = 1, 2, ... are needed")
        top, unseen = 0, set(range(2 ** (2 * k + 1)))
        while unseen:
            start = state = unseen.pop()
            length = 0
            while True:
                new = (state ^ state >> k ^ state >> k + 1) & 1
                state = state >> 1 | new << 2 * k
                length += 1
                if state == start:
                    break
                need(state in unseen, "periods: a sequence does not come back to its start")
                unseen.remove(state)
            top = max(top, length)
        need(top == e, f"periods: for k = {k} the largest period is not {e}")
    return "largest periods of the recurrence for k = 1, ..., " + f"{len(entries)}: " + ", ".join(str(e) for e in entries)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(), object_pairs_hook=no_repeats)
        need(type(record) is dict and set(record) == {"powers", "pairs", "periods"}, "the record needs the keys powers, pairs and periods")
        lines = [check_powers(record["powers"]), check_pairs(record["pairs"]), check_periods(record["periods"])]
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for line in lines:
        print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
