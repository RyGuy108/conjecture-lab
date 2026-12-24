"""Re-check the subset SAT records behind the upper bound R3(a) <= N(a) for a >= 34.

Run from the repo root:
    uv run python problems/rado_three_colour_b11/verify_subset.py         # subset_upper.json
    uv run python problems/rado_three_colour_b11/verify_subset.py PATH    # another record

Each run {a, n, residue, subset_size, clauses, result, cnf_sha256, lrat_sha256, lrat_bytes,
lrat_checked, ...} says: the CNF with the recorded SHA-256 is unsatisfiable, with an LRAT proof
(SHA-256 and size recorded) that check_lrat.py accepted. The proof is not committed; the
recorded command regenerates it (RESULT.md). This script checks, with its own code (no solver,
nothing from subset_sat.py or sat_upper.py), that

- a meets the hypotheses of the conjecture and n = a^3 + a^2 + 23a + 1;
- the recorded CNF is exactly CNF(S) for S = {1} together with every x <= n with
  x = residue (mod a) or 11 | x: it rebuilds that CNF here and compares SHA-256 and sizes;
- every clause of it is a clause of the full instance on {1, ..., n}: "i has a colour" for
  some i <= n, "not all of x, y, z have colour c" for some x, y, z <= n with
  a*x + 11*y = 11*z (checked by multiplying out), or the single unit clause "1 has colour 0".

So an unsatisfiable CNF(S) means the full instance is unsatisfiable, i.e. every 3-colouring of
{1, ..., n} has a monochromatic solution and R3(a) <= n. The unit clause loses nothing: the
three colours are interchangeable. Canonical clause order (the SHA-256 depends on it): the
colour clauses of S in increasing i; then for k = 1, 2, ... while a*k < n, with x = 11k, every
y in S in increasing order with y + a*k <= n and y + a*k in S, the clauses for colours 0, 1, 2
over the distinct members of {x, y, y + a*k} in increasing order; then the unit clause.
Variable 3(i - 1) + c + 1 means "i has colour c"; the header is "p cnf 3m <clauses>" with
m the largest element of S.
Exits 0 only if every run passes.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Sequence
from pathlib import Path

RECORDED = Path(__file__).with_name("subset_upper.json")
B = 11
FIELDS = {"a", "n", "residue", "subset_size", "clauses", "result", "solver", "solver_seconds",
          "cnf_sha256", "lrat_sha256", "lrat_bytes", "lrat_checked", "check_seconds"}


def gcd(m: int, n: int) -> int:
    while n:
        m, n = n, m % n
    return m


def lit(i: int, c: int) -> int:
    return 3 * (i - 1) + c + 1


def rebuild(a: int, n: int, r: int) -> tuple[str, int, int]:
    """SHA-256, clause count and |S| of CNF(S), with each clause checked as it is made.
    Two passes over the solutions (count, then hash), so that no clause list is held."""
    in_s = bytearray(n + 1)
    for x in range(1, n + 1):
        if x == 1 or x % a == r or x % B == 0:
            in_s[x] = 1
    members = [x for x in range(1, n + 1) if in_s[x]]

    def solutions():
        k = 1
        while a * k < n:
            x = B * k
            assert x <= n and in_s[x]
            step = a * k
            for y in members:
                z = y + step
                if z > n:
                    break
                if in_s[z]:
                    assert a * x + B * y == B * z and 1 <= min(x, y) and max(x, z) <= n
                    yield x, y, z
            k += 1

    count = len(members) + 3 * sum(1 for _ in solutions()) + 1
    h = hashlib.sha256()
    h.update(f"p cnf {3 * members[-1]} {count}\n".encode())
    for i in members:
        h.update(f"{lit(i, 0)} {lit(i, 1)} {lit(i, 2)} 0\n".encode())
    for x, y, z in solutions():
        ints = sorted({x, y, z})
        for c in range(3):
            h.update((" ".join(str(-lit(i, c)) for i in ints) + " 0\n").encode())
    h.update(f"{lit(1, 0)} 0\n".encode())
    return h.hexdigest(), count, len(members)


def check_fields(run: object) -> str | None:
    """Everything about a run that can be checked without rebuilding its CNF."""
    if not isinstance(run, dict) or set(run) != FIELDS:
        return f"run {run!r:.80} does not have exactly the fields {sorted(FIELDS)}"
    a, n, r = run["a"], run["n"], run["residue"]
    for key in FIELDS - {"result", "solver", "cnf_sha256", "lrat_sha256", "lrat_checked"}:
        if type(run[key]) is not int:
            return f"a = {a!r}: {key} is not an integer"
    if not (a > B and gcd(a, B) == 1 and a * a + a + B > B * B + a * B):
        return f"a = {a} is outside the conjecture's hypotheses"
    if n != a**3 + a * a + (2 * B + 1) * a + 1:
        return f"a = {a}: n = {n}, expected a^3 + a^2 + 23a + 1"
    if not 0 <= r < a:
        return f"a = {a}: residue {r} is not in [0, a)"
    if run["result"] != "UNSAT" or run["lrat_checked"] is not True:
        return f"a = {a}: not an UNSAT run with a checked LRAT proof"
    for key in ("cnf_sha256", "lrat_sha256"):
        v = run[key]
        if not (isinstance(v, str) and len(v) == 64 and set(v) <= set("0123456789abcdef")):
            return f"a = {a}: {key} is not a SHA-256"
    if run["lrat_bytes"] <= 0:
        return f"a = {a}: empty proof"
    return None


def check_cnf(run: dict) -> str | None:
    a, n, r = run["a"], run["n"], run["residue"]
    sha, count, size = rebuild(a, n, r)
    if (count, size) != (run["clauses"], run["subset_size"]):
        return (f"a = {a}: CNF(S) has {count} clauses on {size} integers, record says "
                f"{run['clauses']} on {run['subset_size']}")
    if sha != run["cnf_sha256"]:
        return f"a = {a}: rebuilt CNF(S) has SHA-256 {sha}, record says {run['cnf_sha256']}"
    return None


def main(argv: Sequence[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"verify_subset: FAIL: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    if not isinstance(record, dict) or record.get("b") != B:
        print(f"verify_subset: FAIL: {path.name} is not a record for b = {B}", file=sys.stderr)
        return 1
    runs = record.get("runs")
    if not isinstance(runs, list) or not runs:
        print(f"verify_subset: FAIL: {path.name} has no runs", file=sys.stderr)
        return 1
    # The fields of every run first: rebuilding all the CNFs takes minutes, and a wrong field already fails.
    failures = [f for f in map(check_fields, runs) if f] or [f for f in map(check_cnf, runs) if f]
    for failure in failures:
        print(f"verify_subset: FAIL: {failure}", file=sys.stderr)
    if failures:
        return 1
    shown = ", ".join(str(run["a"]) for run in runs)
    print(f"verify_subset: ok: CNF(S) is a sound sub-instance with the recorded SHA-256 "
          f"for a = {shown}")
    for run in runs:
        print(f"CLAIM: R3({run['a']}) <= {run['n']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
