"""Independently re-check the recorded C4-free subgraphs of hypercubes Q_n.

Run from the repo root:
    uv run python problems/q8_c4_free_extremal/verify.py            # the recorded result
    uv run python problems/q8_c4_free_extremal/verify.py PATH       # another input, e.g. a control

Input: JSON {"entries": [{"n": int, "size": int, "edges": [[u, v], ...]}, ...]}. Vertices of
Q_n are the integers 0 .. 2^n - 1; u and v are adjacent when u XOR v is a power of two.

For every entry this checks, with integers only, that 1 <= n <= 10, every edge is a pair of
two distinct vertices of Q_n differing in exactly one bit, no edge appears twice (in either
orientation), the number of edges equals "size", and no square of Q_n (x, x+e_i, x+e_j,
x+e_i+e_j with bits i, j of x zero) has all four of its edges in the set. Every 4-cycle of
Q_n is such a square, so this is exactly the C4-free condition. Exit 0 only if every entry
passes and there is at least one entry.

Independent of search.py: no code from problems/ is imported.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def is_int(x: object) -> bool:
    return type(x) is int  # rejects bool and float


def check_entry(entry: object) -> str | None:
    """Return None if the entry is a valid C4-free subgraph of Q_n, else a reason."""
    if not isinstance(entry, dict):
        return "entry is not an object"
    n, size, edges = entry.get("n"), entry.get("size"), entry.get("edges")
    if not is_int(n) or not 1 <= n <= 10:
        return f"bad n {n!r}"
    if not is_int(size) or size < 0:
        return f"bad size {size!r}"
    if not isinstance(edges, list):
        return "edges is not a list"
    nv = 1 << n
    seen: set[tuple[int, int]] = set()
    for e in edges:
        if not isinstance(e, list) or len(e) != 2 or not all(is_int(t) for t in e):
            return f"bad edge {e!r}"
        u, v = e
        if not (0 <= u < nv and 0 <= v < nv):
            return f"vertex out of range in {e!r}"
        d = u ^ v
        if d == 0 or d & (d - 1) != 0:
            return f"{e!r} is not an edge of Q_{n}"
        key = (min(u, v), max(u, v))
        if key in seen:
            return f"duplicate edge {e!r}"
        seen.add(key)
    if len(seen) != size:
        return f"stated size {size} but {len(seen)} edges"
    for x in range(nv):
        for i in range(n):
            if x >> i & 1:
                continue
            for j in range(i + 1, n):
                if x >> j & 1:
                    continue
                a, b = x | 1 << i, x | 1 << j
                c = a | b
                if (x, a) in seen and (x, b) in seen and (a, c) in seen and (b, c) in seen:
                    return f"4-cycle {x}, {a}, {c}, {b}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"FAIL: cannot read {path}: {exc}")
        return 1
    entries = data.get("entries") if isinstance(data, dict) else None
    if not isinstance(entries, list) or not entries:
        print("FAIL: no entries")
        return 1
    for k, entry in enumerate(entries):
        reason = check_entry(entry)
        if reason is not None:
            print(f"FAIL: entry {k}: {reason}")
            return 1
        print(f"ok: Q_{entry['n']} subgraph with {entry['size']} edges and no 4-cycle")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
