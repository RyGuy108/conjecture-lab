"""Check that each recorded SAT refutation was run on the right CNF (upper bounds for S_k(n)).

Run from the repo root:
    python3 problems/sumfree_partition_cyclic/verify_upper.py          # upper_bounds.json
    python3 problems/sumfree_partition_cyclic/verify_upper.py PATH     # another record

Each run {k, n, m, ...} claims: no m-element subset of Z/nZ splits into k pairwise disjoint
sum-free sets, i.e. S_k(n) <= m - 1. This script rebuilds, with its own code (not search.py),
the CNF described below, checks that its clause count and SHA-256 match the record, and that
the record says UNSAT with an LRAT proof that drat-trim's lrat-check accepted (exit 0,
"c VERIFIED"). It also checks that result.json (next to this file) holds a witness of size
m - 1 for the same (k, n), so each run pins S_k(n) = m - 1 exactly. It does not re-run the
solver or the checker (proofs stay out of the repo; RESULT.md has the commands).

CNF layout (DIMACS). N = n - 1; variable k(i-1)+c+1 means "i has colour c" (1 <= i <= N,
0 <= c < k); variable kN+i is y_i, "i is used". Clauses, in order:
  1. for i = 1..N: {-y_i, (i,0), ..., (i,k-1)};
  2. for x = 1..N, for y = x..N with z = (x+y) mod n nonzero, if the set T = {x, y, z} was not
     met before: for c = 0..k-1 the clause {-(t,c) : t in T, increasing};
  3. with K = N - m: if K = 0 the unit clauses {y_i}; if K > 0 counter variables s(i,j)
     (i = 1..N, j = 1..K) numbered kN+N+1, ... row by row, and for i = 1..N with l_i = -y_i:
     {-l_i, s(i,1)}; if i > 1 also {-s(i-1,j), s(i,j)} for j = 1..K,
     {-l_i, -s(i-1,j-1), s(i,j)} for j = 2..K, and {-l_i, -s(i-1,K)};
  4. for c = 1..k-1, i = 1..N: {-(i,c), (1,c-1), ..., (i-1,c-1)}.
Literals are written in the order listed. Header "p cnf V C", V = kN + N + N*K (K > 0).

Why UNSAT means S_k(n) < m. Suppose A = A_0 ∪ ... ∪ A_{k-1} (disjoint, sum-free parts) has
|A| >= m. Rename the parts so that the nonempty ones come first, ordered by their least element
(as an integer in 1..N). Set (i,c) true iff i is in A_c, y_i true iff i is in A, and s(i,j) true
iff at least j of y_1..y_i are false. Clause 1 holds as each used i has a colour. Clause 2 holds
because a part containing all of T would contain x, y and x + y mod n. Clause 3: at most
N - m = K of the y_i are false, so the counter clauses hold (s(i,j) is exactly "count >= j",
and count never reaches K + 1). Clause 4: if i is in A_c with c >= 1, A_{c-1} is nonempty and
its least element is below the least element of A_c, which is <= i. So every such A gives a
model, and UNSAT rules out every A of size >= m. Integers only.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("upper_bounds.json")
WITNESSES = Path(__file__).with_name("result.json")
FIELDS = {
    "k", "n", "m", "clauses", "cnf_sha256", "result", "solve_seconds", "lrat_bytes",
    "lrat_sha256", "checker", "checker_exit", "checker_out", "check_seconds", "solver",
}


def rebuild(n: int, k: int, m: int) -> tuple[int, str]:
    """Return (clause count, DIMACS text) for the layout in the docstring."""
    big = n - 1
    col = lambda i, c: k * (i - 1) + c + 1  # noqa: E731
    used = lambda i: k * big + i  # noqa: E731
    out: list[str] = []

    def emit(lits) -> None:
        out.append(" ".join(str(x) for x in lits) + " 0")

    for i in range(1, big + 1):
        emit([-used(i)] + [col(i, c) for c in range(k)])
    met: set[frozenset[int]] = set()
    for x in range(1, big + 1):
        for y in range(x, big + 1):
            z = (x + y) % n
            if z == 0:
                continue
            key = frozenset((x, y, z))
            if key in met:
                continue
            met.add(key)
            members = sorted(key)
            for c in range(k):
                emit([-col(t, c) for t in members])
    cap = big - m
    nvars = k * big + big
    if cap < 0:
        out.append("0")
    elif cap == 0:
        for i in range(1, big + 1):
            emit([used(i)])
    else:
        base = k * big + big
        s = lambda i, j: base + (i - 1) * cap + j  # noqa: E731
        nvars = base + big * cap
        for i in range(1, big + 1):
            neg = used(i)  # the literal l_i = -y_i, so -l_i = y_i
            emit([neg, s(i, 1)])
            if i > 1:
                for j in range(1, cap + 1):
                    emit([-s(i - 1, j), s(i, j)])
                for j in range(2, cap + 1):
                    emit([neg, -s(i - 1, j - 1), s(i, j)])
                emit([neg, -s(i - 1, cap)])
    for c in range(1, k):
        for i in range(1, big + 1):
            emit([-col(i, c)] + [col(j, c - 1) for j in range(1, i)])
    return len(out), f"p cnf {nvars} {len(out)}\n" + "\n".join(out) + "\n"


def witness_values() -> dict[tuple[int, int], int]:
    try:
        rows = json.loads(WITNESSES.read_text(encoding="utf-8"))["witnesses"]
        return {(r["k"], r["n"]): r["value"] for r in rows}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def check_run(run: object, values: dict[tuple[int, int], int]) -> str | None:
    if not isinstance(run, dict) or set(run) != FIELDS:
        return f"run {run!r:.80} does not have exactly the fields {sorted(FIELDS)}"
    k, n, m = run["k"], run["n"], run["m"]
    if not all(type(x) is int for x in (k, n, m, run["clauses"], run["lrat_bytes"], run["checker_exit"])):
        return f"run {run!r:.60}: k, n, m, clauses, lrat_bytes, checker_exit must be integers"
    tag = f"k = {k}, n = {n}, m = {m}"
    if k not in (2, 3) or n < 2 or not 1 <= m <= n - 1:
        return f"{tag}: out of range"
    if run["result"] != "UNSAT":
        return f"{tag}: result is {run['result']!r}, not UNSAT"
    if run["checker"] != "drat-trim lrat-check" or run["checker_exit"] != 0 or run["checker_out"] != "c VERIFIED":
        return f"{tag}: no accepted drat-trim lrat-check run recorded"
    if run["lrat_bytes"] <= 0 or not isinstance(run["lrat_sha256"], str) or len(run["lrat_sha256"]) != 64:
        return f"{tag}: proof size or hash missing"
    count, text = rebuild(n, k, m)
    if count != run["clauses"]:
        return f"{tag}: rebuilt CNF has {count} clauses, record says {run['clauses']}"
    digest = hashlib.sha256(text.encode()).hexdigest()
    if digest != run["cnf_sha256"]:
        return f"{tag}: rebuilt CNF hash {digest} differs from the record"
    if values.get((k, n)) != m - 1:
        return f"{tag}: result.json has no witness of size {m - 1} for (k, n) = ({k}, {n})"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"verify_upper: FAIL: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    runs = record.get("runs") if isinstance(record, dict) else None
    if not isinstance(runs, list) or not runs:
        print(f"verify_upper: FAIL: {path.name} has no runs", file=sys.stderr)
        return 1
    values = witness_values()
    failures = [f for f in (check_run(r, values) for r in runs) if f]
    for failure in failures:
        print(f"verify_upper: FAIL: {failure}", file=sys.stderr)
    if failures:
        return 1
    print(f"verify_upper: OK: {len(runs)} refuted CNFs rebuilt and matched ({path.name})")
    for run in runs:
        print(f"CLAIM: S_{run['k']}({run['n']}) <= {run['m'] - 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
