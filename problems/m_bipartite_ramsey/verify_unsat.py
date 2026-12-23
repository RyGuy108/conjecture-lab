"""Check the recorded UNSAT certificates for upper bounds "K_{m,n} is forced" (BR_m <= n).

Run from the repo root:
    python3 problems/m_bipartite_ramsey/verify_unsat.py          # unsat.json
    python3 problems/m_bipartite_ramsey/verify_unsat.py PATH

Input: JSON {"unsat": [entry, ...]} (non-empty), each entry
    {"id": str, "m": int, "n": int, "s": int, "t": int, "encoding": "dd"|"dc"|"cd"|"cc",
     "claim": "K_{m,n} forced for (K_{s,s}, K_{t,t})", "cnf_vars": int, "cnf_clauses": int,
     "cnf_sha256": hex, "lrat_sha256": hex, "lrat_bytes": int, "lrat_checks": [str, ...]}

This script rebuilds, with its own code (not search.py), the DIMACS text of the CNF below and
requires its variable count, clause count and SHA-256 to equal the record. If the environment
variable BRM_LRAT_DIR names a folder holding br<m>_<n>_<s><t><encoding>.lrat, it also checks
that file's size and SHA-256. The proofs are kept outside the repo; the lrat_checks field says
which LRAT checkers accepted each one: drat-trim's lrat-check (an established checker; see
drat_trim_lrat_check.log) and this repo's own lrat_check.c. This script does not run a checker.

The CNF. Primary variables v(a, b) = a*n + b + 1 for rows a in [0, m), columns b in [0, n);
true means edge (a, b) is red. Fresh variables are numbered m*n + 1, m*n + 2, ... in the order
they are first needed below. Clauses, in this order:
1. Red part (k = s), then blue part (k = t); a part is skipped when k > m or k > n. Let L(a, b)
   be the literal "edge (a, b) is NOT the part's colour" (-v for red, +v for blue). For every
   k-subset R of rows in lexicographic order:
   - encoding letter 'd': for every k-subset C of columns in lexicographic order, the clause
     [L(a, b) for a in R for b in C] (a outer, b inner);
   - encoding letter 'c': fresh y_b for b = 0..n-1, each followed at once by its clause
     [L(a, b) for a in R] + [y_b]; then, if n > k - 1, Sinz's sequential counter for
     "at most k-1 of y_0..y_{n-1}" with fresh registers S[i][j] (i = 0..n-2, j = 0..k-2,
     allocated row by row before any of its clauses): [-y_0, S00]; [-S0j] for j >= 1; for
     i = 1..n-2: [-y_i, Si0], [-S(i-1)0, Si0], then for j >= 1 [-y_i, -S(i-1)(j-1), Sij] and
     [-S(i-1)j, Sij], then [-y_i, -S(i-1)(k-2)]; last [-y_(n-1), -S(n-2)(k-2)].
2. Lexicographic order u <= v of 0/1 vectors (position 0 most significant) for u = row a,
   v = row a+1 (a = 0..m-2, vectors over b), then u = column b, v = column b+1 (b = 0..n-2,
   vectors over a). For positions i = 0..len-1, with e(-1) absent: the clause
   [-e(i-1)] + [-u_i, v_i]; then if i < len-1 a fresh e(i) and the clauses [-e(i), e(i-1)]
   (only if e(i-1) exists), [-e(i), -u_i, v_i], [-e(i), u_i, -v_i],
   [-e(i-1)] + [u_i, v_i, e(i)], [-e(i-1)] + [-u_i, -v_i, e(i)] (the [-e(i-1)] part only if
   e(i-1) exists).
Header "p cnf V C", one clause per line ending " 0", final newline.

Why UNSAT proves K_{m,n} is forced. Suppose K_{m,n} has a colouring with no red K_{s,s} and
no blue K_{t,t}. Part 1 is satisfied: a 'd' clause fails only when R x C is all one colour,
a k x k monochromatic copy; with 'c', set y_b true exactly when R x {b} is all the part's
colour; at most k-1 columns qualify (k of them would give a copy), so the counter's clauses
can be satisfied (Sinz 2005: they are satisfiable exactly when at most k-1 of the y are true,
the registers then holding prefix counts). Permuting rows and permuting columns keeps the
colouring good, and some combination of the two puts the 0/1 matrix in doubly
lexicographic order (rows non-decreasing and columns non-decreasing; Lubiw, SIAM J. Comput.
16 (1987); Flener et al., CP 2002). Part 2's clauses hold for such a matrix with e(i) set to
"u and v agree on positions 0..i". So the CNF would be satisfiable; UNSAT rules this out.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("unsat.json")
KEYS = {"id", "m", "n", "s", "t", "encoding", "claim", "cnf_vars", "cnf_clauses",
        "cnf_sha256", "lrat_sha256", "lrat_bytes", "lrat_checks"}


class Cnf:
    def __init__(self, primary: int) -> None:
        self.top = primary
        self.lines: list[str] = []

    def fresh(self) -> int:
        self.top += 1
        return self.top

    def add(self, lits: list[int]) -> None:
        self.lines.append(" ".join(str(z) for z in lits) + " 0")


def ksubsets(n: int, k: int) -> list[list[int]]:
    """k-subsets of 0..n-1 in lexicographic order, by stepping an index vector."""
    if k > n:
        return []
    cur = list(range(k))
    out = []
    while True:
        out.append(cur[:])
        i = k - 1
        while i >= 0 and cur[i] == n - k + i:
            i -= 1
        if i < 0:
            return out
        cur[i] += 1
        for j in range(i + 1, k):
            cur[j] = cur[j - 1] + 1


def counter(f: Cnf, ys: list[int], cap: int) -> None:
    n = len(ys)
    if n <= cap:
        return
    S = []
    for _ in range(n - 1):
        S.append([f.fresh() for _ in range(cap)])
    f.add([-ys[0], S[0][0]])
    for j in range(1, cap):
        f.add([-S[0][j]])
    for i in range(1, n - 1):
        f.add([-ys[i], S[i][0]])
        f.add([-S[i - 1][0], S[i][0]])
        for j in range(1, cap):
            f.add([-ys[i], -S[i - 1][j - 1], S[i][j]])
            f.add([-S[i - 1][j], S[i][j]])
        f.add([-ys[i], -S[i - 1][cap - 1]])
    f.add([-ys[n - 1], -S[n - 2][cap - 1]])


def lex(f: Cnf, u: list[int], v: list[int]) -> None:
    prev = 0  # 0 = no "equal so far" variable yet
    last = len(u) - 1
    for i in range(len(u)):
        guard = [-prev] if prev else []
        f.add(guard + [-u[i], v[i]])
        if i < last:
            e = f.fresh()
            if prev:
                f.add([-e, prev])
            f.add([-e, -u[i], v[i]])
            f.add([-e, u[i], -v[i]])
            f.add(guard + [u[i], v[i], e])
            f.add(guard + [-u[i], -v[i], e])
            prev = e


def dimacs(m: int, n: int, s: int, t: int, enc: str) -> tuple[int, int, bytes]:
    f = Cnf(m * n)
    var = [[a * n + b + 1 for b in range(n)] for a in range(m)]
    for k, polarity, letter in ((s, -1, enc[0]), (t, 1, enc[1])):
        if k > m or k > n:
            continue
        for R in ksubsets(m, k):
            if letter == "d":
                for C in ksubsets(n, k):
                    f.add([polarity * var[a][b] for a in R for b in C])
            else:
                ys = []
                for b in range(n):
                    y = f.fresh()
                    f.add([polarity * var[a][b] for a in R] + [y])
                    ys.append(y)
                counter(f, ys, k - 1)
    for a in range(m - 1):
        lex(f, var[a], var[a + 1])
    for b in range(n - 1):
        lex(f, [var[a][b] for a in range(m)], [var[a][b + 1] for a in range(m)])
    text = f"p cnf {f.top} {len(f.lines)}\n" + "\n".join(f.lines) + "\n"
    return f.top, len(f.lines), text.encode("ascii")


def is_hex64(h: object) -> bool:
    return isinstance(h, str) and len(h) == 64 and all(c in "0123456789abcdef" for c in h)


def file_sha(path: Path) -> tuple[int, str]:
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
            size += len(block)
    return size, h.hexdigest()


def check_entry(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != KEYS:
        return f"entry keys must be {sorted(KEYS)}"
    for k in ("m", "n", "s", "t", "cnf_vars", "cnf_clauses", "lrat_bytes"):
        if type(e[k]) is not int or e[k] < 1:
            return f"{k} must be a positive integer"
    m, n, s, t, enc = e["m"], e["n"], e["s"], e["t"], e["encoding"]
    if not isinstance(enc, str) or len(enc) != 2 or set(enc) - {"d", "c"}:
        return "encoding must be two letters from d, c"
    if not (2 <= s <= 8 and 2 <= t <= 8 and m <= 64 and n <= 128):
        return "parameters out of range"
    if e["claim"] != f"K_{{{m},{n}}} forced for (K_{{{s},{s}}}, K_{{{t},{t}}})":
        return f"claim {e['claim']!r} does not match the parameters"
    if not is_hex64(e["cnf_sha256"]) or not is_hex64(e["lrat_sha256"]):
        return "hashes must be 64 lower-case hex digits"
    checks = e["lrat_checks"]
    if not isinstance(checks, list) or not checks or not all(
            isinstance(c, str) and c.strip() for c in checks):
        return "lrat_checks must name at least one checker run"
    nv, nc, text = dimacs(m, n, s, t, enc)
    if (nv, nc) != (e["cnf_vars"], e["cnf_clauses"]):
        return f"CNF size {(nv, nc)} != recorded {(e['cnf_vars'], e['cnf_clauses'])}"
    if hashlib.sha256(text).hexdigest() != e["cnf_sha256"]:
        return "rebuilt CNF has a different SHA-256"
    d = os.environ.get("BRM_LRAT_DIR")
    if d:
        p = Path(d).joinpath(f"br{m}_{n}_{s}{t}{enc}.lrat")
        if p.exists():
            if file_sha(p) != (e["lrat_bytes"], e["lrat_sha256"]):
                return f"{p} does not match the recorded size and SHA-256"
            print(f"verify_unsat.py: proof file {p} matches the record")
    return None


def reject_float(text: str) -> None:
    raise ValueError(f"non-integer number {text!r}")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(Path(path).read_text(), parse_float=reject_float)
    except (OSError, ValueError) as err:
        print(f"verify_unsat.py: FAIL: cannot read {path}: {err}", file=sys.stderr)
        return 1
    if not isinstance(data, dict) or set(data) != {"unsat"}:
        print("verify_unsat.py: FAIL: top level must be {\"unsat\": [...]}", file=sys.stderr)
        return 1
    entries = data["unsat"]
    if not isinstance(entries, list) or not entries:
        print("verify_unsat.py: FAIL: unsat must be a non-empty list", file=sys.stderr)
        return 1
    seen = set()
    for e in entries:
        msg = check_entry(e)
        if not msg and e["id"] in seen:
            msg = f"duplicate id {e['id']}"
        if msg:
            print(f"verify_unsat.py: FAIL: {msg}", file=sys.stderr)
            return 1
        seen.add(e["id"])
        print(f"verify_unsat.py: OK {e['claim']} (CNF rebuilt and matches; "
              f"LRAT checked by: {'; '.join(e['lrat_checks'])})")
    for e in entries:
        print(f"CLAIM: BR_{e['m']}(K_{{{e['s']},{e['s']}}},K_{{{e['t']},{e['t']}}}) <= {e['n']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
