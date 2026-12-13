"""Check the recorded UNSAT certificates for R_ord(K_a, P_b^alt) <= n (upper bounds).

Run from the repo root:
    uv run python problems/ordered_ramsey_alt_paths/verify_unsat.py          # unsat.json
    uv run python problems/ordered_ramsey_alt_paths/verify_unsat.py PATH

Input: JSON {"unsat": [entry, ...]}, each entry
    {"a", "b", "n": int, "claim": "R_ord(K_a,P_b^alt) <= n", "encoding": "dp",
     "cnf_vars", "cnf_clauses": int, "cnf_sha256", "lrat_sha256": hex str,
     "lrat_bytes": int, "lrat_checks": [str, ...] (non-empty)}

What this script checks: it rebuilds, with its own code (not search.py), the DIMACS text of
the CNF described below, and requires its variable count, clause count and SHA-256 to equal
the record, and the claim to say exactly R_ord(K_a,P_b^alt) <= n. If the environment
variable ORD_RAMSEY_LRAT_DIR names a folder holding K{a}_P{b}_N{n}_dp.lrat, it also checks
that file's SHA-256 against the record (the proofs are too large for the repo; RESULT.md says
where they are and which LRAT checkers accepted them, the `lrat_checks` field).

The CNF (vertices 0..n-1; x(i,j) for i < j is variable 1 + the rank of (i,j) in
lexicographic order; true = blue):
 1. for each a-subset S in lexicographic order: the clause of x over the pairs of S in
    lexicographic order (no red K_a);
 2. for m = 3..b, with the start side LEFT iff b - m is even: for each i, then each
    j >= i + m - 1: unless m = b, a fresh variable A_m(i,j) (numbered consecutively in this
    order); for each k = i+1..j-1 whose sub-interval (k,j) (LEFT) or (i,k) (RIGHT) has at
    least m-1 vertices: the clause  -x(i,j) -A_{m-1}(sub) [+A_m(i,j) unless m = b],
    where A_2 = x.
Why UNSAT proves the bound: given a colouring with no red K_a and no blue P_b^alt, set
A_m(i,j) true iff there is a blue path on m vertices v_1, ..., v_m inside [i,j] following
the alternating pattern that starts at the side's end (LEFT: v_1 = i, v_2 = j, then
v_3 = k > i, inward; RIGHT: v_1 = j, v_2 = i, ...). Clauses 1 hold; each clause of 2 holds
because the edge {i,j} followed by the sub-path is such a path on m vertices; the top-level
clauses hold because a blue path at level b is a blue copy of P_b^alt (pattern 0, b-1, 1,
b-2, ... on the chosen vertices). So a good colouring gives a model, and UNSAT means every
colouring of ordered K_n has a red K_a or a blue P_b^alt.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("unsat.json")
KEYS = {"a", "b", "n", "claim", "encoding", "cnf_vars", "cnf_clauses", "cnf_sha256",
        "lrat_sha256", "lrat_bytes", "lrat_checks"}


def fail(msg: str) -> int:
    print(f"verify_unsat.py: FAIL: {msg}", file=sys.stderr)
    return 1


def subsets(n: int, r: int, start: int = 0):
    if r == 0:
        yield ()
        return
    for v in range(start, n - r + 1):
        for rest in subsets(n, r - 1, v + 1):
            yield (v,) + rest


def dimacs(n: int, a: int, b: int) -> tuple[int, int, bytes]:
    edge = {}
    for i in range(n):
        for j in range(i + 1, n):
            edge[i, j] = len(edge) + 1
    nvars = len(edge)
    lines = []
    for S in subsets(n, a):
        lits = [edge[S[p], S[q]] for p in range(a) for q in range(p + 1, a)]
        lines.append(" ".join(str(v) for v in lits) + " 0")
    below = dict(edge)  # A_2
    for m in range(3, b + 1):
        left_start = (b - m) % 2 == 0
        here = {}
        for i in range(n):
            for j in range(i + m - 1, n):
                head = 0
                if m < b:
                    nvars += 1
                    head = nvars
                    here[i, j] = head
                for k in range(i + 1, j):
                    lo, hi = (k, j) if left_start else (i, k)
                    if hi - lo + 1 < m - 1:
                        continue
                    lits = [-edge[i, j], -below[lo, hi]] + ([head] if head else [])
                    lines.append(" ".join(str(v) for v in lits) + " 0")
        below = here
    text = f"p cnf {nvars} {len(lines)}\n" + "\n".join(lines) + "\n"
    return nvars, len(lines), text.encode("ascii")


def check_entry(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != KEYS:
        return f"entry must have exactly the keys {sorted(KEYS)}"
    a, b, n = e["a"], e["b"], e["n"]
    if not all(type(v) is int for v in (a, b, n, e["cnf_vars"], e["cnf_clauses"], e["lrat_bytes"])):
        return "a, b, n, cnf_vars, cnf_clauses, lrat_bytes must be integers"
    if not (2 <= a <= 6 and 3 <= b <= 12 and b <= n <= 30):
        return "a, b, n out of the supported range"
    if e["encoding"] != "dp":
        return "only the dp encoding is supported"
    want = f"R_ord(K_{a},P_{b}^alt) <= {n}"
    if e["claim"] != want:
        return f"claim {e['claim']!r} should be {want!r}"
    if not (isinstance(e["lrat_checks"], list) and e["lrat_checks"]
            and all(isinstance(s, str) and s for s in e["lrat_checks"])):
        return "lrat_checks must be a non-empty list of strings"
    for key in ("cnf_sha256", "lrat_sha256"):
        h = e[key]
        if not (isinstance(h, str) and len(h) == 64 and all(c in "0123456789abcdef" for c in h)):
            return f"{key} must be 64 lower-case hex digits"
    nvars, ncl, text = dimacs(n, a, b)
    if (nvars, ncl) != (e["cnf_vars"], e["cnf_clauses"]):
        return f"rebuilt CNF has {nvars} vars, {ncl} clauses; record says {e['cnf_vars']}, {e['cnf_clauses']}"
    if hashlib.sha256(text).hexdigest() != e["cnf_sha256"]:
        return "rebuilt CNF has a different SHA-256 from the record"
    d = os.environ.get("ORD_RAMSEY_LRAT_DIR")
    if d:
        p = Path(d).joinpath(f"K{a}_P{b}_N{n}_dp.lrat")
        if p.is_file():
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    h.update(block)
            if h.hexdigest() != e["lrat_sha256"] or p.stat().st_size != e["lrat_bytes"]:
                return f"{p} does not match the recorded proof hash or size"
            print(f"  proof file {p} matches the record")
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return fail(f"cannot read {path}: {exc}")
    if not isinstance(data, dict) or set(data) != {"unsat"}:
        return fail("top level must be {\"unsat\": [...]}")
    entries = data["unsat"]
    if not isinstance(entries, list) or not entries:
        return fail("unsat must be a non-empty list")
    for k, e in enumerate(entries):
        err = check_entry(e)
        if err:
            return fail(f"entry {k}: {err}")
        print(f"ok: {e['claim']}: CNF rebuilt and matches the record; LRAT checked by "
              + "; ".join(e["lrat_checks"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
