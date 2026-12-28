"""Independently re-check graphs that have exactly one k-factor and few vertices of degree k.

Run from the repo root:
    uv run python problems/unique_k_factor_degrees/verify.py            # result.json
    uv run python problems/unique_k_factor_degrees/verify.py PATH       # another record, e.g. a control

For each recorded graph (red and blue edges) this script checks that the graph is simple, that every vertex has exactly k red edges, so that the red
edges are a k-factor, and that there is no other k-factor. For the last point let X be the set of edges in which another k-factor differs from the
red one. Every vertex has as many red as blue edges in X. So in X all degrees are even, which means that X has no bridge, and every vertex of
X sees both colours in X. So no edge of X is ever lost if we delete, again and again, all bridges of the graph and all vertices whose edges have
only one colour. If nothing is left at the end, X was empty. The script does this and counts degrees. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LARGEST = 10000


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


def bridges(near: list[dict[int, str]]) -> list[tuple[int, int]]:
    """All bridges, by depth-first search with the least position that a subtree reaches."""
    position: dict[int, int] = {}
    lowest: dict[int, int] = {}
    out = []
    for root in range(len(near)):
        if root in position:
            continue
        position[root] = lowest[root] = len(position)
        stack = [(root, -1, iter(list(near[root])))]
        while stack:
            v, above, rest = stack[-1]
            for w in rest:
                if w == above:
                    continue
                if w in position:
                    lowest[v] = min(lowest[v], position[w])
                else:
                    position[w] = lowest[w] = len(position)
                    stack.append((w, v, iter(list(near[w]))))
                    break
            else:
                stack.pop()
                if above >= 0:
                    lowest[above] = min(lowest[above], lowest[v])
                    if lowest[v] > position[above]:
                        out.append((above, v))
    return out


def emptied(near: list[dict[int, str]]) -> bool:
    def drop(v: int, w: int) -> None:
        del near[v][w], near[w][v]

    while any(near):
        before = sum(map(len, near))
        for v in range(len(near)):
            if len(set(near[v].values())) == 1:
                for w in list(near[v]):
                    drop(v, w)
        for v, w in bridges(near):
            drop(v, w)
        if sum(map(len, near)) == before:
            return False
    return True


def check(record: object) -> list[tuple[int, int, int, int, int]]:
    need(type(record) is list and len(record) >= 1, "the record must be a non-empty list")
    out = []
    for entry in record:
        need(type(entry) is dict and set(entry) == {"k", "vertices", "degree_k", "red", "blue"}, "wrong keys")
        k, n, few = entry["k"], entry["vertices"], entry["degree_k"]
        need(whole(k) and whole(n) and whole(few) and 1 <= k < n <= LARGEST, "k, vertices or degree_k out of range")
        near: list[dict[int, str]] = [{} for _ in range(n)]
        for colour in ("red", "blue"):
            lists = entry[colour]
            need(type(lists) is list and len(lists) == n and all(type(x) is list for x in lists), f"{colour}: one list for each vertex is needed")
            for v, later in enumerate(lists):
                for w in later:
                    need(whole(w) and v < w < n and w not in near[v], f"{colour}: bad or repeated edge at vertex {v}")
                    near[v][w] = near[w][v] = colour
        need(all(sum(c == "red" for c in x.values()) == k for x in near), f"k = {k}: the red edges are no {k}-factor")
        degrees = [len(x) for x in near]
        need(degrees.count(k) == few, f"k = {k}: there are {degrees.count(k)} vertices of degree k")
        edges = sum(degrees) // 2
        need(emptied(near), f"k = {k}: the deletions stop too early, so another {k}-factor is not excluded")
        out.append((k, n, edges, min(degrees), few))
    need(out == sorted(set(out)), "entries must be different and in order")
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rows = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print("CLAIM: graphs with exactly one k-factor, as (k, vertices, edges, least degree, vertices of degree k): " + ", ".join(str(r) for r in rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
