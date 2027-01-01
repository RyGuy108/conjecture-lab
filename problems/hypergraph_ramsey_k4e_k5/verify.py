"""Re-check lower bounds R(K4^(3)-e, K5^(3); 3) >= n + 1 from recorded colourings.

Run from the repo root:
    uv run python problems/hypergraph_ramsey_k4e_k5/verify.py            # result.json
    uv run python problems/hypergraph_ramsey_k4e_k5/verify.py PATH       # another input

Input: JSON {"colourings": [entry, ...]} (non-empty), each entry
    {"n": int, "claim": "R(K4-e,K5;3) >= <n+1>", "red": [[a, b, c], ...]}
with 0 <= a < b < c < n and no triple listed twice; every other triple of {0..n-1} is blue.

An entry is accepted only if (1) every 4-subset of {0..n-1} contains at most 2 red triples
(so no red K4^(3)-e, which is 3 triples on 4 vertices) and (2) every 5-subset contains at
least one red triple (so no blue K5^(3)). Brute force over all 4- and 5-subsets with plain
integer counts; nothing is imported from search.py or other code in problems/.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
NMAX = 40


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def no_floats(text: str) -> object:
    raise ValueError(f"float {text} in input")


def check_entry(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != {"n", "claim", "red"}:
        return "entry keys must be exactly n, claim, red"
    n, red = e["n"], e["red"]
    if type(n) is not int or not 5 <= n <= NMAX:
        return f"bad n {n!r}"
    if e["claim"] != f"R(K4-e,K5;3) >= {n + 1}":
        return f"claim {e['claim']!r} does not match n = {n}"
    if not isinstance(red, list):
        return "red must be a list"
    # colour[a][b][c] = 1 if the triple {a, b, c} (a < b < c) is red
    colour = [[[0] * n for _ in range(n)] for _ in range(n)]
    for t in red:
        if not isinstance(t, list) or len(t) != 3 or any(type(x) is not int for x in t):
            return f"bad triple {t!r}"
        a, b, c = t
        if not 0 <= a < b < c < n:
            return f"triple {t} not increasing in 0..{n - 1}"
        if colour[a][b][c]:
            return f"triple {t} listed twice"
        colour[a][b][c] = 1

    for a in range(n):
        for b in range(a + 1, n):
            for c in range(b + 1, n):
                for d in range(c + 1, n):
                    k = colour[a][b][c] + colour[a][b][d] + colour[a][c][d] + colour[b][c][d]
                    if k >= 3:
                        return f"red K4^(3)-e: 4-set {[a, b, c, d]} has {k} red triples"
    for a in range(n):
        for b in range(a + 1, n):
            for c in range(b + 1, n):
                for d in range(c + 1, n):
                    for f in range(d + 1, n):
                        s = (colour[a][b][c] + colour[a][b][d] + colour[a][b][f]
                             + colour[a][c][d] + colour[a][c][f] + colour[a][d][f]
                             + colour[b][c][d] + colour[b][c][f] + colour[b][d][f]
                             + colour[c][d][f])
                        if s == 0:
                            return f"blue K5^(3) on {[a, b, c, d, f]}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(), parse_float=no_floats)
    except (OSError, ValueError) as exc:
        return fail(f"cannot read {path}: {exc}")
    if (not isinstance(data, dict) or not isinstance(data.get("colourings"), list)
            or not data["colourings"]):
        return fail("input must be an object with a non-empty list 'colourings'")
    for i, e in enumerate(data["colourings"]):
        err = check_entry(e)
        if err is not None:
            return fail(f"entry {i}: {err}")
    for e in data["colourings"]:
        print(f"verify.py: OK: n = {e['n']}, {len(e['red'])} red triples, "
              f"so R(K4-e,K5;3) >= {e['n'] + 1}")
        print(f"CLAIM: R(K4-e,K5;3) >= {e['n'] + 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
