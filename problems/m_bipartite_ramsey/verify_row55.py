"""Check the record for BR_m(K_{2,2}, K_{5,5}), m = 10..16, from row55.json.

Run from the repo root:
    python3 problems/m_bipartite_ramsey/verify_row55.py          # row55.json
    python3 problems/m_bipartite_ramsey/verify_row55.py PATH     # another input, e.g. a control

BR_m(K_{s,s}, K_{t,t}) is the least n such that every red/blue colouring of the edges of K_{m,n}
(m rows, n columns) has a red K_{s,s} or a blue K_{t,t}. A colouring with neither is good.

Input: JSON {"witnesses": [W, ...], "unsat": [U, ...]}, both non-empty, with
    W = {"id": str, "m": int, "n": int, "s": 2, "t": int, "red": [str, ...]}
        a colouring: "red" has m strings of n characters '0'/'1', '1' at (a, b) iff the edge is red;
    U = {"id": str, "m": int, "n": int, "s": 2, "t": int, "claim": "K_{m,n} forced for (K_{2,2}, K_{t,t})",
         "cnf_vars": int, "cnf_clauses": int, "cnf_sha256": hex}.

Checks, with exact integer arithmetic only:
1. Every witness is good: no two rows have two common red columns, and no t rows have t common blue
   columns. So BR_m > n, printed as BR_m >= n + 1.
2. For every entry U the CNF below is rebuilt by this script, and its variable count, clause count and
   SHA-256 equal the record. If that CNF is unsatisfiable then K_{m,n} is forced (proof below), so
   BR_m <= n. THIS SCRIPT DOES NOT CHECK UNSATISFIABILITY: that needs an LRAT proof of the CNF with
   the recorded hash, accepted by a proof checker (RESULT.md says which ones were run).
3. No witness contradicts an entry: a good K_{m',n'} with m' >= m and n' >= n (or n' >= m and m' >= n,
   turning the matrix) would refute "K_{m,n} forced"; so would one for a smaller t.

The CNF for (m, n, t), s = 2. Variables v(a, b) = a*n + b + 1 for rows a < m, columns b < n; true means
red. Fresh variables are numbered m*n + 1, m*n + 2, ... in the order in which they are named below.
Clauses, in this order:
A. No red K_{2,2}: for rows a < a', for columns b < b': [-v(a,b), -v(a,b'), -v(a',b), -v(a',b')]; the
   loops run a, a', b, b' from the outside in.
B. No blue K_{t,t}: for every t-subset R of the rows in lexicographic order, first for b = 0..n-1 a
   fresh y_b and the clause [v(a,b) for a in R] + [y_b]; then a counter for "at most t-1 of the y_b":
   for i = 0..n-2 fresh S(i,0..t-2) and the clauses [-y_i, S(i,0)] and, if i > 0, [-S(i-1,0), S(i,0)],
   then for j = 1..t-2 the two clauses [-y_i, -S(i-1,j-1), S(i,j)], [-S(i-1,j), S(i,j)], then
   [-y_i, -S(i-1,t-2)]; last, for i = n-1, only [-y_i, -S(n-2,t-2)].
C. Row 0 has the most red edges: for every row a = 1..m-1, for i = 0..n-1 fresh D(i,0..i) and, for
   j = 0..i: [-v(a,i), D(i,0)] if j = 0, else [-v(a,i), -D(i-1,j-1), D(i,j)]; then, if j < i,
   [-D(i-1,j), D(i,j)]. After the last i: [-D(n-1,j), v(0,j)] for j = 0..n-1.
D. Rows do not increase, then columns do not increase, as 0/1 vectors with position 0 the most
   significant: for (u, w) = (row a, row a+1), a = 0..m-2, then (column b, column b+1), b = 0..n-2:
   for i = 0..len-1, with guard g = [-e(i-1)] (empty for i = 0): g + [u_i, -w_i]; and if i < len-1 a
   fresh e(i) with g + [u_i, w_i, e(i)] and g + [-u_i, -w_i, e(i)].
Text: "p cnf V C", then one clause per line ending " 0", final newline.

Why "unsatisfiable" proves that K_{m,n} is forced. Suppose K_{m,n} has a good colouring. Permuting its
rows and its columns gives good colourings. Among all matrices reached this way whose row 0 has the
largest number d of red entries of any row, let M be the one whose row-major reading is
lexicographically greatest. Then:
 - Columns do not increase. If column b < column b+1, swap them: the first row where they differ
   changes from (0, 1) to (1, 0), earlier rows do not change, and every row keeps its number of red
   entries. That matrix is allowed and greater, a contradiction.
 - Rows do not increase. For a >= 1, if row a < row a+1, swapping them gives an allowed greater matrix.
   For a = 0: the columns do not increase, and row 0 holds their most significant entries, so row 0 is
   d ones followed by zeros. If row 1 were greater, then at the first difference row 1 has 1 and row 0
   has 0; that position is >= d, so row 1 has the same d ones before it and one more, more than d.
 - Now set y_b true iff all rows of R are blue in column b (at most t-1 columns, as M is good), S(i,j)
   true iff at least j+1 of y_0..y_i are true, D(i,j) true iff row a has at least j+1 red entries among
   columns 0..i, and e(i) true iff u and w agree on positions 0..i. A holds as there is no red
   K_{2,2}; B holds by the meaning of S; in C, a row with at least j+1 red entries forces d >= j+1, and
   row 0 is d ones and then zeros, so v(0,j) is true; D holds as u >= w.
So the CNF would be satisfiable. test_row55.py checks this argument mechanically on small cases.

This script imports nothing from this folder.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("row55.json")
WKEYS = {"id", "m", "n", "s", "t", "red"}
UKEYS = {"id", "m", "n", "s", "t", "claim", "cnf_vars", "cnf_clauses", "cnf_sha256"}


def reject_float(text: str) -> None:
    raise ValueError(f"non-integer number {text!r}")


def no_repeats(pairs: list) -> dict:
    if len({k for k, _ in pairs}) != len(pairs):
        raise ValueError("a key occurs twice in one object")
    return dict(pairs)


class Formula:
    def __init__(self, used: int) -> None:
        self.used = used
        self.lines: list[str] = []

    def fresh(self, count: int) -> list[int]:
        out = list(range(self.used + 1, self.used + count + 1))
        self.used += count
        return out

    def clause(self, *lits: int) -> None:
        self.lines.append(" ".join(map(str, lits)) + " 0")


def no_red_square(f: Formula, x: list[list[int]]) -> None:
    n = len(x[0])
    for p, q in combinations(x, 2):
        for b in range(n):
            for c in range(b + 1, n):
                f.clause(-p[b], -p[c], -q[b], -q[c])


def no_blue(f: Formula, x: list[list[int]], t: int) -> None:
    n = len(x[0])
    for rows in combinations(x, t):
        y = []
        for b in range(n):
            y += f.fresh(1)
            f.clause(*(r[b] for r in rows), y[b])
        before: list[int] = []
        for i in range(n - 1):
            now = f.fresh(t - 1)
            f.clause(-y[i], now[0])
            if before:
                f.clause(-before[0], now[0])
                for j in range(1, t - 1):
                    f.clause(-y[i], -before[j - 1], now[j])
                    f.clause(-before[j], now[j])
                f.clause(-y[i], -before[-1])
            before = now
        f.clause(-y[n - 1], -before[-1])


def first_row_largest(f: Formula, x: list[list[int]]) -> None:
    for row in x[1:]:
        before: list[int] = []
        for i, lit in enumerate(row):
            now = f.fresh(i + 1)
            f.clause(-lit, now[0])
            for j in range(i + 1):
                if j:
                    f.clause(-lit, -before[j - 1], now[j])
                if j < i:
                    f.clause(-before[j], now[j])
            before = now
        for have, need in zip(before, x[0]):
            f.clause(-have, need)


def not_less(f: Formula, u: list[int], w: list[int]) -> None:
    guard: list[int] = []
    for i, (p, q) in enumerate(zip(u, w)):
        f.clause(*guard, p, -q)
        if i + 1 < len(u):
            e = f.fresh(1)[0]
            f.clause(*guard, p, q, e)
            f.clause(*guard, -p, -q, e)
            guard = [-e]


def dimacs(m: int, n: int, t: int) -> tuple[int, int, bytes]:
    f = Formula(m * n)
    x = [[a * n + b + 1 for b in range(n)] for a in range(m)]
    no_red_square(f, x)
    no_blue(f, x, t)
    first_row_largest(f, x)
    for matrix in (x, [list(c) for c in zip(*x)]):
        for u, w in zip(matrix, matrix[1:]):
            not_less(f, u, w)
    text = f"p cnf {f.used} {len(f.lines)}\n" + "\n".join(f.lines) + "\n"
    return f.used, len(f.lines), text.encode("ascii")


def id_ok(e: dict) -> bool:
    return isinstance(e["id"], str) and re.fullmatch(r"[A-Za-z0-9_]{1,40}", e["id"]) is not None


def sizes_ok(e: dict) -> bool:
    if any(type(e[k]) is not int for k in ("m", "n", "s", "t")):
        return False
    return e["s"] == 2 and 3 <= e["t"] <= 6 and e["t"] <= e["m"] <= 20 and e["t"] <= e["n"] <= 64


def check_witness(w: object) -> str | None:
    if not isinstance(w, dict) or set(w) != WKEYS or not id_ok(w):
        return f"witness keys must be {sorted(WKEYS)}, the id letters, digits and _"
    if not sizes_ok(w):
        return f"witness {w['id']}: need s = 2, 3 <= t <= 6, t <= m <= 20, t <= n <= 64"
    m, n, t, rows = w["m"], w["n"], w["t"], w["red"]
    if not isinstance(rows, list) or len(rows) != m:
        return f"witness {w['id']}: red must list {m} rows"
    for r in rows:
        if not isinstance(r, str) or len(r) != n or set(r) - {"0", "1"}:
            return f"witness {w['id']}: each row must be {n} characters 0/1"
    for p, q in combinations(range(m), 2):
        if sum(1 for b in range(n) if rows[p][b] == rows[q][b] == "1") > 1:
            return f"witness {w['id']}: red K_{{2,2}} on rows {p}, {q}"
    for rs in combinations(range(m), t):
        if sum(1 for b in range(n) if all(rows[a][b] == "0" for a in rs)) >= t:
            return f"witness {w['id']}: blue K_{{{t},{t}}} on rows {rs}"
    return None


def check_unsat(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != UKEYS or not id_ok(e):
        return f"unsat keys must be {sorted(UKEYS)}"
    if not sizes_ok(e):
        return f"entry {e['id']}: need s = 2, 3 <= t <= 6, t <= m <= 20, t <= n <= 64"
    m, n, t = e["m"], e["n"], e["t"]
    if e["claim"] != f"K_{{{m},{n}}} forced for (K_{{2,2}}, K_{{{t},{t}}})":
        return f"entry {e['id']}: claim {e['claim']!r} does not match the parameters"
    nv, nc, text = dimacs(m, n, t)
    if type(e["cnf_vars"]) is not int or type(e["cnf_clauses"]) is not int:
        return f"entry {e['id']}: CNF sizes must be integers"
    if (nv, nc) != (e["cnf_vars"], e["cnf_clauses"]):
        return f"entry {e['id']}: CNF size {(nv, nc)} is not the recorded one"
    if hashlib.sha256(text).hexdigest() != e["cnf_sha256"]:
        return f"entry {e['id']}: rebuilt CNF has a different SHA-256"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED

    def fail(msg: str) -> int:
        print(f"verify_row55.py: FAIL: {msg}", file=sys.stderr)
        return 1

    try:
        data = json.loads(path.read_text(), parse_float=reject_float, object_pairs_hook=no_repeats)
    except (OSError, ValueError) as err:
        return fail(f"cannot read {path}: {err}")
    if not isinstance(data, dict) or set(data) != {"witnesses", "unsat"}:
        return fail('top level must be {"witnesses": [...], "unsat": [...]}')
    ws, us = data["witnesses"], data["unsat"]
    if not isinstance(ws, list) or not ws or not isinstance(us, list) or not us:
        return fail("witnesses and unsat must be non-empty lists")
    for w in ws:
        if msg := check_witness(w):
            return fail(msg)
    for e in us:
        if not isinstance(e, dict) or set(e) != UKEYS or not id_ok(e) or not sizes_ok(e):
            return fail(f"unsat keys must be {sorted(UKEYS)} with sizes in range")
        for w in ws:
            if w["t"] <= e["t"] and (
                (w["m"] >= e["m"] and w["n"] >= e["n"]) or (w["n"] >= e["m"] and w["m"] >= e["n"])
            ):
                return fail(f"witness {w['id']} refutes entry {e['id']}")
    for e in us:
        if msg := check_unsat(e):
            return fail(msg)
    ids = [z["id"] for z in ws + us]
    if len(set(ids)) != len(ids):
        return fail("duplicate id")
    for w in ws:
        print(f"verify_row55.py: OK good colouring of K_{{{w['m']},{w['n']}}} for (K_{{2,2}}, K_{{{w['t']},{w['t']}}})")
    for e in us:
        print(f"verify_row55.py: OK CNF of entry {e['id']} rebuilt and matches; its unsatisfiability "
              f"is not checked here")
    for w in ws:
        print(f"CLAIM: BR_{w['m']}(K_{{2,2}},K_{{{w['t']},{w['t']}}}) >= {w['n'] + 1}")
    for e in us:
        print(f"CLAIM: BR_{e['m']}(K_{{2,2}},K_{{{e['t']},{e['t']}}}) <= {e['n']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
