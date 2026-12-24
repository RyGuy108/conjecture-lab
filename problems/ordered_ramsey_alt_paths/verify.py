"""Independently re-check the recorded lower bounds for R_ord(K_a, P_b^alt).

Run from the repo root:
    uv run python problems/ordered_ramsey_alt_paths/verify.py            # the recorded result
    uv run python problems/ordered_ramsey_alt_paths/verify.py PATH       # another input, e.g. a control

Input: JSON {"lower_bounds": [entry, ...]} with at least one entry; each entry is
    {"a": int, "b": int, "n": int, "claim": "R_ord(K_a,P_b^alt) >= n+1",
     "red_edges": [[i, j], ...]}
on vertices 1..n (1 <= i < j <= n); every other edge of K_n is blue. The check, by brute force
over all subsets with integers only:
- no a-subset of [n] spans only red edges (no red K_a);
- no increasing b-tuple v_1 < ... < v_b has all edges of P_b^alt blue, where P_b^alt is the
  path 1, b, 2, b-1, 3, ...; its edges are {t, b+1-t} for 1 <= t <= floor(b/2) and
  {b+1-t, t+1} for 1 <= t <= floor((b-1)/2) (STATEMENT.md).
Such a colouring shows R_ord(K_a, P_b^alt) >= n + 1, and the entry's claim must say exactly
that. Exit 0 only if every entry passes.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def path_edges_1based(b: int) -> list[tuple[int, int]]:
    edges = []
    for t in range(1, b // 2 + 1):
        edges.append((t, b + 1 - t))
    for t in range(1, (b - 1) // 2 + 1):
        edges.append((t + 1, b + 1 - t))
    return edges


def is_int(v: object) -> bool:
    return type(v) is int


def check_entry(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != {"a", "b", "n", "claim", "red_edges"}:
        return "entry must have exactly the keys a, b, n, claim, red_edges"
    a, b, n = e["a"], e["b"], e["n"]
    if not (is_int(a) and is_int(b) and is_int(n)) or a < 2 or b < 2 or n < 1 or n > 40:
        return "a, b, n must be integers with a >= 2, b >= 2, 1 <= n <= 40"
    want = f"R_ord(K_{a},P_{b}^alt) >= {n + 1}"
    if e["claim"] != want:
        return f"claim {e['claim']!r} should be {want!r}"
    red = [[False] * (n + 1) for _ in range(n + 1)]
    if not isinstance(e["red_edges"], list):
        return "red_edges must be a list"
    for pair in e["red_edges"]:
        if not (isinstance(pair, list) and len(pair) == 2 and all(is_int(v) for v in pair)):
            return f"bad edge {pair!r}"
        i, j = pair
        if not 1 <= i < j <= n:
            return f"edge {pair!r} is not a pair 1 <= i < j <= n"
        if red[i][j]:
            return f"edge {pair!r} listed twice"
        red[i][j] = red[j][i] = True
    for S in itertools.combinations(range(1, n + 1), a):
        if all(red[u][v] for u, v in itertools.combinations(S, 2)):
            return f"red K_{a} on {S}"
    P = path_edges_1based(b)
    if len(P) != b - 1:
        return "internal: path has the wrong number of edges"
    for S in itertools.combinations(range(1, n + 1), b):
        if not any(red[S[p - 1]][S[q - 1]] for p, q in P):
            return f"blue P_{b}^alt on {S}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return fail(f"cannot read {path}: {exc}")
    if not isinstance(data, dict) or set(data) != {"lower_bounds"}:
        return fail("top level must be {\"lower_bounds\": [...]}")
    entries = data["lower_bounds"]
    if not isinstance(entries, list) or not entries:
        return fail("lower_bounds must be a non-empty list")
    for k, e in enumerate(entries):
        err = check_entry(e)
        if err:
            return fail(f"entry {k}: {err}")
        print(f"ok: {e['claim']} (colouring of ordered K_{e['n']}: no red K_{e['a']}, "
              f"no blue P_{e['b']}^alt)")
    for e in entries:
        print(f"CLAIM: R_ord(K_{e['a']},P_{e['b']}^alt) >= {e['n'] + 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
