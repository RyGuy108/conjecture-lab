"""Independently re-check the claimed result: upper bounds on Turán numbers T(n,k,r).

T(n,k,r) is the least number of r-subsets of an n-set such that every k-subset contains at
least one of them (Sidorenko, arXiv:2009.12955: the least number of edges of an n-vertex
r-graph with independence number < k). A family of b such r-subsets proves T(n,k,r) <= b.

Run from the repo root:
    uv run python problems/turan_four_uniform_small/verify.py            # the recorded result
    uv run python problems/turan_four_uniform_small/verify.py PATH       # another input, e.g. a control

Input: {"upper_bounds": [{"n": 16, "k": 7, "r": 4, "claim": "T(16,7,4) <= 107",
"blocks": [[1, 2, 3, 4], ...]}, ...]} with vertices 1..n. Each block must be a strictly
increasing list of r distinct vertices, no block may repeat, the number of blocks must equal
the bound in the claim, and every k-subset of 1..n must contain some block. The check goes
through every k-subset by itertools.combinations and looks up each of its r-subsets; it uses
no code from this folder and only integers.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"n", "k", "r", "claim", "blocks"}
MAX_SUBSETS = 5_000_000


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def reject_decimal(text: str) -> None:
    raise ValueError(f"non-integer number {text!r}")


def is_int(x: object) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def check_entry(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != KEYS:
        return f"each entry must have exactly the keys {sorted(KEYS)}"
    n, k, r, blocks = e["n"], e["k"], e["r"], e["blocks"]
    if not (is_int(n) and is_int(k) and is_int(r)):
        return "n, k, r must be integers"
    if not 1 <= r <= k <= n:
        return f"need 1 <= r <= k <= n, got n={n}, k={k}, r={r}"
    if not isinstance(blocks, list):
        return "blocks must be a list"
    if e["claim"] != f"T({n},{k},{r}) <= {len(blocks)}":
        return f"claim {e['claim']!r} does not match n={n}, k={k}, r={r} and {len(blocks)} blocks"
    family = set()
    for b in blocks:
        if not isinstance(b, list) or len(b) != r or not all(is_int(x) for x in b):
            return f"block {b!r} is not a list of {r} integers"
        if any(not 1 <= x <= n for x in b):
            return f"block {b} has a vertex outside 1..{n}"
        if any(b[i] >= b[i + 1] for i in range(r - 1)):
            return f"block {b} is not strictly increasing"
        t = tuple(b)
        if t in family:
            return f"block {b} listed twice"
        family.add(t)
    total = 1
    for i in range(k):
        total = total * (n - i) // (i + 1)
    if total > MAX_SUBSETS:
        return f"C({n},{k}) = {total} k-subsets is more than this script checks"
    for kset in itertools.combinations(range(1, n + 1), k):
        if not any(sub in family for sub in itertools.combinations(kset, r)):
            return f"the {k}-subset {list(kset)} contains no block"
    print(f"verify.py: OK T({n},{k},{r}) <= {len(blocks)} ({total} {k}-subsets checked)")
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(Path(path).read_text(), parse_float=reject_decimal)
    except (OSError, ValueError) as err:
        return fail(f"cannot read {path}: {err}")
    if not isinstance(data, dict) or set(data) != {"upper_bounds"}:
        return fail('top level must be {"upper_bounds": [...]}')
    entries = data["upper_bounds"]
    if not isinstance(entries, list) or not entries:
        return fail("upper_bounds must be a non-empty list")
    seen = set()
    for e in entries:
        err = check_entry(e)
        if err:
            return fail(err)
        key = (e["n"], e["k"], e["r"])
        if key in seen:
            return fail(f"T{key} appears twice")
        seen.add(key)
    for e in entries:
        print(f"CLAIM: T({e['n']},{e['k']},{e['r']}) <= {len(e['blocks'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
