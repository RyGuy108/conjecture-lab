"""Check the recorded UNSAT certificates for upper bounds R_ord(G_row) <= n.

Run from the repo root:
    uv run python problems/ordered_ramsey_five_vertex/verify_unsat.py          # unsat.json
    uv run python problems/ordered_ramsey_five_vertex/verify_unsat.py PATH

Input: JSON {"unsat": [entry, ...]} (non-empty), each entry
    {"row": int, "n": int, "claim": "R_ord(G<row>) <= <n>", "cnf_vars": int,
     "cnf_clauses": int, "cnf_sha256": hex, "lrat_sha256": hex, "lrat_bytes": int,
     "lrat_checks": [str, ...] (non-empty)}

This script rebuilds, with its own code (not search.py), the DIMACS text of the CNF below and
requires its variable count, clause count and SHA-256 to equal the record. If the environment
variable ORD5_LRAT_DIR names a folder holding G<row>_N<n>.lrat, it also checks that file's
size and SHA-256 against the record. The proofs are too large for the repo; RESULT.md says
where they are and which LRAT checkers accepted them (the lrat_checks field).

The CNF: vertices 0..n-1; x(i,j) for i < j is variable 1 + the rank of (i,j) in
lexicographic order, i.e. i*n - i*(i+1)/2 + (j - i); true means red. For every 5-subset
t_1 < ... < t_5 in lexicographic order, two clauses: the disjunction of x(t_a, t_b) over the
edges (a, b) of G_row in lexicographic order, then the disjunction of their negations; last,
the unit clause x(0, 1).
Why UNSAT proves R_ord(G_row) <= n: a 2-colouring of ordered K_n with no monochromatic copy
of G_row gives an assignment satisfying every 5-subset pair of clauses (some pattern edge is
red and some is blue). Swapping the two colours keeps that property, so one such colouring
has edge {0, 1} red and also satisfies the unit clause. So UNSAT means every colouring of
ordered K_n has a monochromatic copy.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("unsat.json")
KEYS = {"row", "n", "claim", "cnf_vars", "cnf_clauses", "cnf_sha256", "lrat_sha256",
        "lrat_bytes", "lrat_checks"}

C5 = [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5)]
GRAPHS = {
    1: ([(1, 2), (2, 3), (3, 4), (4, 5)], [5, 3, 1, 2, 4]),
    5: (C5, [1, 3, 5, 4, 2]),
    6: (C5 + [(2, 5)], [1, 2, 5, 4, 3]),
    7: ([(1, 2), (1, 3), (1, 4), (1, 5)], [2, 1, 3, 4, 5]),
}


def pattern(row: int) -> list[tuple[int, int]]:
    base, p = GRAPHS[row]
    return sorted({(min(p[u - 1], p[v - 1]), max(p[u - 1], p[v - 1])) for u, v in base})


def five_subsets(n: int):
    out = []

    def rec(prefix: tuple[int, ...], start: int) -> None:
        if len(prefix) == 5:
            out.append(prefix)
            return
        for v in range(start, n - (4 - len(prefix))):
            rec(prefix + (v,), v + 1)

    rec((), 0)
    return out


def dimacs(n: int, row: int) -> tuple[int, int, bytes]:
    def x(i: int, j: int) -> int:
        return i * n - i * (i + 1) // 2 + (j - i)

    pat = pattern(row)
    lines = []
    for t in five_subsets(n):
        lits = [x(t[a - 1], t[b - 1]) for a, b in pat]
        lines.append(" ".join(str(v) for v in lits) + " 0")
        lines.append(" ".join(str(-v) for v in lits) + " 0")
    lines.append(f"{x(0, 1)} 0")
    nvars = n * (n - 1) // 2
    text = f"p cnf {nvars} {len(lines)}\n" + "\n".join(lines) + "\n"
    return nvars, len(lines), text.encode("ascii")


def is_hex64(h: object) -> bool:
    return isinstance(h, str) and len(h) == 64 and all(c in "0123456789abcdef" for c in h)


def fail(msg: str) -> int:
    print(f"verify_unsat.py: FAIL: {msg}", file=sys.stderr)
    return 1


def file_sha(path: Path) -> tuple[int, str]:
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
            size += len(block)
    return size, h.hexdigest()


def check_entry(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != KEYS:
        return f"entry keys must be {sorted(KEYS)}"
    for k in ("row", "n", "cnf_vars", "cnf_clauses", "lrat_bytes"):
        if type(e[k]) is not int:
            return f"{k} must be an integer"
    row, n = e["row"], e["n"]
    if row not in GRAPHS or not 5 <= n <= 60:
        return f"bad row or n: {row}, {n}"
    if e["claim"] != f"R_ord(G{row}) <= {n}":
        return f"claim {e['claim']!r} does not match row {row}, n {n}"
    if not is_hex64(e["cnf_sha256"]) or not is_hex64(e["lrat_sha256"]):
        return "hashes must be 64 lower-case hex digits"
    if e["lrat_bytes"] <= 0:
        return "lrat_bytes must be positive"
    checks = e["lrat_checks"]
    if not isinstance(checks, list) or not checks or not all(
            isinstance(c, str) and c.strip() for c in checks):
        return "lrat_checks must name at least one checker run"
    nv, nc, text = dimacs(n, row)
    if (nv, nc) != (e["cnf_vars"], e["cnf_clauses"]):
        return f"CNF size {(nv, nc)} != recorded {(e['cnf_vars'], e['cnf_clauses'])}"
    if hashlib.sha256(text).hexdigest() != e["cnf_sha256"]:
        return "rebuilt CNF has a different SHA-256"
    d = os.environ.get("ORD5_LRAT_DIR")
    if d:
        p = Path(d).joinpath(f"G{row}_N{n}.lrat")
        if p.exists():
            size, h = file_sha(p)
            if (size, h) != (e["lrat_bytes"], e["lrat_sha256"]):
                return f"{p} does not match the recorded size and SHA-256"
            print(f"verify_unsat.py: proof file {p} matches the record")
    return None


def reject_decimal(text: str) -> None:
    raise ValueError(f"non-integer number {text!r}")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(Path(path).read_text(), parse_float=reject_decimal)
    except (OSError, ValueError) as err:
        return fail(f"cannot read {path}: {err}")
    if not isinstance(data, dict) or set(data) != {"unsat"}:
        return fail("top level must be {\"unsat\": [...]}")
    entries = data["unsat"]
    if not isinstance(entries, list) or not entries:
        return fail("unsat must be a non-empty list")
    for e in entries:
        msg = check_entry(e)
        if msg:
            return fail(msg)
        print(f"verify_unsat.py: OK {e['claim']} (CNF rebuilt and matches; "
              f"LRAT checked by: {'; '.join(e['lrat_checks'])})")
    for e in entries:
        print(f"CLAIM: R_ord(G{e['row']}) <= {e['n']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
