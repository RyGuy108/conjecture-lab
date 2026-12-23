"""Check the recorded UNSAT certificates for upper bounds R_ord(H1, H2) <= n.

Run from the repo root:
    uv run python problems/ordered_ramsey_k4_minus_edge/verify_unsat.py          # unsat.json
    uv run python problems/ordered_ramsey_k4_minus_edge/verify_unsat.py PATH

Input: JSON {"unsat": [entry, ...]} (non-empty), each entry either diagonal,
    {"ordering": "D<ab>", "n": int, "claim": "R_ord(D<ab>, D<ab>) <= <n>",
     "split_edges": [[i, j], ...] (1-based, possibly empty, no repeats),
     "cubes": [{"cube": m, "cnf_sha256": hex, "lrat_sha256": hex, "lrat_bytes": int}, ...],
     "lrat_checks": [str, ...] (non-empty)}
or off-diagonal, with "red_avoids": "D<ab>", "blue_avoids": "D<cd>" (two different orderings)
in place of "ordering" and claim "R_ord(D<ab>, D<cd>) <= <n>", the other keys the same;
with exactly one cube for each m = 0 .. 2^k - 1 in order, k = len(split_edges).

This script rebuilds, with its own code (not search.py), the DIMACS text of every cube CNF and
requires its SHA-256 to equal the record. If the environment variable K4E_LRAT_DIR names a
folder holding <ordering>_N<n>_c<m>.lrat (off-diagonal: <red>_<blue>_N<n>_c<m>.lrat), it also checks each such file's size and SHA-256
against the record. The proofs stay outside the repo; RESULT.md says how to rebuild them and
which LRAT checkers accepted them (the lrat_checks field).

The CNF: vertices 0..n-1; x(i, j) for i < j is variable 1 + the rank of (i, j) in lexicographic
order (true = red). For every 4-subset t_0 < t_1 < t_2 < t_3 in lexicographic order, two
clauses, each over the edges (p, q) of its pattern (0-based positions, lexicographic, all pairs
but the missing one): the disjunction of -x(t_p, t_q) over the red-avoided pattern, then the
disjunction of x(t_p, t_q) over the blue-avoided pattern. A diagonal entry then has the unit
clause x(0, 1); an off-diagonal entry has none. Cube m then adds, for each split edge s_t = {i, j} in order, the unit
clause x(i-1, j-1) if bit t of m is 1, else -x(i-1, j-1). The header is "p cnf V C".

Why the cubes prove R_ord(D<ab>) <= n: a red/blue colouring of the ordered K_n with no
monochromatic copy of D<ab> satisfies both clauses of every 4-subset. Swapping the colours keeps
that, so some such colouring has {0, 1} red and satisfies the unit clause too. Its colours on
the split edges are one of the 2^k sign patterns, i.e. it satisfies one cube CNF. So if every
cube CNF is UNSAT, no such colouring exists. For an off-diagonal entry no symmetry is used:
a colouring with no red D<ab> and no blue D<cd> satisfies both clauses of every 4-subset and
one cube's units directly.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("unsat.json")
NAMES = ("D12", "D13", "D14", "D23", "D24", "D34")
KEYS = {"ordering", "n", "claim", "split_edges", "cubes", "lrat_checks"}
OFF_KEYS = {"red_avoids", "blue_avoids", "n", "claim", "split_edges", "cubes", "lrat_checks"}
CUBE_KEYS = {"cube", "cnf_sha256", "lrat_sha256", "lrat_bytes"}


def edges0(name: str) -> list[tuple[int, int]]:
    gap = (int(name[1]) - 1, int(name[2]) - 1)
    return [(p, q) for p in range(4) for q in range(p + 1, 4) if (p, q) != gap]


def base_text(name: str, n: int, blue: str | None = None) -> tuple[int, list[str]]:
    red_pat = edges0(name)
    blue_pat = edges0(blue if blue is not None else name)

    def x(i: int, j: int) -> int:
        return i * n - i * (i + 1) // 2 + (j - i)

    lines = []
    for a in range(n):
        for b in range(a + 1, n):
            for c in range(b + 1, n):
                for d in range(c + 1, n):
                    t = (a, b, c, d)
                    lines.append(" ".join(str(-x(t[p], t[q])) for p, q in red_pat) + " 0\n")
                    lines.append(" ".join(str(x(t[p], t[q])) for p, q in blue_pat) + " 0\n")
    if blue is None or blue == name:
        lines.append(f"{x(0, 1)} 0\n")
    return n * (n - 1) // 2, lines


def cube_cnf(nvars: int, lines: list[str], n: int, split: list[list[int]], m: int) -> bytes:
    units = []
    for t, (i, j) in enumerate(split):
        v = (i - 1) * n - (i - 1) * i // 2 + (j - i)
        units.append(f"{v if (m >> t) & 1 else -v} 0\n")
    body = lines + units
    return (f"p cnf {nvars} {len(body)}\n" + "".join(body)).encode("ascii")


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
    if isinstance(e, dict) and set(e) == KEYS:
        name = blue = e["ordering"]
        label = name
    elif isinstance(e, dict) and set(e) == OFF_KEYS:
        name, blue = e["red_avoids"], e["blue_avoids"]
        if name == blue:
            return "an off-diagonal entry needs two different orderings"
        label = f"{name}_{blue}"
    else:
        return f"entry keys must be {sorted(KEYS)} or {sorted(OFF_KEYS)}"
    n, split, cubes = e["n"], e["split_edges"], e["cubes"]
    if name not in NAMES or blue not in NAMES:
        return f"unknown ordering {name!r} or {blue!r}"
    if type(n) is not int or not 5 <= n <= 30:
        return f"bad n {n!r}"
    if e["claim"] != f"R_ord({name}, {blue}) <= {n}":
        return f"claim {e['claim']!r} does not match {name}, {blue}, n = {n}"
    if not isinstance(split, list) or len(split) > 12:
        return "split_edges must be a list of at most 12 edges"
    seen = set()
    for s in split:
        if (not isinstance(s, list) or len(s) != 2 or any(type(v) is not int for v in s)
                or not 1 <= s[0] < s[1] <= n or tuple(s) in seen):
            return f"bad split edge {s!r}"
        seen.add(tuple(s))
    checks = e["lrat_checks"]
    if not isinstance(checks, list) or not checks or not all(
            isinstance(c, str) and c.strip() for c in checks):
        return "lrat_checks must name at least one checker run"
    if not isinstance(cubes, list) or len(cubes) != 2 ** len(split):
        return f"need exactly {2 ** len(split)} cubes, one per sign pattern"
    nvars, lines = base_text(name, n, blue)
    d = os.environ.get("K4E_LRAT_DIR")
    for m, c in enumerate(cubes):
        if not isinstance(c, dict) or set(c) != CUBE_KEYS:
            return f"cube keys must be {sorted(CUBE_KEYS)}"
        if type(c["cube"]) is not int or c["cube"] != m:
            return f"cube {m} out of order or missing"
        if not is_hex64(c["cnf_sha256"]) or not is_hex64(c["lrat_sha256"]):
            return "hashes must be 64 lower-case hex digits"
        if type(c["lrat_bytes"]) is not int or c["lrat_bytes"] <= 0:
            return "lrat_bytes must be a positive integer"
        text = cube_cnf(nvars, lines, n, split, m)
        if hashlib.sha256(text).hexdigest() != c["cnf_sha256"]:
            return f"cube {m}: rebuilt CNF has a different SHA-256"
        if d:
            p = Path(d).joinpath(f"{label}_N{n}_c{m}.lrat")
            if p.exists():
                if file_sha(p) != (c["lrat_bytes"], c["lrat_sha256"]):
                    return f"{p} does not match the recorded size and SHA-256"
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
        print(f"verify_unsat.py: OK {e['claim']} ({len(e['cubes'])} cube CNF(s) rebuilt and "
              f"matched; LRAT checked by: {'; '.join(e['lrat_checks'])})")
    for e in entries:
        red = e["ordering"] if "ordering" in e else e["red_avoids"]
        blue = e["ordering"] if "ordering" in e else e["blue_avoids"]
        print(f"CLAIM: R_ord({red},{blue}) <= {e['n']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
