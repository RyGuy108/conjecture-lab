"""Independently re-check that the hitting times of the recorded graphs are symmetric, and that the graphs are not walk-regular.

Run from the repo root:
    uv run python problems/symmetric_hitting_times/verify.py            # result.json
    uv run python problems/symmetric_hitting_times/verify.py PATH       # another record, e.g. a control

A step of the random walk on a graph goes to a neighbour, each with the same probability. H(u, v) is the expected number of steps from u to
the first visit of v, with H(v, v) = 0. For a connected graph the numbers H(., v) are the only solution of
    deg(u) H(u, v) = deg(u) + (sum of H(w, v) over the neighbours w of u)   for all u != v,   H(v, v) = 0:
the difference of two solutions is 0 at v and has the mean value property elsewhere, so it is 0 everywhere.
The record gives one number for each pair of vertices, in the order (0,1), (0,2), (1,2), (0,3), ... of the graph6 format: a letter A, B, ...
of "table" stands for the entry of "times", which is to be divided by "denominator". This script checks with whole numbers that these numbers solve the
equations for every u and v. So H(u, v) = H(v, u). It also checks the degrees, the diameter, and that for some length the numbers of closed
walks from two vertices are different (the graph is not walk-regular). Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST_VERTICES = 150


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


def neighbours(text: object) -> list[list[int]]:
    """The graph in graph6 format as lists of neighbours."""
    need(type(text) is str and len(text) > 1 and all(63 <= ord(c) <= 126 for c in text), "graph: not in graph6 format")
    digits = [ord(c) - 63 for c in text]
    if digits[0] < 63:
        n, digits = digits[0], digits[1:]
    else:
        need(len(digits) > 4 and digits[1] < 63, "graph: not in graph6 format")
        n, digits = (digits[1] * 64 + digits[2]) * 64 + digits[3], digits[4:]
    need(2 <= n <= MOST_VERTICES, f"graph: 2 to {MOST_VERTICES} vertices are allowed")
    bits = [d >> s & 1 for d in digits for s in (5, 4, 3, 2, 1, 0)]
    pairs = n * (n - 1) // 2
    need(pairs <= len(bits) < pairs + 6 and not any(bits[pairs:]), "graph: wrong length")
    near: list[list[int]] = [[] for _ in range(n)]
    at = 0
    for v in range(n):
        for u in range(v):
            if bits[at]:
                near[u].append(v)
                near[v].append(u)
            at += 1
    return near


def largest_distance(near: list[list[int]]) -> int:
    out = 0
    for start in range(len(near)):
        distance = {start: 0}
        order = [start]
        for u in order:
            for w in near[u]:
                if w not in distance:
                    distance[w] = distance[u] + 1
                    order.append(w)
        need(len(order) == len(near), "the graph is not connected")
        out = max(out, distance[order[-1]])
    return out


def closed_walks_differ(near: list[list[int]]) -> bool:
    """Whether for some length up to 8 two vertices have different numbers of closed walks."""
    n = len(near)
    walks = [[int(u == v) for v in range(n)] for u in range(n)]
    for _ in range(8):
        walks = [[sum(row[w] for w in near[v]) for v in range(n)] for row in walks]
        if len({walks[v][v] for v in range(n)}) > 1:
            return True
    return False


def check(record: object) -> list[str]:
    need(type(record) is list and 1 <= len(record) <= 10, "the record must be a list of 1 to 10 graphs")
    out = []
    for number, entry in enumerate(record, 1):
        need(type(entry) is dict and set(entry) == {"graph", "degrees", "diameter", "denominator", "times", "table"}, "wrong keys")
        near = neighbours(entry["graph"])
        n = len(near)
        degrees, bottom, times, table = entry["degrees"], entry["denominator"], entry["times"], entry["table"]
        need(type(degrees) is list and all(whole(d) for d in degrees) and degrees == sorted({len(x) for x in near}), f"graph {number}: wrong degrees")
        need(whole(entry["diameter"]) and entry["diameter"] == largest_distance(near), f"graph {number}: wrong diameter")
        need(closed_walks_differ(near), f"graph {number}: no two vertices were found to have different numbers of closed walks")
        need(whole(bottom) and bottom > 0, f"graph {number}: the denominator must be a positive whole number")
        need(type(times) is list and 1 <= len(times) <= 52 and all(whole(t) for t in times), f"graph {number}: the times must be whole numbers")
        need(type(table) is str and len(table) == n * (n - 1) // 2, f"graph {number}: the table needs one letter for each pair")
        value = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz", times, strict=False))
        need(set(table) <= set(value), f"graph {number}: a letter has no time")
        h = [[0] * n for _ in range(n)]
        at = 0
        for v in range(n):
            for u in range(v):
                h[u][v] = h[v][u] = value[table[at]]
                at += 1
        for v in range(n):
            for u in range(n):
                if u != v:
                    d = len(near[u])
                    need(d * h[u][v] == d * bottom + sum(h[w][v] for w in near[u]), f"graph {number}: the equation for the vertices {u} and {v} fails")
        if len(degrees) == 1:
            out.append(f"a regular connected graph with {n} vertices, degree {degrees[0]}, diameter {entry['diameter']} and symmetric hitting times that is not walk-regular")
        else:
            out.append(f"a connected graph with {n} vertices, the degrees {' and '.join(map(str, degrees))}, diameter {entry['diameter']} and symmetric hitting times")
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        graphs = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for line in graphs:
        print("CLAIM: there is " + line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
