"""Independently re-check the claimed result: upper bounds on the decycling number of Q_n.

The decycling number of Q_n is the least number of vertices whose removal leaves a forest.
An explicit set F of vertices of Q_n whose induced subgraph is acyclic proves
decycling(Q_n) <= 2^n - |F|.

Run from the repo root:
    uv run python problems/hypercube_decycling/verify.py            # the recorded result
    uv run python problems/hypercube_decycling/verify.py PATH       # another input, e.g. a control

Input: {"upper_bounds": [{"n": 9, "claim": "decycling(Q_9) <= 236", "forest": [0, 3, ...]},
...]}. Vertices are integers 0 <= v < 2^n, two being adjacent when they differ in one bit.
Each forest must be a strictly increasing list of such integers, the claim must equal
2^n - len(forest), and the induced subgraph must be acyclic. The cycle test is a
union-find over every induced edge {v, v xor 2^b}: an edge whose ends are already in one
component closes a cycle. As a second, separate test the script counts edges, vertices and
components (by depth-first search) and requires edges = vertices - components. It uses no
code from this folder and only integers.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"n", "claim", "forest"}
MAX_N = 16


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def reject_decimal(text: str) -> None:
    raise ValueError(f"non-integer number {text!r}")


def is_int(x: object) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def acyclic_union_find(n: int, verts: list[int]) -> bool:
    inside = set(verts)
    parent = {v: v for v in verts}

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for v in verts:
        for b in range(n):
            u = v ^ (1 << b)
            if u > v and u in inside:
                a, c = find(u), find(v)
                if a == c:
                    return False
                parent[a] = c
    return True


def edges_equal_vertices_minus_components(n: int, verts: list[int]) -> bool:
    inside = set(verts)
    edges = sum(1 for v in verts for b in range(n) if (v ^ (1 << b)) in inside) // 2
    seen: set[int] = set()
    comps = 0
    for s in verts:
        if s in seen:
            continue
        comps += 1
        seen.add(s)
        stack = [s]
        while stack:
            v = stack.pop()
            for b in range(n):
                u = v ^ (1 << b)
                if u in inside and u not in seen:
                    seen.add(u)
                    stack.append(u)
    return edges == len(verts) - comps


def check_entry(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != KEYS:
        return f"each entry must have exactly the keys {sorted(KEYS)}"
    n, forest = e["n"], e["forest"]
    if not is_int(n) or not 1 <= n <= MAX_N:
        return f"n must be an integer in 1..{MAX_N}"
    if not isinstance(forest, list) or not all(is_int(v) for v in forest):
        return "forest must be a list of integers"
    if any(not 0 <= v < (1 << n) for v in forest):
        return f"a vertex is outside 0..2^{n}-1"
    if any(forest[i] >= forest[i + 1] for i in range(len(forest) - 1)):
        return "forest must be strictly increasing (no repeats)"
    want = f"decycling(Q_{n}) <= {(1 << n) - len(forest)}"
    if e["claim"] != want:
        return f"claim {e['claim']!r} does not match {len(forest)} forest vertices (expected {want!r})"
    if not acyclic_union_find(n, forest):
        return f"Q_{n} induced on the {len(forest)} vertices has a cycle"
    if not edges_equal_vertices_minus_components(n, forest):
        return "edge/component count disagrees with the union-find test"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(), parse_float=reject_decimal, parse_constant=reject_decimal)
    except (OSError, ValueError) as exc:
        return fail(f"cannot read {path}: {exc}")
    if not isinstance(data, dict) or set(data) != {"upper_bounds"} or not isinstance(data["upper_bounds"], list):
        return fail('input must be {"upper_bounds": [...]}')
    if not data["upper_bounds"]:
        return fail("no entries")
    for i, e in enumerate(data["upper_bounds"]):
        err = check_entry(e)
        if err:
            return fail(f"entry {i}: {err}")
        print(f"verify.py: OK: {e['claim']} (induced forest of {len(e['forest'])} vertices)")
    for e in data["upper_bounds"]:
        print(f"CLAIM: decycling(Q_{e['n']}) <= {(1 << e['n']) - len(e['forest'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
